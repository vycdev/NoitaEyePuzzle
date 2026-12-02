# Step 2259 — dated refusals

Every refusal below was hit while resolving a *named* body, is dated by `date -u`, and earns no source credit. The search
engine's excerpt of a refused page is never counted as reading.

| When (UTC, 2026-12-02) | Route | What came back | How the body was reached, if at all |
| --- | --- | --- | --- |
| 15:07, 15:13 | `tvtropes.org/pmwiki/pmwiki.php/VideoGame/EnvironmentalStationAlpha` | Cloudflare interstitial, 5,806 bytes, "Just a moment… Enable JavaScript and cookies to continue". The page's own text was never served. | **Reached at 16:39 through the [2026-11-09 Wayback capture](http://web.archive.org/web/20261109162611/https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/EnvironmentalStationAlpha)** and then read whole (S2259-28); the capture date is recorded in the source row. A second live attempt at 16:32 refused again (5,850 bytes of challenge). |
| 15:07, 15:13 | `esa.wiki.gg` (`/wiki/Alien_Cypher`, `/api.php`) | wiki.gg challenge page (403, then an HTML "Just a second…" shell for the API). | Not reached. The English ESA wiki therefore contributes only its Fandom stub (S2259-1). |
| 15:07, 15:14 | `tcrf.net` (three articles and `api.php`) | Cloudflare challenge. | Not reached. No unused-content claim is made. |
| 15:07, 15:10 | `gamefaqs.gamespot.com` live pages (three URLs) | 403 with a Cloudflare shell. | The Swapper FAQ was read through its 2025-10-30 Wayback capture instead (S2259-17); the live page was never used. |
| 15:08 | `www.reddit.com/search.json` and `old.reddit.com` search | The JSON endpoint answers 403 with an HTML body; `old.reddit.com` answers 200 but serves a 343 KB login/consent shell with no result text (two extractable lines). | Not reached. No Reddit body is cited. |
| 15:13–15:23 | `web.archive.org/cdx/search/cdx?url=facepalmgames.com…` (three calls) | The service's "Internet Archive services are temporarily offline" page (14 lines of error HTML each time). The availability API answered once, which is how the GameFAQs capture was found. | The Facepalm development-blog pagination was **not** read here. The 2013 dev diary and both Jubert postmortems are already credited at S2238-50, -49, -53 and were not re-read. |
| 15:30 | `everything.explained.today/The_Swapper/` | A shell with no article text (two extractable lines). | Not reached; not cited. |
| 15:06, 15:13 | `environmental-station-alpha.fandom.com` HTML pages | The article HTML returns 403 for a normal user agent; the **MediaWiki API** answers normally. | The API is the route used for every Fandom body in this step; the HTML refusal is recorded so the method is clear. |
| 15:14 | `gamefaqs.gamespot.com/pc/135177-environmental-station-alpha` | 403 challenge. | No GameFAQs ESA guide was read. |
| 15:38 | `xboxachievements.com/game/the-swapper/guide` (live) | Cloudflare challenge (5,704 bytes, no article text). | The guide was read through its [2025-08-21 Wayback capture](http://web.archive.org/web/20250821163922/https://www.xboxachievements.com/game/the-swapper/guide/) instead (S2259-18); the live page was never used. |
| 15:20 | `lparchive.org/Environmental-Station-Alpha/Update 17/` | 404 (1584 bytes). The archive's 21 parts are YouTube links; the index page carries no per-part text. | Index only; its introduction was read in continuation 1 and counted as S2259-35; a second part URL (`Update 16`) also returned 404 here. |

## Continuation 1 (15:48–16:20 UTC; last commit 16:12)

Clock readings in this sitting were taken at 15:48, 15:54 and 16:02; individual fetch times below are reconstructed from
those three readings and marked "≈". They are ordering receipts, not stopwatch splits. The section heading first said
"15:48–17:15", which overran the sitting's last commit (16:12 UTC); it is corrected here rather than rewritten, and the
fetch rows are unchanged.

| When (UTC, 2026-12-02) | Route | What came back | How the body was reached, if at all |
| --- | --- | --- | --- |
| ≈15:52 | `destructoid.com/reviews/review-environmental-station-alpha/` (live) | Cloudflare interstitial, 5,976 bytes. | Read through the [2024-09-14 Wayback capture](http://web.archive.org/web/20240914212218/https://www.destructoid.com/reviews/review-environmental-station-alpha/) instead (S2259-29). |
| ≈15:52 | `web.archive.org/web/…/VideoGame/TheSwapper` | "429 Too Many Requests" (1,867 bytes) on the first attempt. | Read on a second attempt at the 2026-10-29 capture and counted as S2259-39; the first failure is kept so the route is dated. |
| ≈15:55 | `esa.wiki.gg/wiki/Alien_language` | wiki.gg challenge page, 407,098 bytes of shell, no article text. | Not reached; the ESA body used is the Fandom stub (S2259-1) plus TV Tropes (S2259-28). |
| ≈15:57 | `tvtropes.org/…/EnvironmentalStationAlpha` (live, second attempt) | Cloudflare, 5,850 bytes. | Already read through Wayback; the live route stays refused. |
| ≈15:59 | Fandom `?action=raw` for two Baba level pages | Cloudflare challenge (5,552 and 5,540 bytes). | The `action=parse&prop=wikitext` API answered normally and is the route used (S2259-32). |

## Continuation 2 (16:13–16:45 UTC)

Clock read at 16:13, 16:17, 16:22 and 16:24; the rows below fall between those readings and are ordered by the calls that
produced them. No body was read twice from a route already recorded above.

| When (UTC, 2026-12-02) | Route | What came back | How the body was reached, if at all |
| --- | --- | --- | --- |
| 16:14 | `old.reddit.com/r/metroidvania/comments/kqgb7b/…` | 200 but a 343 KB consent/login shell with a 40-character extractable body ("Welcome to Reddit"). | Not reached; no Reddit body is cited. |
| 16:15–16:20 | `web.archive.org/cdx` again (two calls for `facepalmgames.com/*`); `blog.facepalmgames.com`; `www.ivoox.com/…rf_7562873…`; `www.bigsushi.fm` (two routes) | The Archive's "services are temporarily offline" page (11,832 bytes); the Facepalm blog subdomain did not resolve (curl exit 6, no file written); ivoox answered with no readable body twice. | The Facepalm blog remains unread; the 2013 dev diary and both Jubert postmortems stay credited at S2238-50, -49, -53 and were not re-read. Jubert's live blog was used instead for the writer's own posts (S2259-46 to -49). |
| 16:18–16:20 | `esa.wiki.gg/api.php`, `environmental-station-alpha.fandom.com/api.php` | wiki.gg challenge page (407,347 bytes); the Fandom API answered normally and returned four titles, all of which are already in the note (Alien Cypher, Temple, Guard Robot, Endings). | The Fandom API rows are already credited; the wiki.gg route stays refused. |
| 16:22–16:24 | `giantbomb.com/wiki/Games/Environmental_Station_Alpha`; `neoseeker.com/the-swapper/`; `gamepressure.com/the-swapper/walkthrough.z3b3a`; `www.gamereactor.eu/what-is-the-swapper` | Giant Bomb: Cloudflare "Attention Required" block; Neoseeker: "Security check" page (257 characters); Gamepressure: 404; Gamereactor: served page carried only navigation chrome (2,188 characters). | None read; none cited. |
| 16:23 | `forum.cavestory.org/threads/environmental-station-alpha.4709/` | 200, but the served page is the forum shell (4,730 characters, navigation only) and its search requires a login, which is not available and not attempted. | Not read; not cited. |

## Continuation 3 (16:29–17:00 UTC)

Clock read at 16:29, 16:32, 16:35, 16:36 and 16:40. One Reddit body was reached through a capture (S2259-52); everything
below stayed refused.

| When (UTC, 2026-12-02) | Route | What came back | How the body was reached, if at all |
| --- | --- | --- | --- |
| 16:30 and 16:36 | `web.archive.org/web/2023…/r/metroidvania/comments/j9s72v/environmental_station_alpha_review/` (the availability API named the 2023-06-15 snapshot) | Both the generic `2023` redirect and the exact timestamp serve an 8,593-character shell with no post text and no `"created"` fields. The search-engine excerpt ("The alien language… I found no fun") is not counted. | Not reached; no item. |
| 16:33 | `archive.org/wayback/available?url=esa.wiki.gg/wiki/Alien_Language`; then `web/2025id_/https://esa.wiki.gg/wiki/Alien_Language` | Availability API: `"archived_snapshots": {}` (zero captures); the `id_` fetch returns a 4,604-byte error page. | Not reached; the ESA script is documented here only by the Fandom stub and the already-credited guides. |
| 16:34–16:35 | `web.archive.org/cdx` for `facepalmgames.com` (domain match, two limits) and `blog.facepalmgames.com*` | The larger queries return the Archive's "Internet Archive: Temporarily Offline" page (11,832 bytes); one small `facepalmgames.com` query answered, but its rows are the studio root and well-known files, not the dev blog. | The Facepalm blog remains unread; already-credited Jubert rows were not re-read. |
| 16:37 | `web.archive.org/cdx` for `facepalmgames.com/blog*` | Empty answer (no rows). | No blog route found. |



## Continuation 4 (16:47–16:55 UTC)

| When (UTC, 2026-12-02) | Route | What came back | How the body was reached, if at all |
| --- | --- | --- | --- |
| 16:50 | `archive.org/wayback/available?url=reddit.com/r/metroidvania/comments/mtyfiv/...` | One 200 snapshot named: 2021-04-19 11:22:48. | — |
| 16:50–16:51 | `web/20210419112248id_/https://www.reddit.com/r/metroidvania/comments/mtyfiv/...` (S2259-56) | 493,509-byte page whose stripped text is about 1,434 characters: a JavaScript shell with no post title, body or comments. | Not reached; no item. The Stage 4 account count is unchanged. |

## Correction, 2026-12-02 17:00 UTC — the Facepalm refusal was temporary

The three Facepalm refusals above (S2259-27 at 15:18, S2259-50 at 16:20–16:39, S2259-55 at 16:30–16:40) all record the
Wayback CDX endpoint answering with its "Internet Archive services are temporarily offline" page. On a retry at
**17:00 UTC** the same endpoint answered normally for `facepalmgames.com*`, and the studio's blog was then read:
two bodies counted (**S2259-57**, the 2012-07-31 narrative-design hiring post; **S2259-58**, the 2013-05-24 artwork
post plus the blog's own Archives widget and the 2012–2013 CDX post list). The refusals stay on the record because they
are what happened at those times; they are superseded, not deleted. Inventory receipt: `FACEPALM_BLOG.md`.
Two further per-year CDX queries (2010, 2011, 2014, 2015) timed out or returned the offline page in the same sitting, so
posts outside 2012–2013 remain known only from the Archives widget.
