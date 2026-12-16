"""tools/gfx_plate.py plus a fill "ink:0:band<idx>:<xr>" for the save screen's type-badge tails (OBJ 1307 c25-c30).

The badge's label sits on a pale tail that is only a strip (x 0..xr) with a rounded bottom; the Japanese outline cut
into it, so inpainting rebuilds a blob. This rebuilds the strip: inside the rect, columns 0..xr become `idx`
(rounded bottom-right corner), everything else becomes transparent.

    python -X utf8 tools/gfx_save.py draw|check save
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402

_erase = gfx_plate.erase


def erase(a, rect, spec):
    if ":band" not in spec:
        return _erase(a, rect, spec)
    bits = spec.split(":")
    idx, xr = int(bits[2][4:]), int(bits[3])
    x, y, w, h = map(int, rect.split(","))
    a = a.copy()
    a[y:y + h, x:x + w] = 0
    r = (xr + 1) // 2 + 1
    for yy in range(y, y + h):
        for xx in range(0, xr + 1):
            d = yy - (y + h - 1 - r)
            if d > 0 and xx - (xr - r) > 0 and (xx - (xr - r)) ** 2 + d * d > r * r:
                continue
            a[yy, xx] = idx
    return a


gfx_plate.erase = erase

_text_mask = gfx.text_mask


def text_mask(r):
    """gfx.text_mask, plus xscale `<s>gN` (e.g. `1g4`, `0.9g4`): one line, the words squeezed by s (nearest) and set
    N px apart. A plain squeeze or a font space gives a 2 px word gap that the 1 px outlines eat, so "To Contest"
    read as one word."""
    xs = str(r.get("xscale") or "1")
    if "g" not in xs:
        return _text_mask(r)
    scale, gap = float(xs.split("g")[0]), int(xs.split("g")[1])
    f = gfx.font(r["font"], r["size"])
    lh = max(f.getbbox("Ag")[3], 1)
    parts = []
    for wd in r["text"].split():
        im = Image.new("L", (int(f.getlength(wd)) + 8 + 2 * int(float(r["size"])), lh + 8), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((4, 2), wd, font=f, fill=255)
        m = np.array(im) > 127
        cols = np.nonzero(m.any(axis=0))[0]
        m = m[:, cols.min():cols.max() + 1]
        if scale != 1:
            m = np.array(Image.fromarray(m.astype(np.uint8) * 255).resize(
                (max(1, round(m.shape[1] * scale)), m.shape[0]), Image.NEAREST)) > 127
        if parts:
            parts.append(np.zeros((m.shape[0], gap), bool))
        parts.append(m)
    m = np.concatenate(parts, axis=1)
    ys, _ = m.nonzero()
    m = m[ys.min():ys.max() + 1]
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


gfx.text_mask = text_mask

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
