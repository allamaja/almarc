"""Mix already time-aligned local stems and gate delivery on encoded audio."""
import json
import math
import os
import re
import tempfile
from pathlib import Path

from .master import measure_audio, probe, run


def ff(*args, cwd=None):
    return run("ffmpeg", "-nostdin", "-hide_banner", "-nostats", *args, cwd=cwd)


def stream(path, selector):
    streams = probe(path, "-select_streams", selector, "-show_streams")["streams"]
    if len(streams) != 1:
        raise ValueError(f"Perlu tepat satu stream {selector} pada {path.name}.")
    return streams[0]


def stats(log):
    match = re.search(r'\{\s*"input_i".*?\}', log, re.S)
    if not match:
        raise ValueError("Pengukuran loudnorm gagal.")
    return json.loads(match[0])


def mix(video, stems, output, target=-15, peak=-1):
    if not (-70 <= target <= -5 and -8.5 <= peak <= 0):
        raise ValueError("Target LUFS harus −70 hingga −5 dan batas dBTP −8,5 hingga 0.")
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Pilih nama keluaran MP4 baru.")
    roles = [role for role in ("vo", "ambience", "music", "sfx") if stems.get(role)]
    if "vo" not in roles:
        raise ValueError("Stem VO diperlukan.")
    vs = stream(video, "V")
    duration = float(vs["duration"])
    if not math.isfinite(duration) or duration <= 0 or abs(float(vs["start_time"])) > 1e-5:
        raise ValueError("Video harus memiliki durasi positif dan dimulai pada nol.")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp)
        args, filters = [], []
        for i, role in enumerate(roles):
            path = stems[role]
            stream(path, "a")
            # Decode to PCM first: compressed container duration can include codec padding.
            pcm = folder/f"{role}.wav"
            ff("-i", path, "-map", "0:a:0", "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le", pcm)
            length = int(stream(pcm, "a")["duration_ts"])
            if length > round(duration*48000)+1:
                raise ValueError(f"Stem {role} lebih panjang dari video. Revisi sumber atau perpanjang video.")
            args.extend(["-i", pcm])
            filters.append(f"[{i}:a]apad,atrim=end_sample={round(duration*48000)}[{role}]")
        beds = [role for role in roles if role in ("ambience", "music")]
        parts = ["vo"]
        if beds:
            filters.append("[vo]asplit=2[narration][key]")
            parts = ["narration", "ducked"]
            bed = beds[0]
            if len(beds) == 2:
                filters.append("[ambience][music]amix=inputs=2:normalize=0[bed]")
                bed = "bed"
            filters.append(f"[{bed}][key]sidechaincompress=threshold=0.025:ratio=6:attack=10:release=180[ducked]")
        if "sfx" in roles:
            parts.append("sfx")
        label = parts[0]
        if len(parts) > 1:
            filters.append("".join(f"[{part}]" for part in parts) + f"amix=inputs={len(parts)}:normalize=0[mix]")
            label = "mix"
        premix = folder/"premix.wav"
        ff(*args, "-filter_complex", ";".join(filters), "-map", f"[{label}]", "-c:a", "pcm_f32le", premix)
        base = f"loudnorm=I={target}:TP={peak-0.5}:LRA=11"
        first = stats(ff("-i", premix, "-af", base+":print_format=json", "-f", "null", "-").stderr)
        fields = {"measured_I":"input_i", "measured_TP":"input_tp", "measured_LRA":"input_lra",
                  "measured_thresh":"input_thresh", "offset":"target_offset"}
        if not all(math.isfinite(float(first[key])) for key in fields.values()):
            raise ValueError("Premix terlalu senyap atau pendek untuk normalisasi terukur.")
        second_filter = base + "".join(f":{k}={first[v]}" for k,v in fields.items()) + ":linear=true:print_format=json"
        candidate = folder/"master.mp4"
        second = stats(ff("-i", video, "-i", premix, "-map", "0:V:0", "-map", "1:a:0",
                          "-c:v", "copy", "-af", second_filter, "-ar", "48000", "-c:a", "aac",
                          "-b:a", "256k", "-movflags", "+faststart", candidate).stderr)
        encoded = stream(candidate, "a")
        final = measure_audio(candidate, encoded)
        result = dict(stems=roles, ducked=beds, target_lufs=target, ceiling_dbtp=peak,
                      pass1=first, pass2_filter=second_filter, pass2=second, final=final,
                      duration_seconds=float(encoded["duration"]))
        measured = float(final["lufs"])
        actual_peak = float(final["true_peak_dbtp"])
        if (not math.isfinite(measured) or not math.isfinite(actual_peak) or abs(measured-target) > 0.5
                or actual_peak > peak or abs(result["duration_seconds"]-duration) > 0.022):
            raise ValueError("MP4 gagal verifikasi loudness, peak atau durasi: "+json.dumps(result))
        # Same volume. Create atomically and never overwrite a concurrently created output.
        os.link(candidate, output)
        return result
