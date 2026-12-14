# Story reviewer brief - Hayate no Gotoku! Ojousama Produce Daisakusen - Boku Iro ni Somare! Gakkou Hen

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (all in the prompt)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it before
  judging, until you reach its last line, `## END - N entries`.
- `docs/synopsis.md` (plot, who is who), `docs/style-reference.md` (voice per character),
  `glossary.md` (rulings at the top: honorifics kept hyphenated, Western name order, Viz names).

About this game: a comedy dating/produce sim. The player is a butler producing one heroine for the Ojousama Contest.
Produce-talk chapters are branching: the same topic has several reply sets (one per choice and affection tier), so
repeated setups with different payoffs are normal, not continuity breaks. Some lines are tagged with the wrong
speaker in the game data (translators noted polite "Nagi-ojousama" lines in Hinagiku's and Yukiji's files); flag
them only if the English makes them worse.
Box limits: dialogue 30 characters x 3 rows, choices 24 characters x 1 row; suggestions must stay about as long as
the current English.

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent.
- Voice: each character sounds like the same person all chapter and matches their style-reference row: speech quirks,
  register, how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, embarrassment and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- A choice and the replies that quote it use the same words.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, wrong speaker, reversed meaning)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each on one line: `id - JP gist - problem - suggested EN` (the suggestion is the full replacement English for that id,
plain text, no quotes or backticks; keep the game's codes such as @n, @j, %1, &a exactly).
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
