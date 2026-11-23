# Core-guided five-card moves · November 23, 2026 UTC

Step 1647 tests the key search on the same opened practice packets as steps 1635 and 1641. The deck has 29 cards and 27 fixed floor readers. Each body resets independently to the same unknown deck. Each letter emits at its reader, advances the deck by one site, then applies its move row. All 1,027 letters were supplied to the full-text search, with the reset names and all move rows hidden. Step 1641 recovered FI0 in 135.743 seconds, capped on EN0, EN1 and FI1 at 900 seconds each, and rejected all four matched suffix shuffles. [960-letter baseline](WIDTHFIVE960_20261122.md) · [Full-text baseline](FULLWIDTHFIVE_20261122.md)

## Search and exactness

The worker builds the stock width-five formula once. Each letter starts with a cap of three displaced sites. A guarded sequential count supplies the tighter cap where the stock row domains leave it relevant. After the solver proves the current caps incompatible, the worker raises the cap one site for each letter named in the failed assumptions. The core shows that at least one of those current restrictions must change. It does not establish which individual row needs to widen. The same solver keeps its learned clauses through every change. A key at any cap vector must replay under the width-five law. A rejection requires an explicit solve with all rows at width five and no cap assumptions. If a proof returns an empty assumption core earlier, the worker removes the remaining caps and checks that unconditional result. [Worker](../scripts/we1647_worker.py) · [Pilot settings](../results/widthescalate29_1647_20261123/PREPILOT.json)

Eight tiny puzzles matched literal physical enumeration across all 198 row-cap vectors and 47,910 candidate keys. Six had legal keys and two had none. The stock and escalated full-width projected sets agreed, including a 67-key tie, the five-cycle, the separate three-cycle plus swap, and simultaneous widening with two unknown rows. A six-site example and a tiny shuffle both reached the explicit full-width rejection. [Parity receipt](../results/widthescalate29_1647_20261123/PARITY.json)

The controller rebuilt all eight full-text worker packets from the step 1635 pins and matched the exact step 1641 worker input hashes. The original practice keys supplied the following census only. The search worker received neither the keys nor the census. The first dependency check reused step 1641's import-based discovery, which now picked up the separately amended step 1635 grader. The controller then checked the recorded step 1641 dependency list and the amended grader pin separately, and resumed from the passed parity receipt before dispatching FI0. [Input and census receipt](../results/widthescalate29_1647_20261123/STAGE1.json) · [Controller correction](../results/widthescalate29_1647_20261123/CONTROLLER_CORRECTION.json)

| Practice root | Rows moving four sites | Rows moving five sites | Rows moving at most three sites |
| --- | ---: | ---: | ---: |
| FI0 | 2 | 25 | 0 |
| EN0 | 1 | 26 | 0 |
| EN1 | 0 | 27 | 0 |
| FI1 | 2 | 25 | 0 |

## Finnish pilot

FI0 found a legal alternative key in 185.601 measured-awake seconds, 1.37 times its 135.743-second stock control and within the 271.486-second pilot budget. An independent physical replay encrypted and decrypted all nine bodies exactly with the 1,027 supplied Finnish letters. The solver stopped with eight rows at cap three, one at cap four and eighteen at cap five after nine cores. Seventeen five-site rows in the recovered key affected later emissions. The matched shuffle fell in 46.935 seconds after an unconditional contradiction and a separate assumption-free width-five confirmation. The remaining three pairs used the same solver settings with an inclusive budget of 900 seconds per packet. [Pilot certificate check](../results/widthescalate29_1647_20261123/FI0_OUTCOME.json) · [Pilot shuffle](../results/widthescalate29_1647_20261123/RUN_FI0-shuffle.json) · [Panel freeze](../results/widthescalate29_1647_20261123/FREEZE.json)

## Full-text panel

| Practice root | Plant result and awake seconds | Matched shuffle and awake seconds | Plant core rounds | Final plant caps 3 / 4 / 5 |
| --- | --- | --- | ---: | --- |
| FI0 | Replayed 9/9 · 185.601 | Ruled out at width five · 46.935 | 9 | 8 / 1 / 18 |
| EN0 | Time cap · 900.172 | Ruled out at width five · 48.731 | 3 | 7 / 7 / 13 |
| EN1 | Time cap · 900.116 | Ruled out at width five · 48.144 | 4 | 5 / 5 / 17 |
| FI1 | Time cap · 900.289 | Ruled out at width five · 45.682 | 3 | 11 / 5 / 11 |

The three capped plants returned no legal keys. All four shuffles finished with an explicit unassumed width-five contradiction. Capped timings include child teardown and reaping after the 900-second search deadline. FI0 replayed readable Finnish practice text using the supplied full source. The recovered key used eight two-site rows, two four-site rows and seventeen five-site rows, compared with twenty-five five-site rows in the original. No withheld passage was recovered. The panel added zero certified roots, so the 960-letter run stayed closed with 7,468 seconds still available. The capped searches remain unresolved, and this opened study earns zero owner-gate credit. [Panel](../results/widthescalate29_1647_20261123/STAGE3.json) · [960-letter stop](../results/widthescalate29_1647_20261123/STAGE4.json)

| Date | Step | Solver | Deck and move width | Known letters | Roots read | Inclusive awake budget |
| --- | ---: | --- | --- | ---: | ---: | --- |
| 2026-11-23 UTC | 1647 | Stock 1641 with per-row cap selectors | 29 cards, width five | 1,027/1,027 | 1/4 | 271.486 s FI0, 900 s each other plant and shuffle |

## Closeout

The run started at 00:23:12 UTC with 127 GiB free and finished research and cleanup at 01:18:43 UTC, after 3,331.368 measured-awake seconds. Nine serial, reaped workers used 3,007.218 CPU seconds. Peak worker memory was 3.98 GiB. Free disk stayed above 6 GiB at every launch. The formula stayed in memory. Cleanup deleted all 27 task scratch files, totaling 229,706 bytes, and removed `generated/widthescalate1647/`. The tracked report, scripts and compact receipts carry the data needed to reproduce the comparison. The historical practice inputs stayed in their original locations. [Start](../results/widthescalate29_1647_20261123/START.json) · [Closeout](../results/widthescalate29_1647_20261123/CLOSEOUT.json) · [Reproduction](../results/widthescalate29_1647_20261123/REPRODUCE.md)

An initial filename-only listing exceeded the results allowlist. Subsequent content reads used named practice receipts and inputs. The study used synthetic practice only and left the Eye inputs and private fixtures closed.

NEXT: Extend step 1592's ordered move endpoints to width five and test the capped full-text English practice roots.
