"""Production variants: one timeline, another brand. The picture must follow the brand profile only."""
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mof import starter

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")


def compose(project, output, brand_folder):
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "mof", "compose", str(project), str(output), "--format", "portrait",
         "--brand", str(Path(brand_folder) / "profil" / "profile.json"),
         "--direction", str(Path(brand_folder) / "arah" / "dasar.json")],
        capture_output=True, encoding="utf-8", cwd=ROOT)
    return proc.returncode, proc.stdout + proc.stderr  # errors go to stdout as JSON, warnings to stderr


def frame_hash(video, number):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"select=eq(n\\,{number})", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return hashlib.sha256(raw).hexdigest() if raw else None


@MEDIA
class VariantFromOneTimeline(unittest.TestCase):
    def test_picture_follows_the_brand_profile_not_the_project_folder(self):
        with tempfile.TemporaryDirectory(prefix="varian ") as tmp:
            tmp = Path(tmp)
            texts = ["Satu", "Dua"]
            starter.baru(tmp / "a", texts, seconds=1, fps=10, intake=EXAMPLES / "brand-kebun.json")
            starter.baru(tmp / "b", texts, seconds=1, fps=10, intake=EXAMPLES / "brand-literasi.json")
            a_on_a, b_on_a, b_on_b = tmp / "a_on_a.mp4", tmp / "b_on_a.mp4", tmp / "b_on_b.mp4"
            for project, brand, out in ((tmp / "a", tmp / "a", a_on_a), (tmp / "a", tmp / "b", b_on_a),
                                        (tmp / "b", tmp / "b", b_on_b)):
                code, err = compose(project / "project.json", out, brand)
                self.assertEqual(code, 0, err)
            frames = {name: frame_hash(path, 5) for name, path in (("a_on_a", a_on_a), ("b_on_a", b_on_a), ("b_on_b", b_on_b))}
            self.assertTrue(all(frames.values()), frames)
            self.assertEqual(frames["b_on_a"], frames["b_on_b"])  # brand B's picture, whichever project folder held the timeline
            self.assertNotEqual(frames["b_on_a"], frames["a_on_a"])  # nothing of brand A's look carried over

    def test_brand_without_the_asset_role_is_refused_not_filled_from_another_brand(self):
        with tempfile.TemporaryDirectory(prefix="varian ") as tmp:
            tmp = Path(tmp)
            starter.baru(tmp / "a", ["Satu", "Dua"], seconds=1, fps=10, intake=EXAMPLES / "brand-kebun.json")
            starter.baru(tmp / "c", ["Satu"], seconds=1, fps=10, intake=EXAMPLES / "brand-literasi.json")  # only role latar1
            code, err = compose(tmp / "a" / "project.json", tmp / "out.mp4", tmp / "c")
            self.assertNotEqual(code, 0)
            self.assertIn("latar2", err)
            self.assertFalse((tmp / "out.mp4").exists())


if __name__ == "__main__":
    unittest.main()
