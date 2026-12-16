"""tools/gfx.py plus the inpainting the plain generator lacks (groups network, setup, tutorial, crests_env).

    python -X utf8 tools/gfx_network.py draw|check GROUP

Extra `fill` values for a row's rect (all others as in gfx.py):
  ey    every column of the rect takes the pixel just above/below it (exported image y), i.e. a band plate whose
        stripes run along the text of a sideways (rot 90) label is continued under the new text
  ex    the same along x (upright art)
  eyt   use only the upper neighbour when the lower one lies outside the visible screen
  ep    like ey but only where the neighbour is not transparent (leaves 0 where the plate has an end)
Extra `xscale` value `fit`: squeeze the text just enough to fit the rect along the reading direction
(never wider than 1); a number is still honoured and also capped by the fit.
The palettes the stem rule misses are added below (the build needs the same entries in gfx.PALETTES).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_cg_env  # noqa: E402,F401  native 3x5 capitals next to variable-width numbers
import gfx_plate  # noqa: E402  (fill "ink:a,b,c[:dN]" erases lettering and inpaints; palette-row remap of BG art)

PALETTES = {
    227: "Bg/adv_tut_s.NCLR", 229: "Bg/adv_tut_s.NCLR", 231: "Bg/adv_tut_s.NCLR", 233: "Bg/adv_tut_s.NCLR",
    235: "Bg/adv_tut_s.NCLR", 237: "Bg/adv_tut_s.NCLR", 239: "Bg/adv_tut_s.NCLR",
}
gfx.PALETTES.update({k: v for k, v in PALETTES.items() if k not in gfx.PALETTES})


def _fill(a, x, y, w, h, mode):
    if mode == "eyt":
        a[y:y + h, x:x + w] = a[y - 1, x:x + w]
        return
    if mode in ("ey", "ep"):
        for xx in range(x, x + w):
            top = a[y - 1, xx] if y > 0 else 0
            bot = a[y + h, xx] if y + h < a.shape[0] else 0
            for k, yy in enumerate(range(y, y + h)):
                v = top if k < h / 2 else bot
                if mode == "ep" and v == 0:
                    continue
                a[yy, xx] = v
                if mode == "ep" and v == 0:
                    a[yy, xx] = 0
    elif mode == "ex":
        for yy in range(y, y + h):
            left = a[yy, x - 1] if x > 0 else 0
            right = a[yy, x + w] if x + w < a.shape[1] else 0
            for k, xx in enumerate(range(x, x + w)):
                a[yy, xx] = left if k < w / 2 else right


#   flat:V:a,b,c  every pixel of the rect with palette index a, b or c becomes V (a plate with a flat body)
def _erase_col(a, rect, spec):
    """fill "col:a,b,c[:dN]": like gfx_plate's `ink:` (palette indices a,b,c in the rect, grown by N), but each
    erased pixel takes the nearest kept pixel of its own column (stripes that run along the text stay straight);
    columns with nothing kept fall back to the plate inpaint."""
    x, y, w, h = rect
    parts = spec[4:].split(":")
    idxs = [int(v) for v in parts[0].split(",")]
    grow = int(parts[1][1:]) if len(parts) > 1 else 0
    mask = np.zeros(a.shape, bool)
    mask[y:y + h, x:x + w] = np.isin(a[y:y + h, x:x + w], idxs)
    for _ in range(grow):
        g = mask.copy()
        g[1:] |= mask[:-1]; g[:-1] |= mask[1:]; g[:, 1:] |= mask[:, :-1]; g[:, :-1] |= mask[:, 1:]
        mask = np.zeros(a.shape, bool)
        mask[y:y + h, x:x + w] = g[y:y + h, x:x + w]
    out = a.copy()
    rest = np.zeros(a.shape, bool)
    for xx in range(x, x + w):
        keep = [yy for yy in range(y, y + h) if not mask[yy, xx]]
        for yy in range(y, y + h):
            if mask[yy, xx]:
                if keep:
                    out[yy, xx] = a[min(keep, key=lambda k: abs(k - yy)), xx]
                else:
                    rest[yy, xx] = True
    return gfx_plate.inpaint(out, rest) if rest.any() else out


def _without_row(rom, ncgr, part, row):
    """base "rm:N": the cell as drawn by every OAM tile except those using palette row N (4 bpp art whose lettering
    is a layer of its own tiles over a plate): erasing the lettering = leaving that layer empty."""
    f = rom.files[ncgr]
    t = gfx.tiles(f)
    blocks, w, h = gfx.layout(rom, ncgr, part)
    canvas = np.zeros((h, w), np.int32)
    shallow = not gfx.deep(f)
    for x, y, tile, hf, vf, pal in blocks:
        if pal == row or tile >= len(t):
            continue
        px = t[tile][:, ::-1] if hf else t[tile]
        px = px[::-1] if vf else px
        val = px.astype(np.int32) + (pal * 16 if shallow else 0)
        canvas[y:y + 8, x:x + 8][px != 0] = val[px != 0]
    return canvas


#   base rm:N[:x,y,w,h]  rebuild the cell without the tiles of palette row N (the lettering layer), see
#                        _without_row; the optional rect keeps its original pixels (an icon in the same row)
def _drop_cols(m, width):
    """Squeeze a mask to `width` columns by dropping the columns that differ least from their left neighbour (a
    stroke drawn 2 px wide shrinks to 1; letter gaps and one-pixel stems stay), not by a nearest-neighbour resize."""
    cols = [m[:, k].copy() for k in range(m.shape[1])]
    last = -99
    while len(cols) > width:
        best = None
        for k in range(1, len(cols)):
            if not cols[k].any():
                continue
            if k + 1 < len(cols) and not cols[k - 1].any() and not cols[k + 1].any():
                continue
            cost = int((cols[k] != cols[k - 1]).sum()) * 4 + (2 if abs(k - last) < 3 else 0)
            if best is None or cost < best[0]:
                best = (cost, k)
        if best is None:
            break
        del cols[best[1]]
        last = best[1]
    return np.stack(cols, axis=1)


def _gap_mask(r, room, gap, cols=False):
    """Text (lines split by \\n) with a fixed gap of `gap` px between the words: the words are drawn on a common
    baseline, squeezed (never wider than 1, one factor for all lines) so the longest line of words + gaps fills `room`,
    then joined. (A plain squeeze shrinks the word spaces with the letters, and the outline eats what is left.)"""
    f = gfx.font(r["font"], r["size"])
    lh = max(f.getbbox("Ag")[3], 1)
    lead = int(r.get("leading") or 0)
    lines = []
    for line in r["text"].replace("\\n", "\n").split("\n"):
        words = []
        for wd in line.split():
            im = Image.new("L", (int(f.getlength(wd)) + 8 + 2 * int(float(r["size"])), lh + 8), 0)
            d = ImageDraw.Draw(im)
            d.fontmode = "1"
            d.text((4, 2), wd, font=f, fill=255)
            m = np.array(im) > 127
            xs = np.nonzero(m.any(axis=0))[0]
            words.append(m[:, xs.min():xs.max() + 1])
        lines.append(words)
    # one squeeze for every line, set by the line that needs most
    scale = min(1.0, max(min((room - (len(ws) - 1) * gap) / sum(w.shape[1] for w in ws) for ws in lines), 0.3))
    built = []
    for words in lines:
        parts = []
        for k, w in enumerate(words):
            if scale != 1 and cols:
                w = _drop_cols(w, max(1, round(w.shape[1] * scale)))
            elif scale != 1:
                w = np.array(Image.fromarray(w.astype(np.uint8) * 255).resize(
                    (max(1, round(w.shape[1] * scale)), w.shape[0]), Image.NEAREST)) > 127
            if k:
                parts.append(np.zeros((w.shape[0], gap), bool))
            parts.append(w)
        built.append(np.concatenate(parts, axis=1))
    width = max(b.shape[1] for b in built)
    pitch = lh + lead
    m = np.zeros((pitch * (len(built) - 1) + lh + 8, width), bool)
    for k, b in enumerate(built):  # lines centred on each other
        x0 = (width - b.shape[1]) // 2
        m[k * pitch:k * pitch + b.shape[0], x0:x0 + b.shape[1]] |= b
    ys, xs = m.nonzero()
    return m[ys.min():ys.max() + 1, :]


def _mask(r, rect):
    """gfx.text_mask with the `fit` squeeze (reading direction = rect height when rot 90, else width).
    xscale `fitgN` = `fit` with a fixed N px gap between the words (_gap_mask, nearest-neighbour squeeze per word);
    `colgN` the same but squeezing by dropping the least distinct columns (_drop_cols)."""
    xs = str(r.get("xscale") or "1")
    if xs.startswith(("fitg", "colg")):
        rot = int(r.get("rot") or 0)
        x, y, w, h = rect
        room = (h if rot else w) - 2 * (1 if r.get("outline") not in (None, "", "-") else 0) \
            - 2 * (1 if r.get("outline2") not in (None, "", "-") else 0)
        m = _gap_mask(r, room, int(xs[4:]), cols=xs.startswith("colg"))
        return np.rot90(m, -(rot // 90)) if rot else m
    rr = dict(r)
    rr["xscale"] = "1" if xs == "fit" else xs
    m = gfx.text_mask(dict(rr, rot=0))
    if m is None:
        return None
    rot = int(r.get("rot") or 0)
    x, y, w, h = rect
    room = (h if rot else w) - 2 * (1 if r.get("outline") not in (None, "", "-") else 0) \
        - 2 * (1 if r.get("outline2") not in (None, "", "-") else 0)
    scale = 1.0
    if xs != "fit":
        scale = float(xs)
    if m.shape[1] * scale > room:
        scale = max(room / m.shape[1], 0.3)
    if scale != 1:
        im = Image.fromarray(m.astype(np.uint8) * 255)
        m = np.array(im.resize((max(1, round(m.shape[1] * scale)), m.shape[0]), Image.NEAREST)) > 127
    return np.rot90(m, -(rot // 90)) if rot else m


def draw_rows(rom, ncgr, part, rows):
    img, idx, _ = gfx.render(rom, ncgr, part)
    a = idx.copy()
    for r in rows:
        if str(r.get("base")).startswith("rm:"):
            spec = r["base"][3:].split(":")
            a = _without_row(rom, ncgr, part, int(spec[0]))
            if len(spec) > 1:  # "rm:N:x,y,w,h": that rect keeps its original pixels (an icon in the same palette row)
                rx, ry, rw, rh = map(int, spec[1].split(","))
                a[ry:ry + rh, rx:rx + rw] = idx[ry:ry + rh, rx:rx + rw]
        elif r.get("base") not in (None, "", "-"):
            # 'under' and 'cN:row' as in gfx.py: delegate by drawing a text-less row.
            _, a = _orig(rom, ncgr, part, [dict(r, text="", fill="-", rect="0,0,1,1")])
        x, y, w, h = map(int, r["rect"].split(","))
        if str(r["fill"]).startswith("flat:"):
            _, v, spec = r["fill"].split(":")
            sub = a[y:y + h, x:x + w]
            sub[np.isin(sub, [int(t) for t in spec.split(",")])] = int(v)
        elif str(r["fill"]).startswith("col:"):
            a = _erase_col(a, (x, y, w, h), r["fill"])
        elif str(r["fill"]).startswith("ink:"):
            a = gfx_plate.erase(a, r["rect"], r["fill"])
        elif r["fill"] in ("ey", "ex", "ep", "eyt"):
            _fill(a, x, y, w, h, r["fill"])
        elif r["fill"] == "auto":
            border = np.concatenate([a[y, x:x+w], a[y+h-1, x:x+w], a[y:y+h, x], a[y:y+h, x+w-1]])
            a[y:y+h, x:x+w] = int(np.bincount(border).argmax())
        elif r["fill"] not in ("-", ""):
            a[y:y+h, x:x+w] = int(r["fill"])
        m = _mask(r, (x, y, w, h)) if r["text"] else None
        if m is None:
            continue
        gh, gw = m.shape
        ox = {"l": x + 1, "c": x + (w - gw) // 2, "r": x + w - gw - 1}.get(r.get("align") or "c", x + (w - gw) // 2)
        oy = y + (h - gh) // 2
        for key, radius in (("outline2", 2), ("outline", 1)):
            if r.get(key) not in (None, "", "-"):
                o = int(r[key])
                for dy in range(-radius, radius + 1):
                    for dx in range(-radius, radius + 1):
                        if abs(dx) + abs(dy) > radius + (radius > 1):
                            continue
                        y0, x0 = oy + dy, ox + dx
                        sub = a[max(y0, 0):y0 + gh, max(x0, 0):x0 + gw]
                        mm = m[max(-y0, 0):, max(-x0, 0):][:sub.shape[0], :sub.shape[1]]
                        sub[mm] = o
        sub = a[oy:oy + gh, ox:ox + gw]
        sub[m[:sub.shape[0], :sub.shape[1]]] = int(r["ink"])
    if not part.startswith("c"):
        a = gfx_plate.remap_rows(rom, ncgr, part, a)
    out = Image.fromarray((a % 256).astype(np.uint8), "P")
    out.putpalette(img.getpalette())
    return out, a


_orig = gfx.draw_rows
gfx.draw_rows = draw_rows

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
