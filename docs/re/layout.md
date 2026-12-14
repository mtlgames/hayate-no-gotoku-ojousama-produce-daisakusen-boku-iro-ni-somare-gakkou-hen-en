# YHQJ layout and prior work

## Sources checked on 2026-12-14

[Nintendo's listing for the two editions](https://www.nintendo.co.jp/ds/software/yhbj/index.html) distinguishes the school and mansion rosters and describes wireless play, dressing, character interaction and contests. It is a shared listing. Use the school dump and its file IDs here even where both casts appear in the data.

Searches for Gakkou Hen, YHQJ, the Japanese title, Chinese patch terms, and “IKA SEQ SYSTEM” turned up no usable pre-existing patch, source or format tool for this edition. The [Hayate DS translation thread](https://gbatemp.net/threads/hayate-no-gotoku-ds-translation-help.191195/) starts with the earlier Romeo game. The [Vitamin X discussion](https://gbatemp.net/threads/vitamin-x-evolution-help-wanted.453635/) is a lead for related script work only. No offsets or binaries from other games were used. The absence of a search result does not rule out an earlier translation.

## Verified map

Read from the SHA-1 checked original with ndspy and little-endian header words. All offsets here are hexadecimal ROM bytes with exclusive ends. Header title HAYATE2GAKKO, YHQJ, maker A4, revision 0, capacity byte 09, 64 MiB. Stored logo/header CRC16 fields CF56 and 807E. `tools/recon.py` checks against `rom.sha1`.

| Region | Range | Details |
|---|---|---|
| ARM9 | 004000–133AF8 | Load 02000000, entry 02000800. Post-data starts 21 06 C0 DE, module params at +B9C. |
| ARM7 | 133C00–15A9D8 | Load and entry 02380000. |
| FNT | 15AA00–165730 | 2,687 named files. Physical order differs from file ID order. |
| FAT | 165800–16ABF8 | Entry i at 165800 + 8i, two absolute u32 ROM offsets, start and exclusive end. |
| Banner | 16AC00–16B440 | Icon, palette and six UTF-16LE titles. |
| NitroFS payload | 16B600–3C47F00 | Begins with Sound, ends with scrb. Header word at 80 agrees with maximum FAT end. |
| Cart padding | 3C47F00–4000000 | 3B8100 bytes of FF. Expansion candidate only. |

**Compression verified for translation inputs.** No ARM9 or ARM7 overlay tables. ARM9 codeCompression decompression is identity, compressed static end at module +14 is zero. No top-level NARC or LZ wrapper. All 197 scrb files begin with the same clear HuneX header. Native headers and decoded data verify the three RTFN fonts, 602 RGCN, 447 RCSN, 297 RLCN, 194 RECN, 194 RNAN and 251 BMD0 files. Model textures can use DS hardware compression (TEXELED inside TEX0). Preserve untouched containers and texture formats. Motion contains 251 BCA0 and 248 FAD files. Leave the three Sound files opaque, including the split header and voice data. No general decompressor needed for dialogue or UI.

**Space plan, untested.** Grow files through the FAT and update the used-size word and header CRC through the existing build machinery. Budget the FF tail only after accounting for file alignment. Check for direct ROM references and tour a test build before using padding. No internal fill run has been cleared for writes. Never allocate in the zero run in ARM9 startup code. The autoload table at RAM 0212FAE0–0212FAF8 describes ITCM and another destination. Initialized data for it starts at 0212BE00. Main BSS is 0212BE00–0214F420, so appending code to the end of ARM9 will not reserve RAM. Confirm heap limits and script load buffers before enlarging in-memory data.
