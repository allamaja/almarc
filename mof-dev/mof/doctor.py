import json
import shutil
import subprocess
import sys
from pathlib import Path


def probe(name):
    executable = shutil.which(name)
    if not executable:
        return {"status": "tidak ada"}
    try:
        result = subprocess.run(
            [executable, "-version" if name.startswith("ff") else "--version"],
            capture_output=True, text=True, errors="replace", timeout=3, check=False,
        )
        if result.returncode == 0 and result.stdout.strip():
            return {"status": "tersedia", "versi": result.stdout.splitlines()[0][:120]}
    except (OSError, subprocess.TimeoutExpired):
        pass
    return {"status": "tidak dapat diperiksa"}


def doctor(task, project):
    project = Path(project)
    required = {"editorial": (), "video": ("ffmpeg", "ffprobe"), "remotion": ("node", "npm")}[task]
    tools = {name: probe(name) if name in required else {"status": "tidak diperlukan"}
             for name in ("node", "npm", "ffmpeg", "ffprobe")}
    report = dict(tugas=task, os=sys.platform, python=sys.version.split()[0],
                  konteks="Proses Python saat ini", alat=tools)
    advice = "Lanjutkan dengan pertanyaan editorial dan sumber yang tersedia."
    if task == "video":
        advice = "Uji satu klip lokal dengan ffprobe sebelum QC."
        if any(tools[name]["status"] != "tersedia" for name in required):
            advice = "Periksa FFmpeg di https://ffmpeg.org/download.html dengan izin pengelola perangkat. Alat gratis. Alternatifnya serahkan klip untuk QC. Setelah setup jalankan doctor lagi."
    if task == "remotion":
        manifest = project / "package.json"
        try:
            data = json.loads(manifest.read_text(encoding="utf-8-sig")) if manifest.exists() else {}
            declared = set(data.get("dependencies", {})) | set(data.get("devDependencies", {}))
        except (ValueError, AttributeError, TypeError, OSError):
            declared = None
        report["paket"] = {name: {"dideklarasikan": name in declared if declared is not None else None,
                                  "manifest_lokal_ada": (project/"node_modules"/name/"package.json").is_file()}
                           for name in ("remotion", "@remotion/cli")}
        candidates = ("chrome", "chromium", "chromium-browser", "msedge")
        report["browser"] = {"binary_di_PATH": next((name for name in candidates if shutil.which(name)), None),
                             "uji_peluncuran": "belum diuji"}
        report["render"] = "belum diuji"
        advice = "Periksa prasyarat di https://www.remotion.dev/docs/ dan izin instalasi serta biaya lisensi tim. Alternatifnya siapkan handoff. Setelah setup uji satu frame."
    report["berikutnya"] = advice
    return report
