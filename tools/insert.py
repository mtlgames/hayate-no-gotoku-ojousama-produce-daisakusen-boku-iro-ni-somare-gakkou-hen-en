"""YHQJ literal relocation. Work in the coordinates of the original files."""
from bisect import bisect_left
import re
import struct

from ndspy import _common
from recon import cmap, label_slots, literals, u32

BASE = 0x2000000
POOL = 0x214f420
SIZE = 0x12000
TABLE = 0x12fae0
ESCAPES = "@{}"


def fonts(rom):
    # Unassigned SJIS pairs for literal punctuation consumed by the ADV parser.
    for i in range(1936, 1939):
        font = bytearray(rom.files[i])
        mapping = cmap(font)
        pos = u32(font, 40)
        while pos:
            lo, hi, mode, nxt = struct.unpack_from("<HHII", font, pos)
            if lo <= 0x81ad <= hi:
                assert mode == 1
                for j, c in enumerate(ESCAPES, 0x81ad):
                    assert j not in mapping
                    struct.pack_into("<H", font, pos+12+2*(j-lo), mapping[ord(c)])
                break
            pos = nxt
        assert pos
        rom.files[i] = bytes(font)


def literal(text):
    return b"".join((0x81ad+ESCAPES.index(c)).to_bytes(2, "big")
                    if c in ESCAPES else c.encode("ascii") for c in text)


def offset(row):
    return int(row["id"].split(":")[1], 16)


def scenario(i, data, replacements):
    if not replacements:
        return data
    out = bytearray()
    starts, deltas = [], [0]
    end = 0
    expect = []
    for row, raw in replacements:
        pos = offset(row)
        assert end <= pos and data[pos] == 92
        out.extend(data[end:pos])
        # A list is one box per item: each further box is "wait for touch" (26 06 24 00, which follows
        # 14,948 of 15,348 original lines), the speaker command again (26 3E 24 01 + name literal; the
        # wait clears the name plate) when there is one, then a new line command (26 3C 24 01).
        speaker = None
        if isinstance(raw, tuple):
            raw, speaker = raw
        for k, page in enumerate(raw if isinstance(raw, list) else [raw]):
            assert len(page) <= 251 and 0 not in page, row["id"]
            if k:
                assert row["box"] == "line"
                out.extend(b"&\x06$\x00")
                if speaker:
                    out.extend(b"&>$\x01")
                    expect.append(("speaker", len(out)))
                    out.extend(bytes([92, len(speaker)+4])+speaker+b"\0\0")
                out.extend(b"&<$\x01")
            expect.append((row["box"], len(out)))
            out.extend(bytes([92, len(page)+4])+page+b"\0\0")
        end = pos+data[pos+1]
        starts.append(pos)
        deltas.append(len(out)-end)
    out.extend(data[end:])

    def move(at):
        return at + deltas[bisect_left(starts, at)]

    slots = [32+16*j for j in range(data[47])]
    slots.extend(pos for _, pos in label_slots(data))
    for pos in slots:
        target = u32(data, pos)
        assert data[target] == out[move(target)] == 35
        struct.pack_into("<I", out, move(pos), move(target))
    assert list(literals(i, out)) == expect
    return bytes(out).ljust((len(out)+15) & ~15, b"\0")


def check_slots(data, rows):
    # Before .rodata, require a real PC-relative ARM literal load.
    loads = set()
    for pc in range(0, 0xed57c, 4):
        op = u32(data, pc)
        if op & 0x0f7f0000 == 0x051f0000:
            loads.add(pc+8+(op & 4095)*(1 if op & 0x800000 else -1))
    used = set()
    for row, raw in rows:
        pos = offset(row)
        used.update(range(pos, data.index(0, pos)+1))
        assert raw and 0 not in raw and row["slots"]
        for s in row["slots"]:
            assert s % 4 == 0 and u32(data, s) == BASE+pos
            assert s in loads or 0xed57c <= s < 0x11c770 or 0x124ca0 <= s < 0x12be00, hex(s)
    assert not any(s in used for r, _ in rows for s in r["slots"])


def menus(data, rows):
    check_slots(data, rows)
    assert len(data) == TABLE+24 and u32(data, 0xb9c) == BASE+TABLE
    assert u32(data, 0x9d20) == u32(data, 0xbac) == POOL
    out = bytearray(data[:TABLE])
    for row, raw in rows:
        old = data[offset(row):data.index(0, offset(row))]
        assert re.findall(rb"%[0-9]*[ds]", raw) == re.findall(rb"%[0-9]*[ds]", old)
        for s in row["slots"]:
            struct.pack_into("<I", out, s, POOL+len(out)-TABLE)
        out.extend(raw+b"\0")
        out.extend(bytes(-len(out) % 4))
    assert len(out) <= TABLE+SIZE, "ARM9 English pool overflow"
    # crt0 copies ITCM and DTCM first. Keep the BSS clear range untouched.
    out.extend(bytes(TABLE+SIZE-len(out)))
    struct.pack_into("<II", out, 0xb9c, BASE+len(out), BASE+len(out)+36)
    struct.pack_into("<I", out, 0x9d20, POOL+SIZE)
    out.extend(data[TABLE:])
    out.extend(struct.pack("<III", POOL, SIZE, 0))
    return bytes(out)


def banner(data, rows):
    out = bytearray(data)
    for row, raw in rows:
        assert len(raw) <= 254
        out[offset(row):offset(row)+256] = raw.ljust(256, b"\0")
    struct.pack_into("<H", out, 2, _common.crc16(out[32:0x840]))
    return bytes(out)
