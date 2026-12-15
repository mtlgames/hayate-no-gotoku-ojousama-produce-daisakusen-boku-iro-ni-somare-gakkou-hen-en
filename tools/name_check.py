"""Type a maximum-width player name and follow it into real opening dialogue.

    python -X utf8 tools/name_check.py

The route selects the Latin keyboard, enters twelve W glyphs, confirms the name,
and captures both the confirmation and @p expanded as "WWWWWWWWWWWW-san" in the
opening. This is a real input flow, not a viewer substitution.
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
    ap.add_argument("--out", type=Path, default=ROOT / "work/qa/name_w")
    ap.add_argument("--sheets", type=Path, default=ROOT / "work/qa/tour/sheets")
    args = ap.parse_args(argv)
    inputs = [args.rom, ROOT / "tools/routes/name_w_view.txt", ROOT / "tools/debug/warp.lua",
              ROOT / "tools/name_check.py"]
    key = "".join(digest(path) for path in inputs)
    stamp = args.out / "completed.json"
    if stamp.is_file() and json.loads(stamp.read_text("utf8")).get("version") == key \
            and (args.sheets / "name_w.png").is_file():
        print("name: cached sheet")
        return 0
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(args.rom),
                    "--out", str(args.out), "--script", "tools/debug/warp.lua", "--var", "SCENE='name'",
                    "--route", "tools/routes/name_w_view.txt", "--shots", "1364,2970", "--smoke"],
                   cwd=ROOT, check=True)
    log = (args.out / "log.txt").read_text("utf8")
    if "final frame 2970" not in log or "mode b" not in log:
        raise RuntimeError("name route did not reach the opening dialogue")
    args.sheets.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "sheet.py"), str(args.out),
                    "--rotate", "270", "--zoom", "2", "--div", "1", "--cols", "2", "--max", "2",
                    "--out", str(args.sheets / "name_w.png")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    stamp.write_text(json.dumps({"version": key}, indent=2) + "\n", "utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
