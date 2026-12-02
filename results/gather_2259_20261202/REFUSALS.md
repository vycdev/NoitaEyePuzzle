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

## Continuation 1 (15:48–17:15 UTC)

Clock readings in this sitting were taken at 15:48, 15:54 and 16:02; individual fetch times below are reconstructed from
those three readings and marked "≈". They are ordering receipts, not stopwatch splits.

| When (UTC, 2026-12-02) | Route | What came back | How the body was reached, if at all |
| --- | --- | --- | --- |
| ≈15:52 | `destructoid.com/reviews/review-environmental-station-alpha/` (live) | Cloudflare interstitial, 5,976 bytes. | Read through the [2024-09-14 Wayback capture](http://web.archive.org/web/20240914212218/https://www.destructoid.com/reviews/review-environmental-station-alpha/) instead (S2259-29). |
| ≈15:52 | `web.archive.org/web/…/VideoGame/TheSwapper` | "429 Too Many Requests" (1,867 bytes) on the first attempt. | Read on a second attempt at the 2026-10-29 capture and counted as S2259-39; the first failure is kept so the route is dated. |
| ≈15:55 | `esa.wiki.gg/wiki/Alien_language` | wiki.gg challenge page, 407,098 bytes of shell, no article text. | Not reached; the ESA body used is the Fandom stub (S2259-1) plus TV Tropes (S2259-28). |
| ≈15:57 | `tvtropes.org/…/EnvironmentalStationAlpha` (live, second attempt) | Cloudflare, 5,850 bytes. | Already read through Wayback; the live route stays refused. |
| ≈15:59 | Fandom `?action=raw` for two Baba level pages | Cloudflare challenge (5,552 and 5,540 bytes). | The `action=parse&prop=wikitext` API answered normally and is the route used (S2259-32). |


