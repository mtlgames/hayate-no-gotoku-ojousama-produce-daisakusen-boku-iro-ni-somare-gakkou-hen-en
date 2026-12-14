# Skill gotchas

- references/emulator-qa.md — DeSmuME QA Lua dword reads missed an unaligned HuneX command at script +13E. Match signatures byte by byte and reserve readdword for aligned fields.
- references/emulator-qa.md — In parallel QA boots a DeSmuME process occasionally stalled before its first log line. An isolated cold retry worked. Validate the old state and log before using scene_states.py --resume, which checks only the state timestamp against the ROM.

- references/platform-nds.md — In the installed ndspy, call ndspy.color.prepareLUTs() and pass packed palette integers to renderTextureDataAsImage. Texture.renderAsImage with ColorTuple entries failed on TEXELED.
- references/graphics.md — YHQJ credits share tile banks across NSCR files with different stems. Pair by occupied tile ranges and verify in-game before editing.
- references/pipeline.md — tbl.py treats braces around a Japanese word as a control. Encode literal delimiters or style markers as named controls in the table and round-trip them.
