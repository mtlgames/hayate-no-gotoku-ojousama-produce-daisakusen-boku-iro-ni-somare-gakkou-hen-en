"""gfx.py for the tutorial group: the cards adv_tut0..6_s (NCGR 227..239) share adv_tut_s.NCLR.
Usage: python -X utf8 tools/gfx_tutorial.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

for _n in range(227, 240, 2):
    gfx.PALETTES[_n] = "Bg/adv_tut_s.NCLR"

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
