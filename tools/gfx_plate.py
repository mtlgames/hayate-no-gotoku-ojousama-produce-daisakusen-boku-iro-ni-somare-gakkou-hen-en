"""tools/gfx.py plus two extras for artwork where the lettering sits on shaded art:

  base "clean:cN:row"  start from the label-free plate of OBJ cell cN (its `base under` render, recoloured to
                       palette row `row`, aligned by OAM origin); for cells whose lettering tiles are shared
                       with a sibling state, so plain `base under` would keep them.
  fill "ink:a,b,c[:dN]" (a row with empty text, listed first): erase every pixel of the rect whose palette index
                       is a, b or c (grown by N pixels, default 0) and inpaint the hole from its neighbours,
                       so the English is drawn over the plate's own shading instead of a flat colour.
    python -X utf8 tools/gfx_plate.py draw|check GROUP
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_boot  # noqa: E402,F401  (extra palettes)

_orig_draw_rows = gfx.draw_rows
_orig_render = gfx.render


def _plate(rom, ncgr, src):
    fake = {"base": "under", "rect": "0,0,1,1", "fill": "-", "text": "", "font": "MochiyPopOne-Regular.ttf",
            "size": "8", "ink": "0", "outline": "-", "outline2": "-", "align": "c", "xscale": "1", "rot": "0"}
    return _orig_draw_rows(rom, ncgr, src, [fake])[1]


def inpaint(a, mask):
    """Fill the masked pixels of index image `a` from the most common unmasked neighbour, outward in."""
    a = a.copy()
    todo = mask.copy()
    h, w = a.shape
    strict = True  # 4 bpp art: a block may only hold colours of its own palette row, so wait for such neighbours
    for _ in range(128):
        if not todo.any():
            break
        new, filled = a.copy(), np.zeros_like(todo)
        for y, x in zip(*np.nonzero(todo)):
            vals = [a[yy, xx] for yy in range(max(0, y - 1), min(h, y + 2)) for xx in range(max(0, x - 1), min(w, x + 2))
                    if not todo[yy, xx]]
            if strict:
                vals = [v for v in vals if v // 16 == a[y, x] // 16]
            if vals:
                new[y, x] = Counter(vals).most_common(1)[0][0]
                filled[y, x] = True
        if not filled.any():
            if not strict:
                break
            strict = False
        a, todo = new, todo & ~filled
    return a


def erase(a, rect, spec):
    return inpaint(a, erase_mask(a, rect, spec))


def erase_mask(a, rect, spec):
    parts = spec[4:].split(":")
    idxs = [int(v) for v in parts[0].split(",")]
    grow = next((int(p[1:]) for p in parts[1:] if p.startswith("d")), 0)
    x, y, w, h = map(int, rect.split(","))
    mask = np.zeros(a.shape, bool)
    mask[y:y + h, x:x + w] = np.isin(a[y:y + h, x:x + w], idxs)
    for _ in range(grow):
        g = mask.copy()
        g[1:] |= mask[:-1]; g[:-1] |= mask[1:]; g[:, 1:] |= mask[:, :-1]; g[:, :-1] |= mask[:, 1:]
        grown = np.zeros(a.shape, bool)
        grown[y:y + h, x:x + w] = g[y:y + h, x:x + w]
        mask = grown
    return mask


def remap_rows(rom, ncgr, part, a):
    """BG art: a tile may only hold colours of its own palette row. Recolour (nearest RGB) any changed block whose
    new pixels use another row's colours: the lettering is drawn once, in one row, over a plate that uses several."""
    f = rom.files[ncgr]
    if gfx.deep(f):
        return a
    rgb = np.asarray(gfx.palette(rom, ncgr)[0]).astype(int)
    blocks, W, H = gfx.layout(rom, ncgr, part)
    _, orig, _ = _orig_render(rom, ncgr, part)
    a = a.copy()
    for x, y, tile, hf, vf, pal in blocks:
        new, old = a[y:y + 8, x:x + 8], orig[y:y + 8, x:x + 8]
        if new.shape != (8, 8) or (new == old).all():
            continue
        bad = (new >= 16) & (new // 16 != pal) & (new != 0)
        if not bad.any():
            continue
        row = rgb[pal * 16:pal * 16 + 16]
        for yy, xx in zip(*np.nonzero(bad)):
            d = ((row - rgb[new[yy, xx]]) ** 2).sum(1)
            d[0] = 1 << 30
            new[yy, xx] = pal * 16 + int(d.argmin())
    return a


def draw_rows(rom, ncgr, part, rows):
    out, a = _draw_rows(rom, ncgr, part, rows)
    if not part.startswith("c"):
        b = remap_rows(rom, ncgr, part, a)
        if (b != a).any():
            from PIL import Image
            pal = out.getpalette()
            out = Image.fromarray((b % 256).astype(np.uint8), "P")
            out.putpalette(pal)
            a = b
    return out, a


def _draw_rows(rom, ncgr, part, rows):
    base = rows[0].get("base") or ""
    inks = [r for r in rows if str(r.get("fill", "")).startswith("ink:")]
    if not inks and not base.startswith("clean:"):
        return _orig_draw_rows(rom, ncgr, part, rows)
    img, idx, extra = _orig_render(rom, ncgr, part)
    a = idx.copy()
    if base.startswith("clean:"):
        bits = base.split(":")[1:]  # cN:row  or  NCGR:cN:row (a plate borrowed from another cell file)
        row = bits[-1]
        src = bits[-2]
        sn = int(bits[0]) if len(bits) == 3 else ncgr
        b = _plate(rom, sn, src)
        cell = rom.files[gfx.cell_file(rom, ncgr)]
        scell = rom.files[gfx.cell_file(rom, sn)]
        (sx, sy), (tx, ty) = gfx.blocks_obj(scell, int(src[1:]))[3], gfx.blocks_obj(cell, int(part[1:]))[3]
        dx, dy = (sx - tx, sy - ty) if sn == ncgr else (0, 0)  # a borrowed plate is aligned by the image corner
        if sn == ncgr:
            # cells that share plate tiles line up on those tiles (town OK/Yes: same tiles, origins 1 px apart)
            mine = {b_[2]: (b_[0], b_[1]) for b_ in gfx.layout(rom, ncgr, part)[0]}
            for x_, y_, tile, *_ in gfx.layout(rom, ncgr, src)[0]:
                if tile in mine and tile:
                    dx, dy = mine[tile][0] - x_, mine[tile][1] - y_
                    break
        a = np.zeros_like(idx)
        for yy, xx in zip(*np.nonzero(b)):
            if 0 <= yy + dy < a.shape[0] and 0 <= xx + dx < a.shape[1]:
                a[yy + dy, xx + dx] = b[yy, xx] % 16 + 16 * int(row)
    for r in inks:
        a = erase(a, r["rect"], r["fill"])
    rest = [dict(r, base="-") for r in rows if r not in inks]
    gfx.render = lambda r_, n, p: (img, a, extra) if (n, p) == (ncgr, part) else _orig_render(r_, n, p)
    try:
        return _orig_draw_rows(rom, ncgr, part, rest)
    finally:
        gfx.render = _orig_render


gfx.draw_rows = draw_rows

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
