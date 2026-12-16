"""tools/gfx.py with the palettes the stem rule misses for the rental shop, item shop, extras and save groups.

    python -X utf8 tools/gfx_shops.py export|draw|check ...   (same arguments as tools/gfx.py)

The build's own `gfx.apply` renders BG screens to compare them, so these entries must also live in
gfx.PALETTES (shared code) before the build can import the shops/extras groups; see the agent report.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402  (fill "ink:..." inpaint erase, for the rental video covers 1280-1285 c1)
import gfx_setup  # noqa: E402  (paint_tab: the "Details" chip stretched to the English label)

gfx.draw_rows = gfx_plate._draw_rows  # the erase only: gfx_plate's BG palette-row remap would recolour 1275_s1276

# Hand-made 4-5 px wide, 7 px tall lowercase for the "Tsundere" type badge (1293 c58, font column "pix5x7", size and
# xscale ignored, 1 px between letters): a squeezed MochiyPopOne lost the strokes of the u, a 5 px Silkscreen read as
# "TSUNDEAE". Only the letters that word needs; the x-height is 5 rows, T and d take all 7.
_P57 = {
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "s": ["....", "....", ".###", "#...", ".##.", "...#", "###."],
    "u": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###"],
    "n": ["....", "....", "###.", "#..#", "#..#", "#..#", "#..#"],
    "d": ["...#", "...#", ".###", "#..#", "#..#", "#..#", ".###"],
    "e": ["....", "....", ".##.", "#..#", "####", "#...", ".###"],
    "r": ["....", "....", "#.##", "##..", "#...", "#...", "#..."],
}
_prev_text_mask = gfx.text_mask


def _text_mask(r):
    if r["font"] != "pix5x7":
        return _prev_text_mask(r)
    import numpy as np
    cols = []
    for ch in r["text"]:
        cols += [np.array([[c == "#" for c in row] for row in _P57[ch]]), np.zeros((7, 1), bool)]
    m = np.hstack(cols[:-1])
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


gfx.text_mask = _text_mask

PALETTES = {
    1275: "Bg/rentalshop_bg.NCLR", 1277: "Bg/rentalshop_bg.NCLR",
    1280: "Bg/rentalshop_obj_ma.NCLR", 1281: "Bg/rentalshop_obj_mb.NCLR", 1282: "Bg/rentalshop_obj_mc.NCLR",
    1283: "Bg/rentalshop_obj_md.NCLR", 1284: "Bg/rentalshop_obj_me.NCLR", 1285: "Bg/rentalshop_obj_mf.NCLR",
    1286: "Bg/rentalshop_obj_ma.NCLR",   # menu sheet: colours checked against the logos' shared plate tiles
    # extras (omake): the NCGR stems have no NCLR of their own
    1264: "Bg/omake_bg_s.NCLR", 1265: "Bg/omake_bg_s.NCLR", 1266: "Bg/omake_bg_s.NCLR", 1267: "Bg/omake_bg_s.NCLR",
    1268: "Bg/omake_bg_s.NCLR", 1269: "Bg/omake_bg_s.NCLR", 1270: "Bg/omake_bg_s.NCLR", 1271: "Bg/omake_bg_s.NCLR",
}
gfx.PALETTES.update(PALETTES)

# Button stickers whose Japanese overlapped the plate's rounded ends (rows 0-6 and 41-47): after drawing, the ends
# are copied from the shortest label of the same state (c23/c24/c25 "Back"), whose plate ends are untouched.
CAP_RESTORE = {1293: range(26, 32)}  # 1323 uses the unmodified plate under its label sprites
CAP_TEMPLATE = {0: 23, 1: 24, 2: 25}   # state (cell - first cell of its trio) -> template cell
# "No" (c29-c31) is short: Back's ends carry the top of Back's own lettering outline (a stray white stroke beside
# the N), so it takes the clean ends of the Yes pill of the same state instead.
CAP_OVERRIDE = {(1293, 29): 32, (1293, 30): 33, (1293, 31): 34}


def restore_caps():
    import numpy as np
    from PIL import Image
    out = gfx.GFX / "out" / "shops"
    for ncgr, cells in CAP_RESTORE.items():
        for c in cells:
            target = out / f"{ncgr}_c{c}.png"
            template = out / f"{ncgr}_c{CAP_OVERRIDE.get((ncgr, c), CAP_TEMPLATE[(c - 23) % 3])}.png"
            if not (target.is_file() and template.is_file()):
                continue
            im = Image.open(target)
            a = np.array(im)
            t = np.array(Image.open(template))
            w = min(a.shape[1], t.shape[1])
            for rows in (slice(0, 7), slice(41, 48)):
                a[rows, :w] = t[rows, :w]
            res = Image.fromarray(a, "P")
            res.putpalette(im.getpalette())
            if "transparency" in im.info:
                res.info["transparency"] = im.info["transparency"]
            res.save(target)
            np.save(target.with_suffix(".npy"), a.astype(np.uint16))


CIRCLES = {49: (60, 55, 58), 50: (60, 55, 58), 51: (56, 50, 53), 52: (56, 50, 53), 53: (75, 69, 72),
           54: (75, 69, 72), 55: (60, 55, 58), 56: (60, 55, 58)}   # cell -> (light, dark, edge) of the split disc
CIRCLE_TEXT = {49: ("Fit", 49), 50: ("Fit", 63), 51: ("Hat", 57), 52: ("Hat", 61), 53: ("Etc", 70), 54: ("Etc", 78),
               55: ("Item", 49), 56: ("Item", 63)}   # cell -> (label, ink index)
TAGS = {57: ("Fit", 55, 63), 58: ("Hat", 50, 63)}    # cell -> (label, plate colour, ink); glyph box x 4-13, y 3-11


def _label_mask(text, size=8, font="Silkscreen-Regular.ttf", length=None):
    """Bit mask of `text` rotated like the sprite sheet (rot 90), squeezed to at most `length` rows."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(gfx.ROOT / "fonts" / font), size)
    l, t, r, b = f.getbbox(text)
    mask = Image.new("L", (r - l + 2, b - t + 2), 0)
    ImageDraw.Draw(mask).text((1 - l, 1 - t), text, font=f, fill=255)
    m = np.array(mask) > 110
    ys, xs = np.nonzero(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if length and m.shape[1] > length:
        m = np.array(Image.fromarray(m.astype(np.uint8) * 255).resize((length, m.shape[0]), Image.BOX)) > 110
    return np.rot90(m, -1)


def _put(a, m, cx, cy, ink):
    h, w = m.shape
    y0, x0 = int(round(cy - h / 2)), int(round(cx - w / 2))
    a[y0:y0 + h, x0:x0 + w][m] = ink


def paint_circles():
    """1323 c49-c58: the round category icons are split along a diagonal (x + y = 31) and the small tags sit on a
    flat plate. The old glyphs are wiped (disc / glyph box) and a pixel-font label is placed by hand."""
    import numpy as np
    from PIL import Image
    for c, (light, dark, edge) in CIRCLES.items():
        path = gfx.GFX / "out" / "shops" / f"1323_c{c}.png"
        if not path.is_file():
            continue
        im = Image.open(path)
        a = np.array(im)
        for y in range(32):
            for x in range(32):
                if (x - 15.5) ** 2 + (y - 15.5) ** 2 <= 7.8 ** 2:
                    a[y, x] = dark if x + y >= 32 else edge if x + y == 31 else light
        text, ink = CIRCLE_TEXT[c]
        _put(a, _label_mask(text, length=13), 15.5, 15.5, ink)
        res = Image.fromarray(a, "P")
        res.putpalette(im.getpalette())
        res.save(path)
        np.save(path.with_suffix(".npy"), a.astype(np.uint16))
    for c, (text, plate, ink) in TAGS.items():
        path = gfx.GFX / "out" / "shops" / f"1323_c{c}.png"
        if not path.is_file():
            continue
        im = Image.open(path)
        a = np.array(im)
        a[3:12, 4:14] = plate
        _put(a, _label_mask(text, length=9), 8.5, 7.0, ink)
        res = Image.fromarray(a, "P")
        res.putpalette(im.getpalette())
        res.save(path)
        np.save(path.with_suffix(".npy"), a.astype(np.uint16))


# "Details" tabs on the shop screens: (ncgr, part, stored x of the tab's first row, ink). The original chip and its drop
# shadow are stretched to the label (gfx_setup.paint_tab), so the shadow and the margins follow the English width.
TABS = [(1275, "s1276", 43, 31), (1277, "s1279", 111, 31), (1317, "s1318", 63, 46), (1319, "s1321", 63, 46),
        (1317, "s1320", 111, 63)]
# The rental screen's "Appeal Skill" tab (the same 16-row chip, the old アピール技 label is wiped by its tsv row first);
# two spaces, because a single MochiyPopOne space is no wider than the gap between letters once outlined.
TABS_TEXT = [(1275, "s1276", 74, 94, "Appeal  Skill")]


def paint_tabs():
    for ncgr, part, x0, ink in TABS:
        gfx_setup.paint_tab("shops", ncgr, part, x0, "Details", ink)
    for ncgr, part, x0, ink, text in TABS_TEXT:     # the Japanese chip ends at viewed column 67 (body column 66)
        gfx_setup.paint_tab("shops", ncgr, part, x0, text, ink, body=66, cap=67)


def clear_card_smudge():
    """1280 c1 (the TsunBuster card, also on the appeal screen): the old logo's lower-left blade left a grey-brown
    shadow smudge (indices 99/108/116) beside the new lettering. gfx_plate's inpaint only takes neighbours of the same
    palette row (so it refills the smudge from its own edge); this cell is 8 bpp, so fill it from any neighbour."""
    import numpy as np
    from collections import Counter
    from PIL import Image
    path = gfx.GFX / "out" / "shops" / "1280_c1.png"
    if not path.is_file():
        return
    im = Image.open(path)
    a = np.array(im).astype(np.int32)
    todo = np.zeros(a.shape, bool)
    todo[6:34, 28:52] = np.isin(a[6:34, 28:52], (99, 108, 116))
    while todo.any():
        new, done = a.copy(), np.zeros_like(todo)
        for y, x in zip(*np.nonzero(todo)):
            vals = [a[yy, xx] for yy in range(max(0, y - 1), min(a.shape[0], y + 2))
                    for xx in range(max(0, x - 1), min(a.shape[1], x + 2))
                    if not todo[yy, xx] and a[yy, xx] not in (96, 142, 24)]    # not the new lettering's outline
            if vals:
                new[y, x] = Counter(vals).most_common(1)[0][0]
                done[y, x] = True
        if not done.any():
            break
        a, todo = new, todo & ~done
    res = Image.fromarray(a.astype(np.uint8), "P")
    res.putpalette(im.getpalette())
    res.save(path)
    np.save(path.with_suffix(".npy"), a.astype(np.uint16))


STAMP = {"cell": 1293, "part": "c64", "text": "Rented", "font": "Silkscreen-Regular.ttf", "size": 8}


def draw_stamp():
    """1293 c64: the tilted rental stamp. The frame leans (about 6 degrees), so the old glyphs are wiped between the
    frame's borders row by row and the English is drawn straight, then sheared to follow the lean."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    path = gfx.GFX / "out" / "shops" / f"{STAMP['cell']}_{STAMP['part']}.png"
    if not path.is_file():
        return
    im = Image.open(path)
    a = np.array(im)
    border = {85, 86, 87, 89, 90, 92, 93}
    paper, ink = 81, 95
    for y in range(7, 44):
        row = a[y]
        cols = [x for x in range(len(row)) if row[x] in border]
        if not cols:
            continue
        lo = cols[0]
        while lo + 1 < len(row) and row[lo + 1] in border:
            lo += 1
        hi = cols[-1]
        while hi - 1 > lo and row[hi - 1] in border:
            hi -= 1
        a[y, lo + 1:hi] = paper
    font = ImageFont.truetype(str(gfx.ROOT / "fonts" / STAMP["font"]), STAMP["size"])
    l, t, r, b = font.getbbox(STAMP["text"])
    mask = Image.new("L", (r - l + 2, b - t + 2), 0)
    ImageDraw.Draw(mask).text((1 - l, 1 - t), STAMP["text"], font=font, fill=255)
    m = np.rot90(np.array(mask) > 110, -1)         # as the tool's rot 90: the sheet is stored sideways
    ys, xs = np.nonzero(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    th, ln = m.shape[1], m.shape[0]
    y0 = 7 + (37 - ln) // 2
    for i in range(ln):
        y = y0 + i
        cx = 14.3 - (y - 4) * 0.1                   # centre line of the leaning frame
        x0 = int(round(cx - th / 2))
        a[y, x0:x0 + th][m[i]] = ink
    res = Image.fromarray(a.astype(np.uint8), "P")
    res.putpalette(im.getpalette())
    res.save(path)
    np.save(path.with_suffix(".npy"), a.astype(np.uint16))


if __name__ == "__main__":
    rc = gfx.main(sys.argv[1:])
    if sys.argv[1:2] == ["draw"] and sys.argv[2:3] == ["shops"]:
        restore_caps()
        paint_circles()
        draw_stamp()
        paint_tabs()
        clear_card_smudge()
    sys.exit(rc)
