"""Screenshot the three widest strings per measured text group in the real font.

    python -X utf8 tools/widest.py [--jobs 2]

This supplements (never replaces) the original-call-site scene and stress tours.
The boxes.py selection is regenerated from the current build on every run.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import OrderedDict
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from ndspy.rom import NintendoDSRom

from coverage import chunks
from skill import SCRIPTS
from view_strings import catalog, menu_preview

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/qa/widest"
SHEETS = ROOT / "work/qa/tour/sheets"


def run_group(rom, number, group):
    name = f"widest_c{number:03d}"
    run = OUT / "_run" / name
    if run.exists():
        shutil.rmtree(run)
    ids = [key for key, _ in group]
    cmd = [sys.executable, "-X", "utf8", str(ROOT / "tools/view_strings.py"),
           "--rom", str(rom), "--out", str(run), "--menu-preview", *ids]
    with (OUT / "_logs" / (name + ".log")).open("w", encoding="utf8") as log:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    if rc:
        return name, f"viewer exit {rc}"
    sheet_cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "sheet.py"), str(run),
                 "--crop", "0,192,112,192", "--rotate", "270", "--zoom", "2", "--div", "1",
                 "--cols", "4", "--max", "16", "--out", str(SHEETS / (name + ".png"))]
    rc = subprocess.run(sheet_cmd, cwd=ROOT, stdout=subprocess.DEVNULL).returncode
    return name, f"sheet exit {rc}" if rc else None


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROOT / "build/hayate_en.nds")
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args(argv)
    rom = args.rom.resolve()
    for path in (OUT / "_run", OUT / "_logs", SHEETS):
        path.mkdir(parents=True, exist_ok=True)
    pick = subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "boxes.py"),
                           "build/text.tsv", "docs/boxes.tsv", "--widest", "3"],
                          cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf8").stdout
    (OUT / "picks.tsv").write_text(pick, "utf8")
    ids = OrderedDict()
    for line in pick.splitlines():
        key = line.split("\t")[2].split("#")[0]
        ids.setdefault(key, None)
    available = menu_preview(dict(catalog(NintendoDSRom.fromFile(str(rom)))))
    missing = [key for key in ids if key not in available]
    if missing:
        raise ValueError("widest ids absent from viewer catalog: " + ", ".join(missing))
    selected = OrderedDict()
    for key in ids:
        selected[key] = available[key]
        page = 2
        while (extra := f"{key}~{page}") in available:
            selected[extra] = available[extra]
            page += 1
    groups = chunks(selected)
    inputs = [rom, ROOT / "docs/boxes.tsv", ROOT / "tools/widest.py",
              ROOT / "tools/view_strings.py", ROOT / "tools/debug/viewer.lua"]
    key = "".join(digest(path) for path in inputs)
    stamp = OUT / "completed.json"
    if stamp.is_file():
        record = json.loads(stamp.read_text("utf8"))
        cached = record.get("sheets", [])
        if record.get("version") == key and all((SHEETS / name).is_file() for name in cached) \
                and all((SHEETS / f"widest_c{i:03d}.png").is_file() for i in range(1, len(groups) + 1)):
            print(f"widest: {len(cached)} cached sheets")
            return 0
    for path in SHEETS.glob("widest_c*.png"):
        path.unlink()
    failures = []
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        jobs = [pool.submit(run_group, rom, i, group) for i, group in enumerate(groups, 1)]
        for done, future in enumerate(as_completed(jobs), 1):
            name, error = future.result()
            if error:
                failures.append(f"{name}: {error}")
            print(f"[{done}/{len(groups)}] {name}: {error or 'ok'}", flush=True)
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    produced = sorted(path.name for path in SHEETS.glob("widest_c*.png"))
    stamp.write_text(json.dumps({"version": key, "sheets": produced}, indent=2) + "\n", "utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
