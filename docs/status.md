# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon (phase 0 setup passed 2026-12-14). Last build: identity build of the original (build.py has no edits yet; output is byte-identical to rom/hayate.nds).
- **Done:** Phase 0. DeSmuME QA fork qa-3 in `tools/desmume/`, xdelta3 3.1.0, armips 0.11.0; `emu.py --selfcheck` passes on the original with `--mash-key t128,96` (touch-only title; the DS is held sideways, book style). `build.py` (check_rom + ndspy unpack + `ndsrom.save`), `tools/check.py` (pytest tests/ + `batches.py lint` once `script/` exists), pre-commit hook, `tools/routes/boot.txt` (boot, tap, main menu). doctor.py passes; the in-session guard canary is blocked. Phase 0's check is `tools/setup_check.py` (build + doctor --guard --smoke), since the harness runs checks through cmd.exe, which leaves `$(python tools/skill.py)` unexpanded: later phases' checks must not use `$(...)` or `$SKILL` either (wrap them in a repo script). Rulings D1-D7 recorded from the owner's standing answers.
- **Next:** Phase 1 recon: header/file system (NitroFS listing, NARCs, compression), text encoding (likely Shift-JIS), pointer tables, control codes, font, graphics-text survey into `docs/re/`.
- **Open bugs:** none.
- **Waiting on the user:** GUI keyboard input in `tools/desmume/` not checked by hand (unattended run); headless input works. No-Intro hash not cross-checked offline (SHA-1 e064c4d998f4096727a21a5ce2fa59ec65670523, game code YHQJ).
