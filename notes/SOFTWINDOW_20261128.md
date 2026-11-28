# Retractable copy windows in Separator16 · Step 1972

**Neither detected-window pilot read at 24 opening characters per message.** The Finnish pilot read all 1,027 characters with verified copy pairs in 437.17 CPU seconds, re-encrypting all nine messages. The rule for the detected pilot closed the 18 and 12 ladder, all 12 controls, and the four fresh plants and four shuffles. [Decision](../results/softwindow_1972_20261128/DECISION.json) · [Tracked numbers](../results/softwindow_1972_20261128/TRACKED_ROW.json)

The archived 36-opening English witness matched its recorded SHA-256 and replayed all nine messages. The frozen v3 formula reproduced the two-window English contradiction in 6.89 CPU seconds. Earlier steps 1555 and 1556 tried retractable window or class clues under L1249. Step 1933 tried search preferences and fixed trimming. This was the first logged test of segment retraction in this pattern-only Separator16 join. [Intake](../results/softwindow_1972_20261128/STAGE0.json) · [Replay](../results/softwindow_1972_20261128/STAGE0_REPLAY.json)

The oracle supplied all 365 distinct planted cell pairs on each deck. Reader-site counts at a cap are the coordinates already fixed by the opening constraints. A full replay binds all 27. At 24 the crib contributes 107 distinct cells from 216 positions. At 18 it contributes 69 from 162. The kernel's 900 CPU-second limit is shown alongside final process accounting. [Oracle receipts](../results/softwindow_1972_20261128/STAGE1.json)

| Oracle crib per message | English | Finnish |
| --- | --- | --- |
| 24 | Capped at 901.32 CPU s, 3/27 sites bound | 1,027/1,027 in 437.17 CPU s, 27/27 sites bound |
| 18 | Capped at 901.23 CPU s, 1/27 sites bound | Capped at 901.23 CPU s, 5/27 sites bound |

The pushed freeze `f092b235f` divided each detected window into spans of up to four cells. After an inconsistency, the solver tried to shorten the conflict set and removed the segment nearest an edge, breaking ties by parent-window length and index. All 84 exhaustive comparisons passed. All 12 contaminated toys recovered the clean-subset answer. The full supplied-key check replayed all 1,027 characters. [Freeze](../results/softwindow_1972_20261128/FREEZE.json) · [Toys](../results/softwindow_1972_20261128/TOYS.json) · [Known key](../results/softwindow_1972_20261128/KNOWN_KEY.json)

| Detected at 24 | Segments | False dropped | True dropped | False still active | Accounted CPU s |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 142 | 0 | 0 | 24 | 901.31 |
| Finnish | 155 | 3 | 1 | 26 | 901.05 |

Each false segment contains at least one pair with unequal planted letters. Both searches reached the full message horizon with zero replay classes. A Finnish core reduction took **63.70 CPU seconds**, exceeding the 60-second limit by 3.70 because the worker checked time between native SAT calls. The full-case CPU limit still terminated the search. The timing deviation is recorded with the original freeze and result. The remaining false segments still exclude the planted key, leaving the power of the clean detected segment subset open. [Pilot anatomy](../results/softwindow_1972_20261128/K24.json)

The run started at 00:13:39 UTC and reached its pilot decision after 2,943.4 awake seconds. It used synthetic inputs and two single-threaded workers. The local files kept for the follow-up total 149.9 KiB and contain the Finnish packets, the verified key, the practice answer and the frozen runtime. [Retention](../results/softwindow_1972_20261128/RETAINED.json) · [Reproduction](../results/softwindow_1972_20261128/REPRODUCE.md)

NEXT: Test the Finnish 24-opening pilot using only the detector's verified four-cell segments.
