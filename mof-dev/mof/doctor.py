import json
import os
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


def browser_state():
    """Look for a Chromium executable without launching it or reading a user profile."""
    names = ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable",
             "chrome", "chrome-headless-shell", "msedge", "microsoft-edge")
    name = next((candidate for candidate in names if shutil.which(candidate)), None)
    paths = []
    if not name and sys.platform == "win32":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            if os.environ.get(key):
                for relative in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe",
                                 "Chromium/Application/chrome.exe"):
                    paths.append(Path(os.environ[key]) / relative)
    elif not name and sys.platform == "darwin":
        for folder in (Path("/Applications"), Path.home() / "Applications"):
            for app in ("Google Chrome", "Chromium", "Microsoft Edge"):
                paths.append(folder / (app + ".app") / "Contents/MacOS" / app)
    installed = next((p for p in paths if p.is_file() and os.access(p, os.X_OK)), None)
    return {"binary_di_PATH": name, "binary": name or (installed.name if installed else None),
            "sumber": "PATH" if name else ("lokasi standar" if installed else None),
            "uji_peluncuran": "belum diuji"}


def doctor(task, project):
    project = Path(project)
    required = {"editorial": (), "video": ("ffmpeg", "ffprobe"), "remotion": ("node", "npm")}[task]
    tools = {name: probe(name) if name in required else {"status": "tidak diperlukan"}
             for name in ("node", "npm", "ffmpeg", "ffprobe")}
    report = dict(tugas=task, os=sys.platform, python=sys.version.split()[0],
                  konteks="Proses Python saat ini", alat=tools)
    advice = "Lanjutkan dengan pertanyaan editorial dan sumber yang tersedia."
    if task == "video":
        advice = ("Alat video terdeteksi; coba preview singkat sesuai brief dengan alat yang ada. "
                  "Uji klip sumber bila relevan. Kemampuan render belum diuji; conformance penuh hanya untuk investigasi teknis.")
        if any(tools[name]["status"] != "tersedia" for name in required):
            advice = ("Pakai alat produksi lain yang tersedia atau siapkan handoff. Jika FFmpeg diperlukan, "
                      "lihat https://ffmpeg.org/download.html dan minta izin sebelum memasang di lingkungan eksekusi yang dipilih.")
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
        report["browser"] = browser_state()
        report["render"] = "belum diuji"
        advice = "Periksa prasyarat di https://www.remotion.dev/docs/ dan izin instalasi serta biaya lisensi tim. Alternatifnya siapkan handoff. Setelah setup uji satu frame."
    report["berikutnya"] = advice
    return report
