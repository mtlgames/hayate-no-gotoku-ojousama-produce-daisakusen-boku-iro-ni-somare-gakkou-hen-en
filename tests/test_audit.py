"""Regression tests for the independent Phase 7 write, graphics, container, and jp_left audit.

Builds its own English ROM into a temporary directory (never reads build/hayate_en.nds) and verifies both
that the clean build passes and that every bypass class fails.
"""
from pathlib import Path
import struct
import sys

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.append(str(ROOT / "tools"))

import audit  # noqa: E402
import build as rom_build  # noqa: E402
import english  # noqa: E402
import ndsrom  # noqa: E402

pytestmark = pytest.mark.skipif(not (ROOT / "rom/hayate.nds").exists(), reason="no dump in rom/")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    orig_bytes = (ROOT / "rom/hayate.nds").read_bytes()
    td = tmp_path_factory.mktemp("audit_rom")
    writes = {}
    new_bytes = rom_build.build(orig_bytes, "english", out_dir=td, writes=writes)
    writes_tsv = td / "writes.tsv"
    rom_build.write_log(writes, writes_tsv)
    orig_rom = ndspy.rom.NintendoDSRom(orig_bytes)
    new_rom = ndspy.rom.NintendoDSRom(new_bytes)
    script_rows, arm_rows, banner_rows = audit.load_extract()
    tl = english.english()
    return {
        "orig_bytes": orig_bytes,
        "new_bytes": new_bytes,
        "writes_tsv": writes_tsv,
        "orig_rom": orig_rom,
        "new_rom": new_rom,
        "script_rows": script_rows,
        "arm_rows": arm_rows,
        "banner_rows": banner_rows,
        "tl": tl,
    }


def _clone_rom(rom_bytes):
    return ndspy.rom.NintendoDSRom(rom_bytes)


def test_clean_build_passes_full_audit(built):
    bad, summary = audit.audit_rom(built["orig_bytes"], built["new_bytes"], built["writes_tsv"])
    assert bad == [], bad
    assert "176/197 script, 3 font, 452 gfx/tex" in summary
    assert "631 files changed" in summary


def test_zeroing_font_byte0_fails(built):
    mut = _clone_rom(built["new_bytes"])
    f = bytearray(mut.files[1936])
    f[0] = 0
    mut.files[1936] = bytes(f)
    bad, _ = audit.audit_fonts(built["orig_rom"], mut)
    assert any("font 1936" in e for e in bad), bad


def test_zeroing_text_free_bank_2636_fails(built):
    mut = _clone_rom(built["new_bytes"])
    b = bytearray(mut.files[2636])
    b[0] = 0
    mut.files[2636] = bytes(b)
    bad, _, _ = audit.audit_scripts(built["orig_rom"], mut, built["script_rows"], built["tl"])
    assert any("script 2636" in e for e in bad), bad


def test_corrupting_autoload_descriptor_last_byte_fails(built):
    mut = _clone_rom(built["new_bytes"])
    arm = bytearray(mut.arm9)
    arm[-1] ^= 1
    mut.arm9 = bytes(arm)
    bad, _ = audit.audit_arm9(built["orig_rom"], mut, built["arm_rows"], built["tl"])
    assert any("autoload (new)" in e for e in bad), bad


def test_redirecting_arm9_slot_fails(built):
    mut = _clone_rom(built["new_bytes"])
    arm = bytearray(mut.arm9)
    # Redirect unlock message slot (+7DA98) to the name prompt slot (+7DA88)'s target.
    arm[0x7DA98:0x7DA9C] = arm[0x7DA88:0x7DA8C]
    mut.arm9 = bytes(arm)
    bad, _ = audit.audit_arm9(built["orig_rom"], mut, built["arm_rows"], built["tl"])
    assert any("0x07DA98" in e for e in bad), bad


def test_modifying_arm9_data_slot_fails(built):
    mut = _clone_rom(built["new_bytes"])
    arm = bytearray(mut.arm9)
    # 0x100CA4 is the hiragana keyboard data pointer slot.
    arm[0x100CA4] ^= 1
    mut.arm9 = bytes(arm)
    bad, _ = audit.audit_arm9(built["orig_rom"], mut, built["arm_rows"], built["tl"])
    assert any("0x100CA4" in e for e in bad), bad


def test_omitting_model_63_fails(built):
    """Restoring model 63 (1Body/b_039_00.nsbmd) to its Japanese original must fail the full audit."""
    mut = _clone_rom(built["new_bytes"])
    mut.files[63] = bytes(built["orig_rom"].files[63])
    mut_bytes = ndsrom.save(mut, built["orig_bytes"])
    bad_full, _ = audit.audit_rom(built["orig_bytes"], mut_bytes)
    assert any("tex 63" in e for e in bad_full), bad_full


def test_kana_in_text_free_bank_2636_caught_by_jp_left(built):
    """Five kana inserted at the end of bank 2636 must be caught by independent jp_left.py scanning."""
    mut = _clone_rom(built["new_bytes"])
    kana = "あいうえお".encode("cp932")
    b = bytearray(mut.files[2636])
    b[-len(kana):] = kana
    mut.files[2636] = bytes(b)
    mut_bytes = ndsrom.save(mut, built["orig_bytes"])
    fato, fats = struct.unpack_from("<II", mut_bytes, 0x48)
    fat = [struct.unpack_from("<II", mut_bytes, fato + 8 * i) for i in range(fats // 8)]
    ranges = [f"{fat[i][0]:x}-{fat[i][1] - 1:x}" for i in range(2487, 2684)]
    bad = audit.audit_jp_left(mut_bytes, mut, built["arm_rows"], built["banner_rows"], ranges)
    assert any("jp_left scripts" in e for e in bad), bad


def test_corrupting_container_tail_padding_fails(built):
    mut_bytes = bytearray(built["new_bytes"])
    mut_bytes[-1] = 0x00
    mut = _clone_rom(bytes(mut_bytes))
    bad, _, _ = audit.audit_container(built["orig_bytes"], bytes(mut_bytes), built["orig_rom"], mut)
    assert any("tail padding" in e for e in bad), bad
