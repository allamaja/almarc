import json
import tempfile
import unittest
from pathlib import Path

from mof import starter
from mof.composition import plan
from mof.creative import LINE_HEIGHT, MIN_SIZE, fit_caption_size, wrap_caption

LONG = "Sisa makanan, kertas, plastik: masing-masing ada tempatnya"


class CaptionFit(unittest.TestCase):
    def test_short_caption_keeps_size(self):
        fraction, shrunk = fit_caption_size(["Pilah"], 0.056, 720, 1280, 0.055, 0.79)
        self.assertEqual((fraction, shrunk), (0.056, False))

    def test_long_caption_shrinks_until_it_fits(self):
        fraction, shrunk = fit_caption_size([LONG, "Pilah"], 0.056, 720, 1280, 0.055, 0.79)
        self.assertTrue(shrunk)
        size = round(1280 * fraction)
        lines = wrap_caption(LONG, size, 720, 0.055).count("\n") + 1
        self.assertLessEqual(lines * size * LINE_HEIGHT + size / 2, 1280 * (0.98 - 0.79))
        self.assertGreaterEqual(fraction, MIN_SIZE - 0.001)

    def test_never_goes_below_floor(self):
        fraction, _ = fit_caption_size(["kata " * 200], 0.056, 720, 1280, 0.055, 0.79)
        self.assertGreaterEqual(fraction, MIN_SIZE - 0.001)

    def test_plan_shrinks_for_every_shot_and_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "p"
            starter.baru(folder, [LONG, "Pilah"], seconds=1, fps=10)
            style = folder / "arah" / "dasar.json"
            before = json.loads(style.read_text(encoding="utf-8"))["type"]["size"]
            p = plan(folder / "project.json", Path(tmp) / "o.mp4", "portrait", None,
                     folder / "profil" / "profile.json", style)
            self.assertLess(p["style"]["type"]["size"], before)
            self.assertEqual(p["caption_fit"][0], before)
            p2 = plan(folder / "project.json", Path(tmp) / "o2.mp4", "landscape", None,
                      folder / "profil" / "profile.json", style)
            self.assertEqual(p2["style"]["type"]["size"], before)  # landscape has room, size unchanged
            self.assertIsNone(p2["caption_fit"])


if __name__ == "__main__":
    unittest.main()
