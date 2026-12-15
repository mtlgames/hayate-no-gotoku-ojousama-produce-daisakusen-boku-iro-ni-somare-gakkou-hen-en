"""Cold-boot visual tour of every debug scene, with readable contact sheets.

    python -X utf8 tools/tour.py [--jobs 4]
    python -X utf8 tools/tour.py --rom rom/hayate.nds --out work/qa/tour_jp --jobs 4
    python -X utf8 tools/tour.py appeal results move_0   # scoped re-tour

Each scene proves its RAM flag. English and Japanese runs use identical warp
inputs and frame numbers. Sheets live in OUT/sheets; emulator files live in
OUT/_run so qa_gate sees only the reviewed images. A changed ROM/warp/tour
invalidates every per-scene resume stamp; naming scenes re-tours only those.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "build/hayate_en.nds"
OUT = ROOT / "work/qa/tour"
SCENES = ROOT / "tools/debug/scenes.tsv"
WARP = ROOT / "tools/debug/warp.lua"
EMU = Path(SCRIPTS) / "emu.py"
SHEET = Path(SCRIPTS) / "sheet.py"


def read_scenes():
    rows = []
    for line in SCENES.read_text("utf8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            name, flag, frames = line.split()
            rows.append((name, flag, int(frames)))
    return rows


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def parameters(scene, flag, frames):
    """Extra flow shots: all move lettering, minigames, results and credits."""
    name = scene
    if name == "credits_full":
        return dict(scene="credits", flag="02213D9C=2E", frames=6000, every=120, last=False)
    every = None
    if name.startswith("move_"):
        every = 30
    elif name in {"credits", "ending", "the_end", "results", "loss", "performance", "battle"}:
        every = 60
    elif name.endswith("_play"):
        every = 90
    elif name.startswith(("adv_", "sys_")):
        every = 120
    return dict(scene=scene, flag=flag, frames=frames, every=every, last=True)


def shots_for(p):
    if p["scene"] == "battle":
        return [990, 1200, 1440, 1900, 2090, 2240, 2340, 2600, 2800, p["frames"]]
    if p["every"]:
        shots = list(range(p["every"], p["frames"] + 1, p["every"]))
        return shots + ([] if shots[-1] == p["frames"] else [p["frames"]])
    return [p["frames"]]


def make_sheets(run, sheets, name, dialogue):
    sheets.mkdir(parents=True, exist_ok=True)
    # Delete only this scene's pages: "rent" must not erase "rental",
    # nor "credits" erase "credits_full" during a parallel sheets rebuild.
    # venue_2 .. venue_10 are separate warps, not pages of venue.
    cleanup = list(sheets.glob(name + ".png"))
    if name != "venue":
        cleanup += list(sheets.glob(name + "_[0-9]*.png"))
    cleanup += list(sheets.glob(name + "_dialogue*.png"))
    for path in cleanup:
        path.unlink()
    base = [sys.executable, "-X", "utf8", str(SHEET), str(run), "--from", "360",
            "--rotate", "270", "--zoom", "2", "--div", "1"]
    subprocess.run(base + ["--changed", "0.02", "--cols", "2", "--max", "4", "--out", str(sheets / (name + ".png"))],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    if dialogue:
        # Sparse English ink can finish typing below the scene's 2% change threshold.
        subprocess.run(base + ["--changed", "0.001", "--crop", "0,192,112,192", "--cols", "4", "--max", "16",
                               "--out", str(sheets / (name + "_dialogue.png"))],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)


def scene_ok(run, last=True):
    log = run / "log.txt"
    if not log.is_file():
        return False
    marks = [line.split()[0] for line in log.read_text("utf8", errors="replace").splitlines()
             if line.startswith(("SCENE_OK", "SCENE_FAIL"))]
    return bool(marks) and (marks[-1] == "SCENE_OK" if last else "SCENE_OK" in marks)


def run_one(rom, out, key, p):
    name = p.pop("name")
    run = out / "_run" / name
    sheets = out / "sheets"
    stamp = run / "completed.json"
    expected = {"version": key, "parameters": p, "shots": shots_for(p)}
    if stamp.is_file():
        try:
            if json.loads(stamp.read_text("utf8")) == expected and scene_ok(run, p["last"]) \
                    and (sheets / (name + ".png")).is_file():
                return name, None
        except ValueError:
            pass
    logs = out / "_logs"
    logs.mkdir(parents=True, exist_ok=True)
    shots = ",".join(map(str, expected["shots"]))
    cmd = [sys.executable, "-X", "utf8", str(EMU), str(rom), "--out", str(run),
           "--script", str(WARP), "--var", f"SCENE='{p['scene']}'"]
    if name.startswith("adv_") and name[-3:] in ("_28", "_29", "_30", "_31", "_32"):
        cmd += ["--var", f"TALK_TOPIC={int(name[-2:]) % 4}"]
    addr, val = p["flag"].split("=")
    cmd += ["--var", f"SCENE_FLAG=0x{addr}", "--var", f"SCENE_VAL=0x{val}",
            "--frames", str(p["frames"]), "--shots", shots, "--stall", "300", "--smoke"]
    error = None
    for _ in range(2):
        if run.exists():
            shutil.rmtree(run)
        run.mkdir(parents=True)
        with (logs / (name + ".driver.log")).open("w", encoding="utf8") as driver:
            rc = subprocess.run(cmd, cwd=ROOT, stdout=driver, stderr=subprocess.STDOUT).returncode
        if rc == 0 and scene_ok(run, p["last"]):
            make_sheets(run, sheets, name, p["scene"].startswith(("adv_", "sys_")))
            stamp.write_text(json.dumps(expected, indent=2) + "\n", "utf8")
            return name, None
        error = f"exit {rc} or scene flag; see {(logs / (name + '.driver.log')).relative_to(ROOT)}"
    return name, error


def sheets_only(out, key, p):
    """Re-crop existing raw frames after a sheet-layout change, not a ROM change."""
    name = p.pop("name")
    run = out / "_run" / name
    expected = {"version": key, "parameters": p, "shots": shots_for(p)}
    if not scene_ok(run, p["last"]):
        return name, "no successful raw run; re-tour this scene"
    make_sheets(run, out / "sheets", name, p["scene"].startswith(("adv_", "sys_")))
    (run / "completed.json").write_text(json.dumps(expected, indent=2) + "\n", "utf8")
    return name, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenes", nargs="*", help="only these scene names (default: all, plus credits_full)")
    ap.add_argument("--rom", type=Path, default=ROM)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--sheets-only", action="store_true",
                    help="rebuild sheets from existing raw frames without booting")
    args = ap.parse_args(argv)
    rom, out = args.rom.resolve(), args.out.resolve()
    rows = read_scenes() + [("credits_full", "02213D9C=2E", 6000)]
    wanted = set(args.scenes)
    rows = [row for row in rows if not wanted or row[0] in wanted]
    missing = wanted - {row[0] for row in rows}
    if missing:
        ap.error("unknown scenes: " + ", ".join(sorted(missing)))
    key = "".join(digest(path) for path in (rom, WARP, SCENES, Path(__file__)))
    out.mkdir(parents=True, exist_ok=True)
    failures = []
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        jobs = []
        for scene, flag, frames in rows:
            p = parameters(scene, flag, frames)
            p["name"] = scene
            if args.sheets_only:
                jobs.append(pool.submit(sheets_only, out, key, p))
            else:
                jobs.append(pool.submit(run_one, rom, out, key, p))
        for done, future in enumerate(as_completed(jobs), 1):
            name, error = future.result()
            if error:
                failures.append(f"{name}: {error}")
            print(f"[{done}/{len(jobs)}] {name}: {error or 'ok'}", flush=True)
    if failures:
        print("\n".join("MISS " + failure for failure in failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
