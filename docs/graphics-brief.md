# Graphics brief - Hayate no Gotoku! Ojousama Produce Daisakusen - Boku Iro ni Somare! Gakkou Hen (NDS)

You redraw Japanese text drawn as graphics (banners, plates, menu sheets, credits) in English for a fan patch.
Work only on the groups named in your dispatch, one at a time in the order given, each one finished before the next.
Do all the drawing yourself; do not dispatch subagents.

## Read first
1. `work/gfx/<group>.txt` - your rows: file IDs, what they show, and the survey line in `docs/re/graphics.md`
   (read that row in full; also `work/survey/index.tsv` and the survey sheets for where each element sits).
2. The pilot `gfx/title.tsv` (title menu buttons, verified in-game), and the generator `tools/gfx.py` with its
   `--help` - how this game's images are made. Copy the pilot's approach; don't invent another one.
3. `glossary.md` and `docs/fonts.md` - names and menu terms exactly as in the glossary and the translated menus
   (`script/arm.json`: search the JP to reuse the English already chosen); only fonts under `fonts/`.
4. `$SKILL/references/graphics.md` §Edit and re-import, §Lettering (`$SKILL` = output of `python tools/skill.py`).

## This game's art
- The DS is held sideways (book style): most art is stored rotated. Export, look at it rotated, and use `rot 90`
  (as the pilot) when the text reads bottom-to-top in the exported PNG; `rot 0` for upright art.
- `export NCGR --cell all` (OBJ, sprites; the cell file is found automatically) or `export NCGR --screen NSCR` (BG).
  A cell may be one state of a button: find every state (normal, dimmed, highlight) and redraw them all
  (the pilot's c5-c9 / c10-c14 / c15-c19). Label cells laid over a shared plate: `fill 0` and draw the label only.
- `base under` keeps only the tiles other cells share (the plate); if Japanese remnants survive, start from a blank
  plate cell with `base cN:row` (palette row recolour) as the pilot's c10-c14 do.
- ink/outline/outline2 are palette indices: read them from the Japanese pixels (most common colours inside the text);
  for 4bpp cells the index includes the palette row (row*16 + colour).
- The build re-imports `gfx/out/<group>/` and keeps byte-identical twins and the NCBR linear twin in step: you only
  draw. `python -X utf8 tools/gfx.py check <group>` must pass (no conflicting shared tile).
- Keep the Japanese only for: the game's own title logo, and kana keyboard layouts that the player types with
  (name entry); everything else gets English. Mark kept items in your report.

## You may write only
- `gfx/<group>.tsv` (the translations), `gfx/out/<group>/` (images), and `tools/gfx_<group>.py` if the shared generator
  can't do something. Don't edit `tools/gfx.py`, the build, `glossary.md` or another group's files; don't run the build
  or an emulator, and don't commit. If you need a change to shared code, describe it in your report.

## Style
- Per label class, the pilot's font (MochiyPopOne for rounded menu lettering; PressStart2P / Silkscreen for tiny
  pixel labels under ~9 px), size and fill. Full words: condense (`xscale`) or use the narrow font before
  abbreviating; if it still won't fit, report the shortest wording you'd accept.
- Match the original's colour, outline or glow and position; inpaint over artwork, don't clear it to a flat colour.

## Check every image, offline
- `python -X utf8 $SKILL/scripts/sheet.py EN.png --compare JP.png --zoom 3 --out <scratch>.png` and read it: every
  letter readable, nothing left of the Japanese.
- `python -X utf8 $SKILL/scripts/rectcover.py JP.png x,y,w,h.. --new EN.png` exits 0 (rects cover the Japanese, no
  pixel changed outside them).

## Report (your final message)
Per group: rows done, rows not done and why, kept-Japanese items, new terms (`JP<TAB>EN`), shared-code changes you
need.
