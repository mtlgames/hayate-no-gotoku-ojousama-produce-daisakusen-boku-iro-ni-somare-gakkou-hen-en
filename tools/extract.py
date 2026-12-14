"""Extract the pinned YHQJ text locally, or check a fresh round trip."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory

from ndspy.rom import NintendoDSRom

from check_rom import check
from recon import arm_candidates, literals, u32
from tbl import Table


KANA = rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96])"
RUN = re.compile(KANA + rb"{2,}")
JP = Table.load("tbl/jp.tbl")


def entry(key, kind, raw, lang, **fields):
    text, used = JP.decode(raw, length=len(raw))
    assert used == len(raw) and b"\0" not in raw, key
    return {"id": key, "box": kind, "jp": text, lang: "", **fields}


def scenario(i, data, lang):
    rows = []
    gaps = bytearray(data)
    speaker = ""
    end = 0
    for kind, pos in literals(i, data):
        assert end <= pos
        end = pos + data[pos+1]
        key = f"{i}:{pos:04X}"
        row = entry(key, kind, data[pos+2:end-2], lang, max=251)
        if kind == "speaker":
            speaker = row["jp"]
        elif kind == "line":
            row["speaker"] = speaker
            speaker = ""
        rows.append(row)
        gaps[pos:end] = bytes(end-pos)
    # Independent of opcode recognition: look for any other framed payload.
    for match in re.finditer(rb"(?=\\[\x05-\xff])", gaps):
        p = match.start()
        q = p + gaps[p+1]
        if gaps[q-2:q] == b"\0\0" and 0 not in gaps[p+2:q-2]:
            raise ValueError(f"unclaimed literal {i}:{p:04X}")
    assert not RUN.search(gaps), i
    return rows


def menus(data, lang):
    slots = {p: refs for p, refs, _ in arm_candidates(data)}
    assert len(slots) == 1859
    for p in (0x10c0b0, 0x11c148, 0x11c150, 0x12502c, 0x125030,
              0x129bb4, 0x12aab8, 0x12ab38, 0x12acdc):
        addr = struct.pack("<I", 0x2000000+p)
        slots[p] = [m.start() for m in re.finditer(re.escape(addr), data)]
    occupied = set()
    rows = []
    aliases = {}
    for p, refs in sorted(slots.items()):
        if p in occupied:
            aliases[p] = refs
            continue
        end = data.index(0, p)
        occupied.update(range(p, end))
        assert refs and all(u32(data, s) == 0x2000000+p for s in refs), hex(p)
        kind = "arm"
        if p < 0xff2a8:
            kind = "keyboard"
        elif data[p] == 37 and data[p:end].isascii():
            kind = "format"
        elif p in (0x12ab38, 0x12acdc):
            kind = "wireless-id"
        # Blank input pad, reserved-name comparisons, network fallback key
        # and labels beside model paths, outside the display tables.
        internal = (p in (0x101104, 0x12aab8) or 0x10c054 <= p <= 0x10c088
                    or 0xf2f00 <= refs[0] <= 0xf30a0)
        status = "new" if kind == "arm" and not internal else "data"
        rows.append(entry(f"arm:{p:06X}", kind, data[p:end], lang,
                          slots=refs, status=status))
    assert aliases == {0x103001: [0x1ab0c, 0x1abd0], 0x129020: [0xfd7dc]}
    # A third false match is in a monotone fixed-point table, not a second
    # pointer to the heroine prompt. Keep the physical record, drop the slot.
    prompt = next(r for r in rows if r["id"] == "arm:11BEB8")
    assert prompt["slots"] == [0x11bdf4, 0x11e9c4]
    prompt["slots"].remove(0x11e9c4)
    # Re-scan every byte alignment. The remaining matches straddle ARM
    # instructions or numeric table entries; don't turn them into write slots.
    unaligned = {m.start() for m in re.finditer(rb"(?=..[\x0f-\x12]\x02)", data, re.S)
                 if m.start() % 4 and u32(data, m.start()) - 0x2000000 in occupied}
    assert unaligned == {0xb37, 0x160f7, 0x32579, 0x32589, 0x32c47, 0x32cc3,
                         0x45901, 0x45c89, 0x64e19, 0x78cb9, 0x8b1a6, 0xc1a89, 0x121a2b}
    # Look for unreferenced strings as well as kana glued to other records.
    assert [m.start() for m in RUN.finditer(data) if m.start() not in occupied] == [0x1a84a]
    sjis = rb"[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]"
    for start, end in [(0xf0d1c, 0xf1154), (0xff2a8, 0x11c770), (0x124ca0, 0x12bd20)]:
        for m in re.finditer(rb"(?:" + sjis + rb"|[ -~\n])+\0", data[start:end]):
            if not m[0].isascii():
                assert set(range(start+m.start(), start+m.end()-1)) <= occupied, hex(start+m.start())
    return rows


def banner(data, lang):
    for p in range(0x240, 0x840, 256):
        jp = data[p:p+256].decode("utf-16le").rstrip("\0")
        yield {"id": f"banner:{p:04X}", "box": "banner", "jp": jp, lang: "", "max": 254}


def verify(data, rows):
    """Reconstruct a complete file, copying only gaps between physical records."""
    cursor = 0
    out = bytearray()
    for row in rows:
        bank, off = row["id"].split(":")
        pos = int(off, 16)
        assert cursor <= pos, row["id"]
        out.extend(data[cursor:pos])
        if bank == "banner":
            text = row["jp"].encode("utf-16le")
            assert len(text) <= 254
            record = text.ljust(256, b"\0")
            size = 256
        elif bank == "arm":
            record = JP.encode(row["jp"]) + b"\0"
            size = data.index(0, pos) + 1 - pos
        else:
            text = JP.encode(row["jp"])
            record = bytes([92, len(text)+4]) + text + b"\0\0"
            size = data[pos+1]
        cursor = pos + size
        assert record == data[pos:cursor], row["id"]
        out.extend(record)
    out.extend(data[cursor:])
    assert out == data


def extract(folder, lang):
    check()
    rom = NintendoDSRom.fromFile("rom/hayate.nds")
    names = [name.encode("cp932") for name in ("ハヤテ", "ナギ", "マリア")]
    long_run = re.compile(KANA + rb"{5,}")
    for i, data in enumerate(rom.files):
        if not 2487 <= i <= 2683 and (long_run.search(data) or any(n in data for n in names)):
            assert bytes(data[:4]) in (b"RGCN", b"BMD0", b"BCA0"), i
    folder.mkdir(parents=True, exist_ok=True)
    counts = Counter()

    def save(name, data, rows):
        path = folder / (name + ".json")
        if not path.exists():
            with path.open("x", encoding="utf8", newline="\n") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
                f.write("\n")
        saved = json.loads(path.read_text("utf8"))
        assert [r["id"] for r in saved] == [r["id"] for r in rows], path
        verify(data, saved)
        counts.update(r["box"] for r in saved)

    for i in range(2487, 2684):
        data = bytes(rom.files[i])
        save(f"{i}_{Path(rom.filenames.filenameOf(i)).stem}", data, scenario(i, data, lang))
    save("arm", rom.arm9, menus(rom.arm9, lang))
    save("banner", rom.iconBanner, list(banner(rom.iconBanner, lang)))
    print("Round trip:", dict(counts))
    assert counts == dict(speaker=15090, line=15348, choice=322, contest=294,
                          keyboard=10, arm=1849, format=5, **{"wireless-id": 2}, banner=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="use an empty temporary directory")
    parser.add_argument("--out", type=Path, default=Path("work/extract"))
    parser.add_argument("--lang", default="en")
    args = parser.parse_args()
    if not re.fullmatch("[a-z]{2}", args.lang) or args.lang in ("jp", "id"):
        parser.error("expected a two-letter target language")
    if args.check:
        with TemporaryDirectory() as tmp:
            extract(Path(tmp), args.lang)
    else:
        extract(args.out, args.lang)
