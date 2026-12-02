# Gather 2262 — dated refusals and route notes

All timestamps UTC, 2026-12-02, taken with `date -u`. Nothing was bypassed: no login, account, paywall, certificate or
client was used. Requests were one or two at a time with a generic desktop user-agent and pauses between calls.

| Time | Route | Result |
| --- | --- | --- |
| 17:21 | `environmental-station-alpha.fandom.com/wiki/Environmental_Station_Alpha_2` (HTML) | **403** (5,840-byte block page). The wiki's own `api.php?action=parse` answered 200 with the same page's wikitext, which is what S2262-1 reads. |
| 17:22 | `esa.wiki.gg/api.php` (the second ESA wiki) | **403**, 407,327-byte wiki.gg JavaScript challenge, as recorded at S2259-55 and S2238-18. Not retried. |
| 17:35–17:40 | `reddit.com/r/noita/comments/tl2sz4.json`, `1gpuxjc.json`, `old.reddit.com/.../.rss`, `www.reddit.com/.../tl2sz4.rss` | **403** with a 189,908-byte "Welcome to Reddit" shell on the JSON and `old.reddit` routes; the `.rss` route returns 404. Wayback availability API: **zero snapshots** for either thread. Both posts are found-not-read (S2262-22). |
| 17:36 | `noita.wiki.gg` live pages (all Noita wiki rows) | **403** challenge. Every wiki row was read through a dated Wayback capture instead; each row states the capture date. |
| 17:39 | `noita.wiki.gg/wiki/Eye_Messages` live | **403**; read through the 2026-09-01 capture. |
| 17:50 | `boardgamegeek.com/xmlapi2/search` | **401** ("Unauthorized. See …"), i.e. the API needs a token; not pursued. |
| 17:50 | `kickstarter.com/projects/bitewinggames/baba-is-you-the-board-game`, `bitewinggames.com` | **403** Cloudflare challenge on both (5,866 and 5,529 bytes). The 2026 boardgame's own pages were not read (S2262-27). |
| 17:52 | `archive.org/wayback/available` for the two Reddit threads | 200, but `archived_snapshots` is empty for both. |
| 17:55 | `noita.wiki.gg/wiki/Eye_Messages` `id_` capture | 200 with a **zero-byte** body on the first attempt (rate limit); a three-second pause and the ordinary capture URL then returned 21,054 bytes. Recorded rather than hidden. |

## Routes opened but not needed

- Steam's public `storesearch` and `ISteamNews` endpoints (no login) — used for S2262-3 and S2262-4.
- Mastodon's public account-lookup API — used for S2262-21; no status list was re-read.
- Bandcamp album and track pages — read for text and cover images only; no audio was requested or downloaded.
- Steam store pages in four languages — description-level HTML reads only, no client.

## Standing limits

Reddit refused every route tried in this step. No attempt was made to reach it through a mirror, proxy, archive service
not named above, or an app; the two posts stay found-not-read and earn nothing. The boardgame's rules were not read for the
same reason. No game, soundtrack, save, binary or asset was downloaded or opened.
