"""Find marker ink using LC_V's real glyphs, bearings and advances."""
from functools import lru_cache
from pathlib import Path
import sys

from ndspy.rom import NintendoDSRom
from insert import ESCAPES
from recon import cmap, u32
from skill import SCRIPTS

sys.path.append(SCRIPTS)
import sheet


class Ink:
    def __init__(self, rom):
        self.font = rom.files[1937]
        self.mapping = cmap(self.font)

    @lru_cache(None)
    def glyph(self, c):
        g = self.mapping[ord(c)]
        at = u32(self.font, 36)+8+3*g
        left, _, step = self.font[at:at+3]
        assert step == 5, c
        pos = 60+11*g
        bits = int.from_bytes(self.font[pos:pos+11],"big")
        return [(left+x,y) for x in range(9) for y in range(9)
                if bits & (1 << (87-(9*x+8-y)))]

    @lru_cache(6)
    def frame(self, path):
        return sheet.rotate(sheet.read_png(path),270)

    @lru_cache(8)
    def brackets(self, path):
        w, h, b, rows = self.frame(path)
        mask = [(y,(x+i)*b) for i,c in ((0,"["),(20,"]")) for x,y in self.glyph(c)]
        hits = []
        for y in range(h-8):
            row, below = rows[y], rows[y+1]
            for i in range(2*b,(w-22)*b,b):
                if row[i] != below[i] or below[i:i+3] == below[i+b:i+b+3]:
                    continue
                color = row[i:i+3]
                if all(rows[y+dy][i-2*b+dx:i-2*b+dx+3]==color for dy,dx in mask):
                    hits.append((i-2*b,y,color))
        return hits

    def find(self, path, key, region=None):
        w, h, b, rows = self.frame(path)
        mask = []
        length = 0
        for c in key:
            mask.extend((y,(x+length)*b) for x,y in self.glyph(c))
            length += 10 if c in ESCAPES else 5
        # Find the vertical stroke of '[' first. Reject solid background
        # and require every other ink pixel in the label to match its colour.
        if not key.startswith("["):
            # The glyph torture pages start with space or a lowercase k.
            dy0, dx0 = mask[0]
            for y in range(215, h-8):
                for i in range(192*b,(w-length+1)*b,b):
                    if rows[y+dy0][i+dx0:i+dx0+3] != bytes(3):
                        continue
                    if all(rows[y+dy][i+dx:i+dx+3]==bytes(3) for dy,dx in mask):
                        return i//b, y
            return None
        for i,y,color in self.brackets(path):
            if region and not region(i//b, y):
                continue
            if i//b+length <= w and all(rows[y+dy][i+dx:i+dx+3]==color for dy,dx in mask):
                # A dark panel can contain the whole positive mask. Check
                # the holes too, including between successive glyphs.
                if sum(rows[y+dy][i+dx:i+dx+3]==color for dy in range(9)
                       for dx in range(b,length*b,b)) == len(mask):
                    return i//b, y
        return None


def main():
    ink = Ink(NintendoDSRom.fromFile("build/hayate_en.nds"))
    for arg in sys.argv[1:]:
        path, key = arg.split("=")
        print(path, key, ink.find(Path(path), key))


if __name__ == "__main__":
    main()
