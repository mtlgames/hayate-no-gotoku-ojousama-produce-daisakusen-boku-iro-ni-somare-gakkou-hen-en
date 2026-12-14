"""Regenerate YHQJ debug states and prove the in-game string viewer."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys

from ndspy.rom import NintendoDSRom

from skill import SCRIPTS

sys.path.append(SCRIPTS)
import scene_states

ROM = Path("build/hayate_en.nds")
WARP = Path("tools/debug/warp.lua")
SCENES = Path("tools/debug/scenes.tsv")
OUT = Path("work/states")


def inventory():
    rows = scene_states.read_scenes(SCENES)
    names = {name for name, *_ in rows}
    assert len(names) == len(rows)
    rom = NintendoDSRom.fromFile(str(ROM))
    scripts = {Path(rom.filenames.filenameOf(i)).stem for i in range(2487, 2684)}
    required = {s for s in scripts if s.startswith(("adv_", "sys_"))}
    required.update(re.findall(r"^  (\w+)=\{", WARP.read_text("utf8"), re.M))
    required.update(f"move_{i}" for i in range(18))
    required.update(f"venue_{i}" for i in range(2, 11))
    required.update(f"{n}_play" for n in ("mayonbee", "yukiji", "penguin", "road_fighter", "heayan", "butler"))
    assert not required - names, sorted(required - names)
    return rows


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def proof(name, frames):
    run = OUT / "_run" / name
    if scene_states.last_mark(run) != "SCENE_OK":
        return None
    log = run / "log.txt"
    if f"final frame {frames}" not in log.read_text("utf8").splitlines():
        return None
    state, shot = OUT / (name+".dst"), OUT / (name+".png")
    if not all(p.is_file() and p.stat().st_size for p in (state, shot)):
        return None
    return " ".join(map(digest, (state, shot, log)))


def regenerate(rows, version):
    # Resume only the rows with matching inputs, state, proof and successful log.
    # An emulator timeout must never leave an older state eligible on retry.
    scratch = OUT / "_previous"
    scratch.mkdir(exist_ok=True)
    for name, addr, val, frames in rows:
        state = OUT / (name+".dst")
        stamp = OUT / "_run" / name / "verified.txt"
        key = f"{version} {addr} {val} {frames} "
        if state.exists():
            hashes = proof(name, frames)
            if not hashes or not stamp.exists() or stamp.read_text() != key + hashes:
                state.replace(scratch / state.name)
    for jobs in ("6", "1"):
        cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS)/"scene_states.py"),
               "regen", str(SCENES), "--rom", str(ROM), "--warp", str(WARP),
               "--out", str(OUT), "--jobs", jobs, "--resume"]
        rc = subprocess.run(cmd).returncode
        if rc == 0:
            break
        if jobs != "1":
            print("Retrying missing states with one emulator", flush=True)
    if version != digest(ROM) + digest(WARP) or rows != inventory():
        sys.exit("Debug inputs changed during regeneration")
    for name, addr, val, frames in rows:
        hashes = proof(name, frames)
        if hashes:
            stamp = OUT / "_run" / name / "verified.txt"
            stamp.write_text(f"{version} {addr} {val} {frames} {hashes}")
        elif not rc:
            sys.exit(f"missing proof for {name}")
    if rc:
        sys.exit(rc)


def main():
    regenerate(inventory(), digest(ROM) + digest(WARP))
    subprocess.run([sys.executable, "-X", "utf8", "tools/view_strings.py",
                    "2487:012E", "arm:101108", "2487:0142"], check=True)


if __name__ == "__main__":
    main()
