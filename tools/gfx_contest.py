"""gfx.py for the contest group (also used by room): empty OBJ cells export as blank, exp_bg10/11 (637, 639) borrow
contest_exp_bg_s.NCLR for the preview, and the `base` column accepts `under:cN[:row]` = the shared (plate) tiles of
ANOTHER cell cN of the same NCGR, placed by OAM origin, optionally recoloured to palette row `row`. Use it when the
cell's own plate tiles are also its lettering tiles (so plain `under` keeps Japanese). A `+own` suffix
(`under:c2+own`, `under:c2:1+own`) limits the plate to the rows' rects and keeps the cell's own art outside them.
Usage: python -X utf8 tools/gfx_contest.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_cg_env  # noqa: E402,F401  (pix3x5 for the room map)
import gfx_plate  # noqa: E402,F401  (fill "ink:a,b,c" erases lettering and inpaints the plate: 702 pills)
import gfx_typeband  # noqa: E402,F401  (fill "ink:cband:F:W": the TYPE band under the battle status label)

for _n in (637, 639):
    gfx.PALETTES[_n] = "Bg/contest_exp_bg_s.NCLR"
for _n in (1103, 1104):  # room OBJ banks share myroom_obj.NCLR
    gfx.PALETTES[_n] = "Bg/myroom_obj.NCLR"

_orig_blocks = gfx.blocks_obj


def blocks_obj(cell, n):
    try:
        return _orig_blocks(cell, n)
    except ValueError:
        return [], 8, 8, (0, 0)


gfx.blocks_obj = blocks_obj

_orig_draw_rows = gfx.draw_rows

# Allow 8 letters in the 32px beside a five-digit result. These are row
# masks of a three-pixel-wide display face, at native resolution.
_P7 = {
    "A": "2557555", "G": "3445553", "Z": "7112447",
    "C": "3444443", "D": "6555556", "E": "7446447", "I": "7222227",
    "L": "4444447", "M": "9ff9999", "N": "9ddb999", "O": "2555552",
    "R": "6556555", "S": "3442116", "T": "7222222", "U": "5555557",
    "V": "5555552", "Y": "5552222",
}
_mask = gfx.text_mask


def _comma_mask(r):
    """gfx.text_mask for MochiyPopOne lines that contain a comma: at 9-10 px the 1-bit font draws the comma as a
    2x2 dot with no tail (reads as a full stop), so add the two tail pixels (below, then below-left)."""
    from PIL import Image, ImageDraw
    f = gfx.font(r["font"], r["size"])
    lines = r["text"].replace("\\n", "\n").split("\n")
    lh = max(f.getbbox("Ag")[3], 1) + int(r.get("leading") or 0)
    width = int(max(f.getlength(line) for line in lines)) + 8 + 2 * int(float(r["size"]))
    mask = Image.new("L", (width, lh * len(lines) + 8), 0)
    d = ImageDraw.Draw(mask)
    d.fontmode = "1"
    for k, line in enumerate(lines):
        d.text(((width - f.getlength(line)) / 2, 2 + k * lh), line, font=f, fill=255)
    m = np.array(mask) > 127
    for k, line in enumerate(lines):
        for i, ch in enumerate(line):
            if ch != ",":
                continue
            # The comma's own pixels: the line up to and including it, minus the line up to it (same origin).
            pair = []
            for part in (line[:i + 1], line[:i]):
                t = Image.new("L", mask.size, 0)
                dd = ImageDraw.Draw(t)
                dd.fontmode = "1"
                dd.text(((width - f.getlength(line)) / 2, 2 + k * lh), part, font=f, fill=255)
                pair.append(np.array(t) > 127)
            ys, xs = (pair[0] & ~pair[1]).nonzero()
            if len(xs) and ys.max() - ys.min() <= 2 and xs.max() - xs.min() <= 2:  # a bare dot: add the tail
                yb, xl = ys.max(), xs.min()
                m[yb + 1, xl] = True
                m[yb + 2, max(xl - 1, 0)] = True
    xscale = float(r.get("xscale") or 1)
    if xscale != 1:
        m = np.array(Image.fromarray(m.astype(np.uint8) * 255).resize(
            (max(1, round(m.shape[1] * xscale)), m.shape[0]), Image.NEAREST)) > 127
    ys, xs = m.nonzero()
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


# MochiyTight glyph overrides at size 10 (rows hung from the font's own glyph top row): the font's own 1-bit "s"
# has two closed bowls and reads as "a".
_TIGHT_FIX = {
    ("10", "s"): [".####", "##..#", "##...", ".###.", "...##", "#..##", "####."],
    # sizes 8-9: the font's "a" is a one-bowl glyph with a hat that reads as "o"
    ("9", "a"): [".....", ".###.", "....#", ".####", "#...#", "#...#", ".####"],
    ("8", "a"): [".###.", "....#", ".####", "#...#", "#...#", ".####"],
    # size 9: the font's "u" is lopsided (right stem 3 px in, bottom bar running 2 px past it): with the nameplate
    # outline it reads as a "w"/"m" blob, so use a plain two-stem u
    ("9", "u"): ["#..#", "#..#", "#..#", "#..#", "#..#", ".###"],
}


def _tight_line(text, f, size, gap):
    """One line of MochiyTight: glyphs kerned row by row to `gap` px apart, words 5 px apart."""
    from PIL import Image, ImageDraw
    h = int(float(size) * 2) + 8
    canvas = np.zeros((h, 0), bool)
    pending = 0  # extra px for a space
    for ch in text:
        if ch == " ":
            pending += 5
            continue
        mask = Image.new("L", (int(f.getlength(ch)) + 16, h), 0)
        d = ImageDraw.Draw(mask)
        d.fontmode = "1"
        d.text((8, 3), ch, font=f, fill=255)
        g = np.array(mask) > 127
        fix = _TIGHT_FIX.get((str(size), ch))
        if fix:  # same top row as the font's own glyph
            top = g.any(axis=1).nonzero()[0].min()
            g = np.zeros_like(g)
            for k, line in enumerate(fix):
                g[top + k, 8:8 + len(line)] = [c == "#" for c in line]
        xs = g.any(axis=0).nonzero()[0]
        g = g[:, xs.min():xs.max() + 1]
        if canvas.shape[1] == 0:
            canvas = g
            continue
        # Kern row by row: the glyph goes as close as `gap` px to the ink already placed on every row they share
        # (so a glyph can tuck under the bar of a T).
        right = np.array([(row.nonzero()[0].max() + 1) if row.any() else -99 for row in canvas])
        left = np.array([row.nonzero()[0].min() if row.any() else 99 for row in g])
        start = int((right + gap - left).max())
        if pending:
            start = max(start, canvas.shape[1] + gap - 1 + pending)
        pending = 0
        new = np.zeros((h, max(canvas.shape[1], start + g.shape[1])), bool)
        new[:, :canvas.shape[1]] = canvas
        new[:, start:start + g.shape[1]] |= g
        canvas = new
    ys, xs = canvas.nonzero()
    return canvas[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _tight_mask(r):
    """Font column "MochiyTight": MochiyPopOne at its own size, each glyph keeping its native 1-bit shape, repacked
    with 1 px between the glyph inks (+ `leading` px, may be negative). For labels that are too wide at the native
    2 px spacing, where an xscale squeeze would drop columns out of the 2 px strokes. A "\\n" in the text stacks
    the lines (centred, each as close as 1 px to the ink above it in every column) for names taller than wide."""
    f = gfx.font("MochiyPopOne-Regular.ttf", r["size"])
    gap = 1 + int(r.get("leading") or 0)
    lines = [_tight_line(t, f, r["size"], gap) for t in r["text"].replace("\\n", "\n").split("\n")]
    m = lines[0]
    for nxt in lines[1:]:
        w = max(m.shape[1], nxt.shape[1])
        a = np.zeros((m.shape[0], w), bool)
        a[:, (w - m.shape[1]) // 2:(w - m.shape[1]) // 2 + m.shape[1]] = m
        b = np.zeros((nxt.shape[0], w), bool)
        b[:, (w - nxt.shape[1]) // 2:(w - nxt.shape[1]) // 2 + nxt.shape[1]] = nxt
        bottom = np.array([(col.nonzero()[0].max() + 1) if col.any() else -99 for col in a.T])
        top = np.array([col.nonzero()[0].min() if col.any() else 99 for col in b.T])
        start = int((bottom + 1 - top).max())
        m = np.zeros((max(a.shape[0], start + b.shape[0]), w), bool)
        m[:a.shape[0]] = a
        m[start:start + b.shape[0]] |= b
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


_PILL_MID = 13            # a stored y inside the straight part, clear of the Japanese lettering, in 1103's 64 px pills
_PILL_ENDS = (13, 50)     # stored y up to / from which the pill's own rounded ends are untouched by the lettering


def _pill(rom, ncgr, part, src, row):
    """A label-free long pill (the room menu's Next Day / Town / Contest buttons, 1103 c14..c37): the rounded, outlined
    ends of the Japanese cell `src` (the original art, y <= 13 and y >= 50) joined by its own column at y 13 repeated
    along the straight part, in palette row `row`. The old plate was a rectangle of fill rows whose square corners stuck
    out past the rounded outline."""
    t = gfx.render(rom, ncgr, src)[1].astype(np.int64)
    h, w = t.shape
    a = np.zeros_like(t)
    mid = t[_PILL_MID].copy()
    for x in range(1, w):   # the row at the pill's rounded top edge samples an end-shading pixel: take the face next to it
        if mid[x] and mid[x] % 16 not in (5, 6, 7, 12, 13):
            mid[x] = mid[x - 1]
    for x in range(w):
        for y in range(h):
            v = t[y, x] if y <= _PILL_ENDS[0] or y >= _PILL_ENDS[1] else mid[x]
            if v:
                a[y, x] = v % 16 + 16 * row
    shape = gfx.render(rom, ncgr, part)[1].shape   # the pressed states' cells are 1-3 stored columns thinner
    out = np.zeros(shape, a.dtype)
    out[:, :min(shape[1], w)] = a[:shape[0], :min(shape[1], w)]
    return out


def _window_mask(r):
    """Text "@S/L:string": one label drawn across several sprites side by side (the opponent names on the battle
    list, 655 c46+c47 and c48+c49: Japanese 桂 ヒナギク runs over both cells). The string is laid out once, centred in a
    window of L stored columns, and this cell takes the columns S..S+rect height. Returned padded to the whole rect,
    so the draw loop's centring leaves it where it is."""
    head, _, text = r["text"].partition(":")
    head, _, grow = head.partition("+")   # "+G": dilate by G (1 = plus, 2 = the draw loop's outer-ring diamond)
    start, total = (int(v) for v in head[1:].split("/"))
    x, y, w, h = (int(v) for v in r["rect"].split(","))
    mk = _tight_mask if r["font"] == "MochiyTight" else _mask
    if "|" in text:
        # "Word|G|Word": the words laid out with exactly G stored columns of bare face between their ink (the rings
        # then stay G - 2 * ring radius apart), their baselines (bottom of the first letter) on one row.
        toks = text.split("|")
        words = [mk(dict(r, text=t, rot="0")) for t in toks[0::2]]
        gaps = [int(g) for g in toks[1::2]]
        base = []
        for t, wm in zip(toks[0::2], words):
            first = mk(dict(r, text=t[0], rot="0"))
            base.append(int(np.flatnonzero(wm[:, :first.shape[1]].any(axis=1))[-1]))
        above, below = max(base), max(wm.shape[0] - 1 - b for wm, b in zip(words, base))
        m = np.zeros((above + below + 1, sum(wm.shape[1] for wm in words) + sum(gaps)), bool)
        x0 = 0
        for k, (wm, b) in enumerate(zip(words, base)):
            m[above - b:above - b + wm.shape[0], x0:x0 + wm.shape[1]] = wm
            x0 += wm.shape[1] + (gaps[k] if k < len(gaps) else 0)
    else:
        m = mk(dict(r, text=text, rot="0"))
    canvas = np.zeros((w, total), bool)
    top, left = (w - m.shape[0]) // 2, (total - m.shape[1]) // 2
    canvas[top:top + m.shape[0], left:left + m.shape[1]] = m
    g = int(grow or 0)
    if g:
        # The draw loop's own rings skip the negative slice starts at a rect edge, and these labels run across a
        # cell seam, so the rings are drawn as extra rows whose ink is this dilated mask (same kernels as gfx.py).
        grown = canvas.copy()
        for dy in range(-g, g + 1):
            for dx in range(-g, g + 1):
                if abs(dx) + abs(dy) > g + (g > 1):
                    continue
                shifted = np.zeros_like(canvas)
                ys, xs = slice(max(dy, 0), w + min(dy, 0)), slice(max(dx, 0), total + min(dx, 0))
                yd, xd = slice(max(-dy, 0), w + min(-dy, 0)), slice(max(-dx, 0), total + min(-dx, 0))
                shifted[ys, xs] = canvas[yd, xd]
                grown |= shifted
        canvas = grown
    return np.rot90(canvas[:, start:start + h], -(int(r.get("rot") or 0) // 90))


def text_mask(r):
    if r["text"].startswith("@") and ":" in r["text"]:
        return _window_mask(r)
    if r["font"] == "MochiyTight":
        return _tight_mask(r)
    if r["font"].startswith("MochiyPopOne") and "," in r["text"]:
        return _comma_mask(r)
    if r["font"] != "pix3x7":
        return _mask(r)
    chars = []
    name = r["text"].upper()
    for ch in name:
        if ch == "I" and len(name) >= 10:  # Saginomiya needs two narrow stems in a 40px cell
            chars.append([[1, 0]] * 7)
            continue
        bits = (8, 4, 2, 1, 0) if ch in "MN" else (4, 2, 1, 0)
        chars.append([[int(row, 16) & bit for bit in bits] for row in _P7[ch]])
    return np.rot90(np.hstack(chars)[:, :-1].astype(bool), -1)


gfx.text_mask = text_mask


def _under_other(rom, ncgr, part, src, row, src_ncgr=None, aligned=False):
    """Plate-only pixels of cell `src` (tiles shared with other cells; of another NCGR if src_ncgr), shifted to
    `part`'s OAM origin (`aligned`: not shifted, the two cells' images are laid out the same: 729 c68 No / c69 Yes)."""
    img_, idx, _ = gfx.render(rom, ncgr, part)
    a = np.zeros_like(idx)
    sn = src_ncgr or ncgr
    share = gfx.users(rom, sn)
    f = rom.files[sn]
    t = gfx.tiles(f)
    (sx, sy) = gfx.blocks_obj(rom.files[gfx.cell_file(rom, sn)], int(src[1:]))[3]
    (tx, ty) = gfx.blocks_obj(rom.files[gfx.cell_file(rom, ncgr)], int(part[1:]))[3]
    dx, dy = (0, 0) if aligned else (sx - tx, sy - ty)
    for x, y, tile, hf, vf, pal in gfx.layout(rom, sn, src)[0]:
        if tile < len(t) and len(share.get(tile, ())) > 1:
            px = t[tile][:, ::-1] if hf else t[tile]
            px = px[::-1] if vf else px
            val = px.astype(np.uint16) + ((pal if row is None else row) * 16 if not gfx.deep(f) else 0)
            yy, xx = y + dy, x + dx
            if 0 <= yy and 0 <= xx and yy + 8 <= a.shape[0] and xx + 8 <= a.shape[1]:
                a[yy:yy+8, xx:xx+8][px != 0] = val[px != 0]
    return a


def draw_rows(rom, ncgr, part, rows):
    shaded = draw_shaded(draw_rows, rom, ncgr, part, rows)
    if shaded:
        return shaded
    if not any(str(r.get("base", "")).startswith(("under:", "plate:", "same:", "wide:", "pill:")) for r in rows):
        return _orig_draw_rows(rom, ncgr, part, rows)
    # Rows with an `under:`/`plate:` base: paint the plate first, then run the remaining rows through the original.
    plain = []
    plate = None
    own = False
    wide = False
    shade = False   # `+shade`: rebuild the lettering drop shadow under the English letters (see _letter_shadow)
    thick = False   # `+thick`: the Yes pill 3 px thicker, as the dialog's 639 s640 plate under it (see _thicken)
    for r in rows:
        b = str(r.get("base", ""))
        while b.endswith(("+own", "+shade", "+thick")):
            if b.endswith("+own"):
                own, b = True, b[:-4]
            elif b.endswith("+thick"):
                thick, b = True, b[:-6]
            else:
                shade, b = True, b[:-6]
        if b.startswith("wide:"):
            bits = b.split(":")
            plate = _thicken(_stretch(_under_other(rom, ncgr, part, bits[1], int(bits[2]) if len(bits) > 2 else None,
                                                   aligned=True)))
            wide = True
            r = dict(r, base="-")
        elif b.startswith("pill:"):
            bits = b.split(":")
            plate = _pill(rom, ncgr, part, bits[1], int(bits[2]))
            r = dict(r, base="-")
        elif b.startswith("under:"):
            bits = b.split(":")
            plate = _under_other(rom, ncgr, part, bits[1], int(bits[2]) if len(bits) > 2 else None)
            r = dict(r, base="-")
        elif b.startswith("same:"):
            bits = b.split(":")
            plate = _under_other(rom, ncgr, part, bits[1], int(bits[2]) if len(bits) > 2 else None, aligned=True)
            r = dict(r, base="-")
        elif b.startswith("plate:"):
            bits = b.split(":")
            plate = _under_other(rom, ncgr, part, bits[2], int(bits[3]) if len(bits) > 3 else None, int(bits[1]))
            r = dict(r, base="-")
        plain.append(r)
    if thick and not wide:
        plate = _thicken(plate)
    orig_render = gfx.render

    def render(rom_, n, p):
        img_, idx, blocks = orig_render(rom_, n, p)
        if p == part and n == ncgr:
            if not own:
                return img_, plate.copy(), blocks
            # `+own`: the plate replaces the cell only inside the rows' rects; outside them the cell keeps its own
            # art (the shading band of 729 c1). Not for cells whose own plate has another outline (655 c8 No) or
            # whose lettering runs past the rect (838 Start): those take the whole plate.
            inside = np.zeros(idx.shape, bool)
            for r in rows:
                x, y, w, h = (int(v) for v in r["rect"].split(","))
                inside[max(y, 0):y + h, max(x, 0):x + w] = True
            idx = np.where(inside, plate, idx)
        return img_, idx, blocks

    gfx.render = render
    try:
        out, a = _orig_draw_rows(rom, ncgr, part, plain)
    finally:
        gfx.render = orig_render
    if wide or not own:
        if not shade:
            return out, a
        a = _bottom_band(_letter_shadow(a, plate, rows), (5, 6, 7, 10))
        img = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
        img.putpalette(out.getpalette())
        return img, a
    a = _dust(_shade(a, plate, rows), rows)
    if shade:
        a = _letter_shadow(a, plate, rows)
    img = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
    img.putpalette(out.getpalette())
    return img, a


_STRETCH_AT = (14, 18, 22, 26, 30, 34)   # plate rows doubled to turn the 42 px Yes pill into the 48 px No pill


def _stretch(plate):
    """The 655 No buttons are 6 px longer than Yes (the dialog's No plate is 48 px, Yes 42): the Yes pill (plate rows
    3..44) with one row doubled at each of _STRETCH_AT, placed on rows 0..47 (the rounded ends keep their shape)."""
    out = np.zeros_like(plate)
    dst = 0
    for y in range(3, 45):
        for _ in range(2 if y in _STRETCH_AT else 1):
            out[dst] = plate[y]
            dst += 1
    return out


_THICK_AT = (9, 12, 15)   # pill columns doubled by _thicken


def _thicken(plate):
    """The 655 Yes/No pills are 18 px thick (x 3..20), the 639 s640 plate under them 21 (46..66): double three face
    columns (the 639 plate is then redrawn from this same silhouette, so the composite shows one outline)."""
    out = np.zeros_like(plate)
    dst = 0
    for x in range(plate.shape[1]):
        for _ in range(2 if x in _THICK_AT else 1):
            if dst < plate.shape[1]:
                out[:, dst] = plate[:, x]
            dst += 1
    return out


def _bottom_band(a, faces=(5, 6, 7)):
    """The olive strip along the bottom edge of a button (as 655 c7 has under the outline, x 4): one SHADE row on the
    straight part of the pill, where the rim row (the cell's lowest stored x) is outline and the next is face."""
    out = a.copy()
    cols = np.flatnonzero((a != 0).any(axis=0))
    if not len(cols):
        return out
    lo = int(cols[0])
    for y in range(a.shape[0]):
        if a[y, lo] % 16 == 12 and a[y, lo] != 0 and a[y, lo + 1] % 16 in faces:
            out[y, lo + 1] = a[y, lo + 1] - a[y, lo + 1] % 16 + SHADE
    return out


def wants_shade(rows):
    """A base of `-` or `clean:...` that ends in `+shade` (the under:/same:/wide:/plate: bases handle it themselves)."""
    for r in rows:
        b = str(r.get("base", "") or "")
        if b.endswith("+shade"):
            b = b[:-6]
            if b in ("", "-") or b.startswith("clean:"):
                return True
    return False


def draw_shaded(draw, rom, ncgr, part, rows):
    """Row-level `+shade` for cells drawn from fill rows or a `clean:` plate (the schedule's and room's buttons): a
    row's base column ends in `+shade`. Draw the cell with `draw` as usual, then give the English lettering the
    2 px olive drop shadow and the plate the olive strip along its bottom edge that the Japanese button has. Returns
    None when no row asks for it."""
    if not wants_shade(rows):
        return None
    plain = [dict(r, base=str(r.get("base", "")).removesuffix("+shade")) for r in rows]
    out, a = draw(rom, ncgr, part, plain)
    text_rows = [r for r in plain if str(r.get("text", "")).strip()]
    blank = [r for r in plain if not str(r.get("text", "")).strip()]   # the plate: every row that paints no lettering
    _, plate = draw(rom, ncgr, part, blank or [dict(plain[0], text="", fill="-")])
    a = _letter_shadow(a, plate, text_rows or plain)
    a = _bottom_band(a, (5, 6, 7, 10))
    img = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
    img.putpalette(out.getpalette())
    return img, a


def _letter_shadow(a, plate, rows):
    """Lettering drop shadow (a row's base suffix `+shade`, for the states where the JP button has one): first erase
    the shadow scraps the Japanese left (index-13 pixels at x >= 7 that the plate does not have; the plate's own rim
    band lies below x 7), then put a 2 px shadow under every English lettering pixel (towards lower x in the stored
    art), on face pixels of the plate only, so it follows each letter (Y, e, s) and none is left floating."""
    x0, y0, w, h = (int(v) for v in rows[0]["rect"].split(","))
    out = a.copy()
    scrap = (a % 16 == SHADE) & (a != 0) & (plate % 16 != SHADE)
    scrap[:, :7] = False
    out[scrap] = plate[scrap]
    letters = (out != plate) & (out != 0)
    letters[:, :x0] = False
    letters[:max(y0, 0)] = False
    letters[y0 + h:] = False
    for yy, xx in zip(*np.nonzero(letters)):
        for d in (1, 2):
            t = xx - d
            if t >= 0 and out[yy, t] == plate[yy, t] and plate[yy, t] % 16 in (5, 6, 7):
                out[yy, t] = plate[yy, t] - plate[yy, t] % 16 + SHADE
    return out


EDGE, SHADE, FACE = 13, 13, 5   # button pixel indices within a palette row: left rim, lettering drop shadow, face


def _shade(a, plate, rows):
    """`+own` buttons keep their own art left of the label rect, and with it the Japanese lettering's drop shadow (2-3
    px of index 13 just left of each glyph row): loose dashes once the English is drawn (round 9: OK, Next, Back, Yes
    on the battle and contest screens). Repaint that strip as face and drop a 2 px shadow left of the English label in
    each row it reaches, as the original does under its kanji."""
    x0 = min(int(r["rect"].split(",")[0]) for r in rows)
    a = a.copy()
    for y in range(a.shape[0]):
        row = a[y]
        nz = np.flatnonzero(row)
        if not len(nz):
            continue
        rim = next((x for x in nz if row[x] % 16 == EDGE), None)
        if rim is None or rim >= x0:
            continue
        base = int(row[rim]) - EDGE
        label = next((x for x in range(x0, a.shape[1]) if row[x] and row[x] != plate[y, x]), None)
        stop = label if label is not None else x0
        for x in range(rim + 1, stop):
            if row[x] % 16 == SHADE:
                row[x] = base + FACE
        if label is not None:
            for x in (label - 2, label - 1):
                if x > rim and row[x] % 16 == FACE:
                    row[x] = base + SHADE
    return a


def _dust(a, rows):
    """`+own` buttons also keep loose scraps of the Japanese lettering's lower outline in the strip left of the label
    rect (dark dashes and a few light dots between the face and the plate rim, 'greyed OK' on the battle tiles, the
    Next button on the contest intro). Repaint every blob of non-face pixels in that strip as face unless it is part
    of the plate's rounded ends: columns up to the rim's second line are left alone, and a 4-connected blob in the
    columns beyond is kept only when it reaches the end pixel (first or last stored y) of its column."""
    x0 = min(int(r["rect"].split(",")[0]) for r in rows)
    a = a.copy()
    cols = np.flatnonzero((a != 0).any(axis=0))
    if not len(cols) or cols[0] + 3 >= x0:
        return a
    lo = int(cols[0])
    ends = np.zeros(a.shape, bool)
    for x in range(a.shape[1]):
        ys = np.flatnonzero(a[:, x])
        if len(ys):
            ends[ys[0], x] = ends[ys[-1], x] = True
    blob = (a != 0) & (a % 16 != FACE)
    blob[:, x0:] = False
    blob[:, :lo + 2] = False
    seen = np.zeros(a.shape, bool)
    h, w = a.shape
    for y0, xs in zip(*np.nonzero(blob)):
        if seen[y0, xs]:
            continue
        comp, stack, anchored = [], [(y0, xs)], False
        seen[y0, xs] = True
        while stack:
            y, x = stack.pop()
            comp.append((y, x))
            anchored |= bool(ends[y, x])
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < h and 0 <= xx < w and blob[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        if not anchored:
            for y, x in comp:
                a[y, x] = a[y, x] - a[y, x] % 16 + FACE
    return a


gfx.draw_rows = draw_rows

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
