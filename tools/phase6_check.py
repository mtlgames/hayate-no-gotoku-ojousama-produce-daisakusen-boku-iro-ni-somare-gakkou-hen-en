"""Phase 6 done-when, one command (exit 0 only when all hold):

    python -X utf8 tools/phase6_check.py

1. `batches.py check`: every shipped English line passes (widths, codes, glossary).
2. Story pass: `qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts` (every chapter ok/fixed, current).
3. Review dispositions: `review_ledger.py` (every Critical/Important batch-review finding applied, superseded by a
   later edit, or ruled in docs/review_ledger.tsv).
4. Graphics coverage, per file id: every id of every survey row in docs/re/graphics.md (`| BG|OBJ|TEX | ids |`) is
   drawn (a gfx/*.tsv row or a gfx/out/<group>/<id>_* file, as the bank or as an sNNNN screen), a byte-identical
   copy of a drawn file (the build edits such twins too), or named in a gfx/kept.tsv line (`ids<TAB>reason`).
5. Graphics states: in every drawn OBJ bank, an undrawn cell that is a copy of a drawn cell or shares the tiles a
   drawn cell's lettering changes (a missed button state) fails, unless gfx/kept_cells.tsv names it with a reason.
6. Coexistence: every drawn bank imports with all its drawn images together (gfx.import_obj_bank re-renders every
   cell and compares; gfx.import_bg), no conflict.
7. Rectangles: `gfx_rects.py` (rectcover spill/outside over every redraw) has no unreviewed failure.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def ids_of(spec):
    out = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out |= set(range(int(a), int(b) + 1))
        elif part.isdigit():
            out.add(int(part))
    return out


def survey_rows(text):
    """[(kind, spec)] of the survey table rows."""
    return [(m.group(1), m.group(2).strip()) for m in
            (re.match(r"^\|\s*(BG|OBJ|TEX)\s*\|\s*([0-9,\- ]+)\|", line) for line in text.splitlines()) if m]


def kept_ids(lines):
    """{id: reason} from gfx/kept.tsv lines (`ids<TAB>reason`; a line may name any subset of a survey row)."""
    out = {}
    for line in lines:
        if "\t" in line and not line.startswith("#"):
            spec, why = line.split("\t", 1)
            if why.strip():
                for i in ids_of(spec):
                    out[i] = why.strip()
    return out


def coverage(rows, drawn, kept, twins=None):
    """Problems: survey ids neither drawn, a twin of a drawn id, nor kept."""
    twins = twins or {}
    bad = []
    for kind, spec in rows:
        for i in sorted(ids_of(spec)):
            if i in drawn or i in kept or (twins.get(i, set()) & drawn):
                continue
            bad.append(f"graphics: {kind} {i} (survey row {spec}) is not redrawn, a copy of a redrawn file, or kept")
    return bad


def drawn_ids():
    drawn = set()
    for f in (ROOT / "gfx").glob("*.tsv"):
        if f.stem in ("kept", "kept_cells", "banks", "pairs", "cells", "rect_ok"):
            continue
        for line in f.read_text("utf8").splitlines()[1:]:
            c = line.split("\t")
            if c and c[0].strip().isdigit():
                drawn.add(int(c[0]))
            if len(c) > 1 and re.match(r"s(\d+)$", c[1]):
                drawn.add(int(c[1][1:]))
    for p in (ROOT / "gfx/out").glob("*/*.*"):
        head, _, rest = p.stem.partition("_")
        if head.isdigit():
            drawn.add(int(head))
            m = re.match(r"s(\d+)$", rest)
            if m:
                drawn.add(int(m.group(1)))
    return drawn


def twin_ids(rom, ids):
    """{id: other files that carry the same image}: byte-identical files, and for an NCBR its NCGR (the
    build rewrites a linear NCBR twin from its redrawn NCGR, gfx.linear_twin)."""
    by = {}
    for i, f in enumerate(rom.files):
        by.setdefault(bytes(f), set()).add(i)
    out = {}
    for i in ids:
        if i >= len(rom.files):
            continue
        out[i] = by[bytes(rom.files[i])] - {i}
        name = rom.filenames.filenameOf(i) or ""
        if name.endswith(".NCBR"):
            j = rom.filenames.idOf(name[:-5] + ".NCGR")
            if j is not None:
                out[i].add(j)
    return out


def missed_states(cells, waived):
    """cells: {(ncgr, part): (drawn, copy_of_drawn, shares_lettering)}; waived: {(ncgr, part)}. Problems."""
    return [f"graphics: OBJ {n} {p} is undrawn but {'a copy of a drawn cell' if copy else 'shares lettering tiles with a drawn cell'}"
            f" (draw it, or add it to gfx/kept_cells.tsv with a reason)"
            for (n, p), (drawn, copy, share) in sorted(cells.items())
            if not drawn and (copy or share) and (n, p) not in waived]


def kept_cells():
    out = set()
    path = ROOT / "gfx/kept_cells.tsv"
    for line in path.read_text("utf8").splitlines() if path.is_file() else []:
        c = line.split("\t")
        if len(c) >= 3 and c[0].strip().isdigit() and c[2].strip():
            out |= {(int(c[0]), p.strip()) for p in c[1].split(",")}
    return out


def bank_states(rom, gfx):
    """{(ncgr, part): (drawn, copy, shares)} for every cell of every drawn OBJ bank."""
    import numpy as np
    drawn = {}
    for npy in (ROOT / "gfx/out").glob("*/*_c*.npy"):
        if npy.parent.name in ("tex", "vtr"):
            continue
        n, p = npy.stem.split("_", 1)
        drawn.setdefault(int(n), {})[p] = np.load(npy)
    out = {}
    for n, parts in drawn.items():
        cell = rom.files[gfx.cell_file(rom, n)]
        renders, letter = {}, set()
        for k in range(gfx.cell_count(cell)):
            try:
                renders[f"c{k}"] = gfx.render(rom, n, f"c{k}")[1]
            except ValueError:  # a cell with no OAM entries
                pass
        for p, a in parts.items():
            o = renders.get(p)
            if o is None or o.shape != a.shape:
                continue
            for x, y, tile, *_ in gfx.layout(rom, n, p)[0]:
                if (o[y:y+8, x:x+8] != a[y:y+8, x:x+8]).any():
                    letter.add(tile)
        for p, r in renders.items():
            tl = {b[2] for b in gfx.layout(rom, n, p)[0]}
            copy = p not in parts and any(renders[q].shape == r.shape and (renders[q] == r).all() for q in parts if q in renders)
            share = len(tl & letter) >= max(2, len(tl) // 4)
            out[(n, p)] = (p in parts, copy, share)
    return out


def coexist(rom, gfx):
    """Problems from importing every drawn image of each bank together."""
    import numpy as np
    bad, obj, bg = [], {}, set()
    for npy in (ROOT / "gfx/out").glob("*/*.npy"):
        if npy.parent.name == "tex":
            continue
        n, p = npy.stem.split("_", 1)
        if p.startswith("c"):
            obj.setdefault(int(n), {})[p] = np.load(npy)
        elif p.startswith("s"):
            bg.add(int(n))
    for n, images in sorted(obj.items()):
        conflicts = gfx.import_obj_bank(rom, n, images, gfx.tiles(rom.files[n]))[0]
        bad += [f"graphics: OBJ bank {n}: {c[3]}" for c in conflicts[:3]]
    for n in sorted(bg):
        images = {p.stem.split("_", 1)[1]: np.load(p) for p in (ROOT / "gfx/out").glob(f"*/{n}_s*.npy")}
        conflicts = gfx.import_bg(rom, n, images, gfx.tiles(rom.files[n]))[0]
        bad += [f"graphics: BG bank {n}: tile {c[0]}: {c[3]}" for c in conflicts[:3]]
    return bad


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf8")
    tail = (r.stdout + r.stderr).strip().splitlines()[-2:]
    print(f"{Path(cmd[3]).name}: exit {r.returncode}  " + " | ".join(tail))
    return r.returncode != 0


def main():
    py = [sys.executable, "-X", "utf8"]
    rc = 0
    rc |= run(py + [str(ROOT / "tools/batches.py"), "check"])
    rc |= run(py + [str(Path(SKILL) / "scripts/qa_gate.py"), "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts"])
    rc |= run(py + [str(ROOT / "tools/review_ledger.py")])
    import gfx
    import gfx_vtr  # noqa: F401  (installs the repacked vtr NCERs, as the build does)
    rom = gfx.rom_files()
    gfx_vtr.install_cells(rom)
    rows = survey_rows((ROOT / "docs/re/graphics.md").read_text("utf8"))
    kept = kept_ids((ROOT / "gfx/kept.tsv").read_text("utf8").splitlines())
    drawn = drawn_ids()
    every = set().union(*(ids_of(s) for _, s in rows))
    bad = coverage(rows, drawn, kept, twin_ids(rom, every - drawn - set(kept)))
    bad += missed_states(bank_states(rom, gfx), kept_cells())
    bad += coexist(rom, gfx)
    print("\n".join(bad) or f"graphics: {len(every)} survey ids covered, no missed state, every bank imports")
    rc |= bool(bad)
    rc |= run(py + [str(ROOT / "tools/gfx_rects.py")])
    sys.exit(1 if rc else 0)


if __name__ == "__main__":
    main()
