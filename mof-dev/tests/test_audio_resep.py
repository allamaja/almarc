"""The documented simple-audio recipe (docs/audio-sederhana.md) must keep working."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from mof import starter

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
RECIPE = (ROOT / "docs" / "audio-sederhana.md").read_text(encoding="utf-8")
MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, encoding="utf-8").stdout
    return float(out.strip())


def music(target, *args):
    return subprocess.run([sys.executable, "-B", str(EXAMPLES / "audio" / "musik-latar.py"), str(target), *map(str, args)],
                          capture_output=True, encoding="utf-8", cwd=ROOT)


class Music(unittest.TestCase):
    def test_exact_length_deterministic_and_never_overwrites(self):
        with tempfile.TemporaryDirectory(prefix="musik ") as tmp:
            a, b = Path(tmp) / "a.wav", Path(tmp) / "b.wav"
            self.assertEqual(music(a, "--detik", 3).returncode, 0)
            self.assertEqual(music(b, "--detik", 3).returncode, 0)
            with wave.open(str(a)) as w:
                self.assertEqual(w.getframerate(), 44100)
                self.assertAlmostEqual(w.getnframes() / w.getframerate(), 3.0, places=2)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            again = music(a, "--detik", 3)
            self.assertNotEqual(again.returncode, 0)
            self.assertIn("sudah ada", again.stderr + again.stdout)

    def test_out_of_range_values_are_refused(self):
        with tempfile.TemporaryDirectory(prefix="musik ") as tmp:
            self.assertNotEqual(music(Path(tmp) / "x.wav", "--bpm", 10).returncode, 0)
            self.assertNotEqual(music(Path(tmp) / "y.wav", "--detik", 500).returncode, 0)


@MEDIA
class Recipe(unittest.TestCase):
    def test_documented_ffmpeg_commands_build_the_stem_and_compose_mixes_it(self):
        commands = re.findall(r"```sh\n(ffmpeg .*?)```", RECIPE, re.S)
        lines = [line for block in commands for line in block.strip().splitlines()]
        self.assertGreaterEqual(len(lines), 4)  # three effects and the placement command
        with tempfile.TemporaryDirectory(prefix="resep audio ") as tmp:
            folder = Path(tmp) / "p"
            starter.baru(folder, ["Satu", "Dua"], seconds=5, fps=10, intake=EXAMPLES / "brand-kebun.json")  # 10 s
            for line in lines:
                args = re.findall(r'"[^"]*"|\S+', line)
                args = [a.strip('"') for a in args]
                proc = subprocess.run(args, cwd=folder, capture_output=True, encoding="utf-8")
                self.assertEqual(proc.returncode, 0, line + proc.stderr)
            self.assertAlmostEqual(duration(folder / "sfx.wav"), 10.0, places=1)
            self.assertEqual(music(folder / "musik.wav", "--detik", 10).returncode, 0)
            project = json.loads((folder / "project.json").read_text(encoding="utf-8"))
            project["audio"].update(sfx="sfx.wav", music="musik.wav")
            (folder / "project.json").write_text(json.dumps(project), encoding="utf-8")
            profile = json.loads((folder / "profil/profile.json").read_text(encoding="utf-8"))
            profile["audio_mode"] = "mix"
            (folder / "profil/profile.json").write_text(json.dumps(profile), encoding="utf-8")
            out = Path(tmp) / "hasil.mp4"
            proc = subprocess.run(
                [sys.executable, "-B", "-m", "mof", "compose", str(folder / "project.json"), str(out), "--format",
                 "portrait", "--brand", str(folder / "profil/profile.json"), "--direction", str(folder / "arah/dasar.json")],
                capture_output=True, encoding="utf-8", cwd=ROOT)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(sorted(report["audio"]["stems"]), ["music", "sfx", "vo"])
            self.assertEqual(report["audio"]["ducked"], ["music"])
            self.assertAlmostEqual(float(report["audio"]["final"]["lufs"]), -15, delta=1.0)


if __name__ == "__main__":
    unittest.main()
