"""tools/gfx.py with the palettes the stem rule misses (boot, names, charsel, adventure, tutorial groups).

    python -X utf8 tools/gfx_boot.py draw|check GROUP

The build's own `gfx.apply` renders BG screens to compare them, so these entries must also live in
gfx.PALETTES (shared code) before the build can import the groups below; see the agent report.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

PALETTES = {
    1096: "Bg/adv_obj.NCLR",         # censor sign (BG): colours guessed from the matching OBJ sign 217
    1372: "Bg/today_obj.NCLR",
    1125: "Bg/name_bg_s.NCLR", 1127: "Bg/name_bg_s.NCLR", 1129: "Bg/name_bg_s.NCLR", 1131: "Bg/name_bg_s.NCLR",
    578: "Bg/config_obj.NCLR",
    202: "Bg/adv_bg_s.NCLR", 217: "Bg/adv_obj.NCLR", 224: "Bg/adv_obj.NCLR",
    227: "Bg/adv_tut_s.NCLR", 229: "Bg/adv_tut_s.NCLR", 231: "Bg/adv_tut_s.NCLR", 233: "Bg/adv_tut_s.NCLR",
    235: "Bg/adv_tut_s.NCLR", 237: "Bg/adv_tut_s.NCLR", 239: "Bg/adv_tut_s.NCLR",
}
gfx.PALETTES.update(PALETTES)

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
