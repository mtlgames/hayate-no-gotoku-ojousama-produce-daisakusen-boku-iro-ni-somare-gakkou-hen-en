"""Measure English choice boxes against the original with inkbox.py.

    python -X utf8 tools/choice_check.py

The original left-aligns these three choices (x38 in the zoomed interior), so
requiring centring would 'fix' original behaviour. The gate accepts centred text,
or the original's alignment within two pixels, and always rejects clipping.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from ndspy.rom import NintendoDSRom

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
EMU = Path(SCRIPTS) / "emu.py"
SHEET = Path(SCRIPTS) / "sheet.py"
INKBOX = Path(SCRIPTS) / "inkbox.py"
RECTS = ["420,96,310,50", "420,193,310,50", "420,290,310,45"]
MARGIN = re.compile(r"left\s+(\d+)\s+right\s+(\d+)\s+top\s+(\d+)\s+bottom\s+(\d+)")

# Two-times zoom. Use the centres of the individual plates, not the screen.
# Inactive buttons use dim palettes. Avoid the hand on the first title row.
CENTRED = {
    "menu": [
        ("New Game", "454,92,198,38", "20,199,150"),
        ("Load Game", "474,156,236,40", "85,109,166"),
        ("Network", "490,220,230,38", "199,101,255"),
        ("Config", "452,286,230,38", "255,134,239"),
        ("Extras", "490,350,228,40", "166,93,93"),
        ("OK", "686,458,68,36", "255,166,0"),
    ],
    "config": [("Back", "592,463,68,34", "255,165,0"), ("OK", "688,463,60,34", "255,165,0")],
    "dress_buy": [("No", "434,376,88,50", "255,255,255"), ("Yes", "628,376,88,50", "255,255,255")],
    "item_buy": [("Back", "434,376,88,50", "255,255,255"), ("OK", "628,376,88,50", "255,255,255")],
    **{scene: [("Venue title", "0,175,768,100", "255,156,0")]
       for scene in ["venue", *(f"venue_{i}" for i in range(2, 11))]},
}


def menu_margins():
    evidence = ["scene\tbutton\tleft\tright\ttop\tbottom\n"]
    for scene, buttons in CENTRED.items():
        png = ROOT / "work/qa/tour/sheets" / (scene + ".png")
        for label, rect, ink in buttons:
            proc = subprocess.run([sys.executable, "-X", "utf8", str(INKBOX), str(png), rect,
                                   "--ink", ink, "--diff", "5", "--tol", "4"],
                                  cwd=ROOT, capture_output=True, text=True, encoding="utf8")
            found = MARGIN.search(proc.stdout)
            if proc.returncode or not found or min(map(int, found.groups())) <= 0:
                raise ValueError(f"{scene} {label}: {proc.stdout} {proc.stderr}")
            evidence.append("\t".join([scene, label, *found.groups()]) + "\n")
    (ROOT / "work/qa/menu_inkbox.tsv").write_text("".join(evidence), "utf8")
    print(f"inkbox: {len(evidence)-1} centred menu and confirmation labels")


def sheet(source, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-X", "utf8", str(SHEET), str(source), "--rotate", "270",
                    "--zoom", "2", "--div", "1", "--out", str(dest)], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)


def margins(png):
    run = subprocess.run([sys.executable, "-X", "utf8", str(INKBOX), str(png), *RECTS,
                          "--ink", "0,0,0", "--diff", "60"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf8")
    print(run.stdout, end="")
    rows = [tuple(map(int, match.groups())) for match in MARGIN.finditer(run.stdout)]
    if len(rows) != len(RECTS) or run.returncode == 2:
        raise ValueError(f"inkbox could not measure {png}: exit {run.returncode}")
    return run.returncode, rows


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    menu_margins()
    inputs = [ROOT / "build/hayate_en.nds", ROOT / "rom/hayate.nds", ROOT / "tools/measure.py",
              ROOT / "tools/debug/measure.lua", ROOT / "tools/debug/warp.lua", ROOT / "tools/choice_check.py"]
    key = "".join(digest(path) for path in inputs)
    stamp = ROOT / "work/qa/choice_completed.json"
    if stamp.is_file() and json.loads(stamp.read_text("utf8")).get("version") == key \
            and all(path.is_file() for path in (ROOT / "work/qa/tour/sheets/choice.png",
                                                ROOT / "work/qa/tour_jp/sheets/choice.png",
                                                ROOT / "work/qa/choice_inkbox.tsv")):
        print("choice: cached inkbox measurements")
        return 0
    subprocess.run([sys.executable, "-X", "utf8", "tools/measure.py", "choice"], cwd=ROOT, check=True)
    data = NintendoDSRom.fromFile(str(ROOT / "rom/hayate.nds")).files[2497]
    start = data.index(b"&\x99$\0")
    end = data.index(b"&\x9c$\x01", start) + 9
    probe = ROOT / "work/markers/choice_jp.bin"
    probe.write_bytes(data[start:end])
    subprocess.run([sys.executable, "-X", "utf8", str(EMU), "rom/hayate.nds",
                    "--out", "work/qa/choice_jp", "--script", "tools/debug/warp.lua",
                    "--script", "tools/debug/measure.lua", "--var", "SCENE='adv_00_02'",
                    "--var", "TEST='choice'", "--var", f"PROBE='{probe.resolve().as_posix()}'",
                    "--frames", "950", "--smoke"], cwd=ROOT, check=True)
    en_png = ROOT / "work/qa/tour/sheets/choice.png"
    jp_png = ROOT / "work/qa/tour_jp/sheets/choice.png"
    sheet(ROOT / "work/markers/choice.png", en_png)
    sheet(ROOT / "work/qa/choice_jp/final.png", jp_png)
    en_rc, en = margins(en_png)
    jp_rc, jp = margins(jp_png)
    evidence = ["choice\ten_left\ten_right\ten_top\ten_bottom\tjp_left\tjp_right\tjp_top\tjp_bottom\n"]
    evidence += [f"{i}\t" + "\t".join(map(str, e + j)) + "\n" for i, (e, j) in enumerate(zip(en, jp), 1)]
    (ROOT / "work/qa/choice_inkbox.tsv").write_text("".join(evidence), "utf8")
    if en_rc == 0:
        print("choice inkbox: centred in all three boxes")
        stamp.write_text(json.dumps({"version": key}, indent=2) + "\n", "utf8")
        return 0
    if jp_rc == 0:
        print("choice inkbox: English off-centre where the original is centred", file=sys.stderr)
        return 1
    bad = []
    for i, (e, j) in enumerate(zip(en, jp), 1):
        if abs(e[0] - j[0]) > 2 or abs(e[2] - j[2]) > 2:
            bad.append(f"choice {i}: alignment changed from original")
        if min(e[1], j[1]) < 0:
            bad.append(f"choice {i}: clipped")
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 1
    print("choice inkbox: original left alignment preserved; no clipping")
    stamp.write_text(json.dumps({"version": key}, indent=2) + "\n", "utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
