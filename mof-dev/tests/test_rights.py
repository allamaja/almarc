import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mof import rights, starter
from mof.composition import render

ROOT = Path(__file__).resolve().parents[1]
MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")


def parts(folder):
    return folder / "project.json", folder / "profil/profile.json", folder / "arah/dasar.json"


def codes(items):
    return sorted(w["code"] for w in items)


def edit_notes(folder, change):
    path = folder / rights.FILE
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data["aset"])
    path.write_text(json.dumps(data), encoding="utf-8")


class Rights(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="hak aset ")
        self.root = Path(self.tmp.name)
        self.folder = self.root / "p"
        starter.baru(self.folder, ["Satu", "Dua"], seconds=1, fps=10)
        self.project, self.brand, self.style = parts(self.folder)

    def tearDown(self):
        self.tmp.cleanup()

    def test_new_project_is_complete(self):
        self.assertEqual(rights.check(self.project, self.brand), [])

    def test_each_warning_code(self):
        first = "profil/latar1.png"
        second = "profil/latar2.png"
        cases = {
            "hak-tidak-dicatat": lambda a: a.pop(first),
            "hak-tidak-diizinkan": lambda a: a[first].update(status="tidak-diizinkan"),
            "hak-perlu-tinjauan": lambda a: a[first].update(status="perlu-tinjauan"),
            "hak-status-tidak-dikenal": lambda a: a[first].update(status="mungkin"),
            "hak-sumber-kosong": lambda a: a[first].update(sumber=""),
            "hak-persetujuan-kosong": lambda a: a[first].update(pihak="anak"),
            "hak-berkas-berubah": lambda a: a[second].update(sha256="0" * 64),
        }
        for code, change in cases.items():
            with self.subTest(code=code):
                original = (self.folder / rights.FILE).read_text(encoding="utf-8")
                edit_notes(self.folder, change)
                self.assertEqual(codes(rights.check(self.project, self.brand)), [code])
                (self.folder / rights.FILE).write_text(original, encoding="utf-8")
        edit_notes(self.folder, lambda a: a[first].update(pihak="penerima-manfaat", persetujuan="koordinator, tertulis"))
        self.assertEqual(rights.check(self.project, self.brand), [])

    def test_missing_and_broken_file(self):
        (self.folder / rights.FILE).write_text("{rusak", encoding="utf-8")
        self.assertEqual(codes(rights.check(self.project, self.brand)), ["hak-berkas-rusak"])
        (self.folder / rights.FILE).unlink()
        result = rights.check(self.project, self.brand)
        self.assertEqual(codes(result), ["hak-belum-dicatat"])
        self.assertIn("3 aset", result[0]["reason"])

    def test_replaced_asset_is_flagged(self):
        shutil.copyfile(self.folder / "profil/latar2.png", self.folder / "profil/latar1.png")
        self.assertEqual(codes(rights.check(self.project, self.brand)), ["hak-berkas-berubah"])

    @MEDIA
    def test_warning_does_not_block_render_and_cli_exit_codes(self):
        edit_notes(self.folder, lambda a: a["profil/latar1.png"].update(status="tidak-diizinkan"))
        out = self.root / "a.mp4"
        report = render(self.project, out, "landscape", preview=(0, 5), brand=self.brand, direction=self.style)
        self.assertTrue(out.is_file())
        self.assertEqual(codes(report["warnings"]), ["hak-tidak-diizinkan"])

        def compose(name, *extra):
            return subprocess.run([sys.executable, "-B", "-m", "mof", "compose", self.project, self.root / name,
                                   "--format", "landscape", "--brand", self.brand, "--direction", self.style,
                                   "--preview", "0", "5", *extra], capture_output=True, encoding="utf-8", cwd=ROOT)
        plain = compose("b.mp4")
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertIn("PERINGATAN", plain.stderr)
        self.assertEqual(json.loads(plain.stdout)["warnings"][0]["code"], "hak-tidak-diizinkan")
        strict = compose("c.mp4", "--ketat")
        self.assertEqual(strict.returncode, 2)
        self.assertTrue((self.root / "c.mp4").is_file())

    @MEDIA
    def test_complete_notes_leave_report_clean(self):
        report = render(self.project, self.root / "d.mp4", "landscape", preview=(0, 5), brand=self.brand,
                        direction=self.style)
        self.assertNotIn("warnings", report)

    @MEDIA
    def test_package_carries_notes_and_remaps_brand_keys(self):
        outside = self.root / "merek"
        shutil.copytree(self.folder / "profil", outside)
        shutil.rmtree(self.folder / "profil")
        brand = outside / "profile.json"

        def move(a):
            for name in ("latar1.png", "latar2.png"):
                a["brand:" + name] = a.pop("profil/" + name)
        edit_notes(self.folder, move)
        self.assertEqual(rights.check(self.project, brand), [])
        pack = starter.paket(self.project, brand, self.style, self.root / "paket")
        self.assertEqual(pack["rights_warnings"], [])
        packed = json.loads((self.root / "paket" / rights.FILE).read_text(encoding="utf-8"))["aset"]
        self.assertIn("profil/latar1.png", packed)
        self.assertFalse([k for k in packed if k.startswith("brand:")])
        restored = starter.pulih(pack["zip"], self.root / "pulih")["folder"]
        again = rights.check(Path(restored) / "project.json", Path(restored) / "profil/profile.json")
        self.assertEqual(again, [])
        self.assertIn("Hak dan izin aset", (self.root / "paket/HANDOFF.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
