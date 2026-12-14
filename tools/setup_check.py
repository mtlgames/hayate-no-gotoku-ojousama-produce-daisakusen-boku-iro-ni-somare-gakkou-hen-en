"""setup_check.py: Phase 0's check, runnable from any shell (cmd.exe leaves "$(python tools/skill.py)" unexpanded).

    python -X utf8 tools/setup_check.py
Builds the ROM, then runs the skill's doctor (--guard) with the boot smoke. Exit 0 only if all pass.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill import SCRIPTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ('python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/hayate_en.nds '
         '--out work/qa/smoke --route tools/routes/boot.txt --smoke')


def run(cmd):
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT).returncode


def main():
    py = [sys.executable, "-X", "utf8"]
    rc = run(py + ["build.py"])
    rc = rc or run(py + [str(Path(SCRIPTS) / "doctor.py"), ".", "--guard", "--smoke", SMOKE])
    sys.exit(rc)


if __name__ == "__main__":
    main()
