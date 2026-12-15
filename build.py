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


def write_log(writes, path):
    """Save per-component write log in romdiff --writes compatible fields: component<TAB>OFFSET ORIG NEW writer."""
    lines = []
    for comp in sorted(writes):
        if comp.endswith(":literals"):
            continue
        for off, want_orig, want_new, by in writes[comp]:
            lines.append(f"{comp}\t{off:X} {want_orig.hex()} {want_new.hex()} {by}\n")
    Path(path).write_text("".join(lines), "utf8", newline="\n")


def build(orig_bytes, mode="english", out_dir=None, writes=None):
    rom = ndspy.rom.NintendoDSRom(orig_bytes)
    if mode == "markers":
        from markers import apply
        apply(rom)
    elif mode == "english":
        from english import apply
        apply(rom, out_dir=out_dir, writes=writes)
        import gfx_vtr  # noqa: F401  (wraps gfx.apply: installs the repacked vtr NCERs, gfx/out/vtr/*.ncer)
        import gfx
        gfx.apply(rom)  # redrawn graphics text under gfx/out/
        import gfx_tex
        gfx_tex.apply(rom, writes=writes)  # TEX0 model textures under gfx/out/tex/
    out = ndsrom.save(rom, orig_bytes)
    if writes is not None and mode == "english":
        hdr = []
        for off, ln, name in ((0x2C, 4, "arm9_size"), (0x30, 4, "arm7_off"), (0x40, 4, "fnt_off"),
                              (0x48, 4, "fat_off"), (0x68, 4, "icon_off"), (0x80, 4, "used_size"),
                              (0x15E, 2, "hdr_crc")):
            if orig_bytes[off:off + ln] != out[off:off + ln]:
                hdr.append((off, orig_bytes[off:off + ln], out[off:off + ln], f"header:{name}"))
        writes["header"] = hdr
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--markers", action="store_true", help="local engine and width test")
    parser.add_argument("--identity", action="store_true", help="unpack and repack with no edits")
    args = parser.parse_args()
    check_rom.check()
    orig = ORIG.read_bytes()
    mode = "markers" if args.markers else "identity" if args.identity else "english"
    writes = {} if mode == "english" else None
    out = build(orig, mode, writes=writes)
    assert len(out) == len(orig)
    OUT.parent.mkdir(exist_ok=True)
    if writes is not None:
        write_log(writes, OUT.parent / "writes.tsv")
    if mode == "english":
        from view_strings import write_string_table
        write_string_table(ndspy.rom.NintendoDSRom(out), OUT.parent / "strings.tsv")
    # scene_states --resume also checks mtime. A byte-identical rebuild
    # should preserve the eligibility of hash-verified state proofs.
    if OUT.is_file() and OUT.read_bytes() == out:
        print(f"unchanged {OUT.relative_to(ROOT)} ({len(out):#x} bytes)")
        return
    OUT.write_bytes(out)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(out):#x} bytes)")


if __name__ == "__main__":
    main()
