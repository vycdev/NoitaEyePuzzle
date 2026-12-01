# Routes tried, step 2225 (2026-12-01)

All requests used a generic client name (`eye-puzzle-research/1.0`), one or two at a time, with a pause
between calls. No login, account, form, comment, paywall or certificate bypass.

## Stage 1 — locating the numbered diary

| Route | Result |
| --- | --- |
| Aalto repository copy of Kultima, Ojanen & Nylund 2024 | 4,758,518-byte PDF, 29 pages, text extracted locally; printed pp. 163–179 read. The donation inventory on printed p. 167 names "a development log (html) of one of the team members" on the donated external drive. **No public copy of the log exists in the paper.** |
| hempuli.com/blog index and sidebar | 68 index pages, 191 month links (2009-10 → 2026-10), 657 post titles. |
| All 191 month archives (`rule=month&ruleid=YYYYMM`) | Fetched and parsed: 657 unique post IDs, 412 bodies captured. 0 titles contain "devlog". |
| `rule=id&ruleid=295` | 200; post "Recursive programming, uh oh", posted **2016-01-10**. |
| `rule=id&ruleid=496` | 200; Baba patch notes v1.0.7, 2020-03-14. |
| `rule=id&ruleid=1144` | 200; empty title and body — the blog has no such numbered entry. |
| `rule=id&ruleid=5`, `687` | 5 empty; 687 "Random comic strips", 2026-10-18 (latest). |
| kloonigames.com/blog | 200; WordPress blog, 12 categories, "General (86)" largest. |
| `?s=secret`, `?s=hidden`, `?s=puzzle` | All three return the front page: site search disabled. |
| Categories `noita`, `development`, `interview`, `lectures`, `rapid-gameprototyping`, `postmortems`, `crayonphysics` | 200; `Noita` holds exactly 2 posts, both trailers (2017-07-24, 2019-08-29). |
| 13 paginated `general` and `games` pages | Read; release and industry posts, no numbered devlog. |
| nollagames.com | 200; studio blurb; no blog. |
| nollagames.itch.io/noita/devlog | 38 entries, patch notes only. |
| esa-devlog.tumblr.com | **403** (Tumblr shell); CDX for `esa-devlog.tumblr.com*` returns 0 rows and `esadevlog.tumblr.com*` returns 0 rows. |
| hempuli.com post 169, 2012-07-09 | "Head to https://twitter.com/ESAdevlog": the handle is a **Twitter** account. |
| CDX `twitter.com/ESAdevlog*` | 1,483 status captures, 1,465 unique tweet IDs; **one** non-status capture (a 2014 301). |
| Search `"Blob reactions" "materials.xml" Noita devlog` | Only unrelated `materials.xml` documentation and the devlog's 2019 pages. |
| Search `"Arvi's winter biome" Noita devlog Petri Purho` | Same; no page carries the printout's text. |
| CDX `devlog.noitagame.com/post/*` (recheck) | 50 captured post IDs, all already present in POSTS.tsv; 0 new; the 75 title-only posts still have no capture. |

## Stage 3 — documentary

| Route | Result |
| --- | --- |
| `youtube.com/watch?v=88-ecdOAvs8` watch page | 200; title "Recording The Noita Soundtrack (making of - 2/3)"; `lengthSeconds` 571; publish date 2020-10-15; full description is band/engineer credits and store links. |
| Caption tracks on that page | **0** (`playerCaptionsTracklistRenderer` absent, no `timedtext` URL). No transcript source used. |

## Stage 4 — makers' broadcast prose and the social channels

| Route | Result |
| --- | --- |
| mastodon.gamedev.place account lookup `Hempuli` | id 109291074407846020, created 2022-11-05. |
| Statuses API, 15 pages | **582 statuses**, 2022-11-05 → 2026-09-19; scanned for secret/spoiler/hidden/mystery. |
| `@Hempuli.rss` | Latest 20 posts; same content as the API. |
| Account lookup `PetriPurho` | id 109285379257596259, created 2022-11-04. |
| Statuses API, 5 pages | **192 statuses**, 2022-11-04 → 2026-11-15; scanned. ▲ the October 10 pass already counted 189 to 2026-09-23. |
| ESAdevlog tweet sample 1 (43 pre-2016 IDs) | 10 readable titles, all release/promo. |
| ESAdevlog tweet sample 2 (35 later IDs) | 33 readable; stream links and one-line replies. |
| ESAdevlog tweet sample 3 (59 later IDs) | 46 readable; same. 33 captures returned Wayback error pages. |
| noitagame.com/release_notes | 200, 127 KB; `grep -i eye` returns 0 lines. |
| Wayback devlog root and post captures | Not re-fetched; 2222's reads stand. |
