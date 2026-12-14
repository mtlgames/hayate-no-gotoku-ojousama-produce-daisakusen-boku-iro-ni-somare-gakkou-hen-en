"""Regenerate build/terms_bNNN.txt after glossary edits (same rule as `batches.py split`).

    python -X utf8 tools/regen_terms.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import batches  # noqa: E402

terms = batches.glossary()
for p in sorted(batches.TL.glob("b[0-9][0-9][0-9].tsv")):
    rows = batches.read_tsv(p)
    jps = " ".join(batches.TOKEN.sub("", r[4]) for r in rows if len(r) > 4)
    used = [(j, ens[0]) for jpl, ens, _ in terms for j in jpl if batches.has_term(jps, j)]
    (ROOT / f"build/terms_{p.stem}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used)
                                                    or "(no glossary terms in this batch)\n", encoding="utf-8", newline="\n")
print("terms regenerated")
