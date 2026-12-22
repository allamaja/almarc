"""Render shot-local footage, stills and graphic overlays using local FFmpeg.

`plan` (input checks) and `deliver` (audio, rights and unsupported-feature warnings) are shared with
other backends so every backend applies the same rules before and after its own render step.
"""
import json
import os
import re
import tempfile
from pathlib import Path

from . import rights
from .audio import ff, mix, stream
from .creative import bounded, design_filters, fit_caption_size, load_profile
from .validation import explain, frame, number, read, validate

REVEALS = ("fade",)


def asset(folder, name):
    path = (folder/name).resolve(strict=True)
    if not path.is_file() or not path.is_relative_to(folder):
        raise ValueError("Simpan setiap sumber di dalam folder proyek.")
    return path


def motion_requests(style):
    """Names of motion features the direction file asks for."""
    asked = []
    if style.get("camera", {}).get("drift"):
        asked.append("camera-drift")
    if style.get("type", {}).get("reveal"):
        asked.append("caption-fade")
    return asked


def check_motion(style):
    drift = style.get("camera", {}).get("drift")
    if drift is not None:
        if not isinstance(drift, dict) or not ({"zoom_to", "focus_to"} & set(drift)):
            raise ValueError("camera.drift harus berisi zoom_to dan atau focus_to.")
        if "zoom_to" in drift:
            bounded(drift["zoom_to"], 1, 4)
        if "focus_to" in drift:
            fx, fy = map(number, drift["focus_to"])
            if not (0 <= fx <= 1 and 0 <= fy <= 1):
                raise ValueError("camera.drift.focus_to harus berada pada rentang 0–1.")
    reveal = style.get("type", {}).get("reveal")
    if reveal is not None and reveal not in REVEALS:
        raise ValueError(f"type.reveal harus salah satu dari {', '.join(REVEALS)}.")


def overlay_boxes(shot, layout):
    """Validated rectangles (x, y, w, h as fractions of the canvas, and an RGB string) for one shot."""
    boxes = []
    for box in shot.get("overlays", {}).get(layout, []):
        bx, by, bw, bh = map(number, box["rect"])
        color = box["color"]
        if not (0 <= bx < bx+bw <= 1 and 0 <= by < by+bh <= 1 and re.fullmatch(r"[0-9a-fA-F]{6}", color)):
            raise ValueError("Overlay memerlukan rect relatif di kanvas dan warna RGB enam digit.")
        boxes.append((bx, by, bw, bh, color))
    return boxes


def shot_focus(style, shot, layout):
    """Crop focus (x, y) in 0–1 for one shot and orientation.

    The shot's own focus for this orientation wins; the direction's camera.focus is the default for shots
    that set none; the centre is the last resort. Shared by every backend so they cannot disagree.
    """
    own = shot.get("focus", {}).get(layout)
    x, y = map(number, own if own is not None else style.get("camera", {}).get("focus", [0.5, 0.5]))
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise ValueError("Titik fokus harus berada pada rentang 0–1.")
    return x, y


def plan(project, output, layout, preview=None, brand=None, direction=None):
    """Validate a render request and return everything a backend needs. Raises ValueError on bad input."""
    errors = validate(project, profile="master")["errors"]
    if errors:
        raise ValueError(explain(errors))
    data = json.loads(read(project))
    folder = project.resolve().parent
    if bool(brand) != bool(direction):
        raise ValueError("Pilih berkas brand dan arah visual bersama.")
    profile = load_profile(brand) if brand else None
    style = json.loads(read(direction)) if direction else {}
    if not profile:
        for shot in data["shots"]:
            if shot.get("caption") or "asset_role" in shot:
                raise ValueError(f"Shot {shot['id']} memakai caption atau asset_role. "
                                 "Tambahkan --brand dan --direction, atau hapus bidang itu.")
    check_motion(style)
    fitted = None
    captions = [s["caption"] for s in data["shots"] if s.get("caption")]
    if profile and captions and "type" in style:
        typography = style["type"]
        old_size = bounded(typography["size"], 0.01, 0.5)
        new_size, shrunk = fit_caption_size(captions, old_size, *data["formats"].get(layout, (2, 2)),
                                            *(bounded(v, 0, 1) for v in typography["position"]))
        if shrunk:
            typography["size"] = new_size
            fitted = (old_size, new_size)
    fps = number(data["fps"])
    if layout not in data["formats"]:
        raise ValueError(f"Format {layout} tidak ada di proyek ini.")
    width, height = data["formats"][layout]
    if any(type(v) is not int or v < 2 or v % 2 for v in (width, height)):
        raise ValueError("Ukuran kanvas harus berupa bilangan genap positif.")
    if (layout == "portrait" and width >= height) or (layout == "landscape" and width <= height):
        raise ValueError("Ukuran kanvas tidak sesuai orientasi.")
    duration = number(data.get("duration_seconds", data.get("duration")))
    total = frame(duration, fps)
    first, stop = preview if preview is not None else (0, total)
    if not 0 <= first < stop <= total:
        raise ValueError("Rentang preview harus berada dalam master [awal, akhir).")
    if output.suffix.lower() != ".mp4":
        raise ValueError("Nama keluaran harus berakhiran .mp4.")
    if output.exists():
        raise ValueError(f"Berkas {output.name} sudah ada. Pilih nama keluaran baru agar render lama tidak tertimpa.")
    return dict(data=data, folder=folder, profile=profile, style=style, mode=profile["audio_mode"] if profile else "mix",
                fps=fps, width=width, height=height, total=total, first=first, stop=stop, layout=layout,
                caption_fit=fitted)


def shot_source(p, shot, brand):
    if p["profile"] and "asset_role" in shot:
        if shot["asset_role"] not in p["profile"]["assets"]:
            raise ValueError(f"Shot {shot['id']}: peran aset {shot['asset_role']!r} tidak ada di profil.")
        return asset(brand.resolve().parent, p["profile"]["assets"][shot["asset_role"]])
    if "asset" in shot:
        return asset(p["folder"], shot["asset"])
    raise ValueError(f"Shot {shot['id']} perlu asset atau asset_role.")


def deliver(p, picture, output, project, brand, no_music, preview, supported_motion=()):
    """Turn a silent picture file into the final output and build the contract report."""
    report = dict(format=p["layout"], width=p["width"], height=p["height"], frames=p["stop"] - p["first"],
                  frame_range=[p["first"], p["stop"]])
    if p["profile"]:
        report.update(brand=p["profile"]["nama"], direction=p["style"]["name"], audio_mode=p["mode"])
    if preview is not None or p["mode"] == "silent":
        os.link(picture, output)
        report["mode"] = "preview-visual" if preview is not None else "silent"
    else:
        folder, data, mode = p["folder"], p["data"], p["mode"]
        stems = {k: asset(folder, v) for k, v in data["audio"].items() if k in ("vo", "ambience", "sfx", "music")
                 and not (no_music and k == "music") and (mode != "voice" or k == "vo")}
        report["audio"] = mix(picture, stems, output)
    warnings = rights.check(project, brand)
    if p.get("caption_fit"):
        before, after = p["caption_fit"]
        warnings.append(rights.warn("caption-diperkecil", "type.size",
                                    f"Caption terpanjang tidak muat di kanvas, ukuran huruf diperkecil dari {before:.3f} "
                                    f"menjadi {after:.3f} tinggi kanvas untuk semua shot.",
                                    "Persingkat caption, atau turunkan type.position di arah visual."))
    for name in motion_requests(p["style"]):
        if name not in supported_motion:
            warnings.append(rights.warn("fitur-tidak-didukung", name,
                                        f"Arah visual meminta {name}, tetapi backend ini tidak mendukungnya.",
                                        "Gunakan backend yang mendeklarasikan fitur itu, atau hapus dari arah visual."))
    if warnings:
        report["warnings"] = warnings
    return report


def render(project, output, layout, no_music=False, preview=None, brand=None, direction=None):
    p = plan(project, output, layout, preview, brand, direction)
    data, folder, profile, style = p["data"], p["folder"], p["profile"], p["style"]
    fps, width, height, first, stop = p["fps"], p["width"], p["height"], p["first"], p["stop"]
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp).resolve()
        clips = []
        for shot in data["shots"]:
            start,end = (frame(number(shot[k]),fps) for k in ("start","end"))
            lo,hi = max(first,start),min(stop,end)
            if lo >= hi:
                continue
            source = shot_source(p, shot, brand)
            kind = shot["kind"]
            if kind not in ("photo","footage"):
                raise ValueError("Jenis sumber harus photo atau footage.")
            options = ["-loop","1","-framerate",fps] if kind=="photo" else []
            camera = style.get("camera",{})
            x,y = shot_focus(style,shot,layout)
            zoom = bounded(camera.get("zoom",1),1,4)
            chain = [f"fps={fps}",f"scale={2*round(width*zoom/2)}:{2*round(height*zoom/2)}:force_original_aspect_ratio=increase",
                     f"crop={width}:{height}:(iw-ow)*{float(x)}:(ih-oh)*{float(y)}","setsar=1"]
            for bx,by,bw,bh,color in overlay_boxes(shot, layout):
                chain.append(f"drawbox=x=iw*{float(bx)}:y=ih*{float(by)}:w=iw*{float(bw)}:h=ih*{float(bh)}:color=0x{color}:t=fill")
            if profile:
                chain.extend(design_filters(style,profile,shot,width,height,stage))
            chain.extend([f"trim=start_frame={lo-start}:end_frame={hi-start}","setpts=PTS-STARTPTS"])
            inputs = [*options,"-i",source]
            graph = ["-map","0:V:0","-vf",",".join(chain)]
            if profile and style.get("show_character") and profile.get("character"):
                inputs.extend(["-i",asset(brand.resolve().parent,profile["character"])])
                graph = ["-filter_complex","[0:v]"+",".join(chain)+f"[bg];[1:v]scale={max(2,width//9)}:-1[fg];"
                         "[bg][fg]overlay=x=W-w-W*0.04:y=H*0.05[out]","-map","[out]"]
            clip = stage/f"s{len(clips):05}.mp4"
            ff(*inputs,*graph,"-an","-frames:v",hi-lo,
               "-c:v","libx264","-crf","17","-bf","0","-pix_fmt","yuv420p",clip,cwd=stage)
            if int(stream(clip,"V")["nb_frames"]) != hi-lo:
                raise ValueError(f"Sumber shot {shot['id']} terlalu pendek.")
            clips.append(clip)
        listing = stage/"clips.txt"
        listing.write_text("".join(f"file '{clip.name}'\n" for clip in clips),encoding="ascii")
        picture = stage/"picture.mp4"
        # Rebuild packet timestamps from frame index to avoid concat's duration rounding.
        ff("-f","concat","-safe","1","-i",listing,"-c:v","copy","-bsf:v",
           f"setts=time_base=1/{fps.numerator}:pts=N*{fps.denominator}:dts=N*{fps.denominator}:duration={fps.denominator}",
           "-video_track_timescale",fps.numerator,picture)
        vs = stream(picture,"V")
        if int(vs["nb_frames"]) != stop-first or abs(number(vs["duration"])-(stop-first)/fps) > number("0.00001"):
            raise ValueError("Jumlah frame atau durasi hasil penggabungan berbeda dari timeline.")
        return deliver(p, picture, output, project, brand, no_music, preview)
