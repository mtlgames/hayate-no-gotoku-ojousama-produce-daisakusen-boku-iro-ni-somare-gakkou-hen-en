"""Phase 7 done-when, one command (exit 0 only when all hold):

    python -X utf8 tools/phase7_check.py

1. `build.py` builds build/hayate_en.nds (English script + re-imported graphics + TEX0 model textures) and build/text.tsv.
2. `tools/check.py` (tests + `batches.py lint` + `script_tool.py sync --check`) and `boxes.py build/text.tsv docs/boxes.tsv`.
3. No write outside the allowed regions (the romdiff idea at NitroFS level, since a repack moves files):
   - changed NitroFS files are only ADV script banks (work/extract), the three NFTR fonts (CMAP aliases) and
     the graphics/texture files tools/gfx_vtr.py + tools/gfx.py + tools/gfx_tex.py re-import; every graphics
     file matches those writers byte-for-byte, and only OBJ NCGRs (<= 128 KiB OBJ VRAM) and NCERs may change size;
   - ARM9 before the English pool differs from the original only at the string pointer slots and the two
     crt0 words insert.menus moves (0xB9C-0xBA3, 0x9D20-0x9D23); after the pool the original tail and 12-byte
     autoload descriptor follow unchanged; ARM7 and the overlay tables are unchanged;
   - the icon/banner differs only inside translated title fields and its valid CRC16;
   - zero leftover Japanese kana/kanji in any ADV script literal, non-data ARM9 pointer slot, or banner title.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from ndspy import _common
import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import gfx_vtr  # noqa: E402,F401  (wraps gfx.apply with repacked vtr NCERs, matching build.py)
import gfx  # noqa: E402
import gfx_tex  # noqa: E402
import insert  # noqa: E402
import markers  # noqa: E402
import recon  # noqa: E402
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")


def run(cmd):
    r = subprocess.run(PY + cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf8")
    tail = (r.stdout + r.stderr).strip().splitlines()[-2:]
    print(f"{Path(cmd[0]).name}: exit {r.returncode}  " + " | ".join(tail))
    return r.returncode == 0


def diff(a, b):
    return [i for i in range(min(len(a), len(b))) if a[i] != b[i]]


def main():
    ok = (
        run(["build.py"])
        and run(["tools/check.py"])
        and run([str(Path(SCRIPTS) / "boxes.py"), "build/text.tsv", "docs/boxes.tsv"])
    )
    orig = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "rom/hayate.nds"))
    new = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "build/hayate_en.nds"))
    bad = []

    banks, arm_rows, banner_rows = set(), [], []
    for p in (ROOT / "work/extract").glob("*.json"):
        bank = p.stem.split("_")[0]
        rows = json.loads(p.read_text("utf8"))
        if bank == "arm":
            arm_rows = rows
        elif bank == "banner":
            banner_rows = rows
        else:
            banks.add(int(bank))
    probe = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "rom/hayate.nds"))
    before = list(probe.files)
    gfx.apply(probe)
    gfx_tex.apply(probe)
    art = {i for i, (x, y) in enumerate(zip(before, probe.files)) if x != y}
    allowed = banks | set(range(1936, 1939)) | art
    if len(orig.files) != len(new.files):
        bad.append(f"file count {len(orig.files)} -> {len(new.files)}")
    for i, (x, y) in enumerate(zip(orig.files, new.files)):
        if x == y:
            continue
        name = orig.filenames.filenameOf(i) or f"file_{i}"
        if i not in allowed:
            bad.append(f"file {i} {name} changed but no writer owns it")
        elif i in art:
            if y != probe.files[i]:
                bad.append(f"graphics file {i} {name} differs from graphics writers")
            elif len(x) != len(y):
                is_obj_ncgr = name.endswith(".NCGR") and gfx.cell_file(orig, i) is not None
                if not (name.endswith(".NCER") or (is_obj_ncgr and len(y) <= 131072)):
                    bad.append(f"graphics file {i} {name} changed size {len(x)} -> {len(y)}")
    if orig.arm7 != new.arm7:
        bad.append("ARM7 changed")
    if orig.arm9OverlayTable != new.arm9OverlayTable or orig.arm7OverlayTable != new.arm7OverlayTable:
        bad.append("overlay table changed")

    a, b = orig.arm9, new.arm9
    T, S = insert.TABLE, insert.SIZE
    slots = {s + k for r in arm_rows for s in r.get("slots", ()) for k in range(4)}
    fixed = set(range(0xB9C, 0xBA4)) | set(range(0x9D20, 0x9D24))
    stray = [i for i in diff(a[:T], b[:T]) if i not in slots | fixed]
    if stray:
        bad.append(f"ARM9: {len(stray)} bytes changed outside pointer slots, first at {stray[0]:#x}")
    if len(b) != len(a) + S + 12 or b[T + S:T + S + len(a) - T] != a[T:]:
        bad.append("ARM9: bytes after the English pool differ from the original tail")

    fields = {insert.offset(r) + k for r in banner_rows for k in range(256)} | {2, 3}
    stray = [i for i in diff(orig.iconBanner, new.iconBanner) if i not in fields]
    if stray or len(orig.iconBanner) != len(new.iconBanner):
        bad.append(f"banner: changes outside title fields ({len(stray)} bytes)")
    elif int.from_bytes(new.iconBanner[2:4], "little") != _common.crc16(new.iconBanner[32:0x840]):
        bad.append("banner: CRC16 mismatch")

    # Leftover-Japanese check over every script literal, non-data ARM9 slot, and banner title in the built ROM.
    jp_hits = []
    for bi in sorted(banks):
        data = new.files[bi]
        for box, pos in recon.literals(bi, data):
            txt = data[pos + 2:pos + data[pos + 1] - 2].decode("cp932", "replace")
            if JP.search(txt):
                jp_hits.append(f"{bi}:{pos:04X} ({box}) {txt[:40]!r}")
    for r in arm_rows:
        if r.get("status") == "data" or markers.group(r) == "data":
            continue
        ptr = insert.u32(b, r["slots"][0])
        off = T + (ptr - insert.POOL) if insert.POOL <= ptr < insert.POOL + S else ptr - insert.BASE
        txt = b[off:b.index(0, off)].decode("cp932", "replace")
        if JP.search(txt):
            jp_hits.append(f"{r['id']} {txt[:40]!r}")
    for r in banner_rows:
        off = insert.offset(r)
        txt = new.iconBanner[off:off + 256].decode("utf-16le").rstrip("\0")
        if JP.search(txt):
            jp_hits.append(f"{r['id']} {txt[:40]!r}")
    if jp_hits:
        bad.append(f"leftover Japanese in built ROM: {len(jp_hits)}, first: {jp_hits[0]}")

    changed = sum(1 for x, y in zip(orig.files, new.files) if x != y)
    print("\n".join(bad) or f"writes: {changed} files changed ({len(banks)} script, 3 font, {len(art)} gfx/tex), all owned; ARM9/banner clean; 0 leftover JP")
    sys.exit(0 if ok and not bad else 1)


if __name__ == "__main__":
    main()
