"""Phase 7 done-when, one command (exit 0 only when all hold):

    python -X utf8 tools/phase7_check.py

1. `build.py` builds build/hayate_en.nds (English script + re-imported graphics).
2. `batches.py lint`: every JP line has English (or a keep_jp.txt reason); widths, control codes, glossary.
3. No write outside the allowed regions (the romdiff idea at NitroFS level, since a repack moves files):
   - changed NitroFS files are only ADV script banks (work/extract), the three NFTR fonts (CMAP aliases) and
     the graphics files tools/gfx.py re-imports; graphics files keep their size (tiles edited in place);
   - ARM9 before the English pool differs from the original only at the string pointer slots and the two
     crt0 words insert.menus moves (0xB9C-0xBA3, 0x9D20-0x9D23); after the pool the original bytes follow
     unchanged; ARM7 and the overlay table are unchanged;
   - the icon/banner differs only inside translated title fields and its CRC.
"""
import json
import subprocess
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import gfx  # noqa: E402
import insert  # noqa: E402

PY = [sys.executable, "-X", "utf8"]


def run(cmd):
    r = subprocess.run(PY + cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf8")
    tail = (r.stdout + r.stderr).strip().splitlines()[-2:]
    print(f"{cmd[0]}: exit {r.returncode}  " + " | ".join(tail))
    return r.returncode == 0


def diff(a, b):
    return [i for i in range(min(len(a), len(b))) if a[i] != b[i]]


def main():
    ok = run(["build.py"]) and run(["tools/batches.py", "lint"])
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
    art = {i for i, (x, y) in enumerate(zip(before, probe.files)) if x != y}
    allowed = banks | set(range(1936, 1939)) | art
    if len(orig.files) != len(new.files):
        bad.append(f"file count {len(orig.files)} -> {len(new.files)}")
    for i, (x, y) in enumerate(zip(orig.files, new.files)):
        if x == y:
            continue
        if i not in allowed:
            bad.append(f"file {i} {orig.filenames.filenameOf(i)} changed but no writer owns it")
        elif i in art and len(x) != len(y):
            bad.append(f"graphics file {i} changed size {len(x)} -> {len(y)}")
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
    if b[T + S:T + S + len(a) - T] != a[T:]:
        bad.append("ARM9: bytes after the English pool differ from the original tail")

    fields = {insert.offset(r) + k for r in banner_rows for k in range(256)} | {2, 3}
    stray = [i for i in diff(orig.iconBanner, new.iconBanner) if i not in fields]
    if stray or len(orig.iconBanner) != len(new.iconBanner):
        bad.append(f"banner: changes outside title fields ({len(stray)} bytes)")

    print("\n".join(bad) or f"writes: {len(allowed & set(i for i, (x, y) in enumerate(zip(orig.files, new.files)) if x != y))} files changed, all owned; ARM9 and banner only in their regions")
    sys.exit(0 if ok and not bad else 1)


if __name__ == "__main__":
    main()
