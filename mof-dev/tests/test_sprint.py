import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from mof.doctor import doctor, probe
from mof.validation import validate

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"


class Sprint(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="proyek uji ")
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.path = self.folder / "timeline.json"
        self.data = json.loads((EX/"timeline.json").read_text())
        self.srt = EX/"subtitles.srt"

    def run_case(self, **kwargs):
        self.path.write_text(json.dumps(self.data))
        before = self.path.read_bytes()
        report = validate(self.path, self.srt, **kwargs)
        self.assertEqual(before, self.path.read_bytes())
        return report

    def test_gaps(self):
        for start, frames in [(2.04, 1), (2.06, 2)]:
            self.data["shots"][1]["start"] = start
            reasons = [e["reason"] for e in self.run_case()["errors"]]
            self.assertIn(f"Gap, selisih {frames} frame", reasons)

    def test_invalid(self):
        shot = self.data["shots"][1]
        for obj, key, value in [(shot,"id","a"), (shot,"start",1.5), (shot,"sfx",[{"at":99}]),
                                (self.data,"duration",99), (self.data,"vo_duration_seconds",5),
                                (self.data,"fps","NaN"), (self.data,"frame_count",119),
                                (shot,"end_frame_exclusive",121), (self.data,"locked_text","Berbeda")]:
            with self.subTest(key=key), patch.dict(obj, {key:value}):
                self.assertTrue(self.run_case()["errors"])

    def test_scene(self):
        for scene in ("TODO", "gagal"):
            self.data["shots"][0]["scene"] = scene
            self.data["scene_registry"]["gagal"] = "import_error"
            self.assertTrue(self.run_case()["warnings"])
            self.assertTrue(self.run_case(profile="master")["errors"])

    def test_cues(self):
        del self.data["locked_text"]
        self.srt = self.folder/"caption.srt"
        self.srt.write_text("1\n00:00:00,000 --> 00:00:00,100\nA\n\n2\n00:00:00,050 --> 00:00:01,000\nB\n")
        report = self.run_case()
        for key in ("errors", "skipped", "warnings"):
            self.assertTrue(report[key])

    def test_cli(self):
        for duration, status in [(4,0),(6,1)]:
            self.data["duration"] = duration
            self.path.write_text(json.dumps(self.data))
            result = subprocess.run([sys.executable,"-B","-m","mof","validate",str(self.path),
                                     "--srt",str(self.srt),"--json"], cwd=ROOT, capture_output=True)
            self.assertEqual(status, result.returncode)
            self.assertEqual(bool(json.loads(result.stdout)["errors"]), bool(status))

    def test_doctor_offline(self):
        with patch.dict(os.environ, PATH=str(self.folder)), patch("subprocess.run") as run:
            self.assertEqual("tidak diperlukan", doctor("editorial",self.folder)["alat"]["node"]["status"])
            self.assertEqual("tidak ada", doctor("video",self.folder)["alat"]["ffmpeg"]["status"])
            report = doctor("remotion",self.folder)
            self.assertFalse(report["paket"]["remotion"]["dideklarasikan"])
            run.assert_not_called()
        self.assertEqual([], list(self.folder.iterdir()))

    def test_probe_failures(self):
        with patch("shutil.which",return_value="alat uji"), patch("subprocess.run") as run:
            run.return_value.returncode = 1
            self.assertEqual(probe("ffprobe")["status"], "tidak dapat diperiksa")
            run.side_effect = subprocess.TimeoutExpired("alat", 3)
            self.assertEqual(probe("ffprobe")["status"], "tidak dapat diperiksa")

    def test_remotion_manifest(self):
        (self.folder/"package.json").write_text('{"dependencies":{"remotion":"1"}}')
        with patch.dict(os.environ, PATH=str(self.folder)):
            item = doctor("remotion",self.folder)["paket"]["remotion"]
        self.assertEqual(item, {"dideklarasikan":True,"manifest_lokal_ada":False})
