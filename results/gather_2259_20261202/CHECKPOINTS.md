# Step 2259 receipts and clock

Gathering only. No test, score, fit, count, simulation or search was run; no Eye input was opened or hashed; no game was
downloaded, installed or launched; nothing was posted or contacted.

## Clock (`date -u`)

Start **2026-12-02 15:05:50 UTC**. Checkpoints were sampled throughout; the table groups them by activity rather than
pretending the stages were cleanly separated (they were not: the Baba and Swapper pages were interleaved with the Stage 1
refusals, and verification ran inside the writing block).

| activity | window (UTC) | measured |
| --- | --- | --- |
| Stage 0 — clock, grep of the six record files and 129 gather notes, then reading GATHER_2144, GATHER_2238 and GATHER_2256's summaries and tables | 15:05:50 – 15:09:30 | 4 min reading |
| Stage 1 — ESA: the Fandom API (118 titles), the script/Endings/Mwyah pages, the HonestGamers body, and the dated refusals at TV Tropes, wiki.gg, TCRF and live GameFAQs | 15:09:30 – 15:15:20 | 6 min reading |
| Stage 2 — Baba: the all-titles list, Letters, Dream Secret, HIDE, Metatext, Red Dragon, both Museum hubs, 34 + 39 level pages queried for quoted signs, Special object, Level Editor, Level Data | 15:15:20 – 15:18:00, then 15:19:35 – 15:21:00, 15:30:00 – 15:31:00, 15:41:00 – 15:42:00 | about 9 min reading |
| Stage 3 — The Swapper (all 33 transcript entries through Wayback, PCMag, the XboxAchievements guide through Wayback) and the Kloonigames sweep (index + 39 game pages, five written postmortems) | 15:18:00 – 15:23:20, 15:26:40 – 15:30:00 | about 11 min reading |
| Stage 4 and cross-checks — the Hempuli posts and their rule IDs, petripurho.com, the two Wikipedia articles, GATHER_2256's and GATHER_2238's information tables | 15:30:00 – 15:32:00 | 2 min reading |
| **Lane-1 ledger work** | 15:23:20 – 15:26:40 | 3 min writing |
| The note and the receipts | 15:32:00 – 15:36:50 | 5 min writing |
| Verification pass — every quotation re-opened against its saved copy, the second Unused-levels batch, the two unread postmortem bodies, four corrections | 15:36:50 – 15:42:50 | 6 min, mixed reading and checking |
| Close-out — IDEAS block and rows, map build, tests, artifact budget, commit, push, final clock | 15:42:50 – 15:52 | 9 min writing |

**Reading minutes on sources and record bodies: about 29.** **Writing minutes: about 19** (note, receipts, the lane-1
ledger, checks and the commit message). Total wall clock at close: **about 47 minutes**.

**The 120-minute reading floor was not reached**, and the shortfall (about 91 minutes) is recorded here rather than padded.
The cause is not an external blocker. The three games' bodies were exhausted at about minute 30; the rest of the window went
to verifying every quotation against its saved copy, re-checking the two record tables, and correcting four things the
verification caught (a sentence whose only route was a blocked Steam guide, the XboxAchievements route, two page counts,
and one already-credited fact that the note had presented as new). No further body was found that would add a distinct
information item without taking the count past the task's own cap of about 25, so the step closed early and well inside the
180-minute stop. Targets a later step could use to spend the missing hours honestly: the LP Archive's video parts (needing
captions, i.e. a download this step was not authorised to make), the Facepalm blog archive (its CDX endpoint was offline,
see `REFUSALS.md`), the untranscribed ESA developer commentary in that LP, and the four Museum alias pages.

## What was kept in `generated/`

`generated/g2259/` holds the fetched pages used above: Fandom API JSON, the two Wikipedia bodies, the HonestGamers body,
the Swapper FAQ text and the XboxAchievements guide through Wayback, the 39 Kloonigames game pages, the five postmortems,
the Hempuli post pages and the handful of refusal bodies. It is all ignored, under 15 MiB, and kept only so every quotation
can be re-checked without re-fetching. Nothing was downloaded that is not a public page; no asset, binary, save or archive.
