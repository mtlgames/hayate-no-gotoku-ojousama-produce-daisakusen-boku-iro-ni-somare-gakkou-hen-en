"""tools/gfx.py plus the pieces of the setup (and shops) art that its text rows can't draw cleanly.

    python -X utf8 tools/gfx_setup.py export|draw|check ...   (same arguments as tools/gfx.py)

After `draw setup` it paints, over the freshly drawn PNGs:
  * the "Remove" button (246 c47-c49): the Back button's plate (c1-c3, drawn from the same tsv rows without the
    label) with the dark-orange band under the label turned into plate face, and "Remove" lettered in the Back
    style (orange ink, white outline), clipped to the original bubble outline (the dimmed state keeps only a 1 px
    grey outline per letter);
  * the "Details" tabs (840 s842, 1028 s1031): the original tab (orange chip with its drop shadow) is stretched
    to the English label's width, so the chip, its shadow and the label margins stay even.
`paint_tab` is shared with tools/gfx_shops.py, which has the same tabs on the shop screens.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

# Remove cell -> (the Back cell of the same state whose plate it shares, band outline colour, plate face colour);
# the dimmed state (c49 / c3) uses palette row 1.
REMOVE_CELLS = {47: (1, 14, 10), 48: (2, 14, 10), 49: (3, 30, 26)}
OUT_SETUP = gfx.GFX / "out" / "setup"
# "Remove" has to sit inside the original bubble: along the button (stored y) its outline runs at 7..42 on the rows
# beside the label (and at 8..39 on the top row of the plate), so the ink spans stored rows 10-39 and its 2 px white
# halo stops at 8-41. Size 10 squeezed to 0.60 is the widest face that is still legible there (9 px renders badly,
# 11 px at 0.55 is no better); _clip_to_bubble then guarantees nothing crosses the original outline.
REMOVE_LABEL = {"font": "MochiyPopOne-Regular.ttf", "size": "10", "xscale": "0.60"}
# per-cell overrides of REMOVE_LABEL: the dimmed state (like the original 外す) has only a 1 px grey outline around
# each letter, not Back's 2 px halo that merges into a plate
REMOVE_STATE = {49: {"outline2": "-"}}
REMOVE_LEFT = 10           # stored row of the "R"'s left stroke (the bubble's outline is at 7 there, the halo is 2 px)


def _load(path):
    a = np.load(path.with_suffix(".npy")).astype(np.int32)
    return a, Image.open(path)


def _save(path, a, im):
    res = Image.fromarray((a % 256).astype(np.uint8), "P")
    res.putpalette(im.getpalette())
    res.save(path)
    np.save(path.with_suffix(".npy"), a.astype(np.uint16))


def paint_remove(out=OUT_SETUP, text="Remove"):
    """Remove (c47-c49) = Back's plate and lettering style. The Back rows (their empty-text rows clear the old
    glyph, the text row letters it) are replayed with "Remove" in place of "Back", and the old glyph's dark-orange
    outline fill under the label (rows 7-11 of the stored cell) becomes plate face, with the plate's shading
    bands straightened (each stored row takes its most common colour along the button)."""
    rom = gfx.rom_files()
    groups = gfx.read_group("setup")
    for c, (back, outline, face) in REMOVE_CELLS.items():
        path = out / f"246_c{c}.png"
        if not path.is_file():
            continue
        rows = groups[(246, f"c{back}")]
        plate = [r for r in rows if not r["text"].strip()]
        label = dict([r for r in rows if r["text"].strip()][0], text=text, **{**REMOVE_LABEL, **REMOVE_STATE.get(c, {})})
        m = gfx.text_mask(label)                       # text length runs along the stored y axis (rot 90)
        gh = m.shape[0]
        bx, _, bw, _ = map(int, label["rect"].split(","))     # Back's own rows (c2, pressed, sits 2 px lower)
        label["rect"] = f"{bx},{REMOVE_LEFT - 2},{bw},{gh + 4}"   # centred: the ink starts at stored row REMOVE_LEFT
        im, b = gfx.draw_rows(rom, 246, f"c{back}", plate + [label])
        b = b.astype(np.int32)                         # [y, x]
        h, w = b.shape
        src = b.copy()
        for y in range(h):
            for x in range(7, 12):
                if src[y, x] == outline and all(0 <= yy < h and 0 <= xx < w and src[yy, xx] != 0
                                                for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
                    b[y, x] = face
        for x in range(7, 11):                         # bare plate between the shading and the label's outline
            seg = b[10:39, x]
            seg[seg != 0] = face
        stock, _ = _load(out / f"246_c{back}.png")      # the Back plate's own shading below the label (x <= 6)
        b[10:39, :7] = np.where(stock[10:39, :7] != 0, stock[10:39, :7], b[10:39, :7])
        a, old = _load(path)
        canvas = np.zeros(a.shape, np.int32)
        canvas[:, :w] = b
        _clip_to_bubble(canvas, _original(246, f"c{c}").astype(np.int32), outline)
        _clean_strays(canvas, outline, int(label["outline"]), face)
        _save(path, canvas, old)


def _clean_strays(canvas, outline, halo, face):
    """The replayed Back art leaves single dark-orange (outline - 1) pixels in the rows just under the label. Each run
    of them takes the colour on both of its ends when the two agree (the white halo), else the plate face."""
    v = np.rot90(canvas, 1).copy()
    stray = outline - 1
    for y in range(14, 20):
        row = v[y]
        for x in range(1, v.shape[1] - 1):
            nz = np.nonzero(row)[0]
            if not len(nz) or x < nz.min() + 3 or x > nz.max() - 3 or row[x] != stray:
                continue
            lo, hi = x, x
            while row[lo - 1] == stray:
                lo -= 1
            while row[hi + 1] == stray:
                hi += 1
            row[lo:hi + 1] = row[lo - 1] if row[lo - 1] == row[hi + 1] else face
    canvas[:] = np.rot90(v, -1)


def _clip_to_bubble(canvas, jp, outline):
    """Keep every drawn pixel inside the original cell's bubble. Per viewed row the original's outline colour marks the
    bubble's left and right edge: nothing is left outside it, the edge itself is the outline colour again (the plate and
    its white halo stop one pixel inside), and where the replayed Back plate leaves the corner short of that edge (the
    two top rows above the label) the gap is filled with outline, so no plate edge meets the page background."""
    v, j = np.rot90(canvas, 1).copy(), np.rot90(jp, 1)
    for y in range(v.shape[0]):
        xs = np.nonzero(j[y] == outline)[0]
        if not len(xs) or not v[y].any():
            continue
        lo, hi = int(xs.min()), int(xs.max())
        v[y, :lo] = 0
        v[y, hi + 1:] = 0
        v[y, lo] = v[y, hi] = outline
        nz = np.nonzero(v[y])[0]
        v[y, lo:nz[nz > lo].min()] = outline
        v[y, nz[nz < hi].max() + 1:hi + 1] = outline
    canvas[:] = np.rot90(v, -1)


_JP = {}


def _original(ncgr, part):
    key = (ncgr, part)
    if key not in _JP:
        _JP[key] = gfx.render(gfx.rom_files(), ncgr, part)[1]
    return _JP[key]


def paint_tab(group, ncgr, part, x0, text, ink, font="MochiyPopOne-Regular.ttf", size=9, body=34, cap=35):
    """Rebuild the 16-row tab whose stored rows start at x0 (viewed columns 11-35 in the original): its edge caps stay,
    the body (and the drop shadow under it) is the original's column 34 repeated out to the label's width, and the
    label is drawn with 3 px of body either side. `body` / `cap` are the original's last body column and end cap
    column when the Japanese chip is longer than 詳細's (the five-glyph アピール技 chip: 66 / 67)."""
    path = gfx.GFX / "out" / group / f"{ncgr}_{part}.png"
    if not path.is_file():
        return
    a, im = _load(path)
    jp = _original(ncgr, part).astype(np.int32)
    v, j = np.rot90(a, 1).copy(), np.rot90(jp, 1)
    r0 = a.shape[1] - 1 - (x0 + 15)
    rows = slice(r0, r0 + 16)
    m = gfx.text_mask({"text": text, "font": font, "size": size, "xscale": 1, "rot": 0, "leading": 0})
    gh, gw = m.shape
    left, text_col = 11, 16
    edge = text_col + gw - 1 + 4          # last column of the tab
    v[rows, left - 3:edge + 8] = j[rows, left - 3:edge + 8]
    v[rows, left:left + 2] = j[rows, left:left + 2]
    v[rows, left + 2:edge] = j[rows, body][:, None]
    v[rows, edge] = j[rows, cap]
    if cap != 35:          # a longer Japanese chip: carry over the real right-hand cap, not the background
        v[rows, edge + 1:edge + 6] = j[rows, cap + 1:cap + 6]
    top = r0 + 2 + (10 - gh) // 2
    v[top:top + gh, text_col:text_col + gw][m] = ink
    out = np.rot90(v, -1).copy()
    _fit_tile_rows(out, jp, im.getpalette(), (x0, x0 + 15), (left - 3, edge + 7))
    _save(path, out, im)


def _fit_tile_rows(a, jp, palette, xs, ys):
    """A BG tile holds one palette row. Inside the repainted band, a pixel whose row differs from the original tile's
    (a chip stretched over tiles of the background gradient, a descender reaching into the shadow tile) takes the
    nearest colour of the tile's own row. A no-op for the Details chips, which already fit."""
    pal = np.array(palette[:768], dtype=np.int32).reshape(-1, 3)
    for ty in range((ys[0] // 8) * 8, ys[1] + 1, 8):
        for tx in range((xs[0] // 8) * 8, xs[1] + 1, 8):
            rows = set((jp[ty:ty + 8, tx:tx + 8] // 16).flatten().tolist())
            tile = a[ty:ty + 8, tx:tx + 8]
            if len(rows) != 1 or tile.size == 0:
                continue
            row = rows.pop()
            cand = [row * 16 + c for c in range(1, 16)]
            for yy, xx in zip(*np.nonzero(tile // 16 != row)):
                d = ((pal[cand] - pal[tile[yy, xx]]) ** 2).sum(axis=1)
                tile[yy, xx] = cand[int(d.argmin())]


# (ncgr, part, stored x of the tab's first row, ink): the tab's label is "Details"
SETUP_TABS = [(840, "s842", 63, 238), (1028, "s1031", 79, 110)]


def paint_setup():
    paint_remove()
    for ncgr, part, x0, ink in SETUP_TABS:
        paint_tab("setup", ncgr, part, x0, "Details", ink)


if __name__ == "__main__":
    rc = gfx.main(sys.argv[1:])
    if sys.argv[1:2] == ["draw"] and sys.argv[2:3] == ["setup"]:
        paint_setup()
    sys.exit(rc)
