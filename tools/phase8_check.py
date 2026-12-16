"""Phase 8 done-when, one command (exit 0 only when all hold).

    python -X utf8 tools/phase8_check.py

Build/tests/smoke; all catalogued strings drawn by the viewer; 274 cold-
boot EN and JP scene tours; full boot flow; stress cases; widest strings; choice
ink measurements; graphics-survey flow proof; independent visual-QA verdicts.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
QG = str(Path(SCRIPTS) / "qa_gate.py")
TC = str(Path(SCRIPTS) / "textcover.py")
EMU = str(Path(SCRIPTS) / "emu.py")


def run(args):
    print("$", " ".join(map(str, args)), flush=True)
    return subprocess.run(PY + [str(a) for a in args], cwd=ROOT).returncode


def main():
    steps = [
        ["build.py"],
        ["tools/check.py"],
        [EMU, "build/hayate_en.nds", "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt", "--smoke"],
        # 8 emulators: ~90 MB each, one core each; the host has 20 threads.
        ["tools/coverage.py", "--jobs", 8],
        [TC, "work/qa/cover", "build/strings.tsv"],
        ["tools/tour.py", "--jobs", 8],
        ["tools/tour.py", "--rom", "rom/hayate.nds", "--out", "work/qa/tour_jp", "--jobs", 8],
        ["tools/boot_check.py"],
        ["tools/boot_check.py", "--rom", "rom/hayate.nds", "--out", "work/qa/boot_jp",
         "--sheets", "work/qa/tour_jp/sheets"],
        ["tools/stress.py", "--jobs", 2],
        ["tools/stress.py", "--rom", "rom/hayate.nds", "--out", "work/qa/stress_jp",
         "--sheets", "work/qa/tour_jp/sheets", "--no-viewer", "--jobs", 2],
        ["tools/name_check.py"],
        ["tools/name_check.py", "--rom", "rom/hayate.nds", "--out", "work/qa/name_w_jp",
         "--sheets", "work/qa/tour_jp/sheets"],
        ["tools/widest.py", "--jobs", 2],
        ["tools/choice_check.py"],
        ["tools/graphics_flow_check.py"],
        [QG, "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts"],
        [QG, "init", "work/qa/manifest.tsv", "work/qa/tour/sheets", "--glob", "*.png",
         "--build", "build/hayate_en.nds", "--text-src", "script/**", "--export", "build/text.tsv",
         "--cover", "work/qa/cover", "--strings", "build/strings.tsv"],
        [QG, "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"],
    ]
    for step in steps:
        rc = run(step)
        if rc:
            sys.exit(rc)


if __name__ == "__main__":
    main()
