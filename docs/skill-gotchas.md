# Skill gotchas

- references/graphics.md §Parallel redraws — Under an unattended harness, background graphics agents die when the controller's turn ends: four dispatch rounds saved nothing. Keep the turn alive (poll in the foreground for a per-agent report file the agent writes last) until each one reports. Agents that go silent for 20+ min with no file writes are stuck: stop them and re-dispatch a narrow follow-up from what they saved.
- references/graphics.md §Edit and re-import — BG screens of one bank import together, so groups that each pass their own check can still exhaust the bank's free tiles in the build (1163): check per bank across all drawn screens, not per image.

- references/emulator-qa.md — DeSmuME QA Lua dword reads missed an unaligned HuneX command at script +13E. Match signatures byte by byte and reserve readdword for aligned fields.
- references/emulator-qa.md — In parallel QA boots a DeSmuME process occasionally stalled before its first log line. An isolated cold retry worked. Validate the old state and log before using scene_states.py --resume, which checks only the state timestamp against the ROM.

- references/platform-nds.md — In the installed ndspy, call ndspy.color.prepareLUTs() and pass packed palette integers to renderTextureDataAsImage. Texture.renderAsImage with ColorTuple entries failed on TEXELED.
- references/graphics.md — YHQJ credits share tile banks across NSCR files with different stems. Pair by occupied tile ranges and verify in-game before editing.
- references/pipeline.md — tbl.py treats braces around a Japanese word as a control. Encode literal delimiters or style markers as named controls in the table and round-trip them.
- references/platform-nds.md — Changing the main arena low shifts heap-relative DeSmuME scene flags with it. Read the literal in Lua and apply the delta only to heap addresses.
- references/pipeline.md — The ADV cursor reserves two cells for a Shift-JIS alias of a five-pixel letter. A CMAP alias alone does not make the string advance by one cell.
- references/emulator-qa.md — Concurrent yukiji_play, item_buy, music_play and penguin_play runs sometimes stalled after SCENE_OK but before their state writes. Stopping just the stuck local PID let the single-worker retry finish. Require the final log and shot.
- references/emulator-qa.md — The room menu and character can compete for a touch. Use repeated taps and sample for actual caption ink. A successful smoke and the right room state alone can still give a blank caption.
- references/emulator-qa.md — scene_states --resume compares timestamps too. Rewriting an identical ROM forced a new 273-scene run even with matching proof hashes.
- references/translation.md — A fix applied to a line that copies another one (`same` key, translated once) is silently reverted by the next sync. After review/polish applies, run `tools/fix_drift.py work/qa/story/*.fix.tsv` and `script_tool.py sync --check`; unlink a context-specific duplicate (drop `same`) or fix the source line.
- references/emulator-qa.md §Stress saves — YHQJ contest substitutions are pair-aligned: inserting one ASCII space between `%d` and `&0` makes `&0` draw literally; two spaces preserve expansion. Exercise the live probe after every spacing change.
- references/emulator-qa.md §Visual QA — On book-style NDS screenshots, crop the raw left 112 px of the lower screen (`0,192,112,192`) before rotating 270° to isolate the ADV box. Cropping by the unrotated text's visual top/bottom cuts off most of each line.
- references/emulator-qa.md §Long runs — When rebuilding per-scene sheets in parallel, never clean with a broad `scene*.png` glob: `rent` erased `rental`, and `credits` erased `credits_full`. Delete only the base, numeric page and dialogue-page patterns.
- references/emulator-qa.md §Visual QA — Audience/stress screens can be nondeterministic even on a cold boot. Cache their sheets by ROM+hook inputs; rerunning every short check during the release gate otherwise changes pixels and invalidates valid verdicts.
- references/emulator-qa.md §Hooks — On DeSmuME, read unaligned IKA branch operands bytewise. The aligned dword reader missed the random-topic opcode at script+122. Use the Lua driver’s OUT directory for custom VRAM dumps.
- references/emulator-qa.md §Screen tour — Jumping straight into the YHQJ command screen omits the rival and breaks the controls in both ROMs. Selecting an opponent in mode 27 before entering 29 restores both.
- references/graphics.md §Edit and re-import — Shop bank 1323 wrapped past its original 16 KiB OBJ allocation, overwriting prices and the cursor. The purchase dialog also replaces its mapped prompt with a strip from raw 1319 at runtime.
- references/graphics.md §Edit and re-import — The 512-pixel-wide ending NSCR stores consecutive tile rows in two halves. Redrawing THE END across the wrong row boundaries duplicated vertical strokes.
