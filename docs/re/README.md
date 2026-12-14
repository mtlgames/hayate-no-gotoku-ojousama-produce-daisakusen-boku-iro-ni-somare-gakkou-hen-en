# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [Layout](layout.md) | Prior work, header, NitroFS, compression, space | Verified dump map. See marker notes for expansion tests |
| [Markers](markers.md) | Relocation, font, measured layouts and phase 5 check | Cold boot and glyph evidence |
| [Text](text.md) | HuneX VM, script and ARM9 ranges, controls, font hook, banner | Verified literal forms and label targets, some token semantics inferred |
| [Graphics](graphics.md) | Background, sprite and model lettering, title and name-entry proof | Static inventory with provisional source assignments |
| [Debug](debug.md) | Dispatcher, script selection, submenus, contest variants and viewer | DeSmuME QA fork, state and shot per scene |

Run `python -X utf8 tools/recon.py` from the root. The check reads the original dump and validates evidence. It does not rebuild the script, test relocation or prove a screen reachable. Regenerate the art with `python -X utf8 tools/survey.py` (ndspy, numpy, Pillow). Keep the contact sheets and states under ignored `work/`.
