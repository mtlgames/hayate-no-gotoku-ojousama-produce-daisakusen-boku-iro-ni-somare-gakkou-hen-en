"""tools/gfx.py (+ gfx_plate's "clean:" base) with the status screens' palettes.

    python -X utf8 tools/gfx_schedule.py draw|check schedule

The build's own `gfx.apply` needs these entries in gfx.PALETTES (shared code) before it can import the group.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401
import gfx_baseline  # noqa: E402
import gfx_contest  # noqa: E402,F401  (font column "MochiyTight": the TYPE labels share the battle label's face)
import gfx_typeband  # noqa: E402,F401  (fill "ink:band:F:W": the TYPE band under the status label)

PALETTES = {
    1350: "Bg/status_bg.NCLR", 1352: "Bg/status_bg.NCLR",
    1355: "Bg/status_obj.NCLR", 1356: "Bg/status_obj.NCLR",
}
gfx.PALETTES.update(PALETTES)

# Built-in 3x7 pixel capitals (font column "pix3x7", size ignored, 1 px between letters; M and N are 4 wide) for the
# twelve stat names on pills that leave ~48 px between the icon and the number badge. One hex digit per row.
_P7 = {
    "A": "2557555", "B": "6556556", "C": "3444443", "D": "6555556", "E": "7446447", "F": "7446444",
    "G": "3445553", "H": "5557555", "I": "7222227", "J": "1111152", "K": "5565655", "L": "4444447",
    "M": "9ff9999", "N": "9ddb999", "O": "2555552", "P": "6556444", "Q": "2555531", "R": "6556555",
    "S": "3442116", "T": "7222222", "U": "5555557", "V": "5555552", "W": "5555775", "X": "5552555",
    "Y": "5552222", "Z": "7112447", " ": "0000000",
}
_prev_text_mask = gfx.text_mask


def text_mask(r):
    """pix3x7 face (see gfx_baseline for align "cb")."""
    if r["font"] == "pix3x7":
        cols = []
        for ch in r["text"].upper():
            bits = (8, 4, 2, 1) if ch in "MN" else (4, 2, 1)
            g = np.array([[bool(int(row, 16) & b) for b in bits] for row in _P7[ch]])
            cols += [g, np.zeros((7, 1), bool)]
        m = np.hstack(cols[:-1])
        rot = int(r.get("rot") or 0)
        return np.rot90(m, -(rot // 90)) if rot else m
    return _prev_text_mask(r)


gfx.text_mask = text_mask
gfx_baseline.install()


def draw_rows(rom, ncgr, part, rows):
    """Keep the four sizes of stat-change indicator clear of the label.

    The game centres the original large diagonal arrow across the stat name.
    Its up-arrow cells share a bottom edge, down-arrow cells a top edge.
    Draw 1..4 small arrows there, in the original outline and fill colours.

    A base ending in `+shade` (the Yes/No/Next/Back/Start/Clear buttons) adds the olive letter shadow and bottom strip.
    """
    shaded = gfx_contest.draw_shaded(draw_rows, rom, ncgr, part, rows)
    if shaded:
        return shaded
    if ncgr == 1347 and 41 <= int(part[1:]) <= 52:
        # Restore the two-tone plate across the original text and its faint
        # reading. The number starts at 75, leaving 52 px after the icon.
        row = rows[-1]
        image, pixels = gfx_plate.draw_rows(rom, ncgr, part, rows[:-1])
        upright = np.rot90(pixels)
        pair = (int(part[1:]) - 41) // 2
        upper = [7, 22, 40, 55, 71, 87][pair]
        lower = 12 + 16 * pair
        left = 19 if part in {"c42", "c44", "c46", "c50", "c52"} else 20
        for x in range(left, 89):
            edge = 9 + round(7 * (1 - ((x - 63) / 44) ** 2))
            upright[:edge, x] = upper
            upright[edge:, x] = lower
        upright[:7, 18:left] = upper
        upright[7:14, 89:93] = upper
        # A few names exceed the available width in Silkscreen. Tighten
        # double blank columns between letters without resampling any glyph.
        mask = gfx.text_mask(dict(row, rot="0"))
        used = mask.any(axis=0)
        gaps = np.flatnonzero(~used[:-1] & ~used[1:])
        mask = np.delete(mask, gaps[:max(0, mask.shape[1] - 52)], axis=1)
        h, w = mask.shape
        assert w <= 52 and h <= 9
        x, y = 22 + (52 - w) // 2, (24 - h) // 2
        upright[y:y+h, x:x+w][mask] = int(row["ink"])
        image.putdata(pixels.ravel().tolist())
        return image, pixels
    image, pixels = gfx_plate.draw_rows(rom, ncgr, part, rows)
    if ncgr == 1347 and part in {f"c{i}" for i in range(33, 41)}:
        i = int(part[1:]) - 33
        count, down = 1 + i % 4, i >= 4
        pattern = ("...#...", "..#o#..", ".#ooo#.", "#ooooo#", "###o###", "..###..")
        arrow = np.array([[{"#": 113, "o": 119 if down else 117, ".": 0}[p] for p in row]
                          for row in pattern], dtype=np.uint16)
        upright = np.rot90(pixels)
        # The 32 px falling sprites extend 8 px into the preceding row.
        y = (9 if upright.shape[0] == 32 else 1) if down else upright.shape[0] - 7
        x = (upright.shape[1] - (8 * count - 1)) // 2
        for j in range(count):
            upright[y:y + 6, x + 8*j:x + 8*j + 7] = arrow[::-1] if down else arrow
        image.putdata(pixels.ravel().tolist())
    return image, pixels


gfx.draw_rows = draw_rows

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
