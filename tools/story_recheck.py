"""Story pass re-check after fixes: the review agent confirms a chapter's reported issues are resolved and that no
line changed since the full read broke continuity, voice, glossary or a joke. Writes the "fixed" (or "issue")
verdict qa_gate.py counts.

    python -X utf8 tools/story_recheck.py --since GITREF work/qa/story/chapters/NN_name.txt [...] [--jobs 4]

GITREF is the commit whose script/ the full read saw. The report read is work/qa/story/NN_name.md (Critical and
Important lines); changed lines come from script/ at GITREF vs now, shown with 4 entries of context each side.
Output: work/qa/story/recheck/NN_name.md (the agent's reply) and work/qa/story/verdicts/NN_name.recheck.tsv.
Run after `batches.py chapters` + `qa_gate.py init`, so the verdict is newer than the chapter's change.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

STORY = ROOT / "work/qa/story"
HEAD = re.compile(r"^>> (\S+) \| ([^|]*)\| (.*)$")

BRIEF = """You re-check one chapter of an English fan translation of a Japanese visual novel after fixes.
A full story read of this chapter reported the issues in PART A; the controller then rewrote lines. PART B lists
every line changed since that read (OLD -> NEW), with surrounding entries as context (`>> id | speaker | JP` then
the English). Glossary and names: the glossary at the end. Dialogue boxes wrap automatically; `@n` is a line
break, `@1`/`%1` are the player's name.

Judge only: (A) is each reported issue resolved by the current English (it need not be the reviewer's exact
wording)? (B) does any changed line misread the Japanese, break continuity with its context, drift from the
speaker's voice, break a glossary name, or lose a joke or callback? Ignore taste-level nitpicks: those are not
issues here.

Reply with only these lines, tab-separated:
one line per PART A issue and per PART B change:  <id>\t<ok|issue>\t<short note; for issue, a corrected English line>
and last:  VERDICT\t<fixed|issue>\t<one-sentence summary>   (fixed only when every line above is ok)
"""


def script_en(ref=None):
    out = {}
    if ref:
        names = subprocess.run(["git", "ls-tree", "--name-only", ref, "script/"], cwd=ROOT, capture_output=True,
                               text=True, encoding="utf8").stdout.split()
        for n in names:
            if not n.endswith(".json"):
                continue
            t = subprocess.run(["git", "show", f"{ref}:{n}"], cwd=ROOT, capture_output=True, text=True,
                               encoding="utf8").stdout
            for e in json.loads(t):
                out[e["id"]] = e.get("en", "")
    else:
        for f in (ROOT / "script").glob("*.json"):
            for e in json.loads(f.read_text("utf8")):
                out[e["id"]] = e.get("en", "")
    return out


def entries(chapter):
    lines = chapter.read_text("utf8").splitlines()
    out, i = [], 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if m:
            en = lines[i + 1].strip() if i + 1 < len(lines) and not lines[i + 1].startswith(">>") else ""
            out.append((m.group(1), m.group(2).strip(), m.group(3), en))
        i += 1
    return out


def reported(report):
    if not report.is_file():
        return []
    keep, level = [], None
    for line in report.read_text("utf8").splitlines():
        h = line.strip().lstrip("#").strip().lower()
        if line.lstrip().startswith("#"):
            level = h if h.startswith(("critical", "important")) else None
            continue
        if level and line.strip() and line.strip().lower() != "none.":
            keep.append(line.strip())
    return keep


def build(chapter, old, new, glossary):
    es = entries(chapter)
    ids = [e[0] for e in es]
    changed = [i for i, e in enumerate(es) if old.get(e[0], "") != new.get(e[0], "")]
    issues = reported(STORY / f"{chapter.stem}.md")
    show = set()
    for i in changed:
        show |= set(range(max(0, i - 4), min(len(es), i + 5)))
    b = []
    prev = None
    for i in sorted(show):
        if prev is not None and i != prev + 1:
            b.append("   [...]")
        eid, spk, jp, en = es[i]
        b.append(f">> {eid} | {spk} | {jp}")
        if i in changed:
            b.append(f"   OLD: {old.get(eid, '')}\n   NEW: {new.get(eid, '')}")
        else:
            b.append(f"   {en}")
        prev = i
    a = "\n".join(issues) or "(none)"
    prompt = (f"{BRIEF}\n===== PART A: reported issues =====\n{a}\n\n===== PART B: changed lines =====\n"
              + ("\n".join(b) or "(none)") + f"\n\n===== glossary.md =====\n{glossary}\n")
    return prompt, len(issues), len(changed), ids


def run(chapter, old, new, glossary, agent):
    prompt, n_a, n_b, _ = build(chapter, old, new, glossary)
    out = STORY / "recheck" / f"{chapter.stem}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    rc = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), agent,
                         "--out", str(out)], input=prompt.encode("utf8"), cwd=ROOT,
                        capture_output=True).returncode
    text = out.read_text("utf8") if out.is_file() else ""
    m = re.search(r"^VERDICT\t(fixed|issue)\t(.*)$", text, re.M)
    if rc or not m:
        return f"{chapter.stem}: no verdict (exit {rc}), see {out}"
    (ROOT / "work/qa/story/verdicts" / f"{chapter.stem}.recheck.tsv").write_text(
        f"{chapter.stem}\t{m.group(1)}\trecheck: {m.group(2).strip()}\n", "utf8")
    bad = [line for line in text.splitlines() if "\tissue\t" in line and not line.startswith("VERDICT")]
    return f"{chapter.stem}: {m.group(1)} (A {n_a}, B {n_b})" + "".join(f"\n    {x[:220]}" for x in bad)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("chapters", nargs="+")
    p.add_argument("--since", required=True)
    p.add_argument("--agent", default="codex")
    p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    old, new = script_en(a.since), script_en()
    glossary = (ROOT / "glossary.md").read_text("utf8")
    with ThreadPoolExecutor(a.jobs) as ex:
        for line in ex.map(lambda c: run(Path(c), old, new, glossary, a.agent), a.chapters):
            print(line, flush=True)


if __name__ == "__main__":
    main()
