"""Graphics text for YHQJ: export art with its real palette, draw English, import it back.

    python -X utf8 tools/gfx.py export NCGR_ID [--screen NSCR_ID | --cell N] [--out work/gfx/jp]
        Indexed PNG of one BG screen or one OBJ cell in the game's palette, plus a .json map of which tile
        (and flip, palette) every 8x8 block came from. --cell all exports every cell.
    python -X utf8 tools/gfx.py draw GROUP
        gfx/GROUP.tsv rows -> gfx/out/GROUP/<ncgr>_<part>.png: export the original, clear each rect, draw the text.
    python -X utf8 tools/gfx.py draw GROUP --only 1313,246_c36   just those images (the rest stay as drawn)
    python -X utf8 tools/gfx.py check GROUP     every drawn image re-imports cleanly with every other drawn image
                                                of its bank (all groups); it does not redraw
    python -X utf8 tools/gfx.py fonts           list fonts under fonts/

gfx/GROUP.tsv columns (tab-separated, header line first):
    ncgr  part  rect  text  font  size  ink  outline  fill  align  xscale  rot  [leading]
  ncgr   NCGR file id; part: NSCR id ("s1360") or OBJ cell number ("c3")
  rect   x,y,w,h in the exported image; cleared to `fill` (palette index, or "auto": the rect's border colour)
  text   English; "\\n" (backslash n) starts a new line inside the rect
  font   file under fonts/ (TTF/OTF); size in px; ink/outline palette indices (outline "-" for none)
  align  l, c or r; xscale horizontal squeeze (1 = none); rot 90 for this game's sideways art (0 = upright)
  Use "fill" = a palette index of the plate colour; "auto" picks the rect's commonest border colour.
Rows for the same image accumulate. The build (tools/gfx.py apply via build.py) imports every PNG in gfx/out/.
"""
import argparse
import csv
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "fonts"
GFX = ROOT / "gfx"
PALETTES = {}  # ncgr id -> NCLR path where the stem rule picks the wrong one (verify the colours in-game)
# OBJ NCGRs whose tiles are stale: the game draws the screen in 3D from the linear NCBR twin, laid out by the
# NCER (object at base*64, rows of w*8 pixels). rom_files() rebuilds these NCGRs' tiles from the NCBR, so every
# tool draws on the art the game shows and linear_twin() writes it back exactly. 1063/1062 is the town map
# (verified in-game 2026-12-15: blanking 1063 changes nothing; blanking 1062 empties the map; the NCGR still has
# older label art and 決定 where the NCBR has the MESSAGE box, OK and Next Day buttons).
ADOPT_TWINS = {1063}
SHAPES = (((1, 1), (2, 2), (4, 4), (8, 8)), ((2, 1), (4, 1), (4, 2), (8, 4)), ((1, 2), (1, 4), (2, 4), (4, 8)))


def rom_files():
    import ndspy.rom
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "rom/hayate.nds"))
    resize_cells(rom)
    return rom


def adopt_twins(rom):
    """ADOPT_TWINS: rebuild each NCGR's tiles from its NCBR twin, object by object through the NCER (the NCGR grows
    when the NCBR's objects reach past its end). Raises if two objects disagree about a tile."""
    for ncgr in sorted(ADOPT_TWINS):
        name = rom.filenames.filenameOf(ncgr)
        twin = rom.filenames.idOf(name.rsplit(".", 1)[0] + ".NCBR")
        f, g, c = rom.files[ncgr], rom.files[twin], rom.files[cell_file(rom, ncgr)]
        if deep(f):
            raise SystemExit(f"adopt_twins: {ncgr} is 8 bpp, only 4 bpp twins are handled")
        raw = np.frombuffer(bytes(g), np.uint8, count=int.from_bytes(g[40:44], "little"), offset=48)
        lin = np.stack((raw & 15, raw >> 4), 1).reshape(-1)
        t = tiles(f)
        count, bounds, start, shift = struct.unpack_from("<HHII", c, 24)
        step = 16 if bounds else 8
        start += 24
        got = {}
        for n in range(count):
            num, _, first = struct.unpack_from("<HHI", c, start + step*n)
            for k in range(num):
                a, b, cc = struct.unpack_from("<HHH", c, start + step*count + first + 6*k)
                w, h = SHAPES[a >> 14][b >> 14]
                base = (cc & 1023) << shift
                if (base + w*h) * 64 > len(lin):
                    continue
                seg = lin[base*64:(base + w*h)*64].reshape(h, 8, w, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)
                for j in range(w*h):
                    if base + j in got and not (got[base + j] == seg[j]).all():
                        raise SystemExit(f"adopt_twins: {twin} gives tile {base + j} of {ncgr} two contents")
                    got[base + j] = seg[j]
        if got and max(got) >= len(t):
            t = np.concatenate([t, np.zeros((max(got) + 1 - len(t), 8, 8), t.dtype)])
        for tile, px in got.items():
            t[tile] = px
        rom.files[ncgr] = bytes(put_tiles(f, t))


def resize_cells(rom):
    """gfx/cells.tsv `ncgr<TAB>cell<TAB>like<TAB>reason`: OBJ cell `cell` takes the OAM geometry and size attribute
    of cell `like` of the same NCER (e.g. a longer label slot), over blank tiles appended to the NCGR, keeping
    its own palette row. Draw the cell afterwards as usual; gfx.rom_files() and apply() run this first."""
    path = GFX / "cells.tsv"
    if getattr(rom, "_cells_resized", False):
        return
    rom._cells_resized = True
    adopt_twins(rom)
    if not path.is_file():
        return
    for line in path.read_text("utf8").splitlines():
        c = line.split("\t")
        if line.startswith("#") or len(c) < 3 or not c[0].strip().isdigit():
            continue
        ncgr, n, like = int(c[0]), int(c[1]), int(c[2])
        cid = cell_file(rom, ncgr)
        cf = bytearray(rom.files[cid])
        count, bounds, start, shift = struct.unpack_from("<HHII", cf, 24)
        step = 16 if bounds else 8
        table = start + 24
        oam = table + step * count
        num, attr, first = struct.unpack_from("<HHI", cf, table + step * like)
        pal = struct.unpack_from("<H", cf, oam + struct.unpack_from("<I", cf, table + step * n + 4)[0] + 4)[0] >> 12
        t = tiles(rom.files[ncgr])
        base = len(t) + (-len(t)) % (1 << shift)
        ents = b""
        for k in range(num):
            a, b, cc = struct.unpack_from("<HHH", cf, oam + first + 6 * k)
            w, h = SHAPES[a >> 14][b >> 14]
            if (base >> shift) > 1023:
                raise SystemExit(f"cells.tsv: {ncgr} c{n}: no OAM tile names left")
            ents += struct.pack("<HHH", a, b, (cc & 0x0C00) | (base >> shift) | (pal << 12))
            base += w * h
        t = np.concatenate([t, np.zeros((base - len(t), 8, 8), t.dtype)])
        end = 16 + struct.unpack_from("<I", cf, 20)[0]  # end of the KBEC section: the new entries go here
        new = bytearray(cf[:end]) + ents + bytes(-len(ents) % 4) + cf[end:]
        grow = len(new) - len(cf)
        struct.pack_into("<HHI", new, table + step * n, num, attr, end - oam)
        if bounds:
            new[table + step * n + 8:table + step * n + 16] = cf[table + step * like + 8:table + step * like + 16]
        struct.pack_into("<I", new, 20, struct.unpack_from("<I", cf, 20)[0] + grow)
        struct.pack_into("<I", new, 8, len(new))
        rom.files[cid] = bytes(new)
        rom.files[ncgr] = bytes(put_tiles(rom.files[ncgr], t))


def deep(f):
    return f[28] == 4  # 8 bpp


def tiles(f):
    raw = np.frombuffer(bytes(f), np.uint8, count=int.from_bytes(f[40:44], "little"), offset=48)
    if not deep(f):
        raw = np.stack((raw & 15, raw >> 4), axis=1).reshape(-1)
    return raw.reshape(-1, 8, 8).copy()


def put_tiles(f, t):
    data = t.reshape(-1).astype(np.uint8)
    if not deep(f):
        data = (data[0::2] & 15) | ((data[1::2] & 15) << 4)
    out = bytearray(f)
    old = int.from_bytes(f[40:44], "little")
    if len(data) > old:  # tiles appended (import_obj_bank): grow the CHAR section and the file header sizes
        grow = len(data) - old
        out[48+old:48+old] = bytes(grow)
        for at in (40, 20, 8):
            struct.pack_into("<I", out, at, struct.unpack_from("<I", out, at)[0] + grow)
    out[48:48+len(data)] = data.tobytes()
    return out


def palette(rom, ncgr):
    """RGB rows of 16 (4 bpp) or one row of 256, from the NCLR with the same stem."""
    import re
    name = rom.filenames.filenameOf(ncgr)
    stem = name.rsplit(".", 1)[0]
    loose = re.sub(r"(bg|obj)\d+", r"\1", stem)  # charasel_bg2_s -> charasel_bg_s
    cands = [stem, loose, re.sub(r"_([ms])\d+$", r"_\1", stem), re.sub(r"_([ms])\d+$", r"_\1", loose),
             stem.replace("_obj", "_bg")]
    if ncgr in PALETTES:
        cands.insert(0, PALETTES[ncgr].rsplit(".", 1)[0])
    for cand in (c + ".NCLR" for c in cands):
        i = rom.filenames.idOf(cand)
        if i is not None:
            p = rom.files[i]
            size, off = struct.unpack_from("<II", p, 0x20)
            cols = np.frombuffer(bytes(p), "<u2", count=size // 2, offset=0x18 + off)
            rgb = np.stack([(cols & 31), (cols >> 5) & 31, (cols >> 10) & 31], 1) * 255 // 31
            return rgb.astype(np.uint8), cand
    raise SystemExit(f"no palette for {name}")


def blocks_bg(screen):
    """[(x, y, tile, hflip, vflip, pal)] for each 8x8 cell of an NSCR."""
    w, h = struct.unpack_from("<HH", screen, 24)
    e = np.frombuffer(bytes(screen), "<u2", offset=36, count=w*h//64)
    out = []
    for k, v in enumerate(e.tolist()):
        out.append(((k % (w//8))*8, (k // (w//8))*8, v & 1023, bool(v & 1024), bool(v & 2048), v >> 12))
    return out, w, h


def obj_tile(attr0, attr2, shift):
    """First NCGR tile of an OAM entry. The tile name counts 32-byte units (times the 1D boundary), so an 8 bpp
    entry (attr0 bit 13), whose tiles are 64 bytes, starts at half that (the rental video titles 1280-1285)."""
    unit = (attr2 & 1023) << shift
    return unit >> 1 if attr0 & 0x2000 else unit


def obj_name(deep8, tile, shift):
    """The OAM tile name (10 bits) that makes an entry start at NCGR tile `tile`: obj_tile's inverse."""
    return ((tile << 1) if deep8 else tile) >> shift


def blocks_obj(cell, n):
    count, bounds, start, shift = struct.unpack_from("<HHII", cell, 24)
    step = 16 if bounds else 8
    start += 24
    num, _, first = struct.unpack_from("<HHI", cell, start + step*n)
    parts = []
    for k in range(num):
        a, b, c = struct.unpack_from("<HHH", cell, start + step*count + first + 6*k)
        w, h = SHAPES[a >> 14][b >> 14]
        y = (a & 255) - 256 if a & 128 else a & 255
        x = (b & 511) - 512 if b & 256 else b & 511
        hf, vf = (bool(b & 4096), bool(b & 8192)) if not a & 256 else (False, False)
        base = obj_tile(a, c, shift)
        for ty in range(h):
            for tx in range(w):
                sx = (w-1-tx) if hf else tx
                sy = (h-1-ty) if vf else ty
                parts.append((x + 8*sx, y + 8*sy, base + ty*w + tx, hf, vf, c >> 12, k))
    xs = [p[0] for p in parts]
    ys = [p[1] for p in parts]
    x0, y0 = min(xs), min(ys)
    # Later OAM entries draw under earlier ones: keep the order so the PNG shows what the game shows.
    out = [(x - x0, y - y0, t, hf, vf, pal) for x, y, t, hf, vf, pal, _ in reversed(parts)]
    return out, max(xs) - x0 + 8, max(ys) - y0 + 8, (x0, y0)


def cell_count(cell):
    return struct.unpack_from("<H", cell, 24)[0]


def cell_file(rom, ncgr):
    stem = rom.filenames.filenameOf(ncgr).rsplit("/", 1)[-1].rsplit(".", 1)[0]
    i = rom.filenames.idOf("Cell/" + stem + ".NCER")
    fallback = {986: 1705, 997: 1707, 1357: 1803}
    return i if i is not None else fallback.get(ncgr)


def layout(rom, ncgr, part):
    """(blocks, w, h): every 8x8 block of the image and the tile it shows. Part "raw": the NCGR's own tile grid
    in file order (for tiles no screen places, e.g. strips a program draws)."""
    if part == "raw":
        f = rom.files[ncgr]
        th, tw = struct.unpack_from("<HH", f, 24)
        return [((k % tw) * 8, (k // tw) * 8, k, False, False, 0) for k in range(tw * th)], tw * 8, th * 8
    if part.startswith("s"):
        b, w, h = blocks_bg(rom.files[int(part[1:])])
        return b, w, h
    b, w, h, _ = blocks_obj(rom.files[cell_file(rom, ncgr)], int(part[1:]))
    return b, w, h


def render(rom, ncgr, part):
    f = rom.files[ncgr]
    t = tiles(f)
    try:
        rgb, _ = palette(rom, ncgr)
    except SystemExit:  # no NCLR found: grey ramp (the index values, which the import uses, are still right)
        rgb = np.repeat(np.arange(256, dtype=np.uint8)[:, None], 3, 1)
    blocks, w, h = layout(rom, ncgr, part)
    shallow = not deep(f)
    idx = np.zeros((h, w), np.uint16)  # palette row * 16 + index (4 bpp) or index (8 bpp)
    for x, y, tile, hf, vf, pal in blocks:
        if tile >= len(t):
            continue
        px = t[tile]
        px = px[:, ::-1] if hf else px
        px = px[::-1] if vf else px
        val = px.astype(np.uint16) + (pal * 16 if shallow else 0)
        if part.startswith("c"):
            region = idx[y:y+8, x:x+8]
            region[px != 0] = val[px != 0]
        else:
            idx[y:y+8, x:x+8] = val
    flat = rgb.reshape(-1, 3)
    img = Image.fromarray(idx.astype(np.uint8) if len(flat) <= 256 else (idx % 256).astype(np.uint8), "P")
    pal = flat[:256].reshape(-1).tolist()
    img.putpalette(pal + [0] * (768 - len(pal)))
    return img, idx, blocks


def export(rom, ncgr, part, out):
    out.mkdir(parents=True, exist_ok=True)
    img, _, blocks = render(rom, ncgr, part)
    path = out / f"{ncgr}_{part}.png"
    img.save(path)
    return path


def font(name, size):
    path = FONTS / name
    if not path.is_file():
        raise SystemExit(f"font {name} is not under fonts/ (see docs/fonts.md)")
    return ImageFont.truetype(str(path), int(size))


def text_mask(r):
    """Boolean ink mask of the row's text block: lines centred on each other, squeezed by xscale, then
    turned by rot (90 = clockwise: this game's art is stored sideways, read with the DS held as a book)."""
    f = font(r["font"], r["size"])
    lines = r["text"].replace("\\n", "\n").split("\n")
    lh = max(f.getbbox("Ag")[3], 1) + int(r.get("leading") or 0)
    # Pad by an even amount well past any glyph overhang (the old +8 clipped the last glyph of long lines);
    # the mask is cropped to its ink below, and an even pad keeps the sub-pixel x of every line unchanged.
    width = int(max(f.getlength(line) for line in lines)) + 8 + 2 * int(float(r["size"]))
    mask = Image.new("L", (width, lh * len(lines) + 8), 0)
    d = ImageDraw.Draw(mask)
    d.fontmode = "1"
    for k, line in enumerate(lines):
        d.text(((width - f.getlength(line)) / 2, 2 + k * lh), line, font=f, fill=255)
    m = np.array(mask) > 127
    xscale = float(r.get("xscale") or 1)
    if xscale != 1:
        m = np.array(Image.fromarray(m.astype(np.uint8)*255).resize(
            (max(1, round(m.shape[1]*xscale)), m.shape[0]), Image.NEAREST)) > 127
    ys, xs = m.nonzero()
    if not len(xs):
        return None
    m = m[ys.min():ys.max()+1, xs.min():xs.max()+1]
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


def draw_rows(rom, ncgr, part, rows):
    img, idx, _ = render(rom, ncgr, part)
    a = idx.copy()
    for r in rows:
        if r.get("base") == "under":
            # The cell without its own lettering: only OAM tiles that other cells share (the plate).
            share = users(rom, ncgr)
            f = rom.files[ncgr]
            t = tiles(f)
            a[:] = 0
            for x, y, tile, hf, vf, pal in layout(rom, ncgr, part)[0]:
                if tile < len(t) and len(share.get(tile, ())) > 1:
                    px = t[tile][:, ::-1] if hf else t[tile]
                    px = px[::-1] if vf else px
                    val = px.astype(np.uint16) + (pal * 16 if not deep(f) else 0)
                    a[y:y+8, x:x+8][px != 0] = val[px != 0]
        elif (r.get("base") or "").startswith("oam:"):
            # Only these OAM entries of the cell (0 = topmost; "4-7", "4-" to the last), e.g. the plate under
            # separate lettering entries.
            f = rom.files[ncgr]
            ents = obj_entries(rom.files[cell_file(rom, ncgr)], int(part[1:]))[0]
            keep = set()
            for k in r["base"][4:].split(","):
                lo, _, hi = k.partition("-")
                keep |= set(range(int(lo), (int(hi) if hi else len(ents) - 1) + 1)) if "-" in k else {int(k)}
            a[:] = compose_obj(tiles(f), [e for k, e in enumerate(ents) if k in keep], a.shape, not deep(f))
        elif r.get("base") not in (None, "", "-"):
            # Start from another part of the same NCGR (a blank plate), recoloured to palette row `row`.
            src, row = r["base"].split(":")
            b = render(rom, ncgr, src)[1]
            dx = dy = 0
            if part.startswith("c"):  # align the two cells by their OAM origin
                cell = rom.files[cell_file(rom, ncgr)]
                (sx, sy), (tx, ty) = blocks_obj(cell, int(src[1:]))[3], blocks_obj(cell, int(part[1:]))[3]
                dx, dy = sx - tx, sy - ty
            a[:] = 0
            for yy, xx in zip(*np.nonzero(b)):
                if 0 <= yy + dy < a.shape[0] and 0 <= xx + dx < a.shape[1]:
                    a[yy + dy, xx + dx] = b[yy, xx] % 16 + 16 * int(row)
        x, y, w, h = map(int, r["rect"].split(","))
        if r["fill"].startswith("row:") and part.startswith("c"):
            # Index N of the palette row of the OAM entry on top at each pixel (a plate that spans entries in
            # different rows, e.g. white 1 in row 0 beside white 113 in row 7).
            f = rom.files[ncgr]
            rows_top = np.zeros(a.shape, np.int32)
            for e in reversed(obj_entries(rom.files[cell_file(rom, ncgr)], int(part[1:]))[0]):
                for _, ex, ey in obj_tiles_of(e):
                    rows_top[ey:ey+8, ex:ex+8] = e[7]
            k = int(r["fill"][4:])
            a[y:y+h, x:x+w] = (rows_top[y:y+h, x:x+w] * 16 + k) if not deep(f) else k
        elif r["fill"] == "auto":
            border = np.concatenate([a[y, x:x+w], a[y+h-1, x:x+w], a[y:y+h, x], a[y:y+h, x+w-1]])
            a[y:y+h, x:x+w] = int(np.bincount(border).argmax())
        elif r["fill"] not in ("-", ""):
            a[y:y+h, x:x+w] = int(r["fill"])
        m = text_mask(r)
        if m is None:
            continue
        gh, gw = m.shape
        align = r.get("align") or "c"
        ox = {"l": x + 1, "c": x + (w - gw) // 2, "r": x + w - gw - 1}.get(align, x + (w - gw) // 2)
        oy = y + (h - gh) // 2
        for key, radius in (("outline2", 2), ("outline", 1)):  # outer ring first, then the inner one
            if r.get(key) not in (None, "", "-"):
                o = int(r[key])
                for dy in range(-radius, radius + 1):
                    for dx in range(-radius, radius + 1):
                        if abs(dx) + abs(dy) > radius + (radius > 1):
                            continue
                        sub = a[oy+dy:oy+dy+gh, ox+dx:ox+dx+gw]
                        sub[m[:sub.shape[0], :sub.shape[1]]] = o
        sub = a[oy:oy+gh, ox:ox+gw]
        sub[m[:sub.shape[0], :sub.shape[1]]] = int(r["ink"])
    if part.startswith("c"):  # pixels outside every OAM object never show: drop them, so the PNG is the game's
        covered = np.zeros(a.shape, bool)
        for x, y, *_ in layout(rom, ncgr, part)[0]:
            covered[y:y+8, x:x+8] = True
        a[~covered] = 0
    out = Image.fromarray((a % 256).astype(np.uint8), "P")
    out.putpalette(img.getpalette())
    return out, a


def read_group(group):
    path = GFX / f"{group}.tsv"
    with open(path, encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    images = {}
    for r in rows:
        images.setdefault((int(r["ncgr"]), r["part"]), []).append(r)
    return images


def draw(group, rom=None, only=None):
    """only: names like "1313" or "1313_c4": draw just those images (older outputs of a group may not redraw
    byte-identically after tool changes, so leave the rest alone)."""
    rom = rom or rom_files()
    out = GFX / "out" / group
    out.mkdir(parents=True, exist_ok=True)
    for (ncgr, part), rows in read_group(group).items():
        if only and str(ncgr) not in only and f"{ncgr}_{part}" not in only:
            continue
        img, a = draw_rows(rom, ncgr, part, rows)
        img.save(out / f"{ncgr}_{part}.png")
        np.save(out / f"{ncgr}_{part}.npy", a.astype(np.uint16))
    print(f"{group}: {len(read_group(group))} images in {out}")


def users(rom, ncgr):
    """tile -> set of parts (cells, or screens from work/survey/index.tsv) that show it."""
    out = {}
    cell = cell_file(rom, ncgr)
    parts = []
    if cell is not None and rom.files[ncgr][24] == 255:
        parts = [f"c{n}" for n in range(cell_count(rom.files[cell]))]
    else:
        index = ROOT / "work/survey/index.tsv"
        if index.is_file():
            for line in index.read_text("utf8").splitlines()[1:]:
                c = line.split("\t")
                if c[0] == str(ncgr) and c[2].isdigit():
                    parts.append("s" + c[2])
    for p in dict.fromkeys(parts):
        try:
            for b in layout(rom, ncgr, p)[0]:
                out.setdefault(b[2], set()).add(p)
        except Exception:
            continue
    return out


def imported_obj(rom, ncgr, part, a, t):
    """Layered OBJ import: each pixel goes to the topmost OAM tile over it; 0 (transparent) where the layers
    below already show the wanted colour. Returns conflicts."""
    f = rom.files[ncgr]
    shallow = not deep(f)
    blocks, w, h = layout(rom, ncgr, part)
    orig = tiles(f)
    canvas = np.zeros((h, w), np.uint16)
    under, top = [], np.full((h, w), -1)
    for i, (x, y, tile, hf, vf, pal) in enumerate(blocks):  # bottom to top
        under.append(canvas[y:y+8, x:x+8].copy())
        top[y:y+8, x:x+8] = i
        if tile < len(orig):
            px = orig[tile][:, ::-1] if hf else orig[tile]
            px = px[::-1] if vf else px
            val = px.astype(np.uint16) + (pal * 16 if shallow else 0)
            canvas[y:y+8, x:x+8][px != 0] = val[px != 0]
    new_tiles, conflicts = {}, []
    for i, (x, y, tile, hf, vf, pal) in enumerate(blocks):
        if tile >= len(orig):
            continue
        mine = top[y:y+8, x:x+8] == i
        want = a[y:y+8, x:x+8]
        px = orig[tile][:, ::-1] if hf else orig[tile].copy()
        px = px[::-1] if vf else px
        px = px.copy()
        cur = np.where(px != 0, px.astype(np.uint16) + (pal * 16 if shallow else 0), under[i])
        change = mine & (want != cur)
        if not change.any():
            continue
        if shallow and ((want // 16 != pal) & (want != under[i]) & change & (want != 0)).any():
            conflicts.append((tile, x, y, "colour outside this tile's palette row"))
            continue
        px[change & (want == under[i])] = 0
        sel = change & (want != under[i])
        px[sel] = (want[sel] % 16 if shallow else want[sel] % 256)
        px = px[::-1] if vf else px
        px = px[:, ::-1] if hf else px
        if tile in new_tiles and not (new_tiles[tile] == px).all():
            conflicts.append((tile, x, y, "tile reused with different content"))
            continue
        new_tiles[tile] = px
    for tile, px in new_tiles.items():
        t[tile] = px
    return conflicts, set(new_tiles)


def obj_entries(cell, n):
    """OAM entries of cell n, topmost first: [(file offset of attr2, x, y, w, h, hf, vf, pal, base tile, 8 bpp)],
    x/y relative to the cell's top-left (as blocks_obj and render place them)."""
    count, bounds, start, shift = struct.unpack_from("<HHII", cell, 24)
    step = 16 if bounds else 8
    start += 24
    num, _, first = struct.unpack_from("<HHI", cell, start + step*n)
    out = []
    for k in range(num):
        off = start + step*count + first + 6*k
        a, b, c = struct.unpack_from("<HHH", cell, off)
        w, h = SHAPES[a >> 14][b >> 14]
        y = (a & 255) - 256 if a & 128 else a & 255
        x = (b & 511) - 512 if b & 256 else b & 511
        hf, vf = (bool(b & 4096), bool(b & 8192)) if not a & 256 else (False, False)
        out.append([off + 4, x, y, w, h, hf, vf, c >> 12, obj_tile(a, c, shift), bool(a & 0x2000)])
    if out:
        x0, y0 = min(e[1] for e in out), min(e[2] for e in out)
        for e in out:
            e[1] -= x0
            e[2] -= y0
    return [tuple(e) for e in out], shift


def obj_tiles_of(e):
    """[(tile, x, y)] for one OAM entry: each 8x8 block's tile and where its top-left lands in the cell."""
    _, x, y, w, h, hf, vf, _, base = e[:9]
    out = []
    for ty in range(h):
        for tx in range(w):
            sx = (w-1-tx) if hf else tx
            sy = (h-1-ty) if vf else ty
            out.append((base + ty*w + tx, x + 8*sx, y + 8*sy))
    return out


def oriented(px, hf, vf):
    px = px[:, ::-1] if hf else px
    return px[::-1] if vf else px


def compose_obj(t, entries, shape, shallow):
    """The cell image (palette row * 16 + index, or the index at 8 bpp) from tiles t and its OAM entries."""
    idx = np.zeros(shape, np.uint16)
    for e in reversed(entries):  # later entries draw under earlier ones
        for tile, x, y in obj_tiles_of(e):
            if tile >= len(t):
                continue
            px = oriented(t[tile], e[5], e[6])
            val = px.astype(np.uint16) + (e[7] * 16 if shallow else 0)
            idx[y:y+8, x:x+8][px != 0] = val[px != 0]
    return idx


FREE, ZERO = -2, -1  # per-pixel tile constraints: anything, transparent; >= 1 that index


def obj_constraints(ents, a, base, orig, shallow):
    """[(entry index, tile, 8x8 constraint in the tile's stored orientation)] for one cell showing image `a`
    (its original look `base`). Per pixel, top to bottom: an unchanged pixel stays on the layer that shows it
    now; a changed one goes to the topmost layer whose palette row holds its colour; layers above are
    transparent, layers below free. A pixel no layer can show is returned as a conflict (x, y)."""
    h, w = a.shape
    done = np.zeros((h, w), bool)
    changed = a != base
    out, bad = [], []
    for i, e in enumerate(ents):  # topmost first
        for tile, x, y in obj_tiles_of(e):
            if tile >= len(orig):
                continue
            sl = (slice(y, y+8), slice(x, x+8))
            o = oriented(orig[tile], e[5], e[6]).astype(np.int32)
            want = a[sl].astype(np.int32)
            ch, dn = changed[sl], done[sl]
            row_ok = (want // 16 == e[7]) if shallow else np.ones_like(ch)
            val = want % 16 if shallow else want % 256
            c = np.full((8, 8), FREE, np.int32)
            take_old = ~dn & ~ch & (o != 0)
            take_new = ~dn & ch & (val != 0) & row_ok
            c[~dn] = ZERO
            c[take_old] = o[take_old]
            c[take_new] = val[take_new]
            done[sl] |= take_old | take_new
            out.append((i, tile, oriented(c, e[5], e[6])))
    lost = changed & ~done & (a % (16 if shallow else 256) != 0)
    if lost.any():
        ys, xs = np.nonzero(lost)
        bad.append((int(xs[0]), int(ys[0]), int(lost.sum())))
    return out, bad


def obj_constraints_loose(ents, a, orig, shallow):
    """As obj_constraints, but each pixel only binds the layer on top of it: that layer shows the wanted index
    itself, or is transparent when the original layers below already show it. Constraints are (val, zok): val
    -2 any, -1 none, else that index; zok: transparent allowed. None when some pixel needs the strict model."""
    h, w = a.shape
    canvas = np.zeros((h, w), np.uint16)
    top = np.full((h, w), -1)
    unders, order = {}, []
    for i in range(len(ents) - 1, -1, -1):  # bottom to top
        for j, (tile, x, y) in enumerate(obj_tiles_of(ents[i])):
            e = ents[i]
            unders[(i, j)] = canvas[y:y+8, x:x+8].copy()
            top[y:y+8, x:x+8] = i * 4096 + j
            if tile < len(orig):
                px = oriented(orig[tile], e[5], e[6])
                val = px.astype(np.uint16) + (e[7] * 16 if shallow else 0)
                canvas[y:y+8, x:x+8][px != 0] = val[px != 0]
    out = []
    for i, e in enumerate(ents):
        for j, (tile, x, y) in enumerate(obj_tiles_of(e)):
            if tile >= len(orig):
                continue
            mine = top[y:y+8, x:x+8] == i * 4096 + j
            want = a[y:y+8, x:x+8].astype(np.int32)
            under = unders[(i, j)].astype(np.int32)
            if (mine & (want == 0) & (under != 0)).any():
                return None  # cleared to transparent over ink below: the layers below must change too
            row_ok = (want // 16 == e[7]) if shallow else np.ones(mine.shape, bool)
            v = np.where(mine & (want != 0) & row_ok, want % (16 if shallow else 256), -1)
            v = np.where(mine, v, -2)
            z = ~mine | (want == under)
            if (mine & (v == -1) & ~z).any():
                return None
            out.append((i, tile, (oriented(v, e[5], e[6]), oriented(z, e[5], e[6]))))
    return out


def strict_pair(c):
    """obj_constraints code -> (val, zok)."""
    return np.where(c >= 1, c, np.where(c == FREE, -2, -1)), c < 1


def merge(c, d):
    """Two (val, zok) constraints on one tile: (merged, ok)."""
    (cv, cz), (dv, dz) = c, d
    v = np.where(cv == -2, dv, np.where(dv == -2, cv, np.where(cv == dv, cv, -1)))
    z = cz & dz
    return (v, z), bool(((v != -1) | z).all())


def import_obj_bank(rom, ncgr, images, t):
    """Import every drawn cell of OBJ bank ncgr together ({part: image values}), writing into tile array t.

    Every cell of the bank (drawn or not) sets per-pixel constraints on the tiles it shows (obj_constraints). A
    tile gets pixels that satisfy all its uses. A drawn cell's OAM entry whose constraints clash with another
    use is moved to tiles of its own (unreferenced tiles of the bank, blank ones first, then appended past the
    end) and the NCER is repointed. Every cell is then rendered from the new tiles and NCER and compared with
    its drawn image (or its original look): a mismatch is a conflict.
    Returns (conflicts, new NCER bytes or None, new tile array, report dict)."""
    f = rom.files[ncgr]
    shallow = not deep(f)
    cell = bytearray(rom.files[cell_file(rom, ncgr)])
    orig = tiles(f)
    t = t.copy()
    mod = 16 if shallow else 256
    layouts, targets, conflicts = {}, {}, []
    uses = {}  # tile -> [(part, entry index, constraint)]
    drawn = set()
    shift = 0
    for n in range(cell_count(cell)):
        part = f"c{n}"
        ents, shift = obj_entries(cell, n)
        if not ents:
            continue
        shape = (max(e[2] + 8*e[4] for e in ents), max(e[1] + 8*e[3] for e in ents))
        base = compose_obj(orig, ents, shape, shallow)
        a = images.get(part)
        if a is not None and a.shape != shape:
            conflicts.append((None, 0, 0, f"{part}: image {a.shape} is not the cell's size {shape}"))
            continue
        if a is not None:
            covered = np.zeros(shape, bool)  # pixels outside every OAM object never show
            for e in ents:
                for _, x, y in obj_tiles_of(e):
                    covered[y:y+8, x:x+8] = True
            a = np.where((a % mod == 0) | ~covered, 0, a).astype(np.uint16)  # index 0 is transparent
        else:
            a = base
        layouts[part], targets[part] = (ents, shape), a
        if not (a == base).all():
            drawn.add(part)
    if conflicts:
        return conflicts, None, t, {}
    strict = set()
    for _ in range(len(layouts) + 1):
        res = _solve_obj_bank(rom, ncgr, orig, shallow, cell, layouts, targets, drawn, strict, t.copy(), shift)
        conflicts, new_cell, t2, report, failing = res
        if conflicts or not failing - strict:
            break
        strict |= failing  # loose constraints broke these cells (a layer below changed): bind every layer
    for part in sorted(failing):
        conflicts.append((None, 0, 0, f"{part}{'' if part in drawn else ' (not drawn)'}: pixels differ after import"))
    report["strict"] = len(strict)
    return conflicts, new_cell, t2, report


def _solve_obj_bank(rom, ncgr, orig, shallow, cell, layouts, targets, drawn, strict, t, shift):
    """One pass of import_obj_bank: cells in `strict` bind every layer, the others only their top one.
    Returns (conflicts, NCER bytes or None, tiles, report, cells that don't match their target)."""
    cell = bytearray(cell)
    conflicts, uses = [], {}
    for part, (ents, shape) in layouts.items():
        a = targets[part]
        cons = None if part in strict else obj_constraints_loose(ents, a, orig, shallow)
        if cons is None:
            strict.add(part)
            base = compose_obj(orig, ents, shape, shallow)
            raw, lost = obj_constraints(ents, a, base, orig, shallow)
            for x, y, k in lost:
                conflicts.append((None, x, y, f"{part}: {k} pixels in colours no layer here can show"))
            cons = [(i, tile, strict_pair(c)) for i, tile, c in raw]
        for i, tile, c in cons:
            uses.setdefault(tile, []).append((part, i, c))
    if conflicts:
        return conflicts, None, t, {}, set()
    free = (np.full((8, 8), -2, np.int32), np.ones((8, 8), bool))
    # Clashing uses: undrawn cells keep their tiles, drawn entries move. Moving only loosens other tiles.
    evicted = set()
    while True:
        new = set()
        for tile, us in uses.items():
            if not any(p in drawn for p, _, _ in us):
                continue
            acc = free
            for p, i, c in sorted(us, key=lambda u: (u[0] in drawn, u[0], u[1])):
                if (p, i) in evicted:
                    continue
                m, ok = merge(acc, c)
                if ok:
                    acc = m
                elif p in drawn:
                    new.add((p, i))
                else:
                    conflicts.append((tile, 0, 0, f"{p} (not drawn) clashes with another undrawn use"))
        if conflicts:
            return conflicts, None, t, {}, set()
        if not new:
            break
        evicted |= new

    def pick(acc, o):
        v, z = acc
        keep = np.where(o == 0, z, (v == -2) | (v == o))
        return np.where(keep, o, np.where(v >= 1, v, 0)).astype(np.uint8)

    for tile, us in uses.items():
        if not any(p in drawn for p, _, _ in us):
            continue
        acc = free
        for p, i, c in us:
            if (p, i) not in evicted:
                acc = merge(acc, c)[0]
        t[tile] = pick(acc, orig[tile].astype(np.int32))
    # Moved entries: their own tiles, from their constraints.
    referenced = set()
    for ents, _ in layouts.values():
        for e in ents:
            referenced |= {tl for tl, _, _ in obj_tiles_of(e)}
    pools = [[k for k in range(1, len(orig)) if k not in referenced and not orig[k].any()],
             [k for k in range(1, len(orig)) if k not in referenced and orig[k].any()]]
    report = {"evicted": len(evicted), "appended": 0, "reused_unreferenced": 0}

    def take(count, deep8):
        nonlocal t
        unit = max(1, (1 << shift) >> 1) if deep8 else 1 << shift  # tiles one OAM tile name step covers
        for pool in pools:
            have = set(pool)
            for s in pool:
                if s % unit == 0 and all(s + q in have for q in range(count)):
                    for q in range(count):
                        pool.remove(s + q)
                    report["reused_unreferenced"] += count
                    return s
        start = len(t) + (-len(t)) % unit
        if obj_name(deep8, start, shift) > 1023:  # the OAM tile name has 10 bits
            return None
        report["appended"] += start + count - len(t)
        t = np.concatenate([t, np.zeros((start + count - len(t), 8, 8), t.dtype)])
        return start

    made = {}
    for part, i in sorted(evicted):
        e = layouts[part][0][i]
        content = []
        mine = {tile: c for tile, us in uses.items() for p, k, c in us if p == part and k == i}
        for tile, _, _ in obj_tiles_of(e):
            o = orig[tile].astype(np.int32) if tile < len(orig) else np.zeros((8, 8), np.int32)
            content.append(pick(mine[tile], o) if tile in mine else o.astype(np.uint8))
        key = (e[3], e[4], e[9], b"".join(c.tobytes() for c in content))
        if key not in made:
            made[key] = take(len(content), e[9])
            if made[key] is None:
                return [(None, 0, 0, f"{part}: no room left in the bank's 1024 OAM tile names")], None, t, report, set()
            for q, c in enumerate(content):
                t[made[key] + q] = c
        word = struct.unpack_from("<H", cell, e[0])[0]
        struct.pack_into("<H", cell, e[0], (word & ~1023) | obj_name(e[9], made[key], shift))
    failing = set()
    for part, (_, shape) in layouts.items():
        got = compose_obj(t, obj_entries(cell, int(part[1:]))[0], shape, shallow)
        if (got != targets[part]).any():
            failing.add(part)
    return conflicts, (bytes(cell) if evicted else None), t, report, failing


def bg_parts(rom, ncgr):
    """Every screen known to draw with BG bank ncgr: work/survey/index.tsv pairs, gfx/*.tsv rows and gfx/out
    images for it, and gfx/pairs.tsv (`ncgr<TAB>screen id`, for screens the survey paired with another bank)."""
    parts = set()
    index = ROOT / "work/survey/index.tsv"
    if index.is_file():
        for line in index.read_text("utf8").splitlines()[1:]:
            c = line.split("\t")
            if c[0] == str(ncgr) and len(c) > 2 and c[2].isdigit():
                parts.add("s" + c[2])
    for tsv in GFX.glob("*.tsv"):
        for line in tsv.read_text("utf8").splitlines()[1:]:
            c = line.split("\t")
            if len(c) > 1 and c[0] == str(ncgr) and c[1].startswith("s"):
                parts.add(c[1])
    for npy in (GFX / "out").glob(f"*/{ncgr}_s*.npy"):
        parts.add(npy.stem.split("_", 1)[1])
    pairs = GFX / "pairs.tsv"
    if pairs.is_file():
        for line in pairs.read_text("utf8").splitlines():
            c = line.split("\t")
            if len(c) > 1 and c[0].strip() == str(ncgr) and c[1].strip().isdigit():
                parts.add("s" + c[1].strip())
    # gfx/banks.tsv `screen<TAB>bank`: the bank a screen really draws with (verified by rendering), which
    # overrides the survey's pairing: the screen is dropped from every other bank.
    banks = GFX / "banks.tsv"
    if banks.is_file():
        for line in banks.read_text("utf8").splitlines():
            c = line.split("\t")
            if len(c) > 1 and c[0].strip().isdigit() and c[1].strip().isdigit():
                if c[1].strip() == str(ncgr):
                    parts.add("s" + c[0].strip())
                else:
                    parts.discard("s" + c[0].strip())
    return parts


def banks_verified(ncgr):
    """True when gfx/banks.tsv names this bank (its rows were found by rendering every screen with every bank)."""
    banks = GFX / "banks.tsv"
    return banks.is_file() and any(line.split("\t")[1:2] == [str(ncgr)] for line in banks.read_text("utf8").splitlines())


def import_bg(rom, ncgr, images, t, keep_own=True):
    """Re-tile the BG screens `images` ({part: image values}) drawn with bank ncgr, writing into tile array t.

    Unchanged blocks keep their tile. A changed block keeps its own tile when only changed blocks showed it
    (the game rewrites some map cells to their original tile number at run time). Otherwise it points at a tile that already holds its pixels (any flip)
    and that nothing rewrites, or gets a tile from the pool: tiles that only the changed blocks of these screens
    showed, plus tiles no known screen shows (bg_parts) that are blank. Returns (conflicts, {screen id: bytes})."""
    f = rom.files[ncgr]
    shallow = not deep(f)
    orig = tiles(f)
    n = len(t)
    backup = t.copy()
    refs = {}  # tile -> number of block uses that stay (other screens, unchanged blocks)
    changed_refs = set()
    layouts = {}
    for p in bg_parts(rom, ncgr):
        try:
            blocks, w, h = layout(rom, ncgr, p)
        except Exception:
            continue
        a = images.get(p)
        if a is not None:
            layouts[p] = (blocks, w, h)
            o = render(rom, ncgr, p)[1]
        for x, y, tile, hf, vf, pal in blocks:
            if a is not None and a[y:y+8, x:x+8].shape == (8, 8) and not (a[y:y+8, x:x+8] == o[y:y+8, x:x+8]).all():
                changed_refs.add(tile)
            else:
                refs[tile] = refs.get(tile, 0) + 1
    stable = set(refs)
    pool = sorted(tile for tile in changed_refs if tile not in stable and 0 < tile < n)
    verified = banks_verified(ncgr)  # every screen of this bank is in gfx/banks.tsv: unused tiles are truly unused
    pool += [tile for tile in range(1, n)
             if tile not in stable and tile not in changed_refs and (verified or not orig[tile].any())]
    known = {}
    for tile in sorted(stable):
        if tile < n:
            for hf in (False, True):
                for vf in (False, True):
                    px = orig[tile][:, ::-1] if hf else orig[tile]
                    px = px[::-1] if vf else px
                    known.setdefault(px.tobytes(), (tile, hf, vf))
    fresh, conflicts, screens = {}, [], {}
    for p, (blocks, w, h) in sorted(layouts.items()):
        a, o = images[p], render(rom, ncgr, p)[1]
        sid = int(p[1:])
        scr = bytearray(rom.files[sid])
        for k, (x, y, tile, hf, vf, pal) in enumerate(blocks):
            new = a[y:y+8, x:x+8]
            if new.shape != (8, 8) or (new == o[y:y+8, x:x+8]).all():
                continue
            if shallow:
                rows = set((new[new % 16 != 0] // 16).tolist())
                if len(rows) > 1:
                    conflicts.append((tile, x, y, "colours from more than one palette row in one tile"))
                    continue
                pal = rows.pop() if rows else pal
                px = (new % 16).astype(np.uint8)
            else:
                px = (new % 256).astype(np.uint8)
            key = px.tobytes()
            if keep_own and tile in pool and 0 < tile < n:
                # Keep the block's own tile when only changed blocks used it: the game pokes some cells back to
                # their original tile number at run time (status_bg_s Details/Outfit), so that tile must hold
                # the new pixels. Store them under the entry's original flips.
                own = px[:, ::-1] if hf else px
                own = own[::-1] if vf else own
                pool.remove(tile)
                t[tile] = own
                if not (hf or vf):
                    fresh.setdefault(key, tile)
                struct.pack_into("<H", scr, 36 + 2*k, tile | (1024 if hf else 0) | (2048 if vf else 0) | (pal << 12))
                continue
            if key in known:
                nt, nhf, nvf = known[key]
            elif key in fresh:
                nt, nhf, nvf = fresh[key], False, False
            elif pool:
                nt, nhf, nvf = pool.pop(0), False, False
                t[nt] = px
                fresh[key] = nt
            else:
                conflicts.append((tile, x, y, "no free tile left in the bank"))
                continue
            struct.pack_into("<H", scr, 36 + 2*k, nt | (1024 if nhf else 0) | (2048 if nvf else 0) | (pal << 12))
        screens[sid] = bytes(scr)
    if conflicts and keep_own:  # own tiles cost the bank its sharing: pack tightly instead
        t[:] = backup
        return import_bg(rom, ncgr, images, t, keep_own=False)
    return conflicts, screens


def imported(rom, ncgr, part, a, t):
    """Write image values `a` back into tile array t. Returns conflicts [(tile, x, y, why)]."""
    if part == "raw":  # every block is its own tile
        shallow = not deep(rom.files[ncgr])
        orig = render(rom, ncgr, part)[1]
        for x, y, tile, hf, vf, pal in layout(rom, ncgr, part)[0]:
            new = a[y:y+8, x:x+8]
            if new.shape == (8, 8) and not (new == orig[y:y+8, x:x+8]).all():
                t[tile] = (new % 16 if shallow else new % 256).astype(np.uint8)
        return []
    if part.startswith("c"):
        conflicts, _ = imported_obj(rom, ncgr, part, a, t)
        return conflicts
    return import_bg(rom, ncgr, {part: a}, t)[0]
    f = rom.files[ncgr]
    shallow = not deep(f)
    blocks, w, h = layout(rom, ncgr, part)
    orig_img, orig, _ = render(rom, ncgr, part)
    done, conflicts = {}, []
    for x, y, tile, hf, vf, pal in blocks:
        if tile >= len(t):
            continue
        new, old = a[y:y+8, x:x+8], orig[y:y+8, x:x+8]
        if new.shape != (8, 8) or (new == old).all():
            continue
        if shallow and ((new >= 16) & (new // 16 != pal) & (new != 0)).any():
            conflicts.append((tile, x, y, "colour outside this tile's palette row"))
            continue
        px = (new % 16 if shallow else new % 256).astype(np.uint8)
        px = px[::-1] if vf else px
        px = px[:, ::-1] if hf else px
        if tile in done and not (done[tile] == px).all():
            conflicts.append((tile, x, y, "tile reused with different content"))
            continue
        done[tile] = px
        t[tile] = px
    return conflicts


def linear_twin(rom, ncgr, t, old_cell=None):
    """The NCBR beside an OBJ NCGR stores each OAM object's tiles as linear pixel rows (verified on 1364/1365,
    113/113 objects). Returns (ncbr id, new bytes) from tile array t, or None. Asserts the original matches."""
    name = rom.filenames.filenameOf(ncgr)
    twin = rom.filenames.idOf(name.rsplit(".", 1)[0] + ".NCBR")
    cell = cell_file(rom, ncgr)
    if twin is None or cell is None or rom.files[ncgr][24] != 255:
        return None
    f, g = rom.files[ncgr], rom.files[twin]
    shallow = not deep(f)

    def flat(f):
        raw = np.frombuffer(bytes(f), np.uint8, count=int.from_bytes(f[40:44], "little"), offset=48)
        return np.stack((raw & 15, raw >> 4), 1).reshape(-1) if shallow else raw.copy()

    def objects(tt, out, c=None):
        c = c if c is not None else rom.files[cell]
        count, bounds, start, shift = struct.unpack_from("<HHII", c, 24)
        step = 16 if bounds else 8
        start += 24
        for n in range(count):
            num, _, first = struct.unpack_from("<HHI", c, start + step*n)
            for k in range(num):
                a, b, cc = struct.unpack_from("<HHH", c, start + step*count + first + 6*k)
                w, h = SHAPES[a >> 14][b >> 14]
                base = obj_tile(a, cc, shift)
                if base + w*h > len(tt):
                    continue
                img = tt[base:base+w*h].reshape(h, w, 8, 8).transpose(0, 2, 1, 3).reshape(-1)
                out[base*64:base*64+len(img)] = img
        return out

    old = flat(g)
    if not (objects(tiles(f), old.copy(), old_cell) == old).all():
        # Not the 1364/1365 layout: left as is, so check in-game which of the two files the screen loads.
        print(f"warning: {twin} is not the linear twin of {ncgr}; NCBR left unchanged")
        return None
    if len(t) > len(tiles(f)):
        raise SystemExit(f"{ncgr}: tiles appended past the end, but its linear twin {twin} can't grow")
    new = objects(t, old.copy()).astype(np.uint8)
    data = (new[0::2] & 15) | (new[1::2] << 4) if shallow else new
    out = bytearray(g)
    out[48:48+len(data)] = data.tobytes()
    return twin, bytes(out)


def apply(rom):
    """build.py: import every drawn image under gfx/out/."""
    resize_cells(rom)
    changed, bg, obj = {}, {}, {}
    for npy in sorted((GFX / "out").glob("*/*.npy")):
        if npy.parent.name == "tex":  # TEX0 model textures: tools/gfx_tex.py imports those
            continue
        ncgr, part = npy.stem.split("_", 1)
        ncgr = int(ncgr)
        t = changed.setdefault(ncgr, tiles(rom.files[ncgr]))
        if part.startswith("s"):
            bg.setdefault(ncgr, {})[part] = np.load(npy)
            continue
        if part.startswith("c"):
            if part in obj.setdefault(ncgr, {}):
                raise SystemExit(f"{npy}: {ncgr}_{part} is drawn by two groups")
            obj[ncgr][part] = np.load(npy)
            continue
        bad = imported(rom, ncgr, part, np.load(npy), t)
        if bad:
            raise SystemExit(f"{npy}: {len(bad)} conflicting tiles, first {bad[0]}")
    old_cells = {}
    for ncgr, images in obj.items():  # every cell of one bank together: they share its tiles
        bad, cell, t, rep = import_obj_bank(rom, ncgr, images, changed[ncgr])
        if bad:
            raise SystemExit(f"OBJ bank {ncgr}: {len(bad)} conflicts, first {bad[0]}")
        changed[ncgr] = t
        if cell is not None:
            cid = cell_file(rom, ncgr)
            old_cells[ncgr] = bytes(rom.files[cid])
            rom.files[cid] = cell
    screens = {}
    for ncgr, images in bg.items():  # every screen of one bank together: they share its free tiles
        bad, scr = import_bg(rom, ncgr, images, changed[ncgr])
        if bad:
            raise SystemExit(f"BG bank {ncgr}: {len(bad)} conflicting tiles, first {bad[0]}")
        screens.update(scr)
    for sid, data in screens.items():
        rom.files[sid] = data
    twins = 0
    for ncgr, t in changed.items():
        old = bytes(rom.files[ncgr])
        new = put_tiles(rom.files[ncgr], t)
        lin = linear_twin(rom, ncgr, t, old_cells.get(ncgr))
        if lin:
            rom.files[lin[0]] = lin[1]
            twins += 1
        # Byte-identical copies under another name (1357 titile_obj_m = 1365 title_obj_m) get the same edit.
        for i, f in enumerate(rom.files):
            if i != ncgr and len(f) == len(old) and f[:4] == b"RGCN" and bytes(f) == old:
                rom.files[i] = bytes(new)
                twins += 1
        rom.files[ncgr] = bytes(new)
    if changed:
        print(f"{len(changed)} graphics files re-imported, {twins} identical twins")


def check(rom, group):
    """Every image of GROUP re-imports cleanly; BG screens are checked with every drawn screen of their bank
    (all groups), since they share its free tiles."""
    bad = 0
    banks, obj_banks = set(), set()
    for npy in sorted((GFX / "out" / group).glob("*.npy")):
        ncgr, part = npy.stem.split("_", 1)
        if part.startswith("s"):
            banks.add(int(ncgr))
            continue
        if part.startswith("c"):
            obj_banks.add(int(ncgr))
            continue
        conflicts = imported(rom, int(ncgr), part, np.load(npy), tiles(rom.files[int(ncgr)]))
        for c in conflicts[:5]:
            print(f"{npy.name}: tile {c[0]} at {c[1]},{c[2]}: {c[3]}")
        bad += bool(conflicts)
    for ncgr in sorted(obj_banks):  # with every drawn cell of the bank (all groups): they share its tiles
        images = {p.stem.split("_", 1)[1]: np.load(p) for p in (GFX / "out").glob(f"*/{ncgr}_c*.npy")
                  if p.parent.name != "tex"}
        conflicts, cell, t, rep = import_obj_bank(rom, ncgr, images, tiles(rom.files[ncgr]))
        for c in conflicts[:5]:
            print(f"OBJ bank {ncgr}: tile {c[0]} at {c[1]},{c[2]}: {c[3]}")
        if not conflicts:  # the build also rewrites the bank's linear twin (1063/1062), which cannot grow
            cid = cell_file(rom, ncgr) if cell is not None else None
            old_cell = bytes(rom.files[cid]) if cid is not None else None
            if cid is not None:
                rom.files[cid] = cell
            try:
                linear_twin(rom, ncgr, t, old_cell)
            except SystemExit as e:
                print(f"OBJ bank {ncgr}: {e}")
                bad += 1
            finally:
                if cid is not None:
                    rom.files[cid] = old_cell
        if rep.get("evicted"):
            print(f"OBJ bank {ncgr}: {rep['evicted']} OAM entries moved to their own tiles "
                  f"({rep['reused_unreferenced']} unreferenced, {rep['appended']} appended)")
        bad += bool(conflicts)
    for ncgr in sorted(banks):
        images = {p.stem.split("_", 1)[1]: np.load(p) for p in (GFX / "out").glob(f"*/{ncgr}_s*.npy")}
        conflicts, _ = import_bg(rom, ncgr, images, tiles(rom.files[ncgr]))
        for c in conflicts[:5]:
            print(f"BG bank {ncgr}: tile {c[0]} at {c[1]},{c[2]}: {c[3]}")
        bad += bool(conflicts)
    return 1 if bad else 0


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["export", "draw", "check", "fonts"])
    p.add_argument("arg", nargs="?")
    p.add_argument("--screen")
    p.add_argument("--cell")
    p.add_argument("--out", type=Path, default=ROOT / "work/gfx/jp")
    p.add_argument("--only", help="draw: comma list of ncgr or ncgr_part images to draw (default all)")
    a = p.parse_args(argv)
    if a.cmd == "fonts":
        for f in sorted(FONTS.glob("*.[ot]tf")):
            print(f.name)
        return 0
    rom = rom_files()
    if a.cmd == "export":
        ncgr = int(a.arg)
        if a.screen:
            parts = [f"s{a.screen}"]
        elif a.cell == "all":
            parts = [f"c{n}" for n in range(cell_count(rom.files[cell_file(rom, ncgr)]))]
        else:
            parts = [f"c{a.cell or 0}"]
        for part in parts:
            print(export(rom, ncgr, part, a.out))
        print("palette:", palette(rom, ncgr)[1])
        return 0
    if a.cmd == "draw":
        draw(a.arg, rom, set(a.only.split(",")) if a.only else None)
        return 0
    if a.cmd == "check":  # the drawn files as they are: older outputs need not redraw byte-identically
        return check(rom, a.arg)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
