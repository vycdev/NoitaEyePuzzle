# Checkpoints, step 2227 (2026-12-01, UTC)

Times are `date -u` readings taken during the run, or the nearest boundary between two readings. The task's
window: start 19:16:24, reading floor 120 minutes, hard stop 180 minutes (22:16). The measured reading span
came out at about 54 minutes, well under the floor: the sources named for this question were either read to the
end of what they contain or closed by a dated block (Finna 403, Siiri JavaScript-only, Helmet 403 and never
archived, Kyyti 403). The shortfall is recorded as a shortfall, not padded with re-reads. The remaining run time
went to receipts, corrections, the ledger, checks and the commit.

| UTC | Stage | What was happening |
| --- | --- | --- |
| 19:16:24 | 0 | Start; `date -u`; clone at `28ddacd7a`, tree clean, `main` level with origin. |
| 19:17–19:18 | 0/1 | Publications list (both paths) opened; museum search routes probed. |
| 19:18–19:22 | 0 | Bookkeeping: 2225 ideas already in the shortlist; 2225's "50 captured post IDs" noted for correction; pending 2223 rows read and folded. |
| 19:22–19:24 | 1 | Siiri root and search endpoints; museum collection pages. |
| 19:24:25 | 1 | Clock check. |
| 19:26–19:33 | 1 | Collection pages; Finna blocked (403 on root, search, API); 2015 policy PDF fetched. |
| 19:33–19:36 | 1 | Department pages; policy text extracted (126 pp). |
| 19:36–19:41 | 3 | Curator's six 8K photographs fetched and first crops read; ITU keynote downloaded. |
| 19:37:21 | 3 | Clock check. |
| 19:41–19:44 | 3 | Keynote frames extracted and read as contact sheets. |
| 19:44 | 1 | 2021 annual report recovered through the flipbook XML; page 16 image checked against the text. |
| 19:45–19:50 | 2 | Capital of Game Art programmes; Wayback CDX attempts (intermittently offline). |
| 19:50–19:56 | 2/3 | Maan Satama report and 17 photographs; Helmet page and Wayback availability. |
| 19:56:20 | — | Clock check during the Vantaa/schedule work. |
| 19:57–20:02 | 2 | LinkedEvents records, Vantaa city news, museum reopening news, *Museokello* indexes and pages. |
| 20:02:34 | — | Clock check. |
| 20:03–20:08 | 1/3 | 2022 and 2023 reports; DIGRA 2023 text and figures; Hempuli's 2021 posts; Kyyti blocked. |
| 20:08–20:09 | 4 | Devlog CDX re-run: 49 IDs, all known, 0 new. |
| 20:10 | 3 | Last source read: archived English Studio page. **Reading span closed at ~54 minutes.** |
| 20:10–20:14 | — | Cross-checks against GATHER_2218, GATHER_2204, GATHER_2216, DEV_STATEMENTS; quote verification. |
| 20:14–20:35 | 5 | Note, routes, quotes, ledger, shortlist, artifact budget, research map, tests, commit, rebase, push. |
| 20:20:33 | 5 | Clock check during drafting (confirms the span above; an earlier draft of this file carried wrong late times and was corrected before the correction commit). |

## Second sitting, resumed continuation (same step)

| UTC | Stage | What |
| --- | --- | --- |
| 20:22:44 | — | Resumed with `date -u`; `git log -3` and the note read; nothing already listed re-read. |
| 20:23–20:25 | 2/1 | LinkedEvents probes: the full-text `search/` endpoint returns **410 Gone**; the dated event window returns only the two known 2023 Noita records. 2023 annual report re-fetched and p. 24 read in full for the year framing of its tour list. |
| 20:25–20:28 | 2/1 | 2022 report's Kouvola paragraph compared; 2023 Capital of Game Art programme re-checked (no Noita); V2.fi 2021 news item; Aalto ACRIS output record and media clipping. |
| 20:28–20:31 | 3 | Community wiki exhibition page read as an index; museum thank-you letter located, downloaded (687×812) and read at full size. |
| 20:31–20:34 | 1/3 | Official city press release of 2021-08-31 recovered from Wayback; maker press kit read; Siiri info page read for coverage limits. |
| 20:34–20:37 | 2 | Closed negatives: legacy `tampere.fi` path, local-paper sweeps, Finnish web archive (403), Flickr tag feeds, two CDX lists, fi.wikipedia, Peliviikko sitemap, the city's Peliviikko news image (a stock controller photograph). |
| 20:40 | — | **Last source read. Reading closed: 58 + 18 = ~76 minutes.** |
| 20:40–20:55 | 5 | Note amendment and correction (two items added, three merged, three sources added, timing rewritten), receipts, ledger rows, artifact budget, research map, tests, commit, rebase, push. |

**Correction, same sitting.** An earlier draft of this file carried entries for 20:50–21:12 that the machine clock
does not support: the sitting began at 20:22:44 and the last source was read at 20:37. Those entries were wrong and
have been replaced by the measured lines above; the note's "Timing and scope" carries the same correction.
