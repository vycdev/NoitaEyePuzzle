# Can glyph repeats mark Separator16 spaces?

**Neither tested score marked spaces well enough to open the Eye Messages.**
The short-repeat score averaged 0.494 AUC and the same-clock overlap score
averaged 0.490, against a frozen threshold of 0.70. The real glyphs stayed
unopened and no readable text appeared. [Frozen shortlist](../results/spacetrace_2015_20261128/SHORTLIST.md) · [Eye gate](../results/spacetrace_2015_20261128/STAGE3.json)

| Score | Separator16 | W4 | Count-preserving shuffle | Advance only |
| --- | ---: | ---: | ---: | ---: |
| Short repeat bridges | 0.4941 | 0.5037 | 0.4976 | 0.5062 |
| Same-clock overlap drop | 0.4897 | 0.5166 | 0.4982 | 0.5399 |

Each entry is the mean AUC across eight fresh sheets, four per language.
Each arm had **0/8** sheets at or above 0.70. The gate required a plant
mean of at least 0.70 and at least four plants to reach it. Each control
needed a mean from 0.45 to 0.55 and at most one sheet at 0.70. All three
controls met those limits for both scores. The strongest individual plant
scored 0.5062 for short repeats and 0.5114 for overlap. The overlap score
showed a larger mean with the space move removed. The Finnish advance-only
mean was 0.5524. The frozen gate uses the combined eight-sheet mean of
0.5399. The results describe these scores under the tested source and key draws. [Short-repeat pilot](../results/spacetrace_2015_20261128/STAGE2_short_bridges.json) · [Overlap pilot](../results/spacetrace_2015_20261128/STAGE2_overlap_drop.json)

Short repeat bridges compare gap-2 and gap-3 glyph matches that bracket a
cell with equal-gap matches on its flanks. A sparse move can weaken the
excess gap-2 matches and create gap-3 matches. Same-clock overlap drop
compares a body's agreement with peers before and after a cell. In the
aligned-deck toy, a move on just one side breaks an otherwise equal
next read at every moved position. The third idea, **glyph phase
fragments**, would count the phase changes forced by a glyph's observed
clocks. It stayed on the shortlist.

Each tested score passed four separate known-key sheets. A replay that
tracks each physical glyph recovered every space time and all 16 moved
positions at each space, then re-encrypted every body exactly. The
short-repeat toy matched 77 enumerated separated banks at all 11 gaps and
showed the predicted loss and gain of a repeat. The overlap toy broke
three of 11 uniform probes with one move and kept its match with zero
or two moves. Every physical pilot control also replayed. The shuffles
kept the per-message counts, zero doubles, and the protected opening and
copy cells. The 246 repaired copy pairs shape the practice draws. The
scores use glyph equality and the opening layout. [Short-repeat checks](../results/spacetrace_2015_20261128/STAGE1_short_bridges.json) · [Overlap checks](../results/spacetrace_2015_20261128/STAGE1_overlap_drop.json)

The run began at 14:39:24 UTC. Commit `35becea6f` put the rules and seeds
on origin before any sheets were drawn. The four practice commands used
13.27 process CPU seconds, and the Eye gate closed after 417.0 measured
awake seconds. The shortlist, receipts, and four local practice packets
were kept. The packets total 3,936,226 bytes. No Eye candidate file was
created. [Reproduction and retention](../results/spacetrace_2015_20261128/REPRODUCE.md)
