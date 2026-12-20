import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from mof import backend, conformance, starter
from mof.conformance import load_schema, validate_schema

MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")


class Wrapper:
    """Delegates to the real backend, then breaks one rule of the contract."""
    capabilities = backend.FFmpegBackend.capabilities

    def __init__(self):
        self.real = backend.get("ffmpeg")

    def render(self, project, output, layout, no_music=False, preview=None, brand=None, direction=None):
        return self.real.render(project, output, layout, no_music, preview, brand, direction)


class LiesAboutFrames(Wrapper):
    def render(self, *args, **kwargs):
        report = super().render(*args, **kwargs)
        return dict(report, frames=report["frames"] + 1)


class IncompleteReport(Wrapper):
    def render(self, *args, **kwargs):
        report = super().render(*args, **kwargs)
        report.pop("width")
        return report


class Overwrites(Wrapper):
    def render(self, project, output, *args, **kwargs):
        Path(output).unlink(missing_ok=True)  # silently replaces an earlier render
        return super().render(project, output, *args, **kwargs)


class WrongPreviewRange(Wrapper):
    def render(self, project, output, layout, no_music=False, preview=None, brand=None, direction=None):
        if preview is not None:  # renders earlier frames but reports the requested range
            preview = (preview[0] - 6, preview[1] - 6)
            report = super().render(project, output, layout, no_music, preview, brand, direction)
            return dict(report, frame_range=[preview[0] + 6, preview[1] + 6])
        return super().render(project, output, layout, no_music, preview, brand, direction)


class StripsWarnings(Wrapper):
    """Ignores requested motion without declaring or warning: the silent failure C9 exists to catch."""
    def render(self, *args, **kwargs):
        report = super().render(*args, **kwargs)
        report.pop("warnings", None)
        return report


class ClaimsMotionButStatic(StripsWarnings):
    capabilities = dict(backend.FFmpegBackend.capabilities, motion=["camera-drift", "caption-fade"])


class NoCapabilities(Wrapper):
    capabilities = None


class SchemaSubset(unittest.TestCase):
    def test_schemas_accept_and_reject(self):
        project = load_schema("project")
        with tempfile.TemporaryDirectory(prefix="skema ") as tmp:
            starter.baru(Path(tmp) / "p", ["Satu"], seconds=1, fps=10)
            good = json.loads((Path(tmp) / "p/project.json").read_text(encoding="utf-8"))
        self.assertEqual(validate_schema(good, project), [])
        broken = {
            "tanpa durasi": lambda d: d.pop("duration"),
            "format ganjil": lambda d: d["formats"].update(landscape=[321, 180.5]),
            "kind salah": lambda d: d["shots"][0].update(kind="video"),
            "tanpa aset": lambda d: d["shots"][0].pop("asset_role"),
            "shots kosong": lambda d: d.update(shots=[]),
            "format asing": lambda d: d["formats"].update(square=[100, 100]),
        }
        for label, mutate in broken.items():
            data = copy.deepcopy(good)
            mutate(data)
            self.assertTrue(validate_schema(data, project), label)

    def test_report_and_capabilities_schemas(self):
        report = load_schema("render-report")
        ok = dict(format="landscape", width=320, height=180, frames=10, frame_range=[0, 10], mode="silent")
        self.assertEqual(validate_schema(ok, report), [])
        self.assertTrue(validate_schema({k: v for k, v in ok.items() if k != "mode"}, report))
        self.assertEqual(validate_schema(backend.FFmpegBackend.capabilities, load_schema("capabilities")), [])
        self.assertTrue(validate_schema(dict(backend.FFmpegBackend.capabilities, deterministic="ya"),
                                        load_schema("capabilities")))

    def test_contract_is_backend_neutral(self):
        text = "".join((conformance.SCHEMAS / f"{n}.schema.json").read_text(encoding="utf-8").lower()
                       for n in ("project", "render-report", "capabilities"))
        for word in ("ffmpeg", "libx264", "drawtext", "filtergraph"):
            self.assertNotIn(word, text)


@MEDIA
class Conformance(unittest.TestCase):
    def violations(self, candidate):
        with tempfile.TemporaryDirectory(prefix="kepatuhan ") as tmp:
            return conformance.check(candidate, tmp)

    def test_ffmpeg_backend_conforms(self):
        self.assertEqual(self.violations(backend.get("ffmpeg")), [])

    def test_suite_can_fail(self):
        cases = [(LiesAboutFrames(), "C2"), (IncompleteReport(), "C1"), (Overwrites(), "C5"),
                 (WrongPreviewRange(), "C7"), (StripsWarnings(), "C9"), (ClaimsMotionButStatic(), "C9"),
                 (NoCapabilities(), "C0")]
        for candidate, code in cases:
            found = self.violations(candidate)
            self.assertTrue(any(v.startswith(code) for v in found), (type(candidate).__name__, found))

    def test_unknown_backend(self):
        with self.assertRaises(ValueError):
            backend.get("tidak-ada")


if __name__ == "__main__":
    unittest.main()
