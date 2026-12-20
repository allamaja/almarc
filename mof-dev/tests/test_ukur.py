import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mof import starter

ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    proc = subprocess.run([sys.executable, "-B", "-m", "mof", *map(str, args)], capture_output=True,
                          encoding="utf-8", cwd=ROOT)
    return proc.returncode, json.loads(proc.stdout)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")
class Ukur(unittest.TestCase):
    def test_duration_and_target(self):
        with tempfile.TemporaryDirectory(prefix="ukur ") as tmp:
            starter.baru(Path(tmp) / "p", ["Satu", "Dua"], seconds=1, fps=10)
            vo = Path(tmp) / "p/vo.wav"
            code, out = cli("ukur", vo)
            self.assertEqual(code, 0)
            self.assertAlmostEqual(out["files"][0]["duration_seconds"], 2.0, places=2)
            self.assertEqual(out["files"][0]["streams"][0]["type"], "audio")
            self.assertNotIn("status", out["files"][0])
            for target, status in (("2", "sama"), ("1.5", "lebih-panjang"), ("3", "lebih-pendek")):
                _, out = cli("ukur", vo, "--target", target)
                self.assertEqual(out["files"][0]["status"], status, target)
            _, out = cli("ukur", vo, "--target", "1.5")
            self.assertAlmostEqual(out["files"][0]["selisih_detik"], 0.5, places=2)

    def test_missing_and_non_media(self):
        with tempfile.TemporaryDirectory(prefix="ukur ") as tmp:
            code, out = cli("ukur", Path(tmp) / "tidak-ada.wav")
            self.assertEqual(code, 1)
            self.assertIn("tidak ditemukan", out["error"])
            text = Path(tmp) / "teks.wav"
            text.write_text("bukan audio", encoding="utf-8")
            code, out = cli("ukur", text)
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
