# Translation reviewer brief - Hayate no Gotoku! Ojousama Produce Daisakusen: Boku Iro ni Somare! Gakkou-hen

You review one or two batches of a JP->English fan translation of a Hayate the Combat Butler comedy produce sim.
Read-only: no edits, no git, no subagents. The check tool already enforced ids, control codes, encoding, width,
glossary spellings and line wrapping (the build wraps English itself; JP `@n` breaks are layout only and are
correctly dropped): judge translation quality. Return the report as your final message; the controller saves it.

## Inputs (in this prompt)
- The glossary (rulings at the top) and the style reference (character voices).
- The pairs file: every translated entry as `>> id | JP` / `EN` with +-2 context lines. Read ALL of it until its
  last line, `## END - N entries`; state N in your report.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means. The player is a silent butler; "you" lines address the player.
- Consistency: glossary names exactly; honorific relationships stable within a scene (Hayata-kun, Hina-chan,
  Katsura-sensei, Nagi-ojousama, @j-ojousama).
- Jokes and wordplay that lost their punch; otaku/anime references made unrecognisable; abbreviated names or terms;
  stock phrases that read awkwardly in English.
- Voice, against each speaker's style-reference row: Nagi's haughtiness, Maria's teasing politeness, Izumi's
  airheaded drawl, Sakuya's Kansai patter, Wataru's rough boy speech, Hermione/Hayate's mortified politeness must
  come through, not be normalised into neutral prose.
- Choices are one row of 24 cells and menu names 20 cells: some compression there is forced, not an error.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a character's voice flattened, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each issue on one line: `id - JP gist - problem - suggested EN`. Suggested EN must be the complete replacement line.
### Assessment
Approved | Needs fixes - one sentence why.
