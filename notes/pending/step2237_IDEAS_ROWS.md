# Step 2237 pending rows for the IDEAS ledger (lane 2 · gather, reading only)

Eight untested ideas from `notes/gather/GATHER_2237.md`. Every one is a proposal about how to
separate generative mechanisms from the two recorded facts; none was run. Each carries what it predicts
about the published glyphs and a rough cost, per the gathering rules. The step also recorded 32 sources
and 30 information items, which are not ideas and are not counted here.

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| 2026-12-02 / Tier1 / I2237-1 | Gap census scoped to model comparison: count equal-label pairs at lags 1–20 outside the recorded copy cells and compare the numbers with zero (block draw), 1/82 per position (maxentropic no-adjacency-only chain) and 1/83 (independent draws). | The models predict 0 versus about 12 per lag, so the informative split is block versus not; fact 83 already showed this statistic cannot classify move width (25/25, 30/24, 21/28 of 40), so this row may only report a descriptive model comparison and must not be sold as a width test. | 45–60 min plus a shuffled-gap null; lower value than it first appears because of the fact-83 power result |
| 2026-12-02 / Tier1 / I2237-2 | Prefix occupancy curve: for m = 8, 16, 24, 41, 64, 83 count distinct labels in the first m cells of each body and pool; compare with the occupancy law `83(1−(82/83)^m)` (20.951, 32.505 and 52.651 at m = 24, 41, 83) and with the identity curve of a block draw. | A pooled deficit of several labels at m = 83 favours sampling with replacement; exactly 83 distinct at m = 83 favours a block. | 40–60 min, no solver |
| 2026-12-02 / Tier1 / I2237-3 | Residue-class flatness: if the population were renewed every 83 cells, the 83 residue histograms would each be near-flat with about 12 members; check all 83 residue classes. | A block generator predicts uniform residues; a Markov reader predicts the same marginal, so a pass is uninformative and only a clean refutation counts. | 30–45 min |
| 2026-12-02 / Tier1 / I2237-4 | Pair-uniqueness certificate from the recorded windows alone: list the repeated ordered pairs each window of length at least 2 forces, and compare with the uniqueness that a de Bruijn order-2 fragment requires. | If the windows are genuine, a pair-unique object is refuted with no new data; the list also supplies the mask that I2237-1 and I2237-7 must use. | 20–30 min, bookkeeping |
| 2026-12-02 / Tier1 / I2237-5 | Conditional-entropy ceiling: estimate the entropy of the next glyph given the previous one over the nine bodies with a bias-corrected estimator and compare with `log2 82 = 6.3576`. | A maximum-entropy no-double source sits at 6.3576; any residual structure sits below it. A ceiling, not a fit. | 60–90 min including a synthetic bias check |
| 2026-12-02 / Tier1 / I2237-6 | Coupon-completion timing: find where the last of the 83 labels first appears in each body; compare with `83·H_83 = 415.17` and with 83. | Bodies are 98–136 glyphs, shorter than 415 and longer than 83, so frequent completions refute sampling with replacement and non-completion in the first 83 refutes a single block. | 30 min |
| 2026-12-02 / Tier1 / I2237-7 | Bigram occupancy: count distinct ordered pairs and compare with 945.5 expected from 1,018 draws over 6,806 equal pairs, and with 1,018 distinct for a pair-unique fragment. | The gap between 945.5 and 1,018 is large at this size, but copies inflate repeated pairs, so the count must exclude the copy cells. | 45 min |
| 2026-12-02 / Tier1 / I2237-8 | Sensitivity of I2237-1 to the copy hypothesis: rerun the gap census under the 18-window mask, the 12 merged windows and no mask at all. | If the verdict flips between masks, the test is about the copy hypothesis rather than about the generator. | 45–60 min |

Summary for the ledger (two sentences):

Reading only. Twenty-eight public sources on sampling without replacement, occupancy, constrained-channel
capacity and de Bruijn cycles show that a 1,027-glyph 83-label stream cannot be one without-replacement
run, that the no-adjacent-repeat constraint costs only 0.0175 bits per symbol and makes both recorded
facts free, and that de Bruijn traversals are refuted by any genuine repeated window; the observation
that would separate the surviving mechanisms is the gap between repeated labels plus whether trigrams
repeat, not the marginal histogram, and eight such tests are written down but none was run.
