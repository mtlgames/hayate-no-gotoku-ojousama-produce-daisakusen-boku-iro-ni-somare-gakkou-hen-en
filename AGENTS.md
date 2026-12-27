# Hayate no Gotoku! Ojousama Produce Daisakusen - Boku Iro ni Somare! Gakkou Hen (NDS) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<SKILL_DIR>/SKILL.md`; the skill directory is printed by `python tools/skill.py`). Read it before ROM, text or QA work.
After cloning: `git config core.hooksPath tools/hooks`.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py`        -> build/hayate_en.nds (checks the dump against `rom.sha1` first)
- Markers:  `python -X utf8 tools/marker_check.py` rebuilds the diagnostic ROM, refreshes proof shots and checks widths. See `docs/re/markers.md`.
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/hayate_en.nds --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/hayate_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='adv_00_02'" --frames 900 --sheet` (use name and frames from `tools/debug/scenes.tsv`; never ask the user to play to a scene)
- States:   `python -X utf8 tools/debug_check.py` (runs `scene_states.py regen` and the viewer; see `docs/re/debug.md`)
- Viewer:   `python -X utf8 tools/view_strings.py 2487:012E arm:101108 2487:0142` (IDs from `--list`)
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/hayate.nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own copy in `tools/desmume/` (DeSmuME QA fork qa-3, https://github.com/mtlgames/desmume/releases/download/qa-3/desmume-qa-09e6f3ec-win64.zip; gitignored; settings in `tools/emu-config/`). Also `tools/xdelta3/` (v3.1.0) and `tools/armips/` (v0.11.0). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- The game is played with the DS held sideways (book style) and is touch-driven: the title screen needs a tap (`t128,96`), not Start. Run `emu.py` on its own (never piped to tail/head), and read its exit code.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
