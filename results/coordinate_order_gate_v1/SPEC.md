# Global coordinate order gate v1

This directory contains a generic necessary-bound checker and synthetic-only controls for global phase-zero coordinate blocks with unknown body order.

For width `B`, each complete global block is exactly `B` consecutive labels because a label contributes three base-5 digits and the block contains `3B` digits. For body `b`, width `B`, and body-start residue `r` modulo `B`, the checker collects outputs from every `B`-label window wholly inside that body whose local start `t` satisfies `r+t == 0 mod B`. It minimizes this singleton body's output support over its six digit-slot permutations and caches the result as `f[b,B,r]`.

In any body order, `r` is the sum of the preceding body lengths modulo `B`. The full output group for a body contains every cached singleton window, so its support is at least `f[b,B,r]`. The checker minimizes `max_b f[b,B,r_b]` over all body orders with a bottleneck subset DP. The DP is exact for this singleton-group lower bound because the prefix residue depends only on the subset already placed. Its output is order-independent: a codebook cap below this minimum is impossible for every order. A result at or below the cap is inconclusive. The checker does not claim a full multi-body group bound.

The cache visits each possible local window once per body axis and assigns it to its unique residue. The body/residue/axis support sets are reused by the subset DP; no permutation repeatedly rescans concatenated streams. For eight bodies there are only 256 DP states. Inputs are explicit JSON with `bodies` (lists of labels 0..124) and `width` (positive integer); the CLI writes a JSON result containing all factor values and one minimizing-order witness.

The controls are frozen to four tiny widths, five full-size planted positives, and five independent iid null streams at the same five widths. Each positive uses a distinct random 30-label output codebook, a seeded random order and axes, and an arbitrary ignored suffix where the total token count is not divisible by `B`. A separate literal row-split/column-zip implementation replays every positive. The null streams are descriptive power checks; they are not calibration or an actual-data test.

This artifact does not read actual, private, saved Eye representation, ninth-body, or scratch data and does not record any actual-data result.
