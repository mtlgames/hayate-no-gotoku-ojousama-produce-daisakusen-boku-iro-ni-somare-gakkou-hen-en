"""tools/gfx_plate.py plus a fill "ink:0:band<idx>:<xr>" for the save screen's type-badge tails (OBJ 1307 c25-c30).

The badge's label sits on a pale tail that is only a strip (x 0..xr) with a rounded bottom; the Japanese outline cut
into it, so inpainting rebuilds a blob. This rebuilds the strip: inside the rect, columns 0..xr become `idx`
(rounded bottom-right corner), everything else becomes transparent.

    python -X utf8 tools/gfx_save.py draw|check save
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402

_erase = gfx_plate.erase


def erase(a, rect, spec):
    if ":band" not in spec:
        return _erase(a, rect, spec)
    bits = spec.split(":")
    idx, xr = int(bits[2][4:]), int(bits[3])
    x, y, w, h = map(int, rect.split(","))
    a = a.copy()
    a[y:y + h, x:x + w] = 0
    r = (xr + 1) // 2 + 1
    for yy in range(y, y + h):
        for xx in range(0, xr + 1):
            d = yy - (y + h - 1 - r)
            if d > 0 and xx - (xr - r) > 0 and (xx - (xr - r)) ** 2 + d * d > r * r:
                continue
            a[yy, xx] = idx
    return a


gfx_plate.erase = erase

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
