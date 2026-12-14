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

### b025
Ayumu route: final-contest win/lose reactions vs Sakuya, Isumi, Saki, Wataru, Izumi, Yukiji and Hermione (2559), then Ayumu's last-contest victory talks (nervous hand-holding, sharing the prize "half each", doubting it was really her who won).
2560: tea-time event where Ayumu plays a fake-posh ojousama (Dimbula/Uva, bites her tongue), doubts a commoner can be an ojousama; the player's choice reassures or stings her. She learns What's Wrong with Normal?!!!.
2561: Valentine's Day - Ayumu invites the player to the amusement park's couples event and gets to say "No, I just got here too" at the meet-up.

### b026
Ayumu route: the Valentine amusement-park date ends at the park vending machine where they first met; she gives the player homemade chocolate "as thanks" and learns The MTB Won't Stop!! (2561).
2562: Ayumu decides she lacks elegance and drags the player into dance training ("Shall we dance"); flustered by the close hold, she finds dancing fun and wants to learn the waltz next time.
2563: Legendary Tree ending - she panics, wishes to "keep dreaming a little longer", the Tree says reception hours are over, and she confesses she doesn't want the butler to leave; she trips into him. 2564 starts the post-contest wrap-up.

### b027
Ayumu route endings: losing/last-day ending where she asks the butler to walk her home one last time (2564); three-months-later ending where she bites her tongue, then confesses and asks the player out (2565).
2566-2567: Ayumu's produce-talk lines - moods, a squirrel-tail flying-kick move idea, her MTB (Izu damage, cleaning it herself, naming it), sweet potatoes, her ribbon hairstyle from her mom, the Hamster aura, missing her drama ("Nishizawa Quality"), number puzzles, rethinking What's Wrong with Normal?!!!, ramen, sunflower seeds. 2568 starts: why the butler took on a commoner.

### b028
Ayumu route produce-talk lines (2568-2570): she's "cute even when mad", pitches joke moves ("Hey, neighbor, gimme your dinner!!", Smile Special, Hamster Crash, trust-MAX Nishizawa Marble Splash / Extreme Carnival), wants one ultimate move, the park takoyaki stall's crepes, her undyed silky hair, why she loves her MTB (it's free), Shonen Sunday, video games with her brother, math homework, curry, a new ribbon, a rickshaw the butler would pull, liking hamsters, station pudding ("Nishizawa Quality"), and a lucky streak she credits to the butler.

### b029
Ayumu route ends (2570): random chats - she won't let the butler soup up her mountain bike, gets flustered by a cake, a hairbrush, a tandem-ride offer and a hamster-print T-shirt, and their fingers touch over her wallet ("Nishizawa Quality").
Izumi route opens (2571): the player opens a stuck bottle for her, asks to be her butler, she signs him up as "temporary" butler and enters the contest as the "Class Rep". Space contest (2572-2573): "The Earth was blue", Yukiji calls her a sidekick who only works as a set with Miki and Risa; Izumi and Hermione as "fellow bullying victims". Final contest build-up (2574): Hayate ranks first in the butlers' "who's your type" poll. 2575: pre-match chats in space vs each rival.

### b030
Izumi route: end of the space-contest pre-match chats (2575: Yukiji went to comfort Hina for money and got lectured), Valentine's contest pre-match (2576: "sixth time we meet", Major Valentine vs Saint Valentine gag, Isumi will give chocolate), final contest pre-match (2577: everyone's last match; Wataru's secret wish; Izumi's last look at Hermione).
2578: space-contest win/lose lines with each rival (photos of Maria's victory smile, video of Hina fighting, Yu-Gi-Oh "my turn forever" / Kaiba gag with Sakuya).

### b031
Izumi route: rest of the space-contest results (2578: Wataru falls for her fake tears, Yukiji flees the age question, Hermione desperate to wear a butler's uniform again) and the post-win epilogue variants (prize carried home, princess-carry joke, the player went pale in space).
2579: Valentine's contest win/lose lines (Isumi "for the good of the world" -> is she a hired assassin?; Sakuya warns her about co-signing loans; Yukiji's booze-fuelled jackpot plan) and the start of the Valentine's win epilogues.

### b032
Izumi route: end of the Valentine's win epilogues (2579: she wants a reward, the butler wants Valentine's chocolate), then the final contest's win/lose lines with each rival (2580: Koshien dirt, Sakuya's boke vs tsukkomi "law of nature", Yukiji's honey-on-an-eclair line, Hermione flees a photo) and the Final Contest epilogues (she denies crying, splits credit "five percent... just kidding, half").
2581 begins her random chats: an Animation Research Club location shoot, a snow march on Hakuo Academy's own snowy mountain with "Sergeant Donut", where she is the main heroine in a fistfight.

### b033
Izumi route (adv_08, files 2581-2586). 2581 ends her location-shoot story (stranded with "Sergeant Donut" in a snowy cave); she gives the player a Polaroid of her Inuit costume (learns Class Rep Is No. 1~). 2582: Valentine's quiz in a cape; "the present is... me!" joke coached by Miki and Risa, then homemade chocolate (learns Thank You, Spats!).
2583: as the contest nears its end she half-jokingly offers to keep the player as butler forever, then says maybe it's better he isn't a butler "and besides..." (a secret). 2584: winning wish scene; Izumi has no wish and leaves the Legendary Tree sputtering like a henchman. 2585: losing ending (fun was enough, a bit frustrated). 2586: three-months-later ending begins; she thanks @p-kun properly.

### b034
Izumi route (adv_08). 2586 ends the three-months-later ending: the secret "and besides" is that her family's butler is Tetsu-chan (Kotetsu), so she asks the player to be her boyfriend instead.
2587-2589: Izumi's random home chats with her butler - tea and cake, missing spats, her sentai fantasy "Class Rep Red" (Miki and Risa as Blue and Black, the player as the Professor or a future "Ultramarine"), being teased as a "noble sacrificial lamb", ojousama training she never actually mastered, a thrown-out issue of Sunday, copying Hina-chan's homework, and testing which smile is most powerful.

### b035
Izumi route (adv_08, files 2589-2591): more random chats with her butler. Izumi clarifies she doesn't want to be bullied by just anyone (you need "qualifications"), recalls her favourite toy nuclear submarine being thrown out, dodges homework (wish on the Legendary Tree, copy Hina-chan), wants a two-person "combo attack" (a human pyramid), sends the player out to buy her a satellite, and finally finishes her homework alone and asks for praise.
2591: boredom games (ride the butler like a horse), prank-calling Miki to watch the butler fidget, practising smile variations ("(lol)"), offering the player a Student Council "grunt" slot in any colour (bruise purple, leopard print), and a failed attempt at being ladylike.

### b036
2591 ends Izumi's random chats (her true power shows in a pinch, or when confessing to a boy she likes; every day is fun partly thanks to the player).
Yukiji route opens (adv_09, 2592-2597). 2592: freezing and hunting for a butler, Yukiji drops her 100-yen coin, finds the player "lying around" and drafts them, explains the contest in one breath (wish = all-you-can-drink champagne and cognac). 2593: space contest; Hermione blames her for the drunk-driving hijack, she remembers nothing and says her drinking buddy (an alien) will drive them home. 2594: Valentine's; she lectures Ayumu that "Power! Money! Booze!" matter more than romance, and Ayumu flees.
2595: before the final contest Hinagiku admits she's impressed her sister worked so hard and credits the butler. 2596-2597: pre-match taunts with every rival (Sakuya's 0.2-second comeback, "13.7 billion years of history" vs Wataru, conquest of the universe vs Izumi, "Laughingstock Ojousama" vs Hermione; Nagi tells her to find someone to give chocolate to).

### b037
Yukiji route (adv_09). 2597: Valentine's contest pre-match taunts vs each rival (a chocolate-pun duel with Sakuya, Yukiji's plan to be showered with chocolate, money "calling" her). 2598: final-contest pre-match lines (hot-spring bribe offer to Hina, "the world wants money, it wants me").
2599: space contest win/lose reactions vs every rival (sore-loser kid insults, Saki's bald-wig penalty, Izumi as vice president of the universe, a demand for 30,000 yen), then Yukiji's post-win talk: she won despite accidentally turning it into a space trip, and grudgingly promises to "be careful with spaceships".

### b038
Yukiji route (adv_09). End of 2599: post-space-contest talks (she drags the butler to a victory drink, gets tired and is touched he worries, wonders if her age makes the win a surprise, a "goddess of luck in space" merch scheme).
2600: the contest held at a church the day before Valentine's: win/lose lines vs each rival (Isumi offers to be eaten "from the feet", Yukiji refuses to quit booze with a "But I refuse!", yells at the Maria statue), then post-win talks: a flustered Valentine's hint, dozing off on the butler's shoulder, ready-made dinner, bath salts, and socks hung for "Sergeant Valentine" (she's 28).
2601: final-contest results begin (beats Nagi, cries after losing to Maria, gloats to Hina).

### b039
Yukiji route (adv_09). 2601: rest of the final-contest win/lose lines (threatens never to repay Hina's loans, "100 yen" bribe to Sakuya, faints at Isumi, chases Saki as the receding Tree, "drink you under the table" at Wataru), then post-final talks: relief that hides sadness at parting, coffee toast, a foot hurt from secret midnight practice, disbelief it is over, happy tears (blows her nose on the butler's clothes), a "problem" she can't name.
2602: event - she shows off a revealing party-act outfit ("Namahage!"), asks for an opinion (3 choices), wants money for props for a cash-prize party act; learns Beautiful Money!!. 2603 begins: her "Three Principles of Ojousama-hood" and a Valentine's choice.

### b040
Yukiji route (adv_09). 2603: Valentine's event ends with Yukiji giving the butler squid legs instead of chocolate and feeding them to them; learns Hopeless Sister. 2604: she won a party-act cash prize, drank it all bar-hopping, owes more, demands 5,000 yen (3 choices), breaks a window and dumps the triple bill on the butler.
2605: Legendary Tree wish - she asks for endless booze and "Give me money!"; the Tree (talking Kansai) refuses and lectures her to live honestly; she calls it a fake Osaka merchant and wails for her money. 2606: losing ending (blames the butler, parts ways). 2607: good ending - she drags the butler along to chase the Golden Tanuki Statue legend. 2608: start of her produce-talk lines (chugging contest, secret appeal trick, "whip the useless butler" move idea, ballet, mahjong, moe, vanishing paychecks).

### b041
Yukiji route, late episodes 29-32 (files 2608-2611): Yukiji's one-off chats with the player. Running showdowns (memorising pi, blind juice tasting, a 50-round "look over there" match), musings on her moves ("A Life of Booze, Cash and Gambling!", "Beautiful Money!!" with a wad of cut-up newspaper, "Hopeless Sister!"), scrapped move ideas, her hunt for her own "moe" points, and why her paycheck always vanishes.

### b042
Yukiji route ends (2611-2612): more one-off chats (arm wrestling won by tickling, asking the player to be her anti-gambling "watchdog", a scrapped "innocent wife / Welcome Home Uppercut" move, being hauled off by police, a plan to become a brewer), with her warming to the player.
Hermione route opens (2613-2615): Hayate, stuck as a girl, wants his original form back; the player offers to be his butler so he can win the Ojousama Contest and wish on the Legendary Tree. He reluctantly enters "just to try". In space, Isumi (calling him Hayate-sama) cheers him up with talk of a "little universe" (Saint Seiya Cosmo). Before the sixth contest he calls the player mean but kind.

### b043
Hermione route (2615-2619). Before the Valentine contest at the Alexan Marco Church (the "Butler Tiger's Den"), Yukiji gossips about an evil spirit in the basement and Hayate, sick of curses, panics. Before the final contest he thanks the player; Wataru, also dressed as a lady, blames his shop's ojousama video.
Pre-match chats vs every rival (2617-2619): Hayate insists his outfit is a curse, not a hobby (Hinagiku, Izumi call it a hobby; Sakuya asks what's under the skirt; Isumi blushes, "so pretty"; Saki calls him a "former butler"; he calls Yukiji a "Greedy Satan"); Nagi calls him the final boss.

### b044
Hermione route (2619-2620). The final pre-match taunts continue (Sakuya says the look is "comedy gold"; Hayate declares "a man has battles he cannot lose", even in a dress; Izumi makes him cry; Yukiji quotes Confucius's Analects to get him to throw the match).
2620: win/lose reactions vs each rival (Maria "can't lose to a man"; Isumi suggests coexisting with the curse; Saki calls him a "fake maid"; Yukiji threatens his school report), then Hayate's post-contest prize talks with the player, ending on a "someone inside me whispers" line.

### b045
Hermione route (2620-2622): win/lose reactions after a mid-route contest against each rival (Nagi blames a cold, Maria wants a "Maid Contest", Hinagiku demands he decide if he's a boy or a girl, Yukiji claims a 1000-yen bet), then Hermione's post-win talks with the player (wants praise, feels fulfilled, "proof of our hard work").
Final-contest results begin (2622): Nagi declares Hayate the true ojousama and offers to hire him as a maid if he never changes back; Maria offers to find him a maid placement; Hinagiku says Hermione is "the real Hayate-kun". The curse that keeps him a girl is a running thread.

### b046
Hermione route, final-contest results (2622): win/lose reactions per rival (Sakuya calls him a comedian and wants a comedy duo, Isumi agrees he may be fated to live with the curse, Saki learns he can't return to being a butler without winning, Wataru's "lonely battlefield", Yukiji wants a cut of the wish money), then Hermione's last post-win talks with the player.
Event 2623: Hermione breaks down - he only wants his original form back and fears forgetting his true self; the player offers a handkerchief; "because I'm a girl... no wait, I'm a boy!"; a choice on whether he can change back (No way / No need / You'll be fine).

### b047
Hermione route events: the end of the crying scene (2623, he resolves to do anything to win; learns Stupid Geppetto~~!!); a Valentine's dinner Hermione cooks for the player in the style of A Little Princess's attic banquet, "this isn't love, I'm a guy" (2624, learns Hermione Magic Pow~!); the player gives him the legendary "Miracle Dress" (a wedding dress) and he fears he's starting to like being called cute (2625).
2626 begins the Legendary Tree scene: Hermione finds the Tree shadier than expected and asks to be returned to his true form.

### b048
Hermione route endings: the Legendary Tree refuses his wish ("That is DESTINY"), and the player says he's fine as an ojousama and wants him in the wedding dress again (2626); the losing ending, where Hermione sets off on a journey to break the curse (2627); the three-months-later ending, where he asks @p to come with him on that journey (2628).
2629-2630 are Hermione's produce-talk lines: venting with "Geppetto, You Big Jerk~~~!!!", failed new moves (B-Dash Attack, teary upward gaze), restlessness without work, Heidi's swing, and his view that a real ojousama just needs noble pride.

### b104
System text, no story: Hayate's one-line butler tips (2683:67A8-6C63), greeting pool, map/travel descriptions, room and setup menus, password prompts, training stat fragments, title-menu help, and the first item and move names (arm:101CA0-102064).
Term choices set here: appeal types Lovely/Moe/Lively/Mystic/Cool/Tsundere (可憐/萌え/元気/不思議/クール/ツンデレ), 必殺Ｖアピール = Special V Appeal, 固有アピール = Unique Appeal, stats Stamina/Cuddliness/Imagination/Strength/Expression/Cuteness/Pride/Freshness/Etiquette/Kindness/Smarts/Diligence.

### b105
System text, no story: item and move names (arm:102074-102E64), four chapter titles, and short move effect lines.
Effect-line terms: 体力系/知性系/感性系 = Physical/Intellect/Sense appeal; 絶大 = "Huge effect on X fans"; 成功なら超効果 = "On success, wows X fans"; お嬢様ポイント = Ojousama Points.
Written as b105.out.json, not .tsv: two entries (arm:102618, arm:102B38) need a trailing blank and the file-write tool strips trailing spaces from TSV lines.

### b106
System text, no story: move descriptions with Attack/Defense type rows (move_info) and item descriptions with their effect row (item_info), then pronoun and short-name substitution fields (arm:10C0B4-10C170).
Effect rows: 機嫌が良くなる = "Improves her mood", 信頼度が高くなる = "Raises her trust", Xコマンドの成功率がアップ = "X command success up", 一時的にX属性になる = "Briefly makes her X-type", 初期ＯＰ = "Contest starting OP".

### b107
System text, no story: remaining pronoun and name substitution fields, heroine full names (Western order), the dress list (arm:10D200-1144DC) and dress descriptions with their appeal-type row (arm:1198F8-11A3C8).
Dress terms: 私服 = "Casuals", 制服 = "Uniform"; school parodies from Tokimeki Memorial kept as Kirameki / Hibikino / Habataki.

### b108
Menus (arm): costume descriptions (each boosts one appeal type: Energy, Moe, Cool, Mystic, Tsundere), the heroine
confirm prompt, chapter labels, campus travel prompts (Forest, Courtyard, Classroom, Auditorium, Main Gate, Clock
Tower, Student Council Room), save-data error notices, and the start of the Extras voice-gallery list.

### b109
Extras voice-gallery labels (arm): cheers, talk and boos for Miki, Risa, Kotetsu, Tama and Klaus, the Announcer's
(天の声) calls, basic appeal voices per type, Legendary Tree retorts, contest start/win/loss lines and the
heroines' special-move names (many are anime/game parodies: Sailor Moon, Detective Conan, Gundam, Dragon Quest).

### b110
Extras mode lists (arm): the rest of the voice gallery (Announcer minigame/contest calls, heroine catchphrases),
the music list (titles are puns; the minigames parody Konami's Antarctic Adventure, Yie Ar Kung-Fu, Road Fighter),
CG gallery captions (one quote per event CG), contest appeal types and the "-ojousama" rival name plates.

### b111
System menus (arm) and the DS banner: remaining rival name plates and contest venues, DS wireless and password
screens for versus data and bonus costumes/voices, save/load/delete notices, the Extras unlock messages (new CGs,
Hermione added as a selectable young lady), and the banner title.

### b037
Yukiji route (adv_09). 2597: Valentine's contest pre-match taunts vs each rival (a chocolate-pun duel with Sakuya, Yukiji's plan to be showered with chocolate, money "calling" her). 2598: final-contest pre-match lines (hot-spring bribe offer to Hina, "the world wants money, it wants me").
2599: space contest win/lose reactions vs every rival (sore-loser kid insults, Saki's bald-wig penalty, Izumi as vice president of the universe, a demand for 30,000 yen), then Yukiji's post-win talk: she won despite accidentally turning it into a space trip, and grudgingly promises to "be careful with spaceships".

### b038
Yukiji route (adv_09). End of 2599: post-space-contest talks (she drags the butler to a victory drink, gets tired and is touched he worries, wonders if her age makes the win a surprise, a "goddess of luck in space" merch scheme).
2600: the contest held at a church the day before Valentine's: win/lose lines vs each rival (Isumi offers to be eaten "from the feet", Yukiji refuses to quit booze with a "But I refuse!", yells at the Maria statue), then post-win talks: a flustered Valentine's hint, dozing off on the butler's shoulder, ready-made dinner, bath salts, and socks hung for "Sergeant Valentine" (she's 28).
2601: final-contest results begin (beats Nagi, cries after losing to Maria, gloats to Hina).

### b039
Yukiji route (adv_09). 2601: rest of the final-contest win/lose lines (threatens never to repay Hina's loans, "100 yen" bribe to Sakuya, faints at Isumi, chases Saki as the receding Tree, "drink you under the table" at Wataru), then post-final talks: relief that hides sadness at parting, coffee toast, a foot hurt from secret midnight practice, disbelief it is over, happy tears (blows her nose on the butler's clothes), a "problem" she can't name.
2602: event - she shows off a revealing party-act outfit ("Namahage!"), asks for an opinion (3 choices), wants money for props for a cash-prize party act; learns Beautiful Money!!. 2603 begins: her "Three Principles of Ojousama-hood" and a Valentine's choice.

### b040
Yukiji route (adv_09). 2603: Valentine's event ends with Yukiji giving the butler squid legs instead of chocolate and feeding them to them; learns Hopeless Sister. 2604: she won a party-act cash prize, drank it all bar-hopping, owes more, demands 5,000 yen (3 choices), breaks a window and dumps the triple bill on the butler.
2605: Legendary Tree wish - she asks for endless booze and "Give me money!"; the Tree (talking Kansai) refuses and lectures her to live honestly; she calls it a fake Osaka merchant and wails for her money. 2606: losing ending (blames the butler, parts ways). 2607: good ending - she drags the butler along to chase the Golden Tanuki Statue legend. 2608: start of her produce-talk lines (chugging contest, secret appeal trick, "whip the useless butler" move idea, ballet, mahjong, moe, vanishing paychecks).

### b049
Hermione produce talk, end (2630-2632): he insists gender is decided by the soul and then realises that argues against changing back; looks for easy ways to win (rivals withdrawing, a pro-cheat story proving nothing comes easy); tries a new move "Lovey-Dovey☆Hermione♪" (rejected: Magical★Destroy already has the star).
He practises dainty poses and a skirt twirl, muses on why his curse is a maid outfit (player suggests a China dress), slips into butler mode ("I will protect you, my lady"), and gets jealous when the player praises the other ladies' femininity.

### b053
Last contest announcer lines (2654): combo appeals doubling the effect, the audience clearing out, and the Ojousama Contest Final winner announcement.
Start of slg_test (2658): Nagi's reactions to a lesson/command result, graded from failures (sulking, Eva "I mustn't lose" parody, Char's "not something I care to admit") through average to big successes (boasting, "virtual or real, I'm perfect").

### b054
slg_test (2658) result reactions continued: Nagi's last boasts ("born and raised well"), then Maria's full set from failures ("A youth gone gray...", "Even a warrior needs rest") to successes (Gundam nod "This apron dress isn't just for show", big-sister dignity, gentle teasing of @p).
Hinagiku's set begins with her failure reactions (tsundere denial: "I absolutely have not lost!").

### b055
slg_test (2658) result reactions: Hinagiku's full set, from tsundere denial and vows of revenge (black cats, horoscopes, Utena's eggshell line, Kabbalah) through average to successes (Eva Rei's "I don't know what kind of face I should make", "Effort! Guts! Victory!", pride as Hakuo Academy Student Council President).
Sakuya's set begins with her failure reactions (comic patter, ends on a solo nori-tsukkomi gag).

### b056
slg_test (2658) result reactions: rest of Sakuya's set, where she calls @p "you" (Kansai 自分) and herself "your mentor" (師匠). Failures are comic patter (blame the rules, demand a one-liner gag), successes are bragging ("You write it 'perfect,' but you read it 'Sakuya Aizawa'", "Say uncle!").
Isumi's set begins with her short, polite, spacey failure reactions.

### b057
Contest day (slg_test, file 2658): Isumi's result reactions, tiered from flops ("Sniff, sniff", Three Kingdoms quips about Ma Su and Kongming's traps) through middling to wins (a "nya~n", her Eight Leaves exorcism move).
Then Saki's reactions to poor results: defensive excuses, then apologetic resolve ("What will I tell Grandma...?").

### b058
Contest day (slg_test, file 2658): the rest of Saki's result reactions, poor to perfect; she keeps citing her Grandma, compares wins to perfect ironing and her maid work, and admits she is bad at video games.
Then Wataru's reactions to poor results: defensive denials ("I'm not crying, dammit!") and a jab that it's no time to talk of rebuilding the Tachibana Group.

### b059
Contest day (slg_test, file 2658): the rest of Wataru's result reactions, middling to top; brash and defensive, he mentions DVDs, his job as a store manager and rebuilding the Tachibana Group, and asks for "Lord Wataru".
Then Ayumu's reactions to poor results: blaming the player, stress-eating, and self-pity about being "just a Hamster" whom Hayate-kun will never notice.

### b060
Contest day (slg_test, file 2658): the rest of Ayumu's result reactions, middling to top; Hamster gags throughout (wanting to be a tiger, "a dwarf hamster... at least a golden", "Hamster aura at full power"), plus food (omurice, celebrating with a big dinner) and disbelief at winning.
Then Izumi's reactions to poor and middling results: airy, drawn-out excuses ("...Probably", "Tomorrow's a whole new day~").

### b061
slg_test (2658), end of the per-character result reactions: Izumi's remaining lesson/command result lines (bad,
so-so, good, great tiers; she brags as the "Class Rep") and Yukiji's set, which comes in several moods (defensive
tsundere, gloomy, childish, money/booze gags with ten-thousand-yen bills, mahjong, yakitori).

### b062
slg_test (2658), result reactions continued: rest of Yukiji's tiers in all her moods (serious, analytical, childish,
loud gambler with yakuman/slot/2ch "god has descended" gags and the "Sake ga Nomeru zo" song), then Hermione's
bad-to-average tiers (polite, mopey, "I really am a boy", wants to go back to being a boy, blames the curse).

### b063
slg_test (2658) ends with Hermione's average-to-top result reactions (polite, growing giddy and boastful, "power of
love"). Then sys_07_00 (2659), Nagi's route: the day before a contest Nagi scouts each rival (Maria, Hinagiku, Sakuya,
Isumi); each rival has variants by form (bad/normal/top shape), e.g. Sakuya grabs Nagi's memo ("She's no match").

### b064
sys_07_00 (2659), Nagi's route, continued: Nagi scouts Saki (trips over in "top form"), Wataru (teased about Isumi),
Ayumu ("power level of five, trash"; sunflower-seed Hamster jabs), Izumi, Yukiji (Katsura-sensei; bribe her with cash;
eating challenge) and Hermione (bored as a young lady, senses "killing intent"). Then sys_07_01 (2660), Maria's route:
Maria scouts Nagi (who gloats she surpassed Maria), Hinagiku, Sakuya (demands a gag to relax her) and Isumi (gets lost).

### b065
Pre-contest scouting ("teki-jou shisatsu") scenes. File 2660: Maria scouts each rival (Isumi, Saki, Wataru, Ayumu,
Izumi, Yukiji, Hermione); each rival has three variants by relative strength (Maria weaker / even / stronger).
File 2661 (start): Hinagiku scouts Nagi, Maria, Sakuya and Isumi, same three-variant pattern.

### b066
Pre-contest scouting, continued. File 2661 (rest): Hinagiku scouts Isumi, Saki, Wataru, Ayumu, Izumi, Yukiji and
Hermione (weaker / even / stronger variants). File 2662 (start): Ayumu scouts Nagi, Maria, Hinagiku and Sakuya.
Yukiji calls Hinagiku "Hina-emon"; Izumi plays hero vs "Mysterious Villain Hina-chan".

### b067
Pre-contest scouting, continued. File 2662 (rest): Ayumu checks on Sakuya, Isumi, Saki, Wataru, Izumi, Yukiji (hung
over, then cadging free drinks off a coworker's lottery win) and Hermione (wants to turn back into a boy).
File 2663 (start): Izumi scouts Nagi, Maria, Hinagiku and Sakuya; Izumi calls herself "the Class Rep".

### b068
Pre-contest scouting, continued. File 2663 (rest): Izumi scouts Sakuya, Isumi, Saki (hides in the grass, Saki trips),
Wataru, Ayumu, Yukiji (asks Izumi for a loan) and Hermione (Izumi snaps a phone photo).
File 2664 (start): Yukiji scouts Nagi ("Home visit, you truant!"), Maria (dark aura) and begins with Hinagiku.

### b069
End of Yukiji's sys_07 (sys_07_09): the day before a contest Yukiji "scouts" each rival's practice (Hinagiku, Sakuya, Isumi, Saki, Wataru, Ayumu, Izumi, Hermione), gets caught, makes up excuses (mirage, ninja mission, cat meow) and vows to win.
Start of Hermione's sys_07_10: Hayate (as Hermione) runs into Nagi (who flees) and Maria (who praises his scouting) before the contest.

### b070
Rest of Hermione's sys_07_10: Hayate (as Hermione) scouts each rival the day before a contest (Maria, Hinagiku, Sakuya, Isumi, Saki, Wataru, Ayumu, Izumi, Yukiji); each reacts in character (Wataru's "Debt Butler", Izumi treats it as play, Yukiji wants a viewing fee).
Start of Nagi's sys_08_00: produce-mode chat at the park with three-way choices (pleased / wonderful / stare) and Nagi's replies.

### b071
Nagi's sys_08_00 produce talk continues: her replies to the park choices by affection tier, then two question topics with three choices each: "What is an ojousama to you as a butler?" (someone to protect / practically a god -> "Nagi-no-Kami" / not sure) and "Guess what I want you to do right now" (listen / make me laugh / just saying it), each with cold, neutral and fond reactions.

### b072
Nagi's sys_08_00 produce talk continues with three more question topics and tiered replies: "a butler must be strong" (she wants a reliable butler, admits she'd like to be protected), "if only it were a Butler Contest" (player's turn / disagree / prefer a Maid Contest, cheerleader and moe-maid jabs), and what she'd wish for at the Legendary Tree (money / love / immortality; she doesn't know what love is, finds immortality lonely).

### b073
Nagi produce talk (sys_08_00). Talk topics: what to wish for on the Legendary Tree (money, love, eternal life:
"final boss" gag), whether she is glad she entered, rewards for her effort (head pats / an ode / your best smile,
each with several reactions), and why the butler takes part. The "honored" choice (幸い) feeds Nagi's
"happy (幸せ) would sound nicer" line 2666:A3AF.

### b074
Nagi produce talk (sys_08_00), continued. Reactions to the butler's reason for joining (being with her / her
battles / her growth), then two outing events: a date at the Sanzenin estate's private amusement park (she skips
rides over height limits) and a tour of Hakuo Academy with choices "follow you to hell" / fake stomachache / work.

### b075
End of Nagi's produce talk (sys_08_00): school-tour reactions (Shaoze acupressure point gag), then returning a DVD
to Wataru's video shop ("a treasure trove"; anime, tokusatsu-loving Isumi, BL gag). Maria's produce talk (sys_08_01)
begins: she enters the Ojousama Contest reluctantly "just this once" but means to win, and asks what an
"ojousama" means to the butler (one to support / obey absolutely / a maid-san).

### b076
Maria produce talk (sys_08_01), continued. Reactions to "what is an ojousama to you", a quiz on what Maria wants
from the butler (help / a playmate / stay by her side), musings on how butlers changed from shadowy servants (a
"butler comedy" meta choice, her 17-years-old gag, butler cafes), and her remark that a maid contest would be easier.

### b089
sys_08 (2669) end of Ayumu's produce talk: after-school visits to the empty school/classroom/courtyard (teasing about
being alone together, ghost joke) and a video-rental outing with three choices (tearjerker, horror, moe anime) and
parody movie reactions (Ring, Titanic-like, Hayate's own premise, a hamster documentary).
Then 2670 starts Izumi's park talk: the Ojousama Contest is about fun; "win while we're at it" choice; what an ojousama is.

### b090
sys_08 (2670) Izumi's produce talk, continued: reactions to "what is an ojousama" (class, teatime, chocolate parfait),
then "what favor do I want?" (homework / a date / something crazy, bear-wrestling joke), her image of a butler as
"tough and sturdy" (American car, beard gags, Hayata-kun's mileage) and the idea of a Butler Contest.

### b091
sys_08 (2670) Izumi's produce talk, continued: the imagined Butler Contest (combat power, cheering with packed lunches),
guessing her Legendary Tree wish (love / world domination / grades; "Class Rep Red" is on justice's side), and whether
she's glad she entered the contest (thanks to you / more fun / I'm having fun too).

### b092
sys_08 (2670) Izumi's produce talk, continued: what reward she'd want for winning (homemade cake / super-spicy curry /
a secret), why the player stays a butler despite tigers and robots (for all / for my ojousama / no deep reason), then
the start of a Naginagi Land outing (hide-and-seek, the murderous haunted house, picking an attraction).

### b049
Hermione produce talk, end (2630-2632): he insists gender is decided by the soul and then realises that argues against changing back; looks for easy ways to win (rivals withdrawing, a pro-cheat story proving nothing comes easy); tries a new move "Lovey-Dovey☆Hermione♪" (rejected: Magical★Destroy already has the star).
He practises dainty poses and a skirt twirl, muses on why his curse is a maid outfit (player suggests a China dress), slips into butler mode ("I will protect you, my lady"), and gets jealous when the player praises the other ladies' femininity.

### b050

### b051
Opening (2635): Hayate as host finishes his welcome (a butler's joy, enter the Ojousama Contest, costumes/Pathos/fans carried over from the last game, "Let the producing begin!"), then the mock-heroic narrator introduces the contest and the Legendary Tree.
Contest announcer (cont_mesage 2654): tutorial lines (audience colours white/yellow/green/light blue/blue/pink/purple and which appeal type each falls for, scolding for tapping "Next" mid-explanation), contest openings ("Ojousama Contest No. %d"), versus intros, audience-entry hype, fan-majority commentary (&a / &b fans) and mid-match play-by-play.

### b052
Contest announcer, continued (cont_mesage 2654): venue call-outs (%a), midgame and endgame hype, per-lady appeal play-by-play aimed at fan types (&h/&i/&f/&g/&6), double-target appeals, clashes over the same fans, misses, ties and leads (@3 ahead / @4 behind, incl. a Gundam "Is it a monster?!" riff and "the Sanzenin family's power"), audience refresh lines, special-move call-outs (&v/&w), Mystery Wall blocks, mystery-void fan steals, sharp/off-form appeals, seals on Special V Appeal and Unique Appeal, Ojousama Points thefts and %m combos.

### b097
sys_08_09 tail: Yukiji's produce-mode outing talk (classroom, hot spring tease, shopping street / video store / item shop picks with liquor-store and beer-sale gags). A run of lines tagged Yukiji (DABA-E135 lost in Nagi's forest; F4AB-FB10 shopping with a polite girl) reads like another heroine's template text; translated in a polite girl voice as written.
sys_08_10 start: Hermione's produce-mode talk at the park: Hayate, cursed into entering as a girl, frets that the contest is hopeless and he isn't even a girl; the player's choices encourage him; then "what is an ojousama?" choices.

### b098
sys_08_10, Hermione's produce-mode talk continued: reactions to "what is an ojousama?" (ultimate lady / my pride / never thought about it), then Hermione quizzes the player on what he wants (advice / lighten the mood / nothing).
Then "should a butler be obedient?" and "if only it were a Butler Contest" (rivals / two butlers / escapism), ending on a butler comedy-duo joke.

### b099
sys_08_10, Hermione's talk continued: Butler Contest daydream reactions, then her wish at the Legendary Tree (pay off the debt / change back / become a real girl) and her girlish-face worries.
Then "are you glad you entered?" (fun / really? / smile) and the player's reward offer (violin / Art of War scroll), which she politely turns down or teases.

### b100
sys_08_10, Hermione's talk continued: reward follow-ups (strategy scroll, Taikoubou's book), then "how many super special moves can you use?" (666 / none / secret).
Hermione invites the player to Naginagi Land (mascot "Kickem Punchem", Newtype gag), then to the Sanzenin mansion, where Hayate admits he misses serving Nagi, now his rival in the contest, and has been losing confidence.

### b077
Maria produce talk (sys_08_01), continued. Maria's replies on a hypothetical maid contest (she'd win by a landslide, a cleaning showdown would leave the venue spotless), then her wish for the Legendary Tree (choices: world domination, Nagi-ojousama's future, a new home karaoke set).
Ends with whether she's glad she entered the contest: she's "just keeping you company", but admits she's enjoying it in her own way.

### b078
Maria produce talk (sys_08_01), continued. End of the "glad you entered?" talk, then the player offers Maria a reward (choices: 10 shoulder-rub coupons, a bouquet of roses, gazing at her), and Maria asks why the player became a butler (to meet you / times were hard / it's my calling; she alludes to someone who carries every misfortune, i.e. Hayate).
Ends with Maria taking the player to the amusement park on the mansion grounds, insisting it's "just a break", not a date.

### b079
Maria produce talk (sys_08_01), end. Outings with the player: the amusement park on the mansion grounds (forest fairies such as "Kere Nagure"), a trip to Hakuo Academy, her alma mater, on an "errand" that may not exist (she wears the uniform as a "fresh-faced 17-year-old"), and a shopping trip where the player carries her bags (newlyweds tease; the SPs take over the bags).
Last lines start Hinagiku's produce talk (sys_08_02, file 2668): in the park, she says she isn't that interested in the Ojousama Contest but won't lose if she enters.

### b080
Hinagiku produce talk (sys_08_02, file 2668). Her replies on the Ojousama Contest (as Student Council President she can't lose, though it isn't her specialty; asks the player to stay beside her at the contest), then on being an ojousama (it "isn't her", she nearly lets something slip; "Don't think. Feel!" Bruce Lee quote).
Ends with what she'd like the player to do (help / listen / study): student council backlog, tsundere "you came begging me", and a half-said "having you by my side is so much...".

### b081
Hinagiku produce talk (sys_08_02), continued. The rest of the "what do you want me to do" replies (help / listen / study; a ghost-chain-story gag where the butler runs off). Then "what do you think of butlers" (cool / lots of weirdos / hard to say; Otome Road, "if you value your life don't ask why"). Then her wish that it were a cooking contest (good cook / want your cooking / girly; curry and hamburg steak, a "perfect heroine who can't cook is out of fashion" meta gag). Ends on the Legendary Tree wish choices (a boyfriend / overcoming a weakness / becoming a wizard).

### b082
Hinagiku produce talk (sys_08_02). Her replies to the wish choices (boyfriend: flustered, "classified information" Haruhi gag; weakness: secret; wizard: broom, magical girl). A "glad I entered the contest" talk (all's well / fun first / smile), with a Sazae-san "never-ending show" gag. Then which reward she'd want from the butler (a kitten, which her allergic mom won't allow / a supreme bamboo sword / homemade cookies).

### b083
Hinagiku produce talk (sys_08_02). Does a butler have a special move (want to see it / of course not / a "sure-kill" move pun). A trip to Naginagi Land on Nagi's estate (Ferris wheel, which scares her because of heights / merry-go-round / haunted house). An errand at school for the student council (come along / feigned "old cramps", which she lectures on medically / wait for me). Mixed in are polite desu/masu lines about getting lost in the forest on Nagi's estate. They are tagged Hinagiku but sound like a different, maid-like speaker.

### b084
The end of sys_08_02: more polite "lost in the forest" and fridge/magazine/shopping lines tagged Hinagiku, plus Hinagiku's movie-rental choice (ojousama literary epic / pure-love butler romance / animal film). Ayumu's produce talk (sys_08_07) begins at the park. Can an ordinary girl like her do well in the Ojousama Contest (of course / hopeless / nothing to lose)? Then what an ojousama needs (just money, so she thinks of marrying rich / elegance / every talent there is), with her mangled fake-posh speech gag.

### b085
Ayumu's sys_08 produce talk (2669), continued. End of the "What does an ojousama need?" topic (only money / elegance / every quality) across several affection tiers, then "I want to ask you something" (date / massage / all-you-can-eat BBQ) and "You don't seem like a butler" (that's wrong / butlers vary / grow a mustache), each with cold-to-fond reactions.
Running gags: Ayumu's garbled fake-posh speech, "Hamster" self-pity, foot-massage scream.

### b086
Ayumu's sys_08 talk continues: end of the butler/mustache topic (references: combat butler, Ranma, Suikoden True Rune), then "a contest I could win" (Miss Commoner / Cycling Race / Rodent Contest), then "What would you wish for on the Legendary Tree?" (then I won't ask / please tell me / afraid you won't win?). She never reveals her wish (money, a boyfriend, a bigger chest when fond).

### b087
Ayumu's sys_08 talk: "Glad you entered the contest?" (if it's fun, okay / it's not a game / drop out?), then a reward for winning the next contest (hamster plushie / alarm clock / sweatshirt; トレーナー = sweatshirt), then "It's thanks to you" (your own skill / my hard work / just luck). Fond tiers get shy (matching outfits, hundred plushies).

### b088
Ayumu's sys_08 talk: end of the "thanks to you" topic, then an outing to the always-empty Naginagi Land with free tickets (coaster / animal park / Ferris wheel; Laputa "people look like trash" gag), then a night visit to Hakuo Academy (courtyard stroll / classroom chat / go home).

### b093
End of Izumi's produce talk (sys_08_09): the empty Sanzenin amusement park (sneaking in, "partner in crime"), a dreaded
school errand (an overdue printout she must hide from Katsura-chan; cheer her on / postpone / ask someone), and the
shopping street (three choices: "Shopping street rules!!" / it gets me down / feel nothing). Yukiji's produce talk
(sys_08_10) begins: she vows to win the Ojousama Contest spending less than anyone -- out of the butler's wallet.

### b094
Yukiji's produce talk (sys_08_10), continued: her penny-pinching contest plan (gear without spending money), what an
ojousama is to a butler (someone who pays me / like a little sister / beyond words), a "Grade 4 Butler Exam" quiz on
what she wants right now (pocket money / silence / a head pat; real answer: being treated to dinner), and whether a
butler needs strength most (yes / money over strength / "amateurs...").

### b095
Yukiji's produce talk (sys_08_10), continued: "if only it were a Butler Contest" (I'll do my best / as is / a Thrift
Contest), her Legendary Tree wish (money / a rich boyfriend / the world), whether she's glad she entered the contest
(keep going / how long can I last / tears), and what reward she wants (a 1000-yen bill / just saying / "adventure,
dreams and hope", which she reads as a pile of money).

### b096
Yukiji's produce talk (sys_08_10), continued: her reactions to the reward choices, what a butler won't give up (a
"Killer Tickle" skill / nothing / "are you serious?"), an amusement-park outing she calls date-like (Ferris wheel,
haunted house), and a trip to the big bath at Nagi's mansion (pass / somewhere else / love baths). Lines C1B3-C812
(polite, Naginagi Land) and D332-D6DD (gentle, student council room) are tagged Yukiji but read like other heroines.

### b101
b101: End of Hermione's sys_08 produce talk: the visit to the Sanzenin mansion (Hermione misses Nagi and his butler job, hopes to work there again with the player as fellow butlers) and a shopping-street date where passers-by stare and the player picks how they look (butler and lady / two butlers / a couple).
Then sys_map_01a/02b (rental wrap-up, town shop menu with Sakuya, Saki and Ayumu as shopkeepers), sys_sp_00 (Hinagiku release-day bonus), and Hayate's tutorials sys_tut_00-06 (produce commands and face icons, video Slots, status screen, Saturday scouting, Rental Shop Tachibana and Special Video Appeals, picking a contest opponent, going into town).

### b102
b102: End of tutorial sys_tut_06 (town: 3 actions a day, park dates, minigames), then the start of sys_uranai: Hayate's one-line "fortunes", a mix of real gameplay tips (Special Video Appeals, Unique Appeals, Neutral fans, the minigames Mayanbee, Antic Garden Adventure, Road Fighter Hayate, Haayan, Yie Ar Butler) and gag advice about the cast (Nagi's notebooks, Hinagiku and heights, Sakuya's broken windows, lost Isumi, clumsy Saki, Klaus and Tama).

### b103
b103: Rest of sys_uranai, Hayate's "Hayate Help Call" fortunes. Gag advice (Nerima land, attic rooms, newspaper for warmth, Hinagiku = daisy, Yukiji after your money) plus real system hints: which two parameters lead to each type (Tsundere, Lively, Lovely, Cool, Moe, Mystic), Produce Command levels (10, up every 5 uses, Gold success stage), mood and touch/slide/blow reactions, arcade minigame prizes.
Parameter names follow script/arm.json: Strength, Pride, Stamina, Freshness, Etiquette, Kindness, Smarts, Diligence, Expression, Cuddliness, Imagination, Cuteness.
