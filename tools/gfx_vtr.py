"""gfx.py for the vtr group: every vtr_NNN.NCGR (1374..1437) shares Bg/eff_vtr.NCLR.
Usage: python -X utf8 tools/gfx_vtr.py export|draw|check ... (same arguments as tools/gfx.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

for _n in range(1374, 1438):
    gfx.PALETTES[_n] = "Bg/eff_vtr.NCLR"

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
