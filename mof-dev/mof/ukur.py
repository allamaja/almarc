"""Measure media files before planning a timeline: duration and basic stream facts."""
import math
from pathlib import Path

from .master import SILENCE_FILTER, probe, run, silence_events
from .validation import number

TOLERANCE = number("0.05")  # seconds


def pause_review(path, info, duration, margin):
    """Report low-level intervals on a zero-based audio clock; never write media."""
    report = dict(margin_seconds=margin, threshold_db=-50, minimum_pause_seconds=0.5,
                  pauses=[], suggested_range=None)
    streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
    if len(streams) != 1:
        report["status"] = "no_audio" if not streams else "multiple_audio_streams"
        return report
    stream = streams[0]
    if len(info["streams"]) > 1 and ("start_time" not in stream or "start_time" not in info["format"]):
        report["status"] = "review_stream_timing"
        return report
    audio_length = stream.get("duration")
    if not audio_length and len(info["streams"]) == 1:
        audio_length = duration
    media_start = float(info["format"].get("start_time", 0))
    audio_start = float(stream.get("start_time", media_start))
    if not audio_length or abs(audio_start - media_start) > 0.001 or abs(float(audio_length) - duration) > 0.001:
        report["status"] = "review_stream_timing"
        return report
    log = run("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", path,
              "-map", f"0:{stream['index']}", "-af", "asetpts=PTS-STARTPTS," + SILENCE_FILTER,
              "-f", "null", "-").stderr
    start = None
    for event, value in silence_events(log):
        point = min(duration, max(0.0, float(value)))
        if event == "start":
            start = point
        elif start is not None:
            report["pauses"].append([start, point])
            start = None
    pauses = report["pauses"]
    first, last = 0.0, duration
    if pauses and pauses[0][0] <= 0.001:
        if pauses[0][1] >= duration - 0.001:
            report["status"] = "all_quiet"
            return report
        first = max(0.0, pauses[0][1] - margin)
    if pauses and pauses[-1][1] >= duration - 0.001:
        last = min(duration, pauses[-1][0] + margin)
    report["status"] = "no_edge_change"
    if first > 0 or last < duration:
        report.update(status="review_required", suggested_range=dict(in_seconds=first, out_seconds=last))
    return report


def measure(path, margin=None):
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
    if margin is not None:
        result["pause_review"] = pause_review(path, info, result["duration_seconds"], margin)
    return result


def ukur(paths, target=None, margin=None):
    if margin is not None and (not math.isfinite(margin) or margin < 0):
        raise ValueError("Margin jeda harus berupa detik nonnegatif dan terbatas.")
    items = [measure(p, margin) for p in paths]
    if target is not None:
        goal = number(target)
        for item in items:
            gap = number(str(round(item["duration_seconds"], 3))) - goal
            item["target_seconds"] = float(goal)
            item["selisih_detik"] = round(float(gap), 3)
            item["status"] = "sama" if abs(gap) <= TOLERANCE else "lebih-panjang" if gap > 0 else "lebih-pendek"
    return dict(files=items)
