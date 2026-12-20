import json
from pathlib import Path
import unittest
from mof.alignment import align, expand, score

BASE = Path(__file__).resolve().parents[1]/"examples"/"alignment"


class Alignment(unittest.TestCase):
    def setUp(self):
        self.timeline = BASE/"timeline.json"
        self.obs = json.loads((BASE/"words.json").read_text())["words"]
        self.ref = json.loads((BASE/"reference.json").read_text())

    def test_words_and_scores(self):
        result = align(self.timeline,self.obs)
        self.assertEqual(result["counts"],{"recognized":7})
        self.assertEqual([w["text"] for w in result["words"]],
                         ["Hakim","hak","hak","Rani","Rp12.500","B.I.","hak"])
        metrics = score(result,self.ref)
        self.assertEqual(metrics["start"],dict(median_ms=20,p95_ms=50))
        self.assertEqual(metrics["end"],dict(median_ms=30,p95_ms=60))
        self.assertEqual(metrics["boundaries"],dict(median_ms=20,p95_ms=60))
        self.assertEqual(result["words"][-1]["start"],4.25)
        self.assertEqual(expand("Rp1.001,50",{}),"seribu satu rupiah lima puluh sen".split())
        self.assertEqual(expand("125",{}),"seratus dua puluh lima".split())

    def test_substring_repeat_and_shot_boundary(self):
        for item in self.obs:
            if item["text"]=="hak":
                item["text"]="hakim"
        result = align(self.timeline,self.obs)
        for w in result["words"]:
            if w["text"]=="hak":
                self.assertEqual(w["source"],"estimated")
        result = align(self.timeline,self.obs[:2])
        self.assertEqual(result["words"][1]["source"],"estimated")
        self.assertEqual(result["duration_seconds"],5)
        self.assertEqual(result["beats"][-1],dict(id="b",start=4,end=5))

    def test_manual_and_missing(self):
        self.obs[0]["source"]="manual"
        result = align(self.timeline,self.obs[:-1])
        self.assertEqual(result["counts"],dict(manual=1,recognized=5,estimated=1))
        metrics = score(result,self.ref)
        self.assertEqual(metrics["scored"],6)
        self.assertEqual(metrics["excluded"],dict(manual=1))
        self.ref["words"]=self.ref["words"][:1]
        self.assertIsNone(score(result,self.ref)["boundaries"])
        self.ref["recording_id"]="lain"
        with self.assertRaises(ValueError):
            score(result,self.ref)

    def test_empty_evidence(self):
        result = align(self.timeline,[])
        self.assertEqual(result["estimated_percent"],100)
        self.assertEqual(result["words"][0]["start"],0)
        self.assertEqual(result["words"][-1]["end"],5)
