"""Ending credits cards: tools/gfx.py plus a segmenter that writes gfx/ending.tsv for the text-only credit pages.

    python -X utf8 tools/gfx_ending.py segments        list the Japanese text segments of every credit page
    python -X utf8 tools/gfx_ending.py tsv             write gfx/ending.tsv (credit pages from ENGLISH below + the curtains)
    python -X utf8 tools/gfx_ending.py export|draw|check ...   (same arguments as tools/gfx.py)

Credit pages are 128x192 blocks of white 1 px kana on black, stored sideways. Screen -> bank pairing (the
survey's owner column is wrong for many of them) was found by rendering each screen with every bank; BANK below.
The build's own `gfx.apply` renders BG screens to compare them, so PALETTES must also live in gfx.PALETTES
(shared code) before the build can import the group; see the agent report.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

PALETTES = {n: "Bg/end_bg.NCLR" for n in (
    894, 896, 897, 899, 901, 903, 905, 907, 909, 912, 914, 916, 917, 919, 921, 923, 925, 927, 929, 931, 933, 935,
    936, 939, 942)}
gfx.PALETTES.update(PALETTES)

BANK = {893: 894, 895: 894, 898: 897, 900: 894, 902: 901, 904: 899, 906: 901, 908: 896, 910: 909, 911: 905, 913: 896,
        915: 905, 918: 914, 920: 903, 922: 903, 924: 903, 926: 917, 928: 931, 930: 917, 932: 907, 934: 921, 937: 921,
        938: 907, 940: 925, 941: 912, 943: 925, 944: 929, 946: 929, 947: 916, 948: 933, 949: 916, 950: 933, 951: 919,
        952: 936, 953: 919, 954: 936, 955: 923, 956: 939, 957: 923, 958: 939, 959: 927, 960: 942, 961: 935}

FONT = "Silkscreen-Regular.ttf"
SIZE = 8


def screen_image(rom, screen, bank):
    """Index image (palette row * 16 + colour) of a screen drawn with a bank, as tools/gfx.py renders it."""
    blocks, w, h = gfx.blocks_bg(rom.files[screen])
    t = gfx.tiles(rom.files[bank])
    idx = np.zeros((h, w), np.uint16)
    for x, y, tile, hf, vf, pal in blocks:
        if tile >= len(t):
            continue
        px = t[tile]
        px = px[:, ::-1] if hf else px
        px = px[::-1] if vf else px
        idx[y:y+8, x:x+8] = px.astype(np.uint16) + pal * 16
    return idx


def upright(idx):
    """Rotate the stored image to reading orientation and keep the 192x128 text block (rows 128..255)."""
    up = np.rot90(idx, 1)  # counter-clockwise 90
    return up[128:, :] if False else up[:, :]


def segments(idx):
    """[(u0, v0, u1, v1)] text segments in reading coordinates (u = column 0..191, v = row 0..127)."""
    up = np.rot90(idx, 1)[128:256, :]  # 128 rows x 192 columns
    ink = (up % 16) == 2
    rows = ink.any(axis=1)
    bands = []
    v = 0
    while v < len(rows):
        if rows[v]:
            s = v
            while v < len(rows) and (rows[v] or (v + 1 < len(rows) and rows[v + 1] and v - s < 3 and False)):
                v += 1
            bands.append([s, v - 1])
        v += 1
    # merge bands closer than 2 px (accents of the same line)
    merged = []
    for b in bands:
        if merged and b[0] - merged[-1][1] <= 2:
            merged[-1][1] = b[1]
        else:
            merged.append(b)
    out = []
    for s, e in merged:
        cols = ink[s:e + 1].any(axis=0)
        u = 0
        segs = []
        while u < len(cols):
            if cols[u]:
                a = u
                gap = 0
                while u < len(cols) and gap < 14:
                    gap = 0 if cols[u] else gap + 1
                    u += 1
                segs.append((a, u - gap - 1))
            u += 1
        for a, b in segs:
            out.append((a, s, b, e))
    return out, up


_draw_rows = gfx.draw_rows


def _one_row_per_tile(rom, ncgr, part, rows):
    """Some pages (923 s957) hold solid black tiles in palette row 10 (175) beside the row-14 black (239). A tile can
    only use one palette row, so a block the lettering or the clear rect touched that mixes them becomes all row 14."""
    img, a = _draw_rows(rom, ncgr, part, rows)
    a = a.copy()
    h, w = a.shape
    for y in range(0, h, 8):
        for x in range(0, w, 8):
            blk = a[y:y+8, x:x+8]
            if (blk // 16 != 14).any() and (blk == 175).any() and not (blk == 175).all():
                blk[blk == 175] = 239
    img = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
    img.putpalette(_draw_rows_pal(rom, ncgr, part))
    return img, a


def _draw_rows_pal(rom, ncgr, part):
    return gfx.render(rom, ncgr, part)[0].getpalette()


gfx.draw_rows = _one_row_per_tile

INK, BG = 14 * 16 + 2, 14 * 16 + 15
L, R, C = "l", "r", "c"
# Pages whose names are indented less than the Japanese (the English names are wider, so a two-column page needs the
# room for a clear column gap): screen -> max indent of the L names from the left column start.
INDENT = {937: 6, 954: 0}
# An item may carry a 4th element, a dict: "start" = first column of the line, "row" = tile row (8 px) the line sits in
# (instead of the row nearest the Japanese), used to keep a wrapped line and the next block clear of each other.
# screen -> (left column start, right column start, items). An item is (segment index | (u0, v0, u1, v1), text[, align]);
# align l = start at the segment's left edge (or the column start), r = start at the right column, c = centre on it.
# Segment order is the one `segments` prints (reading order, band by band). "" clears a segment.
ENGLISH = {
    893: (None, None, [(0, "Hayate the Combat Butler!", C), (1, "Operation Ojousama Produce", C), (2, "Take On My Colors!", C), (3, "School Edition", C)]),
    895: (None, None, [(0, "Hayate the Combat Butler!", C), (1, "Operation Ojousama Produce", C), (2, "Take On My Colors!", C), (3, "Mansion Edition", C)]),
    898: (None, None, [((30, 38, 162, 74), "Original Work: Kenjiro Hata\n(Serialized in\nWeekly Shonen Sunday\n'Hayate the Combat Butler!')", C)]),
    900: (None, None, [((30, 38, 162, 74), "Original Work: Kenjiro Hata\n(Serialized in\nWeekly Shonen Sunday\n'Hayate the Combat Butler!')", C)]),
    904: (8, 104, [(0, "Ayumu Nishizawa"), (1, "Mikako Takahashi", R), (2, "Yukiji Katsura"), (3, "Hitomi Nabatame", R), (4, "Izumi Segawa"), (5, "Sayuri Yahagi", R)]),
    906: (8, 108, [((13, 20, 162, 40), ""), ((8, 20, 100, 28), "Hayate Ayasaki"), ((8, 32, 100, 40), "Hermione Ayasaki"), ((104, 26, 190, 34), "Ryoko Shiraishi", L, {"start": 108}),
                    (1, "Nagi Sanzenin"), (2, "Rie Kugimiya", R), (3, "Maria"), (4, "Rie Tanaka", R), (5, "Hinagiku Katsura"), (6, "Shizuka Ito", R)]),
    908: (8, 114, [(0, "Isumi Saginomiya"), (1, "Miyu Matsuki", R), (2, "Sakuya Aizawa"), (3, "Kana Ueda", R), (4, "Wataru Tachibana"), (5, "Marina Inoue", R), (6, "Saki Kijima"), (7, "Saki Nakajima", R)]),
    910: (8, 114, [(0, "Isumi Saginomiya"), (1, "Miyu Matsuki", R), (2, "Sakuya Aizawa"), (3, "Kana Ueda", R), (4, "Wataru Tachibana"), (5, "Marina Inoue", R), (6, "Saki Kijima"), (7, "Saki Nakajima", R),
                    (8, "Miki Hanabishi"), (9, "Eri Nakao", R), (10, "Risa Asakaze"), (11, "Masumi Asano", R)]),
    911: (8, 104, [(0, "Ayumu Nishizawa"), (1, "Mikako Takahashi", R), (2, "Yukiji Katsura"), (3, "Hitomi Nabatame", R), (4, "Izumi Segawa"), (5, "Sayuri Yahagi", R),
                    (6, "Miki Hanabishi"), (7, "Eri Nakao", R), (8, "Risa Asakaze"), (9, "Masumi Asano", R)]),
    913: (8, 104, [(0, "Klaus"), (1, "Kenta Miyake", R), (2, "Kotetsu"), (3, "Go Shinomiya", R), (4, "Tama"), (5, "Jurota Kosugi", R), (6, "Announcer (NR)"), (7, "Norio Wakamoto", R)]),
    918: (8, 118, [(0, "Planning Unit"), (1, "Planning"), (2, "Hidenori Abe"), (3, "Hiroe Aoki", R), (4, "Madoka Kusunoki"), (5, "Yuri Tamai", R), (6, "Munehiro Tada")]),
    920: (None, None, [(0, "Scenario"), (1, "Daisuke Iwasaki"), (2, "Madoka Kusunoki")]),
    922: (22, 108, [(0, "Mai Nakano"), (1, "Utajima", R), (2, "Seiko Takagi"), (3, "Shiki Kamiya", R), (4, "Ayari Morita"), (5, "Rio Izumi", R)]),
    924: (22, 110, [(0, "Kai Kurokawa"), (1, "Kentaro Imai", R), (2, "Tatsuya Ota"), (3, "Rei Kobata", R), (4, "Tsurayuki Ogi")]),
    926: (None, None, [(0, "Program Unit"), (1, "Main Program"), (2, "Taku Katayama")]),
    928: (None, None, [(0, "System Program"), (1, "Noriyuki Igarashi"), (2, "Masakatsu Endo"), (3, "Kazuhiko Shintani")]),
    930: (None, None, [(0, "Design Unit"), (1, "Designer Management"), (2, "Yoichiro Shimazaki"), (3, "2D Chief Designer"), (4, "Shoji Nakayama")]),
    932: (None, None, [(0, "2D Designer"), (1, "Mai Katagiri"), (2, "Eri Kikuchi"), (3, "Daisuke Nakagawa"), (4, "Yuki Yuura")]),
    934: (None, None, [(0, "Background Designer"), (1, "Chie Nakajima"), (2, "Koji Aoki"), (3, "Masafumi Yamamoto"), (4, "Toshihiko Yamamoto")]),
    937: (4, 109, [(0, "3D Chief Designer"), (1, "Jun Takano"), (2, "3D Designer"), (3, "Takashi Kiume"), (4, "Chika Yamakawa", R), (5, "Shintaro Hayashi"), (6, "Takahiro Suzuki", R)]),
    938: (None, None, [(0, "Motion Designer"), (1, "Mana Ashida"), (2, "Natsuki Kato")]),
    940: (4, 112, [(0, "Tsuyoshi Nagai"), (1, "Hiroyuki Honda", R), (2, "Koji Iwase"), (3, "Ryo Anahara", R), (4, "Masahiro Mizobuchi"), (5, "Naoko Ohara", R), (6, "Wataru Murata"), (7, "Manami Ito", R)]),
    941: (None, None, [(0, "Keiko Furukawa"), (1, "Yuko Murakami"), (2, "Ryosuke Fukuchi")]),
    943: (None, None, [(0, "Motion Capture"), (1, "Kosuke Chiba"), (2, "Yoko Tabata"), (3, "Motohiko Yoshimura"), (4, "Hiroki Inazuka")]),
    944: (None, None, [(0, "Motion Actor"), (1, "Yumiko Okuda"), (2, "Rena Kaibara")]),
    946: (None, None, [(0, "Sound Unit"), (1, "Chief Sound Producer"), (2, "Hideyuki Suzuki"), (3, "Sound Producer"), (4, "Ayumu Kashiwazaki")]),
    947: (None, None, [(0, "Sound Director"), (1, "Nobuyuki Yasurina"), (2, "Sound Program"), (3, "Tsutomu Watanabe"), (4, "Sound Composer"), (5, "Hideaki Kuroda")]),
    948: (None, None, [(0, "Product Design"), (1, "Kenko Yonedo")]),
    949: (None, None, [(0, "Promotion"), (1, "Tomomi Yamamiya"), (2, "Akira Naito"), (3, "Yuka Yamashita"), (4, "Minako Yokoikawa"), (5, "Hirotsugu Ueno")]),
    950: (None, None, [(0, "WEB Production"), (1, "Nobuyuki Sasaki"), (2, "Masayuki Sanada"), (3, "Mariko Kamiya"), (4, "Hiroyuki Watanabe")]),
    951: (None, None, [(0, "Debug"), (1, "KDE-J PSC- Monitoring Center"), (2, "Akiko Utashiro"), (3, "Yuichi Yada")]),
    952: (None, None, [(0, "Production Cooperation"), (1, "Shogakukan Inc."), (2, "Shogakukan Production Co., Ltd."), (3, "SynergySP Ltd."), (4, "81 Produce Co., Ltd."), (5, "HALF H.P STUDIO Inc.")]),
    953: (None, None, [(0, "REMIC Ltd."), (1, "Edge Works Inc."), (2, "Nippon Create Co., Ltd."), (3, "D.A.G Inc."), (4, "Dynamo Pictures Inc.", L, {"row": 10}), (5, "Stardus 21 Ltd.", L, {"row": 12})]),
    # 954+955 are one four-column page (two 192 px screens side by side): the column gaps are 13 / 12 / 12 px (955 col 3
    # starts at 4, col 4 at 108), so column 2 starts at 100 and column 1 at 4 (INDENT 0) to keep "Yasuhiro Higuchi" and
    # "Jyunmu Fukushima" from reading as one name (a word space is 5 px).
    954: (4, 100, [(0, "Special Thanks"), ((19, 27, 190, 46), "Takashi Kumagai (Weekly Shonen", L, {"start": 4, "row": 3}),
                    ((19, 27, 190, 46), "Sunday Editorial Dept.)", L, {"start": 4, "row": 4}),
                    (2, "Naohiko Furuichi"), (3, "Yasuhiro Higuchi", R), (4, "Shinya Yatsugi"), (5, "Asako Takano", R), (6, "Tomoki Hasegawa"), (7, "Ayako Minagawa", R), (8, "Kei Kondo"), (9, "Chikako Uemoto", R)]),
    955: (4, 108, [(0, "Nobuhiro Sawabe"), (1, "Takao Yamagishi", R), (2, "Jyunmu Fukushima"), (3, "Tomoshi Omotani", R), (4, "Taku Hashimoto"), (5, "Tomihiko Arizumi", R), (6, "Kazutoshi Sugai")]),
    956: (None, None, [(0, "Supervision"), (1, "Weekly Shonen Sunday\nEditorial Dept.")]),
    957: (None, None, [(0, "Production Manager"), (1, "Tomomi Osawa"), (2, "Director"), (3, "Daisuke Iwasaki"), (4, "Chief Director"), (5, "Takuro Eika")]),
    958: (None, None, [(0, "Assistant Producer"), (1, "Shin Murato"), (2, "Producer"), (3, "Hideki Hayakawa"), (4, "Executive Producer"), (5, "Katsunori Okita")]),
    959: (None, None, [(0, "Production / Copyright", "s"), (1, "Konami Digital Entertainment\nCo., Ltd.", "s")]),
    961: (None, None, [(0, "Animation Planet"), (1, "Studio Gash"), (2, "Taikan Anime"), (3, "Kusara"), (4, "Hunex Inc.")]),
}
ENGLISH[960] = (16, 110, [((13, 12, 119, 20), "Event Graphics"), (1, "Yuzo Hirata"), (2, "Shoko Nishigaki", R), (3, "Nozomu Fujii"), (4, "Nozomi Goto", R), (5, "Takashi Igari"), (6, "Miyuki Mizumaki", R),
                          (7, "Hiroaki Miyata"), (8, "Masahiro Goto", R), (9, "Kikuko Sadakata"), (10, "Takeshi Kikuchi", R)])


def tsv_rows(rom):
    """Rows (clear rows first, then lettering) for every credit page; fails loudly if a line does not fit."""
    rows = []
    for screen, (lcol, rcol, items) in sorted(ENGLISH.items()):
        bank = BANK[screen]
        idx = screen_image(rom, screen, bank)
        segs, _ = segments(idx)
        clears, draws = [], []
        for item in items:
            where, text = item[0], item[1]
            align = item[2] if len(item) > 2 else L
            u0, v0, u1, v1 = segs[where] if isinstance(where, int) else where
            pad = 1 if isinstance(where, int) else 0
            clears.append((u0 - pad, v0 - pad, u1 + pad, v1 + pad))
            if not text:
                continue
            opts = item[3] if len(item) > 3 else {}
            start = u0
            if align == L and lcol is not None and isinstance(where, int):
                start = lcol + min(u0 - min(segs[i[0]][0] for i in items if isinstance(i[0], int) and segs[i[0]][0] < 80),
                                   INDENT.get(screen, 999))
            if align == R:
                start = rcol
            start = opts.get("start", start)
            row = {"text": text.replace("\n", "\\n"), "font": FONT, "size": SIZE, "ink": INK, "outline": "-", "outline2": "-",
                   "fill": "-", "align": "c", "xscale": "1", "rot": "90", "base": "-", "leading": "2"}
            n = text.count("\n") + 1
            tv0, tv1 = v0, v1
            if align != C:
                # Snap lines into whole 8 px tile rows (cap height 5, pitch 8): every tile row then holds one line,
                # which halves the distinct tiles the page needs (the importer has to give each its own tile).
                row["leading"] = "-1" if n > 1 else "0"
                span = 8 * (n - 1) + 5
                r0 = round(((v0 + v1) / 2 - span / 2 - 2) / 8)
                tv0 = 8 * opts.get("row", r0) + 2
                tv1 = tv0 + span - 1
            m = gfx.text_mask(row)
            length, height = m.shape  # rotated: rows run along the text
            if align in (C, "s"):  # "s": centred along the line, but snapped into whole tile rows like L/R
                start = (u0 + u1 + 1 - length) // 2
            if start + length > 192:
                raise SystemExit(f"{screen}: '{text}' is {length}px at {start}: past the page edge")
            draws.append((start, tv0, length, tv1 - tv0 + 1, row))
        for i, (s1, t1, l1, h1, r1) in enumerate(draws):
            for s2, t2, l2, h2, r2 in draws[i + 1:]:
                if t1 < t2 + h2 and t2 < t1 + h1 and s1 < s2 + l2 + 2 and s2 < s1 + l1 + 2:
                    raise SystemExit(f"{screen}: '{r1['text']}' and '{r2['text']}' touch")
        # clear rows first (empty text), then the lettering
        for u0, v0, u1, v1 in clears:
            rows.append((screen, BANK[screen], (127 - v1, u0, v1 - v0 + 1, u1 - u0 + 1), "", BG))
        for start, v0, length, hh, row in draws:
            rows.append((screen, BANK[screen], (127 - (v0 + hh - 1), start, hh, length), row, None))
    return rows


def write_tsv():
    rom = gfx.rom_files()
    head = "ncgr\tpart\trect\ttext\tfont\tsize\tink\toutline\toutline2\tfill\talign\txscale\trot\tbase\tleading"
    out = [head]
    for screen, bank, rect, row, fill in tsv_rows(rom):
        r = ",".join(map(str, rect))
        if fill is not None:
            out.append(f"{bank}\ts{screen}\t{r}\t\t{FONT}\t{SIZE}\t{INK}\t-\t-\t{fill}\tc\t1\t90\t-\t0")
        else:
            out.append(f"{bank}\ts{screen}\t{r}\t{row['text']}\t{FONT}\t{SIZE}\t{INK}\t-\t-\t-\tc\t1\t90\t-\t{row['leading']}")
    extra = Path(__file__).resolve().parents[1] / "work/gfx/ending_extra.tsv"
    if extra.is_file():
        out += extra.read_text("utf8").splitlines()
    path = Path(__file__).resolve().parents[1] / "gfx/ending.tsv"
    path.write_text("\n".join(out) + "\n", encoding="utf8", newline="\n")
    print(path, len(out) - 1, "rows")


CURTAIN = {"s891": "THE", "s892": "END"}  # おし / まい on the two screens


def draw_curtains(rom):
    """The yellow おしまい on the stage curtain: wipe the glyphs by copying the curtain texture along the stripes
    (the stripes run along x, so each row is repeated from just outside the lettering), then letter the English."""
    out = gfx.GFX / "out" / "ending"
    out.mkdir(parents=True, exist_ok=True)
    for part, word in CURTAIN.items():
        img, idx, _ = gfx.render(rom, 890, part)
        # This 512x192 NSCR is loaded as consecutive 256px-wide rows.
        # Its left/right half-rows are even/odd tile rows
        # of the same screen, not duplicates. Work in display coordinates.
        screen = idx.reshape(-1, 8, 2, 256).transpose(0, 2, 1, 3).reshape(-1, 256).copy()
        screen[:192, 117:170] = screen[:192, 114:115]
        row = {"text": word, "font": "MochiyPopOne-Regular.ttf", "size": "46", "xscale": "1.18", "rot": "90", "leading": "0"}
        m = gfx.text_mask(row)
        gh, gw = m.shape
        ox, oy = 119 + (48 - gw) // 2, (192 - gh) // 2
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                sub = screen[oy + dy:oy + dy + gh, ox + dx:ox + dx + gw]
                sub[m] = 201
        screen[oy:oy + gh, ox:ox + gw][m] = 204
        a = screen.reshape(-1, 2, 8, 256).transpose(0, 2, 1, 3).reshape(idx.shape)
        for x, y, tile, hf, vf, pal in gfx.layout(rom, 890, part)[0]:  # every tile may only use its own palette row
            blk = a[y:y+8, x:x+8]
            wrong = (blk != 0) & (blk // 16 != pal)
            blk[wrong] = blk[wrong] % 16 + 16 * pal
        res = gfx.Image.fromarray((a % 256).astype(np.uint8), "P")
        res.putpalette(img.getpalette())
        res.save(out / f"890_{part}.png")
        np.save(out / f"890_{part}.npy", a.astype(np.uint16))
        print("curtain", part, word, "text", gh, "x", gw)


def capacity(rom):
    """Per drawn screen: distinct non-blank 8x8 tiles the English page needs vs the tiles the Japanese page owns
    (used by this screen only among the screens that share its bank). The build needs the first <= the second
    to re-tile the screen (see the report: the importer must repoint the NSCR)."""
    used = {}
    for s, b in BANK.items():
        blocks, _, _ = gfx.blocks_bg(rom.files[s])
        used[s] = {x[2] for x in blocks}
    res = {}
    for npy in sorted((gfx.GFX / "out" / "ending").glob("*.npy")):
        bank, part = npy.stem.split("_", 1)
        s = int(part[1:])
        a = np.load(npy)
        need = set()
        for y in range(0, a.shape[0], 8):
            for x in range(0, a.shape[1], 8):
                blk = (a[y:y+8, x:x+8] % 16).astype(np.uint8)
                if not (blk == 15).all() and not (blk == 0).all():
                    need.add(blk.tobytes())
        others = set()
        for t, b in BANK.items():
            if t != s and b == BANK[s]:
                others |= used[t]
        own = used[s] - others - {0, 1}
        res[s] = (len(need), len(own))
        print(s, "bank", BANK[s], "needs", len(need), "owns", len(own), "OK" if len(need) <= len(own) else "SHORT")
    return res


def main_segments():
    rom = gfx.rom_files()
    for screen, bank in sorted(BANK.items()):
        idx = screen_image(rom, screen, bank)
        segs, _ = segments(idx)
        print(screen, bank, 'ink', sorted(set((idx[(idx % 16) == 2] // 16).tolist()))[:2], 'n', len(segs))
        for i, s in enumerate(segs):
            print('  ', i, s)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "segments":
        main_segments()
    elif len(sys.argv) > 1 and sys.argv[1] in ("draw", "check") and len(sys.argv) > 2 and sys.argv[2] == "ending":
        _rom = gfx.rom_files()
        gfx.draw("ending", _rom)
        draw_curtains(_rom)
        _bad = 0
        for _npy in sorted((gfx.GFX / "out" / "ending").glob("*.npy")):
            _n, _p = _npy.stem.split("_", 1)
            _c = gfx.imported(_rom, int(_n), _p, np.load(_npy), gfx.tiles(_rom.files[int(_n)]))
            if sys.argv[1] == "check" and _c:
                print(f"{_npy.name}: {len(_c)} tiles shared with different content, first {_c[0]}")
            _bad += bool(_c)
        sys.exit(1 if (sys.argv[1] == "check" and _bad) else 0)
    elif len(sys.argv) > 1 and sys.argv[1] == "capacity":
        capacity(gfx.rom_files())
    elif len(sys.argv) > 1 and sys.argv[1] == "tsv":
        write_tsv()
    else:
        sys.exit(gfx.main(sys.argv[1:]))
