"""gfx.py for the minigames group: game0..game5 art use the NCLR named gameN.NCLR (the stem rule fails),
plus the plate/inpaint extras of gfx_plate.
Usage: python -X utf8 tools/gfx_minigames.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401

for _n, _p in {976: "game0", 978: "game0", 980: "game1", 984: "game1", 986: "game1", 987: "game1",
               989: "game2", 995: "game2", 997: "game2", 998: "game2", 1004: "game3", 1006: "game3",
               1011: "game4", 1013: "game4", 1015: "game5", 1019: "game5", 1021: "game5"}.items():
    gfx.PALETTES[_n] = f"Bg/{_p}.NCLR"

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
