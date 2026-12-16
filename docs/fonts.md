# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| LC_H.NFTR, LC_V.NFTR, LC_VR.NFTR | User's YHQJ dump, NitroFS 1936–1938 | Retail game | No font files distributed | Script and UI | Three CMAP aliases; Latin glyphs 20–7E and their CWDH entries replaced from `fonts/latin9.txt` (`tools/vwf.py`). Kana, kanji and full-width glyphs come from the user's dump. |
| fonts/latin9.txt | Drawn for this project (2026-12-15) | Repository licence | Yes; written into the NFTR glyph data | Proportional English dialog and UI text (9 px cell, caps 7, x-height 5, descenders 2) | Original drawing |
| fonts/MochiyPopOne-Regular.ttf | Google Fonts, github.com/google/fonts ofl/mochiypopone | SIL OFL 1.1 (fonts/OFL-mochiypopone.txt) | Yes; rendered into tiles, TTF not shipped | Rounded menu and button lettering | None |
| fonts/PressStart2P-Regular.ttf | Google Fonts, github.com/google/fonts ofl/pressstart2p | SIL OFL 1.1 (fonts/OFL-pressstart2p.txt) | Yes; rendered into tiles, TTF not shipped | Tiny pixel labels | None |
| fonts/Silkscreen-Regular.ttf, Silkscreen-Bold.ttf | Google Fonts, github.com/google/fonts ofl/silkscreen | SIL OFL 1.1 (fonts/OFL-silkscreen.txt) | Yes; rendered into tiles, TTF not shipped | Tiny pixel labels | None |
