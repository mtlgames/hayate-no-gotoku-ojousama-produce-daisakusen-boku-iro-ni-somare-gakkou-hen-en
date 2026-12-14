"""tools/gfx.py for the adventure group: adds the part "raw" (the NCGR's own tile grid, tiles in file order, width and
height from the NCGR header, palette row 0) for sheets that no NSCR in the ROM lays out (202 adv_bg_m: the 22 location
strips), plus the gfx_plate "ink:" erase/inpaint fill.

    python -X utf8 tools/gfx_adventure.py export 202 --screen raw     (image 202_raw.png)
    python -X utf8 tools/gfx_adventure.py draw|check adventure

The build's own `gfx.apply` must understand the same part before it can import 202_raw.npy: gfx.layout needs the
"raw" branch below and gfx.imported the direct tile write below (see the agent report for the patch).
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401  (fill "ink:a,b,c" erases lettering and inpaints the plate)

gfx.PALETTES.update({
    202: "Bg/adv_bg_s.NCLR", 217: "Bg/adv_obj.NCLR", 224: "Bg/adv_obj.NCLR", 225: "Bg/adv_obj.NCLR",
})

_layout = gfx.layout
_imported = gfx.imported


def layout(rom, ncgr, part):
    if part == "raw":
        f = rom.files[ncgr]
        h, w = struct.unpack_from("<HH", f, 24)
        blocks = [((k % w) * 8, (k // w) * 8, k, False, False, 0) for k in range(w * h)]
        return blocks, w * 8, h * 8
    return _layout(rom, ncgr, part)


def imported(rom, ncgr, part, a, t):
    """raw: every changed block writes its own tile (tiles are not shared in a raw sheet)."""
    if part != "raw":
        return _imported(rom, ncgr, part, a, t)
    shallow = not gfx.deep(rom.files[ncgr])
    blocks, w, h = layout(rom, ncgr, part)
    _, orig, _ = gfx.render(rom, ncgr, part)
    for x, y, tile, hf, vf, pal in blocks:
        new, old = a[y:y + 8, x:x + 8], orig[y:y + 8, x:x + 8]
        if new.shape == (8, 8) and not (new == old).all():
            t[tile] = (new % 16 if shallow else new % 256).astype(np.uint8)
    return []


gfx.layout = layout
gfx.imported = imported

if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv[:1] == ["export"] and "--screen" in argv and argv[argv.index("--screen") + 1] == "raw":
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else gfx.ROOT / "work/gfx/jp"
        print(gfx.export(gfx.rom_files(), int(argv[1]), "raw", out))
        sys.exit(0)
    sys.exit(gfx.main(argv))
