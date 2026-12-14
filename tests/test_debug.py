"""Check the debug catalog and viewer without starting an emulator."""
from collections import Counter
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

from view_strings import NintendoDSRom, block, catalog  # noqa: E402

DUMP = ROOT / "rom/hayate.nds"


def test_viewer_payload():
    # @n remains two bytes and the size counts the header and both NULs.
    assert block([("test", b"a@nb")]) == b"&<$\x01\\\x08a@nb\0\0&\x06$\0"
    with pytest.raises(ValueError):
        block([("too big", b"a"*252)])


@pytest.mark.skipif(not DUMP.is_file(), reason="no dump in rom/")
def test_debug_catalog():
    rom = NintendoDSRom.fromFile(str(DUMP))
    rows = dict(catalog(rom))
    assert Counter(kind for kind, _ in rows.values()) == {
        "line": 15348, "speaker": 15090, "contest": 294, "choice": 322,
        "arm": 1816, "banner": 6,
    }
    assert all(0 < len(data) <= 251 and b"\0" not in data for _, data in rows.values())
    assert rows["2487:012E"] == ("speaker", "ナギ".encode("cp932"))
    assert b"@n" in rows["arm:101108"][1]
    assert "arm:129BB4" in rows and "arm:103001" not in rows
    assert "arm:10C054" not in rows  # compare-only name

    table = (ROOT / "tools/debug/scenes.tsv").read_text("utf8")
    scenes = {}
    for row in table.splitlines():
        if row and not row.startswith("#"):
            name, flag, frames = row.split("\t")
            assert name not in scenes and int(frames) > 0
            scenes[name] = flag
    # The YHQJ table also contains names for other editions. Only the files
    # present in our NitroFS are valid targets.
    events = {}
    for i in range(1, 283):
        pos = 0x11b5fc + i*4
        ptr = int.from_bytes(rom.arm9[pos:pos+4], "little") - 0x2000000
        events[rom.arm9[ptr:ptr+16].split(b"\0")[0].decode("ascii").lower()] = i
    expected = {Path(rom.filenames.filenameOf(i)).stem for i in range(2487, 2684)}
    targets = {n for n in scenes if n.startswith(("adv_", "sys_"))}
    assert targets == expected.intersection(events)
    assert len(targets) == 174
    for name in targets:
        assert scenes[name] == f"0224D554={events[name] % 256:02X}"
