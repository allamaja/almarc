import json
import shutil
import tempfile
import unittest
from pathlib import Path

from mof.audio import ff
from mof.composition import render
from mof.master import probe
from test_composition import compose, hashes

DIRECTIONS = Path(__file__).resolve().parents[1]/"examples"/"directions"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")
class Creative(unittest.TestCase):
    def test_same_brief_and_brand_switch(self):
        with tempfile.TemporaryDirectory(prefix="dua profil ") as tmp:
            root = Path(tmp)
            project = root/"brief.json"
            project.write_text(json.dumps(dict(fps=10,duration=3,formats={"landscape":[320,180]},
                audio={"vo":"vo.wav","music":"missing.wav"},
                shots=[dict(id="s",start=0,end=3,kind="photo",asset_role="utama",caption="Temukan jalurnya")])))
            ff("-f","lavfi","-i","sine=d=3",root/"vo.wav")
            brands = []
            for n,color in enumerate(["red","green"]):
                folder = root/color
                folder.mkdir()
                ff("-f","lavfi","-i",f"color={color}:s=320x180","-frames:v","1",folder/"image.png")
                profile = dict(nama=color,assets={"utama":"image.png"},font="Arial",
                               ink="FFFFFF",accent=["552211","004422"][n],audio_mode=["silent","voice"][n])
                if n == 0:
                    ff("-f","lavfi","-i","color=yellow:s=50x50","-frames:v","1",folder/"mark.png")
                    profile["character"]="mark.png"
                path = folder/"profile.json"
                path.write_text(json.dumps(profile))
                brands.append(path)
            direction = DIRECTIONS/"field.json"
            results = []
            for idx,brand in enumerate([brands[0],brands[1],brands[0]]):
                output = root/f"sequence{idx}.mp4"
                render(project,output,"landscape",brand=brand,direction=direction)
                results.append(hashes(output))
                audio = probe(output,"-select_streams","a","-show_streams")["streams"]
                self.assertEqual(len(audio),int(idx==1))
            independent = root/"independent.mp4"
            compose(project,independent,"landscape","--brand",brands[1],"--direction",direction)
            self.assertEqual(results[1],hashes(independent))
            self.assertEqual(results[0],results[2])
            self.assertNotEqual(results[0],results[1])
            audio_hash = lambda p: ff("-i",p,"-map","0:a:0","-f","hash","-").stdout
            self.assertEqual(audio_hash(independent),audio_hash(root/"sequence1.mp4"))
            variants = []
            for style in DIRECTIONS.glob("*.json"):
                path = root/(style.stem+".mp4")
                render(project,path,"landscape",preview=(10,11),brand=brands[0],direction=style)
                variants.append(hashes(path)[0])
            self.assertEqual(len(set(variants)),3)
