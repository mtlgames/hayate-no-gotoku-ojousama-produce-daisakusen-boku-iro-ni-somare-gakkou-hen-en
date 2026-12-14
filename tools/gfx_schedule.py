"""tools/gfx.py (+ gfx_plate's "clean:" base) with the status screens' palettes.

    python -X utf8 tools/gfx_schedule.py draw|check schedule

The build's own `gfx.apply` needs these entries in gfx.PALETTES (shared code) before it can import the group.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import gfx_plate  # noqa: E402,F401

PALETTES = {
    1350: "Bg/status_bg.NCLR", 1352: "Bg/status_bg.NCLR",
    1355: "Bg/status_obj.NCLR", 1356: "Bg/status_obj.NCLR",
}
gfx.PALETTES.update(PALETTES)

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
