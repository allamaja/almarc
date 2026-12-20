"""Measure media files before planning a timeline: duration and basic stream facts."""
from pathlib import Path

from .master import probe
from .validation import number

TOLERANCE = number("0.05")  # seconds


def measure(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"Berkas tidak ditemukan: {path.name}")
    info = probe(path, "-show_format", "-show_streams")
    result = dict(file=path.name, duration_seconds=float(info["format"]["duration"]), streams=[])
    for stream in info["streams"]:
        item = dict(type=stream["codec_type"], codec=stream.get("codec_name"))
        if stream["codec_type"] == "video":
            item.update(width=stream.get("width"), height=stream.get("height"), fps=stream.get("r_frame_rate"))
        if stream["codec_type"] == "audio":
            item.update(channels=stream.get("channels"), sample_rate=stream.get("sample_rate"))
        result["streams"].append(item)
    return result


def ukur(paths, target=None):
    items = [measure(p) for p in paths]
    if target is not None:
        goal = number(target)
        for item in items:
            gap = number(str(round(item["duration_seconds"], 3))) - goal
            item["target_seconds"] = float(goal)
            item["selisih_detik"] = round(float(gap), 3)
            item["status"] = "sama" if abs(gap) <= TOLERANCE else "lebih-panjang" if gap > 0 else "lebih-pendek"
    return dict(files=items)
