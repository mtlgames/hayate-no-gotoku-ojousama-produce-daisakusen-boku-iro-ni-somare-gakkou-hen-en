"""Cold-boot a block of literal ids through the game's own ADV window.

python -X utf8 tools/view_strings.py 2487:012E 2487:0142
python -X utf8 tools/view_strings.py --list
"""
import argparse
from pathlib import Path
import subprocess
import sys

from ndspy.rom import NintendoDSRom
from recon import arm_candidates, literals
from skill import SCRIPTS


def catalog(rom):
    for i in range(2487, 2684):
        data = rom.files[i]
        for kind, pos in literals(i, data):
            assert data[pos] == 92 and data[pos+1] >= 4
            yield f"{i}:{pos:04X}", (kind, bytes(data[pos+2:pos+data[pos+1]-2]))
    for pos, _, text in arm_candidates(rom.arm9[:0x130000]):
        yield f"arm:{pos:06X}", ("arm", text.encode("cp932").replace(b"\n", b"@n"))


def block(rows):
    # 3C (line), literal, 06 (wait for touch). Keep code below COMMON_INIT.
    code = bytearray()
    for key, data in rows:
        if len(data) > 251:
            raise ValueError(f"{key} exceeds the VM literal limit")
        code.extend(b"&<$\x01\\" + bytes([len(data)+4]) + data + b"\0\0&\x06$\0")
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--rom", default="build/hayate_en.nds")
    parser.add_argument("--out", type=Path, default=Path("work/qa/viewer"))
    args = parser.parse_args()
    rows = dict(catalog(NintendoDSRom.fromFile(args.rom)))
    if args.list:
        for key, (kind, data) in rows.items():
            print(key, kind, data.decode("cp932"))
        return
    if not args.ids or any(key not in rows for key in args.ids):
        parser.error("supply ids from --list")
    args.out.mkdir(parents=True, exist_ok=True)
    payload = block([(key, rows[key][1]) for key in args.ids])
    if len(payload) > 4096:
        parser.error("split this block at 4096 encoded bytes")
    path = args.out / "viewer.bin"
    path.write_bytes(payload)
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), args.rom,
           "--out", str(args.out), "--frames", str(800 + 1200*len(args.ids)),
           "--script", "tools/debug/warp.lua", "--var", "SCENE='adv_00_02'",
           "--script", "tools/debug/viewer.lua", "--var", f"VIEW='{path.resolve().as_posix()}'",
           "--var", "IDS={" + ",".join(repr(key) for key in args.ids) + "}", "--smoke"]
    subprocess.run(cmd, check=True)
    log = (args.out/"log.txt").read_text("utf8").splitlines()
    pages = [line.split() for line in log if line.startswith("VIEW ")]
    seen = [row[1] for row in pages]
    addresses = [line.split()[1] for line in log if line.startswith("TEXT ")]
    if seen != args.ids or len(addresses) != len(seen):
        sys.exit(f"viewer reached {seen}, expected {args.ids}")
    for _, key, _, frame in pages:
        if not (args.out / f"f{int(frame):06d}.png").is_file():
            sys.exit(f"missing screenshot for {key}")
    # The same RAM serves different blocks. Keep its mapping with each run.
    (args.out / "strings.tsv").write_text(
        "".join(f"{key}\t{addr}\n" for key, addr in zip(seen, addresses)), "utf8")


if __name__ == "__main__":
    main()
