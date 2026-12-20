"""Reproduce the synthetic shot revision with python -m unittest discover -s tests."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from mof.master import inspect, run


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "QC media memerlukan FFmpeg dan FFprobe")
class Master(unittest.TestCase):
    def test_revision(self):
        with tempfile.TemporaryDirectory(prefix="uji master ") as tmp:
            self.exercise(Path(tmp))

    def exercise(self, folder):
        shots = [{"id": str(i+1), "start": i, "end": i+1, "label": label,
                  "transition": "Cut" if i else "Pembuka"}
                 for i, label in enumerate(["Pagi", "Belajar warna bersama", "Sore"])]
        shots[1]["label_at"] = 1.4
        timeline = folder/"timeline.json"
        timeline.write_text(json.dumps(dict(fps=10, duration=3, shots=shots)))
        hashes = []
        for version, middle in [("awal","color=black"), ("revisi","testsrc2")]:
            media = folder/f"{version}.mp4"
            source = f"{middle}=s=160x96:r=10:d=1" if middle == "testsrc2" else "color=black:s=160x96:r=10:d=1"
            args = ["-f","lavfi","-i","testsrc2=s=160x96:r=10:d=1","-f","lavfi","-i",source,
                    "-f","lavfi","-i","testsrc2=s=160x96:r=10:d=1"]
            graph = "[0:v][1:v][2:v]concat=n=3:v=1:a=0,drawtext=text='Belajar warna bersama':fontsize=11:fontcolor=white:x=5:y=10:enable='between(t,1.4,1.8)'[v]"
            # A single black second is deliberate in the first master.
            run("ffmpeg","-v","error","-y",*args,"-filter_complex",graph,"-map","[v]",
                "-c:v","libx264","-qp","0","-g","1",media)
            result = inspect(media,timeline,"senyap",folder/f"{version}.html")
            (folder/f"{version}.json").write_text(json.dumps(result,indent=2))
            self.assertEqual(result["errors"], [])
            self.assertEqual(bool(result["black"]), version == "awal")
            self.assertEqual(bool(result["freeze"]), version == "awal")
            self.assertTrue(result["cfr"])
            self.assertEqual(result["frames"],30)
            html = (folder/f"{version}.html").read_text(encoding="utf-8")
            self.assertIn("Label terpanjang · frame 14",html)
            self.assertEqual(html.count("data:image/jpeg;base64,"),10)
            digest = run("ffmpeg","-v","error","-i",media,"-map","0:v","-f","framemd5","-").stdout
            hashes.append([line.split(",")[-1].strip() for line in digest.splitlines() if not line.startswith("#")])
        changed = [i for i,(a,b) in enumerate(zip(*hashes)) if a != b]
        self.assertEqual(changed,list(range(10,20)))
        revised = folder/"revisi.mp4"
        self.assertTrue(inspect(revised,timeline,"bersuara")["errors"])
        sound = folder/"suara.mp4"
        run("ffmpeg","-v","error","-y","-i",revised,"-f","lavfi","-i",
            "sine=f=440:d=3,volume='if(between(t,1,2),0,1)':eval=frame",
            "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac",sound)
        result = inspect(sound,timeline,"bersuara")
        (folder/"suara.json").write_text(json.dumps(result,indent=2))
        self.assertEqual(result["errors"],[])
        self.assertTrue(result["audio"][0]["silence"])
        self.assertLess(float(result["audio"][0]["lufs"]),-16)
        self.assertLess(float(result["audio"][0]["true_peak_dbtp"]),0)
        self.assertTrue(inspect(sound,timeline,"senyap")["errors"])
        short = folder/"audio-pendek.mp4"
        run("ffmpeg","-v","error","-y","-i",revised,"-f","lavfi","-i","sine=d=1",
            "-map","0:v","-map","1:a","-c:v","copy",short)
        self.assertTrue(any("Durasi stream" in e for e in inspect(short,timeline,"bersuara")["errors"]))
        vfr = folder/"vfr.mp4"
        run("ffmpeg","-v","error","-y","-i",revised,"-vf","select='not(eq(n,12))'",
            "-fps_mode","vfr",vfr)
        self.assertFalse(inspect(vfr,timeline,"senyap")["cfr"])
        (folder/"revisi-frame.json").write_text(json.dumps(dict(changed_frames=changed,
                                                            compared_frames=len(hashes[0])),indent=2))
