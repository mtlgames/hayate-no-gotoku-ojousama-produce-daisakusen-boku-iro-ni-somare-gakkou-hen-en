"""Cold-boot FAST-style RAM stress cases and live substitution checks.

    python -X utf8 tools/stress.py [--jobs 2]
    python -X utf8 tools/stress.py --rom rom/hayate.nds --out work/qa/stress_jp \
        --sheets work/qa/tour_jp/sheets --no-viewer

Cases cover widest save names, 0/1/max numeric fields, contest name/venue/round/
attribute substitutions (including even-pair padding), full ASCII glyphs, and
ADV name/greeting expansions. Full-list states are in the main tour: coordinate,
appeal, gallery, voice, music, results and loss. Each case is a fresh cold boot;
no old savestate or user save is involved.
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
EMU = Path(SCRIPTS) / "emu.py"
SHEET = Path(SCRIPTS) / "sheet.py"
CASES = {
    **{f"stress_{name}": dict(scene=name, flag=f"02213D9C={mode:02X}", test="versus_data",
                              frames=690, vars={})
       for name, mode in [("data_select", 61), ("data_list", 64), ("data_send", 65), ("storage", 68)]},
    "stress_date_max": dict(scene="save", flag="02213D9C=09", test="date", frames=720,
                            vars={"STRESS_NAME": '"WWWWWWWWWWWW"', "STRESS_NUM": 99,
                                  "STRESS_MONTH": 12, "STRESS_DAY": 31}),
    "stress_date_min": dict(scene="save", flag="02213D9C=09", test="date", frames=720,
                            vars={"STRESS_NAME": '"W"', "STRESS_NUM": 0,
                                  "STRESS_MONTH": 1, "STRESS_DAY": 0}),
    "stress_values": dict(scene="audience", flag="02213D9C=1D", test="values", frames=730, vars={}),
    "stress_rivals": dict(scene="audience", flag="02213D9C=1D", test="rivals", frames=730, vars={}),
}


def run_case(rom, out, sheets, name, case):
    run = out / "_run" / name
    if run.exists():
        shutil.rmtree(run)
    run.mkdir(parents=True)
    shots = ",".join(map(str, range(case["frames"] - 60, case["frames"] + 1, 30)))
    cmd = [sys.executable, "-X", "utf8", str(EMU), str(rom), "--out", str(run),
           "--script", "tools/debug/warp.lua", "--script", "tools/debug/measure.lua",
           "--var", f"SCENE='{case['scene']}'", "--var", f"TEST='{case['test']}'"]
    addr, val = case["flag"].split("=")
    cmd += ["--var", f"SCENE_FLAG=0x{addr}", "--var", f"SCENE_VAL=0x{val}"]
    for key, value in case["vars"].items():
        cmd += ["--var", f"{key}={value}"]
    cmd += ["--frames", str(case["frames"]), "--shots", shots, "--stall", "300", "--smoke"]
    with (out / "_logs" / (name + ".log")).open("w", encoding="utf8") as log:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    marks = [line for line in (run / "log.txt").read_text("utf8").splitlines()
             if line.startswith(("SCENE_OK", "SCENE_FAIL"))] if (run / "log.txt").is_file() else []
    if rc or not marks or not marks[-1].startswith("SCENE_OK"):
        return name, f"exit {rc} or scene flag"
    if case["test"] == "versus_data":
        slots = {line.split()[-1] for line in (run / "log.txt").read_text("utf8").splitlines()
                 if line.startswith("VERSUS ")}
        if not {"0", "1", "2"} <= slots:
            return name, "missing versus slot"
    cmd = [sys.executable, "-X", "utf8", str(SHEET), str(run), "--rotate", "270", "--zoom", "2",
           "--div", "1", "--cols", "2", "--max", "4", "--out", str(sheets / (name + ".png"))]
    rc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.DEVNULL).returncode
    return name, f"sheet exit {rc}" if rc else None


def viewer(rom, out, sheets):
    run = out / "_run" / "stress_viewer"
    if run.exists():
        shutil.rmtree(run)
    cmd = [sys.executable, "-X", "utf8", "tools/view_strings.py", "--rom", str(rom),
           "--out", str(run), "names", "greetings", "ascii", "symbols",
           "2635:01F9", "2635:01F9#2"]
    with (out / "_logs" / "stress_viewer.log").open("w", encoding="utf8") as log:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    if rc:
        return f"viewer exit {rc}"
    cmd = [sys.executable, "-X", "utf8", str(SHEET), str(run), "--crop", "0,192,112,192",
           "--rotate", "270", "--zoom", "2", "--div", "1", "--cols", "2", "--max", "6",
           "--out", str(sheets / "stress_viewer.png")]
    return subprocess.run(cmd, cwd=ROOT, stdout=subprocess.DEVNULL).returncode


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROOT / "build/hayate_en.nds")
    ap.add_argument("--out", type=Path, default=ROOT / "work/qa/stress")
    ap.add_argument("--sheets", type=Path, default=ROOT / "work/qa/tour/sheets")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--no-viewer", action="store_true")
    args = ap.parse_args(argv)
    rom, out, sheets = args.rom.resolve(), args.out.resolve(), args.sheets.resolve()
    for path in (out / "_run", out / "_logs", sheets):
        path.mkdir(parents=True, exist_ok=True)
    inputs = [rom, ROOT / "tools/debug/warp.lua", ROOT / "tools/debug/measure.lua",
              ROOT / "tools/stress.py", ROOT / "tools/view_strings.py", ROOT / "tools/debug/viewer.lua"]
    key = "".join(digest(path) for path in inputs)
    stamp = out / "completed.json"
    expected = [sheets / (name + ".png") for name in CASES]
    if not args.no_viewer:
        expected.append(sheets / "stress_viewer.png")
    if stamp.is_file() and json.loads(stamp.read_text("utf8")).get("version") == key \
            and all(path.is_file() for path in expected):
        print(f"stress: {len(expected)} cached sheets")
        return 0
    failures = []
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        jobs = [pool.submit(run_case, rom, out, sheets, name, case) for name, case in CASES.items()]
        for future in as_completed(jobs):
            name, error = future.result()
            if error:
                failures.append(f"{name}: {error}")
            print(f"{name}: {error or 'ok'}", flush=True)
    if not args.no_viewer:
        rc = viewer(rom, out, sheets)
        if rc:
            failures.append(f"stress_viewer: {rc}")
        print(f"stress_viewer: {rc or 'ok'}", flush=True)
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    stamp.write_text(json.dumps({"version": key}, indent=2) + "\n", "utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
