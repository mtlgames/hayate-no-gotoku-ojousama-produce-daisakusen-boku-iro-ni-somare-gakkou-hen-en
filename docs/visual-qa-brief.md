# Visual-QA reviewer brief - Hayate no Gotoku! Ojousama Produce Daisakusen: Gakkou Hen

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- The original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, mark `issue` "unreadable at sheet scale"
  rather than guessing. The game is book-style: sheets are already rotated 270 degrees. Where text is small, zoom
  with `sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <your own scratch>/crop.png` and read that.
- When something looks wrong, compare the same id from `tour_jp`. Anything identical in the original is the game's
  own behaviour, not a translation defect.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble. A few pixels of misalignment do not show
  at sheet scale. Use `inkbox.py` when a choice or centred label looks offset.

## Judge
An `issue` is any of:
- Japanese still visible, except the explicit standing non-bugs below;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- a word split mid-line, a page ending mid-sentence, or a one-word last line introduced by English wrapping;
- an empty box where text belongs;
- a cursor or icon covering a letter, two choices under one cursor, a first row left blank, text left over from the
  previous entry/screen, or a credits/list line cut at a page edge;
- Japanese pixels left beside English;
- a list with detail views whose sheet never opens an entry (`issue`: "detail view not toured");
- a name or term that differs from `glossary.md`.

A repeated defect is an `issue` on every sheet where it appears. "Systematic", "minor" and "nit" are not reasons
for `ok`.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink, and identical original behaviour;
- the original Japanese game logo and its edition lettering (D5: no official English logo); Latin copyright lines;
- the kana/katakana keyboards used to type player names. The keyboards themselves are input symbols.
- decorative or illegible 2–7 px environmental strokes explicitly kept in `gfx/kept.tsv`, costume emblems, and the
  occult talisman/numeral-ring art kept by D8;
- existing Latin lettering such as MESSAGE, ERROR, PRODUCE, SCHEDULE, NO DATA, TOUCH START, GO!, TIME UP!, WATARIX,
  STADIUM, GAME CENTER, NOTE BOOKS, and the O / MA / KE character-art bubbles;
- given names only on character name tags (family names do not fit), and network waiting/error states that require
  a second physical console.
- the status panel TYPE labels (ADV, battle, schedule: Tsundere, Lively, Lovely, Cool, Moe, Mystic), each in its
  type's ink colour with a white outline on the white strip, overlapping the top of the coloured band as the
  original katakana/kanji do (D15). Report a flat cut, stub, spike or gap in the band, or merged letters; the label
  need not sit wholly inside the band.

Cross-checks for individual sheets

- The detail shot for gallery is artwork. The ordinary data_list, data_send, data_select and storage shots test
  empty states. Their populated counterparts have the same name with a stress_ prefix. Judge both states.
- The widest_ sheets preview the ink of the widest strings in the ADV viewer. ARM menu entries there are reflowed
  for that window and the password tests substitute 20 W characters. Judge actual menu layout on the menu sheets.
- The two games can randomly choose different audience arrangements. In the 35 ADV topic scenes the tour pins
  the same topic in both languages. Report a mismatch that persists on those paired scenes.

## Verdicts
Write one line per id in the chunk: `id<TAB>ok|issue<TAB>what and where`. For an issue, identify the tile, text and
defect precisely. Then return a short summary with counts and one line per issue.
