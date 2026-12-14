"""tools/gfx.py for the adventure group: adds the part "r" (raw NCGR tile grid, tiles in file order, width and height
from the NCGR header, palette row 0) for sheets that no NSCR in the ROM lays out (202 adv_bg_m: the location strips).

    python -X utf8 tools/gfx_adventure.py export 202 --screen raw | draw|check adventure   (part name "sraw")

The build's own `gfx.apply` must understand the same part before it can import 202_sraw.npy: see the agent report for
the 8-line patch to gfx.layout (and the palette entries below for gfx.PALETTES).
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401  (fill "ink:a,b,c" erases lettering and inpaints the plate)

gfx.PALETTES.update({
    202: "Bg/adv_bg_s.NCLR", 217: "Bg/adv_obj.NCLR", 224: "Bg/adv_obj.NCLR", 225: "Bg/adv_obj.NCLR",
})

_layout = gfx.layout


def layout(rom, ncgr, part):
    if part == "sraw":
        f = rom.files[ncgr]
        w, h = struct.unpack_from("<HH", f, 26)[0], struct.unpack_from("<H", f, 24)[0]
        blocks = [((k % w) * 8, (k // w) * 8, k, False, False, 0) for k in range(w * h)]
        return blocks, w * 8, h * 8
    return _layout(rom, ncgr, part)


gfx.layout = layout

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
