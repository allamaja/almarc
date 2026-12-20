"""Backend-agnostic conformance checks for the render contract (version 0.1).

check(backend, root) renders small synthetic projects through `backend` and returns a list of violations.
An empty list means every check passed. Needs ffmpeg and ffprobe for the harness itself (to build synthetic
inputs and to decode results), whatever the backend uses to render.
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path

from .audio import ff
from .master import probe
from .validation import number

SCHEMAS = Path(__file__).resolve().parents[1] / "schemas"
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool}


def load_schema(name):
    return json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))


def _is(value, kind):
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, TYPES[kind]) and not (kind != "boolean" and isinstance(value, bool))


def _resolve(root, ref):
    node = root
    for part in ref.lstrip("#/").split("/"):
        node = node[part]
    return node


def validate_schema(value, schema, root=None, where="$"):
    """Validate against the small schema subset used in schemas/. Returns a list of messages."""
    root = root or schema
    if "$ref" in schema:
        return validate_schema(value, _resolve(root, schema["$ref"]), root, where)
    errors = []
    kinds = schema.get("type")
    if kinds is not None:
        kinds = [kinds] if isinstance(kinds, str) else kinds
        if not any(_is(value, k) for k in kinds):
            return [f"{where}: tipe harus {'/'.join(kinds)}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: nilai harus salah satu dari {schema['enum']}")
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        errors.append(f"{where}: tidak cocok dengan pola {schema['pattern']}")
    if _is(value, "number") or (isinstance(value, str) and "number" in (kinds or [])):
        try:
            n = number(value)
            if "minimum" in schema and n < number(schema["minimum"]):
                errors.append(f"{where}: kurang dari {schema['minimum']}")
            if "exclusiveMinimum" in schema and n <= number(schema["exclusiveMinimum"]):
                errors.append(f"{where}: harus lebih dari {schema['exclusiveMinimum']}")
        except (ValueError, ArithmeticError):
            if isinstance(value, str) and "string" not in (kinds or []):
                errors.append(f"{where}: bukan angka")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{where}: bidang {key!r} wajib ada")
        if "minProperties" in schema and len(value) < schema["minProperties"]:
            errors.append(f"{where}: minimal {schema['minProperties']} properti")
        props = schema.get("properties", {})
        for key, item in value.items():
            if key in props:
                errors += validate_schema(item, props[key], root, f"{where}.{key}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{where}: properti {key!r} tidak dikenal")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{where}: minimal {schema['minItems']} elemen")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{where}: maksimal {schema['maxItems']} elemen")
        if "items" in schema:
            for n, item in enumerate(value):
                errors += validate_schema(item, schema["items"], root, f"{where}[{n}]")
    if "anyOf" in schema and not any(not validate_schema(value, option, root, where) for option in schema["anyOf"]):
        errors.append(f"{where}: tidak memenuhi satu pun pilihan anyOf")
    return errors


def frame_hashes(path):
    out = ff("-v", "error", "-i", path, "-map", "0:v:0", "-f", "framemd5", "-").stdout
    return [line.split(",")[-1].strip() for line in out.splitlines() if line and not line.startswith("#")]


PREVIEW_MIN_PSNR = 40.0  # dB. Lossy codecs make preview and full frames differ in bits, not in look.


def visual_match(preview, full, first, stop):
    """Average PSNR between a preview and the same frame range of the full render."""
    log = ff("-i", preview, "-i", full, "-filter_complex",
             f"[1:v]trim=start_frame={first}:end_frame={stop},setpts=PTS-STARTPTS[f];[0:v][f]psnr",
             "-f", "null", "-").stderr
    match = re.search(r"average:(\S+)", log)
    if not match:
        return 0.0
    return float("inf") if match[1] == "inf" else float(match[1])


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def synthetic_project(root, fps=10, seconds=2):
    """Two photo shots, VO tone, one caption, brand and direction. Returns paths."""
    from .starter import baru
    folder = Path(root) / "proyek"
    baru(folder, ["Satu", "Dua"], seconds=seconds // 2 or 1, fps=fps, texture=True)
    return folder / "project.json", folder / "profil/profile.json", folder / "arah/dasar.json"


def check(backend, root):
    root = Path(root)
    problems = []
    project, brand, style = synthetic_project(root)
    data = json.loads(project.read_text(encoding="utf-8"))

    def fail(code, text):
        problems.append(f"{code}: {text}")

    caps = getattr(backend, "capabilities", None)
    if not isinstance(caps, dict):
        return ["C0: backend tidak mendeklarasikan capabilities"]
    for message in validate_schema(caps, load_schema("capabilities")):
        fail("C0", message)
    for message in validate_schema(data, load_schema("project")):
        fail("C0", f"contoh proyek tidak sesuai skema: {message}")
    report_schema = load_schema("render-report")
    layout = "landscape"
    width, height = data["formats"][layout]
    fps = number(data["fps"])
    total = int(number(data["duration"]) * fps)

    full = root / "penuh.mp4"
    try:
        report = backend.render(project, full, layout, False, None, brand, style)
    except Exception as exc:  # noqa: BLE001 - a backend may raise anything; report it as a violation
        return problems + [f"C1: render penuh gagal pada input valid ({exc})"]
    for message in validate_schema(report, report_schema):
        fail("C1", f"laporan: {message}")
    if not full.is_file():
        return problems + ["C2: berkas keluaran tidak dibuat"]
    video = probe(full, "-select_streams", "v", "-show_streams")["streams"]
    if len(video) != 1:
        fail("C2", f"harus tepat satu stream video, ditemukan {len(video)}")
    else:
        frames = int(video[0]["nb_frames"])
        if frames != total:
            fail("C2", f"jumlah frame terdekode {frames}, timeline {total}")
        if report.get("frames") != frames:
            fail("C2", f"laporan menyebut {report.get('frames')} frame, hasil terdekode {frames}")
        if [video[0]["width"], video[0]["height"]] != [width, height] or report.get("width") != width:
            fail("C3", f"ukuran {video[0]['width']}x{video[0]['height']} berbeda dari format {width}x{height}")
        if number(video[0]["r_frame_rate"]) != fps:
            fail("C3", f"fps {video[0]['r_frame_rate']} berbeda dari {fps}")
    audio = probe(full, "-select_streams", "a", "-show_streams")["streams"]
    if len(audio) != 1:
        fail("C4", f"master dengan VO harus punya satu stream audio, ditemukan {len(audio)}")

    before = sha256(full)
    try:
        backend.render(project, full, layout, False, None, brand, style)
        fail("C5", "render ke berkas yang sudah ada tidak ditolak")
    except ValueError:
        pass
    except Exception as exc:  # noqa: BLE001
        fail("C5", f"penolakan menimpa harus berupa ValueError, bukan {type(exc).__name__}")
    if not full.is_file() or sha256(full) != before:
        fail("C5", "berkas keluaran yang sudah ada berubah atau hilang")

    if caps.get("deterministic"):  # only demanded of backends that claim it
        second = root / "penuh-lagi.mp4"
        try:
            backend.render(project, second, layout, False, None, brand, style)
            if frame_hashes(full) != frame_hashes(second):
                fail("C6", "dua render dari input sama menghasilkan frame berbeda, padahal deterministic=true")
        except Exception as exc:  # noqa: BLE001
            fail("C6", f"render ulang gagal ({exc})")

    half = root / "preview.mp4"
    first, stop = 7, 13  # crosses the cut at frame 10 so a wrong range is visible
    try:
        pr = backend.render(project, half, layout, False, (first, stop), brand, style)
        for message in validate_schema(pr, report_schema):
            fail("C7", f"laporan preview: {message}")
        if pr.get("frames") != stop - first or pr.get("frame_range") != [first, stop]:
            fail("C7", f"rentang preview salah: {pr.get('frames')} frame, {pr.get('frame_range')}")
        if int(probe(half, "-select_streams", "v", "-show_streams")["streams"][0]["nb_frames"]) != stop - first:
            fail("C7", "frame terdekode preview tidak sama dengan rentang")
        score = visual_match(half, full, first, stop)
        if score < PREVIEW_MIN_PSNR:
            fail("C7", f"preview tidak setia pada render penuh (PSNR {score:.1f} dB, minimal {PREVIEW_MIN_PSNR})")
    except Exception as exc:  # noqa: BLE001
        fail("C7", f"preview gagal ({exc})")

    broken = root / "rusak.json"
    bad = json.loads(project.read_text(encoding="utf-8"))
    bad["shots"][1]["start"] = bad["shots"][1]["start"] + 1  # leaves a gap in the timeline
    broken.write_text(json.dumps(bad), encoding="utf-8")
    refused = root / "ditolak.mp4"
    try:
        backend.render(broken, refused, layout, False, None, brand, style)
        fail("C8", "timeline dengan celah tidak ditolak")
    except ValueError:
        pass
    except Exception as exc:  # noqa: BLE001
        fail("C8", f"input tidak valid harus memicu ValueError, bukan {type(exc).__name__}")
    if refused.exists():
        fail("C8", "input ditolak tetapi berkas keluaran tetap dibuat")
    check_motion(backend, caps, root, project, brand, style, layout, fail)
    return problems


def motion_score(path):
    """Mean absolute difference between consecutive frames (gray, 96x54). 0 means a still picture."""
    proc = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vf", "scale=96:54,format=gray",
                           "-f", "rawvideo", "-"], capture_output=True)
    size = 96 * 54
    frames = [proc.stdout[i:i + size] for i in range(0, len(proc.stdout) - size + 1, size)]
    if len(frames) < 2:
        return 0.0
    diffs = [sum(abs(a - b) for a, b in zip(f, g)) / size for f, g in zip(frames, frames[1:])]
    return sum(diffs) / len(diffs)


MOTION_MIN = 0.01  # gray levels per frame; a still picture scores exactly 0


def check_motion(backend, caps, root, project, brand, style, layout, fail):
    """C9: a backend must either deliver the motion it declares or warn that it cannot. Never ignore it silently."""
    base = json.loads(style.read_text(encoding="utf-8"))
    declared = set(caps.get("motion", []))
    cases = {"camera-drift": lambda d: d["camera"].update(drift=dict(zoom_to=1.3, focus_to=[0.3, 0.4])),
             "caption-fade": lambda d: d["type"].update(reveal="fade")}
    for feature, change in cases.items():
        data = json.loads(json.dumps(base))
        data["name"] = feature
        change(data)
        direction = root / f"{feature}.json"
        direction.write_text(json.dumps(data), encoding="utf-8")
        out = root / f"{feature}.mp4"
        try:
            report = backend.render(project, out, layout, False, (0, 8), brand, direction)
        except Exception as exc:  # noqa: BLE001
            fail("C9", f"{feature}: render gagal ({exc})")
            continue
        warned = {w.get("asset") for w in report.get("warnings", []) if w.get("code") == "fitur-tidak-didukung"}
        if feature in declared:
            if feature in warned:
                fail("C9", f"{feature} dideklarasikan tetapi backend sendiri memperingatkan tidak mendukungnya")
            score = motion_score(out)
            if score < MOTION_MIN:
                fail("C9", f"{feature} dideklarasikan tetapi frame hampir tidak bergerak (skor {score:.4f})")
        elif feature not in warned:
            fail("C9", f"{feature} diminta, tidak dideklarasikan, dan tidak diperingatkan (diabaikan diam-diam)")
