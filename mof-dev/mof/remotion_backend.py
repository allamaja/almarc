"""Remotion backend for the render contract (version 0.1).

Builds props from project.json, brand and direction, renders one generic composition (backends/remotion)
with the Remotion CLI, then reuses the same audio mix and report as the FFmpeg backend. Photos only for now.
Remotion is a separate install: `npm install` in backends/remotion (downloads packages, needs the user's approval).
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .audio import stream
from .composition import deliver, overlay_boxes, plan, shot_source
from .creative import bounded, rgb, wrap_caption
from .validation import frame, number

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backends" / "remotion"
CACHE = Path(tempfile.gettempdir()) / "mof-remotion-bundles"
MOTION = ("camera-drift", "caption-fade")
BROWSER_SUFFIX = 135  # characters Remotion adds below node_modules to reach its headless browser (measured: 130)
WINDOWS_PATH_LIMIT = 260
GENERIC_FONTS = {"sans": "sans-serif", "serif": "serif", "mono": "monospace"}


def cli():
    exe = BACKEND_DIR / "node_modules" / ".bin" / ("remotion.cmd" if os.name == "nt" else "remotion")
    if not exe.exists():
        raise ValueError("Remotion belum terpasang untuk backend ini. Jalankan `npm install` di folder "
                         "backends/remotion (mengunduh paket, perlu persetujuan Anda), lalu coba lagi.")
    return exe


def run(*args, timeout=900):
    try:
        result = subprocess.run([str(cli()), *map(str, args)], capture_output=True, encoding="utf-8",
                                errors="replace", timeout=timeout, cwd=BACKEND_DIR)
    except FileNotFoundError:
        raise ValueError("Node.js tidak ditemukan di PATH. Pasang Node.js, lalu buka terminal baru.") from None
    if result.returncode:
        detail = (result.stderr.strip() or result.stdout.strip())[-1200:]
        if os.name == "nt" and "ENOENT" in detail and "chrome-headless-shell" in detail \
                and len(str(BACKEND_DIR)) + BROWSER_SUFFIX > WINDOWS_PATH_LIMIT:
            detail += (f"\nPETUNJUK: path folder backend ini {len(str(BACKEND_DIR))} karakter, dan Windows membatasi "
                       f"path penuh ke browser Remotion sampai {WINDOWS_PATH_LIMIT} karakter. Pindahkan folder mof-dev "
                       "ke path yang lebih pendek (misalnya C:\\mof) atau aktifkan Long Paths di Windows.")
        raise ValueError("Remotion gagal: " + detail)
    return result


def source_key():
    digest = hashlib.sha256((BACKEND_DIR / "package.json").read_bytes())
    for path in sorted((BACKEND_DIR / "src").rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(BACKEND_DIR).as_posix().encode() + path.read_bytes())
    return digest.hexdigest()[:16]


def ensure_bundle():
    """Bundle the composition once per source version and reuse it for every render."""
    target = CACHE / source_key()
    if (target / "index.html").is_file():
        return target
    CACHE.mkdir(parents=True, exist_ok=True)
    scratch = CACHE / f"{target.name}.tmp-{os.getpid()}"
    shutil.rmtree(scratch, ignore_errors=True)
    run("bundle", "src/index.ts", "--out-dir", scratch)
    try:
        os.replace(scratch, target)
    except OSError:  # another process finished first
        shutil.rmtree(scratch, ignore_errors=True)
    return target


def stage_file(source, public, counter):
    name = f"a{counter}{source.suffix.lower()}"
    try:
        os.link(source, public / name)
    except OSError:
        shutil.copyfile(source, public / name)
    return name


def font_face(profile, family, public):
    """Return (css family, file name in public, font name) for a mapped font file, else a CSS fallback."""
    if not re.fullmatch(r"[\w -]{1,80}", family):
        raise ValueError("Nama keluarga font tidak valid.")
    mapped = profile.get("fonts", {}).get(family)
    if not mapped:
        return GENERIC_FONTS.get(family.lower(), f"'{family}', sans-serif"), None, None
    if Path(mapped).name != mapped or not re.fullmatch(r"[\w .-]+\.(?:ttf|otf)", mapped, re.I):
        raise ValueError("Font profil harus berupa nama berkas font.")
    font_dir = os.environ.get("MOF_FONT_DIR") or (Path(os.environ["WINDIR"]) / "Fonts" if "WINDIR" in os.environ else None)
    if not font_dir:
        raise ValueError("Atur MOF_FONT_DIR ke direktori font terpasang.")
    if not (Path(font_dir) / mapped).is_file():
        raise ValueError(f"Font {mapped} tidak ada di {font_dir}. Atur MOF_FONT_DIR atau hapus pemetaan fonts dari profil.")
    shutil.copyfile(Path(font_dir) / mapped, public / "face.font")
    return "MofFace, sans-serif", "face.font", "MofFace"


class RemotionBackend:
    capabilities = dict(
        name="remotion", contract="0.1", orientations=["portrait", "landscape"], inputs=["photo"], text=True,
        overlays=["rect"], camera=["focus", "zoom"], motion=list(MOTION), partial_render="frame-range", audio="mix",
        deterministic=True, fps="integer", tools=["node", "remotion"])

    def render(self, project, output, layout, no_music=False, preview=None, brand=None, direction=None):
        p = plan(project, output, layout, preview, brand, direction)
        fps = p["fps"]
        if fps.denominator != 1:
            raise ValueError("Backend remotion mendukung fps bilangan bulat saja.")
        data, profile, style = p["data"], p["profile"], p["style"]
        camera, grade, typo = style.get("camera", {}), style.get("grade", {}), style.get("type", {})
        zoom = bounded(camera.get("zoom", 1), 1, 4)
        drift = camera.get("drift")
        props_grade = dict(brightness=bounded(grade.get("brightness", 0), -1, 1),
                           contrast=bounded(grade.get("contrast", 1), 0, 2),
                           saturation=bounded(grade.get("saturation", 1), 0, 3))
        cache = ensure_bundle()
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            stage = Path(tmp).resolve()
            site = stage / "site"
            shutil.copytree(cache, site)
            public = site / "public"
            public.mkdir(exist_ok=True)
            shots, staged = [], {}
            for shot in data["shots"]:
                if shot["kind"] != "photo":
                    raise ValueError(f"Shot {shot['id']}: backend remotion mendukung foto saja, bukan {shot['kind']}.")
                source = shot_source(p, shot, brand)
                if source not in staged:
                    staged[source] = stage_file(source, public, len(staged))
                start, end = (frame(number(shot[k]), fps) for k in ("start", "end"))
                fx, fy = map(number, camera.get("focus", shot.get("focus", {}).get(layout, [0.5, 0.5])))
                if not (0 <= fx <= 1 and 0 <= fy <= 1):
                    raise ValueError("Titik fokus harus berada pada rentang 0–1.")
                item = dict(id=shot["id"], **{"from": int(start)}, duration=int(end - start), src=staged[source],
                            focus=[float(fx), float(fy)], zoom=zoom,
                            overlays=[dict(rect=[float(v) for v in box[:4]], color=box[4])
                                      for box in overlay_boxes(shot, layout)])
                if profile and shot.get("caption"):
                    item["caption"] = shot["caption"]  # wrapped below, once type settings are known
                if drift:
                    item["drift"] = {k: drift[k] for k in ("zoom_to", "focus_to") if k in drift}
                shots.append(item)
            props = dict(fps=int(fps), width=p["width"], height=p["height"], total=int(p["total"]), shots=shots,
                         grade=props_grade,
                         type=dict(size=0.056, position=[0.055, 0.79], reveal=typo.get("reveal"),
                                   reveal_frames=9),
                         brand=dict(ink="FFFFFF", accent="000000", fontFamily="sans-serif"))
            if profile and any("caption" in s for s in shots):
                size = bounded(typo["size"], 0.01, 0.5)
                px, py = (bounded(v, 0, 1) for v in typo["position"])
                family = typo.get("font", profile["font"])
                css, file, name = font_face(profile, family, public)
                props["type"].update(size=size, position=[px, py])
                px_size = max(1, round(p["height"] * size))
                for item in shots:
                    if "caption" in item:
                        item["caption"] = wrap_caption(item["caption"], px_size, p["width"], px)
                props["brand"] = dict(ink=rgb(profile["ink"])[2:], accent=rgb(profile["accent"])[2:], fontFamily=css)
                if file:
                    props["brand"].update(fontFile=file, fontName=name)
            props_path = stage / "props.json"
            props_path.write_text(json.dumps(props), encoding="utf-8")
            picture = stage / "picture.mp4"
            args = ["render", site, "MofProject", picture, f"--props={props_path}", "--muted", "--codec=h264",
                    "--log=error", "--image-format=jpeg", "--jpeg-quality=95"]
            if preview is not None:
                args.append(f"--frames={p['first']}-{p['stop'] - 1}")
            run(*args)
            vs = stream(picture, "V")
            if int(vs["nb_frames"]) != p["stop"] - p["first"] or number(vs["r_frame_rate"]) != fps:
                raise ValueError("Jumlah frame atau fps hasil Remotion berbeda dari timeline.")
            report = deliver(p, picture, output, project, brand, no_music, preview, supported_motion=MOTION)
            if style.get("show_character"):
                report.setdefault("warnings", []).append(dict(
                    code="fitur-tidak-didukung", asset="show_character",
                    reason="Arah visual meminta karakter, tetapi backend remotion belum mendukungnya.",
                    action="Gunakan backend ffmpeg atau hapus show_character."))
            return report
