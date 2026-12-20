import hashlib
import json
import wave
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mof import starter
from mof.ukur import pause_review

ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    proc = subprocess.run([sys.executable, "-B", "-m", "mof", *map(str, args)], capture_output=True,
                          encoding="utf-8", cwd=ROOT)
    return proc.returncode, json.loads(proc.stdout)


class PauseGuards(unittest.TestCase):
    def test_ambiguous_timing_or_stream_choice_skips_decode(self):
        video = {"codec_type": "video"}
        audio = {"codec_type": "audio", "duration": "5", "start_time": "0"}
        for streams, status in [
            ([video], "no_audio"),
            ([audio, audio], "multiple_audio_streams"),
            ([video, dict(audio, start_time="1")], "review_stream_timing"),
            ([video, dict(audio, duration="4")], "review_stream_timing"),
            ([video, {"codec_type": "audio"}], "review_stream_timing"),
        ]:
            with self.subTest(status=status):
                info = {"format": {"start_time": "0"}, "streams": streams}
                result = pause_review("unused", info, 5, 0.25)
                self.assertEqual(result["status"], status)
                self.assertIsNone(result["suggested_range"])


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

    def test_pauses_are_opt_in_and_recommend_only_edges(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.wav"
            def write(parts):
                with wave.open(str(path), "wb") as audio:
                    audio.setparams((1, 2, 8000, 0, "NONE", ""))
                    for sample, seconds in parts:
                        audio.writeframes(sample * int(seconds * 8000))

            quiet, signal = bytes(2), (3000).to_bytes(2, "little")
            write([(quiet, 1), (signal, 1), (quiet, 0.75), (signal, 1), (quiet, 1.25)])
            original = hashlib.sha256(path.read_bytes()).digest()
            _, plain = cli("ukur", path)
            self.assertNotIn("pause_review", plain["files"][0])
            code, measured = cli("ukur", path, "--jeda", "0.25")
            self.assertEqual(code, 0)
            review = measured["files"][0]["pause_review"]
            self.assertEqual(review["pauses"], [[0, 1], [2, 2.75], [3.75, 5]])
            self.assertEqual(review["suggested_range"], {"in_seconds": 0.75, "out_seconds": 4})
            self.assertEqual(hashlib.sha256(path.read_bytes()).digest(), original)
            for parts, status in [([(quiet, 1)], "all_quiet"), ([(signal, 1)], "no_edge_change")]:
                write(parts)
                _, out = cli("ukur", path, "--jeda", "0")
                self.assertEqual(out["files"][0]["pause_review"]["status"], status)
                self.assertIsNone(out["files"][0]["pause_review"]["suggested_range"])
            for value in ("-1", "nan", "inf"):
                self.assertEqual(cli("ukur", path, "--jeda", value)[0], 1)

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
