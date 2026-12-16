"""Baseline-aware centring and clean squeeze for single-line lettering (a drawing helper for the schedule and room groups).

tools/gfx.py crops every text mask to its ink, so a word with a descender (g, p, q, y) is centred with the descender
included and its body sits high next to words without one; and it squeezes with xscale by nearest-neighbour, which
tears small glyphs apart (an s turns into a colon). Set the TSV `align` column and install the hook:

    import gfx_baseline
    gfx_baseline.install()      # after every other module that wraps gfx.text_mask

    cb  centre on the body: the rect centres the rows above the baseline, the descender hangs below them
        (the mask is padded above by the descender depth). Same raster as `c`.
    cs  as cb, and the squeeze is done on an 8x supersampled render (box filter, ink where coverage >= 0.55), which
        keeps stems and counters whole at xscale 0.7..0.9.

Both centre horizontally like `c`.
"""
import numpy as np
from PIL import Image, ImageDraw

import gfx

SS = 8
THRESHOLD = 0.55


def _draw(r, k):
    f = gfx.font(r["font"], float(r["size"]) * k)
    text = r["text"]
    asc = f.getmetrics()[0]
    pad = 4 * k
    im = Image.new("L", (int(f.getlength(text)) + 2 * pad, f.getbbox("Ag")[3] + 4 * k), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((pad, 2 * k), text, font=f, fill=255)
    return im, 2 * k + asc


def _bottom(r, k):
    """Last ink row of a flat-bottomed capital drawn like the text: the baseline."""
    im, _ = _draw(dict(r, text="H"), k)
    return int(np.flatnonzero(np.array(im).astype(bool).any(axis=1)).max())


def descender_depth(r):
    """Rows of ink below the baseline for the row's text (0 when it has no descender)."""
    im, _ = _draw(r, 1)
    ink = np.flatnonzero(np.array(im).astype(bool).any(axis=1))
    return max(0, int(ink.max()) - _bottom(r, 1))


def squeezed(r):
    """Boolean mask of the text, supersampled, squeezed by xscale, cropped to ink; and its descender depth."""
    im, _ = _draw(r, SS)
    xs = float(r.get("xscale") or 1)
    w = max(1, round(im.width * xs / SS))
    h = im.height // SS
    im = im.crop((0, 0, im.width, h * SS)).resize((w, h), Image.BOX)
    m = np.array(im).astype(float) / 255 >= THRESHOLD
    ys, cols = m.nonzero()
    hb, _ = _draw(dict(r, text="H"), SS)
    hb = hb.crop((0, 0, hb.width, h * SS)).resize((max(1, round(hb.width * xs / SS)), h), Image.BOX)
    base = int(np.flatnonzero((np.array(hb).astype(float) / 255 >= THRESHOLD).any(axis=1)).max())
    desc = max(0, int(ys.max()) - base)
    return m[ys.min():ys.max() + 1, cols.min():cols.max() + 1], desc


def install():
    prev = gfx.text_mask

    def text_mask(r):
        mode = r.get("align")
        if mode not in ("cb", "cs"):
            return prev(r)
        assert "\\n" not in r["text"] and "\n" not in r["text"], "align cb/cs is for single lines"
        if mode == "cs":
            m, desc = squeezed(r)
        else:
            m = prev(dict(r, rot="0", align="c"))
            if m is None:
                return None
            desc = descender_depth(r)
        if desc:
            m = np.vstack([np.zeros((desc, m.shape[1]), bool), m])
        rot = int(r.get("rot") or 0)
        return np.rot90(m, -(rot // 90)) if rot else m

    gfx.text_mask = text_mask
