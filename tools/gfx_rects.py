"""Rectangle checks over every redraw (the skill's rectcover.py logic, on palette indices):

    python -X utf8 tools/gfx_rects.py [GROUP ...]

For each drawn image of gfx/<group>.tsv (gfx/out/<group>/<ncgr>_<part>.npy, or .png for tex):
  spill    a cleared rect (fill set) whose original lettering runs past its edge: Japanese left beside the English
  outside  pixels changed outside every row's rect: art lost or repainted beyond the declared area
A row with a `base` (the plate rebuilt from another part) repaints the whole image by design: `outside` is not
checked there. Any other failure must be reviewed and listed in gfx/rect_ok.tsv (`ncgr_part<TAB>check<TAB>why`,
check = spill or outside); exit 1 when an unreviewed failure remains. vtr titles (drawn by code) are skipped.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_boot  # noqa: E402,F401  (palettes; the indices are what is compared)
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / "scripts"))
import rectcover  # noqa: E402

OK = gfx.GFX / "rect_ok.tsv"


def reviewed():
    out = {}
    if OK.is_file():
        for line in OK.read_text("utf8").splitlines():
            c = line.split("\t")
            if len(c) >= 3 and not line.startswith("#") and c[2].strip():
                out[(c[0].strip(), c[1].strip())] = c[2].strip()
    return out


def rect(r):
    return tuple(int(v) for v in r["rect"].split(","))


def images(group, rom):
    """(name, original indices, drawn indices, rows) for each drawn image of the group."""
    if group == "tex":
        import gfx_tex
        for (fid, name), rows in gfx_tex.read_rows().items():
            png = gfx_tex.OUTDIR / f"{fid}_{name}.png"
            if png.is_file():
                yield f"{fid}_{name}", gfx_tex.tex_render(rom, fid, name)[1], np.array(Image.open(png)), rows
        return
    for (ncgr, part), rows in gfx.read_group(group).items():
        npy = gfx.GFX / "out" / group / f"{ncgr}_{part}.npy"
        if npy.is_file():
            yield f"{ncgr}_{part}", gfx.render(rom, ncgr, part)[1], np.load(npy), rows


def check_group(group, rom, ok, out=print):
    bad = []
    for name, old, new, rows in images(group, rom):
        px = old.astype(int).tolist()
        cleared = [rect(r) for r in rows if (r.get("fill") or "-") not in ("-", "")]
        for rc in cleared:
            left, right, top, bottom, art = rectcover.spill(px, rc)
            if (left or right or top or bottom) and not art:
                bad.append((name, "spill", f"{rc}: original lettering runs past it "
                                           f"(left {left}, right {right}, top {top}, bottom {bottom})"))
        if any((r.get("base") or "-") not in ("-", "") for r in rows) or old.shape != new.shape:
            continue
        rects = [rect(r) for r in rows]
        diff = old.astype(int) % 256 != new.astype(int) % 256
        inside = np.zeros(diff.shape, bool)
        for x, y, w, h in rects:
            inside[max(y, 0):y + h, max(x, 0):x + w] = True
        n = int((diff & ~inside).sum())
        if n:
            bad.append((name, "outside", f"{n} pixels changed outside every rect"))
    fails = 0
    for name, kind, why in bad:
        if (name, kind) in ok:
            out(f"{group} {name} {kind}: reviewed ({ok[(name, kind)]})")
        else:
            out(f"{group} {name} {kind}: {why}")
            fails += 1
    return fails


def main(argv):
    groups = argv or sorted(p.stem for p in gfx.GFX.glob("*.tsv")
                            if p.stem not in ("kept", "kept_cells", "banks", "pairs", "cells", "rect_ok", "vtr")
                            and p.read_text("utf8").split("\t", 1)[0].lstrip("#").strip() == "ncgr")
    rom = gfx.rom_files()
    ok = reviewed()
    fails = sum(check_group(g, rom, ok) for g in groups)
    print(f"rect checks: {fails} unreviewed failures in {len(groups)} groups")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
