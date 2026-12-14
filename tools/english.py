"""Insert the English from script/ (laid out by tools/textfit.py) into the unpacked ROM.

Rows without English keep their original bytes, so a partial translation builds and boots.
"""
import json
from pathlib import Path

import insert
import markers
import textfit
from extract import verify

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "work/extract"
SCRIPT = ROOT / "script"


def english():
    out = {}
    for path in SCRIPT.glob("*.json"):
        for e in json.loads(path.read_text("utf8")):
            if e["en"]:
                out[e["id"]] = e
    return out


def _shown_en(pages, group):
    lines = []
    for page in pages:
        for row in page:
            lines.append("".join("W" * textfit.token_width(v, group) if k == "tok" else v
                                 for k, v in textfit.pieces(row)))
    return r"\n".join(lines)


def apply(rom, out_dir=None, writes=None):
    tl = english()
    insert.fonts(rom, writes=writes)
    stats = {"rows": 0, "boxes": 0}
    extra, manifest = [], []
    for path in sorted(SOURCE.glob("*.json")):
        bank = path.stem.split("_")[0]
        data = rom.arm9 if bank == "arm" else rom.iconBanner if bank == "banner" else rom.files[int(bank)]
        rows = json.loads(path.read_text("utf8"))
        verify(data, rows)
        replacements = []
        name = None  # the speaker literal last set in this file: re-sent before each extra box
        for r in rows:
            e = tl.get(r["id"])
            g = markers.group(r)
            if r.get("status") == "data" or g == "data":
                continue
            pages = textfit.layout(e["en"], g) if e else [[r["jp"]]]
            jp_s, en_s = markers.shown(r["jp"], g), _shown_en(pages, g)
            for j, box in enumerate((g, *markers.ALSO.get(g, ())), 1):
                ident = r["id"] if j == 1 else f"{r['id']}#{j}"
                manifest.append(f"{ident}\t{box}\t{jp_s}\t{en_s}\n")
            if bank == "banner":
                if e:
                    text = "\n".join(row for row in pages[0])
                    replacements.append((r, text.encode("utf-16le")))
                continue
            if bank == "arm":
                if e:
                    replacements.append((r, textfit.encode_arm(e["en"], e["box"])))
                continue
            pos = insert.offset(r)
            if e:
                raw = textfit.encode_script(e["en"], e["box"])
                stats["boxes"] += len(raw) - 1
            else:
                raw = data[pos+2:pos+data[pos+1]-2]
            if r["box"] == "speaker":
                name = raw[0] if isinstance(raw, list) else raw
            elif r["box"] == "line" and isinstance(raw, list) and len(raw) > 1:
                raw = (raw, name if r.get("speaker") else None)
                extra.append(f"{r['id']}\t{len(raw[0])-1}\t{int(bool(raw[1]))}\n")
            replacements.append((r, raw))
        stats["rows"] += sum(1 for r, _ in replacements if r["id"] in tl)
        if bank == "arm":
            if replacements:
                rom.arm9 = insert.menus(data, replacements, writes=writes)
        elif bank == "banner":
            if replacements:
                rom.iconBanner = insert.banner(data, replacements, writes=writes)
        else:
            rom.files[int(bank)] = insert.scenario(int(bank), data, replacements, writes=writes)
    assert stats["rows"] == len(tl), f"inserted {stats['rows']} of {len(tl)} English rows"
    dest = Path(out_dir) if out_dir is not None else ROOT / "build"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "extra_boxes.tsv").write_text("".join(extra), "utf8", newline="\n")  # read by tools/view_strings.py
    (dest / "text.tsv").write_text("".join(manifest), "utf8", newline="\n")  # read by scripts/boxes.py
    print(f"{stats['rows']} English rows inserted, {stats['boxes']} extra boxes")
