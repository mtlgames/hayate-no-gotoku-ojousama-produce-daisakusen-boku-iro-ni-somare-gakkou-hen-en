"""tools/gfx.py with the palettes the stem rule misses for the rental shop, item shop, extras and save groups.

    python -X utf8 tools/gfx_shops.py export|draw|check ...   (same arguments as tools/gfx.py)

The build's own `gfx.apply` renders BG screens to compare them, so these entries must also live in
gfx.PALETTES (shared code) before the build can import the shops/extras groups; see the agent report.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

PALETTES = {
    1275: "Bg/rentalshop_bg.NCLR", 1277: "Bg/rentalshop_bg.NCLR",
    1280: "Bg/rentalshop_obj_ma.NCLR", 1281: "Bg/rentalshop_obj_mb.NCLR", 1282: "Bg/rentalshop_obj_mc.NCLR",
    1283: "Bg/rentalshop_obj_md.NCLR", 1284: "Bg/rentalshop_obj_me.NCLR", 1285: "Bg/rentalshop_obj_mf.NCLR",
    1286: "Bg/rentalshop_obj_ma.NCLR",   # menu sheet: colours checked against the logos' shared plate tiles
    # extras (omake): the NCGR stems have no NCLR of their own
    1264: "Bg/omake_bg_s.NCLR", 1265: "Bg/omake_bg_s.NCLR", 1266: "Bg/omake_bg_s.NCLR", 1267: "Bg/omake_bg_s.NCLR",
    1268: "Bg/omake_bg_s.NCLR", 1269: "Bg/omake_bg_s.NCLR", 1270: "Bg/omake_bg_s.NCLR", 1271: "Bg/omake_bg_s.NCLR",
}
gfx.PALETTES.update(PALETTES)

if __name__ == "__main__":
    sys.exit(gfx.main(sys.argv[1:]))
