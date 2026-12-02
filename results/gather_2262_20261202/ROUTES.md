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

## Continuation, 2026-12-02 17:56–18:14 UTC

| Time | Route | Result |
| --- | --- | --- |
| 17:57 | Google Doc "Grand Glyph Document" via `/mobilebasic` | 200 but **127 KB of encoded script**, no readable text; the document's own `export?format=txt` route then answered 200 with 10 KB of plain UTF-8 text, which is what S2262-35 reads. The first route is recorded so the successful one is not mistaken for the document's HTML. |
| 17:58 | `nollagames.com/falling-everything` | **404** (280-byte Apache error page); the engine page no longer exists at that path (S2262-45). |
| 18:04 | `noita.wiki.gg` live pages | **403** challenge, as before; the interview list was read through the 2025-07-21 Wayback capture (S2262-36). |
| 18:08 | Steam public news API for Baba (app 736260, count=100) | 200 JSON, items back to 2019-05-28; no login (S2262-29). |
| 18:09–18:11 | itch.io pages for Hempuli's games (Mobile Suit Baba, Baba Files Taxes, Feast Thine Eyes On Flowers, Baba Is Quiz, A Solitaire Mystery) | All **200**; descriptions read, nothing downloaded or played. |
| 18:11 | Steam Community guide 2725290821 | 200, 198 KB HTML; the guide text read in part (S2262-40). |
| 18:12 | Kickstarter campaign page via its 2026-10-16 Wayback capture | Capture is a **1.9 KB anti-bot shell** (798 characters); the campaign body is not archived. Recorded as a refusal (S2262-44); the boardgame's rules stay unread. |
| 18:12 | `bitewinggames.com` live | Not retried this sitting; the earlier 403 Cloudflare refusal at 17:50 stands. |

## Third sitting, 2026-12-02 18:21–18:38 UTC

| Time | Route | Result |
| --- | --- | --- |
| 18:24 | `s3.amazonaws.com/noitagame/screenshots/screenshot_00N.jpg` (four names tried) | **`NoSuchBucket`** (XML, 299–319 B). The bucket the site's older markup points at no longer exists; the live `noitagame.com/screenshots/` path served the same files. Dated route note (S2262-58). |
| 18:24 | `public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?actor=hempuli.bsky.social` | **200 JSON**, no login, 30 posts per page; 25 pages returned the whole authored feed (498 posts). The account's profile record gave the creation date. No status was liked, replied to or posted. |
| 18:24 | `web.archive.org` availability for `noita.wiki.gg/wiki/Books` and `/Mountain_Altar` | 200 with November 2026 captures; both read through those captures because the live wiki serves the JavaScript challenge recorded above. |
| 18:27 | `noitagame.com/screenshots/screenshot_00{2,3,5,9,10,13,14}.jpg` | 200 JPEGs; read as images only, no download of a game, audio or asset. |
| 18:31 | `kloonigames.com/blog/` and its public WordPress feed `wp-json/wp/v2/posts?after=2024-01-01` | 200; ten posts returned, three dated after 2024-01; two bodies read. The feed's `link` field points at `wordpress.kloonigames.com`, whose single-post JSON route returned non-JSON (HTML), so the site's own permalink was used. |
| 18:35 | `baba-is-you.fandom.com/api.php?action=parse&page=…` | 200 wikitext for the Museum pages and levels; `Become`, `Facedby` and `Happy` pages do **not exist** on the wiki (missingtitle), a dated documentation gap for the 2026 update's words. |
| 18:37 | Steam app 1161410 in `?l=japanese`, `?l=schinese`, `?l=russian` | 200 HTML; description-level reads only, no client. Vol. 3 remains in English in all three. |

## Standing limits (unchanged)

No login, account, client, purchase or download of a game, audio, font or asset; no post, comment or contact. Reddit,
BoardGameGeek and the live wiki.gg stay refused as recorded above. No mirror, proxy or unnamed archive was used.

## Fourth sitting — routes (2026-12-02 18:58–19:02 UTC)

- **Read**: `public.api.bsky.app` public `getAuthorFeed` for `noitagame.bsky.social` (14 posts), `nollagames.bsky.social` (2) and `olliharjola.bsky.social` (22); `mastodon.gamedev.place` public `lookup` and `statuses` for `PetriPurho` (240 of 358, 2023-07-19 … 2026-11-15). All saved under `generated/gather_2262_20261202/cont4/`.
- **Refused 19:00 UTC**: guessed handles `harjola.bsky.social`, `olli-harjola.bsky.social` → `Profile not found`; `mastodon.gamedev.place/@Harjola` → `Record not found`. The real channel was found by the public display-name actor search, so the guesses are a route note only.
- **Duplicate-only search 19:02 UTC**: one web search for a post-2021 Teikari interview returned the 2024 Draknek & Friends podcast (Zencastr, 2024-11-07), already read at S2238-29, and a 2026-11-04 third-party profile page (`indiemakerlist.com`) that repeats public facts and names no eye property — background, not counted.
- Purho's Bluesky (`petripurho.bsky.social`) is a username reservation (2024-02-07) plus a 2024-11-16 "I deleted my Twitter posts" note; no content there.

## Fifth sitting — routes (2026-12-02 19:04–19:06 UTC)

- **Read**: `nollagames.itch.io/noita/devlog` (12 entries, 2023-12-13 … 2025-01-25) and one body,
  `nollagames.itch.io/noita/devlog/711710/noita-epilogue-2-update` (page metadata dates it 2024-04-08T17:08:39Z). Both
  fetched as plain public HTML with a generic client name, saved under `generated/gather_2262_20261202/`. No refusal on
  this route.
- **Duplicate, not counted**: the Epilogue 2 body is the same text as the store release note credited at F2225-18. Its
  `[REDACTED]` tokens are recorded as a background observation about the makers' redaction habit, not as an item.
- No login, client, purchase, download of a game or audio, post or contact; no game file or asset opened.
