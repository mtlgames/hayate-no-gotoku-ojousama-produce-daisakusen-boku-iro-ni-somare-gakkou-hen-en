"""gfx.py for the audience group: the venue cards 617..635 (contest_exp_bg00..09) have no NCLR of their own, so
borrow contest_exp_bg_m.NCLR for the preview (the build re-imports tile indices only, the palette does not matter
there).  Usage: python -X utf8 tools/gfx_audience.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

for _n in range(617, 637, 2):
    gfx.PALETTES[_n] = "Bg/contest_exp_bg_s.NCLR"  # card frame/text colours read right with this one

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
