"""Story pass: one independent read of a whole chapter by the review agent (codex, per the harness).

    python -X utf8 tools/story_run.py work/qa/story/chapters/NN_name.txt [--agent codex]

Sends docs/story-reviewer-brief.md + docs/synopsis.md + docs/style-reference.md + glossary.md + the chapter file to
$SKILL/scripts/review_agent.py and saves the report to work/qa/story/NN_name.md. Apply it with
`tools/review_apply.py work/qa/story/NN_name.md --write` (same report format as the batch reviews).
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
    p.add_argument("chapter")
    p.add_argument("--agent", default="codex")
    a = p.parse_args()
    chapter = Path(a.chapter)
    out = ROOT / "work/qa/story" / f"{chapter.stem}.md"
    parts = [ROOT / "docs/story-reviewer-brief.md", ROOT / "docs/synopsis.md", ROOT / "docs/style-reference.md",
             ROOT / "glossary.md", chapter]
    prompt = "\n\n".join(f"===== {path.name} =====\n{path.read_text('utf8')}" for path in parts)
    prompt += "\n\nFollow the story reviewer brief above for this chapter file and reply with only the report."
    rc = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), a.agent,
                         "--out", str(out)], input=prompt.encode("utf8"), cwd=ROOT).returncode
    print(f"story {chapter.stem}: exit {rc}, report {out}")
    sys.exit(rc)


if __name__ == "__main__":
    main()
