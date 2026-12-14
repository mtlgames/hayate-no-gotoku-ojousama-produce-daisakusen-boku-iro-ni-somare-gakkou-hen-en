"""Rebuild phase 5 and verify cold-boot, marker ink and width evidence."""
from collections import defaultdict
from pathlib import Path
import shutil
import subprocess
import sys

from ndspy import _common
from ndspy.rom import NintendoDSRom

from debug_check import ROM
from marker_ink import Ink
from markers import ALSO, ROOT
from skill import SCRIPTS

BOXES = Path("docs/boxes.tsv")
VIEW = ROOT/"view"
PAGES = ("ascii", "symbols", "edge", "wrap", "names", "greetings", "banner:0240")
REGIONS = {
    "playing": lambda x,y: y < 90,
    "music": lambda x,y: y >= 90,
    "move_detail": lambda x,y: x < 192,
    "move": lambda x,y: x >= 192,
}


def run(*args):
    subprocess.run([sys.executable, "-X", "utf8", *args], check=True)


def pages(ink):
    results = [line.split() for line in (VIEW/"log.txt").read_text("utf8").splitlines()
               if line.startswith("VIEW ")]
    assert [r[1] for r in results] == list(PAGES)
    shots = {key: VIEW/f"f{int(frame):06d}.png" for _,key,_,frame in results}
    for key, path in shots.items():
        shutil.copyfile(path, ROOT/(key.split(":")[0]+".png"))
    chars = "".join(map(chr, range(32, 127))) + "  WW"
    for i in range(0, 99, 25):
        expected = chars[i:i+25]
        path = shots["ascii" if i < 75 else "symbols"]
        assert ink.find(path, expected) == (200,218+11*((i//25)%3)), expected
    assert ink.find(shots["edge"], "1234567890"*3) == (200,218)
    assert ink.find(shots["wrap"], "WWWWWabcdef") == (200,229)
    print("Printable ASCII, double space, 30-cell edge and automatic wrap verified")


def proof():
    rom = NintendoDSRom.fromFile(str(ROM))
    ink = Ink(rom)
    pages(ink)
    banner = rom.iconBanner
    assert int.from_bytes(banner[2:4],"little") == _common.crc16(banner[32:0x840])
    keys = defaultdict(list)
    manifest = {}
    for line in (ROOT/"text.tsv").read_text("utf8").splitlines():
        key, group, _, text = line.split("\t")
        manifest[key] = group, text
    for line in (ROOT/"ids.tsv").read_text("utf8").splitlines():
        marker,key,group = line.split("\t")
        for j, box in enumerate((group,*ALSO.get(group, ())),1):
            expected, text = manifest.pop(key if j==1 else f"{key}#{j}")
            assert expected == box and marker in text, key
            keys[box].append((marker,text))
        if group == "banner":
            pos = int(key.split(":")[1],16)
            assert banner[pos:pos+256].decode("utf-16le").rstrip("\0") == text.replace(r"\n","\n")
    assert not manifest
    missing = []
    for line in BOXES.read_text("utf8").splitlines():
        if not line or line.startswith("#"):
            continue
        group, _, _, shot, note = line.split("\t")
        assert note and group in keys
        for marker,text in keys.pop(group):
            sample = next(s for s in text.split(r"\n") if marker in s)
            if group == "date":
                sample = sample.replace("99","12")
            point = ink.find(Path(shot), sample, REGIONS.get(group))
            if point:
                print(group,marker,point,len(sample))
                break
        else:
            missing.append(group)
    assert not missing and not keys, (missing,list(keys))


def main():
    run("tools/extract.py")
    run("build.py", "--markers")
    run(str(Path(SCRIPTS)/"emu.py"), ROM, "--out", "work/qa/smoke",
        "--route", "tools/routes/boot.txt", "--smoke")
    run("tools/debug_check.py")
    run("tools/measure.py")
    run("tools/view_strings.py", "--out", VIEW, *PAGES)
    proof()
    run(str(Path(SCRIPTS)/"boxes.py"), ROOT/"text.tsv", BOXES)


if __name__ == "__main__":
    main()
