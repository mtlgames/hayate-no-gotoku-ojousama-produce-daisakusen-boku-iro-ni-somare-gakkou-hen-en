"""Cold-boot the un-warped title flow and capture copyright/title/menu graphics.

    python -X utf8 tools/boot_check.py
    python -X utf8 tools/boot_check.py --rom rom/hayate.nds --out work/qa/boot_jp \
        --sheets work/qa/tour_jp/sheets
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROOT / "build/hayate_en.nds")
    ap.add_argument("--out", type=Path, default=ROOT / "work/qa/boot")
    ap.add_argument("--sheets", type=Path, default=ROOT / "work/qa/tour/sheets")
    args = ap.parse_args(argv)
    args.sheets.mkdir(parents=True, exist_ok=True)
    inputs = [args.rom, ROOT / "tools/routes/boot.txt", ROOT / "tools/boot_check.py"]
    key = "".join(digest(path) for path in inputs)
    stamp = args.out / "completed.json"
    if stamp.is_file() and json.loads(stamp.read_text("utf8")).get("version") == key \
            and (args.sheets / "boot.png").is_file():
        print("boot: cached sheet")
        return 0
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(args.rom),
                    "--out", str(args.out), "--route", "tools/routes/boot.txt",
                    "--shots", "300,600,890,1100,1500", "--smoke"], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "sheet.py"), str(args.out),
                    "--rotate", "270", "--zoom", "2", "--div", "1", "--cols", "2", "--max", "6",
                    "--out", str(args.sheets / "boot.png")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    stamp.write_text(json.dumps({"version": key}, indent=2) + "\n", "utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
