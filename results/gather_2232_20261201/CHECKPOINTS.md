# Checkpoints — step 2232 (lane 1)

All times are UTC, read from `date -u` on this Mac. Line count is the corpus this step left in
`generated/` at that moment, where known.

| Clock | Stage | What had just happened |
| --- | --- | --- |
| 20:49:19 | start | `date -u`; `git status -sb` clean at `eafe9810b`; `notes/pending/` holds only `step2231_IDEAS_ROWS.md` |
| 20:50 | 0 → 1 | four outlet search pages (RPS, Eurogamer, PC Gamer, GamesRadar) |
| 20:51 | 1 | four outlet Noita indexes (RPS topic, PC Gamer tag, Eurogamer game, PCGamesN game); GamesRadar and VG247 indexes 404 |
| 20:55:26 | 1 | first batch of RPS, Eurogamer, PC Gamer and Polygon bodies fetched and reduced to text |
| 21:05:41 | 1 → 3 | Kotaku sitemaps, VG247 sitemaps, GamesIndustry.biz sitemap found the 2019 interview; SteamDB live probes 403 |
| 21:09:20 | 3 | first Wayback CDX listings; 2019-10-19 and 2020-11-05 branch tables read |
| 21:14:29 | 3 | ten more archived app pages parsed; the 2020-02-27 and 2020-09-25 tables compared |
| 21:19:03 | 3 | 2020-11-27, 2021-08/09/10 snapshots; depot pages (2024-04-13, 2025-11-19); itch version ladder (20/21/23/24) |
| 21:23:21 | 2 → 4 | CoG 2021 programme PDF read; ITU page; GDC Vault page and search; slide probes with calibration |
| 21:31 | 4 | last bodies: the four podcast part descriptions, the wiki archives via Wayback, two extra RPS roundups |

Reading span measured from these readings: **about 42 minutes**, below the task's 120-minute floor; the note says so
under "Timing and scope" and names what is left unread.

Corrections kept on purpose:

1. An early draft of the note said the last source was read at "21:2x"; the clock says 21:31.
2. An early draft read the depot's file count as **672**, taken from the rendered table's `Total` row. The page header
   says **Files 751** (8 April 2024 manifest) and **Files 753** (25 January 2025), so the visible table is partial.
   The note now gives both and marks "no file named for the eyes" as weak evidence.
3. The Eurogamer 2020 review was first attributed to Christian Donlan in the route table; the byline is Robert
   Purchese (Donlan wrote the 2019 feature).
4. The Eurogamer body count was first written as three; the sitemap census shows four Noita URLs, all read.

## Second session (same step), 2026-12-01

| Clock | Stage | What had just happened |
| --- | --- | --- |
| 21:32:35 | resume | `date -u`; read the first session's note; `git log -3` |
| 21:33 | 3 | Steam news API (58 announcements) and the itch devlog index fetched |
| 21:37:50 | 2 → 3 | SteamDB CDX listings, the 2023-12-08 capture, the Aalto lecture page (2019-12-09, 7,277 s) |
| 21:42:19 | 1 | wiki.gg interview catalogue, 80.lv body, the Games Now! catalogue and the Spellcrafting recap |
| 21:43:47 | 3 | depot 881101 CDX; archived change pages with the dated manifest table |
| 21:44:40 | 1 | 80.lv re-fetch (the spoiler sentence sits below the fold) |
| 21:45:19 | 1 | outlet searches: Game Developer, Indie Game Website |
| 21:46:01 | 1-4 | DiGRA paper text, Puzzlebyrinth, RPS 2024 and 2021 pages, Hempuli clip metadata |
| 21:47:50 | end of reading | last body read; note and receipts written afterwards |

Corrections kept on purpose in this session:

1. An early draft of F2232-24 said the 80.lv body contains none of "secret, eye, glyph, hidden, puzzle, language". The
   first fetch stopped above the fold; the full body does contain one spoiler refusal ("can't say what's at the very
   bottom as it's a bit spoiler[y]"). The row now records the refusal and drops the flat negative.
2. The first draft of this session's timing paragraph carried invented checkpoint times (21:52, 21:57, 22:04 …). Only
   readings actually taken with `date -u` are listed now.
3. The Aalto lecture's locator is not new: GATHER_2182 had already listed it as an unread talk. The credit here is the
   body reading, and the note says so.

## Third session (continuation 2), 2026-12-01

| UTC | Stage | What was read |
| --- | --- | --- |
| 21:51:23 | start | `date -u`; note and receipts of the first two sessions read; `git log -3` and `git status` clean at 4dd3b009d |
| 21:52 | 0 | pending rows: folded step2230 and step2231 into IDEAS, left step2233; shortlist addendum updated |
| 21:55:48 | 1 | archived 2019 AMA read in full; one new maker statement (modding off to keep secrets secret) |
| 21:56:34 | 3 | makers' release-notes page (55 dated entries) and GOG Database builds table (59 builds) |
| 21:58:19 | 3 | GOG changelog sizes; 1.0 build 20201015-1909 dated 2020-10-15 |
| 22:00 | 1/4 | Gamereactor 2017-07-24; IGN/GameSpot/Escapist/VICE/Ars searches; museum video metadata |
| 22:04 | end of reading | GDC video page and the 2026 documentary; last new body read |
| 22:05 → | writing | note, ROUTES/QUOTES, checks, commit; scratch `generated/c3/` deleted |

Reading in this session: about 13 minutes (21:51–22:04), across 7 sources and 10 retrieval routes. Clock readings were
taken with `date -u` at the times listed; no body was re-read to fill the clock.
