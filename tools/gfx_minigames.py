"""gfx.py for the minigames group: game0..game5 art use the NCLR named gameN.NCLR (the stem rule fails),
plus the plate/inpaint extras of gfx_plate.
Usage: python -X utf8 tools/gfx_minigames.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401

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
