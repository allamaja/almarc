"""Completeness check for asset rights notes (rights.json). Warnings only: it never blocks a render.

It does not judge whether a permission is genuine. It reports assets that have no note, notes marked
"tidak-diizinkan" or "perlu-tinjauan", missing consent for children or beneficiaries, and files that changed
after their note was written. See docs/rights.md.
"""
import hashlib
import json
from pathlib import Path

FILE = "rights.json"
STATUS = ("diizinkan", "perlu-tinjauan", "tidak-diizinkan")
SENSITIVE = ("anak", "penerima-manfaat")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def warn(code, asset, reason, action):
    return dict(code=code, asset=asset, reason=reason, action=action)


def key_for(path, folder):
    """Key used in rights.json: path relative to the project folder, else 'brand:<name>'."""
    try:
        return path.resolve().relative_to(folder).as_posix()
    except ValueError:
        return "brand:" + path.name


def assets_of(project, brand=None):
    """Every file the render will read: shot assets, brand role assets and character, audio stems."""
    from .composition import asset
    from .creative import load_profile
    from .validation import read
    project = Path(project).resolve()
    folder = project.parent
    data = json.loads(read(project))
    profile = load_profile(Path(brand)) if brand else None
    brand_dir = Path(brand).resolve().parent if brand else None
    found = {}
    for shot in data["shots"]:
        if profile and "asset_role" in shot and shot["asset_role"] in profile["assets"]:
            path = asset(brand_dir, profile["assets"][shot["asset_role"]])
        elif "asset" in shot:
            path = asset(folder, shot["asset"])
        else:
            continue
        found[key_for(path, folder)] = path
    if profile and profile.get("character"):
        path = asset(brand_dir, profile["character"])
        found[key_for(path, folder)] = path
    for name in data.get("audio", {}).values():
        if (folder / name).is_file():
            path = asset(folder, name)
            found[key_for(path, folder)] = path
    return found


def check(project, brand=None):
    project = Path(project).resolve()
    found = assets_of(project, brand)
    notes_path = project.parent / FILE
    if not notes_path.is_file():
        return [warn("hak-belum-dicatat", "(semua aset)", f"{len(found)} aset dipakai tanpa catatan hak ({FILE} tidak ada).",
                     f"Buat {FILE} di folder proyek. Lihat docs/rights.md.")]
    try:
        notes = json.loads(notes_path.read_text(encoding="utf-8-sig"))["aset"]
        if not isinstance(notes, dict):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        return [warn("hak-berkas-rusak", FILE, f"{FILE} tidak dapat dibaca atau tidak memuat objek 'aset'.",
                     "Perbaiki format sesuai docs/rights.md.")]
    out = []
    for key, path in sorted(found.items()):
        entry = notes.get(key)
        if not isinstance(entry, dict):
            out.append(warn("hak-tidak-dicatat", key, "Aset dipakai tetapi tidak punya catatan hak.",
                            "Tambahkan entri sumber, status dan pihak yang tampak."))
            continue
        status = entry.get("status")
        if status not in STATUS:
            out.append(warn("hak-status-tidak-dikenal", key, f"Status {status!r} tidak dikenal.",
                            f"Gunakan salah satu dari {', '.join(STATUS)}."))
        elif status == "tidak-diizinkan":
            out.append(warn("hak-tidak-diizinkan", key, "Catatan menyatakan aset ini tidak diizinkan.",
                            "Ganti aset atau perbarui catatan bila izin sudah diperoleh."))
        elif status == "perlu-tinjauan":
            out.append(warn("hak-perlu-tinjauan", key, "Izin aset ini masih perlu ditinjau.",
                            "Selesaikan tinjauan sebelum publikasi."))
        if not entry.get("sumber"):
            out.append(warn("hak-sumber-kosong", key, "Sumber aset tidak dicatat.", "Isi bidang sumber."))
        if entry.get("pihak") in SENSITIVE and not entry.get("persetujuan"):
            out.append(warn("hak-persetujuan-kosong", key,
                            f"Aset menampilkan {entry['pihak']} tetapi persetujuan tidak dicatat.",
                            "Catat siapa yang menyetujui dan bagaimana, atau ganti aset."))
        if entry.get("sha256") and entry["sha256"] != sha256(path):
            out.append(warn("hak-berkas-berubah", key, "Isi berkas berbeda dari saat catatan dibuat.",
                            "Tinjau ulang catatan hak untuk berkas yang sekarang, lalu perbarui sha256."))
    return out


def synthetic_entry(path):
    return dict(sumber="dibuat oleh kode (sintetis)", status="diizinkan", pihak="tidak ada", buatan_ai=False,
                atribusi="", sha256=sha256(path))
