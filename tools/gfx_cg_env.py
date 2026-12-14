"""Palette fallback for the environment/CG groups (rooms_env, crests_env, cg_env).

gfx.py finds the NCLR by file stem; split-map art (cg_001_l / cg_001_r, contest_place_bg_01L, bg_052) keeps one
NCLR for the pair, stored just before the first NCGR. If the stem rule fails, use the nearest NCLR before the id.
Usage: python -X utf8 tools/gfx_cg_env.py export|draw|check ... (same arguments as tools/gfx.py)
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401  (fill "ink:a,b,c" erases lettering and inpaints the plate)

_orig = gfx.palette


def palette(rom, ncgr):
    try:
        return _orig(rom, ncgr)
    except SystemExit:
        pass
    for i in range(ncgr - 1, ncgr - 16, -1):
        name = rom.filenames.filenameOf(i)
        if name and name.endswith(".NCLR"):
            p = rom.files[i]
            size, off = struct.unpack_from("<II", p, 0x20)
            cols = np.frombuffer(bytes(p), "<u2", count=size // 2, offset=0x18 + off)
            rgb = np.stack([(cols & 31), (cols >> 5) & 31, (cols >> 10) & 31], 1) * 255 // 31
            return rgb.astype(np.uint8), name
    raise SystemExit(f"no palette for {rom.filenames.filenameOf(ncgr)}")


gfx.palette = palette

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
