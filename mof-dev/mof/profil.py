"""Build a render profile (profil/profile.json) from an intake profile, without inventing anything.

Each call reads one intake file and keeps no state, so switching brands cannot carry over colours, assets
or approvals. Decisions the tool cannot make are listed in `perlu_keputusan`.
"""
import json
import re
from pathlib import Path

from .validation import read

# Common Indonesian colour words. Order matters only for words contained in other words ("merah muda").
WARNA = {
    "merah muda": "E75480", "pink": "E75480", "jingga": "E8761E", "oranye": "E8761E", "orange": "E8761E",
    "merah": "C0392B", "kuning": "F2C230", "hijau": "2E7D4F", "tosca": "1ABC9C", "biru": "1F4E79",
    "ungu": "6A4C93", "cokelat": "6B4226", "coklat": "6B4226", "emas": "C9A227", "abu-abu": "6B7280",
    "abu": "6B7280", "hitam": "111111", "putih": "F5F5F5",
}
DEFAULT_ACCENT = "1F4E79"


def luminance(hex6):
    r, g, b = (int(hex6[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def find_color(text):
    text = text.lower()
    for word in sorted(WARNA, key=len, reverse=True):
        if re.search(rf"(?<![a-z]){re.escape(word)}(?![a-z])", text):
            return word, WARNA[word]
    return None, None


def audio_mode(text):
    text = (text or "").lower()
    if "senyap" in text or "tanpa suara" in text:
        return "silent"
    if "musik" in text:
        return "mix"
    if any(word in text for word in ("vo", "suara", "narasi", "narator")):
        return "voice"
    return None


def bangun(intake_path, placeholder_assets=None):
    """Return (profile, perlu_keputusan) for one intake file. Writes nothing and keeps no state."""
    intake = json.loads(read(intake_path))
    if not isinstance(intake, dict) or not intake.get("nama"):
        raise ValueError("Profil intake harus berupa objek JSON dengan bidang nama.")
    decide = []
    word, accent = find_color(str(intake.get("warna", "")))
    if accent is None:
        accent = DEFAULT_ACCENT
        decide.append(f"Warna {intake.get('warna')!r} tidak dikenal. Memakai biru bawaan ({DEFAULT_ACCENT}). Tanyakan warna yang diinginkan dan isi accent dengan kode RGB enam digit.")
    else:
        decide.append(f"Warna {intake.get('warna')!r} diterjemahkan menjadi {accent}. Itu perkiraan umum, bukan warna merek. Konfirmasi dengan pemilik merek.")
    mode = audio_mode(intake.get("audio"))
    if mode is None:
        mode = "silent"
        decide.append(f"Preferensi audio {intake.get('audio')!r} tidak dikenal. Memakai silent. Tanyakan apakah memakai VO, musik, atau senyap.")
    ink = "FFFFFF" if luminance(accent) < 0.5 else "111111"
    decide.append("Font belum dipilih. Memakai Sans (font sistem). Tanyakan apakah ada font merek yang berizin.")
    if placeholder_assets:
        decide.append("Aset di profil adalah gambar polos placeholder buatan alat. Ganti dengan aset sendiri dan perbarui rights.json.")
    else:
        decide.append("Belum ada aset visual. Tambahkan berkas ke assets dan catat hak tiap aset di rights.json.")
    if intake.get("logo"):
        decide.append(f"Logo ({intake['logo']}) tercatat di intake tetapi belum dipakai oleh render. Putuskan penempatannya.")
    else:
        decide.append("Logo belum ada. Tidak dibuatkan.")
    profile = dict(nama=intake["nama"], assets=dict(placeholder_assets or {}), audio_mode=mode, ink=ink, accent=accent,
                   font="Sans",
                   intake={k: intake.get(k) for k in ("tujuan", "audiens", "kanal", "tone", "media", "klaim", "kpi", "approval")})
    return profile, decide


def dari_intake(intake_path, folder):
    target = Path(folder) / "profil" / "profile.json"
    if target.exists():
        raise ValueError("profil/profile.json sudah ada di folder itu. Pilih folder baru agar profil lama tidak tertimpa.")
    profile, decide = bangun(intake_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rights = Path(folder) / "rights.json"
    if not rights.exists():  # an empty ledger for this brand only, never copied from another project
        rights.write_text(json.dumps(dict(versi=1, aset={}), indent=2) + "\n", encoding="utf-8")
    return dict(profil=str(target.resolve()), isi=profile, perlu_keputusan=decide, rights=str(rights.resolve()))
