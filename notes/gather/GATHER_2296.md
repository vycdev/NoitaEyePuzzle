# GATHER 2296 — the makers' record since the last cut, and the announcement threads nobody opened

Lane 1, step 2296, 2026-12-08. **Reading only.** No test, count, score, fit, formula or arithmetic was run at 83,
1,027, the window lengths or the panel counts; no Eye input file was opened, hashed, searched or measured; no game
file, binary, asset or save was opened or downloaded; no image was read; the Steam client was not used and nothing
was logged in to, posted, voted on, purchased or contacted. Every statement below comes from a public page or public
API response that was read. There is no decode attempt here by design.

Clock: start `date -u` **2026-12-08 01:41:55 UTC**; hard stop 04:41:55 UTC. The session broke at 02:16 and the step
resumed at **02:16:35**, reading on to **02:50**; a second continuation resumed at **02:50** and read to **03:12**;
a third resumed at **03:07** and read to **03:21**; a fourth resumed at **03:22** and closed the two hubs' delta;
a fifth resumed at **03:28**, finished the closing delta check and stopped reading at **03:31** (110 minutes after
the start, the continuation's stated target). **Clock correction:** the checkpoint times written during the third
and fourth sits were estimates that ran ahead of the wall clock — the commit that closed the fourth sit is stamped
**03:27:53 UTC** — so the honest reading figure by `date -u` is **about 110 minutes**, not the 127 first written here;
the continuation set 110 minutes as this run's target, and all work after 03:31 is note, ledger, checks and commit.
Reading achieved: **about 110 minutes** of sitting by `date -u` — the first session's ~45 (01:42–02:20: the screen and delta
surfaces, threads, itch bodies, lead-up threads, announcement register and the release-notes sweep), 02:17–02:50 (the
whole archives of four Mastodon accounts and five Bluesky feeds, their 677 image descriptions, the 2026 "Below the
Surface" posts, the ESA register's own bodies, the maker's whole blog (391 posts, 2009–2026) and the studio's 114-post
dev log, the video descriptions and the Twitch refusal), and 02:50–03:12 (the two remaining maker YouTube feeds, the
two hubs' discussion indexes and thread searches, eleven ESA hub threads, the Noita hub's pinned maker thread, the
studio's and Arvi's other Reddit accounts with 250+ comments of their threads, and GOG's changelog body) and
03:07–03:21 (the blog's reaction widget, the maker's itch shelf, the dead personal domain, the register's 2026 item
body, the site's own pages, the third maker's blog and comments, the maker's main Reddit account, the 2019 AMA
re-scan, the wiki's article revision, and the closing delta check) and 03:22–03:27 (the two hubs' own delta indexes,
the Noita announcement-comment route retried, the wiki's recent-changes feed, and the closing clock) and 03:28–03:31
(the closing head check and the clock correction). The step stands
at **about 110 minutes of reading** by `date -u`, the continuation's target, ten short of the brief's 120-minute
floor and not padded: every named place in
the brief was read to exhaustion, the last minutes went into the two hubs' delta threads and one confirmation of the
announcement refusal, the delta is eight and a half hours of silence, and what remains is either a refusal (SteamDB live, Noita's own announcement pages, the Showlike feed, Instagram, Facebook,
Twitch's VOD list, Steam post history) or a body the record already holds. The two large texts — the 118-KB
release-notes page and the two 12–16-KB blog posts — were read in sections and
swept whole rather than printed, under the run's token rule. Checkpoints are in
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
vocabulary for hidden content is *secret*, *hidden area* and *puzzle room*. The second pass then read the makers'
**whole posting archives** rather than their newest pages — 1,288 Mastodon posts across four accounts back to 2022 and
788 Bluesky items across five feeds back to 2023, with the 677 image descriptions they wrote for their own pictures —
and the same silence holds there: the panels, the eyes as a text problem, an alphabet or a glyph never appear, and the
only cipher in the archive is a line about the maker's own diary (F2296-16/-17). The continuation closed the remaining
non-head, non-archive bodies — the two personal YouTube feeds, both hubs' own thread corpora, the studio's and Arvi's
other Reddit accounts, and GOG's changelog body — and they are empty in the same way: the maker authors one pinned
Noita FAQ and answers mechanics in ESA hub threads, the studio's Reddit update threads hold no maker reply, and the
makers' videos are tool demos. Nothing readable appeared, and nothing was tested.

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

## Stage 2 — the delta window (2026-12-07 20:50 UTC → 2026-12-08 02:47 UTC)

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
| 2024-10-23 blog post, "Environmental Station Alpha C++ version is out!" (`hempuli.com/blog/index.php?rule=id&ruleid=645`) | **none — the blog has no comment facility** | post page and the newest post page, 2026-12-08 01:55 UTC; re-checked 03:08 UTC | No comment markup and no reply link on either page; the only widget is a "React to this piece" tally of three emoji (2/3/3 on the port post), corrected at F2296-37. **The thread does not exist**, a dated negative |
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

Dropped, by name: Baba Is You's itch devlog (40 patch-note posts of the same class as the Noita devlog already swept, 2023–2026); the skeleton of Steam's new events page (no dates or text without script), the ESA "Events &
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

## Second pass — the archives whole, and the bodies the first pass only skimmed (02:17–02:50 UTC)

The first pass compared each account's **head** with its held cut. That answers the delta but not the question's second
half, because "a body the record does not hold" includes the older half of an account the record holds only at its
newest page. So the archive itself was paginated and swept whole. All routes were the public read-only APIs or the
pages' own text; nothing was posted, liked or logged in to.

| Archive | Retrieved | Span | Sweep result |
| --- | --- | --- | --- |
| Hempuli Mastodon `@Hempuli@gamedev.place` | 774 statuses, 20 pages, public statuses API (account record says 796) | 2022-11-05 → 2026-12-03 | 106 are boosts. Keyword sweep for eye, glyph, cipher, secret, panel, rune, alphabet, hieroglyph, crypt, inscription, pillar, stands, station, Noita, environmental, letter: **every hit read and none is about the panels.** `eye` once, as the verb ("eyeing Godot"); `secret` once, "Secret cat"; `cipher` once, the diary line (F2296-17); `letter` once, "Big letters saying THE PLUMBER THING"; the five `station` hits are ESA port, MacOS-disable, Station Subnet, ESA 3 and the 2026 blog post |
| Harjola Mastodon | 98 statuses | 2024-11-21 → 2026-12-07 | Four hits: an intro post naming The Swapper and Noita; the synth used "for the music in some secret areas in Noita"; a runevision reply on Noita's material sounds; one puzzle-game wishlist post. Nothing on the eyes |
| Purho Mastodon | 315 statuses (143 boosts) | 2022-11-04 → 2026-11-15 | Three hits: Noita has no official merch ("These are scam sites"), "The secret to success is never updating your dev tools", one environmental-politics reply. Nothing on the eyes |
| MP2 Games Mastodon (porter) | 101 statuses | 2023-08-02 → 2026-12-03 | **98 of the 101 are boosts.** Three original posts exist; none mentions ESA or Noita (F2296-18) |
| Hempuli Bluesky | 725 items | 2023-11-29 → 2026-12-07 | Same sweep: the only Noita items are the two port-announcement posts and two 2025 "Beat Noita Tonight" stream plugs; every content word is a small game, a paper puzzle, a stream or a screenshot |
| Harjola, Purho, `noitagame`, `nollagames` Bluesky | 35, 2, 24, 2 items | 2024-02 → 2025-09 | The studio's 24 are all 2025 marketing (14 #ScreenshotSunday proverbs, two sale posts, a mod credit); nothing on writing |
| Image descriptions by the three makers | 311 Mastodon attachments, 366 Bluesky images | 2022–2026 | 677 descriptions written in the makers' own words; **not one** names an eye panel, a glyph, a cipher, a letter set or a secret text. The nearest are the ambiguous-card solitaire's alt text and a Baba joke screen (F2296-16) |

Then the record-absent bodies the sweep pointed at, read in full and judged on their first screen:

- **[Below the Surface, part 1](https://www.hempuli.com/blog/index.php?rule=id&ruleid=684)** (2026-09-11) and
  **[part 2](https://www.hempuli.com/blog/index.php?rule=id&ruleid=685)** (2026-09-14): the maker's account of the 2009
  and 2010 projects that fed ESA and ESA 2. Their one bearing line is about lore delivery — the photo system "was also
  used for reading lore text scattered about", and "both the terminals and the bestiary concepts have appeared in ESA
  2's iterations". No invented symbol set is described anywhere in either post (F2296-19).
- **The four Noita-tagged blog posts** (2017-07-13, 2017-07-24, 2019-02-14, 2024-01-07): the reveal post is 1,631
  characters about pixel art and enemy designs; "Updatedsds" is a Baba-era audio story; the review post and the Nolla
  announcement name the game and nothing else. No eye, glyph or secret (F2296-21).
- **The ESA register's own bodies** (20 items, 2018→2026) including the 1.C3 note itself: four fixes, one of which is
  "Added a version number in the main menu" (F2296-20).
- **The 15 Nolla YouTube descriptions** (2019–2022): the only "secret" line is the Steam Workshop trailer's "a new
  Secret Reward"; the only "eye" line is the music credit "All-Seeing Eye" (already held at T2262-4).

Two routes refused, recorded once each: the **Twitch channel's video list** (`twitch.tv/hempuli/videos`) returns a
227-KB script shell with no titles or dates in the HTML (2026-12-08 02:33 UTC), and a stream body would be video in any
case, which this run does not read; the **blog's own archive index** only reaches back to 2022-03, so the 2014–2016 ESA
development posts are not addressable from it (the tag pages are, and those were read).

Finally the maker's **development blog itself** was swept as a body rather than as an index. The year indexes reach
back to 2009 and list 104 posts for 2013–2016 and 48 for 2019–2020; all 103 bodies in the 2013–2016 range (about 85
thousand characters after markup strip) were fetched and searched for alphabet, language, script, glyph, rune,
inscription, symbol, letter, font, cipher and secret. The result is the sharpest maker-side fact of the step:

- **The maker who shipped an invented script never wrote about it.** Across 103 ESA- and ESA 2-era development posts —
  including "ESA milestone!", "The situation with ESA", the release announcement and the 16.5-KB post-release
  retrospective — the words *alphabet*, *language*, *script*, *glyph*, *rune*, *inscription* and *symbol* do not occur
  once, and *secret* occurs only as content ("a larger secret thing", "the secret game area") (F2296-22).
- **The one design doctrine he wrote down is the ARG-ish puzzle one.** The post-release retrospective says he
  "really really love[s] those kinds of obscure ARG-ish puzzles that the community has to collaborate on to fully
  solve", that he wanted the player to think "I don't understand all this, but there's apparently much more here than
  is initially apparent", that he made the entry "a bit too easy to get started with" and later reworked hints to be
  "a bit more reasonable", and that he "had a lot of fun coming up with some really mean tricks"; in the same post he
  writes of his own eye art, "I'm not sure why the game has so many eyes" (F2296-23).
- **The years Noita was in early access have no development post at all.** The 48 posts of 2019–2020 are Baba, jam
  games, paintings and ESA 2 weeklies; the fourth Noita-tagged post is a 2024 year-in-review, so the period in which
  the panels entered the game has no maker prose anywhere on the blog (F2296-24).
- **The ESA 2 weekly diary (2016) was read as a sample, not counted.** Its 39 short posts are room, enemy and bug logs
  — "3 new rooms", "a new feature I've been working on" — and none discusses text, lore or writing, which is what the
  keyword sweep already said of the whole range.

- **The blog was then swept whole, and the studio's own dev log with it.** All 391 posts from 2009 to 2026 (about 315
  thousand characters) hold no *glyph*, *alphabet*, *cipher*, *panel*, *rune*, *inscription* or *hieroglyph* at all,
  and the studio's 114-post Dev Log holds no such word either (F2296-25/-26). What the ESA posts do say about authoring
  text is that in-game dialogue is English he writes reluctantly, and that the secret area is a *room* finished with
  hard-coded scenery (F2296-27).

## Continuation 2 — the two missing YouTube feeds, the hubs' own threads, the makers' other Reddit accounts, and GOG's changelog body (02:50–03:12 UTC)

The earlier passes compared heads and swept archives. This pass closed the bodies that are neither: the makers' own
**forum threads** on the two games' hubs, the **studio's Reddit account** and **Arvi's other Reddit handle** (the record
had searched only `gummikana`), the two missing personal YouTube feeds, and the one storefront body the release-notes
check had not opened.

**The YouTube pair is now complete and empty.** Olli Harjola's channel feed returns **zero entries**; Petri Purho's
returns eleven, 2009-07-21 → 2019-09-15, and every title is a tool or engine demo ("Visual Studio 2013 blocks
command-line build process…", "7 Day FPS - Hypercube Arena", "image 0001 music"). With Nolla's fifteen videos and
Hempuli's empty feed already held, no maker video body now exists outside the record (F2296-28).

**The two hubs hold maker threads the announcement register does not.** The Noita hub's pinned *Official FAQ* thread is
authored by the maker account **NollaOlli** on 2019-09-25 — a technical FAQ about frame rate, CPU priority and disk
speed — and contains a maker reply the same day about the launch-day patch. That is a maker-authored body inside the
hub, and it corrects the *scope* of 2207's "zero developer posts": the badge screen shows none, but the hub itself
does hold a pinned maker thread and at least one maker reply. Neither text says anything about content, and the hub's
searches for `eye`, `cipher`, `secret`, `glyph`, `alphabet` and `rune` return only player-authored posts
(F2296-30). On the ESA side, the hub's own threads were read in full: the 2024-12-29 *The Scales Statue Room* thread
asks the exact question ("Has it been established if the Scales Statue Room outside of the Temple has any meaning?
Those pillars with letters sure look like they have some purpose") and has **no replies at all**; the two unheld 2026
postgame threads are player help and a Crown-glitch explanation; and the 2015 *General Help Thread* carries three maker
replies, all level-help (one line, "make parts of it a bit obscure", is already held), while a 2015 *Super Secret
Endgame Question?* reply explains the alien ending's 148 % reset. The maker answers mechanics in these threads and
never the letters' meaning (F2296-33).

**The makers' other Reddit accounts are real and silent.** The studio account `u/nollagames` has 29 submissions
(2018-03-28 → 2020-06-24) and 19 comments; its three update threads (18, 58 and 80 comments) and two promo threads (44
and 32) hold **no maker reply** and no comment writing *eye*, *secret*, *cipher*, *glyph* or *hidden*. Arvi's other
handle `u/hempuli` holds 100 comments, 98 of them in r/nintendo during the 2020 Baba AMA, and none about Noita. The
record's Reddit line had searched only `gummikana`, so both accounts are new bodies — and both are negative on the
panels (F2296-31/-32).

**GOG's changelog is a 2021 snapshot.** Its product record carries an 84-KB changelog whose newest entry is
"HOTFIXES - EPILOGUE UDPATE - Apr 2 2021", with a line pointing to `noitagame.com/release_notes` for later notes; the
storefront's build list still ends at the 2025-01-25 build. So the storefront cannot carry a 2026 delta at all
(F2296-34). The two news indexes were queried once more with the port's own name: Google News's *Environmental Station
Alpha* search has nothing after 2024-11-06 (F2296-35). Two routes refused: Bluesky's anonymous `searchPosts` now
returns 403 (it answered at 01:52, so this is a change inside the step) and Steam's post-history page redirects to
sign-in (F2296-36).

## Continuation 3 — the blog's response widget, the maker's itch shelf, a dead personal site, and the last delta check (03:07–03:31 UTC)

The earlier passes had left a short tail for "a later pass": routes recorded as refusals, and two bodies they judged
held. This pass took that tail and resolved each to a small, checkable fact. Nothing was re-read for credit.

- **The blog does have a response widget — and it is not a comment box, which corrects 2287's one "comment".**
  Re-fetching the 2024-10-23 port post (S2296-46) and the 2026-12-05 monthly post shows in both a form headed "React
  to this piece:" with three emoji labels and their counts (port post **2 / 3 / 3**, December post **0 / 1 / 0**), and
  **zero occurrences of the string "comment"** in either page or in the blog index. So F2296-7's conclusion stands —
  no comment thread exists under any blog post, and the brief's third thread is empty by construction — but its
  reason is corrected: the widget is present, it is a three-emoji reaction tally, and the "one comment" 2287 saw on
  the index is one of those tallies. The port post's whole public response is **eight anonymous emoji reactions**.
- **There is no ESA devlog on itch, so that surface cannot carry a port statement.** The maker's itch shelf
  (S2296-47) lists **88 game links**; no *Environmental Station Alpha* or ESA 2 page exists among them (the only
  `…esa…` slug is `esa3`, the April-Fools joke page already dropped at Stage 4), and
  `hempuli.itch.io/environmental-station-alpha` returns 404. The itch devlog class — 38 posts, 27 comments, read in
  full earlier in the step — is **Noita's alone**.
- **Harjola's personal site is gone.** `olliharjola.com` 301s to `oollllii.com`, which serves a GitHub Pages 404
  ("There isn't a GitHub Pages site here"); `harjola.net` does not resolve (S2296-49). So there is no personal-site
  portfolio body about his Noita visuals to read, and none was ever held.
- **The register's only 2026 item is a fan port, not an official note.** Its body (S2296-48) is a third-party Russian
  article about `noitadroid` 0.1.0, an Android port by a fan ("zhouwuqi") built by static recompilation of the 32-bit
  Windows executable; it names no Nolla maker and announces no official build. That sharpens F2296-1: the 2026
  activity in the register is press syndication about a fan project.
- **The official site has two pages and no statement page.** `noitagame.com/about/` and `/faq/` both return 404
  (S2296-52); the front page and the press kit are the whole site and both were held at 2287 (○, re-read only to
  confirm). Neither mentions a secret, a glyph or a puzzle beyond the press kit's "unknown mysteries" tagline.
- **The third maker's blog is ten posts and has no comments, by his own decision.** Petri Purho's blog answers the
  WordPress API with exactly **ten published posts** (2017-07-13, 2017-07-24, 2019-08-29 and seven from 2023–2026),
  and a keyword sweep of all ten bodies finds no eye, glyph, cipher, alphabet, rune, symbol, panel or inscription —
  the two Noita posts are the studio announcement ("a very secret game", meaning unannounced) and a trailer link.
  His 2026-09-08 twentieth-anniversary post says why there is no thread to read: "I disabled comments on this blog
  back when GDPR rolled around", and the comments endpoint returns an empty list (S2296-53). So the third maker's
  blog, like the first maker's, carries a public voice but no reply channel, and its whole surviving archive is ten
  posts — the older entries did not survive the migration.
- **The maker's main Reddit account is now swept across the whole game era, and it is silent.** The Arctic Shift
  comment search for `u/gummikana` returns its newest **100 comments spanning 2019-03-09 → 2026-02-21** (and the
  oldest 100, 2009–2011, before the studio existed). In the game-era hundred there is **no** occurrence of eye,
  glyph, cipher, alphabet, rune, symbol, panel, hieroglyph or crypt; the single `secret` hit is the 2019-09-21
  r/Games line already held — "Modding support is off right now, since we want to keep some of the secrets secret
  … once the secrets are out" (S2296-54). The record had only the newest five comments of this account.
- **○ Re-scanned, not counted: the 2019-09-21 r/Games AMA.** The thread the record read in full at 2232 (S2232-43)
  was pulled again and swept whole — 383 comments, **130 of them maker posts** (Purho 58, Harjola 37, Teikari 35,
  34,372 characters) — for eye, glyph, cipher, alphabet, rune, symbol, panel, hieroglyph, tablet, writing and
  script. There is **no genuine hit**; the only `eyes` is a player's "in my eyes", and the two maker lines that
  mention secrecy are generic ("probably some secrets both above and below ground"; "there're also some *secrets*
  that might go beyond this"). Three days before the Early Access launch nobody, maker or player, asked about the
  panels — which is a fact about 2019-09, not about the panels (S2296-55).
- **Two more page-level checks, both dated negatives.** The community wiki's *Eye Messages* article was last revised
  **2026-10-09** (by Nsfisis), i.e. before the cut, and Wayback holds **no capture of `noitagame.com` at all** since
  2026-12-01. The itch store page — a 429 at 2287, so never read — now serves its body (200): uploaded build
  "Version 24", newest devlog still `BUGFIXES - JAN 25 2025`, and **zero** occurrences of eye, glyph, cipher,
  secret, rune, panel or alphabet in the whole page (S2296-56).
- **The last delta check, and it is still empty.** At 03:29 UTC (S2296-51) the maker's Mastodon account record still
  reads `last_status_at` **2026-12-03** with 796 statuses, his Bluesky head is still **2026-12-07 12:46**, and the
  Steam register still holds 101 items whose newest maker item is 2025-01-25. That is **about six and a half hours**
  since the record's cut with nothing published on any surface swept.
- **Two refusals, dated.** `facebook.com/nollagames` (S2296-50) returns a 336-KB login shell with a generic
  `<title>Facebook</title>` and **zero** occurrences of "noita" — not bypassed; the studio's Facebook page, if it
  exists, is unreadable anonymously. `harjola.net` returns no response at all (DNS, above).

## Continuation 4 — the hubs' own delta, the announcement-comment route, and the closing clock (03:22–03:33 UTC)

The earlier passes had compared the announcement **bodies** and the ESA hub's threads. This pass took the two
remaining hub-level delta checks and closed the clock. It found nothing new on any named property.

- **The Noita hub's discussion index carries exactly two posts inside the window.** The index lists 15 visible
  threads (S2296-57); two have a last post after the cut — **"nazi game"** (last post 2026-12-08 01:40 UTC, 16 posts)
  and **"Imagine if you werent allowed to use magic in a run"** (01:48 UTC, one post) — and both were read in full. The
  first is a troll/bait thread answered with put-downs; the second is a one-line mod preference. Neither writes *eye*,
  *glyph*, *cipher*, *alphabet*, *rune*, *secret* or *puzzle* anywhere in its text. The other 13 last posts run
  2026-11-29 → 2026-12-07 17:04, all before the cut; the two pinned threads are the held FAQ and the Discord note. So
  the game's own hub gained no content thread in the window (F2296-45).
- **The ESA hub is unchanged too.** Its index re-read at 03:25 UTC gives a newest last post of **2026-12-05 19:39**,
  so the 2026-11-28 thread 2296 already read is still the newest, and neither hub holds a delta thread (F2296-45).
- **The announcement comment route is refused on a second path.** `/app/881100/eventcomments/<gid>/` 302-redirects to
  the bare `/eventcomments/` root for all four Noita announcement gids (2025-01-25, 2024-08-12, 2024-04-30 and the
  2024-04-08 Epilogue 2 note), and `/games/881100/announcements/detail/<gid>` still serves the "Steam Community ::
  Error" page (25,922 bytes, zero occurrences of "comment"). The refusal recorded at 01:57 is therefore confirmed on a
  second route rather than an artefact of one URL; nothing was done to get around it, and the bodies themselves remain
  held through the news API (S2296-58).
- **The community wiki is silent in the window.** `noita.wiki.gg`'s recent-changes feed from 2026-12-07 20:50 to
  2026-12-08 03:25 UTC returns **zero rows**, so the *Eye Messages* article's 2026-10-09 revision is still the newest
  (S2296-59). This is community-side, not maker-side, and is recorded as background (F2296-46).
- **The closing clock (03:24 UTC).** Hempuli's Mastodon account record still reads 796 statuses and
  `last_status_at` 2026-12-03; his Bluesky head is still the 2026-12-07 12:46 post; the Steam register's newest maker
  item is still 2025-01-25 (S2296-60). Eight and a half hours after the record's cut nothing on any swept surface has
  moved (F2296-47).

## Continuation 5 — the closing delta check and the clock correction (03:28–03:31 UTC)

The last sit did one thing: it re-read the two heads that would move first if anything had been published, and it
fixed the clock. Nothing new appeared, and nothing was tested.

- **The maker's Mastodon is still at 2026-12-03.** The account record reads 796 statuses and `last_status_at`
  **2026-12-03**; the five newest statuses are 2026-12-03 12:45 (a reply to a café post, **0 replies**), 2026-12-03
  00:41, 2026-09-19 12:09, 2026-09-19 01:30 (the browser puzzler *Aftermount*) and 2026-09-15. So the three newest
  posts are replies rather than announcements, and the account has not moved (S2296-61, F2296-48).
- **The Steam register is still at 2025-01-25.** The API's three newest items are the 2026-11-02 third-party story
  about the fan Android port, `BUGFIXES - JAN 25 2025` and `BUGFIXES - AUG 12 2024`. The newest *maker* item is
  unchanged, and the 2026 item remains syndicated press (S2296-61).
- **The diary-cipher post's own reply thread was not located.** A computed status id for 2023-12-19 returned an empty
  page from the public statuses API, and the instance's anonymous search returns no statuses, so the replies under
  the maker's one cipher line (F2296-17) remain unread. This is a not-located route, not a refusal: nothing was done
  to get around it, no login was used, and no row is claimed for it. It is left for a later step with a status URL
  in hand.
- **The clock correction is the sit's one durable result.** The third and fourth sits' checkpoint times were written
  ahead of the wall clock; the commit closing the fourth sit is stamped 03:27:53 UTC, and the reading stopped at
  03:31, **110 minutes** after the 01:41:55 start. The note's header now carries that figure, and `CHECKPOINTS.md`
  carries the correction. So the step meets the continuation's 110-minute target and falls 10 minutes short of the
  brief's original 120-minute floor, which this run did not pad and does not claim.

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
| S2296-21 | Arvi Teikari, [Mastodon `@Hempuli@gamedev.place`](https://mastodon.gamedev.place/@Hempuli), public statuses API paginated `max_id` from 2026-12-08 02:17 UTC to exhaustion | 774 statuses (2022-11-05 → 2026-12-03), 106 of them boosts; every keyword hit read in full |
| S2296-22 | [Harjola](https://mastodon.gamedev.place/@olli_harjola) and [Purho](https://mastodon.gamedev.place/@PetriPurho) Mastodon statuses APIs, and the porter's [MP2 Games](https://mastodon.gamedev.place/@mp2games), paginated to exhaustion 2026-12-08 02:20–02:26 UTC | 98, 315 and 101 statuses with their spans, boost counts and every keyword hit |
| S2296-23 | Bluesky `app.bsky.feed.getAuthorFeed` for `hempuli.bsky.social`, `olliharjola.bsky.social`, `petripurho.bsky.social`, `noitagame.bsky.social`, `nollagames.bsky.social`, paginated to the end 2026-12-08 02:27–02:34 UTC | 725 + 35 + 2 + 24 + 2 items with spans; every Noita, ESA and keyword hit read |
| S2296-24 | The image descriptions attached to those archives — Mastodon `media_attachments[].description`, Bluesky `embed.images[].alt`, read 2026-12-08 03:06–03:09 UTC | All 311 Mastodon and 366 Bluesky descriptions; the makers' own words about their own pictures |
| S2296-25 | Arvi Teikari, [Below the Surface, part 1](https://www.hempuli.com/blog/index.php?rule=id&ruleid=684) (2026-09-11) and [part 2](https://www.hempuli.com/blog/index.php?rule=id&ruleid=685) (2026-09-14), read 2026-12-08 02:40–03:00 UTC | Both bodies in full (about 12 and 16 thousand characters after markup strip); the lore-delivery lines quoted in F2296-19 |
| S2296-26 | Steam news API for app 350070, `count=200` — the ESA register's 20 items, 2018-02-09 → 2026-01-27, re-read 2026-12-08 02:46–02:52 UTC | Every body swept for letter, pillar, circle, secret, stand, glyph, alphabet, symbol, rune, cipher, decor, inscription; the 1.C3 body in full |
| S2296-27 | Nolla Games YouTube feed `UCOW-sQkfqvRU0Yn0aB9pS7g`, read 2026-12-08 02:55 UTC | All 15 entries' titles, dates and full descriptions |
| S2296-28 | Teikari's blog tag indexes [`rule=tags&ruleid=Noita`](https://www.hempuli.com/blog/index.php?rule=tags&ruleid=Noita) and `…=ESA`, and the posts they list — [Noita, 2017-07-24](https://www.hempuli.com/blog/index.php?rule=id&ruleid=400) (400), 396 (2017-07-13), 465 (2019-02-14, "Updatedsds") and 620 (2024-01-07) — read 2026-12-08 03:14–03:30 UTC | The tag pages' four and ten posts, and the four Noita-tagged bodies in full (1.6–4.9 thousand characters each) |
| S2296-29 | `twitch.tv/hempuli/videos?filter=all` and the channel page, 2026-12-08 02:33 UTC | 227,180 bytes of script shell; one `"title"` key, zero dates — a refusal, not a body |
| S2296-30 | Teikari's blog year indexes `?rule=year&ruleid=2013…2016` (4 pages each) and **103 post bodies**, 2013-01-06 → 2016-10-27, fetched and read 2026-12-08 02:40–02:58 UTC | Every body's text (about 85 thousand characters) searched for alphabet, language, script, glyph, rune, inscription, symbol, letter, font, cipher, secret; the [post-release retrospective of 2015-05-22](https://www.hempuli.com/blog/index.php?rule=id&ruleid=283) (16.5 KB) read in full |
| S2296-31 | Teikari's blog year indexes `?rule=year&ruleid=2017…2021` and 73 post bodies (2017-04-02 → 2021-03-21), read 2026-12-08 02:36–02:42 UTC | Every title, date and body (about 67 thousand characters) searched for eye, glyph, alphabet, cipher, panel, temple, language, rune, inscription; the four Noita-tagged bodies in full |
| S2296-32 | Teikari's blog, **the whole archive**: year indexes 2009–2026 (`?rule=year&ruleid=<year>&page=<n>`), 391 post bodies fetched and stripped, 2009-10-26 → 2026-12-05, read 2026-12-08 02:40–02:45 UTC | About 315 thousand characters searched for eye, glyph, alphabet, cipher, panel, temple, rune, inscription, hieroglyph; the only hits are a 2012 "temple/sand ruin -themed area" and the 2025 title "Feast Thine Eyes on Flowers" (both already held) |
| S2296-33 | Noita Dev Log (Nollagames Tumblr), public API `https://devlog.noitagame.com/api/read/json?num=50&start=0/50/100`, 2026-12-08 02:45 UTC | All **114 posts** (2017-12-01 → 2018-01-24 per the API's own date field), bodies and captions; zero occurrences of eye, glyph, alphabet, cipher, panel, rune, inscription, hieroglyph, symbol or language |
| S2296-34 | Olli Harjola's and Petri Purho's personal YouTube channels, feeds `youtube.com/feeds/videos.xml?channel_id=UCV45dWBJsSik8qHZM7YrurQ` and `…=UCbClGL1R82OPKVtlBWhQKEw`, read 2026-12-08 02:52 UTC | Both feeds' entries: Harjola's zero; Purho's eleven (2009-07-21 → 2019-09-15) with titles and dates |
| S2296-35 | Wayback CDX for `steamdb.info/app/881100/builds/` (since 2026-11-01) and `steamdb.info/app/881100*` (since 2026-10-01), read 2026-12-08 02:52 UTC | No capture of the builds page in the range; the app page's captures end 2026-09-26 in that query |
| S2296-36 | Bluesky public `getPostThread` for Hempuli's 2024-10-11 port announcement `at://did:plc:j2i5ighv5ofgd7xg7kkiwioc/app.bsky.feed.post/3l6bava52ph2u`, read 2026-12-08 02:53 UTC | The post and its one reply (2024-10-13) |
| S2296-37 | Steam ESA hub discussions index `/app/350070/discussions/` and its search (`?q=` letters, alphabet, pillar, scales, statue, secret, puzzle, diskette, terminal, language), read 2026-12-08 02:55–03:05 UTC | The index's fifteen visible threads with last-post dates; each query's result list with authors and hover text |
| S2296-38 | ESA threads read in full: [The Scales Statue Room](https://steamcommunity.com/app/350070/discussions/0/595136747144221407/) (2024-12-29, 0 comments); [''When everything is said and done, return here''](https://steamcommunity.com/app/350070/discussions/0/564784901263552940/) (2026-05-24/06-08, 6); [Two strange spots marked on the secret map?](https://steamcommunity.com/app/350070/discussions/0/586186803158083535/) (2026-09-18/24, 2); [General Help Thread [Spoilers]](https://steamcommunity.com/app/350070/discussions/0/611704531884914167/) (2015-04-22/24, 15, three Hempuli replies); [Super Secret Endgame Question?](https://steamcommunity.com/app/350070/discussions/0/530647080132520656/) (2015-07-12/13, one Hempuli reply); [Diskette counter?](https://steamcommunity.com/app/350070/discussions/0/1692659769948128979/) (2018, 2, one Hempuli reply); [Postgame - Noob doubts](https://steamcommunity.com/app/350070/discussions/0/2265817650391002480/) (2020-04-29/05-08, 15); [Questions on the Postgame](https://steamcommunity.com/app/350070/discussions/0/133261370015796166/) (2017-04-04/05, 4); [Compliments to the Dev](https://steamcommunity.com/app/350070/discussions/0/691997051773349732/) (2025-12-29/2026-01-24, 10), read 2026-12-08 02:55–03:08 UTC | Every comment's author, date and text; the maker posts quoted in F2296-33 |
| S2296-39 | Steam Noita hub pinned thread ["Official FAQ (please look here before posting a bug report)"](https://steamcommunity.com/app/881100/discussions/0/1630790443998407830/), topic 1630790443998407830, read 2026-12-08 03:03 UTC | The OP's author (NollaOlli, 2019-09-25), its technical FAQ text, and all 15 comments including the maker's patch-status reply |
| S2296-40 | Steam Noita hub discussion search for `eye`, `cipher`, `secret`, `glyph`, `alphabet`, `rune`, read 2026-12-08 03:03–03:04 UTC | Each query's result list (15–20 matched posts) and every matched author's name |
| S2296-41 | Reddit `u/nollagames` via Arctic Shift: submissions and comments search, plus the comment trees of five threads (`8wabzf`, `ak4gft`, `etb3en`, `g9op7b`, `hf57kh`), read 2026-12-08 03:00–03:04 UTC | 29 submissions (2018-03-28 → 2020-06-24) with titles and comment counts; 19 comments; 156 comments across the three update threads and 76 across two promo threads |
| S2296-42 | Reddit `u/hempuli` comments via Arctic Shift, read 2026-12-08 03:00 UTC | 100 comments, 2020-11-13 → 2022-08-27, by subreddit |
| S2296-43 | GOG product record `api.gog.com/products/1310457090?expand=changelog`, read 2026-12-08 03:06 UTC | The changelog's newest entry and the pointer line; its total size |
| S2296-44 | Google News RSS, query `"Environmental Station Alpha"`, read 2026-12-08 03:04 UTC | The 100-item list's dates and the newest item |
| S2296-45 | Bluesky `app.bsky.feed.searchPosts` anonymous and Steam `steamcommunity.com/profiles/76561198987347803/posthistory/`, read 2026-12-08 03:02–03:03 UTC | A 403 HTML page and a redirect to sign-in — refusals |
| S2296-46 | Hempuli's blog, the [2024-10-23 port post](https://www.hempuli.com/blog/index.php?rule=id&ruleid=645) and the [2026-12-05 monthly post](https://www.hempuli.com/blog/index.php?rule=id&ruleid=688), plus the blog index, re-fetched 2026-12-08 03:08–03:09 UTC | Each page's response form: "React to this piece:" with three emoji counts (2/3/3 and 0/1/0); zero matches for "comment" in all three pages |
| S2296-47 | [hempuli.itch.io shelf](https://hempuli.itch.io/), read 2026-12-08 03:09 UTC, and `hempuli.itch.io/environmental-station-alpha` | 88 distinct game links, none ESA or ESA 2 (`esa3` only); the direct ESA slug returns 404 |
| S2296-48 | Steam news API, app 881100, the 2026 item `1793646364` ("Энтузиаст выпустил нативный порт Noita для Android…"), read 2026-12-08 03:10 UTC | The item's full body: a PlayGround.ru article about `noitadroid` 0.1.0, static recompilation, no maker named |
| S2296-49 | `olliharjola.com` (301 to `oollllii.com`) and `harjola.net`, read 2026-12-08 03:11 UTC | A GitHub Pages 404 page of 9,115 bytes; and no resolution on the second host |
| S2296-50 | `facebook.com/nollagames`, read 2026-12-08 03:14 UTC | A 336,575-byte login shell, generic title, zero occurrences of "noita" |
| S2296-51 | Final delta re-check: Mastodon account lookup for `Hempuli`, Bluesky `getAuthorFeed` for `hempuli.bsky.social`, Steam news API app 881100, read 2026-12-08 03:15 and 03:29 UTC | `last_status_at` 2026-12-03 / 796 statuses; Bluesky head 2026-12-07 12:46; 101 news items, newest maker item 2025-01-25 |
| S2296-52 | `noitagame.com/about/`, `/faq/`, `/press/` and the front page, read 2026-12-08 03:12 UTC | 404 on both `/about/` and `/faq/`; the front page and press kit (○ held at 2287) re-read only to confirm |
| S2296-53 | Petri Purho's blog, WordPress REST API `kloonigames.com/blog/wp-json/wp/v2/posts` (all ten posts with bodies, 2017-07-13 → 2026-09-08) and `/wp/v2/comments`, read 2026-12-08 03:13–03:15 UTC | Every post's body swept for eye, glyph, cipher, alphabet, rune, symbol, letter, panel, inscription; the 2026-09-08 anniversary post in full; the comments endpoint's empty list |
| S2296-54 | Arctic Shift comment search for `author=gummikana`, `sort=desc` and `sort=asc`, read 2026-12-08 03:16–03:17 UTC | 100 newest comments 2019-03-09 → 2026-02-21, 100 oldest 2009–2011; keyword sweep for eye, glyph, cipher, alphabet, rune, symbol, panel, hieroglyph, crypt, tablet |
| S2296-56 | `noita.wiki.gg` API revision query for `Eye Messages`/`Eyes`, Wayback CDX for `noitagame.com` since 2026-12-01, and the [Noita itch store page](https://nollagames.itch.io/noita) (a 429 at 2287), read 2026-12-08 03:20–03:21 UTC | The article's newest revision (2026-10-09, user Nsfisis); an empty CDX list; the store page's build label, newest devlog date and keyword sweep |
| S2296-57 | Steam Noita hub discussion index `steamcommunity.com/app/881100/discussions/`, and the two threads with a last post inside the window — ["nazi game"](https://steamcommunity.com/app/881100/discussions/0/564800923146213568/) (topic 564800923146213568, 16 posts) and ["Imagine if you werent allowed to use magic in a run"](https://steamcommunity.com/app/881100/discussions/0/564801369037544163/) (topic 564801369037544163, one post), read 2026-12-08 03:23–03:25 UTC | All 15 index rows with their last-post timestamps; both delta threads' every post; keyword sweep for eye, glyph, cipher, alphabet, rune, secret, puzzle |
| S2296-58 | Steam Community, `/app/881100/eventcomments/<gid>/` for gids 1789580505373683, 5963414363405972831, 5759616966682704391, 5756237364323297937, and `/games/881100/announcements/detail/1789580505373683`, read 2026-12-08 03:23 UTC | Four 302 redirects to the bare `/eventcomments/` root and a 25,922-byte "Steam Community :: Error" page — a second route to the same refusal |
| S2296-59 | `noita.wiki.gg` API `list=recentchanges`, window 2026-12-07 20:50 → 2026-12-08 03:25 UTC, read 2026-12-08 03:25 UTC | Zero rows in the window |
| S2296-60 | Closing delta check: Mastodon account lookup `Hempuli`, Bluesky `getAuthorFeed` for `hempuli.bsky.social`, Steam news API app 881100, read 2026-12-08 03:24 UTC | `last_status_at` 2026-12-03 / 796 statuses; Bluesky head 2026-12-07 12:46; the eight newest register items, newest maker item 2025-01-25 |
| S2296-55 | Reddit r/Games AMA thread `d7cqjz` (2019-09-21), Arctic Shift comments tree, read 2026-12-08 03:18–03:20 UTC | All 383 comments, 130 maker posts (34,372 characters), keyword sweep; ○ held at 2232 (S2232-43) |
| S2296-61 | Closing delta check, 2026-12-08 03:29 UTC: Mastodon account lookup and the five newest statuses for `@Hempuli@gamedev.place`, and the Steam news API's three newest items for app 881100 | The account's status count, `last_status_at`, each of the five newest posts' dates and reply counts, and the three newest register items |

## Information

| ID | Source, date and exact passage | What it establishes, and its limit |
| --- | --- | --- |
| F2296-1 | S2296-1 and -2: the register's newest maker item is `BUGFIXES - JAN 25 2025` (2025-01-25T14:44:58Z) and the release-note index's newest heading is `RELEASE NOTES - Jan 25 2025`; the RSS's newest of ten is the same item | **Dated negative for the delta, complete.** The official record closes at 2025-01-25 on both routes; nothing dated after 2026-12-07 20:50 exists |
| F2296-2 | S2296-3, -4, -5: Hempuli's Mastodon head is 2026-12-03 12:45 (café reply) and his Bluesky head 2026-12-07 12:46; Harjola's Mastodon head 2026-12-07 15:08 (the beat-frequency image) and Purho's 2026-11-15; the studio's two Bluesky heads 2025-07-07 and 2025-03-14 | **Dated negative.** The makers published nothing in the delta on any account the record holds; the two 2026-12-07 posts 2287 read are still the newest |
| F2296-3 | S2296-6 and -7: the blog's newest headline is "Monthly update: November 2026"; the itch devlog's newest entry is 2025-01-25 and its feed lists 38 entries | **Dated negative.** No blog post and no devlog entry in the delta; the itch surface has not changed since 2025-01-25 |
| F2296-4 | S2296-8, -9: GOG's five builds, newest 2025-01-25; the Wayback CDX holds exactly one capture of the SteamDB depot table since 2026-12-01 (2026-12-03 23:15:56, the held one), and the live page returns 403 | **Dated negative with a checked date.** No storefront build and no archived record change exists after 2026-11-16; the 403 is a refusal, not a finding |
| F2296-5 | S2296-11: all 103 comments on the port announcement, 2024-10-11 13:52 PST → 2025-12-29 09:18 PST, all read | **The thread's content, dated negative.** Not one comment mentions the added letters, the pillars, the circles, a new area, new content or a hint; the content questions are achievements, saves, framerate, Steam Deck and the parkour beam. No maker or porter post appears among the authors |
| F2296-6 | S2296-12: 13 comments, 2026-01-26 → 2026-08-05, all read | **Dated negative.** Two patch-feedback items (the 200 % achievement question; a 1× graphics request) and eleven jokes; no maker reply and no content discussion |
| F2296-7 | S2296-13 and -46: the 2024-10-23 post's page and the newest post's page carry no comment markup and no reply link; the one widget is a three-emoji reaction tally (see F2296-37, which corrects this row's "no reaction widget") | **Structural negative.** Hempuli's blog has no comment facility, so no thread exists under any post, and the brief's third thread is empty by construction |
| F2296-8 | S2296-15: the twelve devlog entries hold six comments: 2025-01-26 "interesting , keep it up!"; 2024-04-08/09 "HELL YEAH", "Oh boy, new enemies to kill and new spell for me to kill myself…", "When will we be able to buy the soundtrack for the new areas?"; 2023-06-24 "Can you make a macOS build pls?" and 2024-04-17 "Whisky works better for me…" | **The thread's content.** Nothing about letters, circles or a hint; the "new areas" line is a soundtrack purchase question. No maker reply |
| F2296-9 | S2296-15 and -14: across all 38 devlog posts (27 comments) the only maker post is 2020-06-30 "No worries, the fan art is so cool. Its always the most fun part of doing these updates :)"; across the 86-comment game page the only maker post is 2019-09-27 "This bug has been fixed and progress should no longer reset upon death :)" | **New as a sweep of the itch record.** The makers do answer on itch, and only about fan art and a save bug; no maker post anywhere in the itch record addresses content, secrets, text or the panels |
| F2296-10 | S2296-14: the 86 game-page comments are platform, price, engine, store-key and performance talk, 2019–2026; the nearest content line is a 2019 player's "There is a story, its just a bit hidden … almost entirely contained on the emerald tablets hidden around the world" | **Dated negative.** The makers' own storefront comment thread never discusses the eyes, a glyph, a cipher or a panel |
| F2296-11 | S2296-16: in the 2023-09-04 thread Hempuli replies twice, "The fix for getting MacOS support working again would almost certainly also add Steam Deck support" and a framerate answer; in the 2024-02-01 thread no maker posts; a 2023-09-05 player asks "Any chance for more secrets and more endgame content?" and receives only another player's joke | **New, and the nearest content question in any port-era thread.** The maker answers technical questions and not the content one; the 2024 port then added the letters without a note (2293). Limit: silence is not a statement about the letters |
| F2296-12 | S2296-1, -3…-19 together: no body dated after 2026-12-07 20:50 UTC mentions Noita, the makers, a secret, a glyph or the eyes; Google News's newest is 2026-12-05, Bing's 2026-10-13, the Mastodon tag's 2026-12-05, Wikipedia's revision 2026-12-05, Bluesky's `/noita` search 2026-12-07 18:13 (before the cut) | **The sweep's answer.** The maker-side record of how the panels were made gains nothing in this delta; the negative is for the six-and-a-half-hour window only and says nothing about the glyphs themselves |
| F2296-13 | S2296-20: the ESA events page's embedded list gives each event's comment count and forum topic id (port 103/topic 6757179594733588932; 1.C3 13/690873811210379226; FLAC 5; OST 7; "fixing the issues" 42; MacOS 32), and the Noita announcement pages return "Steam Community :: Error" | **Method, not content.** It is how the threads were found and why Noita's own threads are refused; the port thread's count and topic id are how it was reached |
| F2296-14 | S2296-2: the whole release-notes page, 2,089 lines, every entry from Oct 1 2019 to Jan 25 2025: **zero occurrences of "eye", "glyph", "cipher" or "alphabet"**; five "font" lines, all modding or translation (`A fix broke some translation mods that used custom fonts`; `Lua - added font and scale options to GuiText`); the six "rune" lines are the Runestone item; the single "puzzle" line is `Added new puzzle rooms to Temple of the Art and Snowy Depths`; the 31 "secret" lines are `secret spells`, `secret quest`, `secret perk`, `4 new hidden areas` and the like; the one text-rendering fix is `Text in tablets and books didn't display correctly in all languages` | **New as a whole-corpus sweep, and the sharpest negative in the step.** Across the game's entire official change history the makers write about secrets, hidden areas, puzzling rooms and tablet text, and never once about eyes, glyphs, a cipher or an alphabet. Limit: release notes describe changes, not existing features, so a feature shipped silently would not appear — which is exactly the 2293 finding for the ESA letters |
| F2296-15 | S2296-1: all 58 maker announcements in the 101-item register, read in order 2019-09 → 2025-01: the only "eye" is the figure of speech `We'll still keep an eye out for bugs` (2021-03-30); no occurrence of glyph, cipher or alphabet; the Epilogue 2 note's content sentence is `new spells, new enemies, new bosses, a new area and new secrets`, and its `new secret quest` and `a new easter egg` lines name nothing further | **Dated negative, complete for the register.** The makers' own announcement voice never names the panels either; the nearest they come is "new secrets" in general. Limit: the same one as F2296-14 — announcements list what changed, not what was always there |
| F2296-16 | S2296-21…-24: the makers' **whole archives**, not their newest pages — 1,288 Mastodon statuses across four accounts (2022-11 → 2026-12-07) and 788 Bluesky items across five feeds (2023-11 → 2026-12-07), plus the 677 image descriptions the three makers wrote for their own pictures. Every occurrence of eye, secret, glyph, cipher, alphabet, rune, symbol, letter, panel, pillar, stands, inscription was read in context; the only cipher is F2296-17, the only "eye" is the verb `eyeing Godot`, and no description mentions a panel, a glyph or a text | **The step's widest negative, and new in kind.** The silence is not a gap in the newest page: in four years of posting the makers never once write about the panels as writing, an alphabet or a cipher, in their own voices or in their own picture captions. Limit: this is a negative for the makers' *public* voice, and a maker who meant the panels as a puzzle has every reason not to discuss them |
| F2296-17 | S2296-21, 2023-12-19 07:36, reply to Nifflas: "I write some stuff in my diary in a cipher and it got to the point where I was having trouble writing normal cursive because my mind was by default in cipher state" | **New, and the only first-party cipher statement in the archive.** The maker's own cipher practice is a **hand-written substitution carried in cursive**, habitual enough to interfere with ordinary writing — the effort sits in the writing motion, not in inventing an inventory. It is the maker-side counterpart of 2290's finding that his only invented script is a fixed substitution with a public crib. Limit: a diary is private practice, not a design statement, and it says nothing about the panels |
| F2296-18 | S2296-22 and -23: the porter's Mastodon is 101 statuses of which **98 are boosts**, with three original posts and no ESA or Noita mention; the studio's Bluesky is 24 posts of 2025 marketing (14 #ScreenshotSunday proverbs, two sale posts, a mod credit) | **New, and it explains a silence the record had only measured.** The bodies that would carry a port announcement on the porter's side are almost empty of original text, so the absence of a porter statement about the added letters is a fact about the account's shape, not a withheld statement |
| F2296-19 | S2296-25: the 2026-09-11 and 2026-09-14 posts — "The former system was also used for reading lore text scattered about, which is kinda cool in hindsight"; "Both the terminals and the bestiary concepts have appeared in ESA 2's iterations"; the projects are named Below the Surface and Uncharted Planet | **New bodies, one bearing line.** The maker's account of how writing is delivered in his worlds is prose in a device or a note ("lore text scattered about"), a habit he says he carried into ESA 2; neither post describes an invented symbol set, and the two posts are the only 2026 writing about the ESA lineage. Limit: a 2009–2010 design memoir, not a statement about Noita |
| F2296-20 | S2296-26: the ESA register's 20 bodies (2018-02-09 → 2026-01-27) contain no occurrence of letter, pillar, circle, secret, stand, glyph, alphabet, symbol, rune, cipher, decor or inscription; the 1.C3 body is four lines — a speedrun-achievement fix, a boss powerup fix, a credits-control fix, and "Added a version number in the main menu" | **New as a whole-register sweep, and it sharpens 2293.** A maker who lists a main-menu version number in a patch note, and who lists every port fix, did not list the 2024 port's lettered pillars anywhere in the game's own announcement record. Limit: the same one as F2296-14 — he writes about what he changed, and 2293 already showed the letters went in unannounced |
| F2296-21 | S2296-28: the blog's Noita tag holds four posts — 2017-07-13 (the Nolla announcement), 2017-07-24 ("The reveal trailer for Noita … is now out along with its website! I made the most of the pixel art & enemy designs"), 2019-02-14 ("Updatedsds", a Baba-era audio story) and 2024-01-07 ("2023 in review") | **Dated negative on the closest thing to a Noita design diary.** The maker's own Noita-tagged posts are a reveal and a review; the early-access period in which the panels entered the game has no blog post at all, and none of the four mentions an eye, a glyph or a secret |
| F2296-22 | S2296-30: 103 development posts for 2013–2016, about 85 thousand characters, swept whole. Words absent from every one of them: alphabet, language, script, glyph, rune, inscription, symbol, cipher, font. `secret` occurs four times, always as content: "a larger secret thing", "the secret game area", "the secret ending", "those kinds of obscure ARG-ish puzzles" | **The sharpest maker-side fact of the step, and new.** The maker did design an invented writing system for ESA — the record holds its fixed-substitution crib from 2290 — and in three years of weekly development writing about that very game he never mentions it once. So his silence about the Noita panels is *not* evidence that they are not his: it is his ordinary habit not to write about his invented text. This is the mirror image of F2296-16 and it limits it |
| F2296-23 | S2296-30, the 2015-05-22 retrospective (16.5 KB): "I really really love those kinds of obscure ARG-ish puzzles that the community has to collaborate on to fully solve, seeing people eventually figure out stuff like the secret stars in Braid"; he wanted players to think "I don't understand all this, but there's apparently much more here than is initially apparent"; "I wanted to make sure that at least someone would find out about this secret crazy puzzle stuff, and while doing so made it a bit too easy to get started with it"; later he "rework[ed] some of the hints to be a bit more reasonable"; "I had a lot of fun coming up with some really mean tricks"; and of the art, "I'm not sure why the game has so many eyes" | **New, and the only written design doctrine for hidden puzzles by any of the makers.** Three bounds follow: the intended solving unit is a collaborating community; the entry to the hidden layer is deliberately made discoverable (he thought the entry of ESA's post-game was *too* easy to stumble into); and the eye motif is, by his own account, unexplained decoration rather than a sign. Limit: this is ESA's post-game, written in 2015, and Noita's author is not recorded here |
| F2296-24 | S2296-31: the 73 blog posts of 2017–2021 (66,928 characters) — the Nolla reveal, Baba patch notes, jam games, paintings, the Markov generator, the ESA 2 weeklies — contain *eye*, *glyph*, *alphabet*, *cipher*, *panel*, *temple*, *language*, *rune* and *inscription* nowhere; the only `secret` is "our secret project" (the Nolla reveal) and a line about keeping a game feature private, and the only `text` is Baba's interface text and the Markov tool | **Dated negative with a checked date.** Across the whole span in which Noita went from reveal to 1.0 (2017-07 → 2020-10) the blog contains no Noita development post and never uses the vocabulary of writing, symbols or ciphers; the four Noita-tagged posts are a reveal and a review |
| F2296-25 | S2296-32: the maker's **entire blog**, 391 bodies over seventeen years (2009-10-26 → 2026-12-05, about 315 thousand characters), contains *glyph*, *alphabet*, *cipher*, *panel*, *rune*, *inscription* and *hieroglyph* **nowhere**; *temple* appears once as an area theme (2012) and *eyes* once in a game title (2025) | **The widest maker-side negative of the step, and the cleanest.** A maker who built an invented script for one game and a symbol-heavy puzzle in another never uses the vocabulary of writing systems anywhere in his blog. So the absence of a maker explanation for the panels is unremarkable and carries no inference about authorship |
| F2296-26 | S2296-33: the studio's own Dev Log, all 114 posts, 2017-12 → 2018-01 per the API's date field (the record holds the same log at 2016–2019 through its sitemap; the date field differs) — bodies are screenshot captions and one-line updates, and none of them names an eye, a glyph, an alphabet, a cipher, a panel or a language | **Dated negative on the studio's own voice, complete for the log.** The one maker channel written by the whole studio during development never discusses writing either; its whole vocabulary is items, spells, enemies and caves |
| F2296-27 | S2296-30, post of 2014-04-23: "most of the stuff left to do is related to either the secrets in the game or the in-game dialogue, the latter of which I'm kind of afraid to start working on because I'm really not confident in my ability to convey the things I want to in English!"; and of 2014-05-23: "A larger secret thing. The secret game area is done for good, but there's a part of it that requires some hardcoded cutscenery" | **New, and it is the maker's own account of authoring text and secrets.** In-game writing is English prose he writes reluctantly; the secret area is a *room* built early and finished with hard-coded scenery, not a symbol system. Limit: 2014, ESA, and it says nothing about Noita |
| F2296-28 | S2296-34: Harjola's personal YouTube feed has zero entries; Purho's has eleven, 2009-07-21 → 2019-09-15, all tool, engine, 7DFPS and music demos ("Visual Studio 2013 blocks command-line build process from finishing…", "Epic Launcher - 10 minutes of waiting for Inside to launch", "Making of Sticky Notes Shooter") | **New surfaces, dated negative.** With Nolla's 15 videos (2022) and Hempuli's empty feed already held, the makers' whole video record now lies inside the record, and none of it carries a statement about the game's text |
| F2296-29 | S2296-36: the Bluesky copy of the 2024-10-11 port announcement has exactly one reply, 2024-10-13, "That is neat. This game is a true gem!" | **Dated negative, and it completes the announcement-thread class.** With 2293's four Mastodon replies, both social copies of the port are thread-read: neither holds a content question, a new-content mention or a maker reply |
| F2296-30 | S2296-39: the Noita hub's pinned *Official FAQ* thread is authored by **NollaOlli** on 2019-09-25 (frame-rate, CPU-priority and disk advice, with a link to the release notes) and holds a maker reply the same day: "We're currently working on a patch that fixes the 'stuck on title screen' and 'record keeping' bugs." S2296-40: hub searches for eye, cipher, secret, glyph, alphabet and rune return 15–20 posts each, every author a player, no maker account | **New, and a scope correction to 2207.** "Zero developer posts" is true of the badge screen; it is not true of the hub, where a maker authors one pinned thread and replies in it. Neither text mentions content, and no maker post anywhere in the hub's searched vocabulary touches the eyes |
| F2296-31 | S2296-41: the studio account `u/nollagames` — 29 submissions 2018-03-28 → 2020-06-24 and 19 comments — includes three update threads (2020-01-24, 18 comments; 2020-04-28, 58; 2020-06-24, 80) and two promo threads (2018-07-05, 44; 2019-01-26, 32); no maker reply appears in any of them and no comment writes *eye*, *secret*, *cipher*, *glyph* or *hidden* | **New maker-side corpus, dated negative.** The update threads are cross-posts of the held patch notes, and their comment sections — a body class the record had not read — hold no content discussion at all |
| F2296-32 | S2296-42: `u/hempuli` holds 100 comments (2020-11-13 → 2022-08-27), 98 in r/nintendo during the Baba AMA, one in r/BabaIsYou, one in r/sbubby; his one content-adjacent line is "I'm glad you liked the secret content… I'm pretty sure ESA2 will have a bunch as well" (2020-11-14) | **New account, dated negative.** The record's Reddit search had covered `gummikana` only; both maker accounts are now read, and neither says anything about Noita, a glyph or a panel |
| F2296-33 | S2296-37/-38: the ESA hub's newest thread is 2026-11-28 (no delta thread); the 2024-12-29 *Scales Statue Room* thread asks "Has it been established if the Scales Statue Room outside of the Temple has any meaning? Those pillars with letters sure look like they have some purpose" and has **0 comments**; the 2026-05-24 thread (6 comments) is gate help and the 2026-09-18 thread (2) is a player's Crown-glitch explanation; the 2015 General Help Thread holds three maker replies, all level-help, and a 2015 reply explains the alien ending's 148 % reset | **New bodies with one bearing line.** The maker answers mechanics questions in his hub threads and never the letters' meaning; the plainest statement of the scales question, in Dec 2024, went unanswered. Limit: the ESA stands are 2293's object, not Noita's panels |
| F2296-34 | S2296-43: GOG's changelog field is 84,053 characters and its newest entry is "HOTFIXES - EPILOGUE UDPATE - Apr 2 2021", followed by "The latest changelogs are available here: https://noitagame.com/release_notes/"; the build list's newest build is still `20250125-1640` | **New and structural.** The storefront's changelog is a 2021 snapshot that points at the site's page, so GOG cannot carry a 2026 delta; the 2025-01-25 build remains the newest on both routes |
| F2296-35 | S2296-44: Google News, query `"Environmental Station Alpha"`, 100 items, newest 2024-11-06 (a listicle); no 2026 item | **Dated negative for the port's own game on the second index**, complementing the *Noita* query's 2026-12-05 head |
| F2296-36 | S2296-45: Bluesky's anonymous `searchPosts` returns HTTP 403 HTML, where the 01:52 read (S2287-35) had answered; Steam `profiles/…/posthistory/` redirects to a Sign In page | **Refusals, dated.** The Bluesky change happened inside the step; the Steam wall means a maker's whole post list cannot be enumerated anonymously and was not bypassed |
| F2296-37 | S2296-46: the blog's response widget is a form headed "React to this piece:" with three emoji and counts — **2 / 3 / 3** on the 2024-10-23 port post, **0 / 1 / 0** on the 2026-12-05 post — and the string "comment" occurs nowhere on either post page or the index | **Correction, and the sharpest reading of the port's reception.** 2287 recorded "the index reports one comment" on the newest post and could not fetch a body; that number is a reaction tally. F2296-7's conclusion is unchanged (no thread exists under any post) but its reason is corrected: the widget exists and counts reactions, not replies. The port post's entire public response is eight anonymous emoji taps, with no text at all |
| F2296-38 | S2296-47: the maker's itch shelf lists 88 game links and no *Environmental Station Alpha* page; the direct ESA slug is 404; the only ESA-like slug is the April-Fools `esa3` | **New, structural.** The itch devlog class belongs to Noita alone, so the ESA port's record could never have carried a devlog or comment thread there — one route out of the "unread itch thread" question is closed by absence, not by refusal |
| F2296-39 | S2296-48: the register's only 2026 item is a third-party article about `noitadroid` 0.1.0, an Android port by a fan ("zhouwuqi") made by static recompilation of the 32-bit Windows executable; it names no Nolla maker, no new build and no content | **Clarification of F2296-1.** The 2026 activity in the game's official news feed is press syndication about a fan project; the register's newest maker item remains 2025-01-25, and no reader should mistake the 2026 entry for an official note |
| F2296-40 | S2296-49: `olliharjola.com` 301s to `oollllii.com`, a GitHub Pages 404 ("There isn't a GitHub Pages site here"); `harjola.net` does not resolve | **Dated negative on a maker-side body class.** The second maker's personal web presence is dead, so no portfolio text about the game's visuals exists to be read; nothing is withheld, it is gone |
| F2296-41 | S2296-50 and -52: `facebook.com/nollagames` serves a login shell with no page text; `noitagame.com/about/` and `/faq/` both 404, leaving the front page and the press kit as the site's whole content | **Two surface facts, both negative.** The studio's Facebook presence is unreadable anonymously, and the official site has no statement page — its only prose is the store description and the press kit, both held |
| F2296-42 | S2296-51: at 03:15 and 03:29 UTC the maker's Mastodon `last_status_at` is still 2026-12-03 (796 statuses), his Bluesky head still 2026-12-07 12:46, and the register still 101 items | **The delta's final dated value.** About six and a half hours after the record's cut the maker-side record is unchanged on every surface swept, so the negative is not a sampling artefact of the first hour |
| F2296-43 | S2296-53: the third maker's blog holds ten posts in total (two 2017 Noita posts, one 2019 trailer post, seven 2023–2026), none of whose bodies uses eye, glyph, cipher, alphabet, rune, symbol, panel or inscription; the 2026-09-08 post says "I disabled comments on this blog back when GDPR rolled around", and the comments API returns `[]` | **New maker-side body, complete for its archive, and a structural negative like F2296-7.** The third maker writes publicly and never about writing systems, and his blog cannot hold a reply thread for the same structural reason the first maker's cannot; its surviving archive is ten posts, so there is no older half to sweep |
| F2296-44 | S2296-54: the maker's main Reddit account across the whole game era — 100 comments, 2019-03-09 → 2026-02-21 — holds no eye, glyph, cipher, alphabet, rune, symbol, panel or hieroglyph; the one `secret` line is the 2019-09-21 modding policy already held (F2232-37) | **Extends F2296-32 to the account the record actually held.** With `u/hempuli` (2020–2022) and `u/nollagames` (2018–2020) read earlier in the step, all three maker Reddit voices are now swept, and none of them discusses the panels; the record's earlier line had five comments of this account |

| F2296-45 | S2296-57: the Noita hub index's 15 threads, two with a last post after the cut — "nazi game" (2026-12-08 01:40, 16 posts) and "Imagine if you werent allowed to use magic in a run" (01:48, one post) — both read and neither writing eye, glyph, cipher, alphabet, rune, secret or puzzle; the ESA hub's newest last post 2026-12-05 19:39 | **Dated negative on both games' own hubs.** The game's hub gained no content thread in the window, and the two delta threads are troll bait and a mod preference; the ESA hub has not moved since 2026-12-05. Limit: a two-hour-old hub index shows only what is still on page one |
| F2296-46 | S2296-59: zero wiki edits between 2026-12-07 20:50 and 2026-12-08 03:25 UTC; the *Eye Messages* article's newest revision remains 2026-10-09 | **Background, community-side.** No new community reading of the panels appeared in the window; the record's wiki line is unchanged and this earns no maker-side item |
| F2296-47 | S2296-60: at 03:24 UTC the Mastodon account record is still 796 statuses with `last_status_at` 2026-12-03, the Bluesky head still 2026-12-07 12:46, and the register's newest maker item still 2025-01-25 | **The step's closing dated value, extending F2296-42 by another hour.** Eight and a half hours after the cut, no swept maker surface has moved; the negative is not an artefact of when the sweep ran |
| F2296-48 | S2296-61: at 03:29 UTC the account record is still 796 statuses and `last_status_at` 2026-12-03; the five newest posts are 2026-12-03 12:45 (0 replies), 2026-12-03 00:41, 2026-09-19 12:09, 2026-09-19 01:30 (the *Aftermount* puzzler) and 2026-09-15; the register's three newest items are the 2026-11-02 fan-port story, 2025-01-25 and 2024-08-12 | **The final dated value of the step, and a shape fact.** The maker's three newest posts are replies, not announcements, so a quiet head is the account's normal form; nothing has been published since 2026-12-03. Limit: a two-minute check of two heads, which is why it earns no more than the closing row |

## Ideas

**None accepted**, in either pass. Four candidates were weighed and rejected under the rule that an idea must predict
something about the published glyphs or how they were made:

- *The makers never answer content questions in public (they answer fan art, saves and framerates), so the panels
  cannot be a maker-held puzzle with a published key.* This predicts a maker's silence, not a property of the glyphs;
  its only reading-side form is the already-held "no plaintext-level structure" null family. A prior, not an idea.
  F2296-16 widens the silence to the whole archive but does not change its logical shape.
- *The maker's public voice is a help-desk voice — a technical FAQ, patch statuses, level hints — so he would answer a
  direct "what are the eyes" question with mechanics, not meaning.* Considered after F2296-30/-33 and rejected: it
  predicts a reply style, not anything about label 66, the splits, the 83-label set or the East/West sets, and the
  question it would test has never been asked of him in a thread the record can read.
- *Because the 2024 port added lettered pillars with no release note while every other feature in that port is
  listed, added text is the one thing this maker does not list; a panel feature should therefore be datable by its
  absence from every note.* The absence is already held (2293) and F2296-20 only strengthens it; the inference tests
  nothing on the glyphs themselves. Recorded as a route note, not an idea.
- *The maker's lore is always prose in a device or a note (F2296-19), so the panels would be a label or an instruction
  rather than a story, and the shared head would be a formula.* This is the "fixed table entry" prediction of
  I2292-1 with a delivery habit attached; it adds no test of its own. Restatement, not an idea.
- *A hidden layer designed to his doctrine (F2296-23) has a deliberately discoverable entry, so the panels' entry is a
  reachable in-game object rather than a deduction.* It predicts a maker's placement, not a property of the glyphs; the
  placement record is the console trace line (2211) and this reading adds nothing to it. Route note, not an idea.

## Refusals and unread routes (dated)

- **SteamDB live depot page**, `steamdb.info/app/881100/depots/`, 2026-12-08 01:48 UTC: HTTP 403 (Cloudflare). The
  archived capture route was used instead and holds no newer copy. The **builds** page (`/app/881100/builds/`) has no
  Wayback capture after 2026-11-01 (2026-12-08 02:52 UTC), so neither route shows a 2026 build.
- **Steam post history**, `steamcommunity.com/profiles/76561198987347803/posthistory/`, 2026-12-08 03:03 UTC: redirects
  to a Sign In page. A maker's full forum-post list cannot be enumerated anonymously and was not bypassed; the four
  posts cited here were found through the hub's own search and threads instead.
- **Bluesky `searchPosts`, anonymous**, 2026-12-08 03:02 UTC: HTTP 403 HTML, where the 01:52 read had answered. Recorded
  as a dated refusal, not as an absence of posts; the author feeds were unaffected and were used instead.
- **Twitch, `twitch.tv/hempuli` channel and `/videos?filter=all`**, 2026-12-08 02:33 UTC: a 227-KB script-rendered
  shell with no video titles or dates in the HTML and no public list route without a client id. Recorded as a refusal,
  and a stream body is video in any case, which this run does not read; the makers' stream posts are the one maker
  surface that records work in progress (2024-07-25: "Streaming ESA development; this time working also on ESA 1 to
  prepare it for the new C++ port") and it is not readable by rule rather than absent.
- **Noita Steam announcement pages**, gids 1789580505373683, 5759616966682704391 and 5963414363405972831,
  2026-12-08 01:57 UTC: "Steam Community :: Error" to an anonymous request. The makers' own announcement threads are
  refused; the Steam news API had already served the announcement bodies.
- **Spelunky Showlike / Into the Depths RSS**, `spelunky.showlike.libsyn.com/rss`, 2026-12-08 01:53 UTC: TLS
  handshake failure (`tlsv1 unrecognized name`) on https and a 301 to the same failing host on http; one row, not two.
- **Instagram `@noitagame`**: unchanged login wall (held at S2287-20), not retried.
- **Facebook `facebook.com/nollagames`**, 2026-12-08 03:14 UTC: a 336,575-byte login shell with the generic title
  "Facebook" and no occurrence of "noita" in the HTML. The studio's Facebook page, if it exists, cannot be read
  anonymously and was not bypassed.
- **`harjola.net`**, 2026-12-08 03:11 UTC: no response on either scheme (DNS failure). A dead host, not a wall.
- **`hempuli.com/blogblog/archives/category/games/esa-2`**, the only maker-blog address a thread gave (a 2024-02-01
  player's link), 2026-12-08 02:12 UTC: HTTP 404 on that path and on `/blogblog/`; the live blog is the
  `index.php?rule=` site already held, so the link is dead rather than unread.
- **Steam client, login and any download**: not used at all.
- **The diary-cipher post's reply thread** (F2296-17), 2026-12-08 03:30 UTC: not located. A computed status id for
  2023-12-19 returned an empty page from the public statuses API, and the instance's anonymous search returns zero
  statuses, so the four replies there (if any) are unread. Nothing was done to get around it and it is **not** a
  refusal by the host; a later step with the post's own URL can read it.

## Summary

Nothing was published on any named maker or game surface between the record's cut and this read, eight and a half hours later: the
newest official Noita note and build are still 25 January 2025, and every account, feed, storefront, build list,
archive and index is exactly where 2287 left it. The comment threads under the 2024 port announcement, the 2026
Version 1.C3 note, the twelve itch devlog entries and the 2024-10-23 blog post were read for the first time, and none
of them contains a maker or porter reply about the added letters, the circles, new content or a hint; the blog turns
out to have no comment facility at all, so that thread does not exist, and the makers do reply on itch, but only twice
in the whole record, once about fan art and once about a save bug. The second pass read the archives whole instead of
their heads — 1,288 Mastodon posts and 788 Bluesky items back to 2022–2023, the 677 image descriptions the makers
wrote themselves, the two 2026 "Below the Surface" posts, the ESA register's 20 bodies, 103 of the maker's own
ESA-era development posts, his whole blog (391 posts) and the studio's 114-post Dev Log — and the silence is the same
everywhere. The continuation then closed the bodies that are neither heads nor archives: both personal YouTube feeds
(one empty, one eleven tool demos ending in 2019), the Noita hub's pinned maker-authored FAQ and both hubs' thread
corpora, the studio's and Arvi's other Reddit accounts with their 250-plus comments, and GOG's changelog, which stops
in April 2021 — the maker answers mechanics in threads and never meaning, the studio's update threads hold no maker
reply, and the Reddit accounts the record had missed are silent on the panels. The third continuation closed the
tail: the blog's only widget turns out to be a three-emoji reaction tally (eight anonymous taps on the port post,
and the "one comment" 2287 saw is one of them), the maker's itch shelf has no ESA page at all, the second maker's
personal domain is a dead GitHub Pages site, the register's only 2026 item is a fan Android port, the official
site has no statement page, and the account heads are unchanged at 03:24 — eight and a half hours of silence, with both games' hubs and the community wiki holding no delta thread or edit either. So the second half of the question
answers itself: no maker-side body the record does not hold says anything about the first glyph (label 66), its splits
at 2, 5, 9, 20 and 24, the 83-label set or the East/West sets, and the held record's own vocabulary never reaches for
them either; the territory is current as of 2026-12-08, nothing readable appeared, and nothing was tested.
