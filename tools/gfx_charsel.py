"""Character-select graphics: tools/gfx_save.py (badge tails: fill "ink:0:band<idx>:<xr>") plus

  fill "ink:0:edge"  OBJ 560 c11: repaint the wave edge of the profile plate under the heading in the rect.
                     The Japanese heading hid the edge, so it is rebuilt as a smooth arc through the points
                     read from the visible stretches (above and below the heading): white 111 on the left,
                     a 5 px stripe (108 97 104 104 102), transparent beyond.

OBJ 578 (config / restore defaults) uses palette PALETTES[578] set below.

    python -X utf8 tools/gfx_charsel.py draw|check charsel
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402
import gfx_save  # noqa: E402,F401  (band fill)

# Font column "MochiyTight" (the contest group's hand-fixed 1-bit glyphs: its "s" reads as an s, the font's own as an
# "a"/"ɛ"). Only its mask is borrowed: the rest of gfx_contest's hooks are undone so the other charsel rows draw as before.
_saved = (gfx.text_mask, gfx.draw_rows, gfx.blocks_obj)
import gfx_contest  # noqa: E402

_tight_mask = gfx_contest._tight_mask
gfx.text_mask, gfx.draw_rows, gfx.blocks_obj = _saved
_plain_mask = gfx.text_mask


# Silkscreen-Bold fills its W in (6 x 5 px, no inner strokes). Font column "SilkscreenBoldW": a first "W" is the hand
# drawn bold W below (7 x 5, 2 px outer strokes, 1 px centre stem, visible gaps), the rest is Silkscreen-Bold.
_BOLD_W = ["##...##",
           "##.#.##",
           "##.#.##",
           "#######",
           ".##.##."]


def _mask_with_tight(r):
    if r["font"] == "MochiyTight":
        return _tight_mask(r)
    if r["font"] == "SilkscreenBoldW" and r["text"][:1] in "Ww":
        w = np.array([[c == "#" for c in row] for row in _BOLD_W])
        rest = _plain_mask(dict(r, font="Silkscreen-Bold.ttf", text=r["text"][1:], rot="0"))
        h = max(w.shape[0], rest.shape[0])
        m = np.zeros((h, w.shape[1] + 1 + rest.shape[1]), bool)
        m[h - w.shape[0]:, :w.shape[1]] = w
        m[h - rest.shape[0]:, w.shape[1] + 1:] = rest
        rot = int(r.get("rot") or 0)
        return np.rot90(m, -(rot // 90)) if rot else m
    return _plain_mask(r)


gfx.text_mask = _mask_with_tight

EDGE_PTS =[(0, 28), (6, 31), (12, 34), (20, 36), (45, 36), (65, 35), (78, 35), (84, 33), (90, 30), (96, 29)]
STRIPE = [108, 97, 104, 104, 102]

_erase = gfx_plate.erase


def erase(a, rect, spec):
    if spec.endswith((":stripe", ":skip")):
        x, y, w, h = map(int, rect.split(","))
        a = a.copy()
        if spec.endswith(":stripe"):
            # Continue the gold rule behind the heading from the exposed edge.
            a[y:y+h, x:x+w] = a[191, x:x+w].copy()
        else:
            # Extend the original slider under the Japanese skip lettering.
            a[y:y+h, x:x+w] = 255
            a[14:y+h, x:92] = a[107, x:92].copy()
        return a
    if not spec.endswith(":edge"):
        return _erase(a, rect, spec)
    x, y, w, h = map(int, rect.split(","))
    a = a.copy()
    ys = [p[0] for p in EDGE_PTS]
    xs = [p[1] for p in EDGE_PTS]
    for yy in range(y, y + h):
        xe = int(round(np.interp(yy, ys, xs)))
        for xx in range(x, x + w):
            if xx <= xe - 5:
                a[yy, xx] = 111
            elif xx <= xe:
                a[yy, xx] = STRIPE[xx - (xe - 4)]
            else:
                a[yy, xx] = 0
    return a


gfx_plate.erase = erase

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
