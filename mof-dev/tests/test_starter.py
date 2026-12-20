import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from mof import starter
from mof.composition import render
from test_composition import hashes

ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    proc = subprocess.run([sys.executable, "-B", "-m", "mof", *map(str, args)],
                          capture_output=True, text=True, cwd=ROOT)
    return proc.returncode, json.loads(proc.stdout)


class Starter(unittest.TestCase):
    def test_new_project_rules(self):
        with tempfile.TemporaryDirectory(prefix="proyek baru ") as tmp:
            folder = Path(tmp) / "p"
            result = starter.baru(folder, ["Satu", "Dua"], seconds=1, fps=10)
            self.assertEqual(result["frames"], 20)
            self.assertIn("project.json", result["files"])
            with self.assertRaises(ValueError):
                starter.baru(folder)
            for bad in ([" "], ["x" * 81], ["a"] * 13):
                with self.assertRaises(ValueError):
                    starter.baru(Path(tmp) / "q", bad)
            self.assertNotIn("Users", (folder / "LANGKAH.md").read_text(encoding="utf-8").replace(tmp, ""))
            self.assertIn("<folder-proyek>", (folder / "LANGKAH.md").read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")
    def test_caption_error_package_and_restore(self):
        with tempfile.TemporaryDirectory(prefix="serah terima ") as tmp:
            root = Path(tmp)
            folder = root / "proyek"
            starter.baru(folder, ["Satu", "Dua"], seconds=1, fps=10)
            project, brand, style = folder / "project.json", folder / "profil/profile.json", folder / "arah/dasar.json"
            code, out = cli("compose", project, root / "tanpa.mp4", "--format", "landscape")
            self.assertEqual(code, 1)
            self.assertIn("--brand", out["error"])
            original = root / "asli.mp4"
            render(project, original, "landscape", brand=brand, direction=style)
            code, report = cli("paket", project, root / "paket", "--brand", brand, "--direction", style)
            self.assertEqual((code, report["warnings"], report["missing"]), (0, [], []))
            handoff = (root / "paket/HANDOFF.md").read_text(encoding="utf-8")
            self.assertNotIn(tmp, handoff)
            self.assertNotIn("Users", handoff)
            code, _ = cli("pulih", root / "paket.zip", root / "pulih")
            self.assertEqual(code, 0)
            restored = root / "dari-pulih.mp4"
            render(root / "pulih/project.json", restored, "landscape", brand=root / "pulih/profil/profile.json",
                   direction=root / "pulih/arah/dasar.json")
            self.assertEqual(hashes(original), hashes(restored))
            # a changed byte must stop the restore and leave no folder or stage behind
            bad = root / "rusak.zip"
            with zipfile.ZipFile(root / "paket.zip") as src, zipfile.ZipFile(bad, "w") as dst:
                for item in src.infolist():
                    data = src.read(item)
                    dst.writestr(item.filename, data + b"x" if item.filename == "vo.wav" else data)
            code, out = cli("pulih", bad, root / "rusak")
            self.assertEqual(code, 1)
            self.assertIn("vo.wav", out["error"])
            self.assertFalse((root / "rusak").exists())
            self.assertEqual([p.name for p in root.glob(".pulih-*")], [])

    def test_privacy_scan_and_unsafe_zip(self):
        with tempfile.TemporaryDirectory(prefix="pindai ") as tmp:
            root = Path(tmp)
            folder = root / "p"
            starter.baru(folder, ["Satu"], seconds=1, fps=10)
            profile = folder / "profil/profile.json"
            data = json.loads(profile.read_text(encoding="utf-8"))
            data["catatan"] = "kontak nama@contoh.id, api_key=abc, C:\\Users\\pemilik\\foto.jpg"
            profile.write_text(json.dumps(data), encoding="utf-8")
            code, report = cli("paket", folder / "project.json", root / "paket", "--brand", profile,
                               "--direction", folder / "arah/dasar.json")
            self.assertEqual(code, 2)
            self.assertEqual({w["jenis"] for w in report["warnings"]},
                             {"kata kunci rahasia", "path lokal", "alamat email"})
            self.assertNotIn("abc", json.dumps(report))
            evil = root / "evil.zip"
            with zipfile.ZipFile(evil, "w") as z:
                z.writestr("../keluar.txt", "x")
            with self.assertRaises(ValueError):
                starter.pulih(evil, root / "tujuan")
            self.assertFalse((root / "keluar.txt").exists())
            self.assertFalse((root / "tujuan").exists())


if __name__ == "__main__":
    unittest.main()
