# Space clocks first · Step 2071

**The correct move ranked first on all eight practice sheets when 10% of the space clocks were replaced. Estimating those clocks from glyphs and the near deck failed on all eight sheets.** Gate O passed and Gate C failed. The repair-and-read pilot and fresh P15 each ran zero cases. The supplied-key control read all 1,027 characters and re-encrypted all nine bodies. The hidden-key stages produced no readable text.

| Date | Step | Solver and supplied inputs | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2071 | sc2071-v1, glyphs, space site and deck with 16 unmarked errors. Gate O also supplies perturbed space clocks. | 0 | O 8/8 at 10%. C 0/8. Pilot 0 tested, P15 0 tested. | O 73.613 CPU s across 64 calls with 120 CPU s each allowed. C 111.675 CPU s across 32 runs. One native worker. |

## Move ranking with supplied clocks

The ranker treated every claimed space as an update and counted how many emitted glyphs matched on the supplied deck. It searched permutations moving 8–16 cards and returned up to three ranked moves. Two exhaustive toy comparisons covered 5,760 permutations. Each corruption arm dropped and inserted the same rounded percentage of the sheet’s true spaces. The all-prefix arm reused the uncorrupted result. [Build and round trip](../results/spaceclock_2071_20261129/BUILD.json) · [Frozen tolerance plan](../results/spaceclock_2071_20261129/TOLERANCE_PLAN.json)

| Sheet | Move rank at 0%, 10%, 20%, 30% corruption | Move rank with first 1, 2, 4, 8, all spaces per body | Estimator missed / inserted / true |
| --- | --- | --- | --- |
| P-EN1 | 1, 1, 2, — | —, —, —, —, 1 | 142 / 68 / 202 |
| P-EN2 | 1, 1, 1, — | —, —, —, —, 1 | 159 / 78 / 201 |
| G-EN1 | 1, 1, —, — | —, —, —, —, 1 | 159 / 72 / 210 |
| G-EN2 | 1, 1, —, — | —, —, —, —, 1 | 150 / 70 / 199 |
| P-FI1 | 1, 1, —, — | —, —, —, —, 1 | 119 / 84 / 142 |
| P-FI2 | 1, 1, —, — | —, —, —, —, 1 | 114 / 73 / 156 |
| G-FI1 | 1, 1, —, — | —, —, —, —, 1 | 90 / 69 / 154 |
| G-FI2 | 1, 1, —, — | —, —, —, —, 1 | 80 / 61 / 150 |

A dash means the planted or replay-equivalent move was absent from the top three. At 20% corruption, five first-ranked moves matched more claims than the planted move. At 30%, all eight did. These comparisons show how corrupted update times can favor a different move under the chosen score. [Gate O receipt](../results/spaceclock_2071_20261129/STAGE0.json)

## Estimating the clocks

The estimator used a word-length prior derived from the frozen English and Finnish language tables, a separated reader-bank estimate, shared opening paths, and a beam that tracked the deck after each suspected space. It alternated clock estimates with move proposals. The near deck missed **71.64%** of true spaces and inserted false spaces equal to **40.66%** of the true count. The same two rates were **82.39% / 52.83%** on shuffled glyphs, **88.90% / 54.24%** on fully wrong decks and **88.76% / 50.42%** for the word-length prior alone. Gate C required both rates within the demonstrated 10% tolerance on five sheets. [Frozen estimator plan](../results/spaceclock_2071_20261129/ESTIMATOR_PLAN.json) · [Output seal](../results/spaceclock_2071_20261129/ESTIMATOR_SEAL.json) · [Per-body and clock-range errors](../results/spaceclock_2071_20261129/STAGE1.json)

The misses began early, with 151/262 spaces missed in the first 20 clocks and 369/421 missed from clock 80 onward. The estimator’s proposed moves differed from the planted moves in 17–28 entries. On two separate design sheets it missed 275/360 spaces with the move hidden, versus 6/360 with the true move supplied. The tractable part was estimating the clocks once the deck’s post-space motion was known. [Design comparison](../results/spaceclock_2071_20261129/ESTIMATOR_DESIGN.json)

The run started at 06:28:45 UTC and Gate C finished after 723.618 awake seconds. The builds, traces and sealed clock outputs are retained for replay. P15 generated no fresh sheets. The run used synthetic puzzle messages only. [Retention](../results/spaceclock_2071_20261129/RETAINED.json) · [Reproduction](../results/spaceclock_2071_20261129/REPRODUCE.md)

NEXT: On fresh practice sheets with sixteen wrong cards, test whether supplying the moved slots lets a shared-opening beam recover space clocks within the 10% tolerance while the permutation stays hidden.
