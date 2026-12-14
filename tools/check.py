"""check.py: the one-command check (pre-commit hook): every test, plus the text lint once script/ exists.

    python -X utf8 tools/check.py
Exit 0 only if all pass.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd):
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT).returncode


def main():
    rc = run([sys.executable, "-X", "utf8", "-m", "pytest", "-q", "tests"])
    if (ROOT / "script").is_dir():
        # While translation is in progress: every shipped English line passes. Phase 7 adds `lint` (complete).
        rc = rc or run([sys.executable, "-X", "utf8", "tools/batches.py", "check"])
        rc = rc or run([sys.executable, "-X", "utf8", "tools/script_tool.py", "sync", "--check"])
    sys.exit(rc)


if __name__ == "__main__":
    main()
