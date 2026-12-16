"""gfx.py for the vtr group: every vtr_NNN.NCGR (1374..1437) shares Bg/eff_vtr.NCLR.
Usage: python -X utf8 tools/gfx_vtr.py export|draw|check ... (same arguments as tools/gfx.py).

`draw vtr` also draws the 63 move-title animations (NCGR 1374..1436, TITLES below) after the gfx/vtr.tsv rows:
the English title is laid out once over the union of all buildup cells (reading frame = the stored art turned
counter-clockwise), then every cell keeps only the 8x8 blocks the Japanese cell had, so tiles that cells
share stay identical and the reveal wipes in with the animation. Cell 0 is the tiny one-line version."""
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

for _n in range(1374, 1438):
    gfx.PALETTES[_n] = "Bg/eff_vtr.NCLR"

TITLES = {
    1374: "A So-So Campfire", 1375: "Burnout Heartbeat", 1376: "Lemme Give Orders", 1377: "Tianjin Burst Fist",
    1378: "Talisman of Fate", 1379: "A Shot of Pep!", 1380: "Dragon Uppercut", 1381: "Leonid Meteor Shower",
    1382: "Afro, Launching!", 1383: "Overlord Ghost Blast", 1384: "Protect", 1385: "Million-Volt Smiles",
    1386: "Miracle Bond of Fate", 1387: "Chopin Douleur", 1388: "Checkmate", 1389: "A Cool New Chapter?!",
    1390: "One Truth... Maybe!", 1391: "Rare Card Drop", 1392: "Perp at Bonnoji!", 1393: "Off-Kilter at Heart~",
    1394: "Blow a Smoochie", 1395: "Happy Mind", 1396: "Heaven's Punishment", 1397: "Spacing Out",
    1398: "Lovely Flash!", 1399: "Prism Medallion", 1400: "Secret Heart Contact", 1401: "Thy Spell Is Wrong",
    1402: "Holy Friends", 1403: "Mystic Metamorphosis", 1404: "Roar, My G-Pen!!", 1405: "Money Flash!!",
    1406: "Go! Tama!!", 1407: "Clean Up Your Life!", 1408: "Go! Muffy!!", 1409: "Angel Smile",
    1410: "President's Command!", 1411: "Men-Do-Kote-Tsuki!!", 1412: "Capable Sister", 1413: "Tsukkomi Stream!!",
    1414: "Comedian Soul!", 1415: "Big Sis's Kindness", 1416: "Hand Soap!", 1417: "Hachiyo Six: Destroy",
    1418: "Flight of the Cat!", 1419: "200-Percent Klutz", 1420: "Secret Patchwork Jig", 1421: "Glasses Beam!",
    1422: "Anime Is the Best!!", 1423: "Feel It in Your Soul", 1424: "Tsundere Is Cool!", 1425: "Hamster Crash!!",
    1426: "I'm Normal! So What?", 1427: "The MTB Won't Stop!!", 1428: "Innocent Smile~", 1429: "Class Rep Is No. 1~",
    1430: "Thanks, Bike Shorts!", 1431: "Booze, Money, Bets!!", 1432: "Beautiful Money!!", 1433: "Hopeless Sister",
    1434: "Tears... Who Cares?!", 1435: "Stupid Geppetto~~!!", 1436: "Magic Hermione Power",
}
BIG = "MochiyPopOne-Regular.ttf"
TINY = "Silkscreen-Bold.ttf"


def subtitle_font(ncgr):
    # These strips are one or two tiles short of the bold lettering.
    # Use the regular cut at native resolution to preserve every stroke.
    # The bold cut's W fills in to a heart-shaped blob at 8 px and its ~ is a flat dash (round 12), so titles
    # with either use the regular cut too.
    regular = ncgr in (1384, 1396, 1399) or bool(set("W~") & set(TITLES.get(ncgr, "").upper()))
    return gfx.font("Silkscreen-Regular.ttf" if regular else TINY, 8)


def _colours(rom, ncgr, idx):
    """(ink, outline): the commonest non-white colour of the art and the white of its palette row."""
    rgb = gfx.palette(rom, ncgr)[0].reshape(-1, 3)
    white = [(rgb[i] >= 240).all() for i in range(len(rgb))]
    vals, cnt = np.unique(idx[idx > 0], return_counts=True)
    order = [int(v) for v in vals[np.argsort(-cnt)]]
    ink = next((v for v in order if not white[v]), order[0])
    row = ink // 16 * 16
    outline = next((row + k for k in range(16) if white[row + k]), row + 15)
    return ink, outline



def _partitions(words, m):
    if m == 1:
        yield [" ".join(words)]
        return
    for i in range(1, len(words) - m + 2):
        for rest in _partitions(words[i:], m - 1):
            yield [" ".join(words[:i])] + rest


def _ring(mask, r=1):
    ring = np.zeros_like(mask)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if abs(dx) + abs(dy) <= r:
                ring |= np.roll(np.roll(mask, dy, 0), dx, 1)
    return ring


def _line_mask(text, size):
    """Tight bool ink mask of one line of text."""
    f = gfx.font(BIG, size)
    fb = f.getbbox("Ag")
    img = Image.new("L", (int(f.getlength(text)) + 8, fb[3] + 8), 0)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    d.text((2, 2), text, font=f, fill=255)
    m = np.array(img) > 127
    ys, xs = m.nonzero()
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _fit(ink, uc, rlo, rhi, cc):
    """Best offset (row, col) of `ink` (outline ring included) inside the covered tiles uc, rows rlo..rhi.
    Returns (violating ring pixels, row, col) or None."""
    h, w = ink.shape
    ring = _ring(np.pad(ink, 2), 1)
    rh, rw = ring.shape
    big_h, big_w = uc.shape
    if rhi - rlo < rh or big_w < rw:
        return None
    fs = (big_h + rh, big_w + rw)
    corr = np.fft.irfft2(np.fft.rfft2(uc.astype(float), fs) * np.fft.rfft2(ring[::-1, ::-1].astype(float), fs), fs)
    best = None
    for y in range(max(0, rlo), min(rhi, big_h) - rh + 1):
        row = corr[y + rh - 1, rw - 1:big_w]
        viol = ring.sum() - np.rint(row[:big_w - rw + 1]).astype(int)
        # prefer the least violation, then closest to the column centre
        cost = viol * 1000 + np.abs(np.arange(len(viol)) + rw / 2 - cc)
        x = int(cost.argmin())
        if best is None or cost[x] < best[0]:
            best = (cost[x], int(viol[x]), y + 2, x + 2)
    return None if best is None else (best[1], best[2], best[3])


def _layout(title, uc, jp):
    """Reading-frame mask of the English title, as big as fits inside the cells' tile coverage `uc` (tiles exist
    only where the Japanese had ink). The Japanese lines' bands set the line count and rows.
    Returns (mask, size, violating pixels)."""
    rows = np.where(jp.any(axis=1))[0]
    r0, e = int(rows.min()), int(rows.max() - rows.min() + 1)
    n = max(1, round(e / 38))
    words = title.split(" ")
    cc = (np.where(jp.any(axis=0))[0].min() + np.where(jp.any(axis=0))[0].max()) / 2
    best = None
    for m in range(1, min(n, len(words)) + 1):
        for lines in _partitions(words, m):
            for size in range(40, 8, -1):
                placed, total, ok = [], 0, True
                for k, t in enumerate(lines):
                    ink = _line_mask(t, size)
                    lo = r0 - 3 + k * e // m
                    hi = r0 + 3 + (k + 1) * e // m
                    r = _fit(ink, uc, lo, hi, cc)
                    if r is None:
                        ok = False
                        break
                    placed.append((ink, r))
                    total += r[0]
                if not ok:
                    continue
                npx = sum(int(_ring(np.pad(p[0], 2)).sum()) for p in placed)
                if total <= 0.02 * npx:
                    score = size * (1.0 if m == n else 0.85)
                    if best is None or score > best[0]:
                        mask = np.zeros(uc.shape, bool)
                        for ink, (_, y, x) in placed:
                            mask[y:y + ink.shape[0], x:x + ink.shape[1]] = ink
                        best = (score, mask, size, total)
                    break
    if best is None:
        return None, 0, -1
    return best[1], best[2], best[3]


def _stored(mask, ink, outline, outline_r=1):
    """Reading-frame mask -> stored-frame index array (outline ring, then ink)."""
    out = np.zeros(mask.shape, np.uint16)
    out[_ring(mask, outline_r)] = outline
    out[mask] = ink
    return np.rot90(out, -1)  # reading = stored turned counter-clockwise


KEEP_OLD = (1384, 1416)  # the first (tile-by-tile) method re-imports these two exactly; everything else is re-laid out
REPACK = tuple(n for n in TITLES if n not in KEEP_OLD)
SHAPE_OF = {wh: (s, z) for s, row in enumerate(gfx.SHAPES) for z, wh in enumerate(row)}
RECTS = sorted(SHAPE_OF, key=lambda wh: -wh[0] * wh[1])
_ORIG = {}  # cell file id -> the game's own NCER bytes (before install_cells)


def _cell_dir():
    return gfx.GFX / "out" / "vtr"


def install_cells(rom):
    """Put the re-laid-out NCER of every REPACK title (gfx/out/vtr/NNNN.ncer) into rom.files. build.py: call this
    (or just `import gfx_vtr`, which wraps gfx.apply to do it) before gfx.apply(rom)."""
    for ncgr in REPACK:
        p = _cell_dir() / f"{ncgr}.ncer"
        cid = gfx.cell_file(rom, ncgr)
        _ORIG.setdefault(cid, bytes(rom.files[cid]))
        if p.is_file():
            rom.files[cid] = p.read_bytes()


def _raw_cells(cf):
    """(cells, oam): per cell (num, attr, bounds tuple, [raw 6-byte OAM entries])."""
    count, bounds, start, shift = struct.unpack_from("<HHII", cf, 24)
    step = 16 if bounds else 8
    base = start + 24
    out = []
    for c in range(count):
        num, attr, first = struct.unpack_from("<HHI", cf, base + step * c)
        bb = struct.unpack_from("<hhhh", cf, base + step * c + 8) if bounds else None
        ents = [bytes(cf[base + step * count + first + 6 * k:base + step * count + first + 6 * k + 6]) for k in range(num)]
        out.append((num, attr, bb, ents))
    return out


def _build_ncer(orig, body_cells, ncgr_pal):
    """orig NCER bytes + {cell: [(x, y, w, h, tile)]} for the body cells -> new NCER bytes. Cell 0 is kept."""
    count, bounds, start, shift = struct.unpack_from("<HHII", orig, 24)
    assert bounds and shift == 0
    raw = _raw_cells(orig)
    proto = struct.unpack("<HHH", raw[1][3][0])
    table, oam = [], bytearray()
    for c in range(count):
        num, attr, bb, ents = raw[c]
        if c in body_cells:
            ents, xs, ys = [], [], []
            for x, y, w, h, tile in body_cells[c]:
                s, z = SHAPE_OF[(w, h)]
                a0 = (proto[0] & 0x3F00 & ~0xC000) | (y & 255) | (s << 14)
                a1 = (proto[1] & 0x3E00 & ~0xC000) | (x & 511) | (z << 14)
                a1 &= ~0x3000  # no flips
                a2 = (proto[2] & 0x0C00) | tile | (ncgr_pal[c] << 12)
                ents.append(struct.pack("<HHH", a0, a1, a2))
                xs += [x, x + 8 * w - 1]
                ys += [y, y + 8 * h - 1]
            bb = (max(xs), max(ys), min(xs), min(ys))
        table.append(struct.pack("<HHI", len(ents), attr, len(oam)) + struct.pack("<hhhh", *bb))
        for e in ents:
            oam += e
    oam += b"\0" * (-len(oam) % 4)
    sec_len = 32 + 16 * count + len(oam)
    kbec = bytearray(orig[16:48])
    struct.pack_into("<I", kbec, 4, sec_len)
    rest = orig[16 + struct.unpack_from("<I", orig, 20)[0]:]
    new = bytearray(orig[:16]) + kbec + b"".join(table) + oam + rest
    struct.pack_into("<I", new, 8, len(new))
    return bytes(new)


def _cover_pack(ink, stage, budget, waste):
    """Greedy OAM rectangles over the ink blocks of a (hb, wb) grid. Every ink block lands in exactly one
    rectangle; rectangles do not overlap and never take another stage's ink. Returns [(stage, by, bx, h, w)]
    or None when more than `budget` tiles are needed."""
    hb, wb = ink.shape
    taken = np.zeros(ink.shape, bool)
    rects, total = [], 0
    for s in sorted(set(stage[ink].tolist())):
        mine = ink & (stage == s)
        other = ink & (stage != s)
        while (mine & ~taken).any():
            best = None
            for w, h in RECTS:
                for by in range(hb - h + 1):
                    for bx in range(wb - w + 1):
                        reg = (slice(by, by + h), slice(bx, bx + w))
                        if taken[reg].any() or other[reg].any():
                            continue
                        n = int((mine[reg] & ~taken[reg]).sum())
                        if not n:
                            continue
                        sc = n - waste * (w * h - n)
                        if best is None or sc > best[0]:
                            best = (sc, by, bx, h, w)
            _, by, bx, h, w = best
            taken[by:by + h, bx:bx + w] = True
            rects.append((s, by, bx, h, w))
            total += h * w
            if total > budget:
                return None
    return rects


def _blocks(stored, firstcov):
    """stored (hu, wu) values + first-cover stage per pixel -> (ink, stage) block grids (8x8)."""
    hu, wu = stored.shape
    hb, wb = -(-hu // 8), -(-wu // 8)
    pad = np.zeros((hb * 8, wb * 8), stored.dtype)
    pad[:hu, :wu] = stored
    fc = np.full((hb * 8, wb * 8), 999, int)
    fc[:hu, :wu] = firstcov
    pk = pad.reshape(hb, 8, wb, 8)
    ink = (pk > 0).any(axis=(1, 3))
    st = np.where(pk > 0, fc.reshape(hb, 8, wb, 8), 999).min(axis=(1, 3))
    return ink, st, pad


def repack_title(rom, ncgr, title, out_dir):
    """Re-lay-out one title: new OAM rectangles (own tiles each) for the body cells. Returns a reason string on
    failure, else None (files written)."""
    cid = gfx.cell_file(rom, ncgr)
    orig = _ORIG.get(cid, bytes(rom.files[cid]))
    save = rom.files[cid]
    rom.files[cid] = orig
    try:
        count = gfx.cell_count(orig)
        cells = {c: gfx.blocks_obj(orig, c) for c in range(count)}
        rend = {c: gfx.render(rom, ncgr, f"c{c}") for c in range(count)}
        body = list(range(1, count))
        ux0 = min(cells[c][3][0] for c in body)
        uy0 = min(cells[c][3][1] for c in body)
        wu = max(cells[c][3][0] + cells[c][1] for c in body) - ux0
        hu = max(cells[c][3][1] + cells[c][2] for c in body) - uy0
        big = max(body, key=lambda c: int((rend[c][1] > 0).sum()))
        firstcov = np.full((hu, wu), 999, int)
        for c in body:
            m = np.zeros((hu, wu), bool)
            for x, y, *_ in cells[c][0]:
                sy, sx = cells[c][3][1] - uy0 + y, cells[c][3][0] - ux0 + x
                m[sy:sy + 8, sx:sx + 8] = True
            firstcov[m & (firstcov == 999)] = c
        # the title may use the whole bounding box of the animation; pixels the Japanese never covered join the
        # reveal stage of the nearest covered pixel
        cy, cx = np.nonzero(firstcov < 999)
        for sy in range(0, hu):
            ux = np.nonzero(firstcov[sy] == 999)[0]
            if len(ux):
                d = (cy[None, :] - sy) ** 2 + (cx[None, :] - ux[:, None]) ** 2
                firstcov[sy, ux] = firstcov[cy[d.argmin(axis=1)], cx[d.argmin(axis=1)]]
        uc = np.ones((hu, wu), bool)
        jp = np.zeros((hu, wu), bool)
        jp[cells[big][3][1] - uy0:cells[big][3][1] - uy0 + cells[big][2],
           cells[big][3][0] - ux0:cells[big][3][0] - ux0 + cells[big][1]] = rend[big][1] > 0
        t0 = {x[2] for x in cells[0][0]}
        pool = [i for i in range(len(gfx.tiles(rom.files[ncgr]))) if i not in t0]
        assert pool == list(range(pool[0], pool[-1] + 1))
        ink_i, outline = _colours(rom, ncgr, rend[big][1])
        palrow = ink_i // 16
        found = {}

        def ok(mask):
            stored = _stored(mask, ink_i, outline)
            ink, st, pad = _blocks(stored, firstcov)
            for waste in (0.5, 1.0, 2.0):
                r = _cover_pack(ink, st, len(pool), waste)
                if r is not None:
                    found["r"] = (r, stored, st, pad)
                    return True
            return False

        mask, size, viol = _layout2(title, np.rot90(uc, 1), np.rot90(jp, 1), ok)
        if mask is None:
            return f"no fit ({viol})"
        ok(mask)
        rects, stored, st, pad = found["r"]
        # tiles + cells
        nxt = pool[0]
        placed = []
        for s, by, bx, h, w in sorted(rects, key=lambda r: (r[0], r[1], r[2])):
            placed.append((s, bx * 8, by * 8, w, h, nxt))
            nxt += w * h
        first_stage = min(r[0] for r in placed)
        body_cells, images = {}, {}
        for c in body:
            use = [p for p in placed if (1 if p[0] == first_stage else p[0]) <= c]
            body_cells[c] = [(ux0 + px, uy0 + py, w, h, tile) for _, px, py, w, h, tile in use]
        # cell 0: the whole title in one tiny line, also re-laid out (its own tiles are layered in the original)
        _, w0, h0, (cx0, cy0) = cells[0]
        ink0, outline0 = _colours(rom, ncgr, rend[0][1])
        f = subtitle_font(ncgr)
        width = int(f.getlength(title)) + 2
        lines = [title]
        if width > h0 - 2 and w0 >= 14:  # two short lines of tiny text when the strip is two tiles wide
            toks = re.findall(r"[^ -]+[- ]?", title)
            opts = [[s.strip() for s in p] for p in _partitions2(toks, 2)] if len(toks) > 1 else []
            if opts:
                lines = min(opts, key=lambda p: max(f.getlength(s) for s in p))
        width = int(max(f.getlength(s) for s in lines)) + 2
        img = Image.new("L", (width, w0), 0)
        d = ImageDraw.Draw(img)
        d.fontmode = "1"
        capb = f.getbbox("A")  # tight cap-height rows, so two lines fit a 16 px strip
        top = (w0 - (capb[3] - capb[1]) * len(lines) - 2 * (len(lines) - 1)) // 2
        for k, s in enumerate(lines):
            d.text(((width - f.getlength(s)) / 2, top + k * (capb[3] - capb[1] + 2) - capb[1]), s, font=f, fill=255)
        if width > h0 - 2:
            img = img.resize((h0 - 2, w0), Image.NEAREST)
        t0s = sorted(t0)
        assert t0s == list(range(t0s[0], t0s[-1] + 1))
        rects0 = None
        for sc in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
            im2 = img.resize((max(1, int(img.size[0] * sc)), w0), Image.NEAREST) if sc < 1 else img
            m0 = _place_tiny(np.array(im2) > 127, np.ones((w0, h0), bool))
            if m0 is None:
                continue
            # A one-pixel white keyline keeps the subtitle legible over the
            # moving character and the speed lines of the same palette.
            stored0 = _stored(m0, ink0, outline0)
            ink, st0, pad0 = _blocks(stored0, np.zeros(stored0.shape, int))
            for waste in (0.5, 1.0, 2.0, 4.0):
                rects0 = _cover_pack(ink, st0, len(t0s), waste)
                if rects0:
                    break
            if rects0:
                break
        if not rects0:
            return "tiny line needs too many tiles"
        nxt, ents0 = t0s[0], []
        for _, by, bx, rh, rw in sorted(rects0, key=lambda r: (r[1], r[2])):
            ents0.append((cx0 + bx * 8, cy0 + by * 8, rw, rh, nxt))
            nxt += rw * rh
        body_cells[0] = ents0
        ax0, ay0 = min(e[0] for e in ents0), min(e[1] for e in ents0)
        a = np.zeros((max(e[1] + 8 * e[3] for e in ents0) - ay0, max(e[0] + 8 * e[2] for e in ents0) - ax0), np.uint16)
        for x, y, rw, rh, tile in ents0:
            a[y - ay0:y - ay0 + 8 * rh, x - ax0:x - ax0 + 8 * rw] = pad0[y - cy0:y - cy0 + 8 * rh, x - cx0:x - cx0 + 8 * rw]
        images[0] = a
        new = _build_ncer(orig, body_cells, {0: ink0 // 16, **{c: palrow for c in body}})
        for c in body:
            use = body_cells[c]
            x0, y0 = min(e[0] for e in use), min(e[1] for e in use)
            x1, y1 = max(e[0] + 8 * e[2] for e in use), max(e[1] + 8 * e[3] for e in use)
            a = np.zeros((y1 - y0, x1 - x0), np.uint16)
            for x, y, w, h, tile in use:
                py, px = y - uy0, x - ux0
                a[y - y0:y - y0 + 8 * h, x - x0:x - x0 + 8 * w] = pad[py:py + 8 * h, px:px + 8 * w]
            images[c] = a
        rom.files[cid] = new
        bad = [c for c, a in images.items()
               if gfx.imported(rom, ncgr, f"c{c}", a, gfx.tiles(rom.files[ncgr]))]
        if bad:
            rom.files[cid] = orig
            return f"tile conflicts in cells {bad[:4]}"
        for c, a in images.items():
            _save(out_dir, ncgr, c, a, rend[min(c, len(rend) - 1)][0])
        (out_dir / f"{ncgr}.ncer").write_bytes(new)
        return None
    except Exception:
        rom.files[cid] = save
        raise


def _place_tiny(m, cov):
    """Place the bool text mask m (rows = text, any blank margin) in reading-frame coverage cov so no ink falls
    outside the tiles; returns the full mask or None."""
    ys, xs = np.nonzero(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    best = None
    for scale in (1.0, 0.9, 0.8, 0.7):
        mm = m
        if scale < 1:
            im = Image.fromarray(m.astype(np.uint8) * 255).resize(
                (max(1, int(m.shape[1] * scale)), m.shape[0]), Image.NEAREST)
            mm = np.array(im) > 127
        th, tw = mm.shape
        H, W = cov.shape
        if th > H or tw > W:
            continue
        for dy in range(H - th + 1):
            for dx in range(W - tw + 1):
                if cov[dy:dy + th, dx:dx + tw][mm].all():
                    score = abs(dy + th / 2 - H / 2) + abs(dx + tw / 2 - W / 2) * 0.3
                    if best is None or score < best[0]:
                        best = (score, dy, dx, mm)
        if best is not None:
            break
    if best is None:
        return None
    out = np.zeros(cov.shape, bool)
    _, dy, dx, mm = best
    out[dy:dy + mm.shape[0], dx:dx + mm.shape[1]] = mm
    return out


def _partitions2(words, m):
    if m == 1:
        yield ["".join(words)]
        return
    for i in range(1, len(words) - m + 2):
        for rest in _partitions2(words[i:], m - 1):
            yield ["".join(words[:i])] + rest


def _layout2(title, uc, jp, ok):
    """_layout, but a candidate is only accepted when ok(mask) (the tile budget) holds."""
    rows = np.where(jp.any(axis=1))[0]
    r0, e = int(rows.min()), int(rows.max() - rows.min() + 1)
    n = max(1, round(e / 38))
    words = re.findall(r"[^ -]+[- ]?", title)  # break points: after a space or a hyphen
    cols = np.where(jp.any(axis=0))[0]
    cc = (cols.min() + cols.max()) / 2
    best = None
    for m in range(1, min(n + 1, len(words)) + 1):
        for lines in ([s.strip() for s in p] for p in _partitions2(words, m)):
            for size in range(40, 8, -1):
                placed, total, fit = [], 0, True
                for k, t in enumerate(lines):
                    ink = _line_mask(t, size)
                    lo = r0 - 3 + k * e // m
                    hi = r0 + 3 + (k + 1) * e // m
                    r = _fit(ink, uc, lo, hi, cc)
                    if r is None:
                        fit = False
                        break
                    placed.append((ink, r))
                    total += r[0]
                if not fit:
                    continue
                npx = sum(int(_ring(np.pad(p[0], 2)).sum()) for p in placed)
                if total > 0.02 * npx:
                    continue
                score = size * (1.0 if m == n else 0.85)
                if best is not None and score <= best[0]:
                    break
                mask = np.zeros(uc.shape, bool)
                for ink, (_, y, x) in placed:
                    mask[y:y + ink.shape[0], x:x + ink.shape[1]] = ink
                if ok(mask):
                    best = (score, mask, size, total)
                    break
    if best is None:
        return None, 0, -1
    return best[1], best[2], best[3]


def draw_titles(rom, out_dir):
    done, dropped = 0, []
    for ncgr, title in TITLES.items():
        if ncgr in REPACK:
            continue
        cellf = rom.files[gfx.cell_file(rom, ncgr)]
        count = gfx.cell_count(cellf)
        cells = {c: gfx.blocks_obj(cellf, c) for c in range(count)}
        rend = {c: gfx.render(rom, ncgr, f"c{c}") for c in range(count)}
        body = list(range(1, count))
        ux0 = min(cells[c][3][0] for c in body)
        uy0 = min(cells[c][3][1] for c in body)
        wu = max(cells[c][3][0] + cells[c][1] for c in body) - ux0
        hu = max(cells[c][3][1] + cells[c][2] for c in body) - uy0
        big = max(body, key=lambda c: int((rend[c][1] > 0).sum()))
        uc = np.zeros((hu, wu), bool)
        where = {}  # tile -> every place it is shown (union frame): a tile shown twice cannot take new art
        for c in body:
            for x, y, tile, *_ in cells[c][0]:
                sy, sx = cells[c][3][1] - uy0 + y, cells[c][3][0] - ux0 + x
                uc[sy:sy + 8, sx:sx + 8] = True
                where.setdefault(tile, set()).add((sy, sx))
        for places in where.values():
            if len(places) > 1:  # blanked in every cell, and the English keeps clear of it
                for sy, sx in places:
                    uc[sy:sy + 8, sx:sx + 8] = False
        shown = uc.copy()
        jp = np.zeros((hu, wu), bool)
        jp[cells[big][3][1] - uy0:cells[big][3][1] - uy0 + cells[big][2],
           cells[big][3][0] - ux0:cells[big][3][0] - ux0 + cells[big][1]] = rend[big][1] > 0
        mask, size, viol = _layout(title, np.rot90(uc, 1), np.rot90(jp, 1))
        if mask is None:
            dropped.append((ncgr, f"no fit ({viol})"))
            continue
        ink, outline = _colours(rom, ncgr, rend[big][1])
        stored = _stored(mask, ink, outline)  # (hu, wu)
        stored[~uc] = 0
        images = {}
        for c in body:
            _, w, h, (ox, oy) = cells[c]
            a = np.zeros((h, w), np.uint16)
            for x, y, *_ in cells[c][0]:
                sx, sy = ox - ux0 + x, oy - uy0 + y
                a[y:y + 8, x:x + 8] = stored[sy:sy + 8, sx:sx + 8]
            images[c] = a
        # cell 0: the whole title in one tiny line
        _, w, h, _ = cells[0]
        ink0, outline0 = _colours(rom, ncgr, rend[0][1])
        f = subtitle_font(ncgr)
        width = int(f.getlength(title)) + 2
        img = Image.new("L", (width, w), 0)
        d = ImageDraw.Draw(img)
        d.fontmode = "1"
        d.text((1, (w - f.getbbox("Ag")[3]) // 2), title, font=f, fill=255)
        m0 = _place_tiny(np.array(img) > 127, np.ones((w, h), bool))
        images[0] = _stored(m0, ink0, outline0)
        bad = [c for c, a in images.items()
               if gfx.imported(rom, ncgr, f"c{c}", a, gfx.tiles(rom.files[ncgr]))]
        if bad:
            dropped.append((ncgr, f"tile conflicts in cells {bad[:4]}"))
            continue
        for c, a in images.items():
            _save(out_dir, ncgr, c, a, rend[c][0])
            done += 1
    for ncgr, why in dropped:
        print(f"vtr title {ncgr} {TITLES[ncgr]!r} left Japanese: {why}")
        for f in out_dir.glob(f"{ncgr}_c*.*"):
            f.unlink()
    return done


def _save(out_dir, ncgr, c, a, img):
    out = Image.fromarray((a % 256).astype(np.uint8), "P")
    out.putpalette(img.getpalette())
    out.save(out_dir / f"{ncgr}_c{c}.png")
    np.save(out_dir / f"{ncgr}_c{c}.npy", a.astype(np.uint16))


_draw, _render = gfx.draw, gfx.render


def skip_plate(rom, ncgr, part):
    """Rebuild both button states. The JP strokes extend into the base."""
    img, a, extra = _render(rom, ncgr, part)
    if ncgr == 1437 and part in ("c0", "c1"):
        plate = np.rot90(a)
        plate.fill(0)
        top, bottom = (5, 22) if part == "c0" else (7, 21)
        for r in range(top, bottom + 1):
            edge = min(r - top, bottom - r)
            left = 4 + max(0, 5 - edge)
            plate[r, left:49-left] = 252
            if edge:
                colour = 253 if r == bottom - 1 else 245 if r > top + 2 else 244
                plate[r, left+1:48-left] = colour
    return img, a, extra


_draw_rows = gfx.draw_rows


def draw_rows(rom, ncgr, part, rows):
    """The normal Skip button (1437 c0) has the Japanese lettering's 2 px olive drop shadow (the pressed state c1
    has none): put one under every English letter, on the plate's face only."""
    img, a = _draw_rows(rom, ncgr, part, rows)
    if ncgr == 1437 and part == "c0":
        plate = skip_plate(rom, ncgr, part)[1]
        out = a.copy()
        letters = (a != plate) & (a != 0)
        for y, x in zip(*np.nonzero(letters)):
            for d in (1, 2):
                if x - d >= 0 and out[y, x - d] == plate[y, x - d] and plate[y, x - d] in (244, 245):
                    out[y, x - d] = 253
        img = Image.fromarray((out % 256).astype(np.uint8), "P")
        img.putpalette(a_palette(rom, ncgr, part))
        a = out
    return img, a


def a_palette(rom, ncgr, part):
    return _render(rom, ncgr, part)[0].getpalette()


gfx.draw_rows = draw_rows


def draw(group, rom=None, only=None):
    rom = rom or gfx.rom_files()
    gfx.render = skip_plate
    try:
        _draw(group, rom, only)
    finally:
        gfx.render = _render
    if group == "vtr" and not only:
        out_dir = gfx.GFX / "out" / group
        print(f"vtr titles: {draw_titles(rom, out_dir)} cells")
        install_cells(rom)
        for ncgr in REPACK:
            for f in list(out_dir.glob(f"{ncgr}_c*.*")) + list(out_dir.glob(f"{ncgr}.ncer")):
                f.unlink()
            why = repack_title(rom, ncgr, TITLES[ncgr], out_dir)
            if why:
                print(f"vtr title {ncgr} {TITLES[ncgr]!r} left Japanese: {why}")
            else:
                print(f"vtr title {ncgr} {TITLES[ncgr]!r} repacked")


gfx.draw = draw

_rom_files, _apply = gfx.rom_files, gfx.apply


def rom_files():
    rom = _rom_files()
    install_cells(rom)
    return rom


def apply(rom):
    install_cells(rom)
    return _apply(rom)


gfx.rom_files, gfx.apply = rom_files, apply

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
