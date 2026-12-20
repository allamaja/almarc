"""Backend registry for the render contract (version 0.1). See docs/backend-contract.md.

A backend is any object with `capabilities` (dict) and `render(project, output, layout, no_music=False,
preview=None, brand=None, direction=None) -> dict`. It raises ValueError for rejected input, returns a
report that matches schemas/render-report.schema.json, and never overwrites an existing output file.
"""
from .composition import render as ffmpeg_render
from .remotion_backend import RemotionBackend

CONTRACT_VERSION = "0.1"


class FFmpegBackend:
    capabilities = dict(
        name="ffmpeg", contract=CONTRACT_VERSION, orientations=["portrait", "landscape"],
        inputs=["photo", "footage"], text=True, overlays=["rect"], camera=["focus", "zoom"],
        motion=[], partial_render="frame-range", audio="mix", deterministic=True, fps="any",
        tools=["ffmpeg", "ffprobe"])

    def render(self, project, output, layout, no_music=False, preview=None, brand=None, direction=None):
        return ffmpeg_render(project, output, layout, no_music, preview, brand, direction)


BACKENDS = {"ffmpeg": FFmpegBackend(), "remotion": RemotionBackend()}


def pilih(style, data, env=None):
    """Choose a backend for `--backend auto`. Returns (name, reason). Never installs anything."""
    from . import lingkungan
    from .composition import motion_requests
    env = env or lingkungan.laporan()
    asked = motion_requests(style)
    photos = all(shot.get("kind") == "photo" for shot in data["shots"])
    if not asked:
        return "ffmpeg", "Arah visual tidak meminta gerak, jadi backend acuan ffmpeg dipakai."
    names = ", ".join(asked)
    if "remotion" in env["bisa"] and photos:
        return "remotion", f"Arah visual meminta gerak ({names}) dan Remotion siap."
    if not photos:
        return "ffmpeg", (f"Arah visual meminta gerak ({names}), tetapi ada shot footage dan backend remotion hanya mendukung foto. "
                          "Memakai ffmpeg: gerak tidak ditampilkan.")
    missing = "; ".join(item["item"] for item in env["belum"]) or "Remotion belum siap"
    return "ffmpeg", (f"Arah visual meminta gerak ({names}), tetapi Remotion belum siap ({missing}). Memakai ffmpeg: gerak tidak "
                      "ditampilkan. Jalankan `python -B -m mof lingkungan` untuk langkah pemasangan yang perlu persetujuan Anda.")


def get(name):
    try:
        return BACKENDS[name]
    except KeyError:
        raise ValueError(f"Backend {name!r} tidak dikenal. Tersedia: {', '.join(sorted(BACKENDS))}.") from None
