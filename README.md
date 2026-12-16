# Hayate no Gotoku! Ojousama Produce Daisakusen - Boku Iro ni Somare! Gakkou Hen English translation

Unofficial English fan translation of **Hayate no Gotoku! Ojousama Produce Daisakusen - Boku Iro ni Somare! Gakkou Hen** (Nintendo DS, Konami, 2008): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story | Translated |
| Menus, items, skills, system messages | Translated |
| Title screen, menus and other graphics with text | Translated; the game's series logo stays Japanese (no official English logo) |
| Name entry | Latin keyboard added; the kana/katakana keys stay as input symbols |
| Songs, voiced lines | Left in Japanese |
| Credits roll | Translated; staff name romanisations are unverified guesses |

Known issues: none known in the tested flows; see [Issues](../../issues). Two decorative in-world props (an ofuda talisman and a ring of numerals) stay as art.

## Apply the patch (v{VERSION})

You need your own dump of the Japanese game, `Hayate no Gotoku! Ojousama Produce Daisakusen - Boku Iro ni Somare! Gakkou Hen` (Nintendo DS, game code YHQJ):

- Original ROM: {BASE}
- Patched ROM: {PATCHED}

Apply the `.xdelta` file with an xdelta3 front end (for example Delta Patcher or xdelta UI) to the Japanese ROM, then play the result in an emulator or on hardware. The game is played with the DS held sideways (book style) and is touch-driven: tap the title screen to start.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/hayate-no-gotoku-ojousama-produce-daisakusen-boku-iro-ni-somare-gakkou-hen-en
cd hayate-no-gotoku-ojousama-produce-daisakusen-boku-iro-ni-somare-gakkou-hen-en
git config core.hooksPath tools/hooks
# copy your dump to: rom/hayate.nds  (game code YHQJ)
#   (67108864 bytes, SHA-1 e064c4d998f4096727a21a5ce2fa59ec65670523; the build refuses any other dump, see rom.sha1)
pip install ndspy pytest
python -X utf8 build.py                                # -> build/hayate_en.nds
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Konami's and is included only so
the translation can be checked against it. Hayate no Gotoku! is (c) Kenjiro Hata / Shogakukan, the game (c) Konami Digital Entertainment; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
