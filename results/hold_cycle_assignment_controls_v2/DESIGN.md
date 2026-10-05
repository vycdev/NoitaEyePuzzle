# Hold-cycle assignment controls v2

This version preserves the v1 exact block-cost, subset-DP, and independent brute-force oracle algorithms. It repairs the control assertions only. The negative six-label case separately records the quantile/reuse value 1, the four-heavy relaxation value 4, and exact/oracle value 6. The positive 2+4 plant verifies both explicit injective address assignments, each singleton residue union, total support 2, and exact/oracle equality to 2. The same seed (20261005) and 30-case random menu are retained.

These are synthetic controls, not an actual-input bound. A physical fixed-hold generator plant was omitted: the bounded `GENERAL_ORBITS.md` model summary does not fully specify the transition/reset semantics needed to generate held-frame return sets independently, so encoding one here risked testing a different model. The existing 18-code claim is not strengthened.

The exact method is still exponential/factorial and these small tests make no runtime claim for 82 labels. A next scalable direction is a safe branch-and-bound over cycle partitions with admissible per-block lower bounds from residue supports, retaining all-label assignment and never treating a relaxation as exact.
