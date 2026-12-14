"""tools/gfx_plate.py (clean:/ink: bases) with the extras (omake) palettes of gfx_shops.

    python -X utf8 tools/gfx_extras.py export|draw|check ...   (same arguments as tools/gfx.py)

The build's own `gfx.apply` needs the 1264-1271 entries in gfx.PALETTES (shared code); see the agent report.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401  (wraps gfx.draw_rows)

gfx.PALETTES.update({n: "Bg/omake_bg_s.NCLR" for n in range(1264, 1272)})

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
