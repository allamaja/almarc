import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mof import arah, backend, doctor, lingkungan, profil, starter
from mof.composition import check_motion
from mof.validation import validate

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill"
EXAMPLES = ROOT / "examples"
MEDIA = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Perlu alat media")
ENTRY_LIMIT, MODULE_LIMIT = 4096, 6144


def content_size(path):
    """Bytes of the text with LF line endings, so a Windows checkout (autocrlf) measures the same as the repository."""
    return len(Path(path).read_text(encoding="utf-8").encode())


def cli(*args):
    proc = subprocess.run([sys.executable, "-B", "-m", "mof", *map(str, args)], capture_output=True, encoding="utf-8", cwd=ROOT)
    return proc.returncode, (json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else proc.stdout)


def env(**overrides):
    base = dict(bisa=["ffmpeg"], belum=[dict(item="Remotion di backends/remotion", alasan="Belum dipasang.")])
    base.update(overrides)
    return base


class Skill(unittest.TestCase):
    def test_budget_and_structure(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(entry.encode()), ENTRY_LIMIT)
        self.assertTrue(entry.startswith("---\nname: "))
        self.assertIn("description:", entry.split("---")[1])
        listed = set(re.findall(r"`modul/([\w-]+\.md)`", entry))
        present = {p.name for p in (SKILL / "modul").glob("*.md")}
        self.assertEqual(listed, present)
        for name in present:
            self.assertLessEqual(content_size(SKILL / "modul" / name), MODULE_LIMIT, name)
        self.assertIn("skill/SKILL.md", (ROOT / "AGENTS.md").read_text(encoding="utf-8"))

    def test_every_command_in_the_skill_exists(self):
        proc = subprocess.run([sys.executable, "-B", "-m", "mof", "-h"], capture_output=True, encoding="utf-8", cwd=ROOT)
        known = set(re.search(r"\{([^}]+)\}", proc.stdout)[1].split(","))
        text = "".join(p.read_text(encoding="utf-8") for p in SKILL.rglob("*.md"))
        used = set(re.findall(r"-m mof ([a-z][\w-]*)", text)) | set(re.findall(r"`mof ([a-z][\w-]*)", text))
        self.assertTrue(used)
        self.assertFalse(used - known, used - known)

    def test_json_examples_in_the_skill_are_valid(self):
        checked = 0
        for path in SKILL.rglob("*.md"):
            for block in re.findall(r"```json\n(.*?)```", path.read_text(encoding="utf-8"), re.S):
                data = json.loads(block)
                checked += 1
                if "shots" in data:
                    with tempfile.TemporaryDirectory(prefix="contoh ") as tmp:
                        project = Path(tmp) / "project.json"
                        project.write_text(block, encoding="utf-8")
                        self.assertEqual(validate(project, profile="master")["errors"], [], path.name)
        self.assertGreaterEqual(checked, 4)

    def test_reading_budget_per_scenario(self):
        size = lambda *names: sum(content_size(SKILL / n) for n in names)
        scenarios = {"S1": ("SKILL.md", "modul/mulai-diskusi.md"),
                     "S2": ("SKILL.md", "modul/produksi-video.md", "modul/hak-dan-etika.md"),
                     "S3": ("SKILL.md", "modul/bahan-dan-vo.md", "modul/hak-dan-etika.md"),
                     "S4": ("SKILL.md", "modul/tanpa-eksekusi.md", "modul/hak-dan-etika.md"),
                     "S5": ("SKILL.md", "modul/ganti-brand.md"),
                     "S6": ("SKILL.md", "modul/mulai-diskusi.md", "modul/arahan-sutradara.md", "modul/gaya.md")}
        for name, files in scenarios.items():
            self.assertLessEqual(size(*files), 12000, name)
        # Creative knowledge is on demand: the standard production path never requires it.
        for name in ("modul/produksi-video.md", "modul/hak-dan-etika.md", "modul/tanpa-eksekusi.md"):
            text = (SKILL / name).read_text(encoding="utf-8")
            self.assertNotIn("arahan-sutradara", text, name)
            self.assertNotIn("modul/gaya.md", text, name)
        everything = sum(content_size(p) for p in SKILL.rglob("*.md"))
        self.assertLess(size(*scenarios["S2"]), everything)  # loading on demand reads less than loading all

    def test_nothing_in_the_tool_installs_software(self):
        banned = ("install", "winget", "brew", "apt", "choco", "pip")
        for path in (ROOT / "mof").glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    name = ast.unparse(node.func)
                    if name.startswith("subprocess.") or name in ("os.system", "os.popen", "run", "ff"):
                        words = [c.value for c in ast.walk(node) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
                        for word in words:
                            self.assertNotIn(word.lower(), banned, f"{path.name}: {ast.unparse(node)[:80]}")


class Lingkungan(unittest.TestCase):
    def test_doctor_video_points_to_preview_not_audit(self):
        with mock.patch.object(doctor, "probe", return_value={"status": "tersedia"}):
            report = doctor.doctor("video", ROOT)
        self.assertIn("preview singkat sesuai brief", report["berikutnya"])
        self.assertIn("Kemampuan render belum diuji", report["berikutnya"])
        self.assertIn("hanya untuk investigasi teknis", report["berikutnya"])
        self.assertEqual(report["alat"]["node"]["status"], "tidak diperlukan")

    def test_doctor_video_missing_tools_offers_handoff_before_install(self):
        with mock.patch.object(doctor, "probe", return_value={"status": "tidak ada"}):
            report = doctor.doctor("video", ROOT)
        self.assertIn("handoff", report["berikutnya"])
        self.assertIn("minta izin sebelum memasang", report["berikutnya"])
    def test_browser_on_linux_path_without_launch(self):
        with mock.patch.object(doctor.sys, "platform", "linux"), mock.patch.object(
            doctor.shutil, "which", side_effect=lambda name: "/bin/google-chrome" if name == "google-chrome" else None
        ):
            result = doctor.browser_state()
        self.assertEqual(result["binary_di_PATH"], "google-chrome")
        self.assertEqual(result["uji_peluncuran"], "belum diuji")

    def test_windows_browser_outside_path(self):
        with tempfile.TemporaryDirectory() as root, mock.patch.dict(os.environ, {"ProgramFiles": root}, clear=True), \
                mock.patch.object(doctor.sys, "platform", "win32"), mock.patch.object(doctor.shutil, "which", return_value=None):
            self.assertIsNone(doctor.browser_state()["binary"])
            browser = Path(root, "Google/Chrome/Application/chrome.exe")
            browser.parent.mkdir(parents=True)
            browser.touch(mode=0o755)
            result = doctor.browser_state()
        self.assertIsNone(result["binary_di_PATH"])
        self.assertEqual(result["binary"], "chrome.exe")

    def test_nothing_available(self):
        with mock.patch.object(lingkungan, "present", return_value=False), \
                mock.patch.object(lingkungan, "remotion_state", return_value=dict(terpasang=False, panjang_path_browser=100, path_berisiko=False)):
            report = lingkungan.laporan()
        self.assertEqual(report["bisa"], [])
        names = {item["untuk"] for item in report["perlu_persetujuan"]}
        self.assertEqual(names, {"FFmpeg", "Node.js", "Remotion (backend gerak)"})
        for item in report["perlu_persetujuan"]:
            for key in ("perintah", "folder", "unduhan", "lisensi", "batal"):
                self.assertTrue(item[key], (item["untuk"], key))

    def test_everything_available_asks_for_nothing(self):
        with mock.patch.object(lingkungan, "present", return_value=True), \
                mock.patch.object(lingkungan, "remotion_state", return_value=dict(terpasang=True, panjang_path_browser=100, path_berisiko=False)):
            report = lingkungan.laporan()
        self.assertEqual(report["bisa"], ["ffmpeg", "remotion"])
        self.assertEqual(report["perlu_persetujuan"], [])
        self.assertEqual(report["belum"], [])

    def test_ffmpeg_only_and_long_path_warning(self):
        def present(name):
            return name in ("ffmpeg", "ffprobe")
        with mock.patch.object(lingkungan, "present", side_effect=present), \
                mock.patch.object(lingkungan, "remotion_state", return_value=dict(terpasang=False, panjang_path_browser=300, path_berisiko=True)):
            report = lingkungan.laporan()
        self.assertEqual(report["bisa"], ["ffmpeg"])
        self.assertTrue(any("terlalu panjang" in item["item"] for item in report["belum"]))
        self.assertIn("Node.js", {item["untuk"] for item in report["perlu_persetujuan"]})

    def test_install_commands_are_text_per_platform(self):
        for platform, expected in (("win32", "winget"), ("darwin", "brew"), ("linux", "apt")):
            with mock.patch.object(lingkungan.sys, "platform", platform):
                self.assertIn(expected, " ".join(lingkungan.install_commands()))


class BackendChoice(unittest.TestCase):
    PHOTOS = {"shots": [{"kind": "photo"}]}
    MOTION = {"camera": {"drift": {"zoom_to": 1.1}}}

    def test_branches(self):
        ready = env(bisa=["ffmpeg", "remotion"], belum=[])
        self.assertEqual(backend.pilih({}, self.PHOTOS, ready)[0], "ffmpeg")
        self.assertEqual(backend.pilih(self.MOTION, self.PHOTOS, ready)[0], "remotion")
        name, why = backend.pilih(self.MOTION, self.PHOTOS, env())
        self.assertEqual(name, "ffmpeg")
        self.assertIn("belum siap", why)
        self.assertIn("lingkungan", why)
        name, why = backend.pilih(self.MOTION, {"shots": [{"kind": "footage"}]}, ready)
        self.assertEqual(name, "ffmpeg")
        self.assertIn("footage", why)
        name, why = backend.pilih({"type": {"reveal": "fade"}}, self.PHOTOS, ready)
        self.assertEqual(name, "remotion")
        self.assertIn("caption-fade", why)

    @MEDIA
    def test_cli_auto_reports_backend_and_reason(self):
        with tempfile.TemporaryDirectory(prefix="auto ") as tmp:
            starter.baru(Path(tmp) / "p", ["Satu"], seconds=1, fps=10)
            p = Path(tmp) / "p"
            code, out = cli("compose", p / "project.json", Path(tmp) / "a.mp4", "--format", "landscape", "--brand",
                            p / "profil/profile.json", "--direction", p / "arah/dasar.json", "--backend", "auto",
                            "--preview", 0, 5)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["backend"], "ffmpeg")
        self.assertIn("alasan_backend", out)


class Profil(unittest.TestCase):
    def test_colours_audio_and_decisions(self):
        with tempfile.TemporaryDirectory(prefix="profil ") as tmp:
            result = profil.dari_intake(EXAMPLES / "brand-literasi.json", Path(tmp) / "a")
            p = result["isi"]
            self.assertEqual((p["nama"], p["audio_mode"], p["assets"]), ("Rak Pagi", "silent", {}))
            self.assertEqual(p["accent"], profil.WARNA["jingga"])
            self.assertTrue(any("Logo belum ada" in d for d in result["perlu_keputusan"]))
            self.assertTrue((Path(tmp) / "a/profil/profile.json").is_file())
            with self.assertRaises(ValueError):
                profil.dari_intake(EXAMPLES / "brand-literasi.json", Path(tmp) / "a")

    def test_unknown_colour_and_audio_are_flagged_not_invented(self):
        with tempfile.TemporaryDirectory(prefix="profil ") as tmp:
            intake = Path(tmp) / "i.json"
            intake.write_text(json.dumps(dict(nama="X", warna="Fuchsia neon", audio="Entah", logo="logo.png")), encoding="utf-8")
            result = profil.dari_intake(intake, Path(tmp) / "b")
        text = " ".join(result["perlu_keputusan"])
        self.assertIn("tidak dikenal", text)
        self.assertEqual(result["isi"]["accent"], profil.DEFAULT_ACCENT)
        self.assertEqual(result["isi"]["audio_mode"], "silent")
        self.assertIn("logo.png", text)
        self.assertNotIn("logo", result["isi"])

    def test_color_words_and_contrast(self):
        self.assertGreaterEqual(len(profil.WARNA), 10)
        self.assertEqual(profil.find_color("Merah muda lembut")[0], "merah muda")
        self.assertEqual(profil.find_color("hijau dan putih")[0], "hijau")
        self.assertIsNone(profil.find_color("Pelangi")[0])
        self.assertEqual({profil.audio_mode(x) for x in ("Senyap", "VO", "Musik latar", "Narasi")}, {"silent", "voice", "mix"})
        with tempfile.TemporaryDirectory(prefix="profil ") as tmp:
            for color, ink in (("Kuning", "111111"), ("Biru", "FFFFFF")):
                intake = Path(tmp) / f"{color}.json"
                intake.write_text(json.dumps(dict(nama=color, warna=color, audio="VO")), encoding="utf-8")
                self.assertEqual(profil.dari_intake(intake, Path(tmp) / color)["isi"]["ink"], ink)

    def test_switching_brand_carries_nothing_over(self):
        with tempfile.TemporaryDirectory(prefix="profil ") as tmp:
            first = profil.dari_intake(EXAMPLES / "brand-literasi.json", Path(tmp) / "a")["isi"]
            second = profil.dari_intake(EXAMPLES / "brand-kebun.json", Path(tmp) / "b")["isi"]
            alone = profil.dari_intake(EXAMPLES / "brand-kebun.json", Path(tmp) / "c")["isi"]
        self.assertEqual(second, alone)
        blob = json.dumps(second, ensure_ascii=False)
        for leaked in (first["nama"], first["accent"], "Koordinator", "Donasi buku", "Alumni", "Poster"):
            self.assertNotIn(leaked, blob)
        self.assertEqual(second["audio_mode"], "voice")


class FromColdRunFindings(unittest.TestCase):
    """Defects the real-execution cold-agent runs exposed (Sprint 10)."""

    def test_intake_profile_creates_an_empty_ledger_for_that_brand_only(self):
        with tempfile.TemporaryDirectory(prefix="hak kosong ") as tmp:
            profil.dari_intake(EXAMPLES / "brand-kebun.json", Path(tmp) / "k")
            ledger = json.loads((Path(tmp) / "k/rights.json").read_text(encoding="utf-8"))
        self.assertEqual(ledger, {"versi": 1, "aset": {}})

    def test_baru_with_intake_uses_the_brand_profile(self):
        with tempfile.TemporaryDirectory(prefix="baru intake ") as tmp:
            result = starter.baru(Path(tmp) / "p", ["Satu", "Dua"], seconds=1, fps=10, intake=EXAMPLES / "brand-kebun.json")
            profile = json.loads((Path(tmp) / "p/profil/profile.json").read_text(encoding="utf-8"))
            self.assertEqual(profile["nama"], "Kebun Sore")
            self.assertEqual(profile["assets"], {"latar1": "latar1.png", "latar2": "latar2.png"})
            self.assertEqual(profile["audio_mode"], "voice")
            self.assertNotIn("Contoh sintetis", json.dumps(profile))
            self.assertTrue(any("placeholder" in d for d in result["perlu_keputusan"]))
            self.assertEqual(rights_codes(Path(tmp) / "p"), [])
            bad = Path(tmp) / "buruk.json"
            bad.write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                starter.baru(Path(tmp) / "q", intake=bad)
            self.assertFalse((Path(tmp) / "q").exists())

    def test_arah_warns_when_motion_will_not_show(self):
        intake = EXAMPLES / "brand-kebun.json"
        self.assertIn("peringatan_lingkungan", arah.pilih(intake, env=env()))
        self.assertNotIn("peringatan_lingkungan", arah.pilih(intake, env=env(bisa=["ffmpeg", "remotion"], belum=[])))
        self.assertNotIn("peringatan_lingkungan", arah.pilih(EXAMPLES / "brand-literasi.json", env=env()))

    @MEDIA
    def test_motion_warning_is_not_called_a_rights_warning(self):
        with tempfile.TemporaryDirectory(prefix="pesan ") as tmp:
            root = Path(tmp)
            starter.baru(root / "p", ["Satu"], seconds=1, fps=10)
            moving = root / "p/arah/gerak.json"
            moving.write_text(json.dumps({"name": "G", "camera": {"drift": {"zoom_to": 1.2}},
                                          "type": {"size": 0.056, "position": [0.055, 0.79]}}), encoding="utf-8")
            args = ["compose", root / "p/project.json", root / "a.mp4", "--format", "landscape", "--brand",
                    root / "p/profil/profile.json", "--direction", moving, "--backend", "ffmpeg", "--preview", 0, 5, "--ketat"]
            proc = subprocess.run([sys.executable, "-B", "-m", "mof", *map(str, args)], capture_output=True,
                                  encoding="utf-8", cwd=ROOT)
        self.assertEqual(proc.returncode, 0, proc.stderr)  # --ketat only reacts to rights warnings
        self.assertIn("peringatan lain", proc.stderr)
        self.assertNotIn("catatan hak aset", proc.stderr)


def rights_codes(folder):
    from mof import rights
    return sorted(w["code"] for w in rights.check(folder / "project.json", folder / "profil/profile.json"))


class Arah(unittest.TestCase):
    def pick(self, **intake):
        with tempfile.TemporaryDirectory(prefix="arah ") as tmp:
            path = Path(tmp) / "i.json"
            path.write_text(json.dumps(dict(nama="X", **intake)), encoding="utf-8")
            return arah.pilih(path)

    def test_rules(self):
        self.assertEqual(self.pick(kanal="Poster")["rekomendasi"]["preset"], "poster")
        self.assertEqual(self.pick(kanal="Video vertikal")["rekomendasi"]["preset"], "gerak-halus")
        self.assertEqual(self.pick(kanal="Entahlah")["rekomendasi"]["preset"], "dasar")
        edu = self.pick(kanal="Video vertikal", tujuan="Edukasi kompos", tone="Praktis")
        self.assertEqual(edu["alternatif"][0]["preset"], "catatan-lapangan")
        story = self.pick(kanal="Poster", tone="Hangat")
        self.assertEqual(story["alternatif"][0]["preset"], "dokumenter")
        for result in (edu, story):
            self.assertLessEqual(len(result["alternatif"]), 2)
            self.assertNotIn(result["rekomendasi"]["preset"], [a["preset"] for a in result["alternatif"]])
            self.assertIn("bukan penilaian artistik", result["catatan"])
            self.assertEqual(len(result["pertanyaan_terpandu"]), 3)

    def test_presets_are_valid_and_listed(self):
        names = {item["preset"] for item in arah.daftar()["preset"]}
        self.assertEqual(names, set(arah.META))
        self.assertEqual(names, {p.stem for p in arah.PRESETS.glob("*.json")})
        for path in arah.PRESETS.glob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            check_motion(data)
            self.assertIn("type", data, path.name)
        moving = {item["preset"] for item in arah.daftar()["preset"] if item["butuh_gerak"]}
        self.assertEqual(moving, {"gerak-halus"})

    def test_save_writes_a_copy_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory(prefix="arah ") as tmp:
            target = Path(tmp) / "x" / "pilihan.json"
            arah.simpan("gerak-halus", target)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["name"], "Gerak halus")
            with self.assertRaises(ValueError):
                arah.simpan("gerak-halus", target)
            with self.assertRaises(ValueError):
                arah.simpan("tidak-ada", Path(tmp) / "y.json")

    @MEDIA
    def test_cli_pick_and_save_then_render(self):
        with tempfile.TemporaryDirectory(prefix="arah ") as tmp:
            root = Path(tmp)
            starter.baru(root / "p", ["Satu", "Dua"], seconds=1, fps=10)
            code, out = cli("arah", "pilih", EXAMPLES / "brand-kebun.json", "--simpan", root / "p/arah/pilihan.json")
            self.assertEqual(code, 0, out)
            self.assertEqual(out["rekomendasi"]["preset"], "gerak-halus")
            code, done = cli("compose", root / "p/project.json", root / "a.mp4", "--format", "landscape", "--brand",
                             root / "p/profil/profile.json", "--direction", root / "p/arah/pilihan.json",
                             "--backend", "ffmpeg", "--preview", 0, 5)
            self.assertEqual(code, 0, done)  # warnings about motion are allowed on ffmpeg, never a failure
            self.assertIn("fitur-tidak-didukung", [w["code"] for w in done["warnings"]])


if __name__ == "__main__":
    unittest.main()
