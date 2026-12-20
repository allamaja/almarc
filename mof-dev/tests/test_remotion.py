import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mof import backend, conformance, remotion_backend, starter
from mof.conformance import validate_schema, load_schema, motion_score

ROOT = Path(__file__).resolve().parents[1]
MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")
HAS_REMOTION = (remotion_backend.BACKEND_DIR / "node_modules" / ".bin").is_dir() and shutil.which("node") is not None
REMOTION = unittest.skipUnless(HAS_REMOTION, "Perlu Node dan Remotion terpasang di backends/remotion (npm install)")


def parts(folder):
    return folder / "project.json", folder / "profil/profile.json", folder / "arah/dasar.json"


class Registry(unittest.TestCase):
    def test_capabilities_valid_and_honest_about_inputs(self):
        caps = backend.get("remotion").capabilities
        self.assertEqual(validate_schema(caps, load_schema("capabilities")), [])
        self.assertEqual(caps["inputs"], ["photo"])
        self.assertIn("camera-drift", caps["motion"])
        self.assertEqual(backend.get("ffmpeg").capabilities["motion"], [])

    def test_no_private_brand_in_remotion_source(self):
        text = "".join(p.read_text(encoding="utf-8").lower() for p in (ROOT / "backends/remotion").rglob("*")
                       if p.is_file() and p.suffix in (".ts", ".tsx", ".json") and "node_modules" not in p.parts)
        # Fictional brand markers must stay outside the generic adapter.
        for word in ("example studio amber", "example studio teal", "example studio violet"):
            self.assertNotIn(word, text)

    def test_caption_wrapping_keeps_words_and_fits_the_limit(self):
        from mof.creative import CHAR_WIDTH, wrap_caption
        size, width, x = 107, 1080, 0.055
        limit = int(width * (1 - 2 * x) / (size * CHAR_WIDTH))
        for text in ("Pendek", "Dimulai dari satu kotak kecil", "Ikut sedekah Jumat ini bersama kami setiap pekan"):
            wrapped = wrap_caption(text, size, width, x)
            self.assertEqual(wrapped.split(), text.split())
            self.assertTrue(all(len(line) <= limit for line in wrapped.split("\n")), wrapped)
        self.assertEqual(wrap_caption("Pendek", size, width, x), "Pendek")
        self.assertEqual(wrap_caption("Baris satu\nBaris dua", size, width, x).count("\n"), 1 + (
            len(wrap_caption("Baris satu", size, width, x).split("\n")) - 1
            + len(wrap_caption("Baris dua", size, width, x).split("\n")) - 1))
        self.assertEqual(wrap_caption("Superkalifragilistikekspialidosius", size, width, x),
                         "Superkalifragilistikekspialidosius")  # a single long word stays whole

    def test_caption_file_has_no_carriage_return(self):
        from mof.creative import design_filters
        direction = {"type": {"size": 0.056, "position": [0.055, 0.79]}}
        brand = {"font": "Sans", "ink": "FFFFFF", "accent": "1F4E79"}
        with tempfile.TemporaryDirectory(prefix="caption ") as tmp:
            design_filters(direction, brand, {"caption": "Dimulai dari satu kotak kecil"}, 1080, 1920, Path(tmp))
            raw = (Path(tmp) / "caption.txt").read_bytes()
        self.assertNotIn(b"\r", raw)
        self.assertGreater(raw.count(b"\n"), 0)

    def test_long_windows_path_failure_explains_itself(self):
        failure = mock.Mock(returncode=1, stdout="", stderr="Error: spawn X\\chrome-headless-shell.exe ENOENT")
        long_dir = Path("C:/" + "d" * 150)
        for name, folder, expected in (("nt", long_dir, True), ("nt", Path("C:/mof"), False), ("posix", long_dir, False)):
            with mock.patch.object(remotion_backend, "cli", return_value=Path("remotion")), \
                    mock.patch.object(remotion_backend.subprocess, "run", return_value=failure), \
                    mock.patch.object(remotion_backend, "BACKEND_DIR", folder), \
                    mock.patch.object(remotion_backend.os, "name", name):
                with self.assertRaises(ValueError) as caught:
                    remotion_backend.run("render")
            self.assertEqual("PETUNJUK" in str(caught.exception), expected, (name, str(folder)))

    def test_missing_install_message(self):
        with tempfile.TemporaryDirectory(prefix="tanpa remotion ") as tmp:
            with mock.patch.object(remotion_backend, "BACKEND_DIR", Path(tmp)):
                with self.assertRaises(ValueError) as caught:
                    remotion_backend.cli()
        self.assertIn("npm install", str(caught.exception))


@MEDIA
class RemotionBackend(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="uji remotion ")
        self.root = Path(self.tmp.name)
        starter.baru(self.root / "p", ["Satu", "Dua"], seconds=1, fps=10, texture=True)
        self.project, self.brand, self.style = parts(self.root / "p")

    def tearDown(self):
        self.tmp.cleanup()

    def test_footage_and_fractional_fps_are_refused_before_rendering(self):
        data = json.loads(self.project.read_text(encoding="utf-8"))
        data["shots"][0]["kind"] = "footage"
        bad = self.root / "p/footage.json"
        bad.write_text(json.dumps(data), encoding="utf-8")
        with mock.patch.object(remotion_backend, "ensure_bundle", side_effect=AssertionError("tidak boleh membundel")):
            with self.assertRaises(AssertionError):
                backend.get("remotion").render(bad, self.root / "a.mp4", "landscape", False, None, self.brand, self.style)
        data["fps"] = "30000/1001"
        data["shots"][0]["kind"] = "photo"
        frac = self.root / "p/frac.json"
        frac.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ValueError) as caught:
            backend.get("remotion").render(frac, self.root / "b.mp4", "landscape", False, None, self.brand, self.style)
        self.assertIn("bulat", str(caught.exception))

    def test_invalid_motion_values_are_rejected_by_every_backend(self):
        direction = json.loads(self.style.read_text(encoding="utf-8"))
        direction["camera"]["drift"] = {"zoom_to": 9}
        bad = self.root / "p/arah/salah.json"
        bad.write_text(json.dumps(direction), encoding="utf-8")
        for name in ("ffmpeg", "remotion"):
            with self.assertRaises(ValueError, msg=name):
                backend.get(name).render(self.project, self.root / f"{name}.mp4", "landscape", False, (0, 4),
                                         self.brand, bad)
        direction["camera"]["drift"] = {"zoom_to": 1.2}
        direction["type"]["reveal"] = "terbang"
        bad.write_text(json.dumps(direction), encoding="utf-8")
        with self.assertRaises(ValueError):
            backend.get("ffmpeg").render(self.project, self.root / "x.mp4", "landscape", False, (0, 4), self.brand, bad)

    def test_ffmpeg_warns_and_stays_still_when_motion_is_requested(self):
        direction = json.loads(self.style.read_text(encoding="utf-8"))
        direction["camera"]["drift"] = {"zoom_to": 1.3}
        direction["type"]["reveal"] = "fade"
        moving = self.root / "p/arah/gerak.json"
        moving.write_text(json.dumps(direction), encoding="utf-8")
        out = self.root / "f.mp4"
        report = backend.get("ffmpeg").render(self.project, out, "landscape", False, (0, 8), self.brand, moving)
        flagged = {w["asset"] for w in report["warnings"] if w["code"] == "fitur-tidak-didukung"}
        self.assertEqual(flagged, {"camera-drift", "caption-fade"})
        # A still picture is not exactly 0 after lossy encoding, but orders of magnitude below the threshold.
        self.assertLess(motion_score(out), conformance.MOTION_MIN / 100)

    @REMOTION
    def test_remotion_conforms(self):
        self.assertEqual(conformance.check(backend.get("remotion"), self.root / "uji"), [])

    @REMOTION
    def test_remotion_moves_and_portrait_works(self):
        direction = json.loads(self.style.read_text(encoding="utf-8"))
        direction["camera"]["drift"] = {"zoom_to": 1.3, "focus_to": [0.3, 0.4]}
        moving = self.root / "p/arah/gerak.json"
        moving.write_text(json.dumps(direction), encoding="utf-8")
        out = self.root / "r.mp4"
        report = backend.get("remotion").render(self.project, out, "portrait", False, (0, 8), self.brand, moving)
        self.assertEqual((report["width"], report["height"], report["frames"]), (720, 1280, 8))
        self.assertNotIn("fitur-tidak-didukung", [w["code"] for w in report.get("warnings", [])])
        self.assertGreater(motion_score(out), conformance.MOTION_MIN)


if __name__ == "__main__":
    unittest.main()
