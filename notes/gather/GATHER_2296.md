# GATHER 2296 — the makers' record since the last cut, and the announcement threads nobody opened

Lane 1, step 2296, 2026-12-08. **Reading only.** No test, count, score, fit, formula or arithmetic was run at 83,
1,027, the window lengths or the panel counts; no Eye input file was opened, hashed, searched or measured; no game
file, binary, asset or save was opened or downloaded; no image was read; the Steam client was not used and nothing
was logged in to, posted, voted on, purchased or contacted. Every statement below comes from a public page or public
API response that was read. There is no decode attempt here by design.

Clock: start `date -u` **2026-12-08 01:41:55 UTC**; hard stop 04:41:55 UTC. Reading achieved: **about 45 minutes**
of sitting (01:42–01:53 the screen and the delta surfaces, 01:53–02:04 the threads, 02:04–02:12 the itch bodies and
the lead-up threads, 02:12–02:20 the maker announcement register, the release-notes sections and a full-text pass over
the longer thread comments; fetch waits excluded, note-writing excluded), roughly **75 short** of the 120-minute
floor. The shortfall is recorded, not
padded: every named place in the brief was read, the delta itself is five hours of silence, and what remains is
either a refusal (SteamDB live, Noita's own announcement pages, the Showlike feed, Instagram) or a body the record
already holds; the one large held text, the 118-KB release-notes page, was read in sections and swept whole rather
than printed, under the run's token rule. Checkpoints are in
`results/gather_2296_20261208/CHECKPOINTS.md`. Downloads stay under ignored `generated/gather_2296/`; compact
receipts under [`results/gather_2296_20261208/`](../../results/gather_2296_20261208/).

**Answer in short — territory current as of 2026-12-08.** Nothing was published on any named maker or game surface
between the record's cut (**2026-12-07 20:50 UTC**) and this read (**2026-12-08 02:20 UTC**): the newest official
Noita note and build are still 2025-01-25, the newest maker post is still Arvi Teikari's 2026-12-07 Bluesky reply,
and every feed, storefront, build list, archive and index is byte-for-byte where 2287 left it. **The comment threads
add nothing on the named properties.** The 2024-10-11 port announcement's thread holds 103 comments across seven pages and not one mentions the added letters, the pillars, the circles, new content or a hint; the 2026-01-27
"Version 1.C3" thread holds 13 comments, all player banter and one achievement question; the 38 itch devlog posts
hold 27 comments between them, two of them maker replies, neither about content; the Noita itch comment thread holds
86 comments and exactly one maker reply (2019, a save bug); and the 2024-10-23 blog post has **no comment facility at
all**, so that thread does not exist. No maker or porter statement about the letters, the circles, the 83-label set,
the first glyph (label 66), its splits or the East/West sets was met anywhere. The game's whole official record — 28
release-note entries and 58 maker announcements — never once writes "eye", "glyph", "cipher" or "alphabet"; its
vocabulary for hidden content is *secret*, *hidden area* and *puzzle room*. Nothing readable appeared, and nothing
was tested.

## Stage 1 — the screen (gate), with the drops

`grep -il` over `notes/` (all markdown, `notes/gather/*.md` included) for the nine terms:

| Term | Files matched | What the matches were |
| --- | --- | --- |
| `mastodon` | 15 | the makers' account notes (2262, 2287, 2290, 2293) and the ledger |
| `bluesky` | 13 | the same notes plus 2288 |
| `kloonigames` | 26 | Purho's blog rows in the press and account notes |
| `noitagame` | 60 | the official record rows across 2241/2265/2287/2290 |
| `itch` | 295 | the itch devlog and page rows; "itch" also matches "which" in prose, so this is the noisiest term |
| `release notes` | 46 | S2287-2, S2213-3, the Steam register rows, MECHANISM_SOURCES |
| `patch notes` | 18 | the register rows |
| `port announcement` | 2 | GATHER_2290 and GATHER_2293 only — **the announcement bodies, never the threads** |
| `devlog` | 54 | the itch index rows and the blog rows |

328 distinct files matched at least one term (list in `generated/gather_2296/screen_files.txt`). The screen therefore
finds the bodies but **no thread**: `port announcement` matches two notes whose prose quotes the announcement, and
nothing in `notes/` quotes a comment under it. So the step went outside the repository, which is what Stages 2–4 did.

**Held list by title, and every drop.** Built from the Sources tables of 2287 (43 counted bodies, 44 rows), 2290
(68), 2293 (17 rows, 7 counted), 2207, 2235 and 2238, and dropped by name:

- **The game's record:** the Steam news register and its RSS copy (S2265-35, S2287-1, -24); `noitagame.com`'s
  release-note index (S2287-2); the itch devlog index and feed (S2287-4, S2262-66); the archived SteamDB depot table
  of 2026-12-03 (S2287-23); the live Steam store text (S2213-6); GOG's product-API changelog copy and build list
  (S2287-16, mirror of S2213-3); the wiki's Release Notes revisions (S2287-17); the soundtrack app's feed (S2287-40);
  the press kit (S2287; byte-identical at the 2287 re-read); the studio's old domain (S2287 prose, a 2017 mirror).
- **The makers' accounts:** Hempuli's Mastodon to 2026-12-03 (S2287-7, S2262-50), Bluesky to 2026-12-07 (S2287-6),
  blog to 2026-12-05 (S2287-8), personal YouTube (S2287-41); Harjola's Mastodon to 2026-12-07 (S2287-9) and Bluesky
  (S2287-10); Purho's Mastodon to 2026-11-15, Bluesky and blog (S2287-11, -12); the studio's two Bluesky feeds
  (S2287-13); the makers' static home pages and itch shelves (S2287-39); the Reddit comment search (S2287-19); the
  Instagram profiles (S2287-20); the soundtrack-cover line (S2265/S2268).
- **The indexes:** Google News and Bing News (S2287-22, -37); the Bluesky search and `#noita` tag search (S2287-35,
  -44); the Mastodon `#noita` tag (S2287-36); the English Wikipedia revisions (S2287-38); the date-sorted YouTube
  searches (S2287-42); Going Rogue and the Showlike feed (S2287-14, -15); the podcast indexes (S2287-30…-33); Baba's
  and ESA's Steam registers (S2287-43).
- **The ESA object (2293/2290):** the 2024-10-16, 2025-01-04 and 2026-05-17 threads (S2290-72, -73, -82); the 2015
  "just decoration" thread (S2290-49); the 2016 28-02 passage (S2290-6); the 60-item Steam sweep (S2290-66); the ESA
  tag archive and official page (S2290-47, -83); the achievement guide, cheat compilation, spoiler and full maps
  (S2290-56, -75; S2293-8, -9); both ESA wikis (S2293-11, -12); MP2's site, Chowdren page and Mastodon to 2026-12-03
  (S2293-3, -4, -16); TV Tropes (S2293-17); the maker's port announcement body and its four replies (S2293-2/2290).
- **The register screens:** the Steam hub developer-badge screen (2207: zero dev posts), the written personal record
  (2235) and the spoken record (2238).

Nothing held was re-read for credit; where a held body came back in a check it is marked ○ below and earns no row.

## Stage 2 — the delta window (2026-12-07 20:50 UTC → 2026-12-08 02:35 UTC)

| Surface | Held cut | Check | Result |
| --- | --- | --- | --- |
| Steam news API, app 881100, `count=200` | whole 101-item register to 2026-12-07 (S2287-1/-24) | 2026-12-08 01:44 UTC | **Unchanged.** 101 items; newest maker item `BUGFIXES - JAN 25 2025` (2025-01-25T14:44:58Z); the only 2026 item is the 2026-11-02 Russian port story |
| Steam news RSS, app 881100 | ten items to 2026-12-07 | 2026-12-08 01:47 UTC | **Unchanged.** Ten items, newest 2025-01-25 |
| `noitagame.com/release_notes/` | newest `RELEASE NOTES - Jan 25 2025` (S2287-2) | 2026-12-08 01:46 UTC | **Unchanged.** Same newest heading; no 2026 heading anywhere on the page |
| Hempuli Mastodon `@Hempuli@gamedev.place` | 2026-12-03 (S2287-7) | 2026-12-08 01:44 UTC | **Unchanged.** 796 statuses, `last_status_at` 2026-12-03; newest item is the café reply of 2026-12-03 12:45 |
| Hempuli Bluesky `@hempuli.bsky.social` | 2026-12-07 12:46 (S2287-6) | 2026-12-08 01:45 UTC | **Unchanged.** 12 newest items, head 2026-12-07 12:46 "Haha, this is a sweet method!" |
| Harjola Mastodon `@olli_harjola` | 2026-12-07 15:08 (S2287-9) | 2026-12-08 01:45 UTC | **Unchanged.** 98 statuses, head the 2026-12-07 beat-frequency image |
| Harjola Bluesky | 2025-09-04 (S2287-10) | 2026-12-08 01:45 UTC | **Unchanged.** Head 2025-09-04 |
| Purho Mastodon and Bluesky | 2026-11-15 / 2024 (S2287-11) | 2026-12-08 01:45 UTC | **Unchanged.** 358 statuses, head 2026-11-15; Bluesky still two 2024 posts |
| Studio Bluesky `@noitagame`, `@nollagames` | 2025-07-07 / 2025-03-14 (S2287-13) | 2026-12-08 01:45 UTC | **Unchanged.** Heads 2025-07-07 and 2025-03-14 |
| Hempuli blog | 2026-12-05 (S2287-8) | 2026-12-08 01:46 UTC | **Unchanged.** Newest post "Monthly update: November 2026" |
| GOG build list, product 1310457090 | `20250125-1640` (S2287-16) | 2026-12-08 01:47 UTC | **Unchanged.** Five builds, newest 2025-01-25 |
| itch devlog index and feed | 2025-01-25 (S2287-4) | 2026-12-08 01:46 UTC | **Unchanged.** 38 entries, newest 2025-01-25 |
| SteamDB archived record | capture 2026-12-03 23:15:56, last record update 2026-11-16 21:42:24 (S2287-23) | Wayback CDX 2026-12-08 01:48 UTC; live page refused | **No newer capture exists** (the only one since 2026-12-01 is the held 2026-12-03 capture); the live page returns 403. So the record's last change is still 2026-11-16 and no 2026 build exists |
| Nolla YouTube channel | 2022-03-31 (S2287-5) | 2026-12-08 01:48 UTC | **Unchanged.** 15 entries, head "vol. III" 2022-03-31 |
| Hempuli YouTube channel | empty feed (S2287-41) | 2026-12-08 01:48 UTC | **Unchanged.** 662-byte feed, zero entries |
| Google News, query `Noita` | newest 2026-12-05 (S2287-22) | 2026-12-08 01:48 UTC | **Unchanged.** 100 items, newest 2026-12-05 fan video; nothing in the delta |
| Bing News, query `noita` | three items ever, newest 2026-10-13 (S2287-37) | 2026-12-08 01:48 UTC | **Unchanged.** Same three |
| Bluesky whole-network search (4 queries) | 2026-12-07 (S2287-35) | 2026-12-08 01:52 UTC | **Unchanged.** Newest `noita` post 2026-12-07 18:13 (before the cut); no maker post in the window |
| Mastodon `#noita` tag | 2026-12-05 (S2287-36) | 2026-12-08 01:53 UTC | **Unchanged.** Newest 2026-12-05 |
| English Wikipedia revisions | 2026-12-05 (S2287-38) | 2026-12-08 01:53 UTC | **Unchanged.** Newest revision 2026-12-05T05:09:11Z |
| MP2 Games Mastodon (porter) | 2026-12-03 (S2293-16) | 2026-12-08 01:50 UTC | **Unchanged.** 101 statuses, head 2026-12-03; no ESA mention |
| Reddit, Arctic Shift `gummikana` | 2026-02-21 (S2287-19) | 2026-12-08 01:52 UTC | **Unchanged.** Newest 2026-02-21 |
| Going Rogue repository | 2026-12-02 (S2287-14) | 2026-12-08 01:53 UTC | **Unchanged.** Last commit 2026-12-02T19:19:59Z |

Every named surface therefore yields a dated negative, not a body. Three surfaces refused: the live SteamDB page
(403), Noita's own Steam announcement pages (see Stage 4) and the Spelunky Showlike feed (TLS handshake error at both
schemes). A retry is not a second source, so each is one row in the refusals below.

## Stage 3 — the record-absent comment threads

| Thread | Visible comments | Read | Contains |
| --- | --- | --- | --- |
| 2024-10-11 Steam announcement, "Environmental Station Alpha C++ port is out!", topic 6757179594733588932 | 103, seven pages | all seven pages, 2026-12-08 01:47–01:51 UTC | Player thanks, achievement and save-compatibility questions, a Steam Deck bug report, a framerate request, the parkour complaint, one "what language was it written in originally", one player's notepad of the game's text translations, one recollection of the launch-week endgame puzzle solving. **No post mentions the added letters, the pillars, the circles, new content or a hint, and no maker or porter replies anywhere in it.** The last post is 2025-12-29 |
| 2026-01-27 Steam note, "Version 1.C3", topic 690873811210379226 | 13 | all, 2026-12-08 01:50 UTC | "2 year update lol", "<3", two jokes on the word *environmental*, "Сигма разработчик", one achievement question (is 200 % still broken), two "this game still gets updates?", "ESA 2 tomorrow trust", and a request for 1× graphics. **No maker reply, nothing about letters or content.** Last post 2026-08-05 |
| 2024-10-23 blog post, "Environmental Station Alpha C++ version is out!" (`hempuli.com/blog/index.php?rule=id&ruleid=645`) | **none — the blog has no comment facility** | post page and the newest post page, 2026-12-08 01:55 UTC | No comment markup, no reply link, no reaction widget on either page; the blog software has no comments at all. **The thread does not exist**, a dated negative |
| The twelve itch devlog entries (2025-01-25 back to 2023-03-11) | 6 across the twelve | all twelve post pages, 2026-12-08 01:51 UTC | One "interesting, keep it up!" (2025-01-26), three under the Epilogue 2 post (a soundtrack question, "new enemies to kill and new spell to kill myself", "HELL YEAH"), two on the Jun 2023 post about a macOS build. **No maker reply, nothing about the eyes or new content** |

Extended for completeness, since the same surface was open: **all 38 itch devlog posts** (2019-09-24 → 2025-01-25)
hold **27 comments** between them, and exactly **one** is the maker's: "No worries, the fan art is so cool. Its always
the most fun part of doing these updates :)" (2020-06-30). The makers do reply on itch — to fan art and to a save bug
— and never to a content question. The **Noita game-page** comment thread (`nollagames.itch.io/noita`, 86 comments
2019–2026) holds **one** maker reply, "This bug has been fixed and progress should no longer reset upon death :)" of
2019-09-27, and otherwise platform talk, one engine question answered by a player, and one player's 2019 note that
the story is "almost entirely contained on the emerald tablets hidden around the world". No post in it mentions the
eyes, a glyph, a cipher or the panels.

Two lead-up Steam threads from the port's own year were also read because they are maker-side announcement threads the
record does not hold: **"We're working on fixing the issues with the game"** (2024-02-01, 42 comments) and **"MacOS
support disabled for now"** (2023-09-04, 32 comments). The maker replies twice in the second (2023-09-04: the MacOS
fix "would almost certainly also add Steam Deck support"; and a framerate answer). In the first, a player asks for
"more secrets and more endgame content" (2023-09-05, in the MacOS thread) and gets only another player's joke in
reply. **Neither thread mentions letters, pillars, circles or new content, and no maker announces one.**

## Stage 4 — record-absent maker-side bodies the delta met

The delta met none: every body dated inside the window on a named surface was absent. Two record-absent bodies were
read anyway because they bear on the question's second half — whether any maker-side body discusses the named
properties:

- **Noita's own Steam announcement pages** (2024-08-12, 2024-04-30 and 2025-01-25 gids): each returns a "Steam
  Community :: Error" page to an anonymous request (2026-12-08 01:57 UTC). The makers' own announcement comment
  threads are therefore **refused**, not merely unread; nothing was done to get around it. This matches 2207's
  finding that the hub shows zero developer posts.
- **The makers' itch reply habit** (above): the only two maker replies in the whole itch record are clerical.

Dropped, by name: the skeleton of Steam's new events page (no dates or text without script), the ESA "Events &
Announcements" index rows beyond the four threads read (their titles are the soundtrack and MacOS notes already
held), the `esa3` April-Fools itch page (a joke title, no devlog), and the itch devlog bodies themselves, which are
patch notes already held in the release-notes index ○.

## Stage 5 — references met

| Reference | Feeds | Status |
| --- | --- | --- |
| A player's 2024-10-14 port-thread line, "I still have my notepad laying around with the translations of all the text in the game" | the record's held fact that ESA's invented script is a fixed substitution with a public crib (2290) | **Read, not counted**: it adds a second player's confirmation, no maker answer, and says nothing about the Noita panels |
| A player's 2019-11-25 itch line, the story is "almost entirely contained on the emerald tablets hidden around the world" | Noita's tablet lore, held | **Read, not counted**: a player's summary, not a maker statement |
| The 2023-09-05 player request for "more secrets and more endgame content", unanswered by the maker | the 2024 port's silent addition (2293) | **Read, not counted**: it is the nearest thing in the threads to a content question, and its only answer is a joke |
| The 2015 "The pillars are just decoration" line (held, S2290-49) | 2293's finding | ○ re-read in the note only, earns nothing |
| A 2024-02-01 player's link to a maker ESA 2 blog category (`hempuli.com/blogblog/…`) | the blog surface | **Refused:** 404 on both paths; the live blog is the held one |

The clock reached the stop with no reference left that bears on a named property and lies outside a closed field.

## Sources

| ID | Body, date and route | What was read |
| --- | --- | --- |
| S2296-1 | Steam news API for app 881100, `ISteamNews/GetNewsForApp/v2?appid=881100&count=200&maxlength=0`, and the official RSS `store.steampowered.com/feeds/news/app/881100/` (ten items), read 2026-12-08 01:44–01:47 UTC | The newest item's date and title on both routes; the whole register's 2026 content |
| S2296-2 | Nolla Games, [release notes index](https://noitagame.com/release_notes/), live 2026-12-08 01:46 UTC | Every `RELEASE NOTES - <date>` heading; the newest is Jan 25 2025; no "2026" heading |
| S2296-3 | Arvi Teikari, Mastodon [`@Hempuli@gamedev.place`](https://mastodon.gamedev.place/@Hempuli), public account and statuses API, read 2026-12-08 01:44 UTC | Account record (796 statuses, 2026-12-03) and the 20 newest statuses |
| S2296-4 | Bluesky public author feeds for `hempuli.bsky.social`, `olliharjola.bsky.social`, `petripurho.bsky.social`, `noitagame.bsky.social`, `nollagames.bsky.social`, read 2026-12-08 01:45 UTC | Each feed's head item and date |
| S2296-5 | Olli Harjola and Petri Purho, Mastodon accounts and statuses API, read 2026-12-08 01:45 UTC | Account records (98 and 358 statuses) and the ten newest statuses each |
| S2296-6 | [Hempuli's blog](https://www.hempuli.com/blog/) index and the newest post, read 2026-12-08 01:46 UTC | The newest dated headline "Monthly update: November 2026" (2026-12-05) and the ten below it |
| S2296-7 | [Noita devlog index and feed](https://nollagames.itch.io/noita/devlog), 38 entries, plus the AMP body of every entry, read 2026-12-08 01:46–02:04 UTC | The index's dates; every post body (patch notes) for occurrence of eye, glyph, secret, puzzle, tablet, rune and font |
| S2296-8 | GOG content-system builds endpoint, product 1310457090, read 2026-12-08 01:47 UTC | Five builds, newest `20250125-1640`, 2025-01-25T14:50:15Z |
| S2296-9 | Wayback CDX for `steamdb.info/app/881100/depots/` since 2026-12-01, and the live page, read 2026-12-08 01:48 UTC | One capture only (20261203231556, held); the live page returns 403 |
| S2296-10 | Nolla Games YouTube feed `UCOW-sQkfqvRU0Yn0aB9pS7g` and Hempuli's `UC6IC3na7MmPhO4G2rsZVr7w`, read 2026-12-08 01:48 UTC | 15 entries, head 2022-03-31; and a 662-byte feed with zero entries |
| S2296-11 | Steam Community, [ESA port announcement thread](https://steamcommunity.com/app/350070/eventcomments/6757179594733588932/), seven pages, read 2026-12-08 01:47–01:51 UTC | All 103 comments with dates and authors; author sweep for a maker; keyword sweep for letter, pillar, circle, secret, new content, hint, symbol, glyph, rune, code |
| S2296-12 | Steam Community, [ESA "Version 1.C3" thread](https://steamcommunity.com/app/350070/eventcomments/690873811210379226/), read 2026-12-08 01:50 UTC | All 13 comments |
| S2296-13 | Hempuli's blog, [the 2024-10-23 post](https://www.hempuli.com/blog/index.php?rule=id&ruleid=645) and the 2026-12-05 post, read 2026-12-08 01:55 UTC | Both pages in full for a comment facility; none exists |
| S2296-14 | [Noita on itch.io](https://nollagames.itch.io/noita) comment thread, 86 comments, three paging views, read 2026-12-08 01:56–02:00 UTC | Every visible comment's author, date and text; maker-reply sweep |
| S2296-15 | itch devlog comment widgets for all 38 entries, read 2026-12-08 01:51–02:04 UTC | All 27 comments, their authors and dates |
| S2296-16 | Steam Community, [ESA "We're working on fixing the issues"](https://steamcommunity.com/app/350070/eventcomments/4203615689067213454/) (2024-02-01, 42 comments) and ["MacOS support disabled for now"](https://steamcommunity.com/app/350070/eventcomments/3824173836661105528/) (2023-09-04, 32 comments), read 2026-12-08 02:01–02:06 UTC | Both threads in full; the two Hempuli replies |
| S2296-17 | Google News RSS (`Noita`), Bing News RSS (`noita`), Bluesky `searchPosts` (four queries), Mastodon `#noita` timeline, English Wikipedia revisions, read 2026-12-08 01:48–01:53 UTC | Item counts, dates and heads on each |
| S2296-18 | MP2 Games Mastodon [`@mp2games`](https://mastodon.gamedev.place/@mp2games), read 2026-12-08 01:50 UTC | Account record (101 statuses, 2026-12-03) and the 12 newest |
| S2296-19 | Going Rogue repository commits API and the Arctic Shift comment search for `gummikana`, read 2026-12-08 01:53 UTC | The three newest commits (2026-12-02) and the five newest comments (2026-02-21) |
| S2296-20 | ESA and Noita Steam events pages (`/games/350070/announcements/detail/6931694080296247985`, `/games/881100/announcements/detail/1789580505373683`), read 2026-12-08 01:46–01:57 UTC | The ESA page's embedded event list with each event's comment count and forum topic id; the Noita pages' refusal |

## Information

| ID | Source, date and exact passage | What it establishes, and its limit |
| --- | --- | --- |
| F2296-1 | S2296-1 and -2: the register's newest maker item is `BUGFIXES - JAN 25 2025` (2025-01-25T14:44:58Z) and the release-note index's newest heading is `RELEASE NOTES - Jan 25 2025`; the RSS's newest of ten is the same item | **Dated negative for the delta, complete.** The official record closes at 2025-01-25 on both routes; nothing dated after 2026-12-07 20:50 exists |
| F2296-2 | S2296-3, -4, -5: Hempuli's Mastodon head is 2026-12-03 12:45 (café reply) and his Bluesky head 2026-12-07 12:46; Harjola's Mastodon head 2026-12-07 15:08 (the beat-frequency image) and Purho's 2026-11-15; the studio's two Bluesky heads 2025-07-07 and 2025-03-14 | **Dated negative.** The makers published nothing in the delta on any account the record holds; the two 2026-12-07 posts 2287 read are still the newest |
| F2296-3 | S2296-6 and -7: the blog's newest headline is "Monthly update: November 2026"; the itch devlog's newest entry is 2025-01-25 and its feed lists 38 entries | **Dated negative.** No blog post and no devlog entry in the delta; the itch surface has not changed since 2025-01-25 |
| F2296-4 | S2296-8, -9: GOG's five builds, newest 2025-01-25; the Wayback CDX holds exactly one capture of the SteamDB depot table since 2026-12-01 (2026-12-03 23:15:56, the held one), and the live page returns 403 | **Dated negative with a checked date.** No storefront build and no archived record change exists after 2026-11-16; the 403 is a refusal, not a finding |
| F2296-5 | S2296-11: all 103 comments on the port announcement, 2024-10-11 13:52 PST → 2025-12-29 09:18 PST, all read | **The thread's content, dated negative.** Not one comment mentions the added letters, the pillars, the circles, a new area, new content or a hint; the content questions are achievements, saves, framerate, Steam Deck and the parkour beam. No maker or porter post appears among the authors |
| F2296-6 | S2296-12: 13 comments, 2026-01-26 → 2026-08-05, all read | **Dated negative.** Two patch-feedback items (the 200 % achievement question; a 1× graphics request) and eleven jokes; no maker reply and no content discussion |
| F2296-7 | S2296-13: the 2024-10-23 post's page and the newest post's page carry no comment markup, no reply link and no reaction widget | **Structural negative.** Hempuli's blog has no comment facility, so no thread exists under any post, and the brief's third thread is empty by construction |
| F2296-8 | S2296-15: the twelve devlog entries hold six comments: 2025-01-26 "interesting , keep it up!"; 2024-04-08/09 "HELL YEAH", "Oh boy, new enemies to kill and new spell for me to kill myself…", "When will we be able to buy the soundtrack for the new areas?"; 2023-06-24 "Can you make a macOS build pls?" and 2024-04-17 "Whisky works better for me…" | **The thread's content.** Nothing about letters, circles or a hint; the "new areas" line is a soundtrack purchase question. No maker reply |
| F2296-9 | S2296-15 and -14: across all 38 devlog posts (27 comments) the only maker post is 2020-06-30 "No worries, the fan art is so cool. Its always the most fun part of doing these updates :)"; across the 86-comment game page the only maker post is 2019-09-27 "This bug has been fixed and progress should no longer reset upon death :)" | **New as a sweep of the itch record.** The makers do answer on itch, and only about fan art and a save bug; no maker post anywhere in the itch record addresses content, secrets, text or the panels |
| F2296-10 | S2296-14: the 86 game-page comments are platform, price, engine, store-key and performance talk, 2019–2026; the nearest content line is a 2019 player's "There is a story, its just a bit hidden … almost entirely contained on the emerald tablets hidden around the world" | **Dated negative.** The makers' own storefront comment thread never discusses the eyes, a glyph, a cipher or a panel |
| F2296-11 | S2296-16: in the 2023-09-04 thread Hempuli replies twice, "The fix for getting MacOS support working again would almost certainly also add Steam Deck support" and a framerate answer; in the 2024-02-01 thread no maker posts; a 2023-09-05 player asks "Any chance for more secrets and more endgame content?" and receives only another player's joke | **New, and the nearest content question in any port-era thread.** The maker answers technical questions and not the content one; the 2024 port then added the letters without a note (2293). Limit: silence is not a statement about the letters |
| F2296-12 | S2296-1, -3…-19 together: no body dated after 2026-12-07 20:50 UTC mentions Noita, the makers, a secret, a glyph or the eyes; Google News's newest is 2026-12-05, Bing's 2026-10-13, the Mastodon tag's 2026-12-05, Wikipedia's revision 2026-12-05, Bluesky's `/noita` search 2026-12-07 18:13 (before the cut) | **The sweep's answer.** The maker-side record of how the panels were made gains nothing in this delta; the negative is for the five-hour window only and says nothing about the glyphs themselves |
| F2296-13 | S2296-20: the ESA events page's embedded list gives each event's comment count and forum topic id (port 103/topic 6757179594733588932; 1.C3 13/690873811210379226; FLAC 5; OST 7; "fixing the issues" 42; MacOS 32), and the Noita announcement pages return "Steam Community :: Error" | **Method, not content.** It is how the threads were found and why Noita's own threads are refused; the port thread's count and topic id are how it was reached |
| F2296-14 | S2296-2: the whole release-notes page, 2,089 lines, every entry from Oct 1 2019 to Jan 25 2025: **zero occurrences of "eye", "glyph", "cipher" or "alphabet"**; five "font" lines, all modding or translation (`A fix broke some translation mods that used custom fonts`; `Lua - added font and scale options to GuiText`); the six "rune" lines are the Runestone item; the single "puzzle" line is `Added new puzzle rooms to Temple of the Art and Snowy Depths`; the 31 "secret" lines are `secret spells`, `secret quest`, `secret perk`, `4 new hidden areas` and the like; the one text-rendering fix is `Text in tablets and books didn't display correctly in all languages` | **New as a whole-corpus sweep, and the sharpest negative in the step.** Across the game's entire official change history the makers write about secrets, hidden areas, puzzling rooms and tablet text, and never once about eyes, glyphs, a cipher or an alphabet. Limit: release notes describe changes, not existing features, so a feature shipped silently would not appear — which is exactly the 2293 finding for the ESA letters |
| F2296-15 | S2296-1: all 58 maker announcements in the 101-item register, read in order 2019-09 → 2025-01: the only "eye" is the figure of speech `We'll still keep an eye out for bugs` (2021-03-30); no occurrence of glyph, cipher or alphabet; the Epilogue 2 note's content sentence is `new spells, new enemies, new bosses, a new area and new secrets`, and its `new secret quest` and `a new easter egg` lines name nothing further | **Dated negative, complete for the register.** The makers' own announcement voice never names the panels either; the nearest they come is "new secrets" in general. Limit: the same one as F2296-14 — announcements list what changed, not what was always there |

## Ideas

**None accepted.** Two candidates were weighed and rejected under the rule that an idea must predict something about
the published glyphs or how they were made:

- *The makers never answer content questions in public (they answer fan art, saves and framerates), so the panels
  cannot be a maker-held puzzle with a published key.* This predicts a maker's silence, not a property of the glyphs;
  its only reading-side form is the already-held "no plaintext-level structure" null family. A prior, not an idea.
- *Because the 2024 port added lettered pillars with no release note while every other feature in that port is
  listed, added text is the one thing this maker does not list; a panel feature should therefore be datable by its
  absence from every note.* The absence is already held (2293) and the inference tests nothing on the glyphs
  themselves; recorded as a route note, not an idea.

## Refusals and unread routes (dated)

- **SteamDB live depot page**, `steamdb.info/app/881100/depots/`, 2026-12-08 01:48 UTC: HTTP 403 (Cloudflare). The
  archived capture route was used instead and holds no newer copy.
- **Noita Steam announcement pages**, gids 1789580505373683, 5759616966682704391 and 5963414363405972831,
  2026-12-08 01:57 UTC: "Steam Community :: Error" to an anonymous request. The makers' own announcement threads are
  refused; the Steam news API had already served the announcement bodies.
- **Spelunky Showlike / Into the Depths RSS**, `spelunky.showlike.libsyn.com/rss`, 2026-12-08 01:53 UTC: TLS
  handshake failure (`tlsv1 unrecognized name`) on https and a 301 to the same failing host on http; one row, not two.
- **Instagram `@noitagame`**: unchanged login wall (held at S2287-20), not retried.
- **`hempuli.com/blogblog/archives/category/games/esa-2`**, the only maker-blog address a thread gave (a 2024-02-01
  player's link), 2026-12-08 02:12 UTC: HTTP 404 on that path and on `/blogblog/`; the live blog is the
  `index.php?rule=` site already held, so the link is dead rather than unread.
- **Steam client, login and any download**: not used at all.

## Summary

Nothing was published on any named maker or game surface between the record's five-hour-old cut and this read: the
newest official Noita note and build are still 25 January 2025, and every account, feed, storefront, build list,
archive and index is exactly where 2287 left it. The comment threads under the 2024 port announcement, the 2026
Version 1.C3 note, the twelve itch devlog entries and the 2024-10-23 blog post were read for the first time, and none
of them contains a maker or porter reply about the added letters, the circles, new content or a hint; the blog turns
out to have no comment facility at all, so that thread does not exist. The makers do reply on itch, but only twice in
the whole record, once about fan art and once about a save bug, and in the port's lead-up Steam threads the maker
answers technical questions while a player's request for "more secrets and more endgame content" goes unanswered.
So the second half of the question answers itself: no maker-side body the record does not hold says anything about the
first glyph (label 66), its splits at 2, 5, 9, 20 and 24, the 83-label set, or the East/West sets, and the held
record's own vocabulary never reaches for them either. The territory is current as of 2026-12-08; nothing readable
appeared, nothing was tested, and the next step in this lane would be a re-run of this same delta after new material
exists, not a new field.
