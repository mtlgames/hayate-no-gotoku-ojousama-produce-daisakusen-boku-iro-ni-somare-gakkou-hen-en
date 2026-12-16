"""Draw every catalogued string through the game's own dialogue window.

    python -X utf8 tools/coverage.py [--jobs 4]

Runs are resumable. A change to the text engine (ARM9, overlays, the three
NFTR fonts) or the viewer archives the old run tree, because textcover must
never count a string merely because an older build displayed it. A chunk is
reused only when its ids and exact string bytes match too, so a graphics-only
rebuild redraws nothing and a script edit redraws only the chunks it touched.
The viewer logs stable synthetic ids from build/strings.tsv, not transient RAM
addresses. Per-string screenshots are disabled here; visual QA uses targeted
widest-string viewer runs and the scene tour.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

from ndspy.rom import NintendoDSRom

from skill import SCRIPTS
from view_strings import block, write_string_table

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "build/hayate_en.nds"
OUT = ROOT / "work/qa/cover"
INPUTS = [ROOT / "tools/debug/viewer.lua", ROOT / "tools/debug/warp.lua",
          ROOT / "tools/view_strings.py", ROOT / "tools/coverage.py"]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


FONTS = ("Font/LC_H.NFTR", "Font/LC_V.NFTR", "Font/LC_VR.NFTR")


def version(nds):
    """Everything that decides how a string is drawn, but not the strings."""
    h = hashlib.sha256()
    h.update(nds.arm9)
    for _, overlay in sorted(nds.loadArm9Overlays().items()):
        h.update(overlay.data)
    for name in FONTS:
        h.update(nds.getFileByName(name))
    return h.hexdigest() + "".join(digest(p) for p in INPUTS)


def text_digest(rows):
    return hashlib.sha256(block(rows)).hexdigest()


def chunks(rows, limit=4000):
    """Greedy blocks below the viewer's 4096-byte COMMON_INIT boundary."""
    out, current = [], []
    for key, value in rows.items():
        candidate = current + [(key, value[1])]
        if current and len(block(candidate)) > limit:
            out.append(current)
            current = [(key, value[1])]
        else:
            current = candidate
        if len(block(current)) > 4096:
            raise ValueError(f"{key} exceeds the viewer's VM literal limit")
    if current:
        out.append(current)
    return out


def completed(run, ids, text):
    """A resume entry is valid only with its exact ids, bytes and complete log."""
    stamp = run / "completed.json"
    log = run / "log.txt"
    if not stamp.is_file() or not log.is_file():
        return False
    try:
        saved = json.loads(stamp.read_text("utf8"))
        if saved["ids"] != ids or saved.get("text") != text:
            return False
        lines = log.read_text("utf8").splitlines()
        seen = [line.split()[1] for line in lines if line.startswith("VIEW ")]
        return seen == ids and sum(line.startswith("TEXT ") for line in lines) == len(ids)
    except (KeyError, ValueError, IndexError):
        return False


def run_one(rom, out, number, rows):
    name = f"c{number:04d}"
    run = out / name
    ids = [key for key, _ in rows]
    text = text_digest(rows)
    if completed(run, ids, text):
        return name, None
    logs = out / "_logs"
    logs.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/view_strings.py"),
           "--coverage", "--rom", str(rom), "--out", str(run), *ids]
    last = None
    for attempt in range(1, 4):
        if run.exists():
            shutil.rmtree(run)
        run.mkdir(parents=True)
        with (logs / f"{name}.driver.log").open("w", encoding="utf8") as driver:
            rc = subprocess.run(cmd, cwd=ROOT, stdout=driver, stderr=subprocess.STDOUT).returncode
        if rc == 0 and completed_log(run, ids):
            (run / "completed.json").write_text(json.dumps({"ids": ids, "text": text}, indent=2) + "\n", "utf8")
            return name, None
        last = f"exit {rc}; see {(logs / (name + '.driver.log')).relative_to(ROOT)}"
    return name, last


def completed_log(run, ids):
    """Check the subprocess result before writing its resume stamp."""
    log = run / "log.txt"
    if not log.is_file():
        return False
    lines = log.read_text("utf8").splitlines()
    seen = [line.split()[1] for line in lines if line.startswith("VIEW ")]
    return seen == ids and sum(line.startswith("TEXT ") for line in lines) == len(ids)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROM)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args(argv)
    rom, out = args.rom.resolve(), args.out.resolve()
    nds = NintendoDSRom.fromFile(str(rom))
    rows = write_string_table(nds, ROOT / "build/strings.tsv")
    groups = chunks(rows)
    key = version(nds)
    stamp = out / "inputs.json"
    if out.exists() and (not stamp.is_file() or json.loads(stamp.read_text("utf8")).get("version") != key):
        old = out.with_name(out.name + "_old_" + time.strftime("%Y%m%d_%H%M%S"))
        out.rename(old)
        print(f"archived stale coverage to {old.relative_to(ROOT)}", flush=True)
    out.mkdir(parents=True, exist_ok=True)
    stamp.write_text(json.dumps({"version": key, "chunks": len(groups)}, indent=2) + "\n", "utf8")
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        jobs = [pool.submit(run_one, rom, out, i, group) for i, group in enumerate(groups, 1)]
        failures = []
        for done, future in enumerate(as_completed(jobs), 1):
            name, error = future.result()
            if error:
                failures.append(f"{name}: {error}")
            print(f"[{done}/{len(groups)}] {name}: {error or 'ok'}", flush=True)
    if failures:
        print("\n".join("MISS " + failure for failure in failures), file=sys.stderr)
        return 1
    table = ROOT / "build/strings.tsv"
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "textcover.py"),
           str(out), str(table)]
    return subprocess.run(cmd, cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
