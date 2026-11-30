# Space-first shared-move opening consistency · Step 2118

**All four archived cases capped at 300 CPU seconds.** Neither Separator16
plant yielded a complete witness, and neither matched shuffle was exhausted.
The solver refuted **902 of 1,243** fixed placements reached. The cost miss
closed Stage 2 with zero draws and Stage 3 with zero Eye reads. No newly
recovered readable text appeared. [Cost pilot](../results/sharedspace_2118_20261130/STAGE1.json)

## What passed

The frozen solver agrees with physical brute force and sc2112-v1 on all
**12 toys**, including **99/99** whole-sheet or prefix verdicts and 355,344
brute-force bank, move and pattern combinations. All **10/10** archived true
placements and supplied paths admit the planted shared state. The supplied-key
Separator16 sheet independently re-encrypts **1,027/1,027 cells** across nine
bodies with zero doubles. [Correctness](../results/sharedspace_2118_20261130/STAGE0.json)

Before solving, the exact count was **1,249,773,621,287,988,796,621,706,125,974,336**
placements on each of the 20 opened sheets. They share a 161-node tree over
nine 30-clock openings. The count imposes one space flag per shared node, at
most one space among distinct children of a fork, words of 1–12 letters and
at least three spaces per body. Glyph constraints can reject entire branches
of that count during search. The depth-first order uses fixed word-length
weights. [Placement counts](../results/sharedspace_2118_20261130/PLACEMENTS.json) · [Freeze](../results/sharedspace_2118_20261130/FREEZE.json)

## Cost at the frozen settings

The model uses one 83-card reset deck, unit advance, 27 separated reader
sites and one legal space permutation moving 8–16 cards. The outer Boolean
solver rejects space prefixes that contradict the word rules or necessary
glyph relations. Only after a full placement survives does the inner solver
build the transport. It shares inverse card positions across clean runs and
requires an independent physical replay for every witness. The first sweep
allows one CPU second per placement. Deferred placements remain eligible
for longer slices if the sweep finishes.

| Archived case | Outcome | Metered CPU s | Reached | Refuted | Unresolved | Median CPU s per attempt |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P01 | Capped | 300.012 | 311 | 196 | 115 | 1.006 |
| P01 shuffle | Capped | 300.008 | 296 | 79 | 217 | 1.018 |
| P02 | Capped | 300.008 | 317 | 312 | 5 | 0.945 |
| P02 shuffle | Capped | 300.016 | 319 | 315 | 4 | 0.938 |

| CPU seconds per case | 1 | 5 | 15 | 30 | 60 | 120 | 180 | 300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Placements reached across all four | 4 | 22 | 62 | 123 | 244 | 489 | 735 | 1,243 |
| Placements refuted across all four | 0 | 12 | 34 | 64 | 149 | 313 | 469 | 902 |

The search also contradicted **872 Boolean prefixes**. The outer walk used
**1.898 CPU seconds** in total and fixed-placement attempts used **1,197.140**.
Every case remained in the first sweep. The large placement count and the
cost of the surviving inner calls prevented exhaustion even on P02 and its
shuffle, where almost every attempted placement was refuted. The last native
poll and teardown account for the small overshoot of the 300-second decision
cap. A cap leaves consistency unresolved under this model.
[Per-case curves and timings](../results/sharedspace_2118_20261130/STAGE1.json)

The run started at **05:28:30 UTC** and reached research closeout after
**1,661.003 awake seconds**. The committed sources include the placement
enumerator. Ignored storage retains the frozen build, four per-placement
timing files and a progress checkpoint, totaling **385,423 bytes**.
[Closeout](../results/sharedspace_2118_20261130/CLOSEOUT.json) · [Reproduction](../results/sharedspace_2118_20261130/REPRODUCE.md)
