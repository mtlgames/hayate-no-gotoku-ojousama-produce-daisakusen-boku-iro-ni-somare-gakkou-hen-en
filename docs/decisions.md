# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

Source for D1-D7: the owner's standing answers in the harness prompt (one-shot unattended run, 2026-12-14).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-14 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics (hyphenated: Hayate-kun); Western order (given name first). Owner's standing answer. |
| D2 | 2026-12-14 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist (e.g. the licensed manga/anime: Hayate Ayasaki, Nagi Sanzenin, Maria), else an earlier fan patch, else Hepburn without macrons. Owner's standing answer. |
| D3 | 2026-12-14 | Credits | stay Japanese, translate | English. Owner's standing answer. |
| D4 | 2026-12-14 | Abbreviations | engine work first (default), abbreviate | Engine work first (wider boxes, VWF, marquee); abbreviate only as a flagged last resort. Skill default. |
| D5 | 2026-12-14 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version. Owner's standing answer. |
| D6 | 2026-12-14 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through every checkpoint and report at the end. Owner's standing answer. |
| D7 | 2026-12-14 | Existing saves / savestates; review agent | user saves, none; review agent | No saves provided: build the debug tool as usual. Review agent for independent reviews: codex (harness setting, wins over this file). |
| D8 | 2026-12-15 | In-world occult props drawn as textures (ofuda talisman 1960, spinning ring of formal numerals 1969) | translate, keep as art | Keep as art (agent default under D6, not yet confirmed by the owner): seal script and a numeral ring read as magic, like the kept logo (D5); every other legible effect text is redrawn (ゴゴゴ -> RUMBLE, 酒 -> SAKE). Owner may overturn. |
| D9 | 2026-12-15 | Player-name kana/katakana keyboard glyphs | replace with English letters, keep the input syllabaries | Keep the kana/katakana keys as input symbols and translate the surrounding headings and controls (agent default under D6). Replacing the keys with English would misrepresent the characters the game accepts; the Latin keyboard remains available for English names. |
