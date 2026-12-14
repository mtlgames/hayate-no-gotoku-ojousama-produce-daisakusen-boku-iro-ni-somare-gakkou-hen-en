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

### b001
Nagi route, late episodes (files 2488-2492). 2488: the cast is in space aboard an alien ship that a drunk Yukiji hijacked; Maria worries about getting home. 2489: sixth contest, Valentine's; Nagi flusters over giving the player chocolate, runs off to a church, and Hinagiku spooks her with Isumi's tale of a monster sleeping beneath it.
2490: after the final contest Nagi tells Yukiji she is glad she entered, having learned about friends and trust with her butler. 2491/2492: pre-match chats with each rival in space and at the church on Valentine's (Wataru fights "to protect a company"; Hermione insists he is not "on that side").

### b002
Nagi route, late episodes (files 2492-2494). 2492 ends the Valentine's-eve rival chats: Nagi calls Ayumu a "pervy Hamster" and hints she'd accept chocolate from Hayate, who protests he is a boy.
2493: pre-match chats before the final contest in a huge venue (Isumi only arrives thanks to a butler's car navigation; Nagi says she'd take Hermione as her "bride"). 2494: win/lose reactions per rival (Sakuya teases Nagi's height and chest, Yukiji mourns her "lakes of booze", Ayumu threatens "a cornered mouse bites the cat").

### b003
Nagi route (files 2494-2495). 2494 finishes the per-rival win/lose reactions (Hermione asks if Nagi is fine with him staying a girl forever), then Nagi's post-contest talks with the player: tsundere thanks, admitting she practised until her muscles ached, and an otaku "KITAAAAA ... lulz" victory meme she instantly regrets.
2495: a second set of per-rival win/lose lines (Wataru quotes Gundam, Yukiji threatens Nagi's attendance record), then pre-contest/post-win scenes where Nagi straightens the player's crooked tie and lectures that the Sanzenin name permits no defeat.

### b004
Nagi route (files 2495-2496). 2495 ends with Nagi's post-win talks with the player: she offers a "reward" (a kiss, adapted as a "peck" that the player mishears as the fish "perch"), and storms off when the player says her chest will grow.
2496: a third set of per-rival win/lose lines (Wataru and Nagi trade Gundam quotes, Yukiji mourns her sake down to the cheapest rotgut), then post-win talks: a failed high five because Nagi can't reach the player's hand, Nagi just wanting to laze at home, and a victory party for two.

### b005
Nagi route, late events. Nagi is stuck on her manga storyboard and makes the player her "Reader No. 1" (learns Money Flash!!);
Valentine's Day she bakes chili/honey and shiso/seaweed cookies and is fed one "aah" style (learns Go! Tama!!); she shows the
sequel (Britney vs. the rival Sexy Dynamites, seducing Sanzunokawa-senpai). Ending: Nagi insults the Legendary Tree as a bonsai.

### b006
Nagi route endings: at the Legendary Tree ("bonsai") Nagi wishes to become a grown-up woman because the player seemed to like
Sexy Dynamites; the tree refuses. Losing ending: she covers her disappointment and offers garden persimmons. Good ending: three
months on, she asks the player to stay her butler. Then Nagi's produce-talk replies (sys_07/08): games, special moves, manga, hobbies.

### b007
Nagi produce talk (sys_07/08 replies by affection level): special moves (Money Flash, Go! Tama/Shiranui, Roar, My G-Pen!!,
an energy wave the player gets to name, "Fist of the Butler" for the player), manga adaptations, her dream of Magical★Destroy
selling a trillion copies, online auctions, cosplay, school, being small, ghosts, and growing fonder of her butler.

### b008
End of Nagi's produce talk (am I cute?, admits she's a scaredy-cat). Maria route opens (adv_01): the player mistook Maria for the
Sanzenin heiress and entered her; Nagi and Klaus approved, so Maria gives in. Contest scenes: Saki lost under the stars, Nagi's
"something under the church" scare, Maria vowing no mercy if Nagi faces her, and Maria's pre-contest banter with every rival.

### b009
Maria route, contest rival talk (files 2513-2515): Maria's pre-contest banter with each rival for two contests,
including the final one ("final boss", "maid showdown", Hermione fearing "a real witch"), then win/lose exchanges
with every rival, and Maria's post-win scene asking the player for at least a "good work" before pointing to the prize.

### b010
Maria route, post-contest scenes (files 2515-2516): Maria's varied after-win talks with the player (enjoying the
match, guilt over the prize, a stern review session, a bath remark that makes the player blush, a sleepy win),
then a second contest's win/lose exchanges with every rival, and more after-win talks (sulking over a muted
reaction, a strategy meeting while cleaning, worrying about the player's health).

### b011
Maria route (files 2516-2518): more after-win talks (treasuring the prize as a keepsake, the player topping the
horoscope with the prize as the lucky item), then the final contest's win/lose exchanges with every rival and
Maria's many final-victory scenes (asking for thanks, reflecting on the effort, joking about singing). File 2518
opens a new episode: the player catches Maria sighing, and she admits she's bored.

### b012
Maria route episodes 22-26ish (files 2518-2521): bored Maria challenges the player to chess for the right to do
the mansion work (learns "Go! Muffy!!"); Valentine's Day, where the player gives Maria chocolate and she returns
some (learns "Angel Smile"); Maria embarrassed in a revealing "new mansion uniform"; Maria finding the player
asleep from overwork; and the start of the ending at the talking Legendary Tree, which asks for her wish.

### b013
Maria route, endings (2521-2523): at the Legendary Tree Maria has no wish and lets it go; her happiness is the
ordinary days, and she only wanted to thank you. Other endings: a loss (she is relieved, she's a maid after all,
and brews you tea) and a bittersweet "it's your fault I'm lonely" ending inviting you to work at the mansion.
2524-2525: Maria's produce talk (special moves, the "Angel Smile", people who hate losing, flowers, her age 17).

### b014
Maria produce talk continued (2525-2527): she insists she is a "fresh young 17", worries about new special moves
(petal flurry, cleaning, "sexy route", Maffy the bunny angel), denies being jealous when you got distracted, admits
she hates losing, suspects the other girls want the Legendary Tree's wish, and her 13 languages / skipped grades.

### b015
End of Maria produce talk (2527-2528): cookies, Maffy turns out to be a bunny "assassin from hell" (tape borrowed
from Wataru's shop), the lullaby move, cockroach scare, gardening, "is my youth gray?!".
Hinagiku route starts (2529): she finds you at a vending machine (hot cocoa), you beg her to enter the Ojousama
Contest, collapse from hunger, and she agrees, hating to lose. 2530: in space, Hina refuses to leave her seat (heights).
2531: Valentine's at the church; Hina gets mountains of chocolate from girls; Maria mentions something sleeping under the church.

### b016
Hinagiku route: end of the Valentine's church scene (Maria teases her as "manly"), then 2532 the final-contest
chat with Izumi (Yukiji's impure motives). 2533-2535: pre-match lines vs every rival aboard the spaceship contest
venue (Hina hides her fear of heights; Sakuya's "Makin' bank?" / "Gettin' by" Osaka greeting gag pays off in 2535;
Yukiji asks Hina to throw the match). 2536: post-match lines, starting with Nagi's loss.

### b017
Hinagiku route, contest results (2536: space-station venue; 2537: Valentine's contest). Win/loss exchanges with each rival
(Nagi, Maria, Sakuya, Isumi, Saki, Wataru, Ayumu, Izumi, Yukiji, Hermione). After the space contest Hinagiku admits the
height scared her, thanks the player for staying with her, and asks to be told she did well; she rambles about the
expanding universe and time dilation to "cool off" the player. Isumi garbles a Haruhi "classified information" line.

### b018
Hinagiku route: end of the Valentine's contest results (2537) and the final contest's results (2538). After the
Valentine win Hinagiku plays it cool, then calls the prize a memento of "our" effort, plans data analysis for next
time, and suspects the player of using Qimen Dunjia. Final contest: rivals' farewells; Maria teases her about who
she'll give chocolate to under the Legendary Tree; Izumi has embarrassing photos of her shaking on the spaceship.

### b019
Hinagiku route: Hermione's and the player's wins in the final contest (2538), then Hinagiku's victory talks (she
credits the player, wishes the contests never ended, pinches the wrong cheek). Events: special training run ending in
a lap pillow (2539, learns Men-Do-Kote-Tsuki!!), Valentine's Day where she always gets chocolate from girls (2540,
learns Capable Sister), her March 3 birthday with a song and cake (2541), and the start of the Legendary Tree wish
scene (2542), where the Tree teases her about her flat chest.

### b020
Hinagiku route: the Legendary Tree flees after its flat-chest joke and rejects her wish ("you're fine as you are")
(2542); the losing ending, where she calls the contest worthwhile and wants to try again (2543); the three-months-later
ending, where she wants a reason to stay with the player and half-confesses (2544). 2545-2547 are her produce-talk
lines: kendo club captain, spats, the clock-tower council room, her mom's frilly dresses, a chick named Peeko, and
move ideas ("Ballroom Dance", "Butterfly and Bee Dance", "Your Precious Vote").

### b021
Hinagiku route, episodes 30-32 (adv_02_30..32): random chats with her butler - kendo club, the view from the Student Council room (she dodges, afraid of heights), cute things, being "not honest", new special moves (Captivating Daisy, Student Council President's Command, Men-Do-Kote-Tsuki!!). A recurring "sluggish feeling" turns out to be her losing her edge around the butler; she wobbles emotionally about him leaving after the contest.
Ayumu route opens (adv_07_02): Ayumu is ten yen short at a vending machine, the player pays, then pitches the contest; she wonders if the butler is named Sebastian / Fernandez.

### b022
Ayumu route (adv_07_02..): Ayumu takes the player home, is flattered into entering, and daydreams about a prince on a white horse. In space (the alien-hosted contest) she comforts a terrified Hinagiku (heights). A Valentine's chat with Izumi (Segawa-san) about moe; Ayumu secretly hopes to give chocolate to "him" (Hayate) if she wins.
Final contest build-up and pre-match taunts vs Nagi ("evil ojousama"; "twelve thousand years too early"), Maria ("Maid-san"), Hinagiku, Sakuya, Isumi, Saki, Wataru, Izumi, Yukiji ("time to pay up") and Hermione. Ayumu's fake-posh speech (ございますですことよ) = "most indeedly, I do declare".

### b023
Ayumu route, space contest (adv_07): pre-match taunts and final-match banter with every rival (Hinagiku hints they're fighting over "that person", i.e. Hayate), then the win/lose reactions for each opponent (Isumi doesn't notice the match started; Ayumu losing to Wataru in an ojousama showdown; losing to Izumi stings triple).
Post-contest: Ayumu celebrates winning in space, asks the butler to pinch her cheek to check it's not a dream; a low-effort variant calls the win boring.

### b024
Ayumu route: after the space contest she returns to Earth and half-confesses a wish to go "to the edge of space" with the butler. Then the next contest's win/lose reactions vs each rival (Nagi's Gundam "not some Ham" gag, Maria praising the butler rather than Ayumu, Saki calling her a small animal), and several post-win epilogue variants: tsun thanks, opening the prize together, a teasing hint about Valentine's chocolate, and a Gremlins joke about the prize box.
Final-contest results begin (2559): Nagi refuses to accept losing to a Hamster; Maria teases "maybe it isn't real".
