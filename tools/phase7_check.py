"""Phase 7 done-when, one command (exit 0 only when all hold):

    python -X utf8 tools/phase7_check.py

1. `build.py` builds build/hayate_en.nds (English script + re-imported graphics + TEX0 model textures),
   build/text.tsv, build/extra_boxes.tsv, and build/writes.tsv.
2. Common checks from tools/check.py (`pytest`, `batches.py lint`, `script_tool.py sync --check`).
3. Insertion safeguards from tools/check.py (`boxes.py build/text.tsv docs/boxes.tsv`, full independent
   container/write/graphics/texture audit via tools/audit.py + tools/romdiff.py, and jp_left.py default,
   kanji-only, and half-width scans over all 197 raw script banks, all 1,866 ARM9 slot targets with
   docs/jp_known.txt, and the banner).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.append(str(ROOT / "tools"))

import check  # noqa: E402

PY = [sys.executable, "-X", "utf8"]


def main():
    rc = subprocess.run(PY + ["build.py"], cwd=ROOT).returncode
    if not rc:
        rc = check.run_common()
    if not rc:
        orig_bytes = (ROOT / "rom/hayate.nds").read_bytes()
        new_bytes = (ROOT / "build/hayate_en.nds").read_bytes()
        rc = check.run_insertion_checks(
            orig_bytes, new_bytes, ROOT / "build/text.tsv", ROOT / "build/writes.tsv", rom_path=ROOT / "build/hayate_en.nds"
        )
    sys.exit(rc)


if __name__ == "__main__":
    main()
