import json
import re
from fractions import Fraction
from pathlib import Path


def number(value):
    if isinstance(value, bool):
        raise ValueError("Angka tidak valid")
    return Fraction(str(value))


def frame(seconds, fps):
    return (seconds * fps + Fraction(1, 2)) // 1


def explain(errors):
    """One readable sentence per validation error, for CLI messages."""
    return "Timeline tidak valid. " + " ".join(
        f"[{e['location']}] {e['reason']}. {e['action']}" for e in errors)


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def validate(path, srt=None, profile="draft"):
    report = {"errors": [], "warnings": [], "skipped": [], "summary": {}}
    location = "timeline"

    def note(level, reason, action, where=None):
        report[level].append(dict(location=where or location, reason=reason, action=action))

    def check(condition, reason, action):
        if not condition:
            note("errors", reason, action)

    try:
        data = json.loads(read(path))
        fps = number(data["fps"])
        duration = number(data.get("duration_seconds", data.get("duration")))
        if fps <= 0 or duration <= 0:
            raise ValueError("fps dan durasi harus positif")
        total = frame(duration, fps)
        summary = report["summary"]
        shots = data["shots"]
        if not isinstance(shots, list) or not shots:
            raise ValueError("Daftar shots harus berisi minimal satu shot")
        summary.update(frames=total, video_seconds=float(duration), shots=len(shots))
        for key in ("duration_seconds", "duration"):
            if key in data:
                check(number(data[key]) == duration, "Metadata durasi bertentangan", "Samakan durasi keluaran.")
        if "frame_count" in data:
            check(number(data["frame_count"]) == total, "Total frame berbeda", "Periksa fps dan durasi.")
        if "vo_duration_seconds" in data:
            vo = number(data["vo_duration_seconds"])
            summary["vo_seconds"] = float(vo)
            check(0 <= vo <= duration, "Durasi VO di luar keluaran", "Perpanjang video atau minta keputusan editor.")
        else:
            note("skipped", "Durasi VO belum diberikan", "Ukur rekaman final bila memakai VO.")
        registry = data.get("scene_registry")
        if registry is not None and not isinstance(registry, dict):
            raise ValueError("scene_registry harus berupa objek")
        if registry is None:
            note("skipped", "Registry scene belum tersedia", "Lampirkan hasil pemeriksaan impor bila relevan.")
        previous = Fraction(0)
        ids = set()
        for i, shot in enumerate(shots, 1):
            location = f"shot {i}"
            ident = shot["id"]
            if not isinstance(ident, str) or not ident.strip():
                raise ValueError("ID harus berupa teks berisi")
            location += f" ({ident})"
            check(ident not in ids, "ID ganda", "Gunakan ID unik.")
            ids.add(ident)
            start, end = number(shot["start"]), number(shot["end"])
            first, stop = frame(start, fps), frame(end, fps)
            check(0 <= start < end <= duration and first < stop, "Rentang shot tidak valid", "Periksa batas waktu dan frame.")
            if start != previous:
                delta = first - frame(previous, fps)
                issue = "Gap" if start > previous else "Overlap"
                note("errors", f"{issue}, selisih {delta} frame", "Selaraskan batas dua shot.")
            previous = end
            for key, expected in (("start_frame", first), ("end_frame_exclusive", stop), ("frame_count", stop-first)):
                if key in shot:
                    check(number(shot[key]) == expected, f"{key} berbeda", "Hitung dari batas kumulatif.")
            for event in shot.get("sfx", []):
                check(0 <= number(event["at"]) < end-start, "SFX di luar shot", "Ukur offset dari awal shot.")
            scene = shot.get("scene")
            if scene == "TODO" or (registry is not None and registry.get(scene) != "ok"):
                note("errors" if profile == "master" else "warnings", "Scene belum siap", "Selesaikan scene dan verifikasi impor.")
            if shot.get("frame") and not (Path(path).parent / shot["frame"]).is_file():
                note("skipped", "Berkas frame opsional belum tersedia", "Sertakan aset untuk QC visual.")
        location = "timeline"
        check(previous == duration, "Akhir shot berbeda dari durasi keluaran", "Periksa akhir timeline.")
        if srt is None:
            note("skipped", "Subtitle belum diberikan", "Gunakan --srt untuk memeriksa cue.")
        else:
            location = "subtitle"
            cues = []
            last = Fraction(0)
            stamp = r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})"
            for block in re.split(r"\n\s*\n", read(srt).strip()):
                label, timing, body = block.split("\n", 2)
                location = f"cue {label}"
                match = re.fullmatch(stamp + r" --> " + stamp, timing)
                if not label.isdigit() or not match or not body.strip():
                    raise ValueError("Format cue SRT tidak valid")
                values = list(map(int, match.groups()))
                def timestamp(h, m, s, ms):
                    return 3600*h + 60*m + s + Fraction(ms, 1000)
                start, end = timestamp(*values[:4]), timestamp(*values[4:])
                check(last <= start < end <= duration, "Overlap atau batas cue tidak valid", "Periksa waktu subtitle.")
                if end-start <= Fraction(1, 10) or any(len(line) > 40 for line in body.splitlines()):
                    note("warnings", "Keterbacaan cue perlu ditinjau", "Baca ulang saat pemutaran normal.")
                last = end
                cues.extend(body.split())
            summary["cues"] = len(re.split(r"\n\s*\n", read(srt).strip()))
            location = "subtitle"
            if "locked_text" in data:
                check(cues == data["locked_text"].split(), "Teks berbeda dari referensi terkunci", "Cocokkan transkrip dengan editor.")
            else:
                note("skipped", "Teks acuan belum dikunci", "Tambahkan locked_text untuk perbandingan.")
    except (OSError, ValueError, TypeError, AttributeError, KeyError, ZeroDivisionError, OverflowError) as exc:
        note("errors", f"Input tidak dapat diperiksa ({exc})", "Periksa format, angka, dan berkas masukan.")
    return report
