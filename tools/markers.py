"""Build a private diagnostic image and the as-drawn width manifest."""
import json
from pathlib import Path
import re

import insert
from extract import verify

ROOT = Path("work/markers")
SOURCE = Path("work/extract")

# Reused fields are measured again in their secondary windows. Always give
# the translators the smallest of the applicable limits.
ALSO = {
    "dress": ("wear", "dress_buy", "worn"),
    "dress_info": ("wear_info", "dress_buy_info", "worn_info"),
    "item": ("quantity",),
    "move": ("move_detail",),
    "move_info": ("rental_info",),
    "chapter": ("rental_list",),
    "episode": ("rental_episode",),
    "music": ("playing",),
    "map": ("town",),
    "wireless": ("receive",),
    "notice": ("save",),
}


def group(r):
    if r["box"] == "line":
        return "dialogue" if r["speaker"] else "narration"
    if r["box"] != "arm":
        return r["box"]
    pos = insert.offset(r)
    slot = r["slots"][0]
    if r["status"] == "data":
        return "data"
    if 0xf1a5c <= slot <= 0xf1f30:
        return "item" if (slot-0xf1a5c)%16 == 0 else "item_info"
    if 0xf244c <= slot < 0xf2f00:
        return "move" if (slot-0xf244c)%28 == 0 else "move_info"
    if 0xf3f68 <= slot <= 0xf4468:
        return "dress"
    if 0x116de8 <= slot < 0x116ea0:
        return "pronoun"
    if 0x116ea0 <= slot < 0x116ed0:
        return "short_name"
    if 0x116ed0 <= slot < 0x116f00:
        return "full_name"
    if 0x116f00 <= slot < 0x117100:
        return "dress_info"
    if 0x101dd4 <= slot <= 0x101df4:
        return "chapter" if "{lf}" in r["jp"] else "move"
    if pos == 0x1003ec:
        return "move_info"
    if 0xff40c <= slot < 0xff420 or 0x124d48 <= slot <= 0x124d60:
        return "travel"
    if 0xff420 <= slot <= 0xff44c:
        return "map"
    if 0x1007c8 <= slot <= 0x1007d4:
        return "setup"
    if 0x1007d8 <= slot <= 0x1007fc:
        return "room"
    if pos in (0x10129c, 0x12b224):
        return "date"
    if 0x12aa60 <= slot <= 0x12aa88:
        return "lady"
    if 0x12aa10 <= slot < 0x12aa38:
        return "venue"
    for last, name in (
        (0xff2f0, "greeting"), (0x1003ec, "battle"), (0x100608, "move"),
        (0x100ba0, "notice"), (0x100c8c, "category"), (0x101108, "name"),
        (0x1011d0, "password"), (0x1013e0, "travel"), (0x10140c, "dress"),
        (0x101420, "dress_info"), (0x101964, "training"), (0x101c68, "title"),
        (0x11bd00, "unclassified"), (0x11bf9c, "heroine"), (0x11c114, "episode"),
        (0x11c11c, "travel"), (0x124fff, "notice"), (0x129b67, "voice"),
        (0x129f0c, "music"), (0x12a65c, "gallery"), (0x12a9dc, "contest_value"),
        (0x12ab68, "category"), (0x12acb0, "wireless"), (0x12ad50, "password"),
        (0x12aef4, "network"), (0x12b100, "wireless"), (0x12b1f8, "data_list"),
        (0x12b330, "wireless"), (0x12b428, "network"), (0x12bce4, "notice"),
    ):
        if pos <= last:
            return name
    raise ValueError(r)


def tag(n):
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    assert n < 36**3
    return "["+"".join(alphabet[n//d%36] for d in (1296,36,1))+"]"


def marker(r, key, g, width):
    jp = r["jp"]
    if g == "date":
        return key+"%2d/%2d %02d:%02d"
    if "%s" in jp:
        return "\n".join("%s" if "%s" in line else key for line in jp.split("{lf}"))
    if g == "chapter":
        return (key+" The quick brown fox")[:width-1]+"W\n"
    lines = re.split(r"@n|@N|\{lf\}|\n",jp)
    # Contest tokens take two bytes but the inserted round can take ten.
    # Only the ARM9 printf calls require retaining the argument in a marker.
    start = key + (" %d" if "%d" in jp and g!="contest" else "")
    return "\n".join(((start if j == 0 else key)+" The quick brown fox jumps over the lazy dog")[:width-1]+"W"
                     if j == 0 or line else "" for j,line in enumerate(lines))


def shown(s, group):
    """Remove formatting, charge substitutions as their widest field."""
    s = re.sub(r"@n|@N|\{lf\}", "\n", s).replace("{style3}","").replace("{close}","")
    if group == "contest":
        s = re.sub(r"@[1-6]|%[a12mn]", "W"*20, s)
        s = re.sub(r"&[a-z0-6]|%d", "W"*10, s)
    else:
        for token, width in (("@j",14), ("@p",20), ("@t",18), ("@l",18), ("%s",20)):
            s = s.replace(token, "W"*width)
        s = re.sub(r"%0?2?d", "99", s)
    return s.replace("\n",r"\n")


def apply(rom):
    widths = {s.split("\t")[0]:int(s.split("\t")[2])
              for s in Path("docs/boxes.tsv").read_text("utf8").splitlines() if s and s[0] != "#"}
    ROOT.mkdir(parents=True, exist_ok=True)
    insert.fonts(rom)
    n = 0
    with (ROOT/"text.tsv").open("w", encoding="utf8") as manifest, \
            (ROOT/"ids.tsv").open("w", encoding="utf8") as ids:
        for path in sorted(SOURCE.glob("*.json")):
            bank = path.stem.split("_")[0]
            data = rom.arm9 if bank=="arm" else rom.iconBanner if bank=="banner" else rom.files[int(bank)]
            rows = json.loads(path.read_text("utf8"))
            verify(data, rows)
            replacements = []
            for r in rows:
                g = group(r)
                if r.get("status") == "data" or g == "data":
                    continue
                key = tag(n)
                n += 1
                groups = (g, *ALSO.get(g, ()))
                en = marker(r, key, g, min(widths[x] for x in groups))
                if bank == "banner":
                    raw = en.encode("utf-16le")
                else:
                    raw = en.encode("ascii")
                    if bank != "arm":
                        raw = raw.replace(b"\n", b"@n")
                replacements.append((r, raw))
                for j, box in enumerate(groups,1):
                    ident = r["id"] if j == 1 else f"{r['id']}#{j}"
                    print(ident, box, shown(r["jp"],g), shown(en,g), sep="\t", file=manifest)
                print(key, r["id"], g, sep="\t", file=ids)
            if bank == "arm":
                rom.arm9 = insert.menus(data, replacements)
            elif bank == "banner":
                rom.iconBanner = insert.banner(data, replacements)
            else:
                rom.files[int(bank)] = insert.scenario(int(bank), data, replacements)
    assert n == 32876, n
    print(f"{n} diagnostic markers")
