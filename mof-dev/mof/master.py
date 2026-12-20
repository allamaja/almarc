"""Inspect decoded masters and build a portable visual review sheet."""
import base64
import html
import json
import math
import os
import re
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

from .validation import frame, number, read, validate


def run(tool, *args, cwd=None):
    try:
        result = subprocess.run([tool, *map(str, args)], capture_output=True,
                                encoding="utf-8", errors="replace", timeout=600, cwd=cwd)
    except FileNotFoundError:
        raise ValueError(f"{tool} tidak ditemukan di PATH. Jalankan `python -B -m mof doctor --task video` "
                         "untuk petunjuk pemasangan, lalu buka terminal baru.") from None
    if result.returncode:
        raise ValueError(result.stderr.strip()[-1200:] or f"{tool} gagal")
    return result


def probe(media, *args):
    return json.loads(run("ffprobe", "-v", "error", *args, "-of", "json", media).stdout)


SILENCE_FILTER = "silencedetect=n=-50dB:d=0.5"


def silence_events(log):
    return re.findall(r"silence_(start|end): ([\d.eE+-]+)", log)


def measure_audio(media, stream):
    log = run("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", media,
              "-map", f"0:{stream['index']}", "-af",
              SILENCE_FILTER + ",loudnorm=print_format=json",
              "-f", "null", "-").stderr
    match = re.search(r'\{\s*"input_i".*?\}', log, re.S)
    if not match:
        raise ValueError("Hasil loudness tidak tersedia.")
    levels = json.loads(match[0])
    return {"lufs": levels["input_i"], "true_peak_dbtp": levels["input_tp"],
            "silence": silence_events(log)}


def samples(data, fps):
    rows = []
    for shot in data["shots"]:
        start = frame(number(shot["start"]), fps)
        end = frame(number(shot["end"]), fps)
        label = shot.get("label", shot.get("title", ""))
        row = dict(id=shot["id"], start=start, end=end, label=str(label),
                   transition=str(shot.get("transition", "")))
        row["images"] = [("Awal", start), ("Tengah", (start+end-1)//2), ("Akhir", end-1)]
        rows.append(row)
    labeled = [row for row in rows if row["label"]]
    if labeled:
        longest = max(labeled, key=lambda row: len(row["label"]))
        longest["longest"] = True
        shot = data["shots"][rows.index(longest)]
        when = number(shot.get("label_at", shot["start"]))
        index = math.floor(when * fps)
        if not longest["start"] <= index < longest["end"]:
            raise ValueError("label_at di luar rentang frame shot.")
        longest["images"].append(("Label terpanjang", index))
    return rows


def sheet(media, rows, fps, destination):
    indices = sorted({i for row in rows for _, i in row["images"]})
    images = {}
    with tempfile.TemporaryDirectory() as tmp:
        # Bound command length on Windows. Each batch uses absolute frame indices.
        for offset in range(0, len(indices), 160):
            batch = indices[offset:offset+160]
            selector = "+".join(f"eq(n\\,{i})" for i in batch)
            run("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", media, "-map", "0:V:0",
                "-vf", f"select={selector},scale=320:-2", "-fps_mode", "vfr",
                "-frames:v", len(batch), Path(tmp)/"frame-%06d.jpg")
            for n, i in enumerate(batch, 1):
                file = Path(tmp)/f"frame-{n:06}.jpg"
                images[i] = base64.b64encode(file.read_bytes()).decode()
                file.unlink()
    parts = ['<!doctype html><html lang="id"><meta charset="utf-8"><title>Lembar inspeksi</title>',
             '<style>body{font:16px system-ui;margin:2rem}section{break-inside:avoid}figure{display:inline-block;margin:.4rem}img{width:240px;max-width:100%}</style>',
             '<h1>Lembar inspeksi visual</h1>']
    for row in rows:
        parts.append(f"<section><h2>{html.escape(row['id'])}</h2><p>{float(row['start']/fps):.3f}–{float(row['end']/fps):.3f} s · "
                     f"{html.escape(row['label'])} · {html.escape(row['transition'])}</p>")
        for role, index in row["images"]:
            parts.append(f'<figure><img alt="Frame {index}" src="data:image/jpeg;base64,{images[index]}">'
                         f'<figcaption>{role} · frame {index} · {float(index/fps):.3f} s</figcaption></figure>')
        parts.append("</section>")
    parts.append("</html>")
    # Commit only after every frame is present and HTML has been written.
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as out:
        temp = Path(out.name)
    try:
        temp.write_text("\n".join(parts), encoding="utf-8")
        os.replace(temp, destination)
    finally:
        temp.unlink(missing_ok=True)


def inspect(media, timeline, profile, destination=None):
    report = {"errors": [], "warnings": [], "streams": [], "audio": [],
              "manual": ["Tinjau transisi dan label di layar tujuan.", "Putar master pada kecepatan normal untuk menilai ritme serta sinkronisasi suara."]}
    errors, warnings = report["errors"], report["warnings"]
    try:
        media = Path(media).resolve(strict=True)
        timeline = Path(timeline).resolve(strict=True)
        if destination and (Path(destination).resolve() in (media, timeline) or Path(destination).suffix.lower() != ".html"):
            raise ValueError("Gunakan path keluaran HTML yang terpisah dari input.")
        validation = validate(timeline, profile="master")
        if validation["errors"]:
            errors.extend(e["location"] + ": " + e["reason"] for e in validation["errors"])
            return report
        data = json.loads(read(timeline))
        fps = number(data["fps"])
        duration = number(data.get("duration_seconds", data.get("duration")))
        streams = probe(media, "-show_streams")["streams"]
        videos = [s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
        audio = [s for s in streams if s["codec_type"] == "audio"]
        if len(videos) != 1:
            raise ValueError("Master membutuhkan tepat satu stream gambar bergerak.")
        if bool(audio) != (profile == "bersuara"):
            errors.append("Jumlah stream audio tidak sesuai profil.")
        for s in [*videos, *audio]:
            length = s.get("duration")
            start = s.get("start_time")
            report["streams"].append(dict(index=s["index"], type=s["codec_type"], duration=length, start=start))
            if length is None or abs(number(length)-duration) > 1/fps:
                errors.append(f"Durasi stream {s['index']} tidak tersedia atau meleset lebih dari satu frame.")
            if start is None or abs(number(start)) > 1/fps:
                errors.append(f"Awal stream {s['index']} tidak dapat dikonfirmasi pada awal timeline.")
        video = videos[0]
        frames = probe(media, "-select_streams", str(video["index"]), "-show_frames",
                       "-show_entries", "frame=best_effort_timestamp")["frames"]
        tick = number(video["time_base"])
        stamps = [int(f["best_effort_timestamp"]) for f in frames]
        expected = frame(duration, fps)
        # Compare cumulative presentation times to the ideal grid, allowing tick quantization.
        cfr = bool(stamps) and all(abs((pts-stamps[0])*tick-i/fps) <= tick/2
                                   for i, pts in enumerate(stamps)) and all(a < b for a,b in zip(stamps, stamps[1:]))
        report.update(frames=len(stamps), expected_frames=expected, cfr=cfr)
        if not cfr or len(stamps) != expected:
            errors.append("Cadence atau jumlah frame berbeda dari timeline.")
        log = run("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", media, "-map", f"0:{video['index']}",
                  "-vf", "blackdetect=d=0.2,freezedetect=n=-60dB:d=0.5", "-f", "null", "-").stderr
        report["black"] = re.findall(r"black_start:([\d.eE+-]+) black_end:([\d.eE+-]+)", log)
        report["freeze"] = re.findall(r"freeze_(start|end):\s*([\d.eE+-]+)", log)
        for name in ("black", "freeze"):
            if report[name]:
                warnings.append(f"Tinjau interval {name}.")
        for stream in audio:
            levels = measure_audio(media, stream)
            report["audio"].append(dict(stream=stream["index"], **levels))
            if levels["silence"] or not -16 <= float(levels["lufs"]) <= -14 or float(levels["true_peak_dbtp"]) > -1:
                warnings.append(f"Tinjau jeda dan level pada stream audio {stream['index']}.")
        if destination and not errors:
            rows = samples(data, fps)
            sheet(media, rows, fps, Path(destination))
            report["sheet"] = str(destination)
            if not any(row["label"] for row in rows):
                warnings.append("Timeline belum memuat label untuk diperiksa.")
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        errors.append(str(exc))
    return report
