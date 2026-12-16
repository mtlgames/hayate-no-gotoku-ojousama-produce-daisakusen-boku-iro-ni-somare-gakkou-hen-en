"""gfx_contest.py (the generator the room group is drawn with) plus the baseline-aware `cb` / clean-squeeze `cs`
alignments of gfx_baseline.py.

    python -X utf8 tools/gfx_room.py draw|check room
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_baseline  # noqa: E402
import gfx_contest  # noqa: E402,F401
import gfx_typeband  # noqa: E402,F401  (fill "ink:band:F:W": the TYPE band under the status label)

gfx_baseline.install()

# The MY ROOM logo (top of the three calendar screens) carries the katakana subtitle マイルーム under the Latin
# letters, and the subtitle's white outline overpainted the bottoms of the R-O-O-M outlines. A flat clear would cut
# the letters off, so `paint_logo` rebuilds the letters' bottom edge column by column.
LOGO_SCREENS = [(1099, "s1105"), (1100, "s1106"), (1101, "s1107")]
LOGO_Y = (129, 192)          # stored columns of the logo's lettering
LOGO_X = (214, 236)          # stored rows: the subtitle sits at 215-229, the letters' fill ends at about 230-234
LOGO_FILL = (135, 148, 186, 217, 224)     # the letters' orange fills (the subtitle's own fill lies below x=228)
LOGO_SAMPLE_Y = 112          # a column under the Y, whose bottom edge the subtitle never touched


def paint_logo():
    import numpy as np
    from PIL import Image
    import gfx_setup
    for ncgr, part in LOGO_SCREENS:
        path = gfx.GFX / "out" / "room" / f"{ncgr}_{part}.png"
        if not path.is_file():
            continue
        im = Image.open(path)
        a = np.array(im).astype(np.int32)                     # [y, x]
        jp = gfx_setup._original(ncgr, part).astype(np.int32)

        def lowest_fill(col):
            xs = [x for x in range(229, 240) if col[x] in LOGO_FILL and col[x + 1] in LOGO_FILL]
            return xs[0] if xs else None

        fe = lowest_fill(jp[LOGO_SAMPLE_Y])
        profile = [jp[LOGO_SAMPLE_Y, fe - 1 - k] for k in range(6)]   # AA, white, AA, outline, shadow, shadow
        raw = {y: lowest_fill(jp[y]) for y in range(LOGO_Y[0] - 5, LOGO_Y[1] + 5)}
        for y in range(*LOGO_Y):
            a[y, LOGO_X[0]:231] = 255                                   # the whole subtitle zone, then the edge
            a[y, 231:LOGO_X[1] + 1] = jp[y, 231:LOGO_X[1] + 1]
            near = sorted(v for v in (raw[y + d] for d in range(-4, 5)) if v is not None)
            if len(near) < 6:                                           # past the last letter: the original
                continue
            f = near[len(near) // 2]       # median of 9 columns: a smooth edge (the O holes and dithering jump 1-5 px)
            for k, v in enumerate(profile):
                x = f - 1 - k
                if x <= 230 and x >= LOGO_X[0]:
                    a[y, x] = v
        res = Image.fromarray(a.astype(np.uint8), "P")
        res.putpalette(im.getpalette())
        res.save(path)
        np.save(path.with_suffix(".npy"), a.astype(np.uint16))


if __name__ == "__main__":
    rc = gfx.main(sys.argv[1:])
    if sys.argv[1:2] == ["draw"] and sys.argv[2:3] == ["room"]:
        paint_logo()
    sys.exit(rc)
