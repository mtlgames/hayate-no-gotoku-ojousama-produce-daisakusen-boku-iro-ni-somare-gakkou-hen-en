"""Erase the Japanese ink of the status panel's six TYPE bands (ROOM raw strips 1099-1101, schedule raw strip 1350:
ツンデレ 元気 可憐 クール 萌え 不思議, one 32-column slot each) and rebuild each band's own art under it, for
tools/gfx_room.py and tools/gfx_schedule.py.

A band is a flat fill (its type colour below, white above) with a wavy top edge that rises toward its rounded right
end. The label's thick white outline dips into the band, so the edge cannot be read off one slot; the curve below is
the upper envelope of the six bands' fill tops (all six share one shape), checked against the clean columns at both
ends.

  fill "ink:band:F:W[:K0-K1[:C]]" (a row with empty text, rect = X,Y,23,54 where X is the slot's first column and Y
  the band's first stored row): inside the rect, slot columns 0-6 (the white romaji subtitle) become the fill F; rows
  0-49 are rebuilt as F up to the curve and white W above it; rows 50-51 keep every pixel of the colours the clean
  cap has and only lose ink; rows 52-53 (the rounded corner) are kept as they are. K0-K1 holds the edge at the
  visible line (11) on those rows, where an open gap in the English label would show the curve as a lone spike.
  C (default 50) moves the cap treatment up to row C: the schedule strip's Tsundere band drops to its corner along an
  anti-aliased diagonal from row 48, which the rebuilt square steps turned into a solid step and a 1 px rise (round 8).
  Nothing outside the rect is touched.

The contest/battle status panel (tools/gfx_contest.py: 649 c23-c28, 652 c0-c1, 653 c0-c1, 654 c0-c1, one band per
32x96 chunk) draws the same six bands at a different scale, so it has its own curve (CEDGE):

  fill "ink:cband:F:W" (rect = 0,32,32,56): rows 32-87 become F from CLEFT to CEDGE and white W elsewhere, across
  the whole chunk width (the kanji ink reaches column 24, the romaji subtitle sits in columns 0-5); this alone is the
  original band wherever it is clean. Once the English label is drawn, each row's edge is refitted to the label
  (fit_edges): never above the lowest label pixel of the row, so no band shows inside a letter, and in a row between
  two letters never above the higher of their bottoms, so a letter gap does not show the curve as a sliver (round 7:
  the r/e gap of "Tsundere", the arms of the "y" in "Lovely"). Rows the label leaves clear keep the curve, so the
  band keeps its shoulder and cap at the label's ends (round 8: the "T" overhang, the cap after the last "e").
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402

# Highest fill column (slot x) for the 50 rows from the rect's first row: 11 at the left end (clean), a gentle rise
# through the stretch the katakana hides (it must clear the fill pixels seen between the strokes, 12 at rows 13-14
# and 13 at 20), the 14-15 plateau that the kanji bands show clean, and 13 into the cap.
EDGE = [11] * 13 + [12] * 6 + [13] * 11 + [14] * 7 + [15] * 5 + [14] * 5 + [13] * 3
CAP = [10, 11, 11, 11]          # the four rows after: the clean cap's own edge
LINE = 11                       # the visible band top where the English label's outline meets it
assert len(EDGE) == 50
SUBTITLE = 6                    # slot columns 0-6 hold the white romaji subtitle (the fill is flat there)
CORNER = 2                      # the last two cap rows are the rounded corner: clean in every slot, kept

# Contest panel: highest fill column for chunk rows 32-87. Clean in the original at both ends of every band (11 at
# rows 32-33, 12 at 46 in Tsundere, the 15 plateau at rows 63-78, then 14, 13 and the rounded cap 12 12 12 11 9);
# the rise between is hidden by the kanji and follows the ROOM band's one-column steps.
CEDGE = [11] * 13 + [12] * 6 + [13] * 6 + [14] * 6 + [15] * 16 + [14] * 3 + [13] * 2 + [12, 12, 11, 9]
CLEFT = [0] * 53 + [1, 1, 3]    # first fill column: the cap's rounded lower corner
CROW = 32                       # chunk row of CEDGE[0]
assert len(CEDGE) == len(CLEFT) == 56

_erase = gfx_plate.erase


LABEL_X = (4, 28)               # chunk columns the English label can reach (0-3 stay band under every letter)
FAR = 99


def cband(a, rect, spec):
    fill, white = (int(v) for v in spec.split(":")[2:4])
    x0, y0, w, h = map(int, rect.split(","))
    assert y0 == CROW and h == len(CEDGE)
    b = a.copy()
    for k, edge in enumerate(CEDGE):
        for x in range(x0, x0 + w):
            b[y0 + k, x] = fill if CLEFT[k] <= x - x0 <= edge else white
    return b


def fit_edges(a, fill, white):
    """CEDGE per row, held at the drawn label: at most the row's lowest label pixel, and in a row with letters on
    both sides at most the higher of their bottoms (two rows each way), so a letter gap meets the band flush."""
    low = []
    for k in range(len(CEDGE)):
        xs = [x for x in range(*LABEL_X) if a[CROW + k, x] not in (fill, white)]
        low.append(min(xs) if xs else FAR)

    def side(ks):
        return min((low[k] for k in ks if 0 <= k < len(low)), default=FAR)

    return [min(e, low[k], max(side((k - 2, k - 1)), side((k + 1, k + 2)))) for k, e in enumerate(CEDGE)]


_draw_rows = gfx.draw_rows


def draw_rows(rom, ncgr, part, rows):
    out, a = _draw_rows(rom, ncgr, part, rows)
    spec = next((r["fill"] for r in rows if str(r.get("fill", "")).startswith("ink:cband:")), None)
    if spec is None:
        return out, a
    fill, white = (int(v) for v in spec.split(":")[2:4])
    covered = np.zeros(a.shape, bool)
    for x, y, *_ in gfx.layout(rom, ncgr, part)[0]:
        covered[y:y + 8, x:x + 8] = True
    for k, edge in enumerate(fit_edges(a, fill, white)):
        y = CROW + k
        for x in range(a.shape[1]):
            if covered[y, x] and a[y, x] in (fill, white):
                a[y, x] = fill if CLEFT[k] <= x <= edge else white
    img = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
    img.putpalette(out.getpalette())
    return img, a


def erase(a, rect, spec):
    if spec.startswith("ink:cband:"):
        return cband(a, rect, spec)
    if not spec.startswith("ink:band:"):
        return _erase(a, rect, spec)
    parts = spec.split(":")[2:]
    fill, white = int(parts[0]), int(parts[1])
    k0, k1 = (int(v) for v in parts[2].split("-")) if len(parts) > 2 else (len(EDGE), -1)
    keep = int(parts[3]) if len(parts) > 3 else len(EDGE)     # first row that keeps the clean colours
    x0, y0, w, h = map(int, rect.split(","))
    assert h == len(EDGE) + len(CAP)
    body = len(EDGE)
    clean = set(np.unique(a[y0 + h - CORNER:y0 + h + 6, x0:x0 + w]).tolist())   # the cap's own colours, no ink
    b = a.copy()
    for k in range(h - CORNER):
        if k < body:
            edge = min(EDGE[k], LINE) if k0 <= k <= k1 else EDGE[k]
        else:
            edge = CAP[k - body]
        for x in range(x0, x0 + w):
            if x - x0 <= SUBTITLE:
                b[y0 + k, x] = fill
            elif k < keep or a[y0 + k, x] not in clean:
                b[y0 + k, x] = fill if x - x0 <= edge else white
    return b


gfx_plate.erase = erase
gfx.draw_rows = draw_rows
