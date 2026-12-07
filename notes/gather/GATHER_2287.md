# Gather 2287 — the makers and the game after 2 December: a delta sweep

Lane 1, step 2287, 2026-12-07. **Reading only.** No test, script, score, count, fit or measurement was run; no
Eye input file was opened, hashed, searched or measured; no formula was evaluated at 83, 1,027, the window
lengths or the panel counts; no game file, binary, asset or save was opened or downloaded; no Steam client was
used and nothing was logged in to; nothing was posted or purchased. Every statement below comes from a public
page or public API response that was read. There is no decode attempt here by design.

Clock: start `date -u` **2026-12-07 19:27:31 UTC**; hard stop 22:27:31 UTC; a 120-minute reading floor and a
180-minute stop. Checkpoints are in `results/gather_2287_20261207/CHECKPOINTS.md`. Reading achieved: **about 27
minutes** of source reading across three sittings (19:28–19:33 the held-note screen; 19:33–19:46 the official
record and the maker feeds; 19:46–19:50 the port README and the Reddit and podcast indexes), plus a two-minute
check at 19:50 of Arvi Teikari's September 2026 design essays, which the record already holds at S2262-2 and which
therefore earn no credit. The shortfall against the 120-minute floor is recorded, not padded: the delta is five
days of near-silence, and after these bodies the only remaining routes were bodies the earlier sweeps already hold
— re-reading one is forbidden here and earned nothing when checked — or engine-level fan material that decides
nothing about the game's text. Downloads stay under ignored `generated/gather_2287/`; compact receipts under
[`results/gather_2287_20261207/`](../../results/gather_2287_20261207/).

## What the question was

What have the makers and the game published **after 2026-12-02**, or what body does the record not hold at all,
that bears on Noita, its secrets, the eyes, the panels, or how the makers hide text? The sweep is a delta on
[GATHER_2241](GATHER_2241.md) (modding chronology, closed 2026-12-02 02:48 UTC), [GATHER_2232](GATHER_2232.md)
(press and the Steam register), [GATHER_2235](GATHER_2235.md) (written personal record),
[GATHER_2238](GATHER_2238.md) (spoken record) and the band line closed at [GATHER_2268](GATHER_2268.md).
Everything those notes hold is closed. A sweep that finds little is a good result, and this one finds nothing.

## Answer in short

**Nothing new was published about Noita after 2026-12-02, and no new game version exists.** The newest official
Noita release note is still **2025-01-25** (`BUGFIXES - JAN 25 2025`, a modding-only change: the entity tag
ceiling raised from 256 to 512), and the newest build at both storefronts is still that same day's build
(`20250125-1640` at GOG, 2025-01-25T14:50:15Z). The Steam feed for app 881100 carries 60 items; its newest item
is a third-party Russian story of **2026-11-02** about a fan Android port, and its newest maker item is
2025-01-25. The studio's itch devlog ends at 2025-01-25; its YouTube channel at 2022-03-31; its two Bluesky
accounts at 2025-07-07; and its Instagram account has zero posts.

The only maker texts after 2 December are personal and about other games. Arvi Teikari's **2026-12-05** monthly
blog update covers a two-week Japan trip, the next ESA 2 bossfight and Planet Keke, and mentions Noita only as a
tag link in the site menu. His Bluesky feed adds four posts (Planet Keke streams, a Futbol match added to the game,
and a share of a video long-exposure web app) and his Mastodon two items (a café reply and a reblog of the Baba
account); none mentions Noita, a secret, an eye, a glyph or a panel. Olli Harjola's **2026-12-07** Mastodon post is
an image captioned "the beatings will continue until morale improves", with the image description "diagram of beat
frequency"; his other two new items (2026-12-02) are replies about memory allocators. Petri Purho published
nothing (his Mastodon's last status is 2026-11-15; his Bluesky is a 2024 username stub; his blog's newest post is
2026-09-08). **Nothing readable appeared, no maker names the eye panels, no version, hotfix or beta note exists
after 2025-01-25, and nothing was tested.**

## Stage results

| Stage | Result |
| --- | --- |
| 0. Screen | **Success.** Bodies already held or refused were named from the Sources tables of 2241, 2238, 2235 and 2232 and from 2262/2265/2268 (the makers' Mastodon/Bluesky/Reddit set, the Steam register, the itch devlog, the YouTube channels, the podcast indexes). Logged below as “Already covered”. |
| 1. The game's official record | **Dated negative.** No official entry after 2026-12-02; the register stops at 2025-01-25. Six routes read: Steam news API and page, `noitagame.com/release_notes`, the itch devlog, the YouTube RSS, the GOG build list, and the wiki's Release Notes revisions. |
| 2. The makers' public posts | **Dated negative, with the new posts read.** Four new Bluesky posts, two Mastodon items, one blog post and one Mastodon image post after 2026-12-02; each read in full; none bears on Noita, secrets, eyes, glyphs or panels. Purho and the studio accounts are silent. |
| 3. New interviews and talks | **Dated negative.** The indexes the record holds show no maker interview, talk, stream transcript or podcast after 2026-12-02: the newest Going Rogue episode (2026-12-02) is about the coin-flip game *Q-Up*; the Spelunky Showlike / Secret Lives feed's newest episode is 2026-10-15; the Nolla channel has no upload after 2022. Two search engines were refused (below). |
| 4. The committed game data's own record | **Dated statement.** No new version's data notes exist. The repository's own build record still names 2025-01-25 as the current build, and both storefronts and the wiki agree. The one new fact about the build is third-party: a fan Android port is pinned to exactly `20250125-1640` and cannot run the Steam executable. |
| 5. Counts and close | **Done.** 20 sources read and counted, 17 information items, 0 ideas accepted; all counts below. |

## Sources

| ID | Body, date and route | What was read |
| --- | --- | --- |
| S2287-1 | Steam news feed for Noita, app 881100: `api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=881100&count=60&maxlength=0`, read 2026-12-07 19:28 UTC; the public page `store.steampowered.com/news/app/881100` was also fetched (430,181 bytes, script-rendered, no dates in the served HTML) | All 60 items' dates, feeds and titles; the body text of the two newest items |
| S2287-2 | Nolla Games, [release notes index](https://noitagame.com/release_notes/), live, read 2026-12-07 | Whole 118,085-character text; every `RELEASE NOTES - <date>` heading; occurrence check for “2026” |
| S2287-3 | Nolla Games, [home page](https://noitagame.com/), live, read 2026-12-07 | The blurb and the whole FAQ (nine questions), including the platform answer |
| S2287-4 | Nolla Games, [Noita devlog index](https://nollagames.itch.io/noita/devlog), read 2026-12-07 | The whole 12-entry index, 2023-12-13 → 2025-01-25, with each post's date and lead |
| S2287-5 | Nolla Games YouTube channel `UCOW-sQkfqvRU0Yn0aB9pS7g`, public RSS feed, read 2026-12-07 | All 18 entries with publication dates; newest 2022-03-31 |
| S2287-6 | Arvi Teikari, Bluesky [`@hempuli.bsky.social`](https://bsky.app/profile/hempuli.bsky.social), public author feed, read 2026-12-07 | The 30 most recent items (2026-11-30 → 2026-12-07) and, for the 2026-12-07 reply, its parent post; the 2026-12-04 post's five replies |
| S2287-7 | Arvi Teikari, Mastodon [`@Hempuli@gamedev.place`](https://mastodon.gamedev.place/@Hempuli), public account and statuses API, read 2026-12-07 | Account record (796 statuses, last 2026-12-03) and the 14 most recent statuses including the reblog's inner post |
| S2287-8 | Arvi Teikari, [Hempuli's blog](https://www.hempuli.com/blog/), read 2026-12-07 | The newest post, “Monthly update: November 2026” (posted 2026-12-05 03:42), in full, and the ten dated headlines below it |
| S2287-9 | Olli Harjola, Mastodon [`@olli_harjola@gamedev.place`](https://mastodon.gamedev.place/@olli_harjola), public account and statuses API, read 2026-12-07 | Account record (98 statuses, last 2026-12-07) and the 12 most recent statuses; the 2026-12-07 post's full record, media description and card |
| S2287-10 | Olli Harjola, Bluesky [`@olliharjola.bsky.social`](https://bsky.app/profile/olliharjola.bsky.social), public author feed, read 2026-12-07 | The 29 most recent items; newest 2025-09-04 |
| S2287-11 | Petri Purho, Mastodon [`@PetriPurho@gamedev.place`](https://mastodon.gamedev.place/@PetriPurho) account record and Bluesky [`@petripurho.bsky.social`](https://bsky.app/profile/petripurho.bsky.social) feed, read 2026-12-07 | Status count and last status date (358, 2026-11-15); the whole Bluesky feed (2 posts, 2024) |
| S2287-12 | Petri Purho, [Kloonigames blog](https://www.kloonigames.com/blog/), read 2026-12-07 | The head of the index: the newest post “20 Years of Kloonigames”, 2026-09-08, in full, and the two dated posts below it |
| S2287-13 | Studio accounts, Bluesky [`@noitagame.bsky.social`](https://bsky.app/profile/noitagame.bsky.social) and [`@nollagames.bsky.social`](https://bsky.app/profile/nollagames.bsky.social), read 2026-12-07 | Both author feeds whole (24 and 2 items); newest 2025-07-07 |
| S2287-14 | [Going Rogue podcast repository](https://github.com/ScottBurger/going_rogue_podcast), commits since 2026-11-25 via the public GitHub API, and the [new episode page](https://raw.githubusercontent.com/ScottBurger/going_rogue_podcast/master/_posts/2026-12-02-q-up.md), read 2026-12-07 | The 12 commits, the three that add the transcript, and the whole episode page (title, guest, duration, chapter list) |
| S2287-15 | *The Spelunky Showlike / Into the Depths* and *The Secret Lives of Games* public RSS feeds (two URLs, identical 1,343,816-byte bodies), read 2026-12-07 | 281 items each; the four newest with dates and titles |
| S2287-16 | GOG Database [Noita product page](https://www.gogdb.org/product/1310457090) and GOG's public content-system builds endpoint `content-system.gog.com/products/1310457090/os/windows/builds?generation=2`, read 2026-12-07 | The storefront metadata and all five Windows builds with dates and version strings |
| S2287-17 | noita.wiki.gg [Release Notes](https://noita.wiki.gg/wiki/Release_Notes) revision list through `api.php`, read 2026-12-07 | The five most recent revisions (2026-06-28 back to 2025-01-28) and their size/comment fields |
| S2287-18 | PlayGround.ru, “Энтузиаст выпустил нативный порт Noita для Android без использования эмуляторов”, 2026-11-02 19:06:04 UTC, as carried in full by the Steam feed (S2287-1) | The whole body: the port's name, version, method, build pin, distribution refusal and test device |
| S2287-19 | Makers' Reddit comment search through the Arctic Shift public API, `arctic-shift.photon-reddit.com/api/comments/search?author=…&sort=desc`, read 2026-12-07 | `gummikana` 15 most recent (newest 2026-02-21), `NollaOlli` 15 (newest 2019-09-22); `Hempuli` timed out twice |
| S2287-20 | Instagram profile metadata for `@nollagames` and `@noitagame`, read 2026-12-07 | `@nollagames`: “5 Followers, 0 Following, 0 Posts”; `@noitagame`: a login wall with no profile metadata |
| S2287-21 | [`zhouwuqi/noitadroid`](https://github.com/zhouwuqi/noitadroid) public repository (created 2026-11-02T05:13:02Z, MIT, default branch `android`), README read in full 2026-12-07; the article's claims checked against it | The whole 12,360-byte README: the GOG build pin, the install route, the recompilation method, the distribution refusal and the FAQ |

## Information

| ID | Source, date and exact passage | What it establishes, and its limit |
| --- | --- | --- |
| F2287-1 | S2287-1: the 60-item feed's newest maker item is `BUGFIXES - JAN 25 2025` (2025-01-25T14:44:58Z, 109 characters); the newest item of any feed is PlayGround.ru's 2026-11-02 story; no item is dated after 2026-12-02 | **Dated negative.** The official Steam register has no post after 2025-01-25, so nothing in the official record is new since the last sweep. The feed is the same public API the earlier steps read, not a new body. |
| F2287-2 | S2287-2: the index carries `RELEASE NOTES - Jan 25 2025` as its newest heading and contains no occurrence of “2026”; the last five headings are Jan 25 2025, Aug 12 2024, Apr 30 2024, Apr 08 2024, Feb 14 2024 | **Dated negative, second route.** The makers' own release-note page confirms the Steam register. The 2025-01-25 note's only line is `MODDING: EntityTags - increased the max entity tag count to 512 (from 256)`; it touches no eye, glyph, text or secret. |
| F2287-3 | S2287-4: twelve devlog entries, dated 2023-12-13 → 2025-01-25, all bugfix posts except the Epilogue 2 announcement; the newest is `BUGFIXES - JAN 25 2025` | **Dated negative, third route.** The itch storefront's copy of the register also stops at 2025-01-25. |
| F2287-4 | S2287-5: eighteen public uploads; the newest is “Noita Official Soundtrack vol. III (From Grotto & Niilo Takalainen)”, 2022-03-31 | **Dated negative.** The studio's video channel has no upload touching Noita since 2022-03-31, so no trailer, dev stream or announcement exists in the delta. |
| F2287-5 | S2287-16: five Windows builds, `20250125-1640` published 2025-01-25T14:50:15+0000, then `20240812-2209`, `20240812-2039`, `20240430-1524`, `20240408-1844` | **New as a storefront check, negative.** The GOG build list's newest entry is the same 2025-01-25 build; no 2026 build exists on that storefront either. It is store metadata, not game data. |
| F2287-6 | S2287-17: the wiki's Release Notes page's latest revision is 2026-06-28 (user Mudscape, comment “Shows on google”), size 87,500 bytes; the previous content revision is 2025-11-21, size 87,510 | **Dated negative.** The community register was edited once in 2026 for presentation only; its size did not grow with a new release entry, and its last release heading remains Jan 25 2025. Used only to confirm that no official note was missed. |
| F2287-7 | S2287-8, 2026-12-05 03:42: “November went by fast! … I went for a 2-week trip to Japan last month … I think I did work on ESA 2 a bit at the start of the month … Planet Keke didn't see almost any development in November” | **New.** The makers' newest written post is a personal monthly update about ESA 2 and Planet Keke. It names no Noita, no secret, no eye and no cipher; its only Noita occurrence on the page is a tag link in the site menu. |
| F2287-8 | S2287-6, 2026-12-04 19:25: “I really wanted a web app that I could use to extract approximate long- and multi-exposure images from videos, and I couldn't find anything else, so I made one: exposure.samismith.com”; 2026-12-03: “I added an exciting match of Futbol to Planet Keke!”; “More Planet Keke dev: www.twitch.tv/hempuli”; 2026-12-07 reply to a terrain-generation post: “Haha, this is a sweet method!” | **New.** Four personal posts about other work and one about someone else's image tool. None mentions Noita, text hiding, glyphs or the panels; the image tool is a video-exposure app, not a text or font tool. |
| F2287-9 | S2287-7, 2026-12-03 12:45: “@renkotsuban @sako I'm glad you got to see my little message, haha! Tried to visit on a day the café was closed.”; the other new item is a reblog of `@BabaIsYou`: “I added an exciting match of Futbol to Planet Keke!” | **New.** The two new Mastodon items are a personal reply about a café visit and a reblog of the Baba account. The word “message” here is a café note, not the eye panels; no game text is discussed. |
| F2287-10 | S2287-9, 2026-12-07 15:08: “the beatings will continue until morale improves”, with one image whose description field reads “diagram of beat frequency” (3840×1939 PNG); 2026-12-02 replies: “@springogeek maybe something like https://github.com/sebbbi/OffsetAllocator ?” and “@springogeek me neither…” | **New, and the only post-2-December maker item with an image.** It is a pun on a beat-frequency diagram; it names no game, no panel and no text. The 2026-12-02 replies are about memory allocators. Nothing here dates or describes the eyes. |
| F2287-11 | S2287-11: Purho's Mastodon has 358 statuses with `last_status_at` 2026-11-15; his Bluesky holds two 2024 posts (the second: “I'm just using this to reserve the username”); his blog's newest post is 2026-09-08 “20 Years of Kloonigames” | **Dated negative.** The third maker published nothing in the delta on any of the three channels the record holds. |
| F2287-12 | S2287-13 and S2287-20: the studio's two Bluesky feeds end at 2025-07-07 and 2025-03-14; `@nollagames` on Instagram shows “0 Posts”; `@noitagame` on Instagram returns a login wall with no metadata | **Dated negative.** The studio's own accounts carry no post after 2026-12-02, and its Instagram is empty. The login-walled handle is an unread route, not a finding. |
| F2287-13 | S2287-14: the newest episode page is “Q-Up (with Dahlia Tolleth)”, dated 2026-12-02, 1:41:18, about a coin-flip matchmaking game; the repository's last commit is 2026-12-02T19:19:59Z (“Update 2026-12-02-q-up.md”), adding `docs/transcripts/q-up.txt` (1,454 lines) | **New body, no bearing.** The podcast's newest episode falls on the boundary date and is about another game; it contains no Noita segment. |
| F2287-14 | S2287-15: 281 items; the four newest are 2026-10-15 “All Systems Brough - Cinco Paus”, 2026-09-15 “All Systems Brough - Imbroglio”, 2026-09-04 “158: Moonlighting in the Dungeon with Mark Essen”, 2026-08-04 “All Systems Brough - Helix” | **Dated negative.** No episode after 2026-12-02 and none about Noita in the newest four; the Noita parts the record holds remain the 2019–2021 set. |
| F2287-15 | S2287-18 and S2287-21: the port is `noitadroid` 0.1.0 by “zhouwuqi”, built by static recompilation of the 32-bit Windows executable to C and then ARM64; the README: “You need: **Noita for Windows from GOG**, build `20250125-1640` (Jan 25 2025) … The Steam version won't work: the recompiled code is for this one build”; “The APK contains no game code”; mina4mac “turns the 32-bit x86 `noita.exe` (and `msvcp120.dll`) into C, and clang compiles that C to ARM64” | **New, third-party, dated 2026-11-02.** It confirms from outside the studio that the last public build is 2025-01-25, that the GOG and Steam executables differ, and that the game's own code (not `data.wak` alone) is what a port must carry. Its README never mentions an eye, a glyph, a font or hidden text, so it supplies no statement about the panels. |
| F2287-16 | S2287-19: `gummikana`'s newest comment is 2026-02-21 (in r/arkisuomi, about plastic bags); `NollaOlli`'s newest is 2019-09-22 (the AMA); the `Hempuli` query returned `{"data":null,"error":"Timeout. Maybe slow down a bit"}` twice | **Dated negative for Reddit.** Neither of the two available maker accounts posted after 2026-12-02; the third channel could not be read and is recorded as a refusal. |
| F2287-17 | S2287-1…-19 together: no body dated after 2026-12-02 mentions Noita, its secrets, the eyes, the panels, glyphs or hidden text; the newest official note is 2025-01-25 and the newest official build the same day | **The sweep's answer.** The maker-side record of how the glyphs were made gains nothing in this delta: no statement, no version, no data note, no interview. This is a dated negative for the **five-day window only**; it does not close any earlier period and says nothing about the glyphs themselves. |

## Ideas

**None accepted.** Two candidates were weighed and rejected under the brief's rule that an idea must predict
something about the published glyphs or how they were made:

- *The panels are ambient authored art, not a maker puzzle with a held key, because six years of dense personal
  posting (Purho 358 statuses, Harjola 98, Teikari 796) never names them.* This predicts a maker's silence, not a
  property of the glyphs, and its only reading-side test ("no plaintext-level structure") is already the null-text
  family in the ledger. It is a prior, not an idea.
- *The glyph atlas is executable data: an independent port built from the GOG executable must reproduce the panels
  byte for byte, while the Steam executable differs structurally.* The premise is already held from the October
  2020 rendering trace (the panels are engine-drawn bitmaps, not `data.wak` assets), so the prediction adds no new
  test; it is a route note, recorded under “Found, not read”.

## Already covered (no credit)

The makers' Mastodon, Bluesky and Reddit records to their last-read dates (Hempuli 2026-12-02, Harjola
2026-12-01, Purho 2026-11-15, studio 2025) at S2262-50/-54/-62/-63/-64, S2268-23/-24 and S2235-5/-6; the Steam
news register's 101 items to 2026-12-02 at S2265-35; the itch devlog index at S2262-66; the Nolla YouTube channel
at S2238-3; the soundtrack-cover line at S2265/S2268; the 2019-10-23 mod support, the 2020-02-24 Workshop and the
2024-04-08 Epilogue 2 notes at S2241-2/-4/-14; the Going Rogue Noita transcript at S2235-13; the Spelunky
Showlike Noita parts at S2232-21; the press and Steam-register sweep at S2232-1…-27; the modding chronology at
S2241-1…-23. The 2025-01-25 note's EntityTags line is held as the current build at
[`notes/MECHANISM_SOURCES.md`](../MECHANISM_SOURCES.md) and the IDEAS build rows.

## Found, not read

- The `noitadroid` project's engine notes under `docs/`: the README was read in full and carries no eye, glyph or
  font material; the port's own engineering notes would document the executable's section layout, which bears on
  where a bitmap atlas sits, but they are engine-level and outside the makers' and the game's own record. Not
  opened beyond the README.
- The comment thread on Hempuli's 2026-12-05 blog post: the index reports one comment, but the fetched HTML
  carries no comment body (script-rendered), so the thread is unread.
- The full transcript `docs/transcripts/q-up.txt` (1,454 lines): the episode page states its subject, so the
  transcript would add no maker statement; not read.
- The studio's X/Twitter timeline: the Wayback CDX for `twitter.com/NollaGames` has 401 rows and its **latest
  capture is 2022-04-30** (`header_photo`), so there is no archived 2026 timeline; X itself needs a login.
- The Steam Workshop items and community announcements for 2026: not maker posts, and the record already holds
  the Workshop landing page as having no maker description (F2241-6).

## Refusals and unread routes (dated)

- **DuckDuckGo HTML search**, `html.duckduckgo.com/html/?q=Noita+interview+December+2026`, 2026-12-07 19:33 UTC:
  a bot challenge page (“Select all squares containing a duck”), 15,119 bytes, no results.
- **Mojeek**, `mojeek.com/search?q=Noita+interview+2026`, 2026-12-07 19:47 UTC: 5,378 bytes, no result links
  parsed — an empty or blocked response.
- **itch.io game page** `nollagames.itch.io/noita`, 2026-12-07 19:41 UTC: HTTP **429 Too Many Requests** (166
  bytes); the devlog index (S2287-4) had already served the version dates.
- **Aalto Games Now! 2026–2027 programme page**, `gamesnow.aalto.fi/lectures-2026-2027/`, 2026-12-07: HTTP 404
  (“Ooops, page not found”); the record's held index (S2238-52) covers 2013–2025 only.
- **Arctic Shift `Hempuli` comment search**, 2026-12-07 19:36 and 19:38 UTC: `{"data":null,"error":"Timeout.
  Maybe slow down a bit"}` twice; no rows.
- **Instagram `@noitagame`**, 2026-12-07: a login wall with no profile metadata (generic `<title>Instagram</title>`).
- **Steam client, login and any download**: not used at all; all Steam material is the public news API and page.

## Counts

**20 counted sources** (S2287-1 … -21, with -3's page and -11's two channels each counted once as one channel
set), **1 more row that is a dated refusal** (-20 is counted only for the `@nollagames` metadata it returned).
**17 counted information items**, all passing the "dated after 2026-12-02 or not in the record" test; F2287-1…-6
are the official-record negatives (a merged set of six routes, no item padded), F2287-7…-12 are the maker posts,
F2287-13…-14 the podcast indexes, F2287-15 the fan port, F2287-16 Reddit, F2287-17 the synthesis. **0 ideas** (two
candidates rejected above). **8 already-covered pointers**, **5 found-not-read**, **7 dated refusals**. Nothing
was measured, counted, fitted or scored on the eyes.

## Five-line summary

I checked what the makers and the game published in the five days after 2 December: the studio's release-note page, the public Steam news feed, the itch devlog, the YouTube channel, both storefront build lists, the studio's Bluesky and Instagram, and the three makers' Bluesky, Mastodon, blog and Reddit accounts. Nothing new about Noita appeared: the newest official release note is still 25 January 2025, and the newest build at Steam and GOG is still that same day's build, with only a modding tag-limit change in it. The only posts after 2 December are Arvi Teikari's monthly blog update of 5 December about his own games, four short Bluesky posts and two Mastodon items, and one Mastodon image post by Olli Harjola on 7 December captioned "the beatings will continue until morale improves", whose picture is a diagram of beat frequency; none mentions the game, its secrets, the eyes, the glyphs or the panels. No new interview or talk was found, the newest podcast episode being a 2 December episode about a coin-flip game, and the studio's accounts have been silent since 2025. Nothing readable appeared and nothing was tested; the next cheap move is to treat this delta sweep as a short recurring check and spend research time on the glyph evidence itself.

## Receipts

- `CHECKPOINTS.md` — sampled `date -u` at each stage and the reading sittings.
- `MANIFEST.tsv` — every fetched body, its byte count and SHA-256 (47 files, 5,981,005 bytes total), plus the
  exact URL and query for each; bodies stay under ignored `generated/gather_2287/`.
- `QUOTES.tsv` — each quotation above with its source, date and link.
