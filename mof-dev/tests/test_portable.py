import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from mof import starter
from mof.audio import stream

ROOT = Path(__file__).resolve().parents[1]
MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")


def cli(*args, env=None):
    proc = subprocess.run([sys.executable, "-B", "-m", "mof", *map(str, args)], capture_output=True,
                          encoding="utf-8", cwd=ROOT, env=env)
    return proc.returncode, (json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else proc.stdout)


def parts(folder):
    return folder / "project.json", folder / "profil/profile.json", folder / "arah/dasar.json"


class Portable(unittest.TestCase):
    def test_source_stays_python39_compatible(self):
        for path in [*(ROOT / "mof").glob("*.py"), *(ROOT / "tests").glob("*.py")]:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 9))

    @MEDIA
    def test_unicode_paths_and_hostile_caption(self):
        captions = ['Kopi Tubruk: “hemat” 100% — Rp12.500 \'ya\' \\ & %{pts}', "Ünïcode ñandú, café"]
        with tempfile.TemporaryDirectory(prefix="uji äñ spasi ") as tmp:
            folder = Path(tmp) / "proyék ünïcode"
            starter.baru(folder, captions, seconds=1, fps=10)
            project, brand, style = parts(folder)
            out = Path(tmp) / "keluaran ñ.mp4"
            code, report = cli("compose", project, out, "--format", "portrait", "--brand", brand,
                               "--direction", style, "--preview", 0, 20)
            self.assertEqual(code, 0, report)
            self.assertEqual(stream(out, "V")["nb_frames"], "20")
            code, pack = cli("paket", project, Path(tmp) / "paket ü", "--brand", brand, "--direction", style)
            self.assertEqual((code, pack["warnings"]), (0, []))
            with zipfile.ZipFile(pack["zip"]) as z:
                self.assertFalse([n for n in z.namelist() if "\\" in n])
            handoff = (Path(tmp) / "paket ü/HANDOFF.md").read_text(encoding="utf-8")
            self.assertIn("%{pts}", handoff)

    @MEDIA
    def test_manifest_with_windows_line_endings_restores(self):
        with tempfile.TemporaryDirectory(prefix="crlf ") as tmp:
            root = Path(tmp)
            starter.baru(root / "p", ["Satu"], seconds=1, fps=10)
            project, brand, style = parts(root / "p")
            pack = starter.paket(project, brand, style, root / "paket")
            for label, ending in (("crlf", b"\r\n"), ("lf", b"\n"), ("kosong", b"\n\n")):
                converted = root / f"{label}.zip"
                with zipfile.ZipFile(pack["zip"]) as src, zipfile.ZipFile(converted, "w") as dst:
                    for item in src.infolist():
                        data = src.read(item)
                        if item.filename == "MANIFEST.sha256":
                            data = data.replace(b"\r\n", b"\n").replace(b"\n", ending)
                        dst.writestr(item.filename, data)
                self.assertTrue(starter.pulih(converted, root / f"pulih-{label}")["verified"], label)

    @MEDIA
    def test_beginner_errors_are_actionable(self):
        with tempfile.TemporaryDirectory(prefix="galat ") as tmp:
            root = Path(tmp)
            starter.baru(root / "p", ["Satu"], seconds=1, fps=10)
            project, brand, style = parts(root / "p")
            flags = ("--format", "landscape", "--brand", brand, "--direction", style, "--preview", 0, 5)
            ok = root / "ada.mp4"
            self.assertEqual(cli("compose", project, ok, *flags)[0], 0)
            _, err = cli("compose", project, ok, *flags)
            self.assertIn("sudah ada", err["error"])
            _, err = cli("compose", project, root / "x.mov", *flags)
            self.assertIn(".mp4", err["error"])
            _, err = cli("compose", root / "tidak-ada.json", root / "y.mp4", *flags)
            self.assertTrue(err["error"].startswith("Timeline tidak valid."), err)
            self.assertNotIn("{'location'", err["error"])
            _, err = cli("pulih", project, root / "pl")
            self.assertIn("ZIP", err["error"])
            self.assertFalse((root / "pl").exists())
            empty = root / "kosong"
            empty.mkdir()
            env = dict(os.environ, PATH=str(empty))
            code, err = cli("compose", project, root / "z.mp4", *flags, env=env)
            self.assertEqual(code, 1)
            self.assertIn("tidak ditemukan di PATH", err["error"])
            self.assertIn("doctor", err["error"])
            profile = json.loads(brand.read_text(encoding="utf-8"))
            profile["fonts"] = {"Sans": "tidak-ada-sama-sekali.ttf"}
            bad = brand.with_name("font.json")
            bad.write_text(json.dumps(profile), encoding="utf-8")
            env = dict(os.environ, MOF_FONT_DIR=str(empty))
            _, err = cli("compose", project, root / "w.mp4", "--format", "landscape", "--brand", bad,
                         "--direction", style, "--preview", 0, 5, env=env)
            self.assertIn("MOF_FONT_DIR", err["error"])


if __name__ == "__main__":
    unittest.main()
