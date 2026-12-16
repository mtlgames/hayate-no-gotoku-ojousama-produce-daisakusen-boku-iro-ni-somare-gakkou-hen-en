# Script, menu text and fonts

All numbers describing addresses, opcodes or bytes are hex. Counts and NitroFS IDs are decimal. Ranges exclude the end.

## Extraction audit

Phase 5 update. See [marker measurements](markers.md) for the 50 data rows, the ignored word at +11E9C4 and the font, substitution and relocation tests. The phase 4 inventory below describes physical coverage before display filtering. The counts still include data.

**Verified** by `python -X utf8 tools/extract.py --check` on the pinned dump. The check writes JSON in a temporary directory, reads it back, reconstructs each framed record and compares complete files including unchanged gaps. Omit `--check` to generate `work/extract/` locally (`--out` changes the destination, `--lang` defaults to `en`). Existing files are verified without rewriting. IDs use original file-relative offsets as in the viewer, banner offsets relative to the icon banner. `max` is a payload byte ceiling, not a window measurement. ARM9 `slots` are decimal ARM9 offsets, not ROM offsets.

- All 31,054 VM records including the extra STAY_DAMAGE variant round trip. The 21 files without display records produce empty lists. No other nonempty framed literal or two-kana run survived masking those records. Elsewhere in NitroFS, five-kana runs or the CP932 names Hayate, Nagi and Maria matched only graphics/model/animation data (RGCN, BMD0, BCA0).
- 1,866 physical ARM9 records. Two recon candidates overlap: +103001 inside +102FE8 matches instructions at +1AB0C and +1ABD0, and +129020 inside +12900C matches a packed word at +FD7DC. Keep both out of the pointer writer. The unaligned scan flags 13 further matches across word boundaries, listed in `menus()`. Treat these as data pending marker proof. The only uncovered two-kana run is the descending numeric sequence at +1A84A. The independent NUL-terminated SJIS scan covers the keyboard and both main pools, excluding the intervening numeric/resource tables from +11C770 to +124CA0.
- Nine ASCII targets supplement recon: five printf templates, two CHILD identifiers, an English title and `unknown`. The templates, identifiers and ten keyboard maps have `status: data`; preserve them outside translation batches. Coordinate keyboard changes with the input code and art. Six separate UTF-16LE banner fields round trip with padding.

These static scans do not prove that every pointer-like word is safe to rewrite or catch glyphs assembled at runtime. Confirm references and residual Japanese during the marker tour.

## IKA SEQ SYSTEM v3.1, HuneX 2007

**Verified** in all 197 `scrb/*.bin`, IDs 2487–2683, ROM 3A0BA00–3C47F00 including alignment gaps. Work in file offsets, never across a FAT boundary. IDs 2487–2635 are adv, 2636–2653 cont_appeal*, 2654 cont_mesage (one s), 2655 cpu_param, 2656–2658 slg and 2659–2683 sys. The 18 appeal scripts, cpu_param and slg_eff/start lack the observed display literals. Keep slg_test in scope. Its name is explicitly referenced as a path at ARM9 +1015FC.

* Bytes 00–1F are the signature. Each 10-byte (hex) header record starting at 20 is u32le file offset, ASCII FILETOPADDR, one-byte total record count. The count at 2F is 4 in 194 files, 1 in cont_mesage and cpu_param, 15 decimal in slg_test. Repeated offsets are valid. Each points at 23, then u8 payload length, then label bytes ending with a section byte. In adv_00_02, offsets 60,60,70,1360 point to TEXTUR_LABEL twice, BEGIN_SCRIPT and COMMON_INIT. In slg_test, the eleven CHAR_00 through CHAR_10 sections start at 3B0 through 29690.
* Commands start `26 op 24 argc`. Operand widths vary. At adv_00_02 +12A, `26 3E 24 01 5C 08 83 69 83 4D 00 00` gives ナギ. At +13E the 3C command holds a line with an @n break. The 5C literal has a **single-byte total size including 5C, size and two terminal zeros**. Payload is CP932, no implicit alignment. Twenty-one observed records have odd size. Never search for the next backslash or zero byte to find a boundary. Split only on decoded characters.
* `3E 24 01` gives 15,090 speaker fields, `3C 24 01` gives 15,348 lines. `9A 24 02` takes u16 option index then a literal (322 choices). Example at adv_00_22 +5F6. The 175 files with lines include repeated common sections. Preserve IDs even for duplicate text.
* cont_mesage.bin starts a table of 87 commands at 40. Each 0C target points at a label followed by u16 variant count and consecutive literals. **294 physical literals**. Zero-based group 33 STAY_DAMAGE at 18E5 declares five but has a sixth at 1A05 before the next label at 1A33. Preserve the extra and the original count. Last record ends at 3EE8 before eight zero bytes. cpu_param is numeric after its label.

**Verified label references.** Each value below is a u32le absolute offset within that script, landing on 23. Offset is from the initial 26. The evidence is the original target bytes, not a relocation test. Rebase these and the header records from an old-to-new boundary map. Preserve variable operands, labels and any alignment. A blind scan finds spurious matches in constants and variable markers (e.g. 25 2F 00 00).

| Op | argc | Pointer offset | Hits |
|---|---|---|---|
| 0A | 1 | +4 | 5,210 |
| 0C | 1 | +4 | 5,449 including the contest table |
| 0D | 4 | +10, or +13 with a five-byte %G third operand at +0E (72 cases) | 7,784 |
| 14 | 3 | +4 | 441 |
| 16 | 2 | +6 | 14 |
| 98 | 3 | +0B | 357 |

**Inline controls.** The following pairs consume two ASCII bytes with no separate argument observed. @n occurs 15,814 times at line boundaries. Preserve the one uppercase @N separately. Likely substitutions are @j, @p, @t, @l and @1 through @6 (lady, player, other name or contest fields inferred from context). Do not translate their letters. Fourteen move announcements use `{3…}` with one style digit after the opening brace and a closing brace after the name. Style meaning and runtime substitutions still need validation. `tbl/jp.tbl` uses {style3} and {close} for those delimiters to avoid the codec parsing a Japanese move as a control name. Preserve ordinary ASCII too. LF is 0A in ARM9 text, distinct from the script pair @n.

## ARM9 and banner

**Verified examples and candidate boundaries.** For the main static region add 02000000 to an ARM9 offset for a RAM address or 4000 for a ROM offset. Pointers are little-endian RAM addresses. `python -X utf8 tools/recon.py --arm` prints ARM9 offset, referring word offsets and decoded candidate for 1,859 targets. This is a lead list. It includes incidental words matching pointers (e.g. +103001 in instruction data), suffixes and spaces, and misses constructed text, offsets without a direct reference and ASCII-only formats. A preceding NUL test also loses real strings.

| ARM9 offsets | Text and reference examples |
|---|---|
| F0D1C–F1154 | Ten name-entry arrays, stride 6C, full-width kana, Latin, case/diacritic variants and symbols. Pointer table +100CA4 begins with F0D1C, F0D88, F0DF4, F10E8. Match accepted characters and save encoding to the keyboard art. |
| FF2A8–10C000 | Greetings, location help, tutorial, menus, contest and move descriptions mixed with code data. +4E738 points to +FF2A8. +7D1E0 points to the name question at +101108. |
| 10C000–11C800 | Names, costumes, inventory descriptions, selection prompts and paths. +10C020 points to +10C054, +116EA8 to +10D1B8, +F4138 to +113178, +116F10 to +1198F8. |
| 124CA0–12BD20 | Travel, save, music and voice lists, unlocks, wireless messages and errors. +FB20C points to +12512C, +FB174 to +126008. Last unlock message at +12BCE4. Audit intervening tables too. |

Strings terminate in 00, normally aligned to four bytes. Preserve printf arguments including %s, %d, %2d and %02d. At +10129C the date/time format interleaves them with Japanese. The five menu help pointers at +101B4C have xrefs at +8E680, +8E9E8 and +8F2AC. First is 02101BE8, giving ゲームを最初から followed by LF and 始めます。 on the title screen. These offsets are useful leads for the menu state machine.

**Verified banner.** ROM 16AE40–16B440 has six identical 100-byte UTF-16LE fields starting ハヤテのごとく！2 / がっこうへん. Translate all six and update banner CRC when inserting. This is outside NitroFS.

## Font evidence

**Verified** `Font/LC_H.NFTR`, LC_V and LC_VR (IDs 1936–1938) each use 9×9 1bpp glyphs in 11 bytes. CGLP flags at +3B are 00, 02 and 06 respectively. Each has the same 7,111 CP932 mappings in 74 direct or table CMAPs. `tools/recon.py --table` derives the checked-in table. ASCII 20–7E exists. A, i and W have advance 5 in CWDH. Verify actual spacing before choosing English widths. An additional raw 8×8 4bpp font at ARM9 +ED57C has a 2000-byte transfer at +2D044, pointer literal +2D070. Its UI use is unconfirmed.

Reproduce the glyph hook with the original and `emu.py` (from the skill's scripts folder) using these arguments from the repo root.

```
rom/hayate.nds --out work/qa/fonts --script tools/debug/fonts.lua --route-str "900 -;6 t128,96;300 -;5 t200,60;220 -;5 t210,246;60 -;6 t18,140;140 -" --shots 890,1200,1400,1600 --state-every 400
```

On frame 966 the hook at 02034494 recorded caller LR 0203532C from the per-glyph path (02035308), r1 sequence 8351 815B 8380 82F0 …, FINF 0224D7C8 and CGLP 0224D7E4 flags 02. That matches the full menu sentence and LC_V. The name screen also used flags 02 at frame 1290 with a different font address. Measurement caller 02034570 also hits this lookup. Use caller filtering for draw logs. Other game modes and the other fonts still need probes.

## Variable-width English (tools/vwf.py)

**Verified 2026-12-15.** Glyph storage: LC_H is upright; LC_V (flags 02) stores each glyph rotated 90° clockwise (stored[r][p] = upright[8-p][r]); LC_VR (06) counter-clockwise. CWDH is (left, width, advance). In LC_V the width byte clips the stored bitmap's columns, so it is the glyph's height counted up from the bottom row (retail `.` 2, `m` 7, `A` 9); LC_VR stores 9 everywhere. The draw path honours the left offset in all three.

NitroSystem text canvas: DrawChar 02035308 returns the CWDH advance; DrawString 02035564 (only caller 020355CC) adds it plus the canvas hspace. The measure loop 02034528 sums advance + spacing (speaker centring). The printf wrapper 02028CA0 (26 callers; TextCanvas 02140540, font word 02140544) feeds DrawString, so menus and speaker names drawn as whole strings follow CWDH advances.

The ADV typewriter loop around 0204F7C4 calls the wrapper once per character (from 0204FA24 on the rotated canvas, 0204FAB0 horizontal) and steps the pen itself: full-width advance [obj+0xFAD] (10) for SJIS pairs, ([obj+0xFAD]+1)>>1 = 5 for single bytes, at 0204FA3C and 0204FAC8. Its auto-wrap fires once the pen reaches start + 15 × [0xFAD] = 150 px; a stored break after a row of exactly 150 px does not leave a blank row (viewer, 2494:1F2A). `tools/vwf.py` replaces both 5 px steps with a call that adds the character's CWDH advance. In a measured trace on the unpatched engine, a CWDH advance of 2 for `i` still drew at 5 px steps; with the hook, the dialog is proportional.

Speaker name (0204E750, after the 24-byte clear and @p/@j expansion): x = max(0, (100 - 10 × strlen) / 2) + 20 at 0204E7FC-0204E80C. At 5 px per byte that is 70 - width: the name's right edge stays at x 70 (雪路, ナギ) until it is 50 px wide, then it starts at 20. With proportional glyphs strlen overstates the width, so names drifted left (Yukiji 9 px, Hermione 3 px). `vwf.NAME` replaces `bl strlen ; mov r1,#10 ; mul` with a call that returns r1 = 2 × the 02034528 width (font 02140544, hspace 0). Verified at adv_10_23: Hermione ink now ends at x 69, as the JP names do.
