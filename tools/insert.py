"""YHQJ literal relocation. Work in the coordinates of the original files."""
from bisect import bisect_left
import re
import struct

from ndspy import _common
from recon import cmap, label_slots, literals, u32
import vwf

BASE = 0x2000000
POOL = 0x214f420
SIZE = 0x12000
TABLE = 0x12fae0
ESCAPES = "@{}"


def put(buf, off, data, by, orig, log):
    """Write data at off in buf and log (off, orig_bytes, new_bytes, by) in orig coordinates."""
    data = bytes(data)
    if log is not None:
        want = bytes(orig[off:off + len(data)]).ljust(len(data), b"\xff")
        log.append((off, want, data, by))
    buf[off:off + len(data)] = data


def fonts(rom, writes=None):
    # Unassigned SJIS pairs for literal punctuation consumed by the ADV parser.
    for i in range(1936, 1939):
        orig = bytes(rom.files[i])
        font = bytearray(orig)
        log = [] if writes is not None else None
        mapping = cmap(font)
        pos = u32(font, 40)
        while pos:
            lo, hi, mode, nxt = struct.unpack_from("<HHII", font, pos)
            if lo <= 0x81ad <= hi:
                assert mode == 1
                patch = bytearray()
                for j, c in enumerate(ESCAPES, 0x81ad):
                    assert j not in mapping
                    patch += struct.pack("<H", mapping[ord(c)])
                put(font, pos + 12 + 2 * (0x81ad - lo), patch, f"font:{i}:cmap", orig, log)
                break
            pos = nxt
        assert pos
        for off, data, label in vwf.font_writes(orig, mapping):
            put(font, off, data, f"font:{i}:{label}", orig, log)
        if writes is not None:
            writes[f"font:{i}"] = log
        rom.files[i] = bytes(font)


def literal(text):
    return b"".join((0x81ad+ESCAPES.index(c)).to_bytes(2, "big")
                    if c in ESCAPES else c.encode("ascii") for c in text)


def offset(row):
    return int(row["id"].split(":")[1], 16)


def scenario(i, data, replacements, writes=None):
    if not replacements:
        return data
    orig = bytes(data)
    out = bytearray()
    starts, deltas = [], [0]
    end = 0
    expect = []
    lit_log = [] if writes is not None else None
    for row, raw in replacements:
        pos = offset(row)
        assert end <= pos and orig[pos] == 92
        out.extend(orig[end:pos])
        new_pos = len(out)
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
        end = pos+orig[pos+1]
        if lit_log is not None:
            lit_log.append((pos, orig[pos:end], new_pos, bytes(out[new_pos:]), row["id"]))
        starts.append(pos)
        deltas.append(len(out)-end)
    out.extend(orig[end:])

    def move(at):
        return at + deltas[bisect_left(starts, at)]

    slots = [32+16*j for j in range(orig[47])]
    slots.extend(pos for _, pos in label_slots(orig))
    label_log = [] if writes is not None else None
    for pos in slots:
        target = u32(orig, pos)
        moved = move(target)
        assert orig[target] == out[moved] == 35
        new_word = struct.pack("<I", moved)
        if label_log is not None:
            label_log.append((pos, orig[pos:pos+4], new_word, f"script:{i}:label:{pos:X}"))
        struct.pack_into("<I", out, move(pos), moved)
    assert list(literals(i, out)) == expect
    if writes is not None:
        writes[f"script:{i}:labels"] = label_log
        writes[f"script:{i}:literals"] = lit_log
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


def menus(data, rows, writes=None):
    orig = bytes(data)
    check_slots(orig, rows)
    assert len(orig) == TABLE+24 and u32(orig, 0xb9c) == BASE+TABLE
    assert u32(orig, 0x9d20) == u32(orig, 0xbac) == POOL
    out = bytearray(orig[:TABLE])
    head_log = [] if writes is not None else None
    pool_log = [] if writes is not None else None
    for row, raw in rows:
        old = orig[offset(row):orig.index(0, offset(row))]
        assert re.findall(rb"%[0-9]*[ds]", raw) == re.findall(rb"%[0-9]*[ds]", old)
        rel = len(out) - TABLE
        target_word = struct.pack("<I", POOL + rel)
        for s in row["slots"]:
            put(out, s, target_word, f"arm9:slot:{row['id']}@{s:X}", orig, head_log)
        payload = raw + b"\0"
        if pool_log is not None:
            pool_log.append((rel, bytes(len(payload)), payload, f"arm9:pool:{row['id']}"))
        out.extend(payload)
        out.extend(bytes(-len(out) % 4))
    assert (POOL, SIZE) == (vwf.POOL, vwf.POOL_SIZE)
    assert len(out) <= TABLE+vwf.HOOK_REL, "ARM9 English pool overflow (into the VWF hook)"
    # crt0 copies ITCM and DTCM first. Keep the BSS clear range untouched.
    out.extend(bytes(TABLE+vwf.HOOK_REL-len(out)))
    code = vwf.region()
    if pool_log is not None:
        pool_log.append((vwf.HOOK_REL, bytes(len(code)), code, "arm9:pool:vwf_hooks"))
    out.extend(code)
    out.extend(bytes(TABLE+SIZE-len(out)))
    for site, want, new, label in vwf.head_patches():
        assert orig[site-BASE:site-BASE+len(want)] == want
        put(out, site-BASE, new, label, orig, head_log)
    put(out, 0xb9c, struct.pack("<II", BASE+len(out), BASE+len(out)+36), "arm9:crt0:autoload_tbl", orig, head_log)
    put(out, 0x9d20, struct.pack("<I", POOL+SIZE), "arm9:crt0:arena_lo", orig, head_log)
    out.extend(orig[TABLE:])
    desc = struct.pack("<III", POOL, SIZE, 0)
    out.extend(desc)
    if writes is not None:
        writes["arm9:head"] = head_log
        writes["arm9:pool"] = pool_log
        writes["arm9:autoload"] = [(24, b"\xff" * 12, desc, "arm9:autoload:english_pool")]
    return bytes(out)


def banner(data, rows, writes=None):
    orig = bytes(data)
    out = bytearray(orig)
    log = [] if writes is not None else None
    for row, raw in rows:
        assert len(raw) <= 254
        put(out, offset(row), raw.ljust(256, b"\0"), f"banner:{row['id']}", orig, log)
    put(out, 2, struct.pack("<H", _common.crc16(out[32:0x840])), "banner:crc16", orig, log)
    if writes is not None:
        writes["banner"] = log
    return bytes(out)
