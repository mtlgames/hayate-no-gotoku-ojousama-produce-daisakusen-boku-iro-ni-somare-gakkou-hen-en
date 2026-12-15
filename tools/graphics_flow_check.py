"""Check that every graphics-survey row has cold-boot EN and JP sheet proof.

    python -X utf8 tools/graphics_flow_check.py

docs/graphics_flow.tsv maps every row of docs/re/graphics.md to real scene-tour
sheets. A '*' scene pattern expands over tools/debug/scenes.tsv. Kept-Japanese
rows are not exempt: their on-screen appearance must be reviewed too.
"""
import fnmatch
from pathlib import Path
import sys

from phase6_check import survey_rows

ROOT = Path(__file__).resolve().parents[1]


def scene_names():
    names = []
    for line in (ROOT / "tools/debug/scenes.tsv").read_text("utf8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            names.append(line.split()[0])
    return names + ["boot", "choice", "credits_full"]


def main():
    survey = survey_rows((ROOT / "docs/re/graphics.md").read_text("utf8"))
    flow = []
    for line in (ROOT / "docs/graphics_flow.tsv").read_text("utf8").splitlines():
        if line.strip() and not line.startswith("#"):
            kind, spec, scenes = line.split("\t")
            flow.append((kind, spec, scenes.split(",")))
    if [(k, s) for k, s, _ in flow] != survey:
        missing = set(survey) - {(k, s) for k, s, _ in flow}
        extra = {(k, s) for k, s, _ in flow} - set(survey)
        print(f"graphics flow does not match survey: missing={sorted(missing)}, extra={sorted(extra)}", file=sys.stderr)
        return 1
    names = scene_names()
    bad, proofs = [], set()
    for kind, spec, patterns in flow:
        scenes = []
        for pattern in patterns:
            matched = fnmatch.filter(names, pattern)
            if not matched:
                bad.append(f"{kind} {spec}: scene pattern {pattern!r} matches nothing")
            scenes.extend(matched)
        for scene in scenes:
            proofs.add(scene)
            for language in ("tour", "tour_jp"):
                path = ROOT / "work/qa" / language / "sheets" / (scene + ".png")
                if not path.is_file():
                    bad.append(f"{kind} {spec}: missing {path.relative_to(ROOT)}")
    if bad:
        print("\n".join(bad[:100]), file=sys.stderr)
        if len(bad) > 100:
            print(f"... {len(bad) - 100} more", file=sys.stderr)
        return 1
    print(f"graphics flow: {len(flow)} survey rows, {len(proofs)} cold-boot scenes, EN+JP sheets present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
