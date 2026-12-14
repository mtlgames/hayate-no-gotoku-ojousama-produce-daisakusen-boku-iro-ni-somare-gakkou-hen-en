"""Record story-pass reports and apply their Critical/Important fixes, one chapter after another.

    python -X utf8 tools/story_record.py work/qa/story/chapters/NN_name.txt [...]

Per chapter: `qa_gate.py verdict work/qa/story/NN_name.md work/qa/story/verdicts/NN_name.tsv --polish docs/polish.md`
(Assessment -> verdict, Minors -> docs/polish.md), then `review_apply.py ... --write --no-minors`. Afterwards it runs
`script_tool.py sync` and `fix_drift.py` (a fix on a `same` copy is reverted by sync: unlink or fix the source).
Then regenerate: `batches.py chapters` and `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob "*.txt"`.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

PY = [sys.executable, "-X", "utf8"]


def last(cmd):
    r = subprocess.run(PY + cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf8")
    lines = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode, (lines[-1] if lines else "")


def main():
    for ch in sys.argv[1:]:
        name = Path(ch).stem
        rep = f"work/qa/story/{name}.md"
        if not (ROOT / rep).is_file():
            print(f"{name}: no report")
            continue
        _, v = last([str(Path(SKILL) / "scripts/qa_gate.py"), "verdict", rep, f"work/qa/story/verdicts/{name}.tsv",
                     "--polish", "docs/polish.md"])
        _, a = last(["tools/review_apply.py", rep, "--write", "--no-minors"])
        print(f"{name}: {v.split(': ', 1)[-1]} | {a}")
    last(["tools/script_tool.py", "sync"])
    rc, d = last(["tools/fix_drift.py", *map(str, (ROOT / "work/qa/story").glob("*.fix.tsv"))])
    print(d)
    sys.exit(rc)


if __name__ == "__main__":
    main()
