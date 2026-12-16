"""tools/gfx_plate.py (clean:/ink: bases) with the extras (omake) palettes of gfx_shops.

    python -X utf8 tools/gfx_extras.py export|draw|check ...   (same arguments as tools/gfx.py)

The build's own `gfx.apply` needs the 1264-1271 entries in gfx.PALETTES (shared code); see the agent report.
"""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401  (wraps gfx.draw_rows)

gfx.PALETTES.update({n: "Bg/omake_bg_s.NCLR" for n in range(1264, 1272)})

# Drop shadow for the minigame/menu Back and OK buttons. The Japanese lettering sits in a 1 px dark-orange ring
# (palette index row*16+9) with a 2 px olive drop shadow (row*16+1) on its low-x side (stored sideways: low x = screen
# bottom), both laid over the plate. Erase them, then give the English lettering a ring (outline2) and a shadow
# that follow its own letter shapes. Spec, on an empty-text row (listed before the `ink:` erase row of the same
# image):
#     fill  ink:<shadow>,<ring>:r3:s<shadow>:w<width>   outline2 = <ring index>
#   r3  never erase a shadow/ring index (1, 9 of a palette row) within 2 px of a transparent pixel (keeps the
#       plate's rim and its lip line); other listed indices (the lettering's white outline) go wherever they are
#   s/w shadow palette index and width in px
# After the lettering is drawn, every non-lettering plate pixel 1..w px below a lettering pixel (low x) that is
# also 3+ px away from transparency is set to the shadow index.
_erase_mask = gfx_plate.erase_mask


def _near_clear(a, n):
    z = np.pad(a == 0, n, constant_values=True)
    out = z.copy()
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            out |= np.roll(np.roll(z, dy, 0), dx, 1)
    return out[n:-n, n:-n] if n else out


def erase_mask(a, rect, spec):
    mask = _erase_mask(a, rect, spec)
    r = next((int(p[1:]) for p in spec[4:].split(":")[1:] if p[:1] == "r" and p[1:].isdigit()), None)
    if r:  # only the shadow/ring indices (1, 9) are held back near the rim: the lettering's own colours always go
        mask &= ~(_near_clear(a, r - 1) & np.isin(a % 16, (1, 9)))
    return mask


gfx_plate.erase_mask = erase_mask

# Token `n` on an `ink:` spec: inpaint the hole from face colours only (never copy the ring/rim index 9) while any
# face neighbour exists. For plates whose lettering sits right at the rim, plain inpainting floods the hole with the
# rim's dark orange (the pressed Select plate, 1270 c37).
_erase = gfx_plate.erase


def _inpaint_face(a, mask, no9):
    """Like gfx_plate.inpaint, but a transparent pixel is never a source (a hole beside the plate edge must not turn
    transparent), and with no9 the ring/rim index 9 is only used when no face neighbour exists."""
    a = a.copy()
    todo = mask.copy()
    h, w = a.shape
    allow9 = not no9
    for _ in range(128):
        if not todo.any():
            break
        new, filled = a.copy(), np.zeros_like(todo)
        for y, x in zip(*np.nonzero(todo)):
            vals = [a[yy, xx] for yy in range(max(0, y - 1), min(h, y + 2)) for xx in range(max(0, x - 1), min(w, x + 2))
                    if not todo[yy, xx] and a[yy, xx] and a[yy, xx] // 16 == a[y, x] // 16
                    and (allow9 or a[yy, xx] % 16 != 9)]
            if vals:
                new[y, x] = collections.Counter(vals).most_common(1)[0][0]
                filled[y, x] = True
        if not filled.any():
            if allow9:
                break
            allow9 = True
        a, todo = new, todo & ~filled
    return a


# Plate top edge. The plate is symmetric about x = 11.5 (stored sideways: low x = screen bottom, high x = top), so its
# top edge in each row is 23 - (the bottom edge's x), as the untouched end-cap rows 3-5 and 40-44 confirm. The
# Japanese glyph outlines bulged over that edge (up to 7 px of humps and light patches); cut everything beyond it
# and redraw the rim there: 9 on the edge with a light 15 beside it (two 9s on the slanted corner rows).
_CENTRE = 23


def _retop(a):
    a = a.copy()
    row = int(np.bincount(a[a > 0] // 16).argmax())
    for y in range(a.shape[0]):
        xs = np.nonzero(a[y])[0]
        if not len(xs):
            continue
        edge = _CENTRE - int(xs.min())
        if xs.max() <= edge:
            continue
        a[y, edge + 1:] = 0
        a[y, edge] = row * 16 + 9
        if xs.min() == 3:
            a[y, edge - 1] = row * 16 + 15
        else:
            a[y, edge - 1] = row * 16 + 9
            a[y, edge - 2] = row * 16 + 15
    return a


def erase(a, rect, spec):
    toks = spec[4:].split(":")[1:]
    out = _inpaint_face(a, erase_mask(a, rect, spec), "n" in toks)
    if any(t[:1] == "w" and t[1:].isdigit() for t in toks):  # the drop-shadow row: rebuild the plate's top edge too
        out = _retop(out)
    return out


gfx_plate.erase = erase


def _drop_spec(rows):
    for r in rows:
        parts = r["fill"].split(":")
        if parts[0] == "ink" and not r["text"] and any(p[:1] == "w" and p[1:].isdigit() for p in parts[1:]):
            tok = {p[:1]: int(p[1:]) for p in parts[2:] if p[1:].isdigit()}
            return tok["s"], tok["w"], int(r["outline2"])
    return None


_plate_draw_rows = gfx.draw_rows


def draw_rows(rom, ncgr, part, rows):
    spec = _drop_spec(rows)
    if spec is None:
        return _plate_draw_rows(rom, ncgr, part, rows)
    shade, width, ring = spec
    rows = [dict(r, outline2=str(ring)) if r["text"] else r for r in rows]
    img, a = _plate_draw_rows(rom, ncgr, part, rows)
    _, pre = _plate_draw_rows(rom, ncgr, part, [dict(r, text="") for r in rows])
    a = a.copy()
    a[(pre == 0) & (a == ring)] = 0  # a long label's ring must not grow the plate into the transparent margin
    lettering = a != pre
    shadow = np.zeros(a.shape, bool)
    for k in range(1, width + 1):
        shadow[:, :-k] |= lettering[:, k:]
    shadow &= ~lettering & ~_near_clear(pre, 2)
    a = a.copy()
    a[shadow] = shade
    out = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
    out.putpalette(img.getpalette())
    return out, a


gfx.draw_rows = draw_rows

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
