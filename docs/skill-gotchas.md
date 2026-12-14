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
