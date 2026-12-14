"""script/ upkeep.

    python -X utf8 tools/script_tool.py init    script/<file>.json from work/extract (keeps any English already there)
    python -X utf8 tools/script_tool.py sync    speaker names from glossary.md; copy English to identical lines
    python -X utf8 tools/script_tool.py stats   translated / total per file group

Entries: id, box (layout group, tools/textfit.py), jp, en, speaker (English name), max (cells per row),
same (key of the first identical line: translated once, copied by sync). Data rows are left out.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import markers  # noqa: E402
import textfit  # noqa: E402

SOURCE = ROOT / "work/extract"
SCRIPT = ROOT / "script"


def load(path):
    return json.loads(path.read_text("utf8"))


def dump(rows):
    return "[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in rows) + "\n]\n"


def save(path, rows):
    path.write_text(dump(rows), encoding="utf8", newline="\n")


def names():
    """JP -> EN from the glossary Characters table."""
    out, on = {}, False
    for line in (ROOT / "glossary.md").read_text("utf8").splitlines():
        if line.startswith("## "):
            on = line.strip() == "## Characters"
        elif on and line.startswith("|") and not line.startswith("|---") and not line.startswith("| JP"):
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 2 and cols[0] and cols[1]:
                out[cols[0]] = cols[1]
    return out


def init():
    SCRIPT.mkdir(exist_ok=True)
    first = {}
    for src in sorted(SOURCE.glob("*.json")):
        dst = SCRIPT / src.name
        old = {r["id"]: r for r in load(dst)} if dst.is_file() else {}
        out = []
        for r in load(src):
            if r.get("status") == "data":
                continue
            g = markers.group(r)
            if g == "data":
                continue
            jp = r["jp"].replace("\n", "@n")  # banner rows: one-line TSV batches
            e = {"id": r["id"], "box": g, "jp": jp, "en": old.get(r["id"], {}).get("en", "")}
            if r.get("speaker"):
                e["speaker"] = r["speaker"]
            e["max"] = textfit.limits(g)[0]
            key = (g, r["jp"], r.get("speaker", ""))
            if g != "speaker":
                if key in first:
                    e["same"] = first[key]
                else:
                    first[key] = r["id"]
            out.append(e)
        if out:
            save(dst, out)
    print(f"script/: {len(list(SCRIPT.glob('*.json')))} files")


def sync(check=False):
    stale = 0
    cast = names()
    rows = {p: load(p) for p in sorted(SCRIPT.glob("*.json"))}
    en = {e["id"]: e["en"] for es in rows.values() for e in es if e["en"] and "same" not in e}
    missing = Counter()
    for path, es in rows.items():
        for e in es:
            jp_speaker = e.get("speaker_jp") or e.get("speaker")
            if jp_speaker and re.search(r"[぀-ヿ一-鿿？]", jp_speaker):
                e["speaker_jp"] = jp_speaker
            if e.get("speaker_jp"):
                if e["speaker_jp"] in cast:
                    e["speaker"] = cast[e["speaker_jp"]]
                else:
                    missing[e["speaker_jp"]] += 1
            if e["box"] == "speaker":
                if e["jp"] in cast:
                    e["en"] = cast[e["jp"]]
                else:
                    missing[e["jp"]] += 1
            if "same" in e:
                e["en"] = en.get(e["same"], "")
        if check:
            stale += path.read_text("utf8") != dump(es)
        else:
            save(path, es)
    if stale:
        print(f"{stale} script files out of sync: run tools/script_tool.py sync")
        return 1
    for name, n in missing.items():
        print(f"no glossary name for speaker {name} ({n})")
    return 1 if missing else 0


def stats():
    c = Counter()
    for p in sorted(SCRIPT.glob("*.json")):
        part = "_".join(p.stem.split("_")[1:3]) or p.stem
        for e in load(p):
            c[part, "all"] += 1
            c[part, "done"] += bool(e["en"])
    for part in sorted({k for k, _ in c}):
        print(f"{part}\t{c[part, 'done']}/{c[part, 'all']}")
    print(f"total\t{sum(v for (k, w), v in c.items() if w == 'done')}/{sum(v for (k, w), v in c.items() if w == 'all')}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "init":
        init()
    elif cmd == "sync":
        sys.exit(sync("--check" in sys.argv))
    elif cmd == "stats":
        stats()
    else:
        sys.exit(__doc__)
