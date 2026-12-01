# Step 2234 · pending IDEAS rows (lane 2)

Lane 1 owns `notes/IDEAS.md`; this file carries this step's rows and the two-sentence summary.
Nothing below was run and no eye statistic was computed. Detail, quotations and the reading clock:
[GATHER_2234](../gather/GATHER_2234.md).
Scope: the published minimum samples, attainable power and selection corrections behind three eye
properties — no adjacent repeats, the near-flat 83-symbol histogram, and the eighteen selected
repeat windows.

Two-sentence summary. The published statistical literature says that with 83 cells and 1,027
symbols the flat-histogram question can only be settled to a coarse resolution (a χ² test at
df = 82 has 80% power only for Cohen's w near 0.19, and the optimal uniformity test resolves a
total-variation distance of about 0.10 but not 0.05), while the no-double property is a single
binomial count that this sample size does resolve; and every published bound for a repeat window
is a per-test bound, so the eighteen windows cannot keep their nominal significance without a
correction of at least the number of alignments scanned (the trial-factor result, the 0.01-to-0.27
selective-inference example, false-discovery control at (m0/m)α or α(1+log m) with a 2026
counterexample, and the alignment E-value that grows linearly with the search space). A second
sitting on 2026-12-01 added five information items to the same note — Minitab's 10,000-replicate
simulation putting the validity floor near 1.25–2.5 expected counts at α = 0.05, Kulldorff's
100,000-null calibration of a maximised-window statistic, the only published power treatment of the
NIST runs test (n = 100 and 6,724 at α = 0.01), Baignères' d ≈ 10.8 for a 5% decision error, and the
Karlin–Altschul E-value — and nothing readable appeared and nothing was measured.

| Idea | Hypothesis (Tier 1) | Prediction for the published structure | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2234-1 | The no-double property is a single binomial count against the flat null, not a property needing a cipher model. | Under a flat 83-draw the expected number of equal adjacent pairs is 1,026/83 ≈ 12.4 with a null standard deviation of about 3.5; a significant deficit is the signature of a double-forbidding encoder (or rejection sampling), and a count inside the binomial band would remove "no doubles" as evidence for either. | 30 min | unrun |
| I2234-2 | A 2-gram uniformity test is unpowered at this size, but the 83 "double" cells are not. | The full 6,889-cell 2-gram test has 0.149 expected per cell and cannot reject; the collapsed 83-cell doublet test has 12.4 per cell and can. Any excess of repeated pairs should show in the collapsed test and not in the full one. | 45 min | unrun |
| I2234-3 | The eighteen windows' nominal significance is inflated by a trial factor of order the number of candidate alignments. | If the alignment field is enumerated and the Gross–Vitells trial factor applied, corrected p-values should fall by a factor of order N_eff, and the count surviving at 0.05 should drop toward the null rate recorded in EYE_FACTS fact 8 (about one selected null window per shuffle). | 3 h | unrun |
| I2234-4 | Body-to-body histogram differences are below the resolvable scale. | With ~114 symbols per body and 83 cells the expected count per cell is ~1.4, below Cochran's 5, so a per-body χ² is invalid; a high-confidence closeness test at TV 0.3 should find no pair separated. | 1 h | unrun |
| I2234-5 | The no-double constraint is informationally cheap. | The per-glyph KL divergence between the best no-double model and the unconstrained flat model should fall below the ≈ 0.003-nat floor set by Stein's lemma, so 1,027 glyphs cannot distinguish them even in principle. | 1 h | unrun |
| I2234-6 | A pre-registered window scan would report fewer discoveries than the post-hoc one. | Freezing the statistic, the alignment field, the correction and the threshold before scanning should yield a discovery count at the null-shuffle rate; anything above it would be the first selection-corrected repeat evidence. | 2 h | unrun |
| I2234-7 | Treating the eighteen windows as a scan statistic (the maximum over all body-pair offsets, null calibrated by shuffling) is a better-defined object than eighteen separate p-values. | The statistic should be the single maximum over the alignment field, with its null taken from null shuffles (Kulldorff's route) and the multiplicity scaling linearly with the number of offsets scanned (E = Kmn e^{−λS}, p = 1 − e^{−E}). Prediction: the observed maximum will sit far inside the shuffle null, since the community's best construction reaches only 219 of 338 aligned equalities. | 3 h | unrun |
