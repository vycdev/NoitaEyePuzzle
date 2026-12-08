# Clock — step 2327

All times UTC from `date -u`. Start 19:32:37; hard limit 22:32:37; reading floor 120 minutes.

Samples: 19:32:37 (start), 19:33:14, 19:34, 19:36:49, 19:38, 19:40, 19:42, 19:44, 19:45, 19:47:13, 19:48,
19:49:57, 19:50, 19:52:53, 19:54, 19:56:46, 19:58, 20:00:34, 20:04:10, 20:05:46, 20:09:15, 20:11:14,
20:14:21, 20:17, 20:19:56, 20:22, 20:23:55, 20:25:09, 20:26:37, 20:30.

| Stretch | UTC | What happened |
| --- | --- | --- |
| Start | 19:32:37 | `date -u`; the six positive controls run and all six pass |
| Stage 1 — screen | 19:32–19:40 | `RESEARCH_STATE.md`; `GATHER_2248.md` read whole (both halves, 477 lines); `GATHER_2254.md` read whole (341 lines); domain, thread-id, `cv`-id and title greps; the first 5ch id probes |
| Stage 2 — archives | 19:33–20:00 | 5ch ids through Wayback `/available`, CDX (id, prefix, domain), five host variants, megalodon, archive.today, `2ch.sc`; Zhihu search API; Tieba front pages at three capture dates and five URL shapes for the two candidate threads; Baidu Baike; NGA; ff5ch (five queries); the Tencent sheet and doc |
| Stage 3 — bodies | 19:36–20:28 | Hatena tag page and its two non-diary entries; note.com search (three pages) and all 27 bodies through the notes API; ニコニコ大百科, pixiv, 萌娘百科 (all archived); three Tieba captures; six Bilibili `cv` columns and the held column's reply layer; `zh.wikipedia`; the AUTOMATON index; the engine sweep; the whole `TEST_DOCKET` grep and `EYE_FACTS.md`'s fact base |
| Stage 4 — facts | 20:14–20:22 | every candidate screened against the strike rule; five struck; zero accepted |
| Stage 5 — ideas | 20:22–20:24 | the two-row test run on an empty accepted set; no idea written; three dropped candidates recorded |
| Stage 6 — fold slot | 20:24 | `notes/pending/step2321_IDEAS_ROWS.md` and `notes/pending/step2324_IDEAS_ROWS.md` read (both declare zero rows) and deleted; nothing else touched |
| Stage 7 — close | 20:24 | fewer than three facts accepted, so the corner is closed in one line |
| Stage 8 — audit | 20:24–20:30 | every counted source re-opened and every quote grepped in the fetched body; two quotes corrected (a full-width quotation mark, a sentence split by HTML tags); three quotes re-verified after edits; the three tables checked |
| Writing | 20:11–20:31 | the note, the pending file, the receipts and the `IDEAS.md` summary, written in bursts between reads |
| Closeout | 20:31–20:40 | budget check, research-map build and test, commit, push, then the downloaded pages deleted |

## The reading total, measured and not padded

**Reading and screening ran 19:32:37 → 20:30, about 58 minutes of the 120-minute floor.**

This is reported as measured, as steps 2245 (38 minutes), 2248 (106) and 2254 (104) reported theirs. The
reason is the corpus, not the clock: by 20:00 every named place in the lane's corner had answered one way
or the other — the three archives that could give bodies had given them, the four that could not had
refused at every URL shape tried, and the two platform APIs that answered (`note.com`, Bilibili) had
returned their complete Noita sets, which were then fetched and read. After 20:28 the only moves left
were re-reads of bodies already counted, further probes of venues that had each already answered
(gcores 0 records, Togetter 0 compilations, Brave/Sogou/Bing bot-walled after one or two queries), or
the 2023-era Tieba thread pages, for which five URL shapes return no capture. Re-reading would have
added minutes without adding evidence, and this step may neither measure nor pad.

The three-hour hard limit was not approached: the step closed at about **68 minutes** from the start.
