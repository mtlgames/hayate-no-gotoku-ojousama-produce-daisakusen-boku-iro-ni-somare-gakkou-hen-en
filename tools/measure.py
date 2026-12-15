"""Cold boot the additional marker windows, keeping named proof shots."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys

from ndspy.rom import NintendoDSRom
from marker_ink import Ink
from skill import SCRIPTS
from view_strings import block

OUT = Path("work/markers")
ROM = "build/hayate_en.nds"
# test -> scene, end frame, optional route beginning at frame 0
TESTS = {
    "choice": ("adv_00_02", 950, ""),
    "narrator": ("adv_00_02", 1280, ""),
    "date": ("save", 720, ""),
    "values": ("audience", 730, ""),
    "room": ("room", 1910, "950 -" + ";8 t163,140;112 -"*8),
    "travel": ("campus", 1350, "990 -;6 t167,155;90 -;6 t18,168;90 -;6 t18,168"),
    "category": ("password", 1030, "680 -;6 t180,14;100 -;6 t19,165"),
    "heroine": ("heroine", 960, "730 -;6 t18,168"),
    "password": ("password", 1030, "680 -;6 t180,14;100 -;6 t19,165"),
    "entered": ("name", 1030, "680 -;6 t180,14;100 -;6 t19,165"),
    "rent": ("rental", 940, "700 -;6 t18,168"),
}


def run(name, ink, tags):
    scene, frames, route = TESTS[name]
    out = OUT/name
    args = [sys.executable, "-X", "utf8", str(Path(SCRIPTS)/"emu.py"), ROM,
            "--out", str(out), "--script", "tools/debug/warp.lua",
            "--script", "tools/debug/measure.lua", "--var", f"SCENE='{scene}'",
            "--var", f"TEST='{name}'", "--var", f"PROBE='{(OUT/(name+'.bin')).resolve().as_posix()}'",
            "--frames", str(frames), "--smoke"]
    if route:
        rest = frames-sum(int(s.split()[0]) for s in route.split(";"))
        assert rest >= 0
        args.extend(["--route-str", route+(f";{rest} -" if rest else "")])
    if name == "room":
        shots = list(range(1010,frames,120))
        args.extend(["--shots", ",".join(map(str, shots))])
    subprocess.run(args, check=True)
    if name == "room":
        # A tap can turn the character instead of selecting the menu.
        # Capture both real windows from the same sequence of taps.
        for label, key in [("room","arm:100AC4"), ("setup","arm:100B28")]:
            for frame in shots:
                path = out/f"f{frame:06d}.png"
                if ink.find(path,tags[key]):
                    shutil.copyfile(path,OUT/(label+".png"))
                    break
            else:
                raise ValueError(f"{label} never appeared")
        return
    shutil.copyfile(out/"final.png", OUT/(name+".png"))


def main(names):
    rom = NintendoDSRom.fromFile(ROM)
    data = rom.files[2497]
    selected = set(names or TESTS)
    if "choice" in selected:
        start = data.index(b"&\x99$\0")
        end = data.index(b"&\x9c$\x01", start)+9
        (OUT/"choice.bin").write_bytes(data[start:end])
    tags = {}
    if selected & {"narrator", "room"}:
        tags = {i: key for key,i,g in (l.split("\t") for l in (OUT/"ids.tsv").read_text().splitlines())}
    if "narrator" in selected:
        from view_strings import catalog
        rows = dict(catalog(rom))
        (OUT/"narrator.bin").write_bytes(block([("2497:1179", rows["2497:1179"][1])]))
    ink = Ink(rom)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda name: run(name,ink,tags), names or TESTS))


if __name__ == "__main__":
    main(sys.argv[1:])
