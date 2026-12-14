# Translator brief - Hayate no Gotoku! Ojousama Produce Daisakusen: Boku Iro ni Somare! Gakkou-hen (NDS, 2008)

You translate part of the Japanese script of this Hayate the Combat Butler comedy "produce" sim into English for a
fan patch. The player is a silent new butler who trains a young lady (ojousama) for Hakuo Academy's Ojousama
Contest; the tone is the anime's: fast gags, tsukkomi, warm character moments.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before
the next. Do all translation yourself; do not dispatch subagents. Do not edit anything under `tools/`, `script/`,
`glossary.md` or `docs/`.
Read files over ~4 KB in parts (Read with offset/limit, about 60 lines at a time); a whole read of a big file comes
back cut to a stub.

## Read first
1. `docs/style-reference.md` - character voices and approved example pairs. Match this voice.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table in `glossary.md` if you need more).
3. `docs/synopsis.md` - premise, heroines, routes, chapter list and plot notes so far.
4. If your batch continues an earlier one, skim the previous batch's `work/tl/<prev>.out.tsv` tail for context.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese`. form is the box group (dialogue, narration, choice, contest,
speaker, or a menu field such as item, move_info, notice); limit is cells per row (one cell = one ASCII letter).
Lines are in story order; use neighbours for context. Identical lines elsewhere are copied from your translation
automatically, so translate each line for the scene it is in.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (never a shell heredoc or script)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`, `~`. Also allowed:
♪ ★ ☆ (two cells each). Never a literal `@ { } % &`: those are game codes (write "and", "percent").

## Layout (the build wraps for you)
- **The JP `@n` breaks are Japanese layout: drop them.** Write the line as plain prose; tools/textfit.py wraps it at
  word boundaries exactly as the check measures it.
- **dialogue / narration**: a box is 3 rows of 30 cells (about 85 characters). A longer line flows into a second box
  on its own (the name plate is kept). Aim for one box; use two only when the JP really is long. More than two
  boxes fails the check. To choose where box two starts (a sentence end), put `{page}` there.
- **choice**: one row, 24 cells (the limit column). Short and clear.
- **contest** (the announcer): 3 rows of 20 cells, no second box. Substitutions are wide: `@1`-`@6` (a lady's
  name) and `%1 %2 %a %m %n` take a whole 20-cell row; `&a`..`&w`, `&0`-`&6` and `%d` take 10. Put `@n` breaks
  where you want rows to end; keep it short ("@1 aims for@n&h fans!").
- **menus** (item, dress, move, notice, ...): width = limit, rows as the check reports; `{lf}` is a forced break
  there. Item, dress and move names must fit one row.
- Dry run: `python -X utf8 tools/batches.py fit "text" --box dialogue` (or `--id ID` for that line's exact rules).

## Codes: copy every one, in a sensible place
`@j` the heroine's short name (Nagi), `@J` her full name, `@p` the player's name, `@t`/`@l`/`@T` a greeting phrase
("Good morning,"), `@1`-`@6`, `%..`, `&..` contest names and values, `{style3}...{close}` a highlighted move name.
`@jお嬢様` -> `@j-ojousama`; `@pさん` -> `@p-san`. No a/an or suffix glued right before or after a name code.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes). Otaku and anime references stay references.
- Keep the speaker audible (docs/style-reference.md). A line any speaker could have said is a mistake.
- Names and terms exactly as in the glossary. Never abbreviate to fit; if a line can't fit without losing meaning,
  keep the meaning and report `LONG: id`.
- Honorifics kept and hyphenated (Hayate-kun, Hina-chan, Katsura-sensei, Nagi-ojousama); Western name order.
- Punctuation: 「」 -> "...", 『』 -> '...', …… -> "..." ("......" only for a silent beat line), ！？ -> ?!, ～ -> ~
  only where it carries a sing-song tone.
- Silent lines like `…………。` -> `............` is wrong: write `......`.
- Lessons from wave 1: a trailing JP space needs nothing in English. Kanji names inside words (歩きながら, 温泉) are
  not names; if the check still flags one, report it as UNSURE and move on. Don't assume the player's sex ("like a
  good butler", not "like a good boy"). Name memes and parodies stay recognisable (Gundam, Haruhi, 2ch) when the
  English has an equivalent; otherwise translate the sense.
- Move names (`{style3}...{close}` and the menu): one row of 20 cells, same wording as the glossary.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
A glossary hit means the JP term is in the line: use the glossary English (or report `UNSURE` if it is a false hit).

## Consistency and notes
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.
Write `work/tl/<batch>.notes.md`: two or three lines on what happens in the batch (route, episode, events).

## Report (reply with only this)
Files written and entry count per batch; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
