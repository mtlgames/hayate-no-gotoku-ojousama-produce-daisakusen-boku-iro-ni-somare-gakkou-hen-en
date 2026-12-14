"""check.py: the one-command check (pre-commit hook).

    python -X utf8 tools/check.py

Runs the common checks (pytest, batches.py lint, script_tool.py sync --check), then builds the English ROM into
a temporary directory and runs boxes.py, the independent write/graphics/container audit, and jp_left.py scans.
Exit 0 only if all pass.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.append(str(ROOT / "tools"))

from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]


def run(cmd):
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT).returncode


def run_common():
    """Tests, text lint, and sync check (shared with tools/phase7_check.py to avoid recursion)."""
    rc = run(PY + ["-m", "pytest", "-q", "tests"])
    if (ROOT / "script").is_dir():
        rc = rc or run(PY + ["tools/batches.py", "lint"])
        rc = rc or run(PY + ["tools/script_tool.py", "sync", "--check"])
    return rc


def run_insertion_checks(orig_bytes, new_bytes, text_tsv, writes_tsv, rom_path=None):
    """Run boxes.py and the full independent write/graphics/container/jp_left audit."""
    rc = run(PY + [str(Path(SCRIPTS) / "boxes.py"), str(text_tsv), "docs/boxes.tsv"])
    if rc:
        return rc
    import audit
    bad, summary = audit.audit_rom(orig_bytes, new_bytes, writes_tsv, rom_path=rom_path)
    print("\n".join(bad) if bad else summary, flush=True)
    return 1 if bad else 0


def main():
    rc = run_common()
    orig_path = ROOT / "rom/hayate.nds"
    if not rc and (ROOT / "script").is_dir() and orig_path.is_file() and (ROOT / "work/extract").is_dir():
        import build as rom_build
        import check_rom
        check_rom.check()
        orig_bytes = orig_path.read_bytes()
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            writes = {}
            new_bytes = rom_build.build(orig_bytes, "english", out_dir=td, writes=writes)
            writes_tsv = td / "writes.tsv"
            rom_build.write_log(writes, writes_tsv)
            rc = run_insertion_checks(orig_bytes, new_bytes, td / "text.tsv", writes_tsv)
    sys.exit(rc)


if __name__ == "__main__":
    main()
