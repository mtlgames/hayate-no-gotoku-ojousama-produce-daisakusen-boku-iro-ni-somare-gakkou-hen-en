"""Cold-boot a block of literal ids through the game's own ADV window.

python -X utf8 tools/view_strings.py 2487:012E 2487:0142
python -X utf8 tools/view_strings.py --list
"""
import argparse
from pathlib import Path
import subprocess
import sys

from ndspy.rom import NintendoDSRom
import insert
from extract import menus
from recon import literals, u32
from skill import SCRIPTS


def catalog(rom):
    orig = NintendoDSRom.fromFile("rom/hayate.nds")
    # build.py lists the lines it split into extra boxes: their literals follow the first one.
    extra = {}
    side = Path("build/extra_boxes.tsv")
    if side.is_file():
        for line in side.read_text("utf8").splitlines():
            key, n, named = line.split("\t")
            extra[key] = (int(n), named == "1")
    for i in range(2487, 2684):
        data = rom.files[i]
        olds, news = list(literals(i, orig.files[i])), list(literals(i, data))
        split = len(news) != len(olds)  # this ROM has extra boxes in this file
        new = iter(news)
        for kind, old in olds:
            key = f"{i}:{old:04X}"
            actual, pos = next(new)
            assert kind == actual
            assert data[pos] == 92 and data[pos+1] >= 4
            yield key, (kind, bytes(data[pos+2:pos+data[pos+1]-2]))
            n, named = extra.get(key, (0, False)) if split else (0, False)
            for page in range(2, n+2):
                if named:
                    assert next(new)[0] == "speaker"
                actual, pos = next(new)
                yield f"{key}#{page}", (actual, bytes(data[pos+2:pos+data[pos+1]-2]))
        assert next(new, None) is None, f"file {i}: literals left over (stale build/extra_boxes.tsv?)"
    for row in menus(orig.arm9, "en"):
        if row["status"] == "data":
            continue
        ptr = u32(rom.arm9, row["slots"][0])
        start = ptr-insert.BASE if ptr < insert.POOL else ptr-insert.POOL+insert.TABLE
        text = rom.arm9[start:rom.arm9.index(0, start)]
        yield row["id"], ("arm", text.replace(b"\n", b"@n"))
    for p in range(0x240,0x840,0x100):
        title = rom.iconBanner[p:p+256].decode("utf-16le").rstrip("\0")
        yield f"banner:{p:04X}", ("banner", title.replace("\n","@n").encode("cp932"))


def write_string_table(rom, path="build/strings.tsv"):
    """Stable synthetic ids for textcover: the viewer draws RAM-resident strings.

    Each viewer run logs these ids rather than transient RAM addresses. The table
    is a build artifact, so later textcover runs still map logs by literal id.
    """
    rows = dict(catalog(rom))
    Path(path).write_text(
        "".join(f"{key}\t{index:08X}\n" for index, key in enumerate(rows, 1)), "utf8", newline="\n")
    return rows


def menu_preview(rows):
    """Adapt menu-only formats to the narrower ADV viewer for widest.py.

    Keep the census byte-exact. For visual previews the ADV VM has neither
    printf arguments nor a fourth line, so supply test values and paginate.
    """
    import textfit
    for key, (kind, data) in list(rows.items()):
        if kind != "arm":
            continue
        if key in ("arm:10129C", "arm:12B224"):
            data = data % (12, 31, 23, 59)
        elif key == "arm:0FF2F0":
            data = data % 99
        elif key in ("arm:101178", "arm:1011AC", "arm:1011D0"):
            data = data % ((b"W" * 20,) * data.count(b"%s"))
        lines = data.decode("cp932").split("@n")
        if any(textfit.cells(s, "dialogue") > 30 for s in lines) or len(lines) > 3:
            lines = [line for s in lines for line in textfit.wrap(s, 30, "dialogue")]
        for i in range(0, len(lines), 3):
            page_id = key if not i else f"{key}~{i//3+1}"
            rows[page_id] = kind, "@n".join(lines[i:i+3]).encode("cp932")
    return rows


def block(rows):
    # 3C (line), literal, 06 (wait for touch). Keep code below COMMON_INIT.
    code = bytearray()
    for key, data in rows:
        if len(data) > 251:
            raise ValueError(f"{key} exceeds the VM literal limit")
        code.extend(b"&<$\x01\\" + bytes([len(data)+4]) + data + b"\0\0&\x06$\0")
    return code


def torture():
    chars = "".join(map(chr, range(32, 127))) + "  WW"
    return {"names": ("line", b"@1 @2@n@j@n@J"),
            "greetings": ("line", b"@t@n@l@n@T"),
            "ascii": ("line", b"@n".join(insert.literal(chars[i:i+25]) for i in range(0, 75, 25))),
            "symbols": ("line", insert.literal(chars[75:])),
            "edge": ("line", b"@n".join([b"1234567890"*3]*3)),
            "wrap": ("line", b"W"*35+b"abcdef"),
            # Upper @N and a fourth row: does either open a new page?
            "page": ("line", b"Row one@nRow two@nRow three@NNext row one@nNext row two"),
            "rows4": ("line", b"Row one@nRow two@nRow three@nRow four@nRow five")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--menu-preview", action="store_true")
    parser.add_argument("--rom", default="build/hayate_en.nds")
    parser.add_argument("--out", type=Path, default=Path("work/qa/viewer"))
    parser.add_argument("--coverage", action="store_true",
                        help="log stable textcover ids and skip per-string PNGs")
    args = parser.parse_args()
    rows = dict(catalog(NintendoDSRom.fromFile(args.rom)))
    if args.menu_preview:
        if args.coverage:
            parser.error("menu previews cannot be used for coverage")
        menu_preview(rows)
    if not args.coverage:
        rows.update(torture())
    if args.list:
        for key, (kind, data) in rows.items():
            print(key, kind, data.decode("cp932", errors="backslashreplace"))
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
    if args.coverage:
        order = {key: index for index, key in enumerate(rows, 1)}
        cmd.extend(["--var", "NO_SHOTS=true", "--var", "TEXT_IDS={"
                    + ",".join(f"0x{order[key]:X}" for key in args.ids) + "}"])
    subprocess.run(cmd, check=True)
    log = (args.out/"log.txt").read_text("utf8").splitlines()
    pages = [line.split() for line in log if line.startswith("VIEW ")]
    seen = [row[1] for row in pages]
    addresses = [line.split()[1] for line in log if line.startswith("TEXT ")]
    if seen != args.ids or len(addresses) != len(seen):
        sys.exit(f"viewer reached {seen}, expected {args.ids}")
    if not args.coverage:
        for _, key, _, frame in pages:
            if not (args.out / f"f{int(frame):06d}.png").is_file():
                sys.exit(f"missing screenshot for {key}")
    # The same RAM serves different blocks. Keep its mapping with each run.
    (args.out / "strings.tsv").write_text(
        "".join(f"{key}\t{addr}\n" for key, addr in zip(seen, addresses)), "utf8")


if __name__ == "__main__":
    main()
