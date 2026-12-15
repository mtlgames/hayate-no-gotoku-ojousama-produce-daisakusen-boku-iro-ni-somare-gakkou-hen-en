"""gfx.py for the contest group (also used by room): empty OBJ cells export as blank, exp_bg10/11 (637, 639) borrow
contest_exp_bg_s.NCLR for the preview, and the `base` column accepts `under:cN[:row]` = the shared (plate) tiles of
ANOTHER cell cN of the same NCGR, placed by OAM origin, optionally recoloured to palette row `row`. Use it when the
cell's own plate tiles are also its lettering tiles (so plain `under` keeps Japanese). A `+own` suffix
(`under:c2+own`, `under:c2:1+own`) limits the plate to the rows' rects and keeps the cell's own art outside them.
Usage: python -X utf8 tools/gfx_contest.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_cg_env  # noqa: E402,F401  (pix3x5 for the room map)
import gfx_plate  # noqa: E402,F401  (fill "ink:a,b,c" erases lettering and inpaints the plate: 702 pills)

for _n in (637, 639):
    gfx.PALETTES[_n] = "Bg/contest_exp_bg_s.NCLR"
for _n in (1103, 1104):  # room OBJ banks share myroom_obj.NCLR
    gfx.PALETTES[_n] = "Bg/myroom_obj.NCLR"

_orig_blocks = gfx.blocks_obj


def blocks_obj(cell, n):
    try:
        return _orig_blocks(cell, n)
    except ValueError:
        return [], 8, 8, (0, 0)


gfx.blocks_obj = blocks_obj

_orig_draw_rows = gfx.draw_rows

# Allow 8 letters in the 32px beside a five-digit result. These are row
# masks of a three-pixel-wide display face, at native resolution.
_P7 = {
    "A": "2557555", "G": "3445553", "Z": "7112447",
    "C": "3444443", "D": "6555556", "E": "7446447", "I": "7222227",
    "L": "4444447", "M": "9ff9999", "N": "9ddb999", "O": "2555552",
    "R": "6556555", "S": "3442116", "T": "7222222", "U": "5555557",
    "V": "5555552", "Y": "5552222",
}
_mask = gfx.text_mask


def text_mask(r):
    if r["font"] != "pix3x7":
        return _mask(r)
    chars = []
    name = r["text"].upper()
    for ch in name:
        if ch == "I" and len(name) >= 10:  # Saginomiya needs two narrow stems in a 40px cell
            chars.append([[1, 0]] * 7)
            continue
        bits = (8, 4, 2, 1, 0) if ch in "MN" else (4, 2, 1, 0)
        chars.append([[int(row, 16) & bit for bit in bits] for row in _P7[ch]])
    return np.rot90(np.hstack(chars)[:, :-1].astype(bool), -1)


gfx.text_mask = text_mask


def _under_other(rom, ncgr, part, src, row, src_ncgr=None):
    """Plate-only pixels of cell `src` (tiles shared with other cells; of another NCGR if src_ncgr), shifted to
    `part`'s OAM origin."""
    img_, idx, _ = gfx.render(rom, ncgr, part)
    a = np.zeros_like(idx)
    sn = src_ncgr or ncgr
    share = gfx.users(rom, sn)
    f = rom.files[sn]
    t = gfx.tiles(f)
    (sx, sy) = gfx.blocks_obj(rom.files[gfx.cell_file(rom, sn)], int(src[1:]))[3]
    (tx, ty) = gfx.blocks_obj(rom.files[gfx.cell_file(rom, ncgr)], int(part[1:]))[3]
    dx, dy = sx - tx, sy - ty
    for x, y, tile, hf, vf, pal in gfx.layout(rom, sn, src)[0]:
        if tile < len(t) and len(share.get(tile, ())) > 1:
            px = t[tile][:, ::-1] if hf else t[tile]
            px = px[::-1] if vf else px
            val = px.astype(np.uint16) + ((pal if row is None else row) * 16 if not gfx.deep(f) else 0)
            yy, xx = y + dy, x + dx
            if 0 <= yy and 0 <= xx and yy + 8 <= a.shape[0] and xx + 8 <= a.shape[1]:
                a[yy:yy+8, xx:xx+8][px != 0] = val[px != 0]
    return a


def draw_rows(rom, ncgr, part, rows):
    if not any(str(r.get("base", "")).startswith(("under:", "plate:")) for r in rows):
        return _orig_draw_rows(rom, ncgr, part, rows)
    # Rows with an `under:`/`plate:` base: paint the plate first, then run the remaining rows through the original.
    plain = []
    plate = None
    own = False
    for r in rows:
        b = str(r.get("base", ""))
        if b.endswith("+own"):
            own, b = True, b[:-4]
        if b.startswith("under:"):
            bits = b.split(":")
            plate = _under_other(rom, ncgr, part, bits[1], int(bits[2]) if len(bits) > 2 else None)
            r = dict(r, base="-")
        elif b.startswith("plate:"):
            bits = b.split(":")
            plate = _under_other(rom, ncgr, part, bits[2], int(bits[3]) if len(bits) > 3 else None, int(bits[1]))
            r = dict(r, base="-")
        plain.append(r)
    orig_render = gfx.render

    def render(rom_, n, p):
        img_, idx, blocks = orig_render(rom_, n, p)
        if p == part and n == ncgr:
            if not own:
                return img_, plate.copy(), blocks
            # `+own`: the plate replaces the cell only inside the rows' rects; outside them the cell keeps its own
            # art (the shading band of 729 c1). Not for cells whose own plate has another outline (655 c8 No) or
            # whose lettering runs past the rect (838 Start): those take the whole plate.
            inside = np.zeros(idx.shape, bool)
            for r in rows:
                x, y, w, h = (int(v) for v in r["rect"].split(","))
                inside[max(y, 0):y + h, max(x, 0):x + w] = True
            idx = np.where(inside, plate, idx)
        return img_, idx, blocks

    gfx.render = render
    try:
        return _orig_draw_rows(rom, ncgr, part, plain)
    finally:
        gfx.render = orig_render


gfx.draw_rows = draw_rows

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
