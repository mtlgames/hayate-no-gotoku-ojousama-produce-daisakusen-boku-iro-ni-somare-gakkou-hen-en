# Skill gotchas

- references/platform-nds.md — In the installed ndspy, call ndspy.color.prepareLUTs() and pass packed palette integers to renderTextureDataAsImage. Texture.renderAsImage with ColorTuple entries failed on TEXELED.
- references/graphics.md — YHQJ credits share tile banks across NSCR files with different stems. Pair by occupied tile ranges and verify in-game before editing.
- references/pipeline.md — tbl.py treats braces around a Japanese word as a control. Encode literal delimiters or style markers as named controls in the table and round-trip them.
