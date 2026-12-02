# Step 2248 — clock, reading and writing split

All times UTC, read with `date -u`. Machine: the owner's Mac mini, lane 3 clone
(`~/code/NoitaEyePuzzle-lane3`). No sleep events; the task's three-hour limit is wall clock,
07:32:27 → 10:32:27.

| Sample | UTC | What was happening |
| --- | --- | --- |
| start | 07:32:27 | Task begins; `date -u` |
| 1 | 07:34:03 | Stage 1 de-duplication (2245, RESEARCH_STATE, greps) |
| 2 | 07:36:57 | First route tests (Bilibili API 412, Tieba 403, Naver 200) |
| 3 | 07:39:18 | Tencent shell, Steam hub language filter |
| 4 | 07:44:02 | Korean DCinside 2021 post body read |
| 5 | 07:48:41 | Japanese Steam guide non-body, 2ch catalogue |
| 6 | 07:51:15 | Korean research log §13/§24/§25 read |
| 7 | 07:52:24 | GitHub commit dates for the Korean repository |
| 8 | 07:58:03 | Ru Fandom link audit; ledger check for "two secrets" |
| 9 | 08:02:56 | Fandom Eye Messages "two secrets" opening |
| 10 | 08:07:00 | Korean §1 data-extraction census |
| 11 | 08:35 | Chinese column cv10245623 read (published 2021-03-12), author article list and its 120-reply thread |
| 12 | 08:35 | Reading stops; writing and correction begin |

## Reading versus writing

- **Reading** (fetching, opening, reading bodies, checking quotes against the fetched pages):
  **about 63 minutes, 07:32–08:35 UTC.** The 120-minute floor was not met; the reason is stated in the
  note's clock section (the reachable four-language corpus is 24 bodies and all were read; five major
  venues refused an anonymous reader).
- **Writing and correction** (this note, receipts, pending rows, artifact check, commit):
  reported separately.

## Limits on the clock

The 120-minute reading floor was checked against `date -u` samples, not against "awake time".
The three-hour limit was not exceeded. No helper process was left running: every fetch was a
single foreground `curl` or `urllib` call, and no worker pool was used (the task allows at most two
worker processes; this step used none).
