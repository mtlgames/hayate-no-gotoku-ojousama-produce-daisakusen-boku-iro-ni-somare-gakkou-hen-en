"""build.py: original dump -> build/hayate_en.nds.

    python -X utf8 build.py

Checks the dump against rom.sha1, unpacks it with ndspy, applies the translation steps and repacks it
byte-exactly (tools/ndsrom.py). With no edits the output is identical to the original (tests/test_identity.py).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))

import ndspy.rom  # noqa: E402

import check_rom  # noqa: E402
import ndsrom  # noqa: E402

ORIG = ROOT / "rom/hayate.nds"
OUT = ROOT / "build/hayate_en.nds"


def build(orig_bytes):
    rom = ndspy.rom.NintendoDSRom(orig_bytes)
    # translation steps go here (text insertion, graphics, code patches)
    return ndsrom.save(rom, orig_bytes)


def main():
    check_rom.check()
    orig = ORIG.read_bytes()
    out = build(orig)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(out)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(out):#x} bytes)")


if __name__ == "__main__":
    main()
