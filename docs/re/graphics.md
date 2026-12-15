# Japanese graphics survey

## Scope and evidence

IDs below are decimal NitroFS file IDs in YHQJ. Ranges include all IDs between their endpoints. **BG** means a background tile bank or bitmap, **OBJ** a sprite bank, **TEX** a model texture. Each row covers all states, alternate screens and duplicate cells of the described elements, including disabled, selected and animation frames. D3 and D5 apply to credits, logos and incidental lettering. Check the logo exception before redraw. Existing English alone is outside this inventory.

**Verified on the original in DeSmuME.** Rotate screenshots 90° counterclockwise to read. Under `work/qa/recon/`, `s000900.dst` is the title before input, `s001500.dst` the menu after the tap (also `work/states/menu.dst`). Recreate with `emu.py rom/hayate.nds --out work/qa/recon --route tools/routes/boot.txt --shots 300,600,890,1100,1500 --state-every 300 --state-out work/states/menu.dst`. The route in [text.md](text.md) reaches name entry at `work/qa/fonts/s001600.dst`. The menu help and Klaus's name question are ARM9 strings. The title, buttons, name heading and keyboard are art. Use raw screen coordinates for taps.

**Static evidence.** `tiles.py sweep rom/hayate.nds --fmt gba4,gba8 --out work/sweep` yielded 3,858 sheets and 238 flat FF skips. The first 92 sheets cover everything before NitroFS including the ARM9 bitmap font at +ED57C. For the filesystem use the decoded images instead of treating audio, scripts and models as raw tiles. `python -X utf8 tools/survey.py` walks all 602 RGCN sources, 447 screens and 250 model files with TEX0. It saves 33 sheets and an index under `work/survey/`. The initial 3,995 distinct images were independently surveyed via the skill's `review_agent.py codex` in 13 groups (`work/survey/review*.txt`). Corrected map pairings give 3,993 images. Changed backgrounds were checked separately in `work/remap/`. Raw code review is in `work/qa/arm-review.txt`. These are local recon observations, not phase 8 verdicts.

Read `index.tsv` as file ID, path, part, sheet, x, y, duplicate of. After the dot is a screen file ID for BG, zero-based cell for OBJ, texture name for TEX. Raw and rem show unplaced or leftover tiles. Follow the duplicate column back to the displayed example and change every copy. The false colours help separate adjacent indices. Orientation and palettes can differ in-game. BG uses NCGR with NSCR, OBJ uses NCGR with NCER cell and NANR animation. All 18 NCBR linear alternatives need checking with their tiled twins. OBJ linear previews may be scrambled. Texture palettes are inferred by name. Some credits and shared NSCR pairings are guesses. Do a source perturbation test before editing.

**State coverage.** Start from the [debug states](debug.md) and `tools/debug/scenes.tsv`. The rows below are static redraw leads. The phase 5 marker tour still needs to confirm layer numbers, tiny lettering and variants, including losing, final contest, endings, every credits page, unlocks, transfers, password, error screens and rental episodes. No separate game-over, chapter-transition or “to be continued” graphic was identified beyond the results, episode and ending assets below. Check these explicitly in the tour and add any misses here.

## Boot, adventure and setup

| Layer | IDs | Screen and elements |
|---|---|---|
| BG | 845 | Boot copyright and production attribution. |
| OBJ | 1357,1364,1365,1367 | Title logo, subtitle, edition badge, tap prompt and controls, New Game, Load Game, Network, Config, Extras with three states each. 1357 titile_obj_m is byte-identical to 1365. Check small legal line. |
| BG | 1096,1369 | Censor sign 見せられないよ！ and Today tiger title with subtitle. |
| OBJ | 1372 | Month, day, weekday glyphs, birthday and date stamps. |
| BG | 1108,1113,1115,1117,1119,1125,1127,1129,1131 | Name entry tab variants, kana, katakana, Latin and symbol layouts, small kana, diacritics, delete and space. Coordinate edits with ARM9 keyboard tables. |
| OBJ | 1133,1135 | Your name heading, small entry controls and navigation. |
| BG | 551,553,575 | Character select name captions and config read-skip confirmation with buttons. |
| OBJ | 560,562,578 | Profile fields, age, height, weight and units, names and trait badges, back/next, settings controls, restore defaults. chname00–10 (564–574) use Latin lettering. |
| BG | 202,203 | Adventure location strips for estate, academy, rental and dress shops, shopping street and item shop. Your Action subtitle. Include unused strips. |
| OBJ | 217,224,225 | Sign and possible tiny animated tabs and multicolour strip in dialogue. |
| BG | 227,229,231,233,235,237,239 | All seven tutorial cards, headings and miniature labels. Training commands and counters, setup and equipped/rented videos, status screens, scouting, rental genres, contest rivals and town map. |
| BG | 242,840,1028,1311 | Appeal setup and video headings, outfit and equipment categories, description, quantity, use confirmation and setup subtitle. |
| OBJ | 246,843,1313 | Setup navigation, appeal, coordinate, item buttons and six trait labels. |
| BG | 871 | Manga rumbling ゴゴゴ in multiple sizes. |

## Daily loop, shops and saves

| Layer | IDs | Screen and elements |
|---|---|---|
| BG | 1099-1101 | My Room, Adventure, name and profile fields, weekdays, calendar, fan and personality headings in all layouts. |
| OBJ | 1103,1104 | Eleven room banners including duty and attic rooms, action icons, navigation, schedule and date labels. |
| BG | 1059,1060 | Town MAP subtitle, linear and tiled versions. |
| OBJ | 1062,1063,1065,1093,1094 | Remaining actions, town destinations, academy entrance, courtyard, clock tower, classroom, auditorium, council room, campus and dialogue buttons. Include sign fragments in buildings and linear twins. |
| BG | 1275,1277,1317,1319 | Rental and item shop titles, genres, descriptions, stock and quantity fields, rent, buy and number prompts, alternate screens. 1319 also draws the quantity and confirmation prompts from raw strips at (208,112,16,144) and (192,112,16,144) over the mapped panels. |
| OBJ | 1280-1285 | All six Japanese rental video series logos with split lettering and leftover tiles. |
| OBJ | 1286,1293,1323 | Episode 1–8 and finale banners, rental stamp, shop navigation, actions, clothing, head and accessory categories and circular icons. |
| BG | 1327,1334,1339,1342,1350,1352 | Schedule confirmation, training selection and result panels, Produce, status, name, twelve stats with readings, fans, six personalities, effects and details. Check small activity icons. |
| OBJ | 1330,1332,1337,1345,1347,1355,1356 | Schedule actions, indicators, twelve stat labels in two styles, command level-up notice, banners, personality badges, duplicated character names and navigation. |
| BG | 1298,1300,1302,1305 | Save/load variants, name, date, progress, current fan count and six category fields. |
| OBJ | 1307,1309 | Date units, save/load actions, previous and next page, confirmation and navigation. |

## Contest, endings and extras

| Layer | IDs | Screen and elements |
|---|---|---|
| BG | 580,585 | Audience screens, mirrored small banner labels. |
| OBJ | 612,614,615 | Audience actions, eleven nameplates, gauge labels, tiny or parenthesized abbreviations, split congratulations subtitle. |
| BG | 617,619,621,623,625,627,629,631,633,635 | All ten venue cards with name, 説明 and full description. Include dress-up, magic, space, idol, chapel, generational, amusement park, winter and final variants. |
| BG | 637,639,641,643 | Selection instructions and confirmation with yes/no, name, fan count and six fan-type labels. Check stage emblem. |
| OBJ | 649,651-655,657 | Eleven names, six personalities, title and secondary text, round counters, normal/free modes, split names and eleven scenario-title buttons. |
| BG | 702,791,802 | Contest category fragments, results, name and record headings, VS fan count and attributes, both layouts. |
| OBJ | 729,731,785,795,797,838 | Contest commands, auto, quit and confirm, place-name components, parameter/name badges, results actions, people counter, this round and cumulative totals, VS navigation. |
| OBJ | 1374-1436 | All 63 vtr move title animations, tiny full line, each buildup cell and completed title. ID sequence is contiguous but filenames skip numbers. Match wording to script and voice list. |
| OBJ | 1437 | Shared vtr badges, normal, special V and unique tabs. |
| BG | 887,890,894,896,897,899 | Two-screen ending cards, おしまい, both edition logos, original author and serialization credits. |
| BG | 901,903,905,907,909,912,914,916,917,919,921,923,925,927,929,931,933,935,936,939,942 | Complete remaining credits banks. Cover every end_bg3 map through 961 including split cast, voice actors, roles, developers, art, production, companies, special thanks and variants. Map and tile stems frequently differ. |
| OBJ | 962,964 | Ending overlays and all sixteen action/dialogue options. |
| BG | 1242,1247,1252,1257,1261 | Extras, minigame, CG, sound, voice and BGM subtitles, now playing, track navigation, play, stop, repeat, loop and headphone guidance. |
| OBJ | 1264-1271 | Extras menu states, all six minigame titles in four states, gallery, audio, navigation and shared or leftover buttons. |
| BG | 976,980,984,989,995,1004,1011,1015,1019,1022 | Six rule cards with price, titles and controls, running and adventure logos, dojo sign, reward and result statistics with counters. |
| OBJ | 978,986,987,997,998,1006,1013,1021,1026 | Minigame and result actions, navigation and repeated cells. Compare game1 and game2 copies with and without _m. |

## Network, errors and unlocks

| Layer | IDs | Screen and elements |
|---|---|---|
| BG | 1137,1145,1148,1150,1163,1166,1169,1171,1173,1203,1206,1234 | Network subtitles, data transfer and management, list, send, selection and confirmation, stat pairs, fans and personalities, operation select and new character. Check shared panel at 1206. |
| OBJ | 1153,1155 | Text entry, delete, space, boxed glyphs, communication spots, partners, receive and transfer actions. |
| OBJ | 1177,1179 | Nameplates, select, status, manage, send, delete, new data, communication and save messages. |
| OBJ | 1219,1221,1223,1231,1240 | Manual/auto and battle commands, shared labels, versus, manage, get, password, send, password instruction and unlock overlay. |
| BG | 965,968 | Error header detail and エラーだ！ balloon. |
| OBJ | 971 | Error actions in three pairs. |

## Environment and texture details

Small marks are **candidates** until seen in the correct palette at native resolution. Do not translate decorative strokes on the strength of a false-colour preview alone.

| Layer | IDs | Screen and elements |
|---|---|---|
| BG | 254,269,272,278,281,287,290,311,314,317,323,326 | Room frames, spines, school and gate plaques, hall signs, blackboards, notices and auditorium banner. |
| BG | 335,338,341,344,347,350,353,356,359,395,423 | Promotional logo, shop fronts and counters, prices, posters, video spines, shrine, park entrance, arcade, merchandise and signs. |
| BG | 371,386,400,411,549,555,683,687,689,695,749,751,759,761,764,766,768,777,779,781 | Contest and selection crests, plaques, judging panels, venue and stage backdrops and signs across split maps. |
| BG | 433,435,438,463,465,468,488,1439,1441,1444,1471,1491,1494,1496,1499,1501,1519,1529,1539,1544,1546 | Event CGs, papers, books, handheld items, beach signs, magazine cover at 1471, stalls, headband, background notices and festival banners. |
| BG | 1047,1048,1050,1051,1053,1054,1056,1057,1071,1072,1081,1082,1084,1085 | Map backdrops with storefront lettering, door signs, classroom blackboard and book spines in both layouts. |
| TEX | 63-73 | 1Body/b_039_00 through _10, texture name literally “name”. Eleven kana name tags including the two-line Hermione tag. |
| TEX | 56,62,78,81,116,164 | Costume emblems, collar, crest, shoe label and skirt markings. |
| TEX | 1955,1958,1960,1969,1971 | Effect textures, written slip, magic circle, vertical talisman, ring of numeral kanji and 酒 flask. |
