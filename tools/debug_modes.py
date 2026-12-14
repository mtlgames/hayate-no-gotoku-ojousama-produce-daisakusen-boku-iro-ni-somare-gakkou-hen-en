"""Probe dispatcher entries from cold boot. Example: python tools/debug_modes.py 7 11 41"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

from skill import SCRIPTS


def run(mode):
    out = Path(args.out) / str(mode)
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"),
           "build/hayate_en.nds", "--out", str(out), "--frames", str(args.frames),
           "--script", "tools/debug/warp.lua", "--var",
           f"MODE={mode}" if mode.isdecimal() else f"SCENE='{mode}'",
           "--script", "tools/debug/tasks.lua", "--smoke", "--timeout", "100"]
    rc = subprocess.run(cmd + extra, capture_output=True, text=True, encoding='utf8')
    if rc.returncode:
        print(mode, rc.returncode, rc.stdout[-320:], rc.stderr[-320:], flush=True)
    return rc.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modes", nargs="+")
    parser.add_argument("--out", default="work/qa/modes")
    parser.add_argument("--frames", default=660, type=int)
    parser.add_argument("--jobs", default=6, type=int)
    args, extra = parser.parse_known_args()
    with ThreadPoolExecutor(args.jobs) as pool:
        sys.exit(int(any(list(pool.map(run, args.modes)))))
