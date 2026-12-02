# Step 2237 pending rows for the IDEAS ledger (lane 2 · gather, reading only)

Twelve untested ideas from `notes/gather/GATHER_2237.md`. Every one is a proposal about how to
separate generative mechanisms from the two recorded facts; none was run. Each carries what it predicts
about the published glyphs and a rough cost, per the gathering rules. The step also recorded 49 sources
and 47 information items, which are not ideas and are not counted here. The step ran in two sittings
(23:23:41 to 00:26 UTC, about 63 minutes, short of the brief's 110-minute mark) and read 15 new
sources in the second one.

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
| 2026-12-02 / Tier1 / I2237-9 | Single-cell `aba` test instead of a block table: count positions with `x_i = x_{i+2}` (about 1,009 usable triples) and compare with an exact binomial tail under `p = 1/82` (memory-1 no-repeat chain: mean 12.30, `P(0) = (81/82)^{1,009}` about 4.5×10⁻⁶) and under `p = 0` (any distance-w design with w ≥ 2). | A zero count is the distance-w signature and cannot arise under the memory-1 chain; a count near 12 is the opposite. This is the only form of the test the corpus can power, since an 83-ary m=2 table has 6,889 cells for 1,018 pairs. | 20–30 min plus a shuffled-label null |
| 2026-12-02 / Tier1 / I2237-10 | Pooling audit of the record's no-double and window statistics: state for every published count whether it is pooled over nine bodies or per body, and give the per-body view of the no-double fact, where the per-body probability under independent uniform draws is about 0.31 at n≈100 against 3.97×10⁻⁶ pooled. | A per-body treatment of the no-double fact has almost no power (nine units against p≈0.31), so any published claim resting on per-body counts is weaker than it looks and would need restating. | 30–45 min, bookkeeping only |
| 2026-12-02 / Tier1 / I2237-11 | Self-consistent null for the double count: use the observed histogram as the plug-in null, whose expected adjacent-equal pairs are `1,018·Σ p̂² = 1,018(1 + χ²/n)/83 ≥ 12.265`, so the reference expectation rises with skew rather than falling. | Under any histogram compatible with the record, independent draws give at least about 12.3 doubles, so a zero count cannot be blamed on a skewed label distribution; it closes the last escape route for an i.i.d. source. | 15–20 min, no solver |
| 2026-12-02 / Tier1 / I2237-12 | Block-complexity profile at n = 3, 4, 5 and 6 (n=2 is I2237-7): count the distinct n-blocks per body and pooled, and compare with the saturated legal-word count `83·82^{n−1}` and the `83ⁿ` ceiling. | A no-repeat Markov source saturates the legal count at every small n, whereas a de Bruijn order-2 fragment has p(2) equal to its pair count and then saturates; a repeated window forces a deficit. A handful of integers, so no cell table and no power argument is needed. | 20–30 min, no solver |

Summary for the ledger (two sentences):

Reading only. Forty-three public sources on sampling without replacement, occupancy, constrained-channel
capacity, Smirnov words, de Bruijn and universal cycles and the NIST test battery show that a
1,027-glyph 83-label stream cannot be one without-replacement run, that the no-adjacent-repeat
constraint costs only 0.0175 bits per symbol and makes both recorded facts free (with a distance-w
variant costing 0.47 bits per symbol at w=23 that is also compatible with the recorded copies), and that
de Bruijn traversals are refuted by any genuine repeated window. The observation that would separate the
surviving mechanisms is a one-cell count — equal labels at lag 2, or whether trigrams repeat — not the
marginal histogram and not a block table, since an 83-ary block test at m=2 needs 6,889 cells against
1,018 pairs and NIST's own rules cap the block length at four at this size; twelve such tests are written
down and none was run.
