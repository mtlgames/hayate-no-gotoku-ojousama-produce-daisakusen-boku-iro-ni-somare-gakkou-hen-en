"""English layout for YHQJ: one place for widths, wrapping, paging and encoding.

batches.py (checks) and build.py (insertion) both call layout(), so a line that passes the check is
laid out the same way in the ROM. Budgets are in cells: one cell is 5 px, the retail Latin advance
(docs/re/markers.md). English is proportional (tools/vwf.py), so a row's width is its pixel width / 5
and may be fractional; byte-pair (contest) groups still draw one byte per cell. Translators write
plain prose; this module wraps it.

Script text in en:
  @n        forced line break (optional: lines are wrapped for you)
  {page}    forced new text box (dialogue and narration only; long lines also page on their own)
  @j @J @p @t @l @T @1-@6, %d %s %a %1 %2 %m %n, &0-&6 &a-&w, {style3} {close}: game codes, kept as in JP
ARM9 menu text uses {lf} as its forced break; the banner uses @n.
"""
import re
from pathlib import Path

import vwf

ROOT = Path(__file__).resolve().parents[1]

TOKEN = re.compile(r"@[A-Za-z0-9]|\{(?:style3|close|lf|page)\}|%0?[0-9]*[a-z]|%[0-9]|&[a-z0-9]")
BREAKS = ("@n", "@N", "{lf}")
PAGE = "{page}"
# Non-ASCII glyphs the game font has: drawn as full-width CP932, two cells each.
WIDE = "♪★☆"

# Box rows per group. Paged groups open a new box after the last row (an extra line command).
ROWS = {
    "speaker": 1, "dialogue": 3, "narration": 3, "choice": 1, "contest": 3, "greeting": 1, "map": 3, "travel": 2,
    "battle": 1, "move": 1, "room": 1, "setup": 3, "notice": 3, "category": 1, "name": 2, "password": 3,
    "date": 1, "dress": 1, "dress_info": 2, "training": 3, "title": 3, "item": 1, "chapter": 1, "move_info": 3,
    "item_info": 2, "pronoun": 1, "short_name": 1, "full_name": 1, "heroine": 3, "voice": 1, "music": 1,
    "gallery": 1, "contest_value": 1, "lady": 1, "venue": 1, "wireless": 3, "network": 3, "data_list": 3,
    "banner": 3, "episode": 1, "wear": 1, "dress_buy": 1, "worn": 1, "wear_info": 2, "dress_buy_info": 2,
    "worn_info": 2, "quantity": 1, "move_detail": 1, "rental_info": 3, "rental_list": 1, "rental_episode": 1,
    "playing": 1, "town": 3, "receive": 3, "save": 3,
}
PAGED = {"dialogue", "narration"}
MAX_PAGES = 2  # a soft cap: more boxes than this means the English is too wordy for the line
ALSO = {
    "dress": ("wear", "dress_buy", "worn"),
    "dress_info": ("wear_info", "dress_buy_info", "worn_info"),
    "item": ("quantity",), "move": ("move_detail",), "move_info": ("rental_info",),
    "chapter": ("rental_list",), "episode": ("rental_episode",), "music": ("playing",),
    "map": ("town",), "wireless": ("receive",), "notice": ("save",),
}
# Groups drawn in byte pairs (contest renderer): literal runs are padded to even length.
PAIRED = {"contest", "lady", "venue", "contest_value"}
ADV = {"dialogue", "narration", "choice", "speaker"}
# Groups measured one cell per character: byte-pair renderer, and the banner (DS firmware font).
FIXED = PAIRED | {"banner"}


def _widths():
    out = {}
    for line in (ROOT / "docs/boxes.tsv").read_text("utf8").splitlines():
        if line and not line.startswith("#"):
            name, _, cells, *_ = line.split("\t")
            out[name] = int(cells)
    return out


WIDTH = _widths()


def limits(group):
    """(cells per row, rows per box): the tightest of the group and every window it is reused in."""
    groups = (group, *ALSO.get(group, ()))
    return min(WIDTH[g] for g in groups), min(ROWS.get(g, 1) for g in groups)


# Substitution widths, cells. ADV: heroine short/full name, player name, greeting, pronoun.
# Contest: lady name, butler name, venue, combo (20); attribute, round (10). Tested in docs/re/markers.md.
ADV_TOKENS = {"@j": 8, "@J": 16, "@p": 20, "@t": 18, "@l": 18, "@T": 18, "@1": 8, "@2": 8, "%s": 20, "%d": 2,
              "%2d": 2, "%02d": 2}
CONTEST_TOKENS = {"%d": 10}


def token_width(tok, group):
    if tok in ("{style3}", "{close}"):
        return 0
    if group == "contest":
        if tok in CONTEST_TOKENS:
            return CONTEST_TOKENS[tok]
        return 10 if tok.startswith("&") else 20
    return ADV_TOKENS.get(tok, 10)


ADVANCE = vwf.advances()  # px per printable ASCII glyph (fonts/latin9.txt)
ESCAPES = "@{}"  # stored as SJIS alias pairs: full-width advance in the ADV typewriter


def char_width(c, group=None):
    """Cells (5 px each). Proportional ASCII is fractional; byte-pair groups draw every byte in a cell."""
    if c in WIDE:
        return 2
    if group in FIXED:
        return 1
    if c in ESCAPES:
        return 2
    return ADVANCE[c] / 5 if c in ADVANCE else 1


def pieces(text):
    """Split into ("tok", s) and ("txt", s) parts."""
    out, pos = [], 0
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            out.append(("txt", text[pos:m.start()]))
        out.append(("tok", m.group()))
        pos = m.end()
    if pos < len(text):
        out.append(("txt", text[pos:]))
    return out


def _sum(text, group, char_group):
    return sum(token_width(s, group) if k == "tok" else sum(char_width(c, char_group) for c in s)
               for k, s in pieces(text))


def cells(text, group):
    n = _sum(text, group, group)
    if group in PAIRED:  # every literal run before a token or the end is padded to even
        n += sum(1 for k, s in pieces(text) if k == "txt" and len(s.encode("cp932")) % 2)
        # The contest hook draws pairs proportionally but still wraps by pair count: both must fit.
        n = max(n, _sum(text, group, None))
    return n


def wrap(line, width, group):
    """Word wrap to `width` cells with rows as even as the same row count allows (no orphaned last word)."""
    rows = greedy(line, width, group)
    if len(rows) < 2:
        return rows
    best, score = rows, min(cells(r, group) for r in rows)
    for w in range(width - 1, width // 2, -1):
        trial = greedy(line, w, group)
        if len(trial) != len(rows):
            break
        s = min(cells(r, group) for r in trial)
        if s > score:
            best, score = trial, s
    return best


def greedy(line, width, group):
    """Greedy word wrap to `width` cells; tokens are words of their own width."""
    words = re.findall(r"\S+", line)
    rows, cur = [], ""
    for w in words:
        trial = f"{cur} {w}" if cur else w
        if not cur or cells(trial, group) <= width:
            cur = trial
        else:
            rows.append(cur)
            cur = w
    if cur or not rows:
        rows.append(cur)
    return rows


def layout(en, group):
    """[[row, ...] per box]. Forced breaks are kept; blank forced rows survive (notice cards use them)."""
    width, nrows = limits(group)
    if group == "chapter":
        en = en.removesuffix("{lf}")
    pages = []
    for page in en.split(PAGE):
        rows = []
        for line in re.split(r"@n|@N|\{lf\}|\n", page):
            rows.extend(wrap(line.strip(), width, group) if line.strip() else [""])
        if group in PAGED and len(rows) > nrows:  # even boxes: 4 rows show as 2 + 2, not 3 + 1
            count = -(-len(rows) // nrows)
            by_sentence = sentence_pages(page.strip(), width, nrows, group)
            if by_sentence and len(by_sentence) <= count:
                pages.extend(by_sentence)
                continue
            per = -(-len(rows) // count)
            while len(rows) > per:
                pages.append(rows[:per])
                rows = rows[per:]
        pages.append(rows)
    return pages


SENTENCE = re.compile(r"(?<=[.!?~])\s+(?=\S)")
CLAUSE = re.compile(r"(?<=[.!?~,;:])\s+(?=\S)")


def sentence_pages(text, width, nrows, group):
    """Boxes that each end at a sentence end (else at a clause end: comma, semicolon, colon), packing whole pieces
    greedily (round 9: an even 2 + 2 split broke "...the butlers / from Segawa-san's house is" | "sneaking
    around..."). None when the text has its own breaks or a piece overflows a box; layout then falls back to even
    boxes."""
    if re.search(r"@n|@N|\{lf\}|\n", text):
        return None
    return _pack(SENTENCE.split(text), width, nrows, group) or _pack(CLAUSE.split(text), width, nrows, group)


def _pack(units, width, nrows, group):
    boxes, current = [], ""
    for sentence in units:
        joined = f"{current} {sentence}" if current else sentence
        if len(wrap(joined, width, group)) <= nrows:
            current = joined
            continue
        if not current or len(wrap(sentence, width, group)) > nrows:
            return None
        boxes.append(wrap(current, width, group))
        current = sentence
    boxes.append(wrap(current, width, group))
    # a box holding less than half a row before the next ("Oh," | the rest) reads worse than an even split
    if len(boxes) < 2 or any(sum(cells(r, group) for r in b) < width / 2 for b in boxes[:-1]):
        return None
    return boxes


def jp_rows(jp):
    return len(re.split(r"@n|@N|\{lf\}|\n", jp.removesuffix("{lf}")))


def problems(en, group, jp=""):
    out = []
    if group not in ROWS:
        return [f"unknown box group {group}"]
    width, nrows = limits(group)
    if group not in ADV and group not in PAIRED and group != "contest":
        nrows = max(nrows, jp_rows(jp))  # a menu card that showed n JP rows shows n English rows
    if group == "chapter":
        nrows = 2
        rows = layout(en, group)[0]
        if len(rows) == 2 and cells(rows[1], group) > 10:
            out.append("chapter row two holds 10 cells before the episode suffix")
    if PAGE in en and group not in PAGED:
        out.append(f"{{page}} only works in dialogue and narration, not {group}")
    bad = sorted({c for c in TOKEN.sub("", en) if not (" " <= c <= "~" or c in WIDE)})
    if bad:
        out.append("not in the font: " + "".join(bad))
    stray = sorted(set(re.findall(r"[@{}%&]", TOKEN.sub("", en))))
    if stray:
        out.append("literal " + " ".join(stray) + " (spell it out: and, percent)")
    jp_codes = sorted(t for t in TOKEN.findall(jp) if t not in BREAKS)
    en_codes = sorted(t for t in TOKEN.findall(en) if t not in BREAKS and t != PAGE)
    if jp_codes != en_codes:
        out.append(f"codes {en_codes} differ from JP {jp_codes}")
    pages = layout(en, group)
    for i, rows in enumerate(pages, 1):
        for r in rows:
            if cells(r, group) > width:
                out.append(f"row over {width} cells: {r!r}")
        if len(rows) > nrows:
            out.append(f"box {i} has {len(rows)} rows, max {nrows}")
    if group in PAGED and len(pages) > MAX_PAGES:
        out.append(f"{len(pages)} boxes (max {MAX_PAGES}): tighten the English")
    if group == "contest" and len(en.encode("ascii", "replace")) > 120:
        out.append("contest message too long")
    return out


def _pad_pairs(text):
    out = []
    for k, s in pieces(text):
        if k == "txt" and len(s.encode("cp932")) % 2:
            s += " "
        out.append(s)
    return "".join(out)


def _bytes(text):
    """Script literal bytes: tokens raw, ASCII raw, WIDE as CP932."""
    out = bytearray()
    for k, s in pieces(text):
        if k == "tok":
            out += {"{style3}": b"{3", "{close}": b"}"}.get(s, s.encode("ascii"))
        else:
            out += s.encode("cp932")
    return bytes(out)


def encode_script(en, group):
    """[literal bytes per box] for a HuneX script literal."""
    pages = layout(en, group)
    if group == "contest":
        rows = [_pad_pairs(r) for r in pages[0]]
        return [b"@n".join(_bytes(r) for r in rows)]
    return [b"@n".join(_bytes(r) for r in rows) for rows in pages]


def encode_arm(en, group):
    rows = layout(en, group)[0]
    if group in PAIRED:
        rows = [_pad_pairs(r) for r in rows]
    text = "\n".join(rows)
    if group == "chapter" and len(rows) == 1:  # the episode suffix follows on row two
        text += "\n"
    elif group == "chapter" and en.endswith(" "):  # "...TsunBuster Chapter 1": the suffix shares row two
        text += " "
    return text.encode("cp932")
