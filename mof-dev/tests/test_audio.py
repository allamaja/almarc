import array
import json
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from mof.audio import ff


def tone_level(samples, frequency, start):
    # Project 250 ms onto the two quadratures of the known fixture frequency.
    rate = 48000
    segment = samples[round(start*rate):round(start*rate)+12000]
    phase = 2*math.pi*frequency/rate
    x = sum(v*math.cos(i*phase) for i,v in enumerate(segment))
    y = sum(v*math.sin(i*phase) for i,v in enumerate(segment))
    return 20*math.log10(max(math.hypot(x,y),1)/len(segment))


def cli(video, output, args):
    return subprocess.run([sys.executable,"-B","-m","mof","mix-audio",str(video),str(output),*map(str,args)],
                          capture_output=True,text=True,cwd=Path(__file__).resolve().parents[1])


def fixture(folder):
    video = folder/"picture.mp4"
    ff("-f","lavfi","-i","testsrc2=s=160x96:r=10:d=5","-c:v","libx264",video)
    signals = {"vo":"0.48*sin(2*PI*460*t)*between(t,1,3)",
               "ambience":"0.035*sin(2*PI*220*t)", "music":"0.03*sin(2*PI*880*t)",
               "sfx":"0.08*sin(2*PI*1500*t)*between(t,4,4.5)"}
    for role, expression in signals.items():
        ff("-f","lavfi","-i",f"aevalsrc='{expression}':s=48000:d=5",folder/f"{role}.wav")
    results = {}
    for name, roles in [("vo-only",["vo"]),("sound-design",["vo","ambience","sfx"]),
                        ("with-music",["vo","ambience","sfx","music"])]:
        args = []
        for role in roles:
            args.extend(["--"+role,folder/f"{role}.wav"])
        out = folder/f"{name}.mp4"
        proc = cli(video,out,args)
        if proc.returncode:
            raise AssertionError(proc.stdout+proc.stderr)
        report = json.loads(proc.stdout)
        decoded = folder/f"{name}.wav"
        ff("-i",out,"-map","0:a:0","-ac","1","-ar","48000","-c:a","pcm_s16le",decoded)
        with wave.open(str(decoded)) as f:
            samples = array.array("h",f.readframes(f.getnframes()))
        if sys.byteorder == "big":
            samples.byteswap()
        report["ducking_test"] = {}
        for role, frequency in [("ambience",220),("music",880)]:
            if role in roles:
                before = tone_level(samples,frequency,0.5)
                report["ducking_test"][role] = dict(
                    active_delta_db=round(tone_level(samples,frequency,2)-before,2),
                    recovered_delta_db=round(tone_level(samples,frequency,3.65)-before,2))
        if "sfx" in roles:
            report["sfx_event_rise_db"] = round(tone_level(samples,1500,4.1)-tone_level(samples,1500,3.65),2)
        results[name] = report
    return results


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")
class Audio(unittest.TestCase):
    def test_final_masters_and_ducking(self):
        with tempfile.TemporaryDirectory(prefix="uji stem ") as temp:
            folder = Path(temp)
            results = fixture(folder)
            for report in results.values():
                self.assertLessEqual(abs(float(report["final"]["lufs"])+15),0.5)
                self.assertLessEqual(float(report["final"]["true_peak_dbtp"]),-1)
                self.assertIn("measured_I="+report["pass1"]["input_i"]+":",report["pass2_filter"])
                self.assertIn("measured_TP="+report["pass1"]["input_tp"]+":",report["pass2_filter"])
                for values in report["ducking_test"].values():
                    self.assertLess(values["active_delta_db"],-6)
                    self.assertLess(abs(values["recovered_delta_db"]),1)
                if "sfx_event_rise_db" in report:
                    self.assertGreater(report["sfx_event_rise_db"],20)
            output = folder/"vo-only.mp4"
            original = output.read_bytes()
            self.assertNotEqual(cli(folder/"picture.mp4",output,["--vo",folder/"vo.wav"]).returncode,0)
            self.assertEqual(original,output.read_bytes())
            ff("-f","lavfi","-i","sine=d=6",folder/"long.wav")
            failed = folder/"too-long.mp4"
            result = cli(folder/"picture.mp4",failed,["--vo",folder/"long.wav"])
            self.assertIn("lebih panjang",result.stdout)
            self.assertFalse(failed.exists())
