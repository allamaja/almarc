"""Scaffold a synthetic starter project, build a handoff package and restore it.

Nothing here needs FFmpeg: stills and the placeholder VO are written with the
standard library so a chat or agent session can prepare files before rendering.
"""
import hashlib
import json
import math
import os
import re
import struct
import shutil
import tempfile
import wave
import zipfile
import zlib
from array import array
from pathlib import Path

from .composition import asset
from .creative import load_profile
from . import rights
from .rights import sha256
from .validation import explain, number, read, validate

PALETTE = [(0x2A, 0x6F, 0x4F), (0x1F, 0x4E, 0x79), (0x8A, 0x4B, 0x2D), (0x55, 0x4B, 0x7A)]
SAMPLE = ["Mulai dari satu pesan", "Satu langkah yang mudah ditiru"]
TEXT_SUFFIXES = {".json", ".md", ".srt", ".txt"}
SECRET = re.compile(r"(?i)(api[_-]?key|secret|token|passw(?:or)?d|-----BEGIN [A-Z ]*PRIVATE KEY)")
LOCAL_PATH = re.compile(r"(?i)\b[a-z]:[\\/]|[\\/]users[\\/]|[\\/]home[\\/]")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
DIRECTION = {"name": "Dasar", "camera": {"focus": [0.5, 0.5], "zoom": 1},
             "grade": {"brightness": 0, "contrast": 1, "saturation": 1},
             "type": {"size": 0.056, "position": [0.055, 0.79]}}


def write_png(path, rgb, width=1280, height=720):
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))
    raw = (b"\x00" + bytes(rgb) * width) * height
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def write_texture_png(path, rgb, width=1280, height=720, cell=40):
    """Solid colour with a diagonal stripe pattern, so camera motion changes pixels (a flat image hides it)."""
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))
    dark = bytes(max(0, c - 40) for c in rgb)
    light = bytes(rgb)
    rows = []
    for y in range(height):
        row = bytearray(b"\x00")
        for block in range((width + cell - 1) // cell):
            row += (light if ((block + y // cell) % 2 == 0) else dark) * cell
        rows.append(bytes(row[:1 + 3 * width]))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(b"".join(rows), 6)) + chunk(b"IEND", b""))


def write_tone(path, seconds, rate=48000):
    """Placeholder VO: a quiet 220 Hz tone. Replace with the approved recording."""
    samples = array("h", (int(3000 * math.sin(2 * math.pi * 220 * i / rate)) for i in range(rate * seconds)))
    if struct.pack("=H", 1) != struct.pack("<H", 1):
        samples.byteswap()
    with open(path, "wb") as raw:
        out = wave.open(raw, "wb")
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(samples.tobytes())
        out.close()


def baru(folder, texts=None, seconds=3, fps=30, texture=False, intake=None):
    folder = Path(folder)
    texts = list(texts or SAMPLE)
    if not 1 <= len(texts) <= 12 or any(not t.strip() or len(t) > 80 for t in texts):
        raise ValueError("Berikan 1–12 teks shot, masing-masing 1–80 karakter.")
    if type(seconds) is not int or not 1 <= seconds <= 30 or type(fps) is not int or not 1 <= fps <= 60:
        raise ValueError("Detik per shot (--detik) harus bilangan bulat 1–30 dan fps 1–60.")
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        raise ValueError("Pilih folder baru atau folder kosong.")
    from_intake = None
    if intake:  # read the brand first so a bad intake file leaves no half-made folder behind
        from .profil import bangun
        from_intake = bangun(intake, placeholder_assets={f"latar{n}": f"latar{n}.png" for n in range(1, len(texts) + 1)})
    (folder / "profil").mkdir(parents=True, exist_ok=True)
    (folder / "arah").mkdir()
    roles, shots = {}, []
    for n, text in enumerate(texts, 1):
        role = f"latar{n}"
        (write_texture_png if texture else write_png)(folder / "profil" / f"{role}.png", PALETTE[(n - 1) % len(PALETTE)])
        roles[role] = f"{role}.png"
        shots.append(dict(id=f"shot{n}", start=(n - 1) * seconds, end=n * seconds, kind="photo",
                          asset_role=role, caption=text))
    total = seconds * len(texts)
    write_tone(folder / "vo.wav", total)
    project = dict(fps=fps, duration=total, formats={"landscape": [1280, 720], "portrait": [720, 1280]},
                   audio={"vo": "vo.wav"}, shots=shots)
    profile = dict(nama="Contoh sintetis", assets=roles, audio_mode="voice", ink="FFFFFF",
                   accent="1F4E79", font="Sans")
    decide = []
    if from_intake:
        profile, decide = from_intake
    for name, data in (("project.json", project), ("profil/profile.json", profile), ("arah/dasar.json", DIRECTION)):
        (folder / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    notes = {f"profil/{name}": rights.synthetic_entry(folder / "profil" / name) for name in roles.values()}
    notes["vo.wav"] = rights.synthetic_entry(folder / "vo.wav")
    (folder / rights.FILE).write_text(json.dumps(dict(versi=1, aset=notes), indent=2, ensure_ascii=False) + "\n",
                                      encoding="utf-8")
    root = folder.resolve()
    steps = ('python -B -m mof compose "<folder-proyek>/project.json" "<folder-proyek>/preview.mp4" --format portrait '
             f'--brand "<folder-proyek>/profil/profile.json" --direction "<folder-proyek>/arah/dasar.json" --preview 0 {fps}\n')
    first = steps.replace("<folder-proyek>", str(root))
    (folder / "LANGKAH.md").write_text(
        "# Proyek sintetis\n\nGambar dan VO di sini hanya placeholder. Ganti `profil/*.png` dan `vo.wav` "
        "dengan bahan sendiri, lalu ubah `caption` di `project.json`.\n\n"
        "Ganti `<folder-proyek>` dengan path folder ini dan jalankan dari folder mof-dev. "
        "Preview memakai nama keluaran baru setiap kali:\n\n```sh\n" + steps + "```\n\n"
        "Perintah ini memakai format vertikal 9:16 (`portrait`); untuk 16:9 ganti dengan `landscape`. Bila arah visual dipilih dengan "
        "`mof arah pilih`, ganti `arah/dasar.json` dengan berkas hasilnya (misalnya `arah/pilihan.json`).\n\n"
        "Huruf memakai keluarga `Sans` dari konfigurasi font FFmpeg lokal. Bila teks gagal tampil, "
        "petakan font di `profil/profile.json` (lihat README, MOF_FONT_DIR).\n", encoding="utf-8")
    result = dict(folder=str(root), shots=len(texts), frames=total * fps, perintah_pertama=first.strip(),
                  files=sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()))
    if from_intake:
        result["perlu_keputusan"] = decide
    return result


def scan(path, label):
    found = []
    if path.suffix.lower() in TEXT_SUFFIXES:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for kind, pattern in (("kata kunci rahasia", SECRET), ("path lokal", LOCAL_PATH), ("alamat email", EMAIL)):
            if pattern.search(text):
                found.append(dict(file=label, jenis=kind))
    elif path.suffix.lower() in (".jpg", ".jpeg"):
        with open(path, "rb") as handle:
            if b"Exif" in handle.read(65536):
                found.append(dict(file=label, jenis="metadata EXIF (mungkin lokasi atau perangkat)"))
    return found


def paket(project, brand, direction, out):
    project, brand, direction, out = (Path(p) for p in (project, brand, direction, out))
    zip_path = out.with_name(out.name + ".zip")
    if out.exists() or zip_path.exists():
        raise ValueError("Folder paket dan ZIP-nya harus belum ada.")
    errors = validate(project, profile="master")["errors"]
    if errors:
        raise ValueError(explain(errors))
    data = json.loads(read(project))
    folder, brand_dir = project.resolve().parent, brand.resolve().parent
    profile = load_profile(brand)
    copy = {"project.json": project, "arah/" + direction.name: direction, "profil/profile.json": brand}
    missing = []
    for shot in data["shots"]:
        if "asset_role" in shot:
            if shot["asset_role"] not in profile["assets"]:
                raise ValueError(f"Shot {shot['id']}: peran aset tidak ada di profil.")
        elif "asset" in shot:
            source = asset(folder, shot["asset"])
            copy[source.relative_to(folder).as_posix()] = source
    for name in list(profile["assets"].values()) + ([profile["character"]] if profile.get("character") else []):
        source = asset(brand_dir, name)
        copy["profil/" + source.relative_to(brand_dir).as_posix()] = source
    for role, name in data.get("audio", {}).items():
        if (folder / name).is_file():
            source = asset(folder, name)
            copy[source.relative_to(folder).as_posix()] = source
        else:
            missing.append(f"audio.{role}: {name}")
    for dest in copy:
        if dest.startswith("/") or ".." in Path(dest).parts:
            raise ValueError("Path sumber tidak aman.")
    hak = rights.check(project, brand)
    notes_file = folder / rights.FILE
    out.mkdir(parents=True)
    rows, warnings = [], []
    for dest, source in sorted(copy.items()):
        target = out / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        rows.append((dest, target.stat().st_size, sha256(target)))
        warnings += scan(target, dest)
    if notes_file.is_file():
        try:  # keys 'brand:<name>' become 'profil/<name>' because the package keeps brand files under profil/
            notes = json.loads(notes_file.read_text(encoding="utf-8-sig"))
            notes["aset"] = {("profil/" + k[6:] if k.startswith("brand:") else k): v for k, v in notes["aset"].items()}
            (out / rights.FILE).write_text(json.dumps(notes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            rows.append((rights.FILE, (out / rights.FILE).stat().st_size, sha256(out / rights.FILE)))
        except (ValueError, KeyError, AttributeError):
            shutil.copyfile(notes_file, out / rights.FILE)
            rows.append((rights.FILE, (out / rights.FILE).stat().st_size, sha256(out / rights.FILE)))
    rows.sort()
    (out / "MANIFEST.sha256").write_text("".join(f"{h}  {p}\n" for p, _, h in rows), encoding="utf-8")
    fps, duration = number(data["fps"]), number(data.get("duration_seconds", data.get("duration")))
    table = "".join(f"| {s['id']} | {s['start']}–{s['end']} | {s.get('caption', '')} |\n" for s in data["shots"])
    inventory = "".join(f"| {p} | {b} | {h[:12]} |\n" for p, b, h in rows)
    layouts = list(data["formats"])
    commands = "".join(f'python -B -m mof compose "<folder-paket>/project.json" "<keluaran-baru>.mp4" --format {k} '
                       f'--brand "<folder-paket>/profil/profile.json" '
                       f'--direction "<folder-paket>/arah/{direction.name}"\n' for k in layouts)
    notes = "".join(f"- {w['file']}: {w['jenis']}\n" for w in warnings) or "- Tidak ada temuan pada pola yang dipindai.\n"
    gaps = "".join(f"- {m}\n" for m in missing) or "- Tidak ada.\n"
    rights_text = "".join(f"- {w['asset']}: {w['reason']} {w['action']}\n" for w in hak) or "- Semua aset punya catatan lengkap.\n"
    (out / "HANDOFF.md").write_text(
        f"# Paket serah terima\n\nDurasi {float(duration):g} detik pada {float(fps):g} fps, {len(data['shots'])} shot, "
        f"format {', '.join(layouts)}. Paket ini belum dirender dan belum ditinjau oleh manusia.\n\n"
        f"## Shot\n\n| ID | Detik | Caption |\n|---|---|---|\n{table}\n"
        f"## Berkas\n\n| Path | Byte | SHA-256 |\n|---|---|---|\n{inventory}\n"
        f"Audio yang tidak ditemukan saat pengemasan:\n{gaps}\n"
        f"## Pemindaian privasi\n\nPemindaian hanya mencari pola di berkas teks dan penanda EXIF pada JPEG. "
        f"Isi temuan tidak ditampilkan. Pemeriksaan aset, lisensi dan izin tetap manual.\n{notes}\n"
        f"## Hak dan izin aset\n\nPemeriksaan hanya menilai kelengkapan catatan di `rights.json`, bukan keaslian izin. "
        f"Peringatan tidak menghentikan render.\n{rights_text}\n"
        f"## Untuk editor dengan alat\n\nGanti `<folder-paket>` dengan folder hasil ekstraksi paket ini. "
        f"Jalankan dari folder mof-dev dengan FFmpeg di PATH:\n\n```sh\n{commands}```\n\n"
        "Pulihkan paket dengan `python -B -m mof pulih paket.zip folder-baru`. Dengarkan VO dan periksa keterbacaan "
        "caption pada layar tujuan sebelum menyetujui.\n", encoding="utf-8")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(p for p in out.rglob("*") if p.is_file()):
            archive.write(path, path.relative_to(out).as_posix())
    return dict(folder=str(out.resolve()), zip=str(zip_path.resolve()), files=len(rows),
                bytes=sum(b for _, b, _ in rows), missing=missing, warnings=warnings, rights_warnings=hak)


def pulih(archive, dest):
    archive, dest = Path(archive), Path(dest)
    if dest.exists():
        raise ValueError("Folder tujuan harus belum ada.")
    if not zipfile.is_zipfile(archive):
        raise ValueError("Argumen pertama harus berkas ZIP paket hasil `mof paket`.")
    stage =Path(tempfile.mkdtemp(prefix=".pulih-", dir=dest.resolve().parent))
    try:
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                parts = Path(name).parts
                if name.startswith(("/", "\\")) or ".." in parts or (parts and re.match(r"^[A-Za-z]:", parts[0])):
                    raise ValueError("Arsip memuat path tidak aman.")
            z.extractall(stage)
        listed = {}
        for line in (stage / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, name = line.split("  ", 1)
            listed[name] = digest
        bad = [n for n, d in listed.items() if not (stage / n).is_file() or sha256(stage / n) != d]
        extra = [p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file()
                 and p.relative_to(stage).as_posix() not in listed
                 and p.name not in ("MANIFEST.sha256", "HANDOFF.md")]
        if bad or extra:
            raise ValueError(f"Hash tidak cocok atau berkas tambahan: {bad + extra}")
        errors = validate(stage / "project.json", profile="master")["errors"]
        if errors:
            raise ValueError(explain(errors))
        os.replace(stage, dest)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    return dict(folder=str(dest.resolve()), files=len(listed), verified=True)
