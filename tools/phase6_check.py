"""Phase 6 done-when, one command (exit 0 only when all hold):

    python -X utf8 tools/phase6_check.py

1. `batches.py check`: every shipped English line passes (widths, codes, glossary).
2. Story pass: `qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts` (every chapter ok/fixed, current).
3. Graphics: every survey row in docs/re/graphics.md (`| BG|OBJ | ids | ... |`) has one of its file ids in a
   gfx/*.tsv (ncgr column, or an `sNNNN` screen part) or a drawn gfx/out/<group>/NNNN_*.npy, or a line in gfx/kept.tsv: `ids<TAB>reason`, with the ids
   exactly as the survey row writes them.
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def ids_of(spec):
    out = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out |= set(range(int(a), int(b) + 1))
        elif part.isdigit():
            out.add(int(part))
    return out


def graphics():
    drawn = set()
    for f in (ROOT / "gfx").glob("*.tsv"):
        if f.name == "kept.tsv":
            continue
        with open(f, encoding="utf8", newline="") as h:
            for r in csv.DictReader(h, delimiter="\t", quoting=csv.QUOTE_NONE):
                if (r.get("ncgr") or "").strip().isdigit():
                    drawn.add(int(r["ncgr"]))
                m = re.match(r"s(\d+)$", r.get("part") or "")
                if m:
                    drawn.add(int(m.group(1)))
    # Images a group generator draws from code (tools/gfx_vtr.py TITLES) have no tsv row: count the drawn files too.
    for npy in (ROOT / "gfx/out").glob("*/*.npy"):
        head = npy.stem.split("_", 1)[0]
        if head.isdigit():
            drawn.add(int(head))
    kept = {}
    k = ROOT / "gfx/kept.tsv"
    if k.exists():
        for line in k.read_text("utf8").splitlines():
            if "\t" in line and not line.startswith("#"):
                spec, why = line.split("\t", 1)
                kept[spec.strip()] = why.strip()
    bad = []
    for line in (ROOT / "docs/re/graphics.md").read_text("utf8").splitlines():
        m = re.match(r"^\|\s*(BG|OBJ|TEX)\s*\|\s*([0-9,\- ]+)\|", line)
        if not m:
            continue
        spec = m.group(2).strip()
        if ids_of(spec) & drawn or (spec in kept and kept[spec]):
            continue
        bad.append(f"graphics row not redrawn or kept: {m.group(1)} {spec}")
    return bad


def main():
    rc = 0
    for cmd in ([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "check"],
                [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/qa_gate.py"), "check",
                 "work/qa/story/manifest.tsv", "work/qa/story/verdicts"]):
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf8")
        tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
        print(f"{Path(cmd[3]).name}: exit {r.returncode}  " + " | ".join(tail))
        rc |= r.returncode != 0
    bad = graphics()
    print("\n".join(bad) or "graphics: every survey row redrawn or kept")
    rc |= bool(bad)
    sys.exit(1 if rc else 0)


if __name__ == "__main__":
    main()
