"""Render the YHQJ NitroFS art by file ID for text recon. Requires ndspy, numpy, Pillow."""
from pathlib import Path
import struct
import hashlib
from os.path import commonprefix

import ndspy.color
import ndspy.rom
import ndspy.texture
import numpy as np
from PIL import Image, ImageDraw

OUT = Path("work/survey")

# Shared/maps with a different stem. Guesses for the credits use the last
# non-empty tile in each bank and the highest tile used by each map.
PAIRS = {222: 202, 226: 203, 645: 641, 1233: 1140,
         904: 899, 906: 901, 908: 896, 911: 905, 913: 914, 924: 903,
         928: 931, 930: 917, 937: 921, 938: 907, 940: 929, 943: 925,
         946: 929, 947: 916, 950: 933, 952: 936, 953: 919, 954: 936,
         957: 923, 958: 939, 959: 927, 960: 942, 961: 935}
PAIRS.update({703+j: 658+2*j for j in range(11)})
PAIRS.update({1208+j: 1181+2*j for j in range(11)})
PAIRS.update({1105+j: 1099+j for j in range(3)})


def tiles(data):
    raw = np.frombuffer(data, np.uint8, count=int.from_bytes(data[40:44], "little"), offset=48)
    if data[28] == 3:
        raw = np.stack((raw & 15, raw >> 4), axis=1)
    return raw.reshape(-1, 8, 8)


def grid(t, cols):
    return t.reshape(-1, cols, 8, 8).transpose(0, 2, 1, 3).reshape(-1, cols * 8)


def background(t, screen):
    w, h = struct.unpack_from("<HH", screen, 24)
    entries = np.frombuffer(screen, "<u2", offset=36, count=w*h//64)
    used = entries & 1023
    chars = t[used].copy()
    for bit, axis in [(1024, 2), (2048, 1)]:
        flip = entries & bit != 0
        chars[flip] = np.flip(chars[flip], axis)
    return grid(chars, w//8), set(used.tolist())


def objects(t, cell):
    count, bounds, start, shift = struct.unpack_from("<HHII", cell, 24)
    step = 16 if bounds else 8
    start += 24
    used = set()
    for j in range(count):
        num, _, first = struct.unpack_from("<HHI", cell, start + step*j)
        canvas = np.zeros((256, 512), np.uint8)
        for k in reversed(range(num)):
            a, b, c = struct.unpack_from("<HHH", cell, start + step*count + first + 6*k)
            x, y = (b + 256) % 512, (a + 128) % 256
            w, h = (((1,1),(2,2),(4,4),(8,8)), ((2,1),(4,1),(4,2),(8,4)),
                    ((1,2),(1,4),(2,4),(4,8)))[a >> 14][b >> 14]
            i = (c & 1023) << shift
            i = i >> 1 if a & 0x2000 else i  # 8 bpp: tile names count 32-byte units, the tiles are 64 bytes
            if i + w*h > len(t):
                continue
            used.update(range(i, i+w*h))
            pix = grid(t[i:i+w*h], w)
            if not a & 256:
                if b & 4096:
                    pix = pix[:, ::-1]
                if b & 8192:
                    pix = pix[::-1]
            dest = canvas[y:y+8*h, x:x+8*w]
            pix = pix[:dest.shape[0], :dest.shape[1]]
            dest[pix != 0] = pix[pix != 0]
        ys, xs = canvas.nonzero()
        if len(xs):
            yield j, canvas[ys.min():ys.max()+1, xs.min():xs.max()+1], used


def assets(rom):
    ndspy.color.prepareLUTs()
    names = {rom.filenames.filenameOf(i): i for i in range(len(rom.files))}
    files = rom.files
    bg = {i: tiles(f) for i, f in enumerate(files) if f[:4] == b"RGCN" and f[24] != 255}
    stems = [Path(n).stem.lower() for n in names]
    maps = {i: [] for i in bg}
    for j, f in enumerate(files):
        if f[:4] != b"RCSN":
            continue
        hi = max(np.frombuffer(f, "<u2", offset=36) & 1023)
        valid = [i for i in bg if len(bg[i]) > hi and not files[i][36]]
        def score(i):
            a, b = stems[i], stems[j]
            return (a == b, len(commonprefix([a, b])), -abs(i-j))
        i = PAIRS.get(j, max(valid, key=score))
        maps[i].append(j)
    for n, i in names.items():
        f = files[i]
        if f[:4] == b"BMD0" and b"TEX0" in f:
            tex = ndspy.texture._readTEX0(f[f.index(b"TEX0"):])
            pals = dict(tex["palettes"])
            for name, texture in tex["textures"]:
                pal = pals.get(name + "_pl", max(pals.values(), key=lambda p: len(p.colors), default=None))
                colors = [ndspy.color.pack(*c) for c in pal.colors] if pal else None
                if colors is not None and len(colors) < 256:
                    colors.extend((x * 1057) & 32767 for x in range(len(colors), 256))
                yield "tex", i, name, ndspy.texture.renderTextureDataAsImage(
                    texture.data1, texture.data2, texture.format, texture.width, texture.height,
                    colors, texture.isColor0Transparent)
        if f[:4] != b"RGCN":
            continue
        t = tiles(f)
        used = set()
        if i in bg:
            for j in maps[i]:
                pix, ids = background(t, files[j])
                used.update(ids)
                yield "bg", i, str(j), raster(pix, f)
            if f[36] or not maps[i] or any(x not in used and t[x].any() for x in range(len(t))):
                w = int.from_bytes(f[26:28], "little")
                pix = t.reshape(-1, w*8) if f[36] else grid(t, w)
                yield "bg", i, "raw", raster(pix, f)
        else:
            cell = names.get("Cell/" + Path(n).stem + ".NCER",
                             {986: 1705, 997: 1707, 1357: 1803}.get(i))
            if cell:
                for j, pix, used in objects(t, files[cell]):
                    yield "obj", i, str(j), raster(pix, f)
            if any(x not in used and t[x].any() for x in range(len(t))):
                extra = np.stack([a for x, a in enumerate(t) if x not in used])
                extra = np.pad(extra, ((0, (-len(extra)) % 16), (0,0), (0,0)))
                yield "obj", i, "rem", raster(grid(extra, 16), f)


def raster(pix, f):
    # False colours preserve boundaries even without a matching palette.
    scale = 43 if f[28] == 3 else 7
    rgb = np.stack([pix * scale, pix * 83, pix * 17], axis=-1)
    return Image.fromarray(np.rot90(rgb).copy())


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile("rom/hayate.nds")
    OUT.mkdir(parents=True, exist_ok=True)
    seen = {}
    page = 0
    prev = None
    with (OUT/"index.tsv").open("w", encoding="utf8") as fp:
        print("id\tfile\tpart\tpage\tx\ty\tduplicate", file=fp)
        for group, i, part, pic in sorted(assets(rom), key=lambda a: a[0]):
            key = (pic.size, hashlib.sha1(pic.tobytes()).digest())
            dup = seen.get(key, "")
            name = rom.filenames.filenameOf(i)
            tag = f"{i}.{part}"
            if dup:
                print(f"{i}\t{name}\t{part}\t-\t-\t-\t{dup}", file=fp)
                continue
            seen[key] = tag
            w = max(pic.width, len(tag)*6) + 6
            h = pic.height + 20
            if prev == group and x+w > 1500:
                x, y, row = 0, y+row, 0
            if prev != group or y+h > 1500:
                if prev:
                    sheet.crop((0,0,1500,y+row)).save(OUT/path)
                page += 1
                path = f"{page:02}-{group}.png"
                sheet = Image.new("RGB", (1500, 1600), "#333333")
                draw = ImageDraw.Draw(sheet)
                x = y = row = 0
                prev = group
            draw.text((x, y), tag, "#ffff66")
            sheet.paste(pic, (x,y+15), pic if pic.mode == "RGBA" else None)
            print(f"{i}\t{name}\t{part}\t{path}\t{x}\t{y}\t", file=fp)
            x += w
            row = max(h, row)
        sheet.crop((0,0,1500,y+row)).save(OUT/path)
    print(f"{len(seen)} distinct images on {page} pages in {OUT}")


if __name__ == "__main__":
    main()
