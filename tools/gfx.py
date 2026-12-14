"""Graphics text for YHQJ: export art with its real palette, draw English, import it back.

    python -X utf8 tools/gfx.py export NCGR_ID [--screen NSCR_ID | --cell N] [--out work/gfx/jp]
        Indexed PNG of one BG screen or one OBJ cell in the game's palette, plus a .json map of which tile
        (and flip, palette) every 8x8 block came from. --cell all exports every cell.
    python -X utf8 tools/gfx.py draw GROUP
        gfx/GROUP.tsv rows -> gfx/out/GROUP/<ncgr>_<part>.png: export the original, clear each rect, draw the text.
    python -X utf8 tools/gfx.py check GROUP     every drawn image re-imports cleanly (no conflicting shared tile)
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
SHAPES = (((1, 1), (2, 2), (4, 4), (8, 8)), ((2, 1), (4, 1), (4, 2), (8, 4)), ((1, 2), (1, 4), (2, 4), (4, 8)))


def rom_files():
    import ndspy.rom
    return ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "rom/hayate.nds"))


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
        base = (c & 1023) << shift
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
        if r["fill"] == "auto":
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


def draw(group, rom=None):
    rom = rom or rom_files()
    out = GFX / "out" / group
    out.mkdir(parents=True, exist_ok=True)
    for (ncgr, part), rows in read_group(group).items():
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


def import_bg(rom, ncgr, images, t):
    """Re-tile the BG screens `images` ({part: image values}) drawn with bank ncgr, writing into tile array t.

    Unchanged blocks keep their tile. A changed block points at a tile that already holds its pixels (any flip)
    and that nothing rewrites, or gets a tile from the pool: tiles that only the changed blocks of these screens
    showed, plus tiles no known screen shows (bg_parts) that are blank. Returns (conflicts, {screen id: bytes})."""
    f = rom.files[ncgr]
    shallow = not deep(f)
    orig = tiles(f)
    n = len(t)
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


def linear_twin(rom, ncgr, t):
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

    def objects(tt, out):
        c = rom.files[cell]
        count, bounds, start, shift = struct.unpack_from("<HHII", c, 24)
        step = 16 if bounds else 8
        start += 24
        for n in range(count):
            num, _, first = struct.unpack_from("<HHI", c, start + step*n)
            for k in range(num):
                a, b, cc = struct.unpack_from("<HHH", c, start + step*count + first + 6*k)
                w, h = SHAPES[a >> 14][b >> 14]
                base = (cc & 1023) << shift
                if base + w*h > len(tt):
                    continue
                img = tt[base:base+w*h].reshape(h, w, 8, 8).transpose(0, 2, 1, 3).reshape(-1)
                out[base*64:base*64+len(img)] = img
        return out

    old = flat(g)
    if not (objects(tiles(f), old.copy()) == old).all():
        # Not the 1364/1365 layout: left as is, so check in-game which of the two files the screen loads.
        print(f"warning: {twin} is not the linear twin of {ncgr}; NCBR left unchanged")
        return None
    new = objects(t, old.copy()).astype(np.uint8)
    data = (new[0::2] & 15) | (new[1::2] << 4) if shallow else new
    out = bytearray(g)
    out[48:48+len(data)] = data.tobytes()
    return twin, bytes(out)


def apply(rom):
    """build.py: import every drawn image under gfx/out/."""
    changed, bg = {}, {}
    for npy in sorted((GFX / "out").glob("*/*.npy")):
        if npy.parent.name == "tex":  # TEX0 model textures: tools/gfx_tex.py imports those
            continue
        ncgr, part = npy.stem.split("_", 1)
        ncgr = int(ncgr)
        t = changed.setdefault(ncgr, tiles(rom.files[ncgr]))
        if part.startswith("s"):
            bg.setdefault(ncgr, {})[part] = np.load(npy)
            continue
        bad = imported(rom, ncgr, part, np.load(npy), t)
        if bad:
            raise SystemExit(f"{npy}: {len(bad)} conflicting tiles, first {bad[0]}")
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
        lin = linear_twin(rom, ncgr, t)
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
    banks = set()
    for npy in sorted((GFX / "out" / group).glob("*.npy")):
        ncgr, part = npy.stem.split("_", 1)
        if part.startswith("s"):
            banks.add(int(ncgr))
            continue
        conflicts = imported(rom, int(ncgr), part, np.load(npy), tiles(rom.files[int(ncgr)]))
        for c in conflicts[:5]:
            print(f"{npy.name}: tile {c[0]} at {c[1]},{c[2]}: {c[3]}")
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
        draw(a.arg, rom)
        return 0
    if a.cmd == "check":
        draw(a.arg, rom)
        return check(rom, a.arg)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
