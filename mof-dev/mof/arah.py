"""Visual direction presets and a small, written rule set that suggests one from an intake profile.

The rules look at the channel and a few words in the intake. They say nothing about artistic quality: they
only pick a sensible starting point and explain why. The user or a person with taste has the final word.
"""
import json
import shutil
from pathlib import Path

from .validation import read

PRESETS = Path(__file__).resolve().parents[1] / "presets" / "arah"
META = {
    "dasar": dict(deskripsi="Teks di kiri bawah, tanpa gerak, warna apa adanya. Titik awal netral.", butuh_gerak=False),
    "gerak-halus": dict(deskripsi="Zoom perlahan dan fokus bergeser selama tiap shot, caption muncul perlahan. Cocok untuk video pendek.",
                        butuh_gerak=True),
    "dokumenter": dict(deskripsi="Bidang lebar, saturasi rendah, teks kecil di bawah. Memberi ruang untuk menjelajahi foto.",
                       butuh_gerak=False),
    "poster": dict(deskripsi="Crop rapat, kontras tinggi, teks besar di atas. Menonjolkan satu pesan.", butuh_gerak=False),
    "catatan-lapangan": dict(deskripsi="Warna redup dan huruf monospace bergaya catatan observasi. Teks kecil perlu diuji baca.",
                             butuh_gerak=False),
}
GAMBAR = ("poster", "gambar", "flyer", "banner", "feed", "carousel")
VIDEO = ("video", "vertikal", "reel", "tiktok", "instagram", "shorts", "story", "youtube")
EDUKASI = ("edukasi", "praktis", "panduan", "kelas", "tutorial", "belajar")
CERITA = ("hangat", "emosional", "cerita", "dokumenter", "haru", "inspiratif")
QUESTIONS = [
    dict(tanya="Mau terasa seperti apa: hangat dan bercerita, praktis dan jelas, atau tegas dan menarik perhatian?",
         pilihan={"hangat dan bercerita": "dokumenter", "praktis dan jelas": "catatan-lapangan",
                  "tegas dan menarik perhatian": "poster"}),
    dict(tanya="Apakah gambarnya perlu bergerak halus (zoom perlahan), atau diam saja?",
         pilihan={"bergerak halus": "gerak-halus", "diam saja": "dasar"}),
    dict(tanya="Ada referensi gaya yang pernah disetujui? Kalau ada, kirim contohnya dan kita mulai dari situ.", pilihan={}),
]


def daftar():
    out = []
    for name, meta in META.items():
        data = json.loads((PRESETS / f"{name}.json").read_text(encoding="utf-8-sig"))
        out.append(dict(preset=name, deskripsi=meta["deskripsi"], butuh_gerak=meta["butuh_gerak"],
                        backend="remotion (gerak) atau ffmpeg (tanpa gerak)" if meta["butuh_gerak"] else "ffmpeg atau remotion",
                        keluarga_font=data.get("type", {}).get("font"), karakter=bool(data.get("show_character"))))
    return dict(preset=out, catatan="Keluarga font diselesaikan oleh pemetaan fonts di profil. Tanpa pemetaan, font sistem dipakai.")


def pilih(intake_path, env=None):
    from . import lingkungan
    env = env or lingkungan.laporan()
    intake = json.loads(read(intake_path))
    kanal = str(intake.get("kanal", "")).lower()
    gaya = " ".join(str(intake.get(k, "")) for k in ("tone", "tujuan")).lower()
    if any(word in kanal for word in GAMBAR):
        main = ("poster", "Aturan 1: kanal berupa gambar diam, jadi pesan harus terbaca cepat dalam satu bingkai.")
    elif any(word in kanal for word in VIDEO):
        main = ("gerak-halus", "Aturan 2: kanal berupa video pendek, jadi gerak halus membuat gambar diam terasa hidup.")
    else:
        main = ("dasar", "Aturan 5: kanal tidak dikenali, jadi mulai dari titik awal netral.")
    extra = []
    if any(word in gaya for word in EDUKASI):
        extra.append(("catatan-lapangan", "Aturan 3: tujuan atau tone bersifat edukatif atau praktis."))
    if any(word in gaya for word in CERITA):
        extra.append(("dokumenter", "Aturan 4: tone hangat atau bercerita."))
    extra.append(("dasar", "Titik awal netral sebagai pembanding."))
    extra.append(("poster", "Pembanding yang menonjolkan satu pesan."))
    seen = {main[0]}
    alternatif = []
    for name, why in extra:
        if name not in seen and len(alternatif) < 2:
            seen.add(name)
            alternatif.append(name_item(name, why))
    result = dict(merek=intake.get("nama"), rekomendasi=name_item(*main), alternatif=alternatif,
                  pertanyaan_terpandu=QUESTIONS,
                  catatan="Ini pilihan berbasis aturan tertulis, bukan penilaian artistik. Tampilkan satu frame contoh sebelum memutuskan.")
    if META[main[0]]["butuh_gerak"] and "remotion" not in env["bisa"]:
        result["peringatan_lingkungan"] = ("Preset ini meminta gerak, tetapi Remotion belum siap di komputer ini, jadi hasil render akan "
                                           "diam (backend ffmpeg memberi peringatan, tidak menampilkan gerak). Katakan ini kepada pengguna "
                                           "sebelum render, lalu tawarkan: lanjut tanpa gerak, atau pasang Remotion dengan persetujuan "
                                           "(`mof lingkungan`).")
    return result


def name_item(name, why):
    return dict(preset=name, alasan=why, butuh_gerak=META[name]["butuh_gerak"])


def simpan(name, target):
    if name not in META:
        raise ValueError(f"Preset {name!r} tidak dikenal. Tersedia: {', '.join(META)}.")
    target = Path(target)
    if target.exists():
        raise ValueError(f"{target.name} sudah ada. Pilih nama berkas baru.")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(PRESETS / f"{name}.json", target)
    return str(target.resolve())
