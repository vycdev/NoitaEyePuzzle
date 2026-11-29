# Restarting Separator deck repair · Step 2076

**Restart repair read four of eight synthetic pilot sheets with the move and size withheld.** Step 2070 read two and step 2065 read five. The pilot required six reads, so P20 and its controls stayed closed. [Pilot grade](../results/restartrepair_2076_20261129/STAGE2.json)

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2076 | rr2076-v1 | Separator, 83 cards, unit advance, nine resets, supplied space site | 0 | 4/8 pilot reads, P20 closed | 600 CPU s per diagnostic arm, 1,500 per pilot sheet, two workers, 14,400 measured awake s |

## Exact-move diagnostic

The retained sr2070 scout, co2012-v1, br2061-v1 and em2064-v1 builds matched their historical hashes. The known-key native decoder and independent physical and coordinate re-encryption agreed on all 1,027 characters across nine synthetic bodies. Disk free at launch was above the 6 GiB floor. [Build and round-trip checks](../results/restartrepair_2076_20261129/STAGE0.json)

The four step 2070 misses below had the exact move. Both starts used frozen br2061 arm K with its top-24 candidate menu and 600 CPU seconds available per run. Each repair restored all 83 cards and reached S=0. Both starts read 3/4, so the loop used the original eight-wrong deck. Archived EN1 produced a legal replay at 956/1,027 characters, below the 1,007-character floor. The four archived FI1 differences were certified by exact re-encryption. [Diagnostic grades](../results/restartrepair_2076_20261129/STAGE1.json)

| Sheet | Drifted start wrong → final wrong / S | Supplied start wrong → final wrong / S | Correct out of 1,027, both | Read, both | Drifted / supplied CPU s |
| --- | --- | --- | ---: | --- | ---: |
| Archived EN1 | 16 → 0 / 0 | 8 → 0 / 0 | 956 | No | 15.762 / 15.512 |
| Archived EN2 | 23 → 0 / 0 | 8 → 0 / 0 | 1,027 | Yes | 16.037 / 15.540 |
| Archived FI1 | 9 → 0 / 0 | 8 → 0 / 0 | 1,023 | Yes | 15.603 / 15.515 |
| Fresh EN1 | 11 → 0 / 0 | 8 → 0 / 0 | 1,027 | Yes | 15.992 / 15.842 |
| Total | | | | 3/4 each | 63.395 / 62.409 |

## Move-withheld pilot

The frozen loop chose the lowest exact S on the supplied deck among up to three seeds from the unchanged tolerant scout, with scout order breaking ties. Each br2061 repair restarted from that deck. The pinned supplied-site co2012 short ladder re-scouted the repaired deck for up to 300 CPU seconds, and the loop took its lowest-S move. When less than 600 CPU seconds remained, repair used the available balance. The loop kept the earliest lowest-S state and stopped on an independent S=0 replay, a repeated move, refusal, or the cap. [Frozen protocol](../results/restartrepair_2076_20261129/FREEZE.json)

| Pilot sheet | Selected seed distance | Repair rounds | Wrong cards after each repair | Final S / wrong cards | Read, correct chars | CPU s |
| --- | ---: | ---: | --- | --- | --- | ---: |
| Archived EN1 | 1 | 2 | 21, 21 | 211 / 21 | No | 1,480.321 |
| Archived EN2 | 1 | 2 | 19, 16 | 191 / 16 | No | 1,480.402 |
| Archived FI1 | 2 | 2 | 3, 0 | 0 / 0 | Yes, 1,023 | 1,329.214 |
| Archived FI2 | 2 | 2 | 5, 0 | 0 / 0 | Yes, 1,027 | 1,425.349 |
| Fresh EN1 | 1 | 2 | 15, 0 | 0 / 0 | Yes, 1,027 | 1,328.707 |
| Fresh EN2 | 2 | 2 | 36, 41 | 277 / 36 | No | 1,480.074 |
| Fresh FI1 | 1 | 1 | 14 | 133 / 14 | No | 1,300.091 |
| Fresh FI2 | 1 | 1 | 0 | 0 / 0 | Yes, 1,027 | 1,133.408 |

Move distance counts transpositions. The pilot used **10,957.567 CPU seconds** versus 2,056.059 in step 2065 and 10,322.037 in step 2070. Three texts were exact. Archived FI1's four remaining differences were certified by nine exact re-encryptions. The evaluator opened the answers after sealing all eight outputs. [Output seal](../results/restartrepair_2076_20261129/STAGE2_SEAL.json)

**Re-scouting was the wall.** All eight initial selections were one or two edits away. The first repair increased deck errors on five sheets, including all four misses. All eight re-scouts returned candidates. Two misses had no exact move in the menu. Fresh EN2 and FI1 each had the exact move available, and scoring on the repaired deck chose a different move. Three reads followed a second restart under the exact move. Fresh FI2's first repair already had the exact deck, and re-scouting completed the pair. [Candidate audit](../results/restartrepair_2076_20261129/WALL.json)

P20 generated zero new sheets and ran zero controls. The report-only e=16 trial stayed closed. The task used only synthetic inputs. The run started at 08:09:41 UTC. The closeout checkpoint was at 7,283.4 measured awake seconds. The frozen code, verified builds and models, sheets, final decks and moves, and native logs were kept. Step-owned ignored storage retained 6.7 MiB. [Gate closure](../results/restartrepair_2076_20261129/P20_CLOSED.json) · [Retention](../results/restartrepair_2076_20261129/RETAINED.json)
