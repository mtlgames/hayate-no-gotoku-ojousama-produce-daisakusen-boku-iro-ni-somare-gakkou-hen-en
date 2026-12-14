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

# Built-in 3x5 pixel capitals for lettering that is only ~4 px per character (font column "pix3x5"; no file needed).
_P3 = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100",
    "Q": "010101101110011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111", " ": "000000000000000", "-": "000000111000000",
}
_orig_text_mask = gfx.text_mask


def text_mask(r):
    if r.get("font") != "pix3x5":
        return _orig_text_mask(r)
    cols = []
    for ch in r["text"].upper():
        g = np.array([int(c) for c in _P3[ch]], bool).reshape(5, 3)
        cols += [g, np.zeros((5, 1), bool)]
    m = np.hstack(cols[:-1])
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


gfx.text_mask = text_mask

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
