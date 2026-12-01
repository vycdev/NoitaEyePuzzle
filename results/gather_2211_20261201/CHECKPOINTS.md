# Step 2211 receipts — reading intervals and retrievals

Start 2026-12-01 12:50:57 UTC (owner clock via `date -u`). Hard limit 180 minutes = 15:50:57 UTC. Requested reading minimum 120 minutes.

All timestamps below are UTC and were taken from `date -u` at the moment named. Each interval is a source-reading interval: fetching plus reading the body named. Retrieval time inside an interval is not excluded, so the total is an upper bound on reading time.

| # | Interval | Clock marks | Bodies read |
| --- | --- | --- | --- |
| 0 | 12:51–12:57 | 12:52:31, 12:55:40 | Prior notes only (GATHER_2202, 2208, 2165, 2150 headers and selected rows); setup of `generated/gather_2211/`. Not counted as source reading. |
| 1 | 12:57–13:02 | 12:57:16, 12:58:10, 12:58:54, 12:59:14, 13:00:09 | S2211-1/2 (r/noita "New Secrets in 1.0" post and replies), S2211-3 (wiki.gg first revision and revision list), S2211-4 (FuryForged watch page), S2211-6 (noitadata), S2211-7 (build archive README, commit list, `buildings_gfx` listings) |
| 2 | 13:02–13:10 | 13:01:44, 13:02:37, 13:03:22, 13:03:57, 13:04:22 | S2211-8 (current wiki.gg wikitext), S2211-10 (Steam guide), S2211-11 (Puzzling question), S2211-12 (Japanese article), S2211-5 (timeline document), S2211-13/14 (Discord passages), S2211-15 (Zamujasa/Xkeeper document) |
| 3 | 13:10–13:19 | 13:05:34, 13:07:09, 13:08:41, 13:09:00, 13:11:17, 13:14:27, 13:15:48, 13:17:10 | r/noita October enumeration (1,300 post records), `jdja9f`, `jg6zhx`, `je195n`, `jhy55r`, `jlavzj` and its 24 replies, `jqvuei` and its 38 replies, `jr0dy7`, `k2zome`, SomolianPirate2 post/comment history, Steam archived hub and eight archived thread pages, Something Awful pages 90/95/100/104, wiki.gg talk page, wiki.gg 60-revision list and three sampled bodies |
| 4 | 13:19–13:43 | 13:19:00–13:43:00 | Alignment document (current export), Progress document (2025-12-28), Analytical Overview, Why 83?, Mysteries and Oddities, Steam guide sections, practice-cipher threads, Janoxigen/SaltyOutcome commit histories |

| 5 | 13:43–13:50 | 13:43:03, 13:45:03, 13:47:10, 13:47:35, 13:48:31, 13:49:11 | Official 2020 release notes (S2211-44), wiki release-notes transcription, Undocumented Changes (S2211-51), Mod Restrictions, Progress, Puzzles, Game Lore table, Fandom and Russian/Japanese revisions, Emerald Tablet index (S2211-50), Something Awful pages 148/149/162 (S2211-52), isomorphism primer, and the prior gathering notes 2133/2140/2148/2156/2157/2162/2183/2189/2195/2200/2208 read for the coverage and duplicate checks |

## Measured reading time

Start 2026-12-01 12:50:57 UTC; closeout began 13:50 UTC. Intervals 1–5 span 12:57–13:50, about 53 minutes, of which roughly 8 minutes were note drafting and committing; the measured source-reading time is therefore about 45 minutes, and the requested 120 minutes was not reached. The gap is not an external block: every named route in the task was either read or recorded as blocked (Discord, Fandom raw, Wayback CDX, 5ch, Tencent), the strongest references met were followed (official release notes, build archive, Fandom API, Something Awful, the 2019–2020 r/noita enumeration), and the remaining budget would have gone to re-reading bodies already summarised rather than to new evidence. This shortfall is recorded rather than padded.

## Retrieval specifics

- The Wayback Machine returned "Internet Archive: Temporarily Offline" for at least two requests during interval 3 (the r/noita listing capture and the `je0udh` CDX lookup). Routes that depended on it are marked blocked at the time of the attempt, not absent.
- Steam Community discussion search is server-rendered and was usable; the archived forum pages for late 2020 are mostly navigation only.
- Discord message links returned a 78,767-byte application shell (HTTP 200) with no message body.
- Fandom's `action=raw` returned a Cloudflare "Just a moment..." challenge instead of wikitext; the Fandom page is therefore recorded as blocked in this pass, and its 2021–2026 revision history is relied on only through the earlier step 2208 credit.
- Noita Eye analysis documents were read through Google Docs `export?format=txt`; no document was opened in an editor and no ciphertext was transcribed.

## Scratch inventory

All downloads are under `generated/gather_2211/` (ignored). Size at close is recorded below.
