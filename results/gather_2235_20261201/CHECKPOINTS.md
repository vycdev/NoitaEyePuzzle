# Checkpoints — step 2235 (lane 1), 2026-12-01

All stamps are UTC, read from `date -u` on this Mac.

| Clock | Stage | State at that moment |
| --- | --- | --- |
| 22:49:15 | start | `date -u`; `git status -sb` empty at `3580313a4`; `git rev-list --left-right --count origin/main...HEAD` = 0/0; `notes/pending/` holds `step2233_IDEAS_ROWS.md` and `step2234_IDEAS_ROWS.md` (left untouched); BOOST absent |
| 22:49:53 | 1 | receipts directory and `generated/` scratch created |
| 22:52:00 | 1 | Facepalm Games: live site, presskit, Swapper page fetched; `harjola.com`, `olliharjola.com`, `hillokon.com` do not resolve |
| 22:52:05 | 1 | Wayback CDX for `facepalmgames.blogspot.com`: 73 capture rows, 67 post/archive URLs listed |
| 22:55–23:04 | 1 | 67 Blogger pages fetched (63 at first pass, 4 paced retries; 64 readable: 48 post pages + 16 month archives) |
| 23:00 | 1 | the 2014 `r/IAmA` AUA names Harjola's Reddit account `hillokon` |
| 23:06 | 3 | Arctic Shift: `hillokon` 13 comments (2014 only), 0 posts; `gummikana` 282 comments + 464 posts; later `NollaOlli` 37 + 0; `Hempuli` 297 + 3 |
| 23:08:03 | 3 | Mastodon `@olli_harjola` lookup: created 2024-10-21, 95 statuses |
| 23:10 | 2 | ESAdevlog CDX: 1,483 capture rows, 937 unique status URLs with a 200 capture; first sweep started in capture order |
| 23:12 | 4 | Kloonigames: 1,542 captured `blog/*` URLs, 142 post-shaped URLs, 141 fetched live (139 dated; 128 in 2006–2011) |
| 23:16:22 | 2 | sweep restarted in tweet-ID order (two paced processes, 937 URLs) |
| 23:18 | 5 | podcast pages and libsyn RSS (281 items, 0 `podcast:transcript` tags); Going Rogue Noita transcript (95,627 bytes) screened |
| 23:19–23:26 | 5 | podcast pages (5), libsyn RSS (281 items, 0 transcript tags), wiki translation note, EDGE paywalls, Going Rogue transcript (95,627 bytes) |
| 23:20–23:21 | 2 | three @ESAdevlog **profile** captures read (2014-12-14, 2016-08-18, 2019-09-01); 13 tweets parsed each; found the 2014-10-24 "all the secrets and other content" tweet |
| 23:23–23:34 | 1 | 8 further Blogger post bodies read in full (about, level editor, deprogress, progress, website, moved, plus image-only posts) |
| 23:19 | 3 | Reddit window reading completed (2019-09, 2020-10 read in full; 2024-04/2025-01 empty in the archive) |
| 00:01 | 2 | first sweep pass closes: 908 rows, 561 readable, 316 connection failures |
| 00:04:02 | 2 | retry pass launched on 363 failed URLs (two paced processes) |
| 00:28 | 2 | retry pass closes: **937 unique URLs, 806 answered 200, 778 readable bodies, 63 keyword hits** |
| 00:30 | 2 | six secrecy-shaped hits read in context; stage 2 screening closed |
| 00:30–00:31 | 6 | note, QUOTES.tsv, ROUTES.tsv, IDEAS rows, shortlist refresh |

## Second sitting (continuation), 2026-12-02

| Clock | Stage | State at that moment |
| --- | --- | --- |
| 00:33:00 | 0 | `date -u`; read the first sitting's note and receipts; `notes/pending/` now holds step2233, step2234, step2236 and step2237 row files — all left untouched, nothing folded |
| 00:34:11 | 7 | Wayback CDX domain query for `harjola.com` and `hillokon.com`: **0 capture rows each** |
| 00:35 | 7 | CDX prefix queries: `twitter.com/hillokon` 66 rows / 0 status-200 (only bot accounts `hillokon69864`, `HillOkonkw78314`); `olliharjola` and `oharjola` 0 rows; `facepalmgames` 74 rows / 54 status-200 |
| 00:36 | 7 | `@facepalmgames` collapses to 43 unique status URLs; `mastodon.gamedev.place` account lookup shows no profile fields (no Twitter link published) |
| 00:37:16 → 00:40:03 | 7 | 43 bodies fetched through `web.archive.org/web/<ts>id_/` at 1 request/second, one process; 42 carry text, 2018-11-03 → 2021-03-30 |
| 00:40 | 7 | word-bounded screen of the 42 bodies for secret/hidden/easter/eye(s)/glyph/cipher/alphabet/puzzle/lore/riddle/symbol/mod(s)/modding/workshop/encode/decode/text: **0 hits** |
| 00:40 | 7 | 2016-10-20 profile capture read: bio identifies the account as Olli Harjola's own |
| 00:41:10 | 7 | Nolla 2017-07-13 press release fetched (10,149 bytes), read in full: two 'secret' uses, both side projects |
| 00:42:14 | 7 | snowflake decode of the quoted tweets (2019-09-24 launch; 2021-03-30 final-update remark; 2014-02-18 photo row) |
| 00:43 | 7 | Kloonigames 2007-06/07/08 month archives fetched: 317 bytes each (empty); TIGSource claim kept only as an index snippet |
| 00:43 → 00:50 | 6 | note sections, sources, facts, ideas, receipts updated |
