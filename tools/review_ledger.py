"""Every Critical/Important finding of the batch reviews (work/review/NAME.md) has a disposition:

    python -X utf8 tools/review_ledger.py [--list]

  applied   the script's English is the reviewer's suggestion
  changed   the line was edited after the review read it (the pairs file's English): a fuller fix superseded it
  ruled     a line in docs/review_ledger.tsv (`report<TAB>id<TAB>why the suggestion was not taken`)
Anything else is open: exit 1. --list prints every finding with its disposition.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from review_apply import parse  # noqa: E402

LEDGER = ROOT / "docs/review_ledger.tsv"


def script_en():
    out = {}
    for f in (ROOT / "script").glob("*.json"):
        data = json.loads(f.read_text("utf8"))
        rows = data if isinstance(data, list) else next((v for v in data.values() if isinstance(v, list)), [])
        for e in rows:
            if isinstance(e, dict) and "id" in e:
                out[e["id"]] = e.get("en") or ""
    return out


def reviewed_en(pairs):
    """{id: English the reviewer saw} from a NAME.pairs.txt (`   ID | JP` then the English line)."""
    out, last = {}, None
    for line in pairs.read_text("utf8").splitlines() if pairs.is_file() else []:
        s = line.lstrip(">").strip()
        if " | " in s and ":" in s.split(" | ", 1)[0]:
            last = s.split(" | ", 1)[0].strip()
        elif last:
            out[last] = s
            last = None
    return out


def ledger():
    out = {}
    if LEDGER.is_file():
        for line in LEDGER.read_text("utf8").splitlines():
            c = line.split("\t")
            if len(c) >= 3 and not line.startswith("#") and c[2].strip():
                out[(c[0].strip(), c[1].strip())] = c[2].strip()
    return out


def findings():
    """[(report, level, id, suggestion, disposition)]."""
    en, rules, out = script_en(), ledger(), []
    for md in sorted((ROOT / "work/review").glob("*.md")):
        seen = reviewed_en(md.with_suffix(".pairs.txt"))
        for level, sid, sugg, _ in parse(md.read_text("utf8")):
            if level not in ("critical", "important"):
                continue
            base = sid.split("#")[0]
            now = en.get(base)
            if (md.stem, sid) in rules:
                how = "ruled"
            elif now is not None and sugg and now.strip() == sugg.strip():
                how = "applied"
            elif now is not None and base in seen and now.strip() != seen[base].strip():
                how = "changed"
            else:
                how = "open"
            out.append((md.stem, level, sid, sugg, how))
    return out


def main(argv):
    rows = findings()
    if not rows and not list((ROOT / "work/review").glob("*.md")):
        print("review ledger: no review reports under work/review")
        return 1
    open_ = [r for r in rows if r[4] == "open"]
    for r in rows if "--list" in argv else open_:
        print("\t".join(r))
    counts = {k: sum(r[4] == k for r in rows) for k in ("applied", "changed", "ruled", "open")}
    print(f"review ledger: {len(rows)} Critical/Important findings: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    return 1 if open_ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
