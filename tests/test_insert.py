"""Guard the pinned script VM and the ARM9 English autoload layout."""
from pathlib import Path
import struct
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/"tools"))

import insert  # noqa: E402
from markers import tag  # noqa: E402


def test_advance_and_markers():
    assert len({tag(i) for i in range(32876)}) == 32876
    assert insert.literal("Hi@{}") == b"Hi\x81\xad\x81\xae\x81\xaf"


def test_jump_over_resized_literal():
    header = bytearray(48)
    header[47] = 1
    data = header + b"&\x0a$\x01" + bytes(4) + b"&<$\x01\\\x05X\0\0"
    for p in (32,52):
        struct.pack_into("<I",data,p,len(data))
    data += b"#\x02L\x01"
    row = {"id":"2487:003C","box":"line"}
    result = insert.scenario(2487,data,[(row,b"123456")])
    for p in (32,52):
        assert insert.u32(result,p) == 70
    assert result[70:74] == b"#\x02L\x01"


@pytest.mark.skipif(not (ROOT/"rom/hayate.nds").exists(), reason="no dump in rom/")
def test_pool_and_false_reference():
    from extract import menus
    from ndspy.rom import NintendoDSRom

    old = NintendoDSRom.fromFile(str(ROOT/"rom/hayate.nds")).arm9
    row = next(r for r in menus(old, "en") if r["id"]=="arm:11BEB8")
    updated = insert.menus(old,[(row,b"Prompt")])
    assert insert.u32(updated,0x11bdf4) == insert.POOL
    assert insert.u32(updated,0x11e9c4) == insert.u32(old,0x11e9c4)
    assert updated[insert.TABLE:insert.TABLE+7] == b"Prompt\0"
    start, end = struct.unpack_from("<II",updated,0xb9c)
    assert end-start == 36
    assert updated[start-insert.BASE:-12] == old[insert.TABLE:]
    assert struct.unpack("<III",updated[-12:]) == (insert.POOL,insert.SIZE,0)
    assert insert.u32(updated,0x9d20) == insert.POOL+insert.SIZE
    with pytest.raises(AssertionError):
        insert.menus(old,[(dict(row,slots=[0x11e9c4]),b"Bad")])
