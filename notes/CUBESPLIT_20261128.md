# Cube splits for the Separator16 space move

**None of the 16 true K24 cubes read either practice deck in 120 CPU seconds.**
The split lists ranged from 16 to 209,745 cubes. All 96 searches finished
without a key. Of the 80 wrong cubes, 48 exhausted, including 44 at the root,
and 32 capped. Stage 2 was gated out. The unsupplied practice record remains
K36 with jc1966-v2. [Pilot](../results/cubesplit_1984_20261128/STAGE1.json)

Each deck cell gives cube count · true-cube nodes · wrong median CPU seconds ·
projected full CPU hours · root in-cards (+newly forced). Every true cube
capped at 120 CPU seconds. The projection multiplies the count by the mean
of five wrong trials, charging 120 for each cap. The true B8 runs alone took
more CPU time than either wrong-based B8 projection.

| Split | English EN1 | Finnish FI1 |
| --- | --- | --- |
| A1 | 68 · 6,627 · 120.000 · 2.2667 · 1 (+1) | 45 · 2,412 · 12.833 · 0.6111 · 6 (+6) |
| A2 | 3,973 · 5,647 · 120.000 · 132.43 · 1 (+1) | 1,485 · 2,866 · 0.050 · 0.021774 · 7 (+7) |
| A3 | 209,745 · 5,053 · 120.000 · 6,991.5 · 1 (+1) | 57,299 · 3,080 · 0.015 · 0.36096 · 8 (+8) |
| B4 | 16 · 3,225 · 0.023 · 0.10676 · 2 (+2) | 16 · 1,708 · 0.016 · 7.2769e-05 · 5 (+3) |
| B8 | 256 · 2,069 · 0.014 · 0.0010098 · 2 (+1) | 256 · 2,089 · 0.016 · 0.0011688 · 7 (+4) |
| B12 | 4,096 · 2,440 · 0.014 · 0.016575 · 3 (+1) | 4,096 · 2,054 · 0.016 · 0.018596 · 7 (+3) |
| C | 73 · 2,311 · 120.000 · 2.4333 · 0 (+0) | 66 · 1,640 · 120.000 · 2.2 · 5 (+5) |
| C + A1 | 4,696 · 2,228 · 120.000 · 156.53 · 1 (+1) | 2,612 · 2,002 · 0.158 · 0.12725 · 6 (+6) |

A1–A3 bind the most frequent unresolved reader components after exact
pure-advance glyph returns tie reader offsets in the space-zero gauge.
B4–B12 bind the in/out status of sites ranked by expected endpoint touches
in one-space crib comparisons. C binds the space glyph's landing site after
the shared advance. Its true landing was the unchanged site 82 in both decks.
The crib rules out 10 English and 17 Finnish landings. C + A1 uses both facts.
[Freeze and cube list pins](../results/cubesplit_1984_20261128/FREEZE.json)

Finnish A3 forced eight in-cards and three arrows at the root. English B12
had the most in-cards, three total with two supplied, while B4 inferred two
from four out-cards. All 20 wrong B8 and B12 cubes exhausted in one node.
Glyph paths accounted for 93–98% of true-cube CPU time.
[Sealed outputs](../results/cubesplit_1984_20261128/PILOT_SEAL.json)

Intake matched all three 1982 witness-stream hashes and the solver binary
hash. The archived Finnish read recovered 1,027 characters and replayed all
nine messages in 1.965 CPU seconds and 89 nodes. On 12 toys, 946 cube searches
partitioned the 466 oracle keys across the toy cohort, with each key
in one cube per split.
The pilot ended at 04:47:59 UTC, 3,587.803 awake seconds after the 03:48:11
start, with 5,886.229 total native pilot CPU seconds and two workers.
All experiments used synthetic practice data.
[Replay](../results/cubesplit_1984_20261128/STAGE0.json) ·
[Toy checks](../results/cubesplit_1984_20261128/TOYS.json)

Local replay files total 8.6 MiB. They include the native
binary, frozen packets, cube lists and archived Finnish witness.
[Retention receipt](../results/cubesplit_1984_20261128/RETAINED.json)
