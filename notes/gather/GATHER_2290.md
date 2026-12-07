# Gather 2290 — hidden writing in the makers' games before Noita

Lane 1. **Gathering only.** Nothing was fitted, scored, counted or measured against the eyes; no script, test, score,
simulation, search or solver was run; no Eye input file was opened or hashed; no glyph was counted; no game was
downloaded, installed, launched or opened; no binary, asset or save was read; nothing was posted, logged in or purchased;
nobody was contacted. Every number below is either printed by a source or is a count of what I read. There is **no
arithmetic at 83, at 1,027, at the window lengths or at the panel counts**: where a source prints a cipher-adjacent
figure it is quoted as printed and labelled. No readable Eye text appeared, and none was expected from a reading step.

**Question.** In the makers' games released before Noita — Arvi Teikari's *Environmental Station Alpha* (2015) and his
earlier freeware, Olli Harjola's *The Swapper* (2013), Petri Purho's *Crayon Physics Deluxe* and its prototype — was any
hidden text, invented script, code or encoded message documented, in what form did it appear, how did players find it,
and what did the maker say about making it? The bearing on the eyes is the maker side of two named properties, the first
glyph (label 66) and the eighteen aligned windows: a documented encoded message in an earlier game would give that
maker's method and glyph conventions, while a dated negative bounds the assumption that someone at Nolla deliberately
built a cipher for the nine bodies.

Clock: start **2026-12-07 21:29:55 UTC**, hard stop **2026-12-08 00:29:55 UTC**, with a 120-minute reading floor and a
180-minute stop. Clock samples, the reading/writing split and the sources read are in
[`CHECKPOINTS.md`](../../results/gather_2290_20261207/CHECKPOINTS.md). Reading was done on public no-login pages, one or
two requests at a time with a generic client name; refusals are dated in the receipt. No fetched body was printed whole
into the conversation; bodies were saved under `generated/gather_2290/` and read with `grep`, `sed` and `head`.

## Answer in short

**1. Environmental Station Alpha (2015) is the one documented case, and it has two separate kinds of hidden writing.**
The first is an **invented glyph alphabet used as a fixed letter-for-letter substitution of English**: it is used for
journals, riddles and the boss name on the life bar, and the game teaches it with a **bilingual sentence** from an eagle
("Learn their language well" in English and in the script). The second is **hidden English**: names and phrases placed in
scenery and secret rooms — "George Melons" behind blocks, "That's all folks.", the "OK" room, "The Reference", and the
"WOW THAT'S COOL." ending screen. The community documented the alphabet within days: a Steam guide posted four days after
the 2015-04-22 release prints the table and thanks the maker for supplying the rune for Z, the maker replied on that
guide, "Way cool!" (2015-04-28), and in the version documented by a 2024 guide the script carries a full secret-ending conversation whose punchline is
"Only a huge nerd could successfully decipher our language" — the joke is aimed at the reader who deciphers it. The chain around the alphabet is longer: four letters read off scenery (diskette art,
sandstone blocks, a Temple wall, a submerged ruin), the word `MWYA` typed at a Stand, a non-Euclidean maze, then `ESA`
typed at thirteen marked spots, each confirmed by **an eye appearing**. The maker's own 2015-05-22 post-mortem calls the
section "obscure ARG-ish puzzles that the community has to collaborate on to fully solve", says he wanted "at least
someone" to find it, and records that he made the entry "a bit too easy" and later "reworked some of the hints". It
**never mentions the alien script at all** — not how it was made, not who drew it, not whether he expected it to be read.

**2. The Swapper (2013) has hidden writing but no verified encoded message.** Its 23 Logs, 10 Messages from Home and 54
Watcher entries are **English prose** placed behind fake walls; the hidden side-quest is ten consoles, cued only by the
achievement list. A 2013-06-01 thread titled "Hidden Cipher Texts // Meaning?" claimed six or more "page long cyphers"
of 50+ words at 124 orbs. The claim did not survive its own thread: other players found the stone text changes every time
you walk over the same rock, their screenshots did not match, and the thread's own "clue" is an ordinary Watcher line
that recites the alphabet (`27title = Watcher #19 … T, U, V, W, X, Y, Z … Now I know your ABC, won't you come and
release me`). A 2017 comment gives a Python-like random-character construction and notes that Z never appears. Thirteen
years later there is still **no published decryption, key or plaintext**. What does change is the **authored** Watcher
dialogue after the head-swap: the memory log's entries 32–37 are the six-word message "Please...Just...Take...Us...All...
Home.", and entries 38–51 are new English lines ("Hurt, huuurt, HUUURT", "Something is wrong with who I am"). The
narrative designer, Tom Jubert, posted the one maker statement in a 2013-05-31 thread: the Watchers "change when we need
them to change; text logs are positioned where they make sense in the story", a conscious choice, not a collectible. A
2023 completionist guide calls the post-cutscene stone display "gibberish messages" and shows it as an image.

**3. Crayon Physics Deluxe (2007–09) has no documented hidden text or cipher.** The prototype was a five-day game; the
Deluxe version added levels, a level editor and an online Playground. The only "cheat" a major cheat page lists is a
**teleport to the island** (click it as the level fades in), and the official site's "secret key" is a **purchase-key
resender**, not a cipher. The creative layer is the editor and user levels. No store page, wiki, review, manual or
editor tutorial read here documents a hidden string, alphabet or code.

**4. Hempuli's pre-2019 freeware adds nothing.** I read the maker's own game index and fifteen pre-2019 game pages. None
advertises a secret code, an invented alphabet or a hidden message. The text-bearing games use **real English**: in
*Notepad: The Game* the player writes English words on screen to walk on; *SIGNS-READ* is a one-trick sign puzzle; the
closest thing to a "secret" in the descriptions is *Apocalypse Adventure*'s "secret hidden crystals" — objects, not text.

**5. The dated negative, stated carefully.** Across this corner, the makers' **only invented script** is a *fixed
substitution of English used as a display font*, shipped with a bilingual crib, published in a player table four days
after release, and assisted by the maker himself (the Z rune). Where they hide writing, it is **English prose or names
placed behind fake walls or off-map**, and the makers talk about *where* it is placed, not about *how to decode* it.
Nothing here is an unkeyed symbol stream meant to be read as a message. That does not exclude a cipher in the eyes, but
it means the eye panels remain **unprecedented in their own makers' practice**; the closest precedent is a puzzle built
for a crowd to solve together, with a crib.

## Stage 1 — duplicate screen (passed)

The screen greps `environmental station`, `the swapper`, `crayon`, `hidden text`, `invented script`, `encoded`, `easter
egg`, `secret`, `cipher` across `notes/gather/*.md`, `notes/DEV_STATEMENTS.md`, `notes/IDEAS.md`, `notes/EYE_FACTS.md`
and the research map. The substantive held body is **[GATHER_2259](GATHER_2259.md)**, which already reads ESA's alien
script, Baba's hidden text and The Swapper's terminals, and whose Sources table holds most of the bodies named below.
Steps 2144, 2146, 2156, 2161, 2208, 2213, 2222, 2225, 2232, 2235, 2238 and 2262 were checked for overlap.

Bodies **already read in full** and dropped here, named by their S-number:

| Body | Held by | Status |
| --- | --- | --- |
| Teikari, "Environmental Station Alpha – post-release thoughts", 2015-05-22 | S2238-23 (also S2144-8, S2213-7, S2222-11) | ○ re-read for the exact secret-section wording, not counted |
| Steam guide "Alien Language Cypher", 2015-04-26 | S2213-10 | ○ re-read for the Hempuli comment, not counted |
| Steam guides "Comprehensive Postgame Guide", "The 4 Keys", "Alien Language Translation" | S2213-11, -12, -13 | ○ comprehensive guide re-read, not counted |
| Steam guide "Quick+Full Guide" | S2222-6 | not re-read |
| ESA Fandom "Alien Cypher" (one sentence) and "Endings" | S2259-1, S2222-9 | ○ Endings re-read in full, not counted |
| NamuWiki ESA (English mirror) | S2222-24 | ○ not re-read; the live server refused this host (403) |
| Steam "Hidden Cipher Texts // Meaning?" thread, 2013-06-01 | held in DEV_STATEMENTS (October 11 access note) | ○ re-read both pages, not counted |
| The Swapper FAQ thread, 2013 | held in DEV_STATEMENTS | ○ re-read, no Watcher-text statement |
| TV Tropes, ESA and The Swapper | S2259-28, S2259-39 | ○ re-read for the exact lines, not counted |
| GameFAQs, *The Swapper* Log/Message List | S2259-17 | ○ re-read, not counted |
| Wikipedia, ESA and Baba Is You | S2259-23 | not re-read |
| Kloonigames forty release pages | S2259-20 | individual pages re-read here for a different question; a few are counted once as a catalogue sweep |

**The gate passes:** every named place in stages 2–4 is either a held body or has new bodies available (Steam guides,
launch reviews, wiki pages, the maker's game index). The Steam "Hidden Cipher Texts" thread, the 2015 ESA post-mortem and
Baba's hidden-level packs are **screens**, not new sources; Baba is not a pre-2019 game and is left to 2259/2262.

## Stage 2 — Environmental Station Alpha (2015)

**What is documented.** The invented script is an ordinary letter-for-letter substitution of English. The Fandom wiki's
whole article is one sentence — "a made-up language … that must be deciphered by the player to solve puzzles" — and has
no table. The table lives in Steam guides. The 2015-04-26 guide prints it and says: "Thanks to Hempuli for not only
making ESA, but also providing the rune for Z, since I don't think it's used in-game." The maker's developer account
replied on that guide on 2015-04-28: "Way cool!" A 2024 guide for a later Forest keypad shows the script reused as a UI
font: the wrong code prints "DENIED" in alien letters, which leaks A, C, D, E, I, N and S to any reader of the table; the same guide translates the secret ending's alien dialogue, which jokes that "Only a huge nerd could successfully decipher our language".

**How players found it.** The 2015-06-04 "Comprehensive Postgame Guide" gives the route: after the dash upgrade, talk to
the Eagle at 18-02, who gives "the first hint you need to start translating"; then read four letters off the scenery —
"First is M" on diskette artwork at 11-14, `W` on sandstone blocks at 06-15, `Y` on a Temple wall at 27-01, `A` in a
submerged room; type `MWYA` at the Stand; cross the maze; find `ESA` beside a big eyeball; then type `ESA` at the thirteen
signs. "You should see eyes appear when you enter a code correctly." The guide adds that the substitution "isn't terribly
difficult once you've got the partial cipher that the eagle provides" and that "the letters don't change from game [to
game]".

**Hidden English strings, separately.** A 2015-05-05 Steam thread, "I found a thing", documents a secret room reached
through a spike trap; players compare notes on the "George Melons" name and a second hidden message, "That's all folks."
A 2015-05-07 comment says "Hampuli confirmed that it's just an easter egg." TV Tropes lists the name "George Melons" hidden
behind blocks, the "The Reference" room, and a monitor that changes pictures; a 2018 thread asks who George Melons is and
gets the Space Station 13 origin. The Fandom "Endings" page adds ending screens with written jokes ("WOW THAT'S COOL.")
and names three easter-egg rooms ("MEGA SAD", "Nowhere", "Birthday"). These are **hidden text**, but they are names and
jokes, not a code.

**Where the documentation lives.** The dedicated Fandom wiki has 118 pages and only the one-sentence "Alien Cypher" stub;
its "Station Map" page says the map omits "a few hidden rooms". The encyclopaedic record (Wikipedia, launch reviews) does
not mention the script at all; the launch-day Rock Paper Shotgun review (2015-05-01) never mentions an alien language, and
a 2015 8 Bit Horse write-up describes only terminals and logs. The cipher is documented in **player guides and a Korean
wiki**, not in the game's own general record.

**The maker's own words.** The 2015-05-22 post-mortem is the only maker essay on the secret section: "I really really love
those kinds of obscure ARG-ish puzzles that the community has to collaborate on to fully solve … I wanted to make sure
that at least someone would find out about this secret crazy puzzle stuff, and while doing so made it a bit too easy to
get started with it … After realizing this I did rework some of the hints to be a bit more reasonable". It never uses the
words alien, language, glyph, letter or cipher. The maker's statement about the *script* is therefore an **action**, not
an explanation: he supplied a missing glyph to a player's guide and endorsed the guide. The TV Tropes "Word of God" line
says the puzzles were designed "to encourage the playerbase to cooperate to decipher the riddles".

## Stage 3 — The Swapper (2013)

**What is documented.** The game's hidden writing is English. GameFAQs transcribes 23 Logs and 10 Messages from Home as
memos, manifests, diaries, a black-box dump and dated letters. The ten Messages from Home are a hidden side-quest: ten
consoles behind fake walls, cued only by the achievement list; a 2013-06-01 guide documents all ten rooms and calls the
124-orb console "a point of no return". The 54 Watcher entries are one-line English utterances; TV Tropes describes them
as a hive mind and notes that "once you get all 124 orbs and head to the bridge, every Watcher in the station changes its
dialogue after the Astronaut, Chalmers and Dennett merge with the Head Watcher."

**The "cipher" claim and its collapse.** The 2013-06-01 "Hidden Cipher Texts // Meaning?" thread is the only place a
cipher is claimed. Its author says the stones give "a lengthy wodge of text" after 124 orbs, "at least 50 words each", and
"aren't found in the story.en files"; the clue offered is the ordinary Watcher #19 line that recites the alphabet. In the
same thread, other players report that the text **changes every time you walk over the same rock**, that screenshots do
not match, and that it is "probably just garbled text"; a 2017 comment reconstructs it as `random.choice` over a character
set, notes that Z never appears, and concludes "Fun to think there was a hidden message though." No decryption was ever
posted. The 2023 Memory Log guide documents the same state: after the Command cutscene, previously read stones "display
gibberish messages", shown only as an image.

**The authored change is not the display.** A 2013-07-01 thread documents the Watcher log's replacement behaviour: the six
stones 32–37 ("Please...Just...Take...Us...All...Home.") are replaced by entries 38–43 after the head-swap, with readable
English lines ("Hurt, huuurt, HUUURT"; "Something is wrong with who I am. I can't see that dimension"). The memory log
count is 54, and a completionist guide warns that some entries are permanently missable at story beats. So there are two
layers: **authored English entries that change at the merge**, and a **random-character display on the stones after it**.
The 2013 claim conflated them.

**The maker's words.** Tom Jubert, the narrative designer, posted with a developer badge in the 2013-05-31 "Watcher #9"
thread: the Watchers "aren't especially designed with completionists in mind, because at various stages they will change
what they're thinking, and the only way to know this has happened is to regularly check your map … Watchers change when we
need them to change; text logs are positioned where they make sense in the story". He calls it "a conscious decision".
That is a statement about the **authored** changes. No maker statement specifically about the random display was found;
the nearest is a player's paraphrase in the 2013 cipher thread, "One of the developers mentioned yesterday … No hidden
messages there, just an array of strings", whose original post could not be located.

**Where the documentation lives.** TV Tropes and Wikipedia describe the Watchers as telepathic and the logs as documents;
the official press kit (facepalmgames.com) lists "Mystery: Narrative design …", not a cipher. The only extended treatment
of a "cipher" is the 2013 Steam thread, and it ends without a plaintext.

## Stage 4 — Crayon Physics Deluxe (2007–09) and Hempuli's pre-2019 freeware

**Crayon Physics Deluxe.** The prototype was made in five days in June 2007; the Deluxe version (January 2009) added more
levels, a level editor and an online Playground. Wikipedia, the Steam store page, the official crayonphysics.com page, the
Kloonigames release page, the editor tutorial, a 2009 review and a 2009 player review document levels, physics, the editor
and user levels — **no hidden string, alphabet or code**. IGN's cheat page lists exactly one trick: "Teleport to the
Island" (click the island as a level fades in). The official site's "secret key" link is a purchase-key resender. A
SuperCheats page advertising "Secret Buttons for Level Editor" refused this host (403) and is recorded as a refusal; even
its title points to editor shortcuts, not text. The maker's meaning-in-a-game device is *The Divorce* (2008), where the
rules encode the maker's feelings and he explains the mapping in plain language afterwards — the opposite of a hidden
cipher.

**Hempuli's freeware.** The maker's own game index lists his pre-2019 games with one-line descriptions. I read the index
and fifteen individual pages (ESA, FLICKERSTRINGS, SIGNS-READ, MysteeriLuola Trilogy, Where They Once Were, Stumblehill,
Notepad: The Game, Pencil & Paper, Masjin, Mekaaninen Mies, Moustache King Adventure, Beyond the Black Hole, Doooors,
Once in Space HD, Sleepwalker) and swept the rest of the index at title level. No page advertises a secret code, an
invented alphabet or a hidden message. The text-bearing games use real English: *Notepad: The Game* has the player write
text on screen to walk on; *SIGNS-READ* is a one-trick sign puzzle; *Apocalypse Adventure* advertises "2 endings, secret
hidden crystals" — objects. *Pencil & Paper* openly borrows Crayon Physics, which ties the two makers' early work together
without adding a script.

## Stage 5 — the makers' own words

| Case | Statement | Where |
| --- | --- | --- |
| ESA script | **No explanation of the script.** The maker supplied the missing Z rune to a player's guide and replied "Way cool!" on it (2015-04-28). The 2015 post-mortem discusses the puzzle section's difficulty and hints but never the alphabet. | [S2290-35](#sources) (Alien Language Cypher guide, re-read); [S2290-37](#sources) (post-mortem) |
| ESA hidden strings | A player reports "Hampuli confirmed that it's just an easter egg" (2015-05-07); no first-party post found. | [S2290-5](#sources) (I found a thing thread) |
| Swapper text changes | Tom Jubert [developer], 2013-05-31: Watchers "change when we need them to change; text logs are positioned where they make sense in the story"; a conscious choice. | [S2290-17](#sources) (Watcher #9 thread) |
| Swapper "cipher" | **No statement found.** Routes tried: Facepalm's site and 2013 blog (S2235-2/3), Jubert's two post-mortems and dev diary (S2238-49/50/53), Harjola's 2013–21 accounts and talks (S2235-15/18, S2238-35), the 2013 thread, and today's searches for the paraphrase's original post. | dated negatives |
| Crayon | **No hidden text, so no statement.** The only "secret" in Purho's Crayon postmortem is the joke "what's the secret at winning at the IGF" (held at S2238-26). | held |

## Stage 6 — the table

| Game (year, maker) | Hidden text? | Form | How found | Maker statement |
| --- | --- | --- | --- | --- |
| *Environmental Station Alpha* (2015, Teikari) | **Yes, two forms** | A fixed glyph-for-letter substitution of English (journals, riddles, boss name, later UI) **and** hidden English names/jokes in scenery and secret rooms | Eagle's bilingual sentence; four letters read off scenery; type `MWYA`, then `ESA`; community table within four days; hidden strings by wandering and fake walls | Supplied the Z rune to the guide and said "Way cool!"; post-mortem explains the puzzle section's intent and hint rework, never the script; a player reports "just an easter egg" |
| *The Swapper* (2013, Harjola with Jubert) | **Yes, but no encoded message** | English Logs, Messages from Home and 54 Watcher lines behind fake walls; an authored post-merge dialogue change; a random-character stone display | Fake-wall exploration; ten consoles cued by achievements; 124 orbs for the merge; the "cipher" claim was never decrypted | Jubert: the changes are story-driven, "when we need them to change"; no statement on the random display; a player paraphrase says "no hidden messages, just an array of strings" |
| *Crayon Physics Deluxe* (2009; prototype 2007, Purho) | **No** | Levels, physics, level editor, user levels; a teleport trick and a purchase "secret key" | Editor and Playground; cheat page | No hidden text, so none needed; the maker's meaning device is rules plus a plain-language explanation (*The Divorce*) |
| Hempuli's pre-2019 freeware (2002–18, Teikari) | **No** | Text games use real English; secrets are objects/levels | Game index and pages | None |

## Counts

**New bodies read: 34** (▲ S2290-1…-34); **already-credited bodies re-read: 11** (○ S2290-35…-43, -45, -46); **refused routes: 7**
(✕, one row). **Counted information items: 25.** **Unrun ideas: 5.** About twenty further Hempuli game pages were read
at description level and are listed as background without credit. Reading total is in the receipt; it is not padded.

## Sources

▲ = new body counted in this pass. ○ = already credited, re-read as a screen and not counted. ✕ = refused, dated.

| ID | Body, date and locator | What was read |
| --- | --- | --- |
| S2290-1 ▲ | [ESA Steam store page](https://store.steampowered.com/app/350070/Environmental_Station_Alpha/), read 2026-12-07 | The whole "About This Game" text (the 900-character description); keyword check for alien, cipher, language, glyph, hidden. |
| S2290-2 ▲ | [Rock Paper Shotgun, "Wot I Think: Environmental Station Alpha", 2015-05-01](https://www.rockpapershotgun.com/environmental-station-alpha-review) | The whole review (130 stripped lines); keyword check. It stops at 39% and never mentions the postgame or a script. |
| S2290-3 ▲ | [8 Bit Horse, *Environmental Station Alpha*, May 2015](http://8bithorse.blogspot.com/2015/05/environmental-station-alpha.html) | The whole write-up; the terminal/log paragraph and the design notes; keyword check. |
| S2290-4 ▲ | [Michael Rose, *Environmental Station Alpha* review, 2020-06-10](https://iammichaelrose.com/game-reviews/2020/6/10/environmental-station-alpha) | The whole review; the postgame paragraph ("simple cipher translation of an alien language"). |
| S2290-5 ▲ | [Steam discussion, "I found a thing", 2015-05-05, 18 comments](https://steamcommunity.com/app/350070/discussions/0/613957600522833076/) | The first post and all comments; the "George Melons" and "That's all folks" exchange and the "just an easter egg" report. |
| S2290-6 ▲ | [Steam discussion, "Post-post-(post?)-game questions", 2018](https://steamcommunity.com/app/350070/discussions/0/152393186489687928/) | The first post (four endings; asks who George Melons is) and the answer giving the Space Station 13 origin. |
| S2290-7 ▲ | [ESA Fandom, "Station Map"](https://environmental-station-alpha.fandom.com/wiki/Station_Map), wikitext via the wiki API, 2026-12-07 | The whole page; the "barring a few hidden rooms" line and the map features. |
| S2290-8 ▲ | [ESA Fandom, "Endings"](https://environmental-station-alpha.fandom.com/wiki/Endings), wikitext, 2026-12-07 | The whole page; the ending screens with written jokes ("WOW THAT'S COOL.") and the three easter-egg room names. |
| S2290-9 ▲ | [ESA Fandom, "Key"](https://environmental-station-alpha.fandom.com/wiki/Key), wikitext, 2026-12-07 | The whole page: four keys, the Clock Room and the maze. |
| S2290-10 ▲ | [ESA Fandom, "Mwyah"](https://environmental-station-alpha.fandom.com/wiki/Mwyah), wikitext, 2026-12-07 | The whole page: the two fights, the holographics and New Game+. |
| S2290-11 ▲ | [Steam guide, "Memory Log Complete Guide …", posted 2023-09-21, updated 2026](https://steamcommunity.com/sharedfiles/filedetails/?id=3036859746) | Intro, the 54-entry structure, the seven missable warnings, the post-cutscene "gibberish messages" paragraph and the Watcher? #38–51 list. |
| S2290-12 ▲ | [Steam guide, "The Swapper: Hidden Room/Achievement Guide", 2013-06-01](https://steamcommunity.com/sharedfiles/filedetails/?id=149756530) | The whole guide: ten consoles, fake-wall technique, the 124-orb point of no return. |
| S2290-13 ▲ | [Steam guide, "Achievement / Message from Home Guide"](https://steamcommunity.com/sharedfiles/filedetails/?id=149739452) | The whole guide: ten hidden messages as achievement rewards, locations by area. |
| S2290-14 ▲ | [Steam guide, "From I to X / Achievement Guide & spoilerless hints"](https://steamcommunity.com/sharedfiles/filedetails/?id=196319766) | The basics section and all ten room entries: fake walls, "nothing is set completely randomly", the 124-orb cutoff. |
| S2290-15 ▲ | [Steam guide, "The Swapper 124 Orbs Save File"](https://steamcommunity.com/sharedfiles/filedetails/?id=2770067073) | The description and the visible save-file flags (`secret_puzzle24`, `vo_sector3_watchers`, `OrbsCollected|124`). |
| S2290-16 ▲ | [Steam discussion, "Anyone else missing watcher 32-37?", 2013-07-01, 17 comments](https://steamcommunity.com/app/231160/discussions/0/846957366843690216/) | The first post and all comments; the story-file quotes, the replacement behaviour, the 54-Watcher count and the 100% route. |
| S2290-17 ▲ | [Steam discussion, "Watcher #9", 2013-05-30, 6 comments](https://steamcommunity.com/app/231160/discussions/0/846954921842865318/) | The whole thread: the mislabelled-Watcher bug and Tom Jubert's [developer] statement on the text changes. |
| S2290-18 ▲ | [Awkward Mixture, "In The Swapper the Watchers Pay Attention from the Beginning to the End", 2017-08](http://awkwardmixture.blogspot.com/2017/08/in-swapper-watchers-pay-attention-from.html) | The whole essay; the Watcher communication paragraphs and the ending discussion. |
| S2290-19 ▲ | [Universe of Discourse, "On… The Swapper", 2013-06-03](https://universediscourse.wordpress.com/2013/06/03/onthe-swapper) | The whole essay; the "cryptic messages" and ending paragraphs. |
| S2290-20 ▲ | [Crayon Physics Deluxe Steam store page](https://store.steampowered.com/app/26900/Crayon_Physics_Deluxe/) | The whole description and tags; keyword check. |
| S2290-21 ▲ | [Wikipedia, *Crayon Physics Deluxe*](https://en.wikipedia.org/wiki/Crayon_Physics_Deluxe), raw wikitext, 2026-12-07 | The whole article: gameplay, prototype, Deluxe development, platforms, reception. |
| S2290-22 ▲ | [IGN, "Crayon Physics Deluxe Cheats"](https://www.ign.com/wikis/pc-cheats/Crayon_Physics_Deluxe_Cheats), posted 2017-03-13 | The whole page: the one teleport trick; no code or text. |
| S2290-23 ▲ | [Official Crayon Physics Deluxe site](http://www.crayonphysics.com), read 2026-12-07 | The features list, the demo/Steam links and the "old secret key" resender. |
| S2290-24 ▲ | [Kloonigames, "Crayon Physics' Level Editor Tutorial", 2007-09-13](http://www.kloonigames.com/blog/general/crayon-editor-tutorial) | The whole post: editor download, shortcut keys, level format, the maker's note that it is "more a developer tool". |
| S2290-25 ▲ | [Kloonigames, "Crayon Physics" prototype page, 2007-06-01](https://www.kloonigames.com/blog/games/crayon) | The whole post: the five-day prototype, instructions, credits, licence. |
| S2290-26 ▲ | [Rock Paper Shotgun, "Wot I Think: Crayon Physics Deluxe", 2009](https://www.rockpapershotgun.com/wot-i-think-crayon-physics-deluxe) | The whole review; the drawing/physics argument; keyword check for secret, hidden, code. |
| S2290-27 ▲ | [The Outer Hoard, "Crayon Physics Review", 2009-04-10](https://outerhoard.wordpress.com/2009/04/10/crayon-physics-review) | The whole review; levels, islands, drawing solutions; keyword check. |
| S2290-28 ▲ | [The Swapper Steam store page](https://store.steampowered.com/app/231160/The_Swapper/), read 2026-12-07 | The whole description and the pull quotes; keyword check. |
| S2290-29 ▲ | [Hempuli, "Hempuli's games" index](https://www.hempuli.com/gamelist/), read 2026-12-07 | The whole index (71 entries, 2002–2026) and the year/title ordering. |
| S2290-30 ▲ | [Hempuli, *Environmental Station Alpha* page](https://www.hempuli.com/gamelist/index.php?rule=id&ruleid=19) | The description, credits, year and tags. |
| S2290-31 ▲ | [Hempuli, *Notepad: The Game* page](https://www.hempuli.com/gamelist/index.php?rule=id&ruleid=38) | The description: the player writes text on screen to walk on; the title-screen font credit. |
| S2290-32 ▲ | [Hempuli, *SIGNS-READ* page](https://www.hempuli.com/gamelist/index.php?rule=id&ruleid=49) | The description: a one-hour competition game with a one-trick sign gimmick. |
| S2290-33 ▲ | [Hempuli, *Apocalypse Adventure* page](https://www.hempuli.com/gamelist/index.php?rule=id&ruleid=1) | The description: two endings and "secret hidden crystals". |
| S2290-34 ▲ | [Hempuli, *Pencil & Paper* page](https://www.hempuli.com/gamelist/index.php?rule=id&ruleid=62) | The description: a Crayon Physics imitation using the same audio track. |
| S2290-35 ○ | [Steam guide, "Alien Language Cypher", 2015-04-26](https://steamcommunity.com/sharedfiles/filedetails/?id=432988231) | Re-read whole: the table page, the Z-rune thanks, the comments, Hempuli's "Way cool!". Already S2213-10. |
| S2290-36 ○ | [Steam guide, "Comprehensive Postgame Guide", 2015-06-04](https://steamcommunity.com/sharedfiles/filedetails/?id=455408513) | Re-read whole: the eagle, the four scenery letters, `MWYA`, the maze, `ESA` and the thirteen eye-confirmed signs. Already S2213-11. |
| S2290-37 ○ | [Teikari, "Environmental Station Alpha – post-release thoughts", 2015-05-22](https://www.hempuli.com/blog/index.php?rule=id&ruleid=283) | Re-read whole: the secret-puzzle section and the "many eyes" caption; no mention of the alphabet. Already S2238-23. |
| S2290-38 ○ | [Steam discussion, "Hidden Cipher Texts // Meaning?", 2013-06-01, 18 comments, pages 1–2](https://steamcommunity.com/app/231160/discussions/0/846954921890218744/) | Re-read both pages: the claim, the alphabet-recital "clue", the changing-text reports, the screenshots and the 2017 random-character construction. Held in DEV_STATEMENTS. |
| S2290-39 ○ | [TV Tropes, *Environmental Station Alpha*](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/EnvironmentalStationAlpha), read through the 2026-11-09 Wayback capture | Re-read the Easter Egg, Shout-Out, Guide Dang It and Bragging Rights sections: the George Melons and "That's it, folks!" strings, the glitch mode, the eye motif. Already S2259-28. |
| S2290-40 ○ | [TV Tropes, *The Swapper*](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/TheSwapper), read through the 2026-10-29 Wayback capture | Re-read the Watcher and ending entries: the 124-orb dialogue change. Already S2259-39. |
| S2290-41 ○ | [GameFAQs, *The Swapper* Log/Message List](https://gamefaqs.gamespot.com/vita/821408-the-swapper/faqs/72074), 2014-08-05, updated 2015-07-30 | Re-read the 23 Logs and 10 Messages; all English documents. Already S2259-17. |
| S2290-42 ○ | [ESA Fandom, "Alien Cypher"](https://environmental-station-alpha.fandom.com/wiki/Alien_Cypher), wikitext, 2026-12-07 | Re-read the one-sentence stub and the 118-title page list. Already S2259-1. |
| S2290-43 ○ | [Steam discussion, "The Swapper Official FAQ", 2013](https://steamcommunity.com/app/231160/discussions/0/846954921843520167/) | Re-read the developer-badged FAQ; no Watcher-text statement. Held in DEV_STATEMENTS. |
| S2290-45 ○ | [Steam guide, "Alien Language Translation", 2024-02-14, updated 2024-05-26](https://steamcommunity.com/sharedfiles/filedetails/?id=3160223964) | Re-read whole: the 2024 Forest keypad, the DENIED/ACCESS leak, and the full translation of the secret ending's alien dialogue. Already S2213-13. |
| S2290-46 ○ | Tom Jubert, "The Swapper Postmortem – What Went Right", 2013-07-19, and "… What Went Wrong", 2015-06-14, read whole 2026-12-07 | The ending design, the obscurity argument ("Why did we choose not to have a text at the end of the game which explained everything in detail?", "less was more"), the plot-hole policy and the comment thread. No cipher statement. Already S2238-49/-53. |
| S2290-44 ✕ | `supercheats.com/pc/crayonphysicsdeluxe.htm`; `tig.fandom.com/wiki/Crayon_Physics_Deluxe`; `theswapper.fandom.com/wiki/Special:AllPages`; `en.namu.wiki/w/The%20Swapper`; `en.namu.wiki/w/Environmental%20Station%20Alpha`; `forum.speeddemosarchive.com/post/the_swapper_31.html`; `destructoid.com/reviews/review-environmental-station-alpha/` | **Refused 2026-12-07**: SuperCheats 403, TIG Fandom 403, Swapper Fandom 403, NamuWiki 403 (both pages), SSA forum served an Anubis JavaScript challenge, Destructoid 403. All are found-not-read and earn nothing. |

### Read but not counted (background)

These Hempuli pages were read whole at description level but decide nothing about hidden writing: *FLICKERSTRINGS*, *MysteeriLuola Trilogy*, *Where They Once Were*, *Stumblehill*, *Masjin*, *Mekaaninen Mies*, *Moustache King Adventure*, *Beyond the Black Hole*, *Doooors*, *Once in Space HD*, *Sleepwalker*, *It'll End Tonight*, *Cloud Realm*, *Once in Space*, *Grey Room*, *Timerocketxby*, *Paradise Fort*, *Jump, Copy, Paste*, *Church Adventure*, *Officer Alfred*. Their descriptions name puzzles, jam themes, controls and art; none mentions a code, alphabet, hidden message or secret text.

## Information

One passage making one point is one item.

| ID | Source | Short excerpt | Fact and relevance |
| --- | --- | --- | --- |
| F2290-1 | S2290-1 | "the player must uncover secrets"; 0 occurrences of alien, cipher, language or glyph in the 900-character description | ESA's **store layer does not mention the script**. The puzzle is sold as generic secrets, so the player only meets the alphabet in the postgame. |
| F2290-2 | S2290-2 | the launch review stops at 39% and never mentions an alien language | The **launch review surface** did not report the cipher; it is a postgame feature, not part of the game's first impression. |
| F2290-3 | S2290-3 | "Story elements are light – involving a few computer terminals with logs" | A same-year player write-up treats the **base game** as terminals and logs and says nothing about the postgame or a script. |
| F2290-4 | S2290-4 | "requiring simple cipher translation of an alien language" | A 2020 player calls the postgame cipher **simple translation**, matching the guides' fixed-substitution description. |
| F2290-5 | S2290-5 | "the second hidden message (besides the George Melons one)"; "Hampuli confirmed that it's just an easter egg" | ESA contains **hidden English names and jokes** in secret rooms, and a player records maker confirmation that one is "just an easter egg". |
| F2290-6 | S2290-6 | "Who is 'George Melons'? Didn't see that name in the credits…"; answer: a Space Station 13 griefer | The hidden name is **community lore**, found by wandering; the thread documents four endings and the secret rooms but no code. |
| F2290-7 | S2290-7, S2290-8 | "Barring a few hidden rooms"; "WOW THAT'S COOL."; "MEGA SAD, Nowhere, Birthday easter-egg rooms" | The wiki documents **hidden rooms and written joke screens**, not the script; its 118 pages have only the one-sentence "Alien Cypher" stub (held S2259-1). |
| F2290-8 | S2290-11, S2290-38 (○) | "after triggering the cutscene in Command, any Watchers that you previously interacted with will now display gibberish messages"; the guide shows an image; the 2013 thread's later comments report the text changing on every visit, and a 2017 comment reconstructs it as `random.choice` over a character set, noting that Z never appears | A 2023 completionist guide and the 2013 thread's own follow-ups agree that the **post-merge stone display** is gibberish/random, not a text to decode. |
| F2290-9 | S2290-14 | "32-37 … 'Please...Just...Take...Us...All...Home.'"; "41 = It always were he picking using freah- frear- fffrreffer"; 54 watchers | The **authored post-merge entries** are English lines, some deliberately broken; the log count is 54, and 32–37 are replaced by 38+. |
| F2290-10 | S2290-14 | "after triggering the cutscene in Command … the watchers' message will change"; "those 6 watcher rocks has two message text" | The change is **triggered by the head-swap story event**, not by finding a key; the same stone has two authored states. |
| F2290-11 | S2290-10, S2290-12 | ten consoles; "nothing is set completely randomly"; "before activating the last console (which requires all 124 Orbs)" | The Swapper's hidden content is a **ten-room achievement side-quest** of English messages, with a stated point of no return. |
| F2290-12 | S2290-10 | "The rooms are typically accessed through 'fake' walls … the outline of your pending clone will go through the wall" | The hiding is **spatial and visible to the mechanic**: a fake wall is detected by the clone outline, not by a cipher. |
| F2290-13 | S2290-13 | save flags `#prog#secret_puzzle24`, `#prog#vo_sector3_watchers`, `OrbsCollected|124` | The game's own "secret" state is a **progress flag**; even the save-file layer has no cipher key, only story and orb counters. |
| F2290-14 | S2290-16 | "the Watchers communicate with the player whenever he is within their vicinity … thoughts of a Watcher appear" | A 2017 essay reads the Watcher lines as **telepathic English utterances**, not encoded text. |
| F2290-15 | S2290-17 | "skip past the Watcher slabs which impart cryptic messages"; "This mind is dying." | A 2013 essay calls the slabs **cryptic** but quotes them as English; no translation claim. |
| F2290-16 | S2290-18, S2290-19, S2290-20, S2290-21, S2290-22, S2290-23, S2290-26, S2290-27 | the store, Wikipedia, IGN, official site and editor tutorial contain no hidden string or alphabet; IGN's only cheat is "Teleport to the Island"; the official "secret key" is a purchase-key resender | Crayon Physics Deluxe has **no documented hidden writing**; its secrets are a teleport trick, editor shortcuts and user levels. |
| F2290-17 | S2290-25 | "This isn't the game in that YouTube video!"; "my tenth done-in-under-a-week game"; "You can't draw anything else than squares" | The 2007 prototype is a **five-day physics toy** with squares and stars; no text layer. |
| F2290-18 | S2290-29, S2290-30…-34 | 71 index entries; fifteen pages with no secret/code/alphabet advertisement; "secret hidden crystals" in *Apocalypse Adventure* | Hempuli's pre-2019 catalogue has **no advertised hidden text**; the only "secret" is a collectible object. |
| F2290-19 | S2290-31, S2290-32 | "the player writes text on the screen for them to walk on" (*Notepad*); "SIGNS-READ … its gimmick is very much a one-trick pony" | The maker's text games use **real English as a mechanic**, not an invented script; *SIGNS-READ* is about signs, not a cipher. |
| F2290-20 | S2290-34 | *Pencil & Paper* "lift[s] a lot from Petri Purho's Crayon Physics … uses the exact same audio track" | The two makers' early work is **directly linked** by imitation, but the borrowing is mechanics and art, not a script. |
| F2290-21 | S2290-35 (○) | "Thanks to Hempuli … providing the rune for Z"; Hempuli [developer], 2015-04-28: "Way cool!" | The maker **supplied a missing glyph** to a player's guide and endorsed it six days after release: the script was meant to be read, and its table was co-completed by the maker. |
| F2290-22 | S2290-15 | Jubert: "the Watchers … will change what they're thinking … Watchers change when we need them to change; text logs are positioned where they make sense in the story"; "a conscious decision" | The Swapper's text changes are **authored narrative beats**, not a hidden cipher; this is the one direct maker statement in the corner. |

| F2290-23 | S2290-36 (○), S2290-35 (○) | `MWYA` typed at the Stand; `ESA` typed at thirteen signs; the Crown's word "screencap[ped] … and the directions to use later", typed at a wall | The postgame's hidden text is a set of **passwords read off scenery and typed at a fixed spot**, not a ciphertext: the maker hides *words*, and the player's task is to find and type them. |
| F2290-24 | S2290-45 (○) | "Only a huge nerd could successfully decipher our language"; "We will take to the stars and spread the sickest and dopest beats…" | The 2024 guide's **secret-ending dialogue is written in the alien script**, and its joke is aimed at the player who deciphers it. The maker expects the script to be read, and uses it for comedy and full sentences, not only for hints. |

| F2290-25 | S2290-46 (○) | "Why did we choose not to have a text at the end of the game which explained everything in detail? … less was more"; "if what you've got is a bit naff maybe it's better just to let people make up their own minds" | The Swapper's writer **deliberately shipped meaning without an explainer** and says so. This is the makers' clearest rationale for an unexplained hidden content — and it is about *narrative meaning*, not about an enciphered text. |

## Ideas (unrun; each has a prediction and a cost)

None was run. Each predicts something about the published eye glyphs or how they were made; no formula is evaluated at
83, 1,027, the window lengths or the panel counts.

| ID | Hypothesis | Prediction about the published glyphs or the record | Rough cost |
| --- | --- | --- | --- |
| I2290-1 | The makers' one invented script is a **fixed substitution used as a font**, so if the panels are the same kind of object, each mark should have one letter value everywhere. | In the published panels, a mark that appears in more than one body or non-message context (altar, sigil) should carry the same value; a mark whose value changes with position or body would refute the font reading. Check by inventory and position only; no fitting. | 45–60 min, shape inventory |
| I2290-2 | ESA's script is **taught by a crib and completed by the maker**, so a maker-built Eye cipher should have a public crib or a maker-supplied glyph somewhere in the game's own writing (tablets, album rings, altar). | The panel inventory should intersect the rune alphabet already read off the shop/perk altars and the album covers; a disjoint inventory would mean no maker crib and make the "intended cipher" reading harder. Shape-only, no naming. | 45 min, comparison |
| I2290-3 | The Swapper's hidden writing is **English prose behind fake walls**, and its apparent "cipher" is a random display; if the eyes follow that habit, the panels are labels/state and the message is elsewhere. | No stable mark-to-letter mapping should survive across the aligned windows; any readable Eye text should exist as a separate in-game document rather than as a substitution of the panels. A stable mapping refutes the prose model. | 1 h, bookkeeping against the text inventory |
| I2290-4 | Purho's documented device is **meaning in the rules, explained afterwards** (The Divorce), and ESA's eye is a **confirmation lamp**; if the eyes follow this, the eye mark is a state indicator, not a letter. | The same eye mark should function as a confirmation/state in more than one place (as ESA's eye does at the thirteen signs), and a maker note or patch should explain the state; a mark used only inside the message stream would weaken it. | 45 min, reading only |
| I2290-5 | These makers use **text corruption as an ending effect** (ESA's glitch mode; the Swapper's post-merge display), so a degraded eye panel could be an effect rather than a cipher. | If the panels are an effect, the same panel should show different marks at different story states, and the marks should come from a small display set; a static, position-stable panel refutes it. Player reports only; no save files. | 45 min, reading only |

## Found, not read

- **The original developer post paraphrased in the 2013 Swapper thread** ("No hidden messages there, just an array of
  strings"). The paraphrase is in S2290-14's sibling thread; the original could not be located through Steam's own search
  or a web search. It is recorded as a paraphrase, not a quote.
- **SuperCheats "Secret Buttons for Level Editor"** (Crayon): 403. Its title points to editor shortcuts, but the body was
  not read.
- **TIG Fandom's Crayon page**, **The Swapper Fandom**, and both **English NamuWiki** pages: 403. The NamuWiki ESA body
  was already credited at S2222-24 and is not claimed here.
- **The SSA 100% route post** (linked from S2290-14): Anubis challenge, not read.
- **Destructoid's ESA review** (held at S2259-29): the live page returned 403; the held reading stands.
- **The 2024 "Forest" keypad guide** (S2213-13, held) was re-read only for its "DENIED/ACCESS in alien script" sentence;
  it is not counted again.
- **Baba Is You** hidden-level packs and the **ESA 2** record: already closed at 2259 and 2262; not reopened.

## What was not done

No cipher was tested, no key fitted, no score computed, no text counted at 83, 1,027, the window lengths or the panel
counts. No game file, binary, asset, save or executable was opened or downloaded. No Steam client, login, purchase,
post, comment, vote or contact. No page was printed whole into the conversation. No historical source or receipt was
moved, rewritten or regraded. The one 2024 keypad guide and the 2015 post-mortem are re-reads, not new credit.

## Plain summary

I read what the three makers put on screen before Noita. Environmental Station Alpha has a real invented alphabet, but it
is a simple letter-for-letter substitution of English, taught by a bilingual eagle sentence, printed by players four days
after release, and completed by the maker himself with the missing Z rune. Its other hidden writing is English names and
jokes in secret rooms, not a code. The Swapper's "hidden cipher" turns out to be a 2013 player's mistake: the stones show
random characters after the ending, while the authored Watcher lines are English and change at the story's head-swap.
Crayon Physics Deluxe and Hempuli's freeware have no hidden text at all, only a teleport trick, editor shortcuts and
collectible objects. The useful negative is that these makers have never published an unkeyed symbol stream meant to be
decoded: where they invented a script, it came with a crib and a maker's helping hand, and where they hid writing, it was
plain English behind a fake wall.

## Receipts

- Sources, information and ideas: this note.
- Clock, reading/writing split and refusals: [`CHECKPOINTS.md`](../../results/gather_2290_20261207/CHECKPOINTS.md).
- Fetched bodies and extraction scripts: `generated/gather_2290/` (ignored), with a manifest in
  [`MANIFEST.tsv`](../../results/gather_2290_20261207/MANIFEST.tsv).
- Quotations used above: [`QUOTES.tsv`](../../results/gather_2290_20261207/QUOTES.tsv).
