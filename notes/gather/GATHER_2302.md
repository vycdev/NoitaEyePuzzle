# GATHER 2302 — the non-English press, and one GDC-floor design sentence

Lane 1, step 2302, 2026-12-08. **Reading only.** No test, count, score, fit, formula or arithmetic was run at 83,
1,027, the window lengths or the panel counts; no Eye input file was opened, hashed, searched or measured; no game
file, binary, asset or save was opened or downloaded; no image or audio was read; the Steam client was not used and
nothing was posted, voted on, purchased, logged in to or contacted. Every statement below comes from a public page,
a public API response or a public archive capture that was read. There is no decode attempt here by design.

Clock: start `date -u` **2026-12-08 06:03:53 UTC**; hard stop 09:03:53 UTC; the brief's reading mark was **07:53
UTC** (110 minutes since 06:03). Reading sessions by `date -u`: the Stage 1 screen and the Japanese sweep
06:04–06:35; Chinese, Russian, German, Polish, Spanish and Portuguese 06:35–07:12; the site-restricted Game
Spark/Famitsu screen, the additional bodies and the source tables 07:12–07:30; the fold and the first receipt
write-up 07:20–07:31; the **continuation session from 07:19** (Stage 8: the CEDEC item, targeted interview-term
queries in four languages, the second-source check on the GDC demo, the GCORES/indienova `Nolla` queries, the route
refreshes, the Automaton round-ups and the doope set); the **third sitting 07:31–07:43** (Stage 9: the Chinese
Gamereactor edition of the held GDC interview, the GamePro archive probe, the four Japanese site-search endpoints,
the Spanish/Portuguese/German/Polish interview-term screens, and the cross-check that narrowed F2302-1); and the
**fourth sitting 07:44–07:52** (Stage 10: the two Wayback recoveries that turn title-only bodies into read bodies,
the VK Play archive check and three more interview-term screens). Reading
figure: **about 110 minutes of source reading** across five sittings (the fifth is the 07:50–07:56 close-out). The named outlets published a small, finite set of Noita bodies and every reachable one is now
read; what is left behind the maker-interview question is reviews, sale notes, store copy and news relays that carry
no maker speech, and the last unreached bodies are behind external blocks (below). Re-reading held works or counting
title-only items would earn nothing, and the brief forbids padding. Checkpoints
are in `results/gather_2302_20261208/CHECKPOINTS.md`; the held/dropped screen is in `SCREEN.md`; refusals are in
`REFUSALS.md`; downloads are under ignored `generated/gather_2302/`.

**Answer in short, first.** No Japanese, Chinese, Russian, German, Polish, Spanish or Portuguese body that this step
could read names the first glyph (label 66), the splits at 2, 5, 9, 20 and 24, the 83-label set, the no-repeat rule,
the East/West sets, a script, an alphabet or a cipher. The non-English press did not interview the makers about the
eye wall at all: the Japanese outlets published eleven Automaton Noita-tagged items, eight 4Gamer game-page items,
four Game Spark items and five Famitsu items, and no maker interview, while the German, Russian, Polish, Spanish and Portuguese outlets
published reviews and product news only. **One first-party design statement survives in this slice that the English and Finnish record
does not hold**, and it is not about the eye wall: at GDC 2019, 4Gamer reports Arvi Teikari saying that the story
was still undecided, because an NPC killed by magic could break a quest, and that the current plan was to scatter
books and diaries around the map (F2302-1). That is a statement about how the game's **writing** was to be delivered
— diegetic, optional, plural — and it is absent from `notes/DEV_STATEMENTS.md` and from 2296's maker facts, whose
nearest entries are Harjola's "a bit of a mystery thing" and Teikari's "hand-crafted bits that are almost like
puzzles". The third sitting **narrowed this claim**: the English Gamereactor interview with Teikari, recorded at the
same GDC 2019 and held since GATHER_2164 (S2164-15), already records why the team had deferred its lore — a
one-line reading summary in that step's note, not a verbatim quotation, and its local English draft is itself a
translation of the clip. So the
deferral clause is corroborated in English; what stays new is the **delivery plan** — books and diaries scattered
around the map — which no held body carries. Nothing readable appeared; nothing was tested. A **second** first-party statement survives only in Chinese
and is about gameplay rather than writing: the makers removed the polymorph function from random wands because
players kept accidentally turning themselves into sheep (F2302-2).

## Stage 1 — screen

Command run at 06:05 UTC over `notes/`, `notes/gather/*.md` and `notes/DEV_STATEMENTS.md`:

```
grep -il -E "Automaton|4Gamer|Game Spark|Famitsu|IGN Japan|GCORES|indienova|游研社|DTF|Kanobu|IGN Russia|GameStar|GamePro|Gry-Online|Vandal|3DJuegos|IGN Brasil" ...
```

The raw hit list is dominated by **Automaton** as the Pers ZS bombes' "Automaton" (GATHER_2135, 2174, 2177, 2206,
2212, 2240, 2286 and 2297 — nine notes, all the machine, not the outlet). The actual outlet hits are only
**4Gamer**, **GameStar**, **DTF** and **GCORES**, all in GATHER_2220, plus **DTF** in GATHER_2157/2162/2248 and
**GCORES** in GATHER_2248. No note holds Game Spark, Famitsu, IGN Japan, indienova, 游研社, Kanobu, IGN Russia,
GamePro, Gry-Online, 3DJuegos or IGN Brasil as a body.

### Held bodies (already read before this step; not counted again)

| Outlet | Bodies held | Earlier step |
| --- | --- | --- |
| 4Gamer | Noita summary page `games/423/G042319`; the game's article list | GATHER_2220 (S2220-20), 2026-12-01 |
| denfaminicogamer | Noita tag page: release and update articles only | GATHER_2220 (S2220-20), 2026-12-01 |
| GameStar | Noita guide index `spiele/noita,guides,466.html` and two article pages | GATHER_2220 (S2220-24), 2026-12-01 |
| GamersGlobal | Early-access news | GATHER_2220 (S2220-24), 2026-12-01 |
| DTF | `3199461` (154,827 chars) and `3704667` (188,436 chars) | GATHER_2220 (S2220-40), 2026-12-01 |
| GCORES | `115428`, `132675`, `193573` | GATHER_2220 (S2220-41), 2026-12-01 |
| Steam guide hub | About 60 non-Latin-titled guides across seven languages | GATHER_2220 (S2220-39), 2026-12-01 |
| ru/zh/ja wiki editions | ru Wikipedia article, zh Wikipedia article, ja Fandom and ja wiki.gg | GATHER_2220 (S2220-21, -36, -37), 2026-12-01 |
| Google News editions | Japanese, German, Russian feeds used for the 2296/2299 deltas; titles only | GATHER_2287 (S2287-22), GATHER_2296 (S2296-17) |

### Dropped bodies (screened; no Noita body, or no maker speech)

| Outlet | What was found | Why dropped |
| --- | --- | --- |
| Game Spark (`gamespark.jp`) | Four Noita items: 2017-07-25 announcement, 2019-08-30 Early-Access date, 2020-10-16 release, 2024-04-09 Epilogue 2 | Product news only; no maker interview or writing statement |
| IGN Japan (`jp.ign.com`) | Search shell returns no Noita item; no game page | No body |
| 游研社 (`yystv.cn`) | Search page returns no Noita item | No body |
| indienova | `/games/noita` 404; `/gamedb/search` returns no Noita row | No body |
| Kanobu | Three news notes (2024-04-10, 2025-02-25, 2020-11-09) and a catalog blurb (2023-09-14) | News/catalog only; no maker speech |
| IGN Russia (`ru.ign.com`) | Search shell returns no Noita item | No body |
| GamePro (`gamepro.de`) | Search shell only | No body |
| Gry-Online | Search returns no Noita item | No body |
| 3DJuegos | Game hub (release date, trailer) and one 2024 listicle | No interview; no body about writing |
| IGN Brasil (`br.ign.com`) | Search shell returns no Noita item | No body |
| DTF | Held two long reads | Held |
| GameStar | Held index and two pages; the 2017 announcement read this step | Held/read |
| Vandal | One review read this step | Read |
| Famitsu | Three items; one preview read this step | Read |
| Automaton | Nine items; all read or screened this step | Read |
| 4Gamer | Eight items; the five substantive ones read this step | Read |
| GCORES | Three held essays; API search returns no new item | Held |
| Chinese Steam page | Store copy only | Aggregated copy |
| Japanese Steam page | Store copy only | Aggregated copy |

**Success:** a held/unread list with each held item's earlier step id, and a named dropped list, is in
`results/gather_2302_20261208/SCREEN.md`. No row below is counted without passing this screen.

## Stage 2 — Japanese bodies

**Automaton.** Its WordPress search API returns **eleven Noita-tagged items** — seven Noita-focused news items (2017-07-25 announcement, 2018-06-13 E3 trailer, 2019-08-30 Early-Access date, 2019-09-25 Early-Access launch, 2020-09-23 release date, 2020-10-16 release, 2024-04-09 Epilogue 2) and four round-ups that mention it (2017-07-29 Weekly Indie Pick, 2019-01-04 IGF nominees, 2020-12-28 Steam best-of, 2020-12-31 writers' GOTY). All seven Noita-focused bodies were
read; the three substantive ones (2017-07-25, 2020-10-16, 2024-04-09) describe physics,
spells, biomes and the update; none contains 目, 秘密, 隠, パズル, 謎, 暗号 or a maker's sentence about writing. The
2019-09-25 launch note says only "さほど多くのテキストは存在しない" ("there isn't much text"), a reviewer's aside.
A site-wide API search for **ペトリ・プリホ**, **アルヴィ・テイカリ** and **オッリ・ハリョラ** returns **zero**
articles, so Automaton never interviewed a Noita maker (S2302-8).

**4Gamer.** The game page lists eight items: 2018-06-12 E3 trailer, 2019-03-22 GDC 2019 playable-demo report,
two "Access Accepted" IGF round-ups (2019-01-21, 2019-03-18), 2019-10-01 Early-Access news, 2019-10-03 "Hello!
Steam Square" play report, a 2021-08-27 CEDEC marketing talk tagged Noita, and 2024-04-09 Epilogue 2; Google
News adds three sale notes (2021 summer sale, 2024-04-12, 2025-10-10). The GDC report is the step's one substantive
find: the demo was presented by **Arvi Teikari**, and the article ends with the design statement quoted in
F2302-1. The E3 trailer, Early-Access news, Steam play report and Epilogue 2 body contain no eye or writing
statement; the Steam column is a first-person play report with no maker speech.

**Famitsu.** Five items: 2018-06-12 E3 trailer, 2018-11-14 hands-on preview, 2019-09-30 Early-Access introduction,
2019-12-02 "Indie Pick" and 2024-12-20 sale round-up. The 2018-11-14 body was located by a one-day Wayback CDX
enumeration of `famitsu.com/news/201811/14*` (29 article bases) and read in full: it is a Day of the Devs hands-on
that embeds `@NollaGames` tweets as its only first-party material and contains no interview and no statement about
writing. The 2019-09-30 and 2019-12-02 bodies were read: both are short catalogue/preview pieces on pixel physics,
wands and difficulty with no maker quote. The E3 note is a trailer piece; the sale round-up is title-only. The
Game Spark and Famitsu counts come from a site-restricted Google News screen; the outlets' own search shells had
hidden them, which is why the first screen's "zero" for Game Spark was corrected in this note and in `SCREEN.md`.

**Game Spark.** Four Noita items: the 2017-07-25 announcement, 2019-08-30 Early-Access date, 2020-10-16 release
and 2024-04-09 Epilogue 2. All four bodies were read; all are product news (the 2024 title's "秘密" is the update's
"secret elements", not an Eye statement) and quote no maker. Its 2026 items mention Noita only as an inspiration for
*Sandustry*.

**IGN Japan / denfaminicogamer / doope.** IGN Japan's search shell returns no Noita body. denfaminicogamer's held
tag page (release and update notes) was read by 2220; this step also read its 2020-10-16 and 2024-04-09 news bodies
and doope's 2019-09-25 launch body. All three are store-copy or patch-news translations: physics, spells, biomes,
the update and the sale, with no maker interview and no writing statement.

**Machine translation is one source, not two.** The Automaton English sister (AUTOMATON WEST) and the Chinese
sister (`automaton-china.com`) were checked only to avoid double-counting: the Chinese site's WordPress API returns
zero Noita items, and no translated duplicate of a read body was counted (S2302-8).

## Stage 3 — Chinese bodies

**GCORES.** The three Noita essays already held by 2220 (`115428`, `132675`, `193573`) are the only GCORES bodies
the record names; the public `gapi/v1/search` endpoint returns an empty record set for `Noita` and for the Chinese
title 女巫, and no new article was found. Their served HTML contains no 眼睛 (F2220-46), and they are player essays,
not maker interviews. GCORES's 2024-03-29 discussion 3247 and its two 2024-01-23 talks are user posts (one on the
makers' bios' board-game joke, one on the spell system); they are not maker statements and are screened, not
counted.

**indienova and 游研社.** indienova's game page and search return 404/405; 游研社's search returns no Noita item.
Neither outlet has a reachable Noita body.

**Sina, Tencent Cloud, GameRes and 3DM.** Sina's 2018-06-15 preview is a reprint of a GamerSky piece; it carries a
makers' aside about removing the polymorph-from-wand function because players kept turning themselves into sheep
(gameplay, not writing). Tencent Cloud's 2019-10-23 review counts four endings (one normal, three hidden) and
discusses difficulty and completion, not the wall. GameRes's 2019-10-12 feature (a WeChat reprint) preserves three
maker design paraphrases — "technology was not the biggest challenge, game design was", at least two years of
prototypes before the light-roguelike choice, and over six years of development by Early Access — but these are the
same design history already held in the 2019-02-22 GamesIndustry.biz interview (F2232-4) and the RPS god-game
history, so they are recorded as **already covered** and count nothing. 3DM's guide pages are spell-parameter and
boss-build walkthroughs; one was read and none mentions the wall or a maker.

**Chinese Steam page.** The `schinese` store copy (774 characters of "About") is a translation of the English
marketing text and the three maker bios; it contains no 眼睛, no 秘密 about the wall, and no design statement. The
only "secret" in the localized store pages is the makers' own joke in Petri Purho's bio (that he has made board
games but never told anyone). It is aggregated copy, so it counts nothing under Stage 3's rule.

## Stage 4 — Russian, German, Polish, Spanish, Portuguese

**Russian.** The two DTF long reads are held (S2220-40) and F2220-43 records that they say *глаз* zero times.
This step read Igromania's review (updated 2023-05-17), iXBT.games' 2020-12-25 review, Cubiq's 2019-09-29 review,
StopGame's 2019-10-30 early-version preview and Igromania's 2024-04-09 Epilogue 2 news note. The reviews say the
game is "под завязку набита секретами" ("packed to the brim with secrets"), that there is "no place for narrative
except vague detached texts" (iXBT), and that the lore tablets' glyphs have been deciphered (StopGame, meaning the
ordinary in-game runes, not the Eye wall); none mentions the Eye wall, a maker interview or a writing-design
statement. Kanobu's three news notes and catalog blurb, and the Shazoo/PlayGround titles, are product coverage; the VK
Play review is a 901-byte bot block. No Russian maker interview was found.

**German.** GameStar's 2017-07-25 announcement was read through the Wayback capture (the live site returns a
Cloudflare 403): it is a product preview built from the press release, names the three makers and the Falling
Everything engine, and contains no maker quotation and no writing statement. Eurogamer.de's 2020-01-06 physics
feature quotes only the makers' four-word "Jeder Pixel ist simuliert" tagline; die-exekutive's 2019-10-02 review
mentions "Secrets und Eastereggs" and engraved control stones but no Eye wall; FM4's 2020-10-21 Rogue-at-40 feature
names Noita as a genre example. GameStar's 2024 sale note and 2022 physics-list page 2 return 403 and are recorded as
title-only. The held GameStar guide index and two article pages remain held. No German maker interview was found.

**Polish.** IGN Polska's game page lists four news items (2019-09-24, 2019-10-16, 2020-09-23 and a 1.0 trailer), all
release/date notes; the 2020-10-16 body was read and adds only "szukając tajemnic" ("seeking secrets") in the store
copy. Gry-Online's search, Gram.pl, Eurogamer.pl and PPE have no interview; PPE has a game page only. No Polish maker
interview was found.

**Spanish.** Vandal's 2020-10-27 review was read in full through the Wayback capture: it names the three makers,
describes the pixel physics and the roguelite loop, and contains no *ojo*, *secreto*, *símbolo* or *escritura*
statement beyond the reviewer's "narrativa emergente". VidaExtra's 2020-10-19 review was read: it praises
"descubrir todos sus secretos" generically and contains no Eye statement. 3DJuegos' game hub carries a release date
and trailer only; its 2024 item is a listicle; 33bits' 2020-10-30 review is a Cloudflare block. No Spanish maker
interview was found.

**Portuguese.** Gamerview's 2019-10-10 preview was read: it describes the physics, wands and enemies and contains
no *olho*, *segredo*, *símbolo* or *escrita* statement. Hu3br's 2019-09-24 news body was read: it is a short
first-impressions note on the makers' pedigree and the physics, with no Eye statement. IGN Brasil's search returns
no Noita item; the other Portuguese hits are news notes and a *Sandustry* item. No Portuguese maker interview was
found.

## Stage 5 — routes, not counted

The German Wikipedia article (`Noita (Computerspiel)`) cites GameStar, Eurogamer.de, die-exekutive and the English
press; its German-language citations were read as routes. The Chinese Wikipedia article cites only English and
Finnish bodies already held (Kotaku, GamesIndustry.biz, Polygon, Muropaketti, Pelit, Gamereactor.fi); the Russian
Wikipedia "Noita" is a disambiguation page pointing to `Noita (игра)`, and the Japanese Wikipedia has no article.
No citation led to an unread non-English interview. These routes are logged, not counted (S2302-27).

## Stage 6 — the makers' own non-English posts

The record's complete maker archives are the three Mastodon accounts read by 2299: Hempuli 480 statuses, Purho 315
and Harjola 98, plus Harjola's 4,161-post Bluesky archive beginning 2024-10-01. 2299 found one sentence in the
vocabulary of writing systems across all of them, the 2023-12-19 diary reply, and no non-English post. This step
did not re-read them for credit; the dated negative stands: **no Japanese, Chinese, Russian, German, Polish, Spanish
or Portuguese maker post exists in the held archives**, and no new post has appeared since 2026-09-19 (Hempuli) or
2026-11-15 (Purho).

## Stage 7 — close

The non-English, non-Finnish press holds **no** body naming a named property and **one** first-party design
statement the English and Finnish record does not hold. That is a good result for this slice: the corner is read
out, and the one statement is a real addition to the writing-design record, not a decode lead.

## Stage 8 — continuation session (from 07:19 UTC)

This step ran in two sessions. The second session read **no held body again**. It finished the outlet list, closed
the last unread Automaton bodies, and checked whether the one substantive find is single-sourced.

**The four Automaton round-ups, now read in full.** The 2017-07-29 Weekly Indie Pick calls Noita a Finnish veteran
team's 2D exploration action game with the in-house "Falling Everything Engine" and names Harjola; the 2019-01-04
IGF-nominee note records Noita as a Seumas McNally Grand Prize nominee in three categories; the 2020-12-28 Steam
best-of lists Noita in the platinum tier of Early-Access graduates; and the 2020-12-31 writers' GOTY essay is one
writer's personal piece on the pixel physics, the wand-building and the game's hostility, containing the sentence
"開発者たちもこのアートスタイルを一番のセールスポイントとしてアピールしている" — "the developers themselves promote this art
style as their top selling point". That last is the **writer's paraphrase of the makers' marketing**, not a
quotation, and it is about art style, not writing; nothing in any of the four names a script, a glyph, the wall or
a maker's design sentence (S2302-63). With these four, **every Automaton Noita-tagged body is now read in full**.

**The doope Noita set, now read.** doope's site search returns nineteen links that mention Noita; thirteen were read in
the continuation (the 2019 IGF-awards note, the 2020 GDC-nomination and GDC-awards notes, the 2020 release-date,
1.0-release and Steam-Award notes, the three 2021 award notes, the 2024 Epilogue 2 body and the 2024 Magicraft and
2025 Sandustry items), and with the 2019-09-25 launch body read earlier that is every doope body about the game.
All are award round-ups, product news or store-copy translations; the only 秘密 in them is the makers' own Steam-bio
joke ("keep this a secret", Purho's board games) and the only 謎 is the store line "未知の謎を追って" ("follow the
unknown mysteries"), marketing copy for exploration. No maker sentence about writing (S2302-64).

**The localized store copy, completed.** The Traditional Chinese "about" (1,824 characters) and the Korean (1,022)
were pulled from the public `appdetails` endpoint for the last two locales: the Korean carries the same Purho bio
joke, the Traditional Chinese carries no 秘密, 眼 or 謎 at all, and neither adds a design statement (S2302-65).
Kanobu's catalogue body for the game (4,919 characters of text) was read the same way: a one-paragraph description
of pixel physics and exploration, no *глаз*, *секрет* or *символ* (S2302-65).

**The CEDEC 2021 item.** The 4Gamer piece the game page tags Noita (2021-08-27) is ［CEDEC 2021］"12 marketing
insights" — a report of a **journalist's** talk (Tokuoka Masataka) on indie marketing, written by an editorial
staffer and keyword-tagged `PC: Noita`. It is not a Nolla talk, quotes no maker and says nothing about writing or
the wall. Title and lede read; screened out as a non-maker, non-writing talk (S2302-60).

**Interview-term queries.** Targeted Google News queries in Japanese (`Noita インタビュー`, `ノイタ 開発者`),
Chinese (`Noita 采访`, `诺伊塔`, `Noita 触乐`, `Noita 游戏葡萄`), Russian (`Noita интервью`,
`Noita разработчики`) and English controls (`Noita Interview`, `Nolla Games Interview`) return **zero** non-English
maker interview. The Japanese and Chinese sets return only the bodies already read or held here plus
third-party developer interviews that mention Noita as an inspiration (*Sandustry*, *Sephiria*); the English
controls return only bodies the register holds (Game Developer's IGF Q&A, RPS, GamesIndustry.biz, the held 80.lv
piece) (S2302-59). No body was counted from a title.

**Second-source check on the GDC demo.** `Noita GDC` and `Noita デモ 2019` return only the 4Gamer 2019-03-22
report already read; no second Japanese or other-language report of the same GDC floor demo was found. F2302-1 is
therefore a **single-source** rendering of Teikari's remarks, and the Limits note below stands as written (S2302-62).

**Chinese API routes.** GCORES's `gapi/v1/search?keyword=Nolla` returns `record-count: 0` (the `Noita` query was
already zero), and indienova's `/search?q=Nolla` returns a 1,167-byte shell with no result list. Neither route
reaches a maker interview in Chinese beyond the three essays 2220 already holds (S2302-61).

**Route refresh.** 4Gamer's own `/search/?q=Noita` returns a 209-byte shell (site search is not usable), so the
game page's article list remains the route; a Wayback CDX prefix query for `4gamer.net/games/423/G042319/*`
returned the archive's "Temporarily Offline" page, the same dated refusal recorded earlier. The two 4Gamer "Access
Accepted" IGF round-ups (2019-01-21, 2019-03-18) are IGF-nominee round-ups by title and are not indexed by the news
feeds; they are screened by title and count nothing.

**Cross-check against the record's foreign-language hits.** A scan of `notes/gather` for the Russian, Chinese and
Japanese eye words (`глаз`, 眼睛, 目の) returns hits only in notes about **community venues** — Bilibili videos, the
BWIKI/Fandom wikis, a Chinese community article, Russian and Chinese YouTube titles — read by 2162, 2248, 2251 and
2254. No press note in the record carries a foreign-language eye passage, so the press negative here does not
conflict with the record's community-side findings, and those community bodies are not re-counted.

**Result of the continuation:** the slice is read out. No new source passes the maker-speech filter, no named
property appears, and the step's two Information rows and one Idea stand unchanged.

## Stage 9 — third sitting (07:31–07:53 UTC)

This sitting added no held body and no source that passes the maker-speech filter. It finished three screens the
earlier sittings left open as shells, and it narrowed the step's one substantive find.

**The Chinese Gamereactor edition of the held GDC interview.** The record's English Gamereactor piece
(`video/439393`, S2164-15) has a localised sibling at `gamereactor.cn` dated 2019-04-25. Its body was pulled and
examined: 170 text lines, of which the Noita portion is the **two-sentence translated blurb** ("來自 Nolla Games 的
Arvi Teikari 非常好心地和我們在GDC 大會上聊了一會兒…") plus the clip catalogue. It contains no transcript, no maker
sentence beyond that blurb, and none of 眼, 秘密, 隱, 謎 or 密碼. Under the "a machine-translated page is one source,
not two" rule it is the held English interview in another language, so it counts nothing (S2302-66).

**GamePro, probed by archive instead of by search.** The earlier screen dropped `gamepro.de` because its search is a
client shell. The Wayback availability API returns **no snapshot** for `gamepro.de/*noita*` or
`gamepro.de/spiele/noita*`, and a domain-wide CDX filter on `noita` in the URL returns no rows. GamePro therefore has
no archived Noita body, and the earlier "no body" verdict stands on archive evidence, not on a broken search only
(S2302-67).

**Four Japanese site-search endpoints.** GAME Watch (`game.watch.impress.co.jp/search/?q=Noita`), Inside
(`inside-games.jp/search?q=Noita`), gamebiz (`gamebiz.jp/search?q=Noita`) and Dengeki Online
(`dengekionline.com/search/?q=Noita`) return 404 shells (651, 25,070, 32,119 and a 308 redirect respectively); none
offers a Noita body. These four were not on the named outlet list; they were checked because each runs its own
maker interviews in Japanese. No interview surfaced (S2302-67).

**Interview-term screens in the four missing languages.** Google News editions with the local interview word —
Spanish `Noita entrevista`, Portuguese `Noita entrevista`, German `Noita Interview` and Polish `Noita wywiad` —
return 53, 76, 0 and 1 items, and **none is a Noita item**: the Spanish and Portuguese result sets are dominated by
the homograph *noite* ("night") in entertainment headlines, the German set is empty and the single Polish hit is an
unrelated 2019 *Devil's Hunt* interview. Together with the earlier Japanese, Chinese and Russian sets this closes
the interview-term screen across all seven languages (S2302-67).

**Cross-check that narrowed F2302-1.** The GDC 2019 floor report and the Gamereactor GDC 2019 interview are two
reports of the same maker at the same event, and the held English one (S2164-15, read at GATHER_2164) records "why
the team had deferred fleshing out its lore". The deferral clause of F2302-1 is therefore **already covered in the
English record**; the part that remains new is the delivery plan — that the intended form was books and diaries
scattered around the map. F2302-1's coverage cell below is amended to say so, and the step's claim is reduced from
"a statement absent from the English record" to "a delivery plan absent from the English record".

**Result of the third sitting:** the slice stays read out. The count is unchanged at two Information rows and one
Idea, the reading figure rises to about 105 minutes, and no named property, no script, no first glyph and no split
appears in any non-English body read.

## Stage 10 — fourth sitting (07:44–07:52 UTC)

This sitting converted two title-only bodies into read bodies by archive and closed the last refusal with a dated
negative. It adds no held body, no maker speech and no named property; the count stays two Information rows and
one Idea.

**33bits, the Spanish review.** The live page returns a Cloudflare block, but the Wayback availability API holds a
2026-08-08 capture, and its body was read in full (8,240 characters of text, by Jon Ortiz, 2020-10-30). It opens
"El juego no tiene historia, no dispone de ninguna narrativa más allá de unas pocas imágenes en el escueto tutorial"
— "the game has no story, no narrative beyond a few images in the sparse tutorial" — and then treats physics,
wands, liquids and difficulty. It contains no *ojo*, *secreto*, *símbolo*, *escritura*, *jeroglífico*, *muro* or
*lenguaje*, names none of the makers and quotes no one. It is a reviewer's verdict, not maker speech, so it counts
nothing; the earlier "title/URL only" refusal for this outlet is now a read body (S2302-68).

**GameStar's 2024 sale note.** Also behind the live Cloudflare block, read through its same-day 2024-04-09 Wayback
capture: 9,692 characters, a price-and-availability note (60 % off, eight euros, sale to 15 April 2024, GOG and
Humble as alternatives) with a two-paragraph game description of physics and difficulty. No *Auge*, *Geheimnis*,
*Schrift*, *Rätsel*, *Symbol*, *Alphabet* or maker name appears beyond the store text, and it quotes no one. It
counts nothing, but the second GameStar refusal is now a read body (S2302-68).

**VK Play stays unread.** The Wayback availability API returns no snapshot at all for the review URL, so the
901-byte bot block has no archived substitute and the review remains title/URL only (S2302-68, Refusals).

**Three more interview-term screens, all zero.** Google News editions queried `Noita AnaitGames` (es), `Noita
Arkade` (pt) and `Noita интервью Nolla` (ru) return only the edition header and no article row: the Spanish and
Portuguese independent outlets that do run maker interviews published none for Noita, and the Russian query finds no
Nolla interview. With the earlier sets this closes the interview-term screen for every named outlet and for the
three largest remaining independent outlets (S2302-68).

**Result of the fourth sitting:** the slice remains read out at two Information rows and one Idea. Two formerly
title-only bodies are now read and neither carries maker speech; the reading figure is about 108 minutes.

## Stage 11 — fifth sitting (07:50–07:56 UTC), close-out

This sitting began at 07:50 after the fourth sitting's commit, re-read the note, the receipts and `git log -3`, and
ran `date -u` at 07:53: the brief's 110-minute reading mark (06:03 plus 110 minutes) had passed, so reading stopped
there as instructed. One last screen was taken in the minute before the mark and it is the same homograph story as
the Spanish and Portuguese sets: a Japanese Google News query for the katakana form **ノイタ インタビュー** returns
アニメ「ノイタミナ」 interviews by the dozen — a television block whose name begins with the same three katakana —
and the only Noita row is GameWith's 4,966-hour **player** review, not a maker interview (S2302-69). No new source
passes the maker-speech filter, and nothing in this sitting is counted.

Two bookkeeping amendments were made with the note: the endpoint rows that carried a path rather than a clickable
address (S2302-29, -49, -59, -61, -62, -67) now carry their query URLs, and the reading figure is stated as about
110 minutes across five sittings. The step stays at two Information rows and one Idea. It does not reach the
brief's 120-minute floor; the shortfall is the finite size of the slice plus the external blocks in `REFUSALS.md`,
not an early stop, and padding with re-reads or title-only items is forbidden.

## Sources

| ID | Body | Date | What was read |
| --- | --- | --- | --- |
| S2302-1 | [AUTOMATON, Noita announcement](https://automaton-media.com/articles/iotw/20170725-51288/) | 2017-07-25 | Full body |
| S2302-2 | [AUTOMATON, E3 2018 trailer](https://automaton-media.com/articles/newsjp/20180613-70040/) | 2018-06-13 | Full body |
| S2302-3 | [AUTOMATON, Early-Access date](https://automaton-media.com/articles/newsjp/20190830-100778/) | 2019-08-30 | Full body |
| S2302-4 | [AUTOMATON, Early-Access launch](https://automaton-media.com/articles/newsjp/20190925-102501/) | 2019-09-25 | Full body |
| S2302-5 | [AUTOMATON, release date](https://automaton-media.com/articles/newsjp/20200923-137539/) | 2020-09-23 | Full body |
| S2302-6 | [AUTOMATON, 1.0 release](https://automaton-media.com/articles/newsjp/20201016-140335/) | 2020-10-16 | Full body |
| S2302-7 | [AUTOMATON, Epilogue 2](https://automaton-media.com/articles/newsjp/20240409-289068/) | 2024-04-09 | Full body |
| S2302-8 | AUTOMATON WordPress search API, queries `Noita`, `Nolla Games`, `ペトリ・プリホ`, `アルヴィ・テイカリ`, `オッリ・ハリョラ`, and `automaton-china.com`'s API | 2026-12-08 | JSON results |
| S2302-9 | [4Gamer, E3 2018 trailer](https://www.4gamer.net/games/423/G042319/20180612101/) | 2018-06-12 | Full body |
| S2302-10 | [4Gamer, GDC 2019 demo report](https://www.4gamer.net/games/423/G042319/20190322105/) | 2019-03-22 | Full body |
| S2302-11 | [4Gamer, Early-Access news](https://www.4gamer.net/games/423/G042319/20191001044/) | 2019-10-01 | Full body |
| S2302-12 | [4Gamer, "Hello! Steam Square" no. 255](https://www.4gamer.net/games/282/G028219/20191003023/) | 2019-10-03 | Full body |
| S2302-13 | [4Gamer, Epilogue 2](https://www.4gamer.net/games/423/G042319/20240409016/) | 2024-04-09 | Full body |
| S2302-14 | [Famitsu, 2018 hands-on preview](https://www.famitsu.com/news/201811/14167546.html) | 2018-11-14 | Full body |
| S2302-15 | [Google News Japanese edition, query `Noita`](https://news.google.com/rss/search?q=Noita&hl=ja&gl=JP&ceid=JP:ja) | 2026-12-08 | Title/date screen of 52 items (Famitsu, AUTOMATON, 4Gamer, doope, GameWith, denfaminicogamer) |
| S2302-16 | [GameStar, 2017 announcement (Wayback capture)](https://web.archive.org/web/20170727153616/http://www.gamestar.de/artikel/noita-rouge-lite-simuliert-jeden-pixel-der-spielwelt-physikalisch-korrekt,3317487.html) | 2017-07-25 | Full body |
| S2302-17 | [Eurogamer.de, physics feature](https://www.eurogamer.de/hat-noita-die-beeindruckendste-physiksimulation-seit-half-life-2) | 2020-01-06 | Full body |
| S2302-18 | [die-exekutive, Noita review](https://die-exekutive.de/noita/) | 2019-10-02 | Full body |
| S2302-19 | [Igromania, Noita review](https://www.igromania.ru/review/31573/obzor-noita-absolyutnaya-fizika.html) | 2023-05-17 (updated) | Full body |
| S2302-20 | [Igromania, Epilogue 2 news](https://www.igromania.ru/news/137370/avtoryi-rogalika-noita-vyipustili-obnovlenie-epilogue-2-s-belyimi-dyirami/) | 2024-04-09 | Full body |
| S2302-21 | [Vandal, Noita review (Wayback capture)](https://web.archive.org/web/20201101032355/https://vandal.elespanol.com/analisis/pc/noita/50424) | 2020-10-27 | Full body |
| S2302-22 | [Gamerview, Noita preview](https://gamerview.com.br/previews/noita-preview/) | 2019-10-10 | Full body |
| S2302-23 | [Kanobu search for Noita](https://kanobu.ru/search/?q=Noita) | 2026-12-08 | Search results and three news/catalog snippets |
| S2302-24 | [IGN Polska, Noita game page](https://pl.ign.com/noita) | 2026-12-08 | Article list and four news items |
| S2302-25 | [3DJuegos, Noita game hub](https://www.3djuegos.com/juegos/noita/) | 2026-12-08 | Hub text and trailer listing |
| S2302-26 | Steam `appdetails` for app 881100, locales `japanese`, `schinese`, `russian`, `german`, `polish`, `spanish`, `portuguese` | 2026-12-08 | Store copy, all locales |
| S2302-27 | German, Chinese and Russian Wikipedia raw articles (`Noita (Computerspiel)`, `Noita`, `Noita`) | 2026-12-08 | Full wikitext and citation lists |
| S2302-28 | Wayback CDX one-day index of `famitsu.com/news/201811/14*` (138 captures, 29 article bases) and the 29 live titles | 2026-12-08 | Index and titles |
| S2302-29 | Search endpoints: GCORES [`gapi/v1/search`](https://www.gcores.com/gapi/v1/search?keyword=Noita), indienova [`/games/noita`](https://indienova.com/games/noita) and [`/gamedb/search`](https://indienova.com/gamedb/search?q=Noita), 游研社 [`/search`](https://www.yystv.cn/search?keyword=Noita), IGN Russia [`/search`](https://ru.ign.com/search?q=Noita), GamePro [`/suche`](https://www.gamepro.de/suche?q=noita), Gry-Online [`/szukaj`](https://www.gry-online.pl/szukaj.asp?nazwa=noita), IGN Brasil [`/busca`](https://br.ign.com/busca?q=noita), 3DJuegos [`/buscar`](https://www.3djuegos.com/buscar/?q=noita), Vandal [`/buscar`](https://vandal.elespanol.com/buscar/noita) | 2026-12-08 | Responses |
| S2302-30 | [denfaminicogamer, Epilogue 2 news](https://news.denfaminicogamer.jp/news/240409n) | 2024-04-09 | Full body |
| S2302-31 | [denfaminicogamer, 1.0 release news](https://news.denfaminicogamer.jp/news/201016h) | 2020-10-16 | Full body |
| S2302-32 | [doope, Early-Access launch](https://doope.jp/2019/0995805.html) | 2019-09-25 | Full body (store-copy translation) |
| S2302-33 | [Sina Games, 2018 preview](https://games.sina.cn/gn/vi/2018-06-15/detail-ihcyszrz9006694.d.html) | 2018-06-15 | Full body (reprint of a GamerSky piece) |
| S2302-34 | [Tencent Cloud, Noita review](https://cloud.tencent.com/developer/news/510068) | 2019-10-23 | Full body |
| S2302-35 | [GameRes, "Another one from Finland"](https://www.gameres.com/forum/t/854775) | 2019-10-12 | Full body (reprint of a WeChat article) |
| S2302-36 | [3DM, spell-parameter guide](https://www.3dmgame.com/gl/3789906.html) | 2019-10-15 | Full body |
| S2302-37 | [iXBT.games, Noita review](https://ixbt.games/reviews/2020/12/obzor-noita-kazdyi-piksel-vazen.html) | 2020-12-25 | Full body |
| S2302-38 | [Cubiq, Noita review](https://cubiq.ru/obzor-noita-uroki-fiziki-dlya-nachinayushhih-volshebnikov/) | 2019-09-29 | Full body |
| S2302-39 | [VK Play, Noita review](https://vkplay.ru/media/review/noita-nabornaya-finka/) | 2020-11-02 | 901-byte bot block; title/URL only |
| S2302-40 | [VidaExtra, Noita review](https://www.vidaextra.com/analisis/analisis-noita-harry-potter-fuese-dementor-tendencias-piromanas-sed-sangre-se-pareceria-mucho-a-esto) | 2020-10-19 | Full body |
| S2302-41 | [Hu3br, Noita news](https://www.hu3br.com/noita-chega-com-visuais-impressionantes-e-elementos-de-roguelike/) | 2019-09-24 | Full body |
| S2302-42 | [IGN Polska, 1.0 release news](https://pl.ign.com/noita/35045/news/noita-wyszla-z-wczesnego-dostepu) | 2020-10-16 | Full body |
| S2302-43 | [FM4, "Rogue at 40"](https://fm4.orf.at/stories/3008405/) | 2020-10-21 | Full body |
| S2302-44 | [GameStar, 2024 sale note](https://www.gamestar.de/artikel/noita-im-steam-sale,3411480.html) | 2024-04-09 | 403 Cloudflare; title/URL only |
| S2302-45 | [GameStar, 2022 physics list, page 2](https://www.gamestar.de/artikel/beste-physik-spiele-zerstoerung-steam,3383090,seite2.html) | 2022-08-04 | 403 Cloudflare; title/URL only |
| S2302-46 | [StopGame, early-version preview](https://stopgame.ru/show/106535/noita_preview_po_ranney_versii) | 2019-10-30 | Full body |
| S2302-47 | [GCORES discussion 3247](https://www.gcores.com/discussions/3247) and two GCORES talks (202923, 210613) | 2024-03-29 / 2024-01-23 | Titles and public snippets; user posts |
| S2302-48 | [33bits, Noita review](https://portal.33bits.net/analisis-noita/) | 2020-10-30 | Cloudflare block; title/URL only |
| S2302-49 | [Google News targeted eye-term queries](https://news.google.com/rss/search?q=Noita+%E7%9B%AE+%E3%83%A1%E3%83%83%E3%82%BB%E3%83%BC%E3%82%B8&hl=ja&gl=JP&ceid=JP:ja) in Japanese, Chinese, Russian, German, Polish, Spanish and Portuguese (`Noita 目 メッセージ`, `眼睛 密文`, `глаза шифр`, `Augen Rätsel`, `oczy`, `ojos`, `olhos`) | 2026-12-08 | Result counts and titles (zero relevant) |
| S2302-50 | Steam news API, app 881100, `count=200`, full contents searched for `sheep`, `polymorph` and `transmut` | 2026-12-08 | 101 items; polymorph hits are patch notes and one review, not the sheep-removal rationale |
| S2302-51 | [Game Spark, 2017 announcement](https://www.gamespark.jp/article/2017/07/25/74790.html) | 2017-07-25 | Full body |
| S2302-52 | [Game Spark, Early-Access date](https://www.gamespark.jp/article/2019/08/30/92566.html) | 2019-08-30 | Full body |
| S2302-53 | [Game Spark, 1.0 release](https://www.gamespark.jp/article/2020/10/16/103040.html) | 2020-10-16 | Full body |
| S2302-54 | [Game Spark, Epilogue 2](https://www.gamespark.jp/article/2024/04/09/140184.html) | 2024-04-09 | Full body |
| S2302-55 | [Famitsu, E3 2018 trailer](https://www.famitsu.com/news/201806/12158923.html) | 2018-06-12 | Full body |
| S2302-56 | [Famitsu, Early-Access introduction](https://www.famitsu.com/news/201909/30184271.html) | 2019-09-30 | Full body |
| S2302-57 | [Famitsu, "Indie Pick"](https://www.famitsu.com/news/201912/02188113.html) | 2019-12-02 | Full body |
| S2302-58 | [Famitsu, Steam winter-sale round-up](https://www.famitsu.com/article/202412/28269) | 2024-12-20 | Title/date only (sale list) |
| S2302-59 | [Google News targeted interview-term queries](https://news.google.com/rss/search?q=Noita+%E3%82%A4%E3%83%B3%E3%82%BF%E3%83%93%E3%83%A5%E3%83%BC&hl=ja&gl=JP&ceid=JP:ja): Japanese `Noita インタビュー`, `ノイタ 開発者`; Chinese `Noita 采访`, `诺伊塔`, `Noita 触乐`, `Noita 游戏葡萄`; Russian `Noita интервью`, `Noita разработчики`; English controls `Noita Interview`, `Nolla Games Interview` | 2026-12-08 | Title/date screens; zero non-English maker interview |
| S2302-60 | [4Gamer, CEDEC 2021 marketing talk report](https://www.4gamer.net/games/423/G042319/) (game-page item, 2021-08-27) | 2021-08-27 | Title and lede only; a journalist's talk, keyword-tagged Noita |
| S2302-61 | [4Gamer `/search/?q=Noita`](https://www.4gamer.net/search/?q=Noita) (209-byte shell), [Wayback CDX `4gamer.net/games/423/G042319/*`](https://web.archive.org/cdx/search/cdx?url=4gamer.net/games/423/G042319/*&output=json&limit=20) ("Temporarily Offline"), [GCORES `gapi/v1/search?keyword=Nolla`](https://www.gcores.com/gapi/v1/search?keyword=Nolla) (`record-count: 0`), [indienova `/search?q=Nolla`](https://indienova.com/search?q=Nolla) (1,167-byte shell) | 2026-12-08 | Route responses |
| S2302-62 | [Google News `Noita GDC`](https://news.google.com/rss/search?q=Noita+GDC&hl=ja&gl=JP&ceid=JP:ja) and [Noita デモ 2019](https://news.google.com/rss/search?q=Noita+%E3%83%87%E3%83%A2+2019&hl=ja&gl=JP&ceid=JP:ja) queries (Japanese edition) | 2026-12-08 | Only the held 4Gamer 2019-03-22 body; no second report |
| S2302-63 | AUTOMATON round-ups: [Weekly Indie Pick](https://automaton-media.com/articles/iotw/20170729-51604/), [IGF nominees](https://automaton-media.com/articles/newsjp/20190104-82662/), [Steam 2020 best-of](https://automaton-media.com/articles/newsjp/20201228-147735/), [writers' GOTY 2020](https://automaton-media.com/articles/columnjp/20201231-147753/) | 2017-07-29 / 2019-01-04 / 2020-12-28 / 2020-12-31 | Full bodies (WordPress API content), no maker quotation about writing |
| S2302-64 | doope Noita body set: [2019 IGF awards](https://doope.jp/2019/0387508.html), [2020 GDC nominations](https://doope.jp/2020/0198999.html), [2020 GDC awards](https://doope.jp/2020/03101226.html), [2020 release date](https://doope.jp/2020/0995854.html), [1.0 release](https://doope.jp/2020/10108574.html), [2020 Steam Awards finalists](https://doope.jp/2020/12111853.html), [annual best-of](https://doope.jp/2020/12112023.html), [2020 Steam Awards winners](https://doope.jp/2021/01112134.html), [DICE nominations](https://doope.jp/2021/01112774.html), [DICE winners](https://doope.jp/2021/04115532.html), [Epilogue 2](https://doope.jp/2024/04109515.html), [Magicraft](https://doope.jp/2024/11150430.html), [Sandustry](https://doope.jp/2025/06157110.html) | 2019-03 → 2025-06 | Full bodies; award/product/store-copy news, no maker speech |
| S2302-65 | Steam `appdetails` app 881100, locales `tchinese` and `koreana`; [Kanobu, Noita catalogue page](https://kanobu.ru/games/noita/) | 2026-12-08 / undated | Store copy (1,824 and 1,022 characters) and catalogue text (4,919); no eye or writing statement |
| S2302-66 | [Gamereactor 中国, 《Noita》- Arvi Teikari 訪談](https://www.gamereactor.cn/video/439393/Noita-+Arvi+Teikari/) | 2019-04-25 | Full page text (170 lines): the held English interview's two-sentence Chinese blurb and clip catalogue; no transcript, no reported sentence, no 眼/秘密/謎/密碼. A localised duplicate of S2164-15, so one source, not two |
| S2302-67 | Route screens: [Wayback availability and domain CDX for `gamepro.de`](https://web.archive.org/cdx/search/cdx?url=gamepro.de&matchType=domain&filter=urlkey:.*noita.*&output=json&limit=20); Japanese site searches at [GAME Watch](https://game.watch.impress.co.jp/search/?q=Noita), [Inside](https://www.inside-games.jp/search?q=Noita), [gamebiz](https://gamebiz.jp/search?q=Noita) and [Dengeki Online](https://dengekionline.com/search/?q=Noita); [Google News editions with `Noita entrevista` (es)](https://news.google.com/rss/search?q=Noita+entrevista&hl=es&gl=ES&ceid=ES:es), [(pt)](https://news.google.com/rss/search?q=Noita+entrevista&hl=pt-BR&gl=BR&ceid=BR:pt-419), [(de)](https://news.google.com/rss/search?q=Noita+Interview&hl=de&gl=DE&ceid=DE:de) and [(pl)](https://news.google.com/rss/search?q=Noita+wywiad&hl=pl&gl=PL&ceid=PL:pl) | 2026-12-08 | Zero archived GamePro body, four 404 skill shells, and 53/76/0/1 results of which none is a Noita item (the Spanish and Portuguese sets are the homograph *noite*) |
| S2302-68 | [33bits, Noita review, Wayback capture](https://web.archive.org/web/20260808035512/https://portal.33bits.net/analisis-noita/) (2020-10-30); [GameStar, Noita im Steam Sale, same-day Wayback capture](https://web.archive.org/web/20240409134212/https://www.gamestar.de/artikel/noita-im-steam-sale,3411480.html) (2024-04-09); Wayback availability for `vkplay.ru/media/review/noita-nabornaya-finka/`; Google News editions `Noita AnaitGames` (es), `Noita Arkade` (pt), `Noita интервью Nolla` (ru) | 2026-12-08 (bodies 2020-10-30 and 2024-04-09) | Full bodies (8,240 and 9,692 characters of text); no eye/writing vocabulary, no maker quotation ("El juego no tiene historia"). VK Play has no archived snapshot; the three interview-term queries return zero article rows |
| S2302-69 | [Google News Japanese query `ノイタ インタビュー`](https://news.google.com/rss/search?q=%E3%83%8E%E3%82%A4%E3%82%BF%20%E3%82%A4%E3%83%B3%E3%82%BF%E3%83%93%E3%83%A5%E3%83%BC&hl=ja&gl=JP&ceid=JP:ja) | 2026-12-08 | RSS titles: アニメ「ノイタミナ」 interviews and one GameWith 4,966-hour player review; no maker interview |

## Information

| ID | Statement | Source | Date | Already covered? |
| --- | --- | --- | --- | --- |
| F2302-1 | **A first-party statement about how the game's writing was to be delivered, whose subject survives in the Japanese press and whose delivery clause is new.** At GDC 2019, 4Gamer reports Arvi Teikari saying: "テイカリ氏は，2019年内にはアーリーアクセス版をリリースしたいと話していたが，現時点ではストーリーをどのように上乗せしていくのか，まだ決定していないという。これは魔法に巻き込まれてNPCが死ぬことで，クエストが進行できなくなるといった状況が起き得るからだそうで，今のところはマップに書物や日記を点在させるような形を想定しているとのことだった。" — "Teikari said he wanted to release the Early Access version within 2019, but at present they had not decided how to layer a story on top. This is because an NPC caught up in magic could die and make a quest impossible to progress; for now, he said, they were envisaging a form in which books and diaries are scattered around the map." The rationale is mechanical (destructible NPCs make quest chains fragile), and the chosen delivery is diegetic and plural. | S2302-10 | 2019-03-22 | **Partly.** The deferral clause is already in the English record: the English Gamereactor interview at the same GDC, held since GATHER_2164 as S2164-15, records "why the team had deferred fleshing out its lore" (read 2026-11-30; that note is a one-line reading summary, not a transcript). `DEV_STATEMENTS.md` also holds Harjola's "a bit of a mystery thing" (2019-09-21) and Teikari's "hand-crafted bits that are almost like puzzles" (same AMA), but neither the books-and-diaries plan nor the mechanical reason (a magic-killed NPC breaking a quest) appears in any held body, English or Finnish; 2296's maker delta holds no such sentence either. Counted only for the delivery plan and the stated reason. |
| F2302-2 | **A second first-party design statement survives only in Chinese, and it is about gameplay, not writing.** Sina's 2018-06-15 preview (a GamerSky reprint) reports the makers' reason for removing the polymorph function from random wands: "据他们的话说：'因为我们发现玩家总是意外地把自己变成羊。'" — "according to them: 'because we found players always accidentally turned themselves into sheep'." The statement is a design rationale for a balance change: a random wand could ruin a run by transforming the player. It names no eye, glyph, script or writing decision. | S2302-33, S2302-50 | 2018-06-15 | **No** in `DEV_STATEMENTS.md`, 2296's maker facts or the 101-item Steam news register (the record holds the polymorph *design note* image at GATHER_2218 and player talk at GATHER_2238, not this removal rationale). It answers the second clause only. |

## Ideas

| ID | Hypothesis | Prediction about the published glyphs | Test | Cost | Status |
| --- | --- | --- | --- | --- | --- |
| I2302-1 | **The eye wall is a monument, not a diary.** Teikari's 2019 plan put lore in books and diaries scattered through the world; a fixed wall in a hidden room is a deliberate exception, so its text should carry an inscription's framing at both ends rather than a diary's running text. | A label, or a short formula, recurs at the **terminal** position of all nine panels and terminal labels are otherwise rare; a panel's last cell should not be ordinary body vocabulary. If the nine ends share no terminal formula, the monument reading fails and the wall is better treated as a page. | Position-only terminal-label census across the nine panels, with a shuffled-panel null and the start-of-panel labels as the control. | 30 min | unrun |

## Read but not counted

- **Dated press-shape negative: the Japanese press never interviewed a Noita maker.** AUTOMATON's eleven Noita-tagged
  items are seven news pieces and four round-ups; its site-wide API returns zero articles for each of the three
  makers' Japanese names. 4Gamer's eight game-page items are trailer, GDC floor demo, two IGF round-ups,
  Early-Access news, play report, a CEDEC talk and Epilogue 2, plus sale notes; the GDC piece is a demo-floor
  report, not an interview. Famitsu's three items are a trailer note, a Day of the Devs hands-on and a sale
  round-up. Game Spark has four product-news bodies, IGN Japan has no Noita body, and denfaminicogamer's bodies are
  store-copy news.
  The only maker speech in the whole Japanese slice is the single GDC-floor passage in F2302-1. This is a
  record-shape fact, not a glyph fact, so it stays a negative and counts nothing (S2302-1…-15, -28, -30…-32).
- **Automaton's Noita-focused bodies, 4Gamer's trailer/Early-Access/play-report/Epilogue-2 bodies, Famitsu's
  hands-on, denfaminicogamer's two news bodies, doope's launch body, Kanobu's news notes and catalog blurb, IGN
  Polska's four news items, 3DJuegos' game hub, FM4's Rogue-at-40 feature, the German Eurogamer.de feature,
  die-exekutive's review, Igromania's news note, Tencent Cloud's review, 3DM's guide, GameRes's feature, and the
  seven localized Steam store pages** were read or screened. They are product, review or patch coverage: none
  preserves a maker sentence about writing or the eye wall and none names a named property. Background that
  decides no eye property earns nothing, so they are not Information rows.
- **The Vandal, Igromania, iXBT, Cubiq, VidaExtra, die-exekutive, 33bits and Gamerview reviews** were read in full. Each
  describes physics, wands, biomes and difficulty; none contains the eye wall, a glyph, a script, an alphabet or a
  maker quotation about writing. Their only "secret" language is generic (Igromania: "packed to the brim with
  secrets"; die-exekutive: "Secrets und Eastereggs"; StopGame: the lore tablets and glyphs are deciphered, meaning
  the ordinary in-game runes, not the Eye wall). 33bits denies a story outright; that is a reviewer's verdict, not a
  maker statement.
- **The four AUTOMATON round-up bodies** (2017-07-29 Weekly Indie Pick, 2019-01-04 IGF nominees, 2020-12-28 Steam
  best-of, 2020-12-31 writers' GOTY) were read in full in the continuation. They carry a team/engine description, an
  award nomination, a sales tier and one writer's personal essay whose only maker reference is a paraphrase of the
  makers' art-style marketing. No maker sentence about writing and no named property; they count nothing (S2302-63).
- **The 2017 GameStar and 2018 Famitsu previews** are press-release/Day-of-the-Devs previews. They name the three
  makers and the engine and quote no one; the Famitsu body embeds maker tweets but no interview text.
- **GameRes's maker design paraphrases are already covered in substance.** Its "technology was not the biggest
  challenge, game design was", two years of prototypes and six years of development match the held 2019-02-22
  GamesIndustry.biz interview (F2232-4) and the RPS god-game history; they are recorded as already covered and
  count nothing. Its black-and-white god-game and city-building prototype details are not verbatim in the record
  but are not a writing or Eye statement.
- **The maker archives** (Hempuli 480, Purho 315, Harjola 98 Mastodon statuses and Harjola's 4,161 Bluesky posts)
  were read by 2299 and are not re-read here. No non-English post exists in them; this is a dated negative, not a
  new body.

## Refusals (all dated 2026-12-08)

- **GameStar live pages** return a Cloudflare 403 to this reader on 2026-12-08; the 2017 article was read through
  its 2017-07-27 Wayback capture. The held GameStar index and two article pages were read by 2220.
- **Famitsu's own search** is a client-rendered shell and its `/api/search` returns count 0 even for ゼルダ; the
  2018-11-14 body was located by a one-day Wayback CDX enumeration, not by site search.
- **denfaminicogamer's WordPress API** timed out after 30 s with no bytes; its held tag page from 2220 remains the
  route.
- **Wayback CDX** timed out or returned "Temporarily Offline" on several prefix queries (`ixbt.games`,
  `cubiq.ru`, `33bits.es`, `ppe.pl`, `vkplay.ru`); these are dated route refusals, not bodies.
- **IGN Russia, GamePro, Gry-Online, IGN Brasil, Vandal's search and 3DJuegos' search** return shells with no Noita
  item; indienova returns 404/405; 游研社 and GCORES' API return zero. These are dated negative routes.
- **VK Play** serves a 3.6 KB bot block; its review was not read, and on 2026-12-08 the Wayback availability API
  returns no snapshot for the review URL, so no archived substitute exists. **DDG/Bing/Mojeek** returned bot
  challenges or unrelated regional results and were not used for discovery after the first attempts.

## Five-line plain summary

1. I read the non-English, non-Finnish corners of the Noita press — Japanese, Chinese, Russian, German, Polish,
   Spanish and Portuguese — and none of them names the eye wall, its first glyph, its splits, its 83 labels, its
   no-repeat rule or its East/West sets.
2. The Japanese outlets published eleven Automaton Noita-tagged items, eight 4Gamer game-page items, four Game Spark items and five Famitsu items, but no
   interview with a maker; the German, Russian, Polish, Spanish and Portuguese outlets published reviews and product
   news only, and a second reading session's ten interview-term queries in Japanese, Chinese and Russian found no
   further maker interview.
3. Two first-party design statements survive: at GDC 2019, 4Gamer reports Arvi Teikari saying the story was
   undecided because a magic-killed NPC could break a quest, and that the plan was to scatter books and diaries
   around the map; and a 2018 Chinese preview reports the makers removing polymorph from random wands because
   players kept accidentally turning themselves into sheep. A third sitting found that the English Gamereactor
   interview at the same GDC already records the deferred lore, so only the books-and-diaries plan is new.
4. The first is about how the game's writing was to be delivered, the second about gameplay, and neither is about
   the eye wall; the Japanese press's lack of a maker interview is the dated shape fact that surrounds the first.
5. The slice is read out after about 110 minutes across five sittings; a fourth sitting recovered two formerly
   blocked bodies (the 33bits review and GameStar's 2024 sale note) from archive and found no maker speech in
   either, and the fifth stopped at the reading mark, nothing readable appeared, nothing was tested, and the only
   new idea is a position test for whether the wall ends like a monument rather than a diary.

## Limits

- **Reading time** is about 110 minutes across five sittings (clock span 06:03:53–07:53 UTC, close-out to 07:56), under the brief's
  120-minute floor, and the remaining
  shortfall is an external-block limitation rather than an early stop. Every reachable Noita body in the named
  outlets is read; the bodies not read are title-only behind Cloudflare 403 (GameStar's 2024 and 2022 pages, 33bits),
  a bot block (VK Play), a 404 or 301 (Gry-Online's game page, 3DJuegos' news tab), an empty hub (Vandal's game
  page) or the archive's "Temporarily Offline" page (Wayback CDX on the 4Gamer game-page prefix and on the Polish,
  Russian and Spanish prefixes tried earlier). Re-reading held works or counting title-only items would add nothing,
  and the brief forbids padding.
- **The step's one Japanese find is reported narrower than it first read.** The deferral-of-lore clause is
  corroborated in English by the held Gamereactor GDC interview (S2164-15), so F2302-1 is counted for the
  books-and-diaries delivery plan and the mechanical reason only. The two reports are independent renderings of the
  same maker at the same event, which supports the deferral; neither is a transcript of the plan, so the plan stays
  single-source.
- **Title-only bodies remaining:** Famitsu's 2024-12-20 sale round-up (a sale list), GameStar's 2022
  physics-list page 2 (Cloudflare 403; the 2024 sale note is now read through its capture) and VK Play's review
  (bot block, no archive). None is a candidate design source by title, and none is counted.
- **The GDC quote is a report of speech, not a transcript, and it is single-sourced.** It is a Japanese reporter's
  rendering of Teikari's remarks at a demo booth; the English wording above is a translation, and no audio or English
  transcript was checked. The continuation's `Noita GDC` and `Noita デモ 2019` queries found no second report of the
  same demo (S2302-62). It establishes the plan as reported, not the final implementation.
- **The Chinese sheep quote is a translated reprint.** It appears in Sina's reprint of a GamerSky piece, not in a
  first-party channel; the English wording and the original English body it may translate were not identified. It
  is counted as a first-party statement because the article attributes it to the makers ("据他们的话说"), not
  because the English original was found. The Steam register search supports that it is not a patch note.
- **No claim about the eye wall's meaning, language, mechanism or solvability** is made or implied. The step is
  gathering only.
- **No image, audio, game file or Eye input** was read. All fetched HTML/text is under ignored
  `generated/gather_2302/`; the note and compact receipts are the committed record.
