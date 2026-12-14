"""TEX0 textures inside model files (NSBMD/BMD0): export, draw English, write back in place.

    python -X utf8 tools/gfx_tex.py export FILE_ID [TEXNAME] [--out work/gfx/tex]
        Indexed PNG (the texture's own palette; indices are the pixels) of one texture or all of the file's.
    python -X utf8 tools/gfx_tex.py draw      gfx/tex.tsv rows -> gfx/out/tex/<file>_<texture>.png
    python -X utf8 tools/gfx_tex.py check     draw, then every image re-encodes to the file's own size and format
    python -X utf8 tools/gfx_tex.py roundtrip every texture of the files in tex.tsv re-encodes byte-identical

gfx/tex.tsv has the columns of gfx/*.tsv with `ncgr` = model file id and `part` = texture name (e.g. "name").
Rows are drawn by gfx.draw_rows (same rect/font/ink/outline/fill/align/xscale/rot/base semantics; ink and
outline are palette indices of the texture's palette). The texture is a plain linear bitmap: rot 0 normally.
The build calls apply(rom): it writes each gfx/out/tex PNG's indices back into the TEX0 data, same format, same
size. Formats: I8, I4, A3I5, A5I3 (alpha of redrawn pixels is opaque, the rest keep the original alpha).
"""
import csv
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

ROOT = gfx.ROOT
OUTDIR = gfx.GFX / "out" / "tex"
TSV = gfx.GFX / "tex.tsv"
FORMATS = {"I8": 8, "I4": 4, "A3I5": 8, "A5I3": 8}


def locate(f):
    """{name: (data offset in f, length, Texture)} and {palette name: Palette}, for the file's first TEX0."""
    import ndspy.texture as T
    from ndspy import _common
    base = bytes(f).index(b"TEX0")
    data = bytes(f)[base:]
    tex = T._readTEX0(data)
    texOff, = struct.unpack_from("<H", data, 0x0E)
    texDataOff, = struct.unpack_from("<I", data, 0x14)
    offs = {}
    for name, _u0, _u2, hdr in _common.loadInfoBlock(data, texOff, 8):
        o, params, _ = struct.unpack("<HHI", hdr)
        offs[name] = base + texDataOff + (o << 3)
    out = {}
    for name, t in tex["textures"]:
        out[name] = (offs[name], len(t.data1), t)
    return out, dict(tex["palettes"])


def indices(t, raw):
    """Texture data -> (h, w) index array and (h, w) alpha (None unless A3I5/A5I3)."""
    fmt = t.format.name
    a = np.frombuffer(raw, np.uint8)
    if fmt == "I8":
        return a.reshape(t.height, t.width).copy(), None
    if fmt == "I4":
        px = np.stack((a & 15, a >> 4), axis=1).reshape(-1)
        return px.reshape(t.height, t.width).copy(), None
    if fmt == "A3I5":
        return (a & 31).reshape(t.height, t.width), (a >> 5).reshape(t.height, t.width)
    if fmt == "A5I3":
        return (a & 7).reshape(t.height, t.width), (a >> 3).reshape(t.height, t.width)
    raise SystemExit(f"texture format {fmt} is not supported")


def encode(t, idx, alpha=None):
    fmt = t.format.name
    flat = idx.reshape(-1).astype(np.uint8)
    if fmt == "I8":
        return flat.tobytes()
    if fmt == "I4":
        return ((flat[0::2] & 15) | ((flat[1::2] & 15) << 4)).astype(np.uint8).tobytes()
    if fmt == "A3I5":
        return (flat | (alpha.reshape(-1).astype(np.uint8) << 5)).astype(np.uint8).tobytes()
    if fmt == "A5I3":
        return (flat | (alpha.reshape(-1).astype(np.uint8) << 3)).astype(np.uint8).tobytes()
    raise SystemExit(f"texture format {fmt} is not supported")


def palette_for(pals, name):
    pal = pals.get(name + "_pl") or max(pals.values(), key=lambda p: len(p.colors))
    cols = [tuple(c) for c in pal.colors]
    flat = []
    for c in cols[:256]:
        flat += [int(v) * 255 // 31 for v in c[:3]]  # BGR555 channels are 0-31
    return pal, flat + [0] * (768 - len(flat))


def load(rom, fid, name):
    texs, pals = locate(rom.files[fid])
    off, ln, t = texs[name]
    idx, alpha = indices(t, bytes(rom.files[fid][off:off + ln]))
    pal, flat = palette_for(pals, name)
    img = Image.fromarray(idx.astype(np.uint8), "P")
    img.putpalette(flat)
    return img, idx.astype(np.uint16), t


def tex_render(rom, fid, name):
    img, idx, _ = load(rom, fid, name)
    return img, idx, None


def export(rom, fid, name, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    img, idx, t = load(rom, fid, name)
    p = out / f"{fid}_{name}.png"
    img.save(p)
    return f"{p}  {t.format.name} {t.width}x{t.height} color0 transparent={t.isColor0Transparent}"


def read_rows():
    if not TSV.exists():
        return {}
    with open(TSV, encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    images = {}
    for r in rows:
        images.setdefault((int(r["ncgr"]), r["part"]), []).append(r)
    return images


def draw(rom=None, only=None):
    """only: file ids or id_texture names to draw (the other PNGs stay as they are)."""
    rom = rom or gfx.rom_files()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    real = gfx.render
    gfx.render = tex_render
    try:
        for (fid, name), rows in read_rows().items():
            if only and str(fid) not in only and f"{fid}_{name}" not in only:
                continue
            img, a = gfx.draw_rows(rom, fid, name, rows)
            img.save(OUTDIR / f"{fid}_{name}.png")
    finally:
        gfx.render = real
    print(f"tex: {len(read_rows())} images in {OUTDIR}")


def patched(rom, fid, name, png):
    """File bytes with the PNG's indices written into texture `name`; same length."""
    f = bytes(rom.files[fid])
    texs, _ = locate(f)
    off, ln, t = texs[name]
    new = np.array(Image.open(png))
    if new.shape != (t.height, t.width):
        raise SystemExit(f"{png}: {new.shape[::-1]} px, texture is {t.width}x{t.height}")
    old, alpha = indices(t, f[off:off + ln])
    if alpha is not None:
        alpha = np.where(new != old, 7 if t.format.name == "A3I5" else 31, alpha)
    data = encode(t, new, alpha)
    assert len(data) == ln
    return f[:off] + data + f[off + ln:]


def apply(rom, writes=None):
    """build.py: write every gfx/out/tex/<file>_<texture>.png back into its model file."""
    n = 0
    for p in sorted(OUTDIR.glob("*.png")):
        fid, name = p.stem.split("_", 1)
        fid = int(fid)
        orig = bytes(rom.files[fid])
        new = patched(rom, fid, name, p)
        assert len(new) == len(orig)
        if writes is not None:
            texs, _ = locate(orig)
            off, ln, _ = texs[name]
            writes.setdefault(f"tex:{fid}", []).append((off, orig[off:off + ln], new[off:off + ln], f"tex:{fid}:{name}"))
        rom.files[fid] = new
        n += 1
    if n:
        print(f"{n} model textures re-imported")


def roundtrip(rom):
    bad = 0
    for fid in sorted({k[0] for k in read_rows()}):
        texs, _ = locate(rom.files[fid])
        f = bytes(rom.files[fid])
        for name, (off, ln, t) in texs.items():
            idx, alpha = indices(t, f[off:off + ln])
            if encode(t, idx, alpha) != f[off:off + ln]:
                print(f"{fid}/{name}: re-encode differs")
                bad += 1
    return bad


def check(rom):
    bad = 0  # the drawn PNGs as they are (run draw first for changed rows)
    for p in sorted(OUTDIR.glob("*.png")):
        fid, name = p.stem.split("_", 1)
        try:
            new = patched(rom, int(fid), name, p)
        except SystemExit as e:
            print(e)
            bad += 1
            continue
        texs, pals = locate(rom.files[int(fid)])
        n = len(palette_for(pals, name)[0].colors)
        if np.array(Image.open(p)).max() >= n:
            print(f"{p.name}: index beyond palette ({n} colours)")
            bad += 1
        assert len(new) == len(rom.files[int(fid)])
    return 1 if bad or roundtrip(rom) else 0


def main(argv):
    if not argv or argv[0] not in ("export", "draw", "check", "roundtrip"):
        print(__doc__)
        return 2
    rom = gfx.rom_files()
    if argv[0] == "export":
        fid = int(argv[1])
        out = ROOT / "work/gfx/tex"
        names = [argv[2]] if len(argv) > 2 and not argv[2].startswith("--") else list(locate(rom.files[fid])[0])
        for n in names:
            print(export(rom, fid, n, out))
        return 0
    if argv[0] == "draw":  # draw [IDS]: comma list of file ids or id_texture names (default all)
        draw(rom, set(argv[1].split(",")) if len(argv) > 1 else None)
        return 0
    if argv[0] == "roundtrip":
        return 1 if roundtrip(rom) else 0
    return check(rom)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
