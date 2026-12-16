# YHQJ marker ROM

## Reproduction

Run `python -X utf8 tools/marker_check.py` from the root. This checks the local extraction, runs `build.py --markers`, cold-boots the title route, regenerates the scene library via debug_check, runs extra window probes and the viewer, checks the ink and runs the skill's boxes.py. As in phase 2, matching scene evidence can be reused. Run `python -X utf8 tools/measure.py choice` for an individual extra window. The marker ROM replaces the local build. The plain build still exercises the identity path.

Keep the dump, ROM, JSON, generated manifests, states and PNGs local. [boxes.tsv](../boxes.tsv) refers to the generated proof shots. For a quick recheck on the same build use

```powershell
python -X utf8 "$(python tools/skill.py)/scripts/boxes.py" work/markers/text.tsv docs/boxes.tsv
python -X utf8 "$(python tools/skill.py)/scripts/sheet.py" work/markers/choice.png --rotate 270 --zoom 2
```

## Inputs for translation

Use original IDs in the JSON. Skip `status=data`. There are 32,876 physical display records. Each gets one three-digit base-36 marker, starting at [000]. Look it up in `work/markers/ids.tsv`. The 33,767 occurrences in `work/markers/text.tsv` include alternate layouts (suffix #2, #3, etc.). Translate a physical record once. Use `markers.group` and `markers.ALSO` and fit the smallest applicable budget. The type in the extraction alone does not identify a menu field. The byte ceiling is independent of the measured row budget.

- Keep the original 9-pixel game fonts. Latin advances by 5 pixels in the retail fonts (English builds since 2026-12-15 are proportional: [text.md](text.md#variable-width-english-toolsvwfpy); budgets stay in 5 px cells). All printable ASCII and two consecutive spaces were tested through ADV. The alias codes 81AD–81AF reuse @ and both braces in the three NFTRs. Use `insert.literal` on literal text runs only. The parser still needs original controls including @n, @N and style delimiters. Each escaped character consumes **two** cells. Other menus use LF, and the shell titles are UTF-16LE.
- Dialogue takes three 30-cell rows, 11 pixels apart. At x8 a 150-pixel line clears the touch prompt. The next letter wraps. Pre-wrap at word boundaries. The speaker is placed independently (right edge at x 70 up to 50 px wide, measured by `vwf.NAME`; see text.md) and has a 24-byte clear at 0204E774. The 14-cell test fits. The game expands @j, @J, @1, @2, @t and @l in the body, with the name, pronoun and greeting pool tests in the viewer. @p reads the player buffer. Reserve 20 cells for keyboard input. Do not add rows to choices. The original pads some choices with ideographic spaces to start a second row.
- Contest rendering at 020D30A0 is separate. It steps by two bytes at 020D3110, uses a 40-byte temporary buffer and an 80-byte output area, and advances by 10 px per pair. At 11 pairs it changes rows even without @n. Pre-wrap to **10 pairs** on at most three rows so the stored break does not skip a row. Pad odd runs with a space before a token, break or terminator. Keep inserted fields even too. The values probe draws @1, %a, then %d and &0 together. They are name, venue, round and attribute fields, including %d as a table lookup. Test live substitutions again with the finished translation.
- Rental titles and episode numbers concatenate. Store LF after the first line and reserve the last 10 cells of row two for the suffix. Leave the price column clear. The first probe without LF crossed the divider. The battle strip likewise needed 16 cells instead of the initial 28.
- Limits are tested safe English budgets. Some have extra margin. The stock one-line voice and music lists have a scroll rail. The Japanese full-width advance can be less than two complete Latin cells. Do not infer extra English space from the Japanese character count.

## Relocation and evidence

The VM writer reconstructs each length-prefixed literal in file order and adjusts the FILETOPADDR and six opcode pointer forms in original coordinates. It checks label destinations and re-parses all entries, including the extra STAY_DAMAGE literal. Script sizes round up to 16 bytes. ndspy rebuilds the FAT, with ndsrom.save fixing used size, cart padding and the header checksum.

On the marker build 13,672 VM payloads at least doubled in byte length. The script set grew from 2,293,136 to 2,747,488 bytes, the largest file being slg_test (230,480 bytes). That test file is outside the story warps. The used ROM end is 03CC8E40. ARM text extends 70,696 bytes before the last NUL and padding. Allow for four-byte alignment per string and recheck the pool when inserting English.

The ARM9 writer keeps original static addresses, ITCM and DTCM data intact. Starting at file-relative 12FAE0, a third autoload payload gets 12000 hex bytes. The moved table contains the original descriptors followed by the new one. Load address 0214F420 is the original BSS end. The arena-low literal at +9D20 moves up to 02161420. Boot and cold scene checks exercise this reservation. This does not establish a worst-case memory high-water mark.

The writer checks aligned pointers, PC-relative LDR references in code and the static table ranges. +11E9C4 is a sample in a rising numeric sequence that happens to equal the heroine string address. Only +11BDF4 is its write slot. Leave the original string pool in place. Check live references when scanning for residual Japanese. For stale phase 4 JSON, preserve local edits and re-extract arm.json in a fresh folder to refresh slots and data flags.

In addition to the 17 original data rows, skip the input pad, four reserved-name strings compared by the routine at 02091B24, the network fallback key and 27 resource labels alongside model paths in the tables at 020F2EFC and following. Their readers at 0201E140 and 0201E1E4 use the path, and the scene tour showed graphic name badges. Revisit the label classification if a draw trace ever shows one. The game graphics survey remains in scope.

The ink check matches the marker and its test line against LC_V, including the spaces between strokes. It requires a corresponding full line in each measured layout. It separately checks the printable ASCII pages and the wrap boundary. `tools/debug/measure.lua` supplies volatile slot data for the date, a category in the password prompt, the choice commands and narration from file 2497, and contest variables. No persistent save edit is needed. The six banner fields have separate readback and CRC checks. Their shared preview uses the viewer. The DS firmware launcher is outside the game's renderer.

The test proves representative layouts and scene entry points. It does not visit every line, validate every story condition, run a second console, check hardware firmware or review the graphic text. A later build must retest real English, particularly variable expansion, the longest connected passages and the Japanese art that remains visible in this diagnostic ROM.
