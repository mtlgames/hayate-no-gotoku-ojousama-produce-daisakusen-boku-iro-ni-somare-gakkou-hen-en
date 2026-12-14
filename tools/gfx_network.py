"""tools/gfx.py plus the inpainting the plain generator lacks (groups network, setup, tutorial, crests_env).

    python -X utf8 tools/gfx_network.py draw|check GROUP

Extra `fill` values for a row's rect (all others as in gfx.py):
  ey    every column of the rect takes the pixel just above/below it (exported image y), i.e. a band plate whose
        stripes run along the text of a sideways (rot 90) label is continued under the new text
  ex    the same along x (upright art)
  ep    like ey but only where the neighbour is not transparent (leaves 0 where the plate has an end)
Extra `xscale` value `fit`: squeeze the text just enough to fit the rect along the reading direction
(never wider than 1); a number is still honoured and also capped by the fit.
The palettes the stem rule misses are added below (the build needs the same entries in gfx.PALETTES).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402  (fill "ink:a,b,c[:dN]" erases lettering and inpaints; palette-row remap of BG art)

PALETTES = {
    227: "Bg/adv_tut_s.NCLR", 229: "Bg/adv_tut_s.NCLR", 231: "Bg/adv_tut_s.NCLR", 233: "Bg/adv_tut_s.NCLR",
    235: "Bg/adv_tut_s.NCLR", 237: "Bg/adv_tut_s.NCLR", 239: "Bg/adv_tut_s.NCLR",
}
gfx.PALETTES.update({k: v for k, v in PALETTES.items() if k not in gfx.PALETTES})


def _fill(a, x, y, w, h, mode):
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


def _mask(r, rect):
    """gfx.text_mask with the `fit` squeeze (reading direction = rect height when rot 90, else width)."""
    xs = str(r.get("xscale") or "1")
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
        if r.get("base") not in (None, "", "-"):
            # 'under' and 'cN:row' as in gfx.py: delegate by drawing a text-less row.
            _, a = _orig(rom, ncgr, part, [dict(r, text="", fill="-", rect="0,0,1,1")])
        x, y, w, h = map(int, r["rect"].split(","))
        if str(r["fill"]).startswith("ink:"):
            a = gfx_plate.erase(a, r["rect"], r["fill"])
        elif r["fill"] in ("ey", "ex", "ep"):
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
