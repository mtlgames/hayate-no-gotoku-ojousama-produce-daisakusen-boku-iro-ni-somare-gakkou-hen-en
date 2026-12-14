"""build.py: original dump -> build/hayate_en.nds.

    python -X utf8 build.py

Checks the dump against rom.sha1, unpacks it with ndspy, applies the translation steps and repacks it
byte-exactly (tools/ndsrom.py). With no edits the output is identical to the original (tests/test_identity.py).
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))

import ndspy.rom  # noqa: E402

import check_rom  # noqa: E402
import ndsrom  # noqa: E402

ORIG = ROOT / "rom/hayate.nds"
OUT = ROOT / "build/hayate_en.nds"


def build(orig_bytes, mode="english"):
    rom = ndspy.rom.NintendoDSRom(orig_bytes)
    if mode == "markers":
        from markers import apply
        apply(rom)
    elif mode == "english":
        from english import apply
        apply(rom)
        import gfx_vtr  # noqa: F401  (wraps gfx.apply: installs the repacked vtr NCERs, gfx/out/vtr/*.ncer)
        import gfx
        gfx.apply(rom)  # redrawn graphics text under gfx/out/
        import gfx_tex
        gfx_tex.apply(rom)  # TEX0 model textures under gfx/out/tex/
    return ndsrom.save(rom, orig_bytes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--markers", action="store_true", help="local engine and width test")
    parser.add_argument("--identity", action="store_true", help="unpack and repack with no edits")
    args = parser.parse_args()
    check_rom.check()
    orig = ORIG.read_bytes()
    out = build(orig, "markers" if args.markers else "identity" if args.identity else "english")
    assert len(out) == len(orig)
    OUT.parent.mkdir(exist_ok=True)
    # scene_states --resume also checks mtime. A byte-identical rebuild
    # should preserve the eligibility of hash-verified state proofs.
    if OUT.is_file() and OUT.read_bytes() == out:
        print(f"unchanged {OUT.relative_to(ROOT)} ({len(out):#x} bytes)")
        return
    OUT.write_bytes(out)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(out):#x} bytes)")


if __name__ == "__main__":
    main()
