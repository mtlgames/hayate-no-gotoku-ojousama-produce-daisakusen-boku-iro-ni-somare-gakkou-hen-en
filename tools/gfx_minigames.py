"""gfx.py for the minigames group: game0..game5 art use the NCLR named gameN.NCLR (the stem rule fails),
plus the plate/inpaint extras of gfx_plate.
Usage: python -X utf8 tools/gfx_minigames.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401
import gfx_extras  # noqa: E402,F401  (drop-shadow draw hook: `ink:<shadow>:q<n>:s<shadow>:w<width>` erase row)

# gfx_extras rebuilds the extras plate's top edge (centre x = 23, rim 9) on every drop-shadow erase row. The Back plates
# here are 2 px taller (centre x = 12.5 + 12.5, rim 12) and get their own `topedge` below, so switch that off.
gfx_extras._retop = lambda a: a

# The in-game Back button (game0..5 OBJ cells, states 0 and 2) carries a 2 px olive shadow (palette row*16+13) under
# the 戻る glyphs, on top of an olive lip at the plate's rim (the same index, within 3 px of transparency). Token
# `q<n>` on an `ink:` spec: never erase index 9..13 of a palette row (the rim, its lip and the kanji's anti-aliased
# halo) within n px of a transparent pixel. The erase row's rect is x 7..11 only (the shadow band); halo pixels left
# inside it would otherwise be copied into the hole by the inpaint.
_extras_mask = gfx_plate.erase_mask


def _erase_mask_q(a, rect, spec):
    mask = _extras_mask(a, rect, spec)
    q = next((int(p[1:]) for p in spec[4:].split(":")[1:] if p[:1] == "q" and p[1:].isdigit()), None)
    if q:
        mask &= ~(gfx_extras._near_clear(a, q) & np.isin(a % 16, (9, 10, 11, 12, 13)))
    return mask


gfx_plate.erase_mask = _erase_mask_q
gfx_extras.erase_mask = _erase_mask_q  # gfx_extras.erase calls its own module-level name

# gfx_plate.remap_rows recolours every changed BG block to the palette row of its original map entry. A block whose
# new pixels all come from ONE row needs no recolouring: gfx.import_bg rewrites that map entry's palette bits. (The
# yukiji small logo's S/O left outlines fell into four blank row-0 blocks and turned brown/grey instead of red.)
_remap_rows = gfx_plate.remap_rows


def _remap_rows_single(rom, ncgr, part, a):
    f = rom.files[ncgr]
    if gfx.deep(f):
        return a
    _, orig, _ = gfx_plate._orig_render(rom, ncgr, part)
    blocks, W, H = gfx.layout(rom, ncgr, part)
    keep = a.copy()
    out = _remap_rows(rom, ncgr, part, a)
    for x, y, tile, hf, vf, pal in blocks:
        new = keep[y:y + 8, x:x + 8]
        if new.shape == (8, 8) and not (new == orig[y:y + 8, x:x + 8]).all():
            rows = set((new[new % 16 != 0] // 16).tolist())
            if len(rows) == 1:
                out[y:y + 8, x:x + 8] = new
    return out


gfx_plate.remap_rows = _remap_rows_single

# Back button top edge. The oval plate is symmetric about x = S/2 (S = 25: the untouched end caps, rows 3-5 and 41-44,
# have min x + max x = 25 in every bank and state), stored sideways with low x = screen bottom. The 戻 and る glyph
# outlines overshoot its top edge by 5 px (humps with a notch), and the lettering then sat on a boxy slab. Row with
# empty text and fill `topedge:<S>:<y0>:<y1>:<rim index>` (applied after every other row of the image):
#   - in every row, cut everything above x = S - (the row's lowest x), the mirror of the bottom edge;
#   - mirror the bottom rim pixels (rim index, x <= 6, including its slanted corner pixels) to x = S - x;
#   - in rows y0..y1 put a light line (rim - 9: pale peach of the palette row) just inside the rim, like the glossy
#     edge of the extras buttons.
_edge_draw_rows = gfx.draw_rows


def _draw_rows_topedge(rom, ncgr, part, rows):
    edge = [r for r in rows if str(r["fill"]).startswith("topedge:")]
    if not edge:
        return _edge_draw_rows(rom, ncgr, part, rows)
    img, a = _edge_draw_rows(rom, ncgr, part, [r for r in rows if r not in edge])
    a = a.copy()
    for r in edge:
        S, y0, y1, rim = (int(v) for v in r["fill"].split(":")[1:])
        low = {}
        for y in range(a.shape[0]):
            xs = np.nonzero(a[y])[0]
            if len(xs):
                low[y] = int(xs.min())
                a[y, S - low[y] + 1:] = 0
        for y, x in zip(*np.nonzero((a % 16 == 12) & (a > 0))):
            if x <= 6:
                a[y, S - x] = rim
        # End caps (columns y = 3..7 and 40..44): the pressed state's glyph outlines ran into the cap's top half and the
        # right cap took the tail of る. Rebuild the left cap's top half as the mirror of its clean bottom half (x <= 12),
        # then the right cap as the mirror of the left one (y -> 47 - y).
        for y in range(3, 8):
            a[y, 13:] = 0
            for x in range(4, 13):
                if a[y, x]:
                    a[y, S - x] = a[y, x]
        for k in range(6):
            a[44 - k, :] = a[3 + k, :]
        for y in range(y0, y1 + 1):
            e = S - low[y]
            if a[y, e - 1] not in (0, rim):
                a[y, e - 1] = rim - 9
    out = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
    out.putpalette(img.getpalette())
    return out, a


gfx.draw_rows = _draw_rows_topedge

for _n, _p in {976: "game0", 978: "game0", 980: "game1", 984: "game1", 986: "game1", 987: "game1",
               989: "game2", 995: "game2", 997: "game2", 998: "game2", 1004: "game3", 1006: "game3",
               1011: "game4", 1013: "game4", 1015: "game5", 1019: "game5", 1021: "game5"}.items():
    gfx.PALETTES[_n] = f"Bg/{_p}.NCLR"

# Plate repairs applied to the exported art before any row draws (PNG coordinates): (ncgr, part) -> list of
# (x, y, w, h, src_y): every row of the rect takes the pixels of row src_y (the plate profile beside a label that
# overhangs it), so the lettering is drawn on an intact plate.  Rows using fill "ink:" bypass this (gfx_plate).
REPAIRS = {
    (1022, "s1024"): [(95, 12, 27, 84, 100)],
}
_render = gfx.render


def _render_repaired(rom, ncgr, part):
    img, idx, extra = _render(rom, ncgr, part)
    # Keep the tree canopy on both screens, removing ochre kanji hidden
    # between branches. Inpainting spreads the hanging strokes into blobs.
    canopy = {(995, "s996"): (228, 78, 15, 104, 0),
              (989, "s990"): (194, 84, 18, 106, 12)}.get((ncgr, part))
    if canopy:
        x, y, w, h, black = canopy
        edge = idx[y:y+h, x:x+w]
        edge[~np.isin(edge, [2, 5, 7, 9, 10])] = black
    for x, y, w, h, src in REPAIRS.get((ncgr, part), ()):
        for yy in range(y, y + h):
            idx[yy, x:x + w] = idx[src, x:x + w]
        pal = img.getpalette()
        img = gfx.Image.fromarray((idx % 256).astype("uint8"), "P")
        img.putpalette(pal)
    return img, idx, extra


gfx.render = _render_repaired
gfx_plate._orig_render = _render_repaired  # gfx_plate restores its own copy after every ink: row

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
