# Gathering 2222 · The makers' earlier games and the development-blog archive

The answer is a negative with one exception. The Noita development blog at `devlog.noitagame.com` is a
**screenshot-and-gif marketing log**, not a design diary: its archived sitemap holds **114 posts from
2017-07-21 to 2019-10-06**, and neither the 114 slugs nor the **39 post bodies** that survive in the
Wayback Machine contain `secret`, `cipher`, `crypt`, `language`, `glyph`, `rune`, `puzzle`, `eye`,
`alphabet`, `symbol`, `encode`, `decode` or `inscription`. The archive is not quite empty of code, though:
the 2019-09-28 launch-thanks post carries a ten-group 5-bit string,
`00010-00001-00011-01011-00111-10010-01111-10101-01110-00100`, which decodes A=1 to **BACKGROUND**; it is
the only encoded string found and it says nothing about the Eyes. The one maker note adjacent to the question is
a 2019-03-16 post in which Arvi Teikari says he implemented "a little word-based magic system" in Noita
after playing Baba Is You, then calls it "super hacky" and says it "probably isn't going to be in the
final game". For the receipt question, Environmental Station Alpha is the documented case: a maker crib,
a per-entry visual receipt (eyes appear), an audio receipt (a chime), and a progress display (the blocks
above the clock room are "in order"), with the full chain publicly written up 43 days after release.
Baba Is You uses the same design grammar but 2213 already recorded it; Crayon Physics Deluxe has no
hidden puzzle, only three style flags and a licence "secret key". No readable Eye text appeared, and
nothing was tested or fitted.

Lane 1, Tier 1, gathering only. Start recorded with `date -u` at **2026-12-01 17:43:23 UTC**. Reading
closed at about 18:25 UTC and writing at about 18:45; see
[CHECKPOINTS.md](../../results/gather_2222_20261201/CHECKPOINTS.md). The measured reading span is
**about 40 minutes, below the task's 120-minute floor**; the shortfall is stated here rather than padded.
No Eye input beyond published text, no glyph work, no measurement, no fit, no cipher trial. The private
Finnish fixture and every historical answer artifact were not read or searched.

## Sources

Bodies were read on 2026-12-01 between 17:44 and 18:25 UTC. A page already credited by an earlier step is
marked ▲ and is not counted again in the Information table; the row records only what the new reading
added. Near-duplicates count once.

| ID | Body and scope actually read |
| --- | --- |
| S2222-1 | Wayback Machine CDX index for `devlog.noitagame.com*` (244 URL keys, `collapse=urlkey`), fetched 2026-12-01; used to find every individually captured post, archive page and pagination page. |
| S2222-2 | Wayback capture of the blog's own [`sitemap1.xml`](https://web.archive.org/web/20221224214513id_/https://devlog.noitagame.com/sitemap1.xml), 2022-12-24: **115 `<loc>` entries**, 114 of them `/post/` URLs, with the site's `lastmod` dates. This is the archive's own scope statement. |
| S2222-3 | The **39 archived post bodies** that carry a `datePublished` value, fetched from their Wayback captures (49 post IDs are individually captured in all; 10 return only a Tumblr shell). Full inventory in [POSTS.tsv](../../results/gather_2222_20261201/POSTS.tsv). |
| S2222-4 | Wayback captures of the blog index `/`, `/archive`, `/page/2`, `/page/3` and the 2017 `/rss` feed, read to check pagination and the landing-page text. The 2025 landing-page capture was also checked. |
| S2222-5 | ▲ Steam guide "Comprehensive Postgame Guide" by Recycle Bin, [`?id=455408513`](https://steamcommunity.com/sharedfiles/filedetails/?id=455408513), posted 2015-06-04, updated 2016-09-22. Re-read in full for this step (367 text lines); already [S2213-11](GATHER_2213.md#sources). |
| S2222-6 | Steam guide "Environmental Station Alpha Quick+Full Guide" by Oymon, [`?id=815227072`](https://steamcommunity.com/sharedfiles/filedetails/?id=815227072), posted 2017-02-13, updated 2018-11-05: 1,039 text lines, read for the postgame chain and the guide's own errors. |
| S2222-7 | Steam discussion "Endings Guide/Documentation/Wiki entry", [`/discussions/0/357284767246911935`](https://steamcommunity.com/app/350070/discussions/0/357284767246911935), opening post 2016-05-01 and its eight replies through 2025-05-29. |
| S2222-8 | ▲ LP Archive, [*Environmental Station Alpha* by Smite](https://lparchive.org/Environmental-Station-Alpha/), index and introduction: began 2015-12-29, ended 2016-04-25, 21 parts, archived 2016-05-24. |
| S2222-9 | ▲ ESA Fandom wiki, ["Endings"](https://environmental-station-alpha.fandom.com/wiki/Endings), read from the Wayback capture of 2023-05-22 (the live page returns a Cloudflare shell). |
| S2222-10 | Destructoid review, [*Environmental Station Alpha*](https://www.destructoid.com/reviews/review-environmental-station-alpha), 2015-04-28, for the release date and the review's description of the cryptography. |
| S2222-11 | ▲ Hempuli, ["Environmental Station Alpha post-release thoughts"](https://www.hempuli.com/blog/index.php?rule=id&ruleid=283), 2015-05-22. Re-read for the release interval and the "pretty much every player stumbles upon the keys" sentence; already [S2213-7](GATHER_2213.md#sources). |
| S2222-12 | Hempuli, ["Monthly update: February 2025"](https://www.hempuli.com/blog/index.php?rule=id&ruleid=654), 2025-02-25: the *Baba Is Quiz* release and its secret ending. |
| S2222-13 | Hempuli, ["Monthly update: April 2025"](https://www.hempuli.com/blog/index.php?rule=id&ruleid=661), 2025-04-27: the Ludum Dare build of *FTEoF* and its "little secret". |
| S2222-14 | ▲ Adventure Gamers, ["Puzzling (Mis)adventures: Volume 4 – Crayon Physics Deluxe"](https://adventuregamers.com/article/puzzling_misadventures_crayon_physics_deluxe_your_doodles_are_bugged), 2011-05-23: the three flags per level and the Playground. |
| S2222-15 | Official [Crayon Physics Deluxe site](http://crayonphysics.com/), front page and FAQ, read 2026-12-01: the "old secret key" resender, 70+ levels, level editor. |
| S2222-16 | Wikipedia, [*Crayon Physics Deluxe*](https://en.wikipedia.org/wiki/Crayon_Physics_Deluxe), read for the 2009 release, the editor and the online Playground. |
| S2222-17 | ▲ Noita Wiki, ["Game Lore"](https://noita.wiki.gg/wiki/Game_Lore) (orb-room glyphs) and ["Lake"](https://noita.wiki.gg/wiki/Lake). Read only to check the bird/Lake continuation; both the creation myth and the lake's contents are already [F2213-48](GATHER_2213.md#information) and [F2186-5](GATHER_2186.md#information). |
| S2222-18 | ▲ Museokeskus Vapriikki, [*Noita – Peli-idean pitkä matka*](https://www.vapriikki.fi/nayttelyt/noita-peli-idean-pitka-matka) and the museum's changing-exhibitions page, read while searching for a Myyrmäki 2023 display photograph; no touring installation photograph returned. |
| S2222-19 | ▲ Steam guide "Baba Is Easy" by astrokid, [`?id=3279757753`](https://steamcommunity.com/sharedfiles/filedetails/?id=3279757753), posted 2024-07-02, updated 2025-06-01: the map-as-level unlock chain stated as a walkthrough. Already covered structurally at [F2213-26](GATHER_2213.md#information)–F2213-30. |
| S2222-20 | ▲ Noita dev log post [`/post/183494230515`](https://devlog.noitagame.com/post/183494230515/inspired-by-our-esadevlogs-recently-released), 2019-03-16, read from its Wayback capture: the word-based magic prototype. |
| S2222-21 | Wayback capture of the blog root of 2019-12-20, which preserves the full 2019-09-28 launch-thanks post including the binary string that the post's own `og:description` omits. The same string appears in the 2020-03-14 root capture. |
| S2222-22 | ▲ Hempuli, three ESA release posts: ["THREE WEEKS"](https://www.hempuli.com/blog/index.php?rule=id&ruleid=278) (2015-04-01), ["New trailer for ESA"](https://www.hempuli.com/blog/index.php?rule=id&ruleid=279) (2015-04-15) and ["Environmental Station Alpha has been released on Steam!"](https://www.hempuli.com/blog/index.php?rule=id&ruleid=280) (2015-04-23). |
| S2222-23 | Steam discussion ["Critique - A game of two halves"](https://steamcommunity.com/app/350070/discussions/0/152393186495609543), opening post 2017-01-01 and its three replies through 2023-11-14. |
| S2222-24 | English NamuWiki, [*Environmental Station Alpha*](https://en.namu.wiki/w/Environmental%20Station%20Alpha), last modified 2026-08-27: the maze/eye route, the five endings and the completion percentages. |
| S2222-25 | Outsider Gaming, ["6 Multi-layered Games With Hidden Content After the Main Story"](https://outsidergaming.com/games-with-hidden-post-game-content), 2025-07-07, the ESA entry. |
| S2222-26 | Steam discussion ["Endings Guide/Documentation/Wiki entry"](https://steamcommunity.com/app/350070/discussions/0/357284767246911935), the 2016-05-01 exchange about the "proper etiquette" maze variation and the upside-down GAME OVER. |
| S2222-27 | Steam discussion ["Postgame - Noob doubts"](https://steamcommunity.com/app/350070/discussions/0/2265817650391002480), 2020-04-29 to 2020-05-04, the live playthrough and its replies. |
| S2222-28 | The 2021–2025 comment block of S2222-5 (Recycle Bin's guide): clewlith 2021-05-31, Nounverber 2021-08-18, BlankSprout 2025-08-17. |
| S2222-29 | ▲ Noita Fandom wiki, ["Game Lore"](https://web.archive.org/web/20210916162130id_/https://noita.fandom.com/wiki/Game_Lore), ["Buried Eye"](https://web.archive.org/web/20211124163231id_/https://noita.fandom.com/wiki/Buried_Eye) and ["Lake"](https://web.archive.org/web/20210731085723id_/https://noita.fandom.com/wiki/Lake), Wayback captures 2021. |
| S2222-30 | ▲ Game Pilgrim, ["Developer Interview: Hempuli Oy"](https://gamepilgrim.com/2019/04/06/developer-interview-hempuli-oy/), 2019-04-06. |
| S2222-31 | Steam news API for Baba Is You (`appid=736260`, 138 items), read for the 2019 and 2021–2022 entries that mention secrets. |

## Information

| ID | Source, read date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2222-1 | S2222-2: the sitemap lists 114 `/post/` URLs; the earliest dated body is 2017-07-21 (post `163249508916`) and the latest is 2019-10-06 (post `188173184396`). | The blog's own archived scope is **July 2017 – October 2019**, not 2014–2021. There is no 2014–2016 post and no 2020–2021 post at this domain. The numbered devlog printouts in the exhibition (#295 of 2014, #1144 of 2019) are therefore **not** this Tumblr; their host remains unidentified. |
| F2222-2 | S2222-2 and S2222-3: 0/114 slugs and 0/39 readable bodies match `secret\|cipher\|crypt\|language\|glyph\|rune\|puzzle\|eye\|alphabet\|symbol\|encode\|decode\|inscription`; one body contains a 5-bit binary string, which the word search cannot see. | A keyword negative over the archive's whole title set and the surviving third of its bodies. It is **not** a claim of no code: F2222-18 records the one encoded string. The remaining 75 posts are title-only, so the bound is "no title and no surviving body", not "no post". |
| F2222-3 | S2222-20, 2019-03-16: "Inspired by our @ESAdevlog's recently released Baba Is You, I (@facepalmgames) implemented a little word-based magic system in #noita. Obviously this is super hacky, captures none of the meta magic in Baba, and probably isn't going to be in the final game!" | The one design-adjacent maker note in the archive, and it is about **words as a game mechanic**, not about the Eyes. It shows cross-pollination from Baba into Noita and a maker hedge about whether a prototype ships. It does not mention a cipher, a panel, or a hidden message. |
| F2222-4 | S2222-1/S2222-3: 49 post IDs are individually captured; 39 yield a body; 10 are Tumblr shells; the other 75 are known only from the sitemap slug and `lastmod`. | Coverage limit for the whole stage. The sitemap's `lastmod` is an edit timestamp, not a publication date, so dates are given only for the 39 bodies that carry `datePublished`. |
| F2222-5 | S2222-10, Destructoid 2015-04-28: "Developer: Arvi Teikari, Roope Mäkinen … Released: April 22, 2015"; S2222-6 and S2222-9 use the same date. | ESA's public release date is **2015-04-22**. Any "how long did the hunt take" claim needs this anchor. |
| F2222-6 | S2222-5's guide metadata and the cypher guide already credited at [S2213-10](GATHER_2213.md#sources): the alien-language cypher was posted **2015-04-26**, four days after release, and its author thanks Hempuli for supplying the rune for Z. | The alphabet stage was public within **four days**. The maker's contribution was one missing glyph, not the whole key. (The Z-rune fact is F2213-20; the four-day interval is new.) |
| F2222-7 | S2222-5: posted 2015-06-04, 43 days after release; it documents the four keys, `MWYA`, the 13 sign locations, the eye blocks, the maze and the third and fourth endings. | The full postgame chain was publicly documented **43 days** after release. "How long the hunt took" has a lower bound (≤43 days to a complete text) and an upper bound (the guide is one player's synthesis, not a dated first solve). |
| F2222-8 | S2222-5: "type the phrase 'MWYA' while on the Stand, and you should hear a chime to indicate that the maze has been unlocked"; "You should see eyes appear when you enter a code correctly"; "if you're having trouble remembering which codes you've entered … make a trip to the room above the clock room. The blocks are in order"; "Now that all the eye blocks are out of the way…". | The maker supplied **three receipt classes**: an audio chime for the four-letter code, a visual eye for each of the 13 sign codes, and a persistent ordered block display above the clock room. The eye receipt itself is [F2213-23](GATHER_2213.md#information); the chime and the progress display are new here. |
| F2222-9 | S2222-9: the maze ending shows "the station … replaced by the all-seeing eye shown all-throughout the game. This ending will always result in a 148% rating." | The eye is also the **ending image and a game-long motif**, and the completion counter gives a numeric receipt (148%, later 201/202% routes in the same wiki). This is motif and bookkeeping, not a code. |
| F2222-10 | S2222-7, 2016-05-01: a player announces a "huge, comprehensive wikia entry" on the endings; Hempuli replies "Wow! Thank you very much for doing this! :)". 2020-08-08 reply: "'proper etiquette' refers to visiting and reading each of the 13 terminals … got killed by the council. Once I went back and actually read each of the 13 hints … (in other words, I was **not locked out of the maze** like some people suspected)." 2020-10-20 reply: "That linked wiki is missing Galactic Bike ending and Empty ending". | The maker publicly **endorsed** the community documentation, and the documentation was still incomplete four years later. The community also misread a death-for-skipping-terminals as a permanent lockout. Both are checkable community errors around a maker-supplied chain. |
| F2222-11 | S2222-8, LP introduction: "We collectively failed to do the puzzle section without a bit of hand-holding from the developer. There were no guides at that point in time to aid us. The zones were eventually patched to be a bit less cryptic." The LP began 2015-12-29. | Even eight months after release, a 100–150-viewer stream failed the chain and needed developer help. The "no guides" sentence is contradicted by S2222-5 (a full text guide since 2015-06-04), so it is a **memory claim**, not a bibliographic fact; the failure itself is the useful part. |
| F2222-12 | S2222-6, guide text and a correction in its comments: the guide says the terminal advises "wait under the symbol that doesn't exist"; a commenter answers that it "actually says 'gaze at the one that is unlike the others'. Stars and the sun are alike, the moon is different." | A second checkable community error: the sun/moon/star terminal was paraphrased into a misleading riddle in a major guide and corrected by a reader. The maker's wording is a comparison ("unlike the others"), not an absence. |
| F2222-13 | S2222-14, 2011-05-23: "You can get up to three flags per level, and netting all three gives you a bonus star … The first flag is given for an Elegant Solution … The second flag is given for an Old School Solution … The final flag is the Awesome Solution, which is surprisingly determined completely via the honor system." | Crayon Physics Deluxe's maker-supplied **confirmation apparatus** is three style flags plus a bonus star: visible, per-level, and partly subjective. It confirms elegance, not a hidden step; it is not a puzzle receipt. |
| F2222-14 | S2222-15: the official site's only "secret" is a "lost secret key" link to `resend_secretkey.php`; S2222-16 confirms 70+ levels, a level editor and an online Playground. | Crayon has **no hidden in-game puzzle or bonus message** in the public record; "secret key" is the purchase credential already recorded at [DEVELOPER_PRIOR_PUZZLES](../../notes/DEVELOPER_PRIOR_PUZZLES_20261025.md). A stated negative, not a thin positive. |
| F2222-15 | S2222-12, 2025-02-25: "It's a very very silly thing and shouldn't be taken seriously. But can you find the secret ending?" S2222-13, 2025-04-27: "The Ludum Dare version adds … and a little secret you can find to 'win' the game." | Hempuli's **current** habit is to hide an optional ending in a small game and advertise it only as a question or a parenthetical, never with instructions. This is a maker statement about design habit, dated 2025, and it is the closest thing found to a general recipe. |
| F2222-16 | S2222-19: the 2024 walkthrough states the unlock as "turn level 09 into BABA and 10 into a FLAG and walk them together"; S2222-17: the orb glyphs' "water bird laid three eggs" and the Lake's island/effigy. | Both are **re-reads**: the Baba map-as-level chain is [F2213-26](GATHER_2213.md#information)–F2213-30, and the bird/egg and Lake text are [F2213-48](GATHER_2213.md#information) and [F2186-5](GATHER_2186.md#information). They are recorded as pointers, not counted again. |
| F2222-17 | S2222-18 and the searches recorded in [ROUTES.md](../../results/gather_2222_20261201/ROUTES.md): Vapriikki's 2021 page and changing-exhibitions list, a Kouvola 2022 query, a Myyrmäki 2023 query, Flickr/Instagram routes already closed at [F2218-63](GATHER_2218.md#information). | **No photograph of the touring Kouvola 2022 or Myyrmäki 2023 display** was found. The only Noita exhibition page with images remains the 2021 Vapriikki page. This is a negative over the routes tried, not a claim that no visitor photograph exists. |
| F2222-18 | S2222-21, 2019-09-28 post: `00010-00001-00011-01011-00111-10010-01111-10101-01110-00100` under the launch-thanks text. Ten groups of five bits, separated by hyphens; read as A=1, B=2 … they give 2-1-3-11-7-18-15-21-14-4 = **B A C K G R O U N D**. | The one encoded maker string in the archive. It is a **plain 5-bit substitution with no key, no delimiter beyond the hyphen and no explanation**; the word is ordinary English and has no stated referent. It is a code of the same elementary kind as a word in binary, posted at Early Access launch, and it is the clearest evidence in this pass that these makers will hide a readable word in a public string without saying so. It does not mention the Eyes and is not evidence about them. |
| F2222-19 | S2222-22, 2015-04-01/15/23: "3 weeks left until the release", "One week left until release", "Wooo! After 3 years of work it's finally here". None mentions a secret, a puzzle or a hidden ending. By contrast S2222-22's sibling post of 2015-10-20 says the update "contains a new area, new bosses, new secrets". | The maker's **launch announcement is silent about the secret postgame**; the secret is named only in later update posts, after players had found the chain. This is a dated maker-channel contrast, not proof of intent. It matches the Noita pattern recorded at [I2213-1](GATHER_2213.md#ideas): Noita counts secrets, ESA announces them after the fact. |
| F2222-20 | S2222-23, 2017-01-01: a player reports "without any external help, I found almost every room, beat all the 'normal' bosses, deciphered the alien language (didn't even know about the eagle, it's not hard to figure out just using the terminal by the stand), unlocked the pillars, found the code for the stand, and beaten the dash maze"; the same post asks, for out-of-order progress, "give them a bone when they complete the middle parts first. A hint on how to start. A reward. Anything." | The maker crib is **optional**: at least one player solved the alphabet from the terminal alone. The same player still asked for a **mid-chain confirmation**, which is the community-side demand that the eye/chime/block receipts answer only at the end of a step. Two years after release, the complaint is about feedback, not about the code. |
| F2222-21 | S2222-24: "The maximum completeness of the game is 203%. The maximum is 103% in the first round. When you enter the second round, your progress will be reset"; the same page calls the maze ending the "Alien Ending" and warns it switches to New Game+. | The 148% figure in F2222-9 is **one ending screen**, not the game's maximum. The completion counter runs to 203% across two rounds; the eye ending is one waypoint. This corrects any reading of 148% as a unique checksum. |
| F2222-22 | S2222-25, 2025-07-07: ESA "looks like a humble retro platformer at first glance but be warned: that's a front … slowly transforms into something closer to a cryptic puzzle game"; the post gives no mechanic, code or step. | A 2025 community writeup confirms the postgame is now part of the game's public reputation, but adds **no apparatus detail**. Recorded as a thin positive, not a new fact about the chain. |
| F2222-23 | S2222-26, 2016-05-01: a reply describes "a variation of the Maze ending as well, if you manage to get there with less than 100% completion rate … the council AGREES with MWYAH, says you didn't follow the 'proper etiquette', and proceeds to kill you on the spot … a game-over screen with the 'GAME OVER' upside-down." | The chain has a **failure receipt**: skipping the 13 terminal hints does not lock the maze, but it changes the ending to a kill and an upside-down GAME OVER. This is the visual counterpart to the success eyes, and it is the fact the 2020 comment (F2222-10) later condenses. |
| F2222-24 | S2222-27, 2020-04-29 to 2020-05-04: a player guesses "I need to find the 14 signs around *all* the station", wonders "why three hints for four keys", and finds the Stand "seemingly inert"; a helper answers "You only need to find three keys before completing the spiky maze" and "The location of the 'stand' is correct." | A live 2020 playthrough shows the **count and sequence confusion** the maker's receipts do not remove: the game numbers clues to 14 while only 13 signs exist, gives three key hints before the fourth key, and gives no visible prompt at the Stand. The receipts confirm a correct entry; they do not announce what to do next. |
| F2222-25 | S2222-28: 2021-05-31 adds the post-2020 "new area" (17-24), the secret map (17-22), the Crown, the Bike and the boss rush; 2021-08-18 corrects the sun/moon terminal (F2222-12); 2025-08-17 reports finding the new area before the intended boss and calls the hint "a real let-down". | The community guide **lagged the game by a year**: the 2015 text did not cover the 2020 content, and the correction arrived in 2021 comments. A late player can also reach a late area early, so the intended sequence is not enforced. Both are bounds on any "the community solved it in order" story. |
| F2222-26 | S2222-29, Game Lore: "The story is also told in pictographs, in the starry cutscene presented when a player boots up the game for the very first time"; the same page's translation begins "The midsummer's loon flew over a swamp and landed at the base of a great tree. The water bird laid three eggs." | The **opening cutscene is the creation myth in pictures**, and the "water bird" of the orb glyphs is the loon. This is the public text behind the 2019 player's "a bird shown in the sky, next an egg" ([F2186-5](GATHER_2186.md#information)); the myth itself is already [F2213-48](GATHER_2213.md#information), so only the cutscene identification is new. |
| F2222-27 | S2222-29, Lake: the island's "large wooden humanoid effigy"; "Filling the cave beneath the effigy with blood will spawn a portal leading to the giant skull in the Desert"; the abandoned hut has "a glyph resembling an Emerald Tablet", and throwing an emerald or stone tablet at it "will open a green portal to a steel chamber within the lake". | A second **object-to-glyph apparatus**: a marked surface plus the matching object opens a portal, with the portal itself as the confirmation. It is a Lake-area mechanic, not a message, and it shows the makers' habit of making a glyph a **lock** rather than a text. |
| F2222-28 | S2222-30, 2019-04-06: "I semi-intentionally left details of what/who/why Baba is vague, since clearly defining that would've felt quite limiting and unnecessary"; "I generally developed the puzzles 'backwards' … reverse-engineered a level that requires using that interaction". | A maker statement of **deliberate vagueness** and interaction-first puzzle design. It bears on a hidden message only as a habit: undefined story details are left for the player, and puzzles are built from a mechanic outward. It is not a statement about Noita or the Eyes. |
| F2222-29 | S2222-31, Baba news: 2019-03-27 "Swapped two secret levels to make certain secret stuff flow better"; 2019-07-01 "There's a new secret thing in the game!"; 2021-11-18 to 2022-02-19 "Secret Clearing" listed among adjusted levels in five patch notes. | Baba's maker register **names and maintains its secrets** for years, including a level called "Secret Clearing" adjusted in 2021–2022. The naming is the opposite of Noita's count-only announcements; it is a per-game trait, not a universal maker habit. |

## Ideas

| ID | Basis | Idea | Rough cost |
| --- | --- | --- | --- |
| I2222-1 | F2222-1, F2218-64 (the devlog printouts) | **The numbered diary's host.** The exhibit's printouts are headed `Devlog #295` (2014) through `#1144` (2019) but the Tumblr holds no post before 2017-07-21. Test whether the numbered entries are (a) a self-hosted diary that was migrated, (b) Kloonigames posts, or (c) an internal document printed only for the show, by matching the one fully legible task list (#295: `Blob reactions… materials.xml`, `Test Arvi's winter biome`) against public changelogs and the ToDiGRA footnotes. A host found would reopen the only maker-prose channel for 2014–2019. | ~1.5 h, public text only. |
| I2222-2 | F2222-8, F2222-13, F2222-15; F2213-23 | **Receipt census.** Tabulate every maker-supplied per-step confirmation across ESA (eye, chime, ordered blocks), Baba (transformed map icons, opened worlds), Crayon (three flags, bonus star) and the 2025 small games (secret ending), and classify each as visual, audio, progress-counter or social. The classification says which receipt classes these makers actually ship; it is bookkeeping, not a test of the Eyes. | ~2 h, published guides and maker posts only. |
| I2222-3 | F2222-3 | **Word-magic provenance.** The 2019-03-16 post says the word-based magic system was "super hacky" and "probably isn't going to be in the final game". Test whether any shipped Noita mechanic maps a *written word* to an effect (spell names, Finnish rune words, tablet text) and whether the final game kept, dropped or transformed the prototype. This bears on the LORE sheet's `KUVAKIRJOITUS KIELI` only as a design-history fact; it does not read the panels. | ~2 h, published build data and wiki only. |
| I2222-4 | F2222-15 | **Question-form announcement check.** Hempuli's 2025 secrets are announced outside the game as a question ("can you find the secret ending?"). Search the 2019–2021 Noita-era maker text for any question-form or count-form announcement attached to a build where the panel assets changed; the absence already recorded at [F2213-28](GATHER_2213.md#information) predicts none, so a hit would be a genuine exception. | ~1 h, dated maker channels only. |
| I2222-5 | F2222-10, F2222-12 | **Guide-error catalogue.** The ESA record has at least three documented community errors around a working chain (lockout myth, missing endings, sun/moon paraphrase). Test whether the Noita Eye community record has the same error types (a permanent-lockout belief, a missing branch, a paraphrase treated as maker wording); a catalogue would tell a future solver which community claims to distrust first. | ~1.5 h, public guides and threads only. |
| I2222-6 | F2222-18 | **Five-bit convention census.** The only encoded devlog string is ten 5-bit groups read A=1, spelling an ordinary English word. Test whether any other public maker string (the devlog, the ESA/Nolla sites, the exhibition labels) uses the same 5-bit A=1 convention, and whether its output words form a list. This is a maker-habit check, not an Eye test; a hit would show the convention is a house style rather than a one-off. | ~1 h, public text only. |

## Five-line summary

The makers' own Noita blog is not a design diary but a screenshot-and-gif marketing log: its archived
sitemap has 114 posts from July 2017 to October 2019, and no title or surviving body mentions secrets,
ciphers, languages, glyphs, eyes or puzzles—though the 2019 launch-thanks post hides a plain 5-bit string
that spells "BACKGROUND". The only adjacent maker note is a March 2019 post in which Arvi Teikari says he
prototyped a word-based magic system in Noita after Baba Is You and expected it not to ship. Environmental
Station Alpha is the documented receipt case: a maker crib, eyes that appear on a correct code, a chime
for the four-letter code, and an ordered block display above the clock room, with the whole chain written
up 43 days after release. Baba Is You repeats the same "rules are the signal" habit but step 2213 had
already mapped it, and Crayon Physics Deluxe has only style flags and a licence "secret key", not a hidden
puzzle. Nothing readable appeared, nothing was tested or fitted, and the touring-display photograph search
returned no new image.

## Already covered

- ESA's chain, the `MWYA` code, the 13 signs (no eighth), the alien alphabet and the eye receipt are
  [F2213-16](GATHER_2213.md#information)–F2213-23 and [F2213-58](GATHER_2213.md#information); S2222-5
  is a re-read that adds the chime, the block display and the guide dates, not a second chain.
- ESA's post-release thoughts, the deliberate ease of entry and the 2018 Steam hints are
  [S2213-7](GATHER_2213.md#sources), [F2213-16](GATHER_2213.md#information) and F2213-17.
- Baba Is You's map-as-level chain, the 2019 guides, the design Q&A and the patch-note register are
  [F2213-26](GATHER_2213.md#information)–F2213-30 and F2213-28; S2222-19 is a later walkthrough of the
  same structure and is not counted.
- The Noita orb-room creation myth ("the water bird laid three eggs") and the Lake's island, effigy and
  Essence of Spirits are [F2213-48](GATHER_2213.md#information) and [F2186-5](GATHER_2186.md#information);
  S2222-17 was read only to check that nothing beyond them was being missed.
- The Crayon "secret key" as a download credential and the absence of a solved Crayon message are
  [DEVELOPER_PRIOR_PUZZLES](../../notes/DEVELOPER_PRIOR_PUZZLES_20261025.md); S2222-14/15 add the flag
  system and the licence resender, not a puzzle.
- Noita's **Buried Eye**, the Teleportatium-filled Holy Mountain eyes and the "real secret" inscription
  are [F2208-66](GATHER_2208.md#information), [F2208-89](GATHER_2208.md#information) and
  [F2213-35](GATHER_2213.md#information); S2222-29 was read only for the opening-cutscene sentence and
  the Lake hut's tablet-glyph portals, which are the two additions here, not a second eye inventory.
- The 2014–2019 devlog printouts as physical objects, and the blog landing page's keyword zero, are
  [F2218-34](GATHER_2218.md#information) and the N inventory; F2222-1 extends the negative from the
  landing page to the whole archived sitemap.

## Found, not read

- **The 75 title-only devlog posts.** They are known from the sitemap slug and `lastmod` only; no Wayback
  capture of the post body exists. The most suggestive titles are
  [`/post/187382049693/three-shall-be-the-number-thou-shalt-count-and`](https://devlog.noitagame.com/post/187382049693/three-shall-be-the-number-thou-shalt-count-and)
  (2019-10, likely a Monty Python line; body captured only as a Tumblr shell) and
  [`/post/178791456803/rituals`](https://devlog.noitagame.com/post/178791456803/rituals). Neither slug
  contains a secret/cipher/eye word, and neither is counted.
- **The numbered 2014–2019 devlog** (`#295`, `#496`, `#973`, `#1144`) seen in the exhibition printouts:
  its host is not `devlog.noitagame.com` and was not identified in this pass.
- **The ESA Fandom "Mwyah", "Signs" and "Underwater Sector" pages** beyond the 2023 "Endings" capture:
  the live wiki is Cloudflare-walled and only a few pages have Wayback captures; the sign wording was
  taken from the Steam guide instead.
- **Hempuli's blog posts older than 2025 on ESA's secret**: the blog index was sampled through eight
  pages and month archives were not enumerated; the 2015 post and the 2025 small-game posts are the only
  ones read for this step.
- **The 2016–2025 ESA Steam discussions other than the endings thread**: not enumerated; one thread with
  the maker's reply and the 2020 corrections was read.
- **Touring-display photographs** at Kouvola 2022 and Myyrmäki 2023: no image found; the routes tried
  are in [ROUTES.md](../../results/gather_2222_20261201/ROUTES.md). The museum's Instagram/Facebook
  remain login-walled and were not fetched.

## Timing and scope

Start 17:43:23 UTC. Stage 0 (two bookkeeping edits) 17:43–17:44. Stage 1 (CDX, sitemap, post captures,
pagination and the 2019 root recovery) 17:44–18:05. Stage 2 (ESA guides, Fandom captures, Steam threads,
LP Archive, Destructoid, Hempuli 2015 posts) 18:05–18:15. Stage 3 (Hempuli 2025 posts, Baba guides and
design interviews, Crayon sources, Baba patch register) 18:15–18:22. Stage 4 (Noita lore, cutscene,
Lake, Buried Eye, touring search) 18:22–18:25. Writing and receipts 18:25–18:45.

**Measured reading time: about 40 minutes** (17:44–18:25), **below the 120-minute floor** and far below
the 180-minute cap. This is a real shortfall, not a claim of completeness. The archive and the relevant
public ESA/Baba/Crayon record are small and were exhausted; the alternative was to reread bodies already
counted or to idle, both of which would have been padding.

Retrieval was polite: two `curl` requests at a time with a generic client name, `sleep` between calls,
no login, no paywall or certificate bypass, no account, no form, no comment. The blog's live host still
fails with `SSL: no alternative certificate subject name matches target host name
'devlog.noitagame.com'`; it was not bypassed, and the Wayback copies were used instead. `nollagames.tumblr.com`
serves a JavaScript "Checking your browser" shell and was not pursued.

What was kept and why: [POSTS.tsv](../../results/gather_2222_20261201/POSTS.tsv) (all 114 sitemap posts
with date-where-known and body-read flag), [QUOTES.tsv](../../results/gather_2222_20261201/QUOTES.tsv)
(every quoted sentence and its URL), [ROUTES.md](../../results/gather_2222_20261201/ROUTES.md) (which URL
returned what, including the closed routes) and [CHECKPOINTS.md](../../results/gather_2222_20261201/CHECKPOINTS.md)
(the clock). All fetched HTML, the 39 post files and the Steam guide bodies were bulk and were deleted
after the counts and quotations were written; nothing outside `results/gather_2222_20261201/` is kept.
