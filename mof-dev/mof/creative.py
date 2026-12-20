"""Read one direction and one brand for this render. No global profile state."""
import json
import os
import re
import shutil
from pathlib import Path

from .validation import number, read


def bounded(value, minimum, maximum):
    n = number(value)
    if not minimum <= n <= maximum:
        raise ValueError(f"Nilai visual harus berada pada rentang {minimum}–{maximum}.")
    return float(n)


def rgb(value):
    if not isinstance(value,str) or not re.fullmatch("[0-9A-Fa-f]{6}",value):
        raise ValueError("Gunakan enam digit RGB untuk warna profil.")
    return "0x"+value


def load_profile(path):
    data = json.loads(read(path))
    if data["audio_mode"] not in ("silent","voice","mix"):
        raise ValueError("Profil audio harus silent, voice, atau mix.")
    return data


CHAR_WIDTH = 0.58  # average glyph width as a fraction of font size; deliberately a little wide for sans fonts


def wrap_caption(text, size, width, x):
    """Break a caption into lines that fit between the left margin x and the same margin on the right.

    Estimates glyph width instead of measuring the font, so it is approximate. Existing line breaks are kept
    and a single word longer than a line is left whole. Both backends call this, so they break lines alike.
    """
    limit = max(8, int(width * (1 - 2 * x) / (size * CHAR_WIDTH)))
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split():
            if line and len(line) + 1 + len(word) > limit:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}" if line else word
        lines.append(line)
    return "\n".join(lines)


LINE_HEIGHT = 1.2   # drawtext and the browser both space lines about 1.2 x font size
MIN_SIZE = 0.02     # never shrink captions below this fraction of the canvas height
BOTTOM_LIMIT = 0.98


def fit_caption_size(captions, fraction, width, height, x, y):
    """Largest caption size (fraction of height, <= fraction) at which every caption stays on the canvas.

    The caption box grows downward from y, so long captions can run off the bottom. One size is chosen for
    the whole project so type stays consistent between shots. Returns (fraction, shrunk).
    """
    start = size = max(1, round(height * fraction))
    floor = max(1, round(height * min(MIN_SIZE, fraction)))
    room = height * (BOTTOM_LIMIT - y)

    def fits(candidate):
        for text in captions:
            lines = wrap_caption(text, candidate, width, x).count("\n") + 1
            if lines * candidate * LINE_HEIGHT + candidate / 2 > room:
                return False
        return True

    while size > floor and not fits(size):
        size = max(floor, int(size * 0.92))
    if size >= start:
        return fraction, False
    return size / height, True


def design_filters(direction, brand, shot, width, height, stage):
    opts = direction.get("grade",{})
    brightness = bounded(opts.get("brightness",0),-1,1)
    contrast = bounded(opts.get("contrast",1),0,2)
    saturation = bounded(opts.get("saturation",1),0,3)
    filters = [f"eq=brightness={brightness}:contrast={contrast}:saturation={saturation}"]
    title = shot.get("caption")
    if title:
        typography = direction["type"]
        x,y = [bounded(v,0,1) for v in typography["position"]]
        size = max(1,round(height*bounded(typography["size"],0.01,0.5)))
        # Local text file avoids interpreting user text as filtergraph expressions.
        # Bytes, not write_text: text mode turns "\n" into "\r\n" on Windows and drawtext draws the "\r".
        (stage/"caption.txt").write_bytes(wrap_caption(title,size,width,x).encode("utf-8"))
        family = typography.get("font",brand["font"])
        if not re.fullmatch(r"[\w -]{1,80}",family):
            raise ValueError("Nama keluarga font tidak valid.")
        face = f"font='{family}'"
        font_file = brand.get("fonts",{}).get(family)
        if font_file:
            if Path(font_file).name != font_file or not re.fullmatch(r"[\w .-]+\.(?:ttf|otf)",font_file,re.I):
                raise ValueError("Font profil harus berupa nama berkas font.")
            font_dir = os.environ.get("MOF_FONT_DIR")
            if not font_dir and "WINDIR" in os.environ:
                font_dir = Path(os.environ["WINDIR"])/"Fonts"
            if not font_dir:
                raise ValueError("Atur MOF_FONT_DIR ke direktori font terpasang.")
            if not (Path(font_dir)/font_file).is_file():
                raise ValueError(f"Font {font_file} tidak ada di {font_dir}. Atur MOF_FONT_DIR "
                                 "atau hapus pemetaan fonts dari profil.")
            shutil.copyfile(Path(font_dir)/font_file,stage/"face.font")
            face = "fontfile=face.font"
        color = rgb(brand["ink"])
        bg = rgb(brand["accent"])
        filters.append(f"drawtext=textfile=caption.txt:expansion=none:{face}:fontsize={size}:"
                       f"fontcolor={color}:box=1:boxcolor={bg}:boxborderw={max(2,size//4)}:"
                       f"x=w*{x}:y=h*{y}")
    return filters
