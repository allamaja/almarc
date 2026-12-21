import json
from pathlib import Path
import unittest
import tempfile
import subprocess
import sys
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

    def test_script_review_variants_repeats_gaps_and_noise(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.json"
            timeline = dict(recording_id="fixture", fps=24, duration=8,
                            shots=[dict(id="a", start=0, end=8, line="Aktivitas tim tim di ruang lima")])
            def check(text):
                path.write_text(json.dumps(timeline), encoding="utf8")
                rows = [dict(text=w, start=i, end=i + 0.4) for i, w in enumerate(text.split())]
                result = align(path, rows, "provided_words")["script_review"]
                return result["shots"][0]

            self.assertEqual(check("aktifitas tim tim di ruang lima")["differences"][0]["kind"], "different_wording")
            timeline["pronunciations"] = {"aktifitas": "aktivitas"}
            self.assertEqual(check("aktifitas tim tim di ruang lima")["status"], "consistent_with_evidence")
            gap = check("aktivitas tim tim lima")["differences"]
            self.assertEqual([(r["expected"], r["first_index"], r["last_index"]) for r in gap],
                             [("di ruang", 4, 5)])
            self.assertEqual((gap[0]["listen_from"], gap[0]["listen_until"]), (2, 3.4))
            repeated = check("aktivitas tim di ruang lima")["differences"]
            self.assertEqual(len(repeated), 1)
            self.assertEqual(repeated[0]["expected"], "tim")
            self.assertEqual(check("aktivitas tim desis tim di ruang lima")["differences"][0]["observed"], "desis")
            self.assertEqual(check("")["status"], "no_word_evidence")
            timeline["shots"][0]["line"] = ""
            self.assertEqual(check("desis")["status"], "no_expected_text")

    def test_estimates_and_cross_boundary_evidence_do_not_confirm_script(self):
        self.assertNotIn("script_review", align(self.timeline, self.obs))
        report = align(self.timeline, [], "none")
        self.assertTrue(report["counts"]["estimated"])
        self.assertEqual(report["script_review"]["status"], "not_tested")
        crossing = dict(text="hak", start=3.9, end=4.1)
        review = align(self.timeline, self.obs[:-1] + [crossing], "provided_words")["script_review"]
        self.assertEqual(review["outside_shots"], [crossing])
        self.assertEqual(review["status"], "needs_review")

    def test_graphic_cue_evidence_is_conservative(self):
        self.obs[0].update(source="manual", reviewed_by="fixture-reviewer")
        self.obs[1]["source"] = "manual"
        self.obs[4].update(source="manual", reviewed_by="fixture-reviewer")
        cues = align(self.timeline, self.obs[:-1], collect_cues=True)["graphic_cues"]
        self.assertEqual([c["timing_evidence"]["status"] for c in cues],
                         ["human_confirmed", "needs_review", "asr_indicated", "asr_indicated",
                          "needs_review", "asr_indicated", "estimated"])
        self.assertEqual(cues[0]["timing_evidence"]["reviewed_by"], ["fixture-reviewer"])
        self.assertTrue(all(c["cue_review"] is None for c in cues))
        self.assertEqual(cues[-1]["start"], 4)
        self.assertNotIn("graphic_cues", align(self.timeline, self.obs))

    def test_zero_gap_has_no_renderable_interval(self):
        obs = self.obs[:1] + self.obs[3:]
        obs[0]["end"] = obs[1]["start"]
        cues = align(self.timeline, obs, collect_cues=True)["graphic_cues"]
        for cue in cues[1:3]:
            self.assertEqual(cue["timing_evidence"]["status"], "unresolved")
            self.assertEqual((cue["start"], cue["end"]), (None, None))

    def test_cli_cue_edit_survives_reexport_and_occurrences_are_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cues.json"
            args = [sys.executable, "-B", "-m", "mof", "align-id", str(self.timeline),
                    "--words", str(BASE / "words.json"), "--shot", "a", "--find", "hak", "--cue-grafis", str(path)]
            cwd = BASE.parents[1]
            result = subprocess.run(args, cwd=cwd, capture_output=True, check=True)
            self.assertEqual(json.loads(result.stdout)["cue_count"], 2)
            sheet = json.loads(path.read_text(encoding="utf8"))
            self.assertEqual([c["word_index"] for c in sheet["cues"]], [2, 3])
            cue = sheet["cues"][0]
            cue.update(graphic="Judul baru", start=0.25)
            self.assertEqual(cue["timing_evidence"]["start"], 0.51)
            edited = json.dumps(sheet)
            path.write_text(edited, encoding="utf8")
            self.assertNotEqual(subprocess.run(args, cwd=cwd, capture_output=True).returncode, 0)
            self.assertEqual(path.read_text(encoding="utf8"), edited)

    def test_empty_evidence(self):
        result = align(self.timeline,[])
        self.assertEqual(result["estimated_percent"],100)
        self.assertEqual(result["words"][0]["start"],0)
        self.assertEqual(result["words"][-1]["end"],5)
