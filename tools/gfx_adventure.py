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


_text_mask = gfx.text_mask


def text_mask(r):
    """gfx.text_mask with a squeeze that keeps thin glyphs: xscale drops the columns that differ least from their left
    neighbour (a stem drawn 2 px wide shrinks to 1, a gap or a one-pixel stem like the I of "Item" is kept), instead of
    gfx's nearest-neighbour resize that can erase an I or make two letters touch. Word gaps are set with extra spaces in
    the row's text (each space is 2-3 px at the sizes used here)."""
    xscale = float(r.get("xscale") or 1)
    if xscale >= 1:
        return _text_mask(r)
    m = _text_mask(dict(r, xscale="1", rot="0"))
    if m is None:
        return None
    cols = [m[:, k].copy() for k in range(m.shape[1])]
    drop = len(cols) - max(1, round(len(cols) * xscale))
    last = -99
    for _ in range(drop):
        best = None
        for k in range(1, len(cols)):
            if not cols[k].any():
                continue  # keep gaps: they separate the letters and the words
            if k + 1 < len(cols) and cols[k].any() and not cols[k - 1].any() and not cols[k + 1].any():
                continue  # a one-pixel stem on its own (I, l, i)
            cost = int((cols[k] != cols[k - 1]).sum()) * 4 + (2 if abs(k - last) < 3 else 0)
            if best is None or cost < best[0]:
                best = (cost, k)
        if best is None:
            break
        del cols[best[1]]
        last = best[1]
    m = np.stack(cols, axis=1)
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


gfx.layout = layout
gfx.imported = imported
gfx.text_mask = text_mask

if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv[:1] == ["export"] and "--screen" in argv and argv[argv.index("--screen") + 1] == "raw":
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else gfx.ROOT / "work/gfx/jp"
        print(gfx.export(gfx.rom_files(), int(argv[1]), "raw", out))
        sys.exit(0)
    sys.exit(gfx.main(argv))
