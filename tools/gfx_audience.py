"""gfx.py for the audience group: the venue cards 617..635 (contest_exp_bg00..09) have no NCLR of their own, so
borrow contest_exp_bg_m.NCLR for the preview (the build re-imports tile indices only, the palette does not matter
there).  Usage: python -X utf8 tools/gfx_audience.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

for _n in range(617, 637, 2):
    gfx.PALETTES[_n] = "Bg/contest_exp_bg_s.NCLR"  # card frame/text colours read right with this one

# Built-in 4x5 pixel capitals (font column "pix4x5"; "pix4x5t" adds an empty sixth row below, which lifts the word
# one pixel in a 12 px rect). The toast buttons (612 c0-c5) have only ~10 px of flat slice between the white crusts,
# so a two-letter half must be <= 10 px wide: Silkscreen-Bold needs 12 and ran into the crust.
_P4 = {
    "N": ("1001", "1101", "1011", "1001", "1001"), "E": ("1111", "1000", "1110", "1000", "1111"),
    "X": ("1001", "1001", "0110", "1001", "1001"), "T": ("1111", "0110", "0110", "0110", "0110"),
    "S": ("0111", "1000", "0110", "0001", "1110"), "A": ("0110", "1001", "1111", "1001", "1001"),
    "P": ("1110", "1001", "1110", "1000", "1000"),
    "W": ("10001", "10001", "10101", "10101", "01010"),
}
# Font "pix7x9": one bold 7x9 letter (2 px strokes) per toast slice, about the height of the old kanji (NEXT = GO).
_P9 = {
    "G": ("0111110", "1111111", "1100011", "1100000", "1100111", "1100111", "1100011", "1111111", "0111110"),
    "O": ("0111110", "1111111", "1100011", "1100011", "1100011", "1100011", "1100011", "1111111", "0111110"),
    # 8x7 bold arrows for the swap toast (">" on the upper left stone, "<" on the lower right stone)
    ">": ("00001000", "00001100", "11111110", "11111111", "11111110", "00001100", "00001000"),
    "<": ("00010000", "00110000", "01111111", "11111111", "01111111", "00110000", "00010000"),
}
_text_mask = gfx.text_mask

# Font column "MochiyOpenE": MochiyPopOne-Regular, but each "e" is redrawn open. At size 12 the font's own 1-bit "e" has
# its mouth shut by the right stem of the row under the crossbar, so a venue banner read "Acad8my". The patch keeps
# the glyph's bounding box (8 rows x 7 columns) and opens the lower right.
_OPEN_E = {
    "12": ["..####.", ".######", "##...##", "#######", "##.....", "##...##", ".######", "..####."],
}


def _open_e_mask(r):
    from PIL import Image, ImageDraw
    f = gfx.font("MochiyPopOne-Regular.ttf", r["size"])
    patch = _OPEN_E.get(str(r["size"]))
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
        if not patch:
            break
        x0 = (width - f.getlength(line)) / 2
        for i, ch in enumerate(line):
            if ch != "e":
                continue
            # The glyph's own pixels: the line up to and including it minus the line up to it (same origin).
            pair = []
            for part in (line[:i + 1], line[:i]):
                t = Image.new("L", mask.size, 0)
                ImageDraw.Draw(t).fontmode = "1"
                dd = ImageDraw.Draw(t)
                dd.fontmode = "1"
                dd.text((x0, 2 + k * lh), part, font=f, fill=255)
                pair.append(np.array(t) > 127)
            own = pair[0] & ~pair[1]
            ys, xs = own.nonzero()
            if not len(xs):
                continue
            top, left = ys.min(), xs.min()
            assert (ys.max() - top + 1, xs.max() - left + 1) == (len(patch), len(patch[0])), "e box changed"
            m[top:ys.max() + 1, left:xs.max() + 1] = [[c == "#" for c in row] for row in patch]
    xscale = float(r.get("xscale") or 1)
    if str(r["font"]) == "MochiyEven":
        # Venue banners: no resampling (a nearest-neighbour squeeze drops columns unevenly, so "Haku o" read as two
        # words); the glyphs stay as drawn and every letter gap becomes the same 1 px (word gap 4 px). xscale unused.
        m = _even_gaps(m)
    elif xscale != 1:
        m = np.array(Image.fromarray(m.astype(np.uint8) * 255).resize(
            (max(1, round(m.shape[1] * xscale)), m.shape[0]), Image.NEAREST)) > 127
    ys, xs = m.nonzero()
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


def _even_gaps(m, letter=1, word=4):
    """Re-space the ink runs (columns separated by an empty column) of a one-line mask: every gap of up to 2
    columns becomes `letter` columns, every wider gap `word` columns."""
    ys, xs = m.nonzero()
    m = m[:, xs.min():xs.max() + 1]
    ink = m.any(axis=0)
    parts, gaps, i = [], [], 0
    while i < len(ink):
        j = i
        while j < len(ink) and ink[j] == ink[i]:
            j += 1
        (parts if ink[i] else gaps).append((i, j))
        i = j
    out = [m[:, a:b] for a, b in parts[:1]]
    for (a, b), (ga, gb) in zip(parts[1:], gaps):
        out.append(np.zeros((m.shape[0], letter if gb - ga <= 2 else word), bool))
        out.append(m[:, a:b])
    return np.hstack(out)


def text_mask(r):
    if str(r.get("font")) in ("MochiyOpenE", "MochiyEven"):
        return _open_e_mask(r)
    if str(r.get("font")) == "pix7x9":
        cols = []
        for ch in r["text"].upper():
            g = np.array([[c == "1" for c in row] for row in _P9[ch]], bool)
            cols += [g, np.zeros((g.shape[0], 1), bool)]
        m = np.hstack(cols[:-1])
        rot = int(r.get("rot") or 0)
        return np.rot90(m, -(rot // 90)) if rot else m
    if not str(r.get("font")).startswith("pix4x5"):
        return _text_mask(r)
    cols = []
    for ch in r["text"].upper():
        g = np.array([[c == "1" for c in row] for row in _P4[ch]], bool)
        cols += [g, np.zeros((5, 1), bool)]
    m = np.hstack(cols[:-1])
    if r["font"].endswith("t"):
        m = np.vstack([m, np.zeros((1, m.shape[1]), bool)])
    rot = int(r.get("rot") or 0)
    return np.rot90(m, -(rot // 90)) if rot else m


gfx.text_mask = text_mask

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
