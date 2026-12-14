"""One independent review of translated batches by the review agent (codex, per the harness).

    python -X utf8 tools/review_run.py b001 b002 [--agent codex] [--name NAME]

Writes work/review/NAME.pairs.txt (batches.py pairs), sends docs/reviewer-brief.md + glossary.md +
docs/style-reference.md + the pairs file to $SKILL/scripts/review_agent.py and saves the report to
work/review/NAME.md. Exit code is the review agent's.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("batches", nargs="+")
    p.add_argument("--agent", default="codex")
    p.add_argument("--name")
    a = p.parse_args()
    name = a.name or "-".join([a.batches[0], a.batches[-1]] if len(a.batches) > 1 else a.batches)
    out = ROOT / "work/review"
    out.mkdir(parents=True, exist_ok=True)
    pairs = out / f"{name}.pairs.txt"
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "pairs", *a.batches,
                    "--out", str(pairs)], cwd=ROOT, check=True)
    parts = [("docs/reviewer-brief.md", ROOT / "docs/reviewer-brief.md"), ("glossary.md", ROOT / "glossary.md"),
             ("docs/style-reference.md", ROOT / "docs/style-reference.md"), (pairs.name, pairs)]
    prompt = "\n\n".join(f"===== {label} =====\n{path.read_text('utf8')}" for label, path in parts)
    prompt += "\n\nFollow the reviewer brief above for this pairs file and reply with only the report."
    rc = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), a.agent,
                         "--out", str(out / f"{name}.md")], input=prompt.encode("utf8"), cwd=ROOT).returncode
    print(f"review {name}: exit {rc}, report {out / (name + '.md')}")
    sys.exit(rc)


if __name__ == "__main__":
    main()
