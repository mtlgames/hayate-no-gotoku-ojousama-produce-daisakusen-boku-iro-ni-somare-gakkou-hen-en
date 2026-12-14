"""Turn a review report into fixes: Critical/Important suggestions -> work/review/NAME.fix.tsv, Minors -> docs/polish.md.

    python -X utf8 tools/review_apply.py work/review/NAME.md [--write]

Each issue line is `id - JP gist - problem - suggested EN`; the suggestion is the text after the third " - ".
Without --write it only prints what it would do. With --write: appends the Minors to docs/polish.md (once per
report), checks the fix file with `batches.py fix --dry`, applies the rows that pass and lists the rest
(work/review/NAME.rejected.tsv) for a hand fix.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"^\W*((?:\d{4}|arm|banner):[0-9A-F]+(?:#\d)?)\b\W*\s*-\s*(.*)$")


def parse(text):
    level, out = None, []
    for line in text.splitlines():
        h = line.strip().lstrip("#").strip().lower()
        if line.lstrip().startswith("#"):
            level = next((k for k in ("critical", "important", "minor") if h.startswith(k)), None if "assess" in h else level)
            continue
        m = ID.match(line.strip())
        if m and level:
            parts = m.group(2).split(" - ")
            out.append((level, m.group(1), parts[-1].strip().strip("`") if len(parts) >= 2 else "", m.group(2)))
    return out


def main():
    path = Path(sys.argv[1])
    write = "--write" in sys.argv
    issues = parse(path.read_text("utf8"))
    fixes = [(i, en.strip('"')) for lvl, i, en, _ in issues if lvl != "minor" and en]
    minors = [(i, note) for lvl, i, _, note in issues if lvl == "minor"]
    print(f"{path.name}: {len(fixes)} fixes, {len(minors)} minors")
    if not write:
        return 0
    name = path.stem
    polish = ROOT / "docs/polish.md"
    head = f"<!-- {name} -->"
    text = polish.read_text("utf8") if polish.exists() else "# Polish pass\n\nMinor review notes; tick each when fixed or waived.\n"
    if head not in text and minors and "--no-minors" not in sys.argv:  # story pass: qa_gate.py verdict files them
        text += f"\n{head}\n" + "".join(f"- [ ] {i} - {n}\n" for i, n in minors)
        polish.write_text(text, "utf8")
    fix = path.with_suffix(".fix.tsv")
    fix.write_text("".join(f"{i}\t{en}\n" for i, en in fixes), "utf8")
    bad = set()
    for _ in range(2):
        r = subprocess.run([sys.executable, "-X", "utf8", "tools/batches.py", "fix", str(fix), "--dry"], cwd=ROOT,
                           capture_output=True, text=True, encoding="utf8")
        bad = {m.group(1) for m in re.finditer(r"^\s+(\S+?): ", r.stdout, re.M)}
        if not bad:
            break
        keep = [(i, en) for i, en in fixes if i not in bad]
        (path.with_suffix(".rejected.tsv")).write_text(
            "".join(f"{i}\t{en}\n" for i, en in fixes if i in bad), "utf8")
        fix.write_text("".join(f"{i}\t{en}\n" for i, en in keep), "utf8")
        fixes = keep
    if fixes:
        subprocess.run([sys.executable, "-X", "utf8", "tools/batches.py", "fix", str(fix)], cwd=ROOT, check=True)
    print(f"applied {len(fixes)}; rejected {len(bad)} -> {path.with_suffix('.rejected.tsv').name if bad else '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
