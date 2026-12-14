"""Polish pass: apply the suggested English of every unticked Minor in docs/polish.md, tick each line.

    python -X utf8 tools/polish_apply.py [--write]

Each line is `- [ ] id - JP gist - problem - suggested EN` (the suggestion is the text after the last " - ").
A Minor is skipped (ticked "superseded") when its id already got a Critical/Important fix (work/review/*.fix.tsv,
work/qa/story/*.fix.tsv), since that rewrite read the line in more context; and when two Minors name one id, the
later one wins. Suggestions run through `batches.py fix --dry`; the ones that fail a check (width, glossary, codes)
are ticked "kept: <reason>" with the current English left as is. Without --write only the counts are printed.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "docs/polish.md"
LINE = re.compile(r"^- \[ \] ((?:\d{4}|arm|banner):[0-9A-F]+)(?:#\d)? - (.*)$")


def fixed_ids():
    ids = set()
    for f in list((ROOT / "work/review").glob("*.fix.tsv")) + list((ROOT / "work/qa/story").glob("*.fix.tsv")):
        ids |= {line.split("\t", 1)[0] for line in f.read_text("utf8").splitlines() if "\t" in line}
    return ids


def main():
    write = "--write" in sys.argv
    lines = POLISH.read_text("utf-8-sig").splitlines()
    done = fixed_ids()
    want = {}  # id -> (line number, suggestion)
    for n, line in enumerate(lines):
        m = LINE.match(line)
        if not m:
            continue
        parts = m.group(2).split(" - ")
        sug = parts[-1].strip().strip("`").strip() if len(parts) >= 2 else ""
        if len(sug) > 1 and sug[0] == sug[-1] == '"' and sug.count('"') == 2:
            sug = sug[1:-1]
        if m.group(1) in done or not sug:
            lines[n] = line.replace("- [ ]", "- [x]", 1) + (" (superseded by a review fix)" if sug else " (no wording given)")
            continue
        if m.group(1) in want:
            old = want[m.group(1)][0]
            lines[old] = lines[old].replace("- [ ]", "- [x]", 1) + " (superseded by a later note)"
        want[m.group(1)] = (n, sug)
    tmp = ROOT / "work/review/polish.tmp.tsv"  # not *.fix.tsv: fixed_ids() reads those
    tmp.write_text("".join(f"{i}\t{s}\n" for i, (_, s) in want.items()), "utf8")
    dry = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "fix", str(tmp), "--dry"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf8").stdout
    bad = {}
    for line in dry.splitlines():
        m = re.match(r"^\s+((?:\d{4}|arm|banner):[0-9A-F]+(?:#\d)?): (.*?): ", line)
        if m:
            bad.setdefault(m.group(1), m.group(2))
    keep = {i: v for i, v in want.items() if i not in bad}
    print(f"{len(want)} suggestions: {len(keep)} pass, {len(bad)} kept as is")
    if not write:
        return
    tmp.write_text("".join(f"{i}\t{s}\n" for i, (_, s) in keep.items()), "utf8")
    if keep:
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "fix", str(tmp)], cwd=ROOT,
                       check=True)
    for i, (n, _) in want.items():
        note = f" (kept: {bad[i]})" if i in bad else " (applied)"
        lines[n] = lines[n].replace("- [ ]", "- [x]", 1) + note
    POLISH.write_text("\n".join(lines) + "\n", "utf8")


if __name__ == "__main__":
    main()
