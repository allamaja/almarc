"""Crop focus: a shot's own focus wins over the direction's camera.focus, which is only the default."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mof import starter
from mof.composition import shot_focus

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")


def focus(*args):
    return tuple(float(v) for v in shot_focus(*args))  # shot_focus returns exact fractions


class ShotFocus(unittest.TestCase):
    direction = {"camera": {"focus": [0.46, 0.52]}}

    def test_direction_is_the_default_for_a_shot_without_its_own_focus(self):
        self.assertEqual(focus(self.direction, {}, "portrait"), (0.46, 0.52))

    def test_the_shot_wins_over_the_direction(self):
        shot = {"focus": {"portrait": [0.1, 0.2]}}
        self.assertEqual(focus(self.direction, shot, "portrait"), (0.1, 0.2))

    def test_focus_for_another_orientation_does_not_apply(self):
        shot = {"focus": {"landscape": [0.9, 0.9]}}
        self.assertEqual(focus(self.direction, shot, "portrait"), (0.46, 0.52))

    def test_centre_without_direction_or_shot_focus(self):
        self.assertEqual(focus({}, {}, "portrait"), (0.5, 0.5))

    def test_out_of_range_focus_is_refused_wherever_it_comes_from(self):
        with self.assertRaises(ValueError):
            shot_focus(self.direction, {"focus": {"portrait": [1.2, 0.5]}}, "portrait")
        with self.assertRaises(ValueError):
            shot_focus({"camera": {"focus": [0.5, -0.1]}}, {}, "portrait")


def mean_rgb(video, number):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"select=eq(n\\,{number}),scale=1:1",
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return tuple(raw)


@MEDIA
class RenderedCrop(unittest.TestCase):
    def test_per_shot_focus_moves_the_crop_with_the_default_direction(self):
        with tempfile.TemporaryDirectory(prefix="fokus ") as tmp:
            tmp = Path(tmp)
            starter.baru(tmp / "p", ["Satu"], seconds=1, fps=10, intake=EXAMPLES / "brand-kebun.json")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:s=640x720", "-f", "lavfi",
                            "-i", "color=blue:s=640x720", "-filter_complex", "hstack", "-frames:v", "1",
                            str(tmp / "p" / "lebar.png")], check=True)
            self.assertIn("focus", json.loads((tmp / "p/arah/dasar.json").read_text(encoding="utf-8"))["camera"])
            colours = {}
            for name, focus in (("kiri", [0, 0.5]), ("kanan", [1, 0.5])):
                project = json.loads((tmp / "p/project.json").read_text(encoding="utf-8"))
                project["shots"] = [{"id": "s1", "start": 0, "end": project["duration"], "kind": "photo",
                                     "asset": "lebar.png", "focus": {"portrait": focus}}]
                (tmp / "p" / f"{name}.json").write_text(json.dumps(project), encoding="utf-8")
                out = tmp / f"{name}.mp4"
                proc = subprocess.run(
                    [sys.executable, "-B", "-m", "mof", "compose", str(tmp / "p" / f"{name}.json"), str(out),
                     "--format", "portrait", "--brand", str(tmp / "p/profil/profile.json"),
                     "--direction", str(tmp / "p/arah/dasar.json")], capture_output=True, encoding="utf-8", cwd=ROOT)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                colours[name] = mean_rgb(out, 3)
            self.assertGreater(colours["kiri"][0], 200)   # left half of the photo: red
            self.assertLess(colours["kiri"][2], 60)
            self.assertGreater(colours["kanan"][2], 200)  # right half of the photo: blue
            self.assertLess(colours["kanan"][0], 60)


if __name__ == "__main__":
    unittest.main()
