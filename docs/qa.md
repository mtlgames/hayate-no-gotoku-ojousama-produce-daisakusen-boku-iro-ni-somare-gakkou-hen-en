# Emulator QA

Run the whole phase with `python -X utf8 tools/phase8_check.py`. The individual tools are resumable except the short stress/boot/name checks.

## Evidence layout

- `work/qa/tour/sheets/`: English review sheets. `work/qa/tour_jp/sheets/`: the same scenes on the pinned original.
- `work/qa/tour/_run/` and `tour_jp/_run/` contain raw frames and scene-flag logs. Sheets are rotated 270° and zoomed 2×. ADV dialogue uses the raw `0,192,112,192` crop before rotation. The change threshold is 2% for full screens and 0.1% for dialogue crops so that a short sentence finishing in place is visible on the sheet.
- `work/qa/cover/` holds the current viewer strings and their stable-ID logs. The count includes extra boxes and can change after reflow. The census taps during typeout and waits for both the VM wait instruction and the renderer to settle. Archived `work/qa/cover_old_*` directories are outside the scan.
- `work/qa/manifest.tsv` and `work/qa/verdicts/`: the visual gate. `docs/graphics_flow.tsv` maps all 55 graphics-survey rows to cold-boot scene sheets, including rows kept as art.
- `work/qa/choice_inkbox.tsv` compares the three English options against the original's left alignment. `work/qa/menu_inkbox.tsv` measures 22 centred labels including all ten venue cards at 2× with a two-native-pixel tolerance.
- The empty data selection, storage, send and list screens have populated companions in `stress_*.png`. The hook at 020E0008 seeds the signature in each local RAM slot only after the game checks it. Slot records start at [0214049C]+C44 and are C4 bytes apart. The gallery detail view is `artwork.png`.
- ADV events 28–32 in seven routes randomly select from four topics. For a paired screenshot, the hook points all four comparisons at one of that build's own labels. The chosen topic is the episode number modulo four. Both runs log `TALK_TOPIC`. The hook is disabled outside these tour runs.
- Widest-string shots apply test values to menu printf formats and wrap long menu lines to the ADV window. For the actual menu widths see `docs/boxes.tsv` and the scene sheets. `--menu-preview` cannot be combined with `--coverage`.

Useful focused commands:

```powershell
python -X utf8 tools/tour.py appeal results move_0
python -X utf8 tools/tour.py --sheets-only       # re-crop existing raw frames, no emulator
python -X utf8 tools/coverage.py --jobs 4
python -X utf8 tools/stress.py
python -X utf8 tools/name_check.py
python -X utf8 tools/widest.py
python -X utf8 tools/choice_check.py
```

For a review round, initialize the manifest, create chunks, then call the installed skill's `vqa.py` with agent `codex`, `docs/visual-qa-brief.md`, `glossary.md`, and `--jp work/qa/tour_jp/sheets`. Use batches of eight, at most three reviewer processes, and two passes on the release candidate. Later `fixed` verdicts belong in a newer TSV under `work/qa/verdicts/`.

## What the green gate does not prove

The string viewer draws every string in a real ADV box, but it cannot reproduce each original call site's variables, list clipping or choice layout. The scene tour starts each script and covers its opening frames, not every branch or every later event CG. Full-list states, widest strings, the real twelve-W name flow, contest substitutions and the continuous credits tour supplement it. Phase 9's chapter playtests remain necessary for long routes and branch-specific text.

Network scenes are local waiting/error/config screens only: no second console performed a real exchange. Password-procedural unlocks, hardware rendering differences and player-created names beyond the tested twelve-W/one-W cases are outside the automated gate. Kept art is reviewed on screen, not silently waived.
