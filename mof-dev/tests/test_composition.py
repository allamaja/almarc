import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mof.audio import ff, stream


def manifest():
    layouts = {"portrait":[180,320],"landscape":[320,180]}
    boxes = {k:[{"rect":r,"color":"F2AE32"}] for k,r in
             [("portrait",[.05,.75,.8,.04]),("landscape",[.07,.15,.04,.55])]}
    return dict(fps=10,duration=5,formats=layouts,audio=dict(vo="vo.wav",music="music.wav"),shots=[
        dict(id="buka",start=0,end=1.5,kind="footage",asset="camera.mp4"),
        dict(id="diam",start=1.5,end=3.5,kind="photo",asset="foto.jpg",overlays=boxes,
             focus={"portrait":[.65,.5],"landscape":[.5,.5]}),
        dict(id="tutup",start=3.5,end=5,kind="footage",asset="camera.mp4")])


def hashes(path):
    stdout = ff("-v","error","-i",path,"-map","0:v:0","-f","framemd5","-").stdout
    return [line.split(",")[-1].strip() for line in stdout.splitlines() if line and not line.startswith("#")]


def compose(project, output, layout, *opts):
    proc = subprocess.run([sys.executable,"-B","-m","mof","compose",project,output,"--format",layout,*opts],
                          capture_output=True,text=True,cwd=Path(__file__).resolve().parents[1])
    if proc.returncode:
        raise ValueError(proc.stdout+proc.stderr)
    return json.loads(proc.stdout)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")
class Composition(unittest.TestCase):
    def test_portable_source_and_revision(self):
        with tempfile.TemporaryDirectory(prefix="uji campuran ") as tmp:
            root = Path(tmp)
            src = root/"source"
            src.mkdir()
            ff("-f","lavfi","-i","testsrc2=s=320x240:r=10:d=2","-c:v","libx264",src/"camera.mp4")
            ff("-f","lavfi","-i","testsrc=s=300x200:d=1","-frames:v","1",src/"foto.jpg")
            for role,hz in [("vo",440),("music",880)]:
                ff("-f","lavfi","-i",f"sine=f={hz}:d=5",src/f"{role}.wav")
            data = manifest()
            path = src/"project.json"
            path.write_text(json.dumps(data))
            archive = shutil.make_archive(str(root/"backup"),"zip",src)
            for layout in data["formats"]:
                out = root/f"{layout}.mp4"
                report = compose(path,out,layout)
                self.assertEqual(report["audio"]["stems"],["vo","music"])
                vs = stream(out,"V")
                self.assertEqual([vs["width"],vs["height"]],data["formats"][layout])
                self.assertEqual(vs["nb_frames"],"50")
            restored = root/"restored"
            shutil.unpack_archive(archive,restored)
            src.rename(root/"original offline")
            path = restored/"project.json"
            (restored/"music.wav").unlink()
            out = root/"senyap-musik.mp4"
            report = compose(path,out,"portrait","--no-music")
            self.assertEqual(report["audio"]["stems"],["vo"])
            before = hashes(out)
            self.assertEqual(before,hashes(root/"portrait.mp4"))
            self.assertNotEqual(report["audio"]["final"],{})
            data["shots"][1]["overlays"]["portrait"][0]["color"]="05AAFF"
            path.write_text(json.dumps(data))
            revision = root/"revisi.mp4"
            compose(path,revision,"portrait","--no-music")
            after = hashes(revision)
            self.assertEqual([i for i,(a,b) in enumerate(zip(before,after)) if a!=b],list(range(15,35)))
            preview = root/"preview.mp4"
            report = compose(path,preview,"portrait","--preview","13","37")
            self.assertEqual(report["frames"],24)
            self.assertEqual(stream(preview,"V")["nb_frames"],"24")
