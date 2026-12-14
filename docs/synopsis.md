# Synopsis - Hayate no Gotoku! Ojousama Produce Daisakusen: Boku Iro ni Somare! Gakkou-hen (NDS, Konami 2008)

A comedy "produce" sim set in the Hayate the Combat Butler world (official English names: Viz Media).

**Premise.** The player is a new butler (silent protagonist, named by the player: `@p`). Hayate Ayasaki, the
manga's real hero, hosts the opening as the "former protagonist": he is still Nagi's butler, still 150 million yen
in debt, and congratulates you on having none. You pick a young lady (`ojousama`) to serve and train her for
Hakuo Academy's **Ojousama Contest**, one of the school's many traditional events. The winner may make a wish on
the **Legendary Tree**, which grants any wish. Between contests you pick Produce Commands (lessons, dates, outings)
that raise her stats and affection; the Legendary Tree and Hayate give hints. Costumes, Pathos and fans carry over
from the previous game (this is the second DS title).

**Heroines (one route each, 21 episodes: files 02 09 10 11 13 14 15 17 18 19 22 23 24 25 25b 26 28 29 30 31 32).**
- adv_00 **Nagi Sanzenin**: shut-in otaku heiress. Meets you at a vending machine (she can't pay without a card);
  a week later you turn up as her new butler, and Klaus will fire you unless she enters. She enters "just once" to
  show who the true ojousama is. Calls Ayumu "the Hamster".
- adv_01 **Maria**: the Sanzenin head maid, 17; she is the ojousama this time.
- adv_02 **Hinagiku Katsura**: Student Council President; strong, proud, afraid of heights.
- adv_07 **Ayumu Nishizawa**: ordinary girl, in love with Hayate; Nagi's rival "Hamster".
- adv_08 **Izumi Segawa**: cheerful airhead of the student council trio (with Miki and Risa).
- adv_09 **Yukiji Katsura**: Hinagiku's older sister, a broke, hard-drinking teacher.
- adv_10 **Hermione Ayasaki**: Hayate forced to cross-dress as a young lady. Running joke: he is a boy, everyone
  pretends otherwise, he is mortified. Wataru also enters a contest as a "lady".

Rivals who appear in contests and the rival talk (slg_test): Sakuya Aizawa (Kansai comic), Isumi Saginomiya (shrine
maiden, polite, gets lost), Wataru Tachibana (Nagi's fiancé, a boy), Saki Kijima (Wataru's maid).

**System text.** sys_07_* and sys_08_* are each heroine's reactions during produce (commands, gifts, stats);
cont_mesage is the contest announcer; slg_test holds contest-day lines per character; arm/banner are the menus.

The story pass reads one chapter file each. Chapters (globs under script/, story order):

## Opening and tutorials
scripts: *_adv_op_*.json *_sys_tut_*.json *_sys_map_*.json *_sys_sp_*.json *_sys_uranai.json

## Nagi route, episodes 02-19
scripts: *_adv_00_0*.json *_adv_00_1*.json

## Nagi route, episodes 22-32
scripts: *_adv_00_2*.json *_adv_00_3*.json

## Maria route, episodes 02-19
scripts: *_adv_01_0*.json *_adv_01_1*.json

## Maria route, episodes 22-32
scripts: *_adv_01_2*.json *_adv_01_3*.json

## Hinagiku route, episodes 02-19
scripts: *_adv_02_0*.json *_adv_02_1*.json

## Hinagiku route, episodes 22-32
scripts: *_adv_02_2*.json *_adv_02_3*.json

## Ayumu route, episodes 02-19
scripts: *_adv_07_0*.json *_adv_07_1*.json

## Ayumu route, episodes 22-32
scripts: *_adv_07_2*.json *_adv_07_3*.json

## Izumi route, episodes 02-19
scripts: *_adv_08_0*.json *_adv_08_1*.json

## Izumi route, episodes 22-32
scripts: *_adv_08_2*.json *_adv_08_3*.json

## Yukiji route, episodes 02-19
scripts: *_adv_09_0*.json *_adv_09_1*.json

## Yukiji route, episodes 22-32
scripts: *_adv_09_2*.json *_adv_09_3*.json

## Hermione route, episodes 02-19
scripts: *_adv_10_0*.json *_adv_10_1*.json

## Hermione route, episodes 22-32
scripts: *_adv_10_2*.json *_adv_10_3*.json

## Nagi produce talk
scripts: *_sys_07_00.json *_sys_08_00.json

## Maria produce talk
scripts: *_sys_07_01.json *_sys_08_01.json

## Hinagiku produce talk
scripts: *_sys_07_02.json *_sys_08_02.json

## Ayumu produce talk
scripts: *_sys_07_07.json *_sys_08_07.json

## Izumi produce talk
scripts: *_sys_07_08.json *_sys_08_08.json

## Yukiji produce talk
scripts: *_sys_07_09.json *_sys_08_09.json

## Hermione produce talk
scripts: *_sys_07_10.json *_sys_08_10.json

## Contest announcer
scripts: *_cont_mesage.json

## Contest day, every character
scripts: *_slg_test.json

## Menus and banner
scripts: arm.json banner.json

## Plot notes from translators
Translators write two or three lines per batch to `work/tl/<batch>.notes.md` (route, episode, what happens); the
controller merges them here between waves, so later batches and the story pass know what came before.
