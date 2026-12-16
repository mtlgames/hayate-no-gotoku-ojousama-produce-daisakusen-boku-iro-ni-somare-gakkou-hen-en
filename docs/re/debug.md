# Cold-boot debug tools

These hooks run only in DeSmuME. They leave the ROM and the build pipeline untouched. Addresses below are ARM9 bus addresses for YHQJ, in hex. Mode numbers, frame counts and NitroFS IDs are decimal.

## Reproduce a scene

Run from the repository root with the build in place. Each row of [scenes.tsv](../../tools/debug/scenes.tsv) gives the name, a RAM byte test in hex and a frame budget. Keep to the listed budget for transient screens. For example, the save completion notice closes by frame 675.

```powershell
python -X utf8 tools/debug_check.py
python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/hayate_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='training'" --frames 1300 --shots 550,740,980,1290 --sheet
```

The phase check runs the skill's `scene_states.py regen` with six workers. Each scene boots independently. It uses no input saves, savestates or playthrough. It retries missing states once with one emulator. `work/states/<name>.dst` and `.png` are the state and proof. See `work/states/_run/<name>/log.txt` for the last SCENE_OK or SCENE_FAIL. The wrapper checks the inventory and hashes the ROM, warp, state, screenshot and log alongside each row's parameters before reusing proof. An older state with no matching proof goes under `_previous`. To force a fresh complete run without caching, run the following on its own.

```powershell
python -X utf8 "$(python tools/skill.py)/scripts/scene_states.py" regen tools/debug/scenes.tsv --rom build/hayate_en.nds --warp tools/debug/warp.lua --out work/states --jobs 6
```

Use `sheet.py work/qa/warp --rotate 270 --div 1` from the skill scripts directory with the repo as working directory. On the rotated right screen the touch at local (x,y) maps to `t(255-y),x` in the emulator.

## How the warp works

- **Dispatcher.** An exec trace at 02023428 shows the main object at 02213D98. On first title entry, its +04 is 7 and +08 is zero. Set +04 and +14 there, before the switch constructs the task. Writing a mode during title idle would leave its existing child alive. The +20 child pointer becomes 0224D52C on the fresh allocation. The warp tests the active mode and this pointer before accepting any row's byte. See `tools/debug/tasks.lua` for the task trace and `python -X utf8 tools/debug_modes.py 7 11 --var EVENT=5` for a probe.
- **Scripts.** Mode 11 loads a basename from the pointer array at 0211B5FC (02093F0C). The ROM names are matched case-insensitively. The table has entries for absent files too. The inventory includes exactly the 174 adv and sys files on this edition. At child +24 = 4, set the full event number at +28. On success +24 becomes 5, +2C points to the IKA script and the live VM at [02149604] has that same base and +1C = 1. These checks distinguish scripts even when their low bytes coincide. The VM runs from the script's normal entry, including the intro commands. Branch choices and any variables inherited from earlier events still need their own coverage.
- **Menus.** For submenus the hook queues touches after the selected task is live. It seeds only volatile game data off [0214049C]. The flag word at +98 bit 19 bypasses the first campus tutorial. +744 gives clothing access, +5A8 holds move ownership and +FC the equipped slots. +C20, +C28 and +C34 feed extra menus and CG access. The room, map, schedule, confirmation, training, purchase, rental and artwork rows show different stages of their respective screens. Modes 9 and 10 are save and load respectively. `save_confirm` taps slot one in an isolated cold boot and captures the game's save-complete message. There is no save editor or edited battery-save case.
- **Contest.** Mode 70 selects a venue by week from +74 of the game data. Mode 29 owns the audience, command, performance and result tasks. At the transition to state 9, the tool selects state 6 or 17 for moves and results. Score arrays begin at task +98 and +B0. The two result rows give opposing sides 100 points, producing CLEAR and LOSE. `move_0` through `move_17` use task +E8/+EC, with the high byte indexing the appeal script table at 0211C70C. The child at +3C stores its move at +274. Use `--var MOVE_INDEX=1` to select the low byte (default 1). Verify valid indices per family before varying it. A move state proves the family was loaded. Tour its animation to see all the lettering.
- **Battle commands.** Direct entry into mode 29 left the rival blank and the command buttons fragmented in both builds. `battle` now starts at contest introduction (27), picks Maria, confirms, and lets the game run the venue card (70) and versus (28) before the audience (29). At 020BD788 it sends the audience presentation from state 2 to its own exit state 9. The final flag requires mode 29, state 4. The command screen appears by frame 2600 on both ROMs. Use 3000 frames.
- **Credits.** Mode 46 advances a 39-entry table at 020F07D8. The first page runs normally. The last two entry points set the cursor at task +100 while +F4 is 2, before the game fetches a card. `ending` reaches the last credits, `the_end` waits for おしまい. Use a continuous run of `credits` for a full review of all pages.
- **Bounds.** The proof checks screen identity and nonblank output. It cannot establish translation accuracy or visual fit. Network rows cover local screens and waiting states without a second console. An actual exchange, every unlocked item, every combination of story flags and each text-bearing animation frame remain outside this check.

## String viewer

```powershell
python -X utf8 tools/view_strings.py --list
python -X utf8 tools/view_strings.py --out work/qa/viewer-proof 2487:012E arm:101108 2487:0142 2654:3245 2666:DC21
python -X utf8 "$(python tools/skill.py)/scripts/textcover.py" work/qa/viewer-proof work/qa/viewer-proof/strings.tsv
```

Use one output folder per block. IDs always use the original offsets. The viewer pairs the 31,054 VM records by file and order, follows the 1,816 ARM9 display pointers and decodes the six banner titles. Examples include `2487:0142`, `arm:101108` and `banner:0240`. Marker IDs and stable IDs are paired in `work/markers/ids.tsv`. Additional test IDs are ascii, symbols, edge, wrap, names and greetings.

Task addresses and scene flags in these notes and scenes.tsv use the original heap base. The warp and viewer add the change in arena low read at 02009D20. For example the marker build moves the task from 0224D52C to 0225F52C. The fixed globals are unchanged.

The viewer loads adv_00_02 and inserts a bounded block of line (3C) and wait (06) commands in RAM at the first line. The block stops before COMMON_INIT. Keep blocks within 4,096 encoded bytes. The interpreter at 0204C8A8 dispatches to 0204E298 for a line. After the thread's +30 reaches the expected end of the wait command and the VM +1FA0 draw flag clears, the hook takes a shot, logs the ID and buffer address, then taps to advance. It stops on the last page. Each run writes a local `strings.tsv` because the RAM addresses repeat between blocks.

All IDs are previewed as dialogue in the same scene. The fixed speaker and variable bindings belong to that scene. Choice layout, special contest substitutions such as &v, printf formatting, menu fonts and list clipping need checks at the original call sites. The viewer's text coverage applies to the supplied block only.

For phase 8, `python -X utf8 tools/coverage.py --jobs 8` packs every catalogued ID into resumable 4,000-byte blocks and runs them through this viewer. `--coverage` suppresses the per-string PNGs and logs a stable synthetic ID instead of the shared RAM address; `build.py` writes the matching `build/strings.tsv` (33,194 rows, including split boxes but excluding the viewer's torture IDs). A change to the text engine (ARM9, overlays, the three NFTR fonts) or the viewer archives the old tree; otherwise a block is reused when its ids and string bytes are unchanged, so a graphics-only rebuild redraws nothing.

**Which file drew this pixel?** Guessing from the sheet wastes hours: the schedule, room and status screens each carry a TYPE band, and the PRODUCE panel's band is an OBJ, not the BG strip it resembles. Dump VRAM in the scene (`emu.py ROM --out DIR --script tools/debug/warp.lua --script tools/debug/vramdump.lua --var "SCENE='training'" --var SCENE_FLAG=0x0224D54C --var SCENE_VAL=0x0D --var AT=1290 --frames 1300 --smoke`), list the OAM entries covering the screen pixel (main OAM at 0x000, sub at 0x400 of `vram_oam.bin`; the top screen here is the sub engine, 1D mapping with a 64-byte boundary, so tile N starts at N*64 in `vram_obj_sub.bin`), then search the ROM files for those tile bytes. Round 9: the training "spike" was 1347 c53 rows 83-84. `tools/widest.py` separately shoots the three widest strings per measured group, and `tools/stress.py` checks live variables and ASCII. Coverage proves the real box drew every string, not that every original call site was toured; the scene sheets and flow checks own that.
