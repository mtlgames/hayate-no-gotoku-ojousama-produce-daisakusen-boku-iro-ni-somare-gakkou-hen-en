"""VWF hook bytes, call sites and glyph sheet."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import vwf  # noqa: E402


def test_hook_matches_source():
    keystone = pytest.importorskip("keystone")
    ks = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM)
    enc, _ = ks.asm(vwf.HOOK_ASM, vwf.HOOK_ADDR)
    assert bytes(enc) == vwf.HOOK
    enc, _ = ks.asm(vwf.CONTEST_ASM.replace("PEN", hex(vwf.PEN_ADDR)), vwf.CONTEST_ADDR)
    assert bytes(enc) == vwf.CONTEST
    enc, _ = ks.asm(vwf.NAME_ASM, vwf.NAME_ADDR)
    assert bytes(enc) == vwf.NAME
    assert len(vwf.region()) == vwf.POOL_SIZE - vwf.HOOK_REL


def _target(site, word):
    word = int.from_bytes(word[:4], "little")
    assert word >> 24 == 0xEB
    off = word & 0xFFFFFF
    off -= (off & 0x800000) << 1
    return site + 8 + off * 4


def test_site_patches_branch_to_hooks():
    patches = vwf.head_patches()
    assert len(patches) == 5
    for site, want, new, _ in patches:
        dest = {vwf.NAME_SITE: vwf.NAME_ADDR}.get(site, vwf.CONTEST_ADDR if site in vwf.CONTEST_SITES else vwf.HOOK_ADDR)
        assert _target(site, new) == dest
        if site in vwf.CONTEST_SITES:
            assert _target(site, want) == 0x02028ECC  # the original call: the wrapper the hook calls


def test_glyph_sheet():
    glyphs = vwf.load()
    adv = vwf.advances()
    assert adv[" "] == 3 and adv["i"] == 2 and adv["m"] == 6
    assert all(2 <= a <= 6 for a in adv.values())
    for code, rows in glyphs.items():
        assert all(set(r) <= {"#", "."} for r in rows), hex(code)
