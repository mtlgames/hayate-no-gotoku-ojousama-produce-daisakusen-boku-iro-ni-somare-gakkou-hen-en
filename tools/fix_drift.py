"""List applied fix rows (id<TAB>EN) whose English is no longer in script/ (e.g. reverted by `script_tool.py sync`
because the entry copies another one through its `same` key).

    python -X utf8 tools/fix_drift.py work/qa/story/*.fix.tsv
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    en = {}
    same = {}
    for f in (ROOT / "script").glob("*.json"):
        for e in json.loads(f.read_text("utf8")):
            if isinstance(e, dict) and "id" in e:
                en[e["id"]] = e.get("en", "")
                if e.get("same"):
                    same[e["id"]] = e["same"]
    bad = 0
    for path in sys.argv[1:]:
        for line in Path(path).read_text("utf8").splitlines():
            if "\t" not in line:
                continue
            i, want = line.split("\t", 1)
            if i in en and en[i] != want:
                bad += 1
                print(f"{Path(path).name}\t{i}\tsame={same.get(i, '-')}\tnow: {en[i][:70]}\twant: {want[:70]}")
    print(f"{bad} drifted")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
