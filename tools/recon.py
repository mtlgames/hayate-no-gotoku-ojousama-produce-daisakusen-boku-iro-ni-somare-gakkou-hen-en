"""Phase 1 evidence on the supported YHQJ dump. This is not the phase 4 extractor."""
from collections import Counter
from pathlib import Path
import re
import struct
import sys

import ndspy.rom
from ndspy import codeCompression

from check_rom import check
from tbl import Table


def u32(data, at):
    return struct.unpack_from("<I", data, at)[0]


def cmap(font):
    """Return encoded SJIS -> glyph index for this game's type 0/1 CMAPs."""
    result = {}
    pos = u32(font, 40)
    while pos:
        assert font[pos-8:pos-4] == b"PAMC"
        first, last, mode, nxt = struct.unpack_from("<HHII", font, pos)
        assert mode in (0, 1)
        for i in range(last-first+1):
            value = struct.unpack_from("<H", font, pos+12+(2*i if mode else 0))[0]
            if value != 65535:
                result[first+i] = value if mode else value+i
        assert not nxt or nxt > pos
        pos = nxt
    return result


def table_lines(mapping):
    yield "# YHQJ NFTR CMAP, canonical CP932 spellings only. See tools/recon.py --table."
    yield "00={end}"
    yield "0A={lf}"
    yield "7B33={style3}"
    for code in sorted(mapping):
        raw = code.to_bytes(1 if code < 256 else 2, "big")
        try:
            char = raw.decode("cp932")
        except UnicodeError:
            continue
        if len(char) == 1 and char.encode("cp932") == raw:
            val = {" ": r"\s", "{": "{open}", "}": "{close}"}.get(char, char)
            yield f"{raw.hex().upper()}={val}"


def literals(i, data):
    if i == 2654:
        pos = 0x2f8
        for j in range(87):
            assert u32(data, 0x44+j*8) == pos and data[pos] == 35
            pos += 2 + data[pos+1]
            count, = struct.unpack_from("<H", data, pos)
            pos += 2
            # One extra literal follows the five counted variants in group 33.
            for _ in range(count + (j == 33)):
                yield "contest", pos
                pos += data[pos+1]
        assert not any(data[pos:])
        return
    for m in re.finditer(rb"&(?:[<>]\$\x01|\x9a\$\x02..)", data, re.S):
        yield {60: "line", 62: "speaker", 154: "choice"}[m[0][1]], m.end()


def label_slots(data):
    # File-relative label references. 0D's third operand can itself be a variable.
    for op, argc, skip in [(10, 1, 0), (12, 1, 0), (13, 4, 12),
                           (20, 3, 0), (22, 2, 2), (152, 3, 7)]:
        for m in re.finditer(re.escape(bytes([38, op, 36, argc])), data):
            pos = m.end() + skip
            if op == 13 and data[pos-2:pos] == b"%G":
                pos += 3
            dest = u32(data, pos)
            assert data[dest] == 35 and data[dest + 1] >= 2, (op, pos, dest)
            yield op, pos


def targets(data):
    for op, _ in label_slots(data):
        yield op


def scripts(rom, table):
    counts, controls, jumps, slots = Counter(), Counter(), Counter(), Counter()
    for i in range(2487, 2684):
        f = bytes(rom.files[i])
        assert f.startswith(b"IKA SEQ SYSTEM  v3.1 HuneX 2007 ")
        slots[f[47]] += 1
        for j in range(f[47]):
            at = 32 + j*16
            assert f[at+4:at+16] == b"FILETOPADDR" + f[47:48]
            assert f[u32(f, at)] == 35
        jumps.update(targets(f))
        for kind, pos in literals(i, f):
            size = f[pos+1]
            assert f[pos] == 92 and size >= 4 and f[pos+size-2:pos+size] == b"\0\0"
            raw = f[pos+2:pos+size-2]
            jp = raw.decode("cp932")
            assert b"\0" not in raw and jp.encode("cp932") == raw
            decoded, used = table.decode(raw + b"\0", 0)
            assert used == len(raw)+1 and table.encode(decoded) == raw + b"\0", (i, pos)
            counts[kind] += 1
            controls.update(re.findall("@.", jp))
    assert slots == {1: 2, 4: 194, 15: 1}
    assert counts == dict(speaker=15090, line=15348, choice=322, contest=294)
    assert jumps == {10: 5210, 12: 5449, 13: 7784, 20: 441, 22: 14, 152: 357}
    print("Literals", dict(counts), "label targets", dict(jumps))
    print("Inline tokens", dict(controls))


def arm_candidates(arm):
    """Pointers and decoded candidates, including false positives. No writes."""
    refs = {}
    for j, (p,) in enumerate(struct.iter_unpack("<I", arm)):
        pos = p - 0x02000000
        if 0xff2a8 <= pos < 0x12bd20 or 0xf0d1c <= pos < 0xf1154:
            refs.setdefault(pos, []).append(4*j)
    for pos in sorted(refs):
        try:
            text = arm[pos:arm.index(0, pos)].decode("cp932")
        except UnicodeDecodeError:
            continue
        if all(c.isprintable() or c in "\n　" for c in text) and re.search("[　-ヿ一-龯！-～]", text):
            yield pos, refs[pos], text


def check_inventory(rom):
    inventory = Path("docs/re/graphics.md").read_text(encoding="utf8")
    found = set()
    for kind, ids in re.findall(r"^\| (BG|OBJ|TEX) \| ([\d, -]+) \|", inventory, re.M):
        for token in ids.split(","):
            ends = [int(s) for s in token.split("-")]
            for i in range(ends[0], ends[-1]+1):
                f = rom.files[i]
                if kind == "TEX":
                    assert f[:4] == b"BMD0" and b"TEX0" in f, i
                else:
                    assert f[:4] == b"RGCN" and (f[24] == 255) == (kind == "OBJ"), i
                found.add(i)
    required = set(range(63, 74)) | set(range(1374, 1438))
    required.update(i for i in range(887, 962) if rom.files[i][:4] == b"RGCN")
    required.update([202, 203, 575, 845, 964, 1062, 1093, 1125, 1357, 1364, 1365, 1367, 1971])
    assert required <= found, required - found
    print(len(found), "distinct candidate graphics sources in the survey")


def main():
    check()
    data = Path("rom/hayate.nds").read_bytes()
    rom = ndspy.rom.NintendoDSRom(data)
    fonts = [rom.files[i] for i in (1936, 1937, 1938)]
    mapping = cmap(fonts[1])
    assert all(cmap(f) == mapping for f in fonts)
    lines = list(table_lines(mapping))
    if sys.argv[1:] == ["--table"]:
        print("\n".join(lines))
        return
    assert Path("tbl/jp.tbl").read_text(encoding="utf8").splitlines() == lines
    assert len(data) == 0x4000000 and data[12:16] == b"YHQJ"
    assert len(rom.files) == 2687 and not rom.arm9OverlayTable and not rom.arm7OverlayTable
    assert codeCompression.decompress(rom.arm9) == rom.arm9
    assert u32(data, 0x80) == 0x3c47f00 and data[0x3c47f00:] == b"\xff"*0x3b8100
    assert max(u32(data, u32(data, 0x48)+8*i+4) for i in range(len(rom.files))) == 0x3c47f00
    addr = u32(rom.arm9, 0x101b4c)
    assert addr == 0x02101be8
    text = rom.arm9[addr-rom.arm9RamAddress:].split(b"\0")[0].decode("cp932")
    assert text == "ゲームを最初から\n始めます。"
    candidates = list(arm_candidates(rom.arm9))
    if sys.argv[1:] == ["--arm"]:
        for off, refs, jp in candidates:
            print(f"{off:06X}", ",".join(f"{p:06X}" for p in refs), repr(jp), sep="\t")
        return
    assert len(candidates) == 1859
    scripts(rom, Table(lines))
    magic = Counter(bytes(f[:4]) for f in rom.files)
    for kind, count in [(b"RGCN", 602), (b"RCSN", 447), (b"RECN", 194),
                        (b"BMD0", 251), (b"RTFN", 3), (b"IKA ", 197)]:
        assert magic[kind] == count
    print(len(mapping), "font mappings. Header, FAT, menu pointer and art counts OK.")
    check_inventory(rom)
    for name in ("README", "layout", "text", "graphics"):
        assert Path("docs/re", name+".md").stat().st_size > 500


if __name__ == "__main__":
    main()
