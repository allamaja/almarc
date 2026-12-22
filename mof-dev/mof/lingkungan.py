"""Read-only report of what this machine can do, and what would need the user's approval to add.

Nothing here installs anything. `perlu_persetujuan` only lists commands for a person to review and run.
"""
import importlib.util
import os
import shutil
import sys
from pathlib import Path

from . import remotion_backend
from .doctor import browser_state

DOWNLOAD_NOTE_REMOTION = ("Paket npm (remotion, @remotion/cli, react, react-dom) dan browser headless yang diunduh Remotion "
                          "saat render pertama. Di workspace pengembang ini browser sekitar 300 MB dan paket @remotion "
                          "sekitar 110 MB. Ukuran di mesin Anda tidak diverifikasi.")
LICENSE_NOTE_REMOTION = ("Remotion gratis untuk individu, organisasi nonprofit, dan perusahaan laba dengan tim sampai tiga orang. "
                         "Selain itu perlu lisensi berbayar (lihat remotion.dev/license). Pastikan entitas Anda memenuhi syarat. "
                         "Ini bukan nasihat hukum.")


def present(name):
    return shutil.which(name) is not None


def remotion_state():
    exe = remotion_backend.BACKEND_DIR / "node_modules" / ".bin" / ("remotion.cmd" if os.name == "nt" else "remotion")
    path_len = len(str(remotion_backend.BACKEND_DIR)) + remotion_backend.BROWSER_SUFFIX
    return dict(terpasang=exe.exists(), panjang_path_browser=path_len,
                path_berisiko=os.name == "nt" and path_len > remotion_backend.WINDOWS_PATH_LIMIT - 10)


def install_commands():
    """Install commands per platform, as text only."""
    plat = sys.platform
    if plat.startswith("win"):
        ffmpeg, node = "winget install Gyan.FFmpeg", "winget install OpenJS.NodeJS.LTS"
    elif plat == "darwin":
        ffmpeg, node = "brew install ffmpeg", "brew install node"
    else:
        ffmpeg, node = "sudo apt install ffmpeg", "sudo apt install nodejs npm"
    return ffmpeg, node


def laporan():
    ffmpeg_cmd, node_cmd = install_commands()
    tools = {name: present(name) for name in ("ffmpeg", "ffprobe", "node", "npm")}
    remotion = remotion_state()
    whisper = importlib.util.find_spec("faster_whisper") is not None
    media = tools["ffmpeg"] and tools["ffprobe"]
    bisa, belum, perlu = [], [], []
    if media:
        bisa.append("ffmpeg")
    else:
        belum.append(dict(item="FFmpeg dan FFprobe", alasan="Diperlukan untuk render, mix audio, dan QC."))
        perlu.append(dict(untuk="FFmpeg", perintah=ffmpeg_cmd, folder="(mana saja)",
                          unduhan="Program FFmpeg dari sumber resmi paket manajer. Periksa ukurannya sebelum memasang.",
                          lisensi="FFmpeg gratis dipakai. Beberapa build berlisensi GPL, yang relevan bila Anda "
                                  "mendistribusikan binernya. Memakainya sendiri tidak mendistribusikannya. Bukan nasihat hukum.",
                          batal="Copot lewat paket manajer yang sama."))
    if media and tools["node"] and remotion["terpasang"]:
        bisa.append("remotion")
    else:
        if not tools["node"]:
            belum.append(dict(item="Node.js", alasan="Diperlukan untuk backend Remotion (gerak kamera dan caption)."))
            perlu.append(dict(untuk="Node.js", perintah=node_cmd, folder="(mana saja)",
                              unduhan="Node.js LTS dari sumber resmi. Periksa ukurannya sebelum memasang.",
                              lisensi="Node.js berlisensi MIT.", batal="Copot lewat paket manajer yang sama."))
        if not remotion["terpasang"]:
            belum.append(dict(item="Remotion di backends/remotion", alasan="Belum dipasang. Adapter Remotion belum tersedia; animasi kustom tetap dapat dipertimbangkan."))
            perlu.append(dict(untuk="Remotion (backend gerak)", perintah="npm install", folder=str(remotion_backend.BACKEND_DIR),
                              unduhan=DOWNLOAD_NOTE_REMOTION, lisensi=LICENSE_NOTE_REMOTION,
                              batal="Hapus folder backends/remotion/node_modules."))
    if remotion["path_berisiko"]:
        belum.append(dict(item="Path folder terlalu panjang untuk Remotion di Windows",
                          alasan=f"Path penuh ke browser sekitar {remotion['panjang_path_browser']} karakter, batas Windows 260. "
                                 "Pindahkan mof-dev ke path pendek seperti C:\\mof."))
    optional = [] if whisper else [dict(item="faster-whisper", alasan="Opsional, hanya untuk `align-id --audio`. Tidak diperlukan untuk produksi biasa.")]
    return dict(os=sys.platform, python=sys.version.split()[0], alat=tools, remotion=remotion, faster_whisper=whisper,
                browser=browser_state(), pillow=importlib.util.find_spec("PIL") is not None,
                hyperframes_di_PATH=present("hyperframes"),
                bisa=bisa, belum=belum, opsional=optional, perlu_persetujuan=perlu,
                catatan="Laporan ini hanya membaca lingkungan Python saat ini; tidak membuktikan render berhasil. Tidak ada yang dipasang. Pilih hanya alat yang diperlukan untuk brief dan minta persetujuan sebelum memasang; daftar ini bukan tugas instalasi.")
