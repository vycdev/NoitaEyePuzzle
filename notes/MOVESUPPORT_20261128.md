# Can known support recover the Separator16 space move?

**Yes with the K24 equality pattern.** With only the 16 touched positions
supplied, both synthetic practice decks recovered all 16 arrows, read all
1,027 characters after one renaming and re-encrypted all nine messages.
Spaces alone reached the CPU cap on both decks. The crib-only support score
missed a full top-24 capture on all six plants, so the joint handoff stopped.
[Gate and timings](../results/movesupport_1981_20261128/STAGE1.json) ·
[Arrow replay](../results/movesupport_1981_20261128/ARROW_REPLAY.json)

| K24 deck and support | Pattern crib | Spaces-only crib |
| --- | --- | --- |
| EN1 true | 1,027/1,027 · 0.062555 CPU s · 1 node | Capped keyless · 1,200.001056 CPU s · 47,926 nodes |
| FI1 true | 1,027/1,027 · 0.072690 CPU s · 1 node | Capped keyless · 1,200.000665 CPU s · 46,944 nodes |
| EN1 four positions replaced | Exhausted keyless · 0.011217 CPU s | Exhausted keyless · 0.095049 CPU s |
| EN1 W4 with random support | Exhausted keyless · 0.004142 CPU s | Exhausted keyless · 0.038771 CPU s |

The supplied-move intake matched both archived EN1 witness hashes at
K24 spaces-only and K12 pattern. su1981-v1 extends sf1965-v1 through
step 1971's exact arrow propagation. The 67 outside positions stay fixed,
the 16 inside positions form a derangement, and all readers and reset cards
start free. The search narrows arrows using equal glyphs across one known
space and exact glyph paths through the full ciphertext. On 12 six-card
decks it matched both exhaustive oracle sets and physically replayed
all selected keys. Both K24 pattern cases fixed all 16 arrows at the root.
Their reset decks and used readers matched the plants. Five unused Finnish
reader positions differed. [Intake](../results/movesupport_1981_20261128/STAGE0.json) ·
[Toys](../results/movesupport_1981_20261128/TOYS.json) ·
[Freeze](../results/movesupport_1981_20261128/FREEZE.json)

## Inferred support

ss1981-v1 ranks cards relative to the space reader. It obtains exact
reader offsets from glyph returns within ordinary motion, then scores
glyph matches and mismatches across a single space. The score combines
pairwise likelihood ratios under a uniform support prior. Forced hits
rank first, excluded positions rank last and coordinate order breaks
ties. The ranker receives the ciphertext and K24 pattern only.
The seeds and top-24 rule were pushed before drawing four fresh plants.
The shuffles preserve the opening tree, glyph counts and adjacent-equality
counts. Each has an independent planted support before shuffling. W4 uses
an independent uniform 16-position reference for the main comparison.
[Rank freeze](../results/movesupport_1981_20261128/STAGE2_FREEZE.json) ·
[Finite score checks](../results/movesupport_1981_20261128/STAGE2_TOYS.json)

| Deck | Plant top 16 / 24 | Plant worst true rank | Shuffle top 16 / 24 | W4 top 16 / 24 |
| --- | ---: | ---: | ---: | ---: |
| Development EN1 | 2 / 4 | 75 | 4 / 6 | 3 / 5 |
| Development FI1 | 9 / 9 | 59 | 3 / 3 | 5 / 6 |
| Fresh EN1 | 1 / 3 | 76 | 4 / 6 | 3 / 4 |
| Fresh EN2 | 3 / 7 | 83 | 1 / 4 | 4 / 6 |
| Fresh FI1 | 4 / 7 | 80 | 3 / 3 | 5 / 5 |
| Fresh FI2 | 6 / 9 | 79 | 3 / 5 | 4 / 6 |

The plants' median top-16 hit count was 3.5, versus 3 for the shuffles
and 4 for W4. Five shuffles and all six W4 controls were inconsistent
under the ranker's constraints and have tied scores. Development FI1
yielded five forced positions, the strongest result. The gate required
four full captures among six plants and a median lift of four hits over
each control. It stopped K24 joint search, K18 and fresh-deck reads.
[Ranks for every support card](../results/movesupport_1981_20261128/STAGE2.json) ·
[Handoff decision](../results/movesupport_1981_20261128/STAGE3.json)

The run began at 02:22:15 UTC and completed rank grading after 30.45
awake minutes. All trials used synthetic practice decks. The retained
binary, witness streams and frozen scores support local replay.
[Retention](../results/movesupport_1981_20261128/RETAINED.json) ·
[Reproduction](../results/movesupport_1981_20261128/REPRODUCE.md)
