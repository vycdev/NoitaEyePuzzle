# Receipts — gather 2296 (2026-12-08), lane 1

Compact receipts for `notes/gather/GATHER_2296.md`. Bulk downloads stay in the ignored `generated/gather_2296/`.

## Clock (`date -u`)

| Checkpoint | UTC |
| --- | --- |
| Start | 2026-12-08 01:41:55 |
| Stage 1 screen finished | 2026-12-08 01:43 |
| Stage 2 surfaces (Steam, Mastodon, Bluesky, blog, release notes, itch, GOG, SteamDB, YouTube, news) | 2026-12-08 01:44–01:53 |
| Stage 3 threads (port thread 7 pages, 1.C3, blog post, itch) | 2026-12-08 01:47–02:04 |
| Stage 3/4 extension (38 itch devlog posts, Noita itch page, two lead-up Steam threads) | 2026-12-08 01:51–02:06 |
| Stage 5 references and full-text thread pass | 2026-12-08 02:06–02:20 |
| Note, ledger fold, checks, commit | 2026-12-08 02:20–02:32 |

Reading sits are in the note's header; the note-writing sits are excluded from the reading figure.

## Screen (Stage 1)

`grep -il` over `notes/` for the nine terms: mastodon 15 files, bluesky 13, kloonigames 26, noitagame 60, itch 295,
release notes 46, patch notes 18, port announcement 2, devlog 54; **328 distinct files**. The full sorted list is
`generated/gather_2296/screen_files.txt`.

## Delta checks (Stage 2), first item seen on each route

| Route | Head (date) | Verdict |
| --- | --- | --- |
| Steam news API (101 items) | 2026-11-02 third-party port story; newest maker item 2025-01-25 | unchanged |
| Steam news RSS (10 items) | 2025-01-25 | unchanged |
| noitagame.com release notes | `RELEASE NOTES - Jan 25 2025` | unchanged |
| Hempuli Mastodon (796 statuses) | 2026-12-03 | unchanged |
| Hempuli Bluesky | 2026-12-07 12:46 | unchanged |
| Harjola Mastodon (98) | 2026-12-07 15:08 | unchanged |
| Purho Mastodon (358) | 2026-11-15 | unchanged |
| Studio Bluesky (two feeds) | 2025-07-07 / 2025-03-14 | unchanged |
| Hempuli blog | 2026-12-05 | unchanged |
| GOG builds (5) | 2025-01-25 | unchanged |
| itch devlog (38 entries) | 2025-01-25 | unchanged |
| SteamDB Wayback (CDX) | one capture since 2026-12-01: 2026-12-03 23:15:56 | no newer capture |
| Nolla YouTube (15) | 2022-03-31 | unchanged |
| Hempuli YouTube | empty feed | unchanged |
| Google News | 2026-12-05 | unchanged |
| Bing News | 2026-10-13 | unchanged |
| Bluesky search (4 queries) | newest `noita` post 2026-12-07 18:13 | unchanged |
| Mastodon `#noita` | 2026-12-05 | unchanged |
| Wikipedia revisions | 2026-12-05T05:09:11Z | unchanged |
| MP2 Mastodon (101) | 2026-12-03 | unchanged |
| Reddit `gummikana` | 2026-02-21 | unchanged |
| Going Rogue commits | 2026-12-02T19:19:59Z | unchanged |

## Thread counts (Stage 3)

| Thread | Parsed | Notes |
| --- | --- | --- |
| ESA port announcement, topic 6757179594733588932 | 103 (7 pages: 15×6 + 13) | no maker/porter author; zero keyword hits for letter, pillar, circle, secret, new content, hint |
| ESA "Version 1.C3", topic 690873811210379226 | 13 | no maker author |
| Hempuli blog 2024-10-23 post | 0 | no comment facility exists |
| 12 itch devlog entries (2023-03-11 → 2025-01-25) | 6 | one maker reply in the whole 38-post devlog set (2020-06-30) |
| All 38 itch devlog entries | 27 | maker replies: 1 |
| Noita itch game page | 86 (3 paging views, 160 unique rows incl. replies) | maker replies: 1 (2019-09-27) |
| ESA "We're working on fixing the issues" (2024-02-01) | 42 | no maker post |
| ESA "MacOS support disabled for now" (2023-09-04) | 32 | maker posts: 2 (Steam Deck, framerate) |
| ESA FLAC / OST soundtrack notes | 5 / 7 | no maker posts |

## Refusals

- SteamDB live depot page: 403 (2026-12-08 01:48 UTC).
- Noita announcement pages, gids 1789580505373683, 5759616966682704391, 5963414363405972831: "Steam Community :: Error".
- `spelunky.showlike.libsyn.com/rss`: TLS `tlsv1 unrecognized name` on https, 301 to the same host on http.
- Instagram `@noitagame`: login wall (held at S2287-20), not retried.
- Steam client, login and any download: not used.

## Bulk downloads kept (ignored `generated/gather_2296/`)

`steam_news.json`, `esa_news.json`, `steam_rss.xml`, `release_notes.html`, `hempuli_blog.html`,
`itch_devlog.html`/`.rss`, `amp_<38 ids>.html`, `itch_<38 ids>.html`, `itch_noita_game.html` +
`itch_noita_c2.html`/`c3.html`, `thread_port*.html`, `thread_1c3.html`, `th_fix_p*.html`, `th_mac_p*.html`,
`bsky_*.json`, `masto_*.json`, `mp2_*.json`, `gog_builds.json`, `wayback_steamdb.txt`, `yt_*.xml`,
`gnews_noita.xml`, `bing_noita.xml`, `wiki_revs.json`, `reddit_gummikana.json`, `goingrogue.json`, and the
parsers `parse_steam_thread.py`/`parse_itch.py` with their text outputs. Total well under 1 GiB; nothing deleted.
