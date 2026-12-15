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

PALETTES = {
    1350: "Bg/status_bg.NCLR", 1352: "Bg/status_bg.NCLR",
    1355: "Bg/status_obj.NCLR", 1356: "Bg/status_obj.NCLR",
}
gfx.PALETTES.update(PALETTES)


def draw_rows(rom, ncgr, part, rows):
    """Keep the four sizes of stat-change indicator clear of the label.

    The game centres the original large diagonal arrow across the stat name.
    Its up-arrow cells share a bottom edge, down-arrow cells a top edge.
    Draw 1..4 small arrows there, in the original outline and fill colours.
    """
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
