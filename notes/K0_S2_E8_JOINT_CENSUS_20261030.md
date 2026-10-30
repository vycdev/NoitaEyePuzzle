# K0 joint S2 and early-return census — step 393, October 30, 2026

**Synthetic only; no readable Eye text appeared or was sought.** In 64 fresh balanced K0 groups, **0/64** originals had both S2 in [55, 80] and E8 ≤ .227; their own block nulls also had **0/64**. Each language contributed 0/32 for each arm. The stratified percentile bootstrap interval is [0, 0] for each joint rate and their difference, but it cannot provide a nonzero upper bound for an unobserved event. The conservative equal-language upper bound is **0.10888**, obtained by averaging the two language-specific one-sided 97.5% exact binomial upper bounds (Bonferroni simultaneous 95% coverage). This is not an impossibility certificate or a universal K0 exclusion.

The unchanged step370 A+BE3 source uses the nine pinned English/Finnish books, original source edits, TC8 actions, K0 reader, per-body reset, and previous-face guard. The canonical 172/370 eligible pair has a nonzero shared prefix followed by a divergence; S2 counts equal outputs at lags 1–32 after that divergence, and E8 divides lags 1–8 by S2. E8 is undefined if S2 is zero. This is a conditional census under the frozen source and key priors, not a classifier, a new source law, a TC5/TC6 replication, or an Eye-key fit.

## Joint results

The four columns are joint low E8/band, low E8/outside band, high E8/band, and high E8/outside band. No E8 values were undefined, so no missing values affect the denominators or joint bounds. Conditional rates are intersection divided by the band or low-E8 count respectively.

| Groups | n | joint | low only | band only | neither | S2 band | low E8 | joint given band | joint given low |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Originals, equal-language pooled | 64 | 0 | 2 | 19 | 43 | 19 | 2 | 0/19 | 0/2 |
| Original EN | 32 | 0 | 1 | 10 | 21 | 10 | 1 | 0/10 | 0/1 |
| Original FI | 32 | 0 | 1 | 9 | 22 | 9 | 1 | 0/9 | 0/1 |
| Own nulls, equal-language pooled | 64 | 0 | 14 | 11 | 39 | 11 | 14 | 0/11 | 0/14 |
| Null EN | 32 | 0 | 7 | 7 | 18 | 7 | 7 | 0/7 | 0/7 |
| Null FI | 32 | 0 | 7 | 4 | 21 | 4 | 7 | 0/4 | 0/7 |

Empirical quantiles are minimum, 2.5%, 25%, median, 75%, 97.5%, maximum, using linear interpolation. The complete pooled and per-language quantiles, rates, and all intervals are in `MAIN.json`.

| Pooled arm | S2 median [2.5%, 97.5%] | E8 median [2.5%, 97.5%] |
|---|---|---|
| Original | 90 [41.875, 136.55] | .42233 [.21285, .69697] |
| Own null | 37.5 [11.3, 68.125] | .35921 [.05406, .73182] |

The 2,000 paired whole-group, language-stratified percentile bootstrap intervals are: original S2 median [78, 97.5], null [31, 43], and difference [41, 59]; original E8 median [.39080, .47015], null [.29730, .43651], and difference [.00688, .12709]. The band rates have intervals [.1875, .40625] and [.078125, .265625], with difference [-.046875, .28125]; low-E8 rates have intervals [0, .078125] and [.125, .328125], with difference [-.296875, -.078125]. Per-language intervals and resampling indices are in the receipts and ignored reconstruction products. No pairs or windows are treated as independent, and no family p-value is claimed.

## Pilot and validation

A balanced eight-group pilot was excluded from main. All 8 original-minus-own-null S2 signs were positive, median difference +44.5; the empirical plug-in projection for the one-sided .05 sign test at n=64 was 1.0. This assesses the original/null S2 contrast only, not power to detect a rare joint event. Pilot generation and analysis took 7.01 seconds; the conservative doubled forecast, including full regeneration and 1,200 seconds for delivery, was 1,386.17 seconds against 10,702.42 seconds remaining. Both pilot gates passed.

The pipeline and its generated scientific report were rebuilt byte-for-byte in an empty directory before freezing. Serialized fixtures cover S2 54/55/80/81, E8 .227/above/undefined, all four quadrants, and rejection of missing, duplicate and altered-count records. A supplied-state physical pair had exactly one return in lags 1–32, at lag 9; a second supplied-state pair had none in that range. These are selected instruments, not source-law draws. A declared n=64 artificial Bernoulli(.10) instrument produced 2/64, bootstrap [0, .078125]; the all-zero population produced 0/64, [0, 0]. Neither estimates natural-event power.

Every original was independently decoded and physically re-encrypted using face-to-site state, including action-tape reconstruction and guard totals: 8,216 pilot and 65,728 main characters. Both independent per-pair implementations agreed on every lag count; source lengths and opening trees, no-double property, and null histograms, fixed opening/fork positions and protected kernels all passed. The 72 pilot/main trial IDs, source hashes, base-key hashes, core hashes and final-key hashes were distinct. All 64 original keys were independently replayed and every null invariant rechecked during full regeneration; pilot/main packets, scores, summaries, bootstrap draws, bounds and generated prose were byte-identical. The detector and source factory are shared with the original implementation, so physical replay and recount are not independent implementations of those components. The null uses 2,048 feasibility-conditioned relabelling proposals plus residual shuffles; neither uniformity nor mixing is certified.

Started 00:43:10 UTC, conservatively charging elapsed time as awake under the owner's nonsleeping-Mac condition, with a 10,800-second cap and one computational worker and numerical/Node pools of one. All inputs and code dependencies are named and hashed in `INPUT_CLOSURE.json`, `BOOK_PINS.json` and `FREEZE.json`; group IDs and all decisions are fixed in `PROTOCOL.json`. Only synthetic data were generated; no Eye input, private fixture, historical answer, game, login, install, external research post, system setting, or other process was accessed. The 98%-plus-equivalence recovery gate remains unchanged and untested. Exact reconstruction and generated bulk hashes are in the results directory.
