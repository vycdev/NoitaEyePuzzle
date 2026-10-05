# Pair-overlap bound with exact designated-label accounting

For a cycle of length `L`, each included designated label `x` has residue set `A_x = T_x mod L`, translated by its distinct cycle address. Let `s_x=|A_x|`, `I=sum_x s_x`, and for each pair let `m_xy` be the maximum intersection of their translated sets over nonzero relative shifts. Distinct addresses require a nonzero relative shift, so any actual assignment has pair intersection at most `m_xy`.

If `c_r` counts incidences at residue `r`, then `sum c_r=I` and `sum c_r^2 = I + 2 sum_{x<y} intersection_xy <= I + 2 sum m_xy`. Cauchy–Schwarz gives `|union| >= ceil(I^2/(I+2 sum m_xy))`; also take the maximum single-label set size. This is a necessary per-cycle support floor and computes in polynomial time in the number of designated labels and cycle length.

Choose the eight labels with largest `|T_x|` (numeric label breaks ties). A DP assigns these eight labels exactly once across cycles. For each cycle length and designated subset, its cost is the maximum of the pair-overlap floor and the appropriate order statistic among non-designated labels for the remaining slots. As in the previous relaxation, non-designated labels may be reused across relaxed cycles. Therefore the result is a sound lower bound. Taking the maximum with the existing four-heavy bound preserves at least its strength.

The fixed N=12 synthetic singleton case is expected to produce 8 versus four-heavy 4, while exact support is 12. A fixed N=82 singleton profile checks the bound’s computational shape, not realistic data performance. Exact finite random toy cases are included as soundness checks. No actual data is read.

## Observed synthetic results

The fixed N=12 result is `B8=8`, while the old four-heavy value is 4: in that relaxation all four designated singleton labels can be put in one length-12 cycle at cost 4, and the eight nonheavy positions contribute only the reusable quantile 1. With eight designated labels, each singleton contributes a distinct translated residue whenever it shares a cycle with the others, so the once-only DP charges at least 8; a length-12 cycle attains 8. The exact all-label optimum is 12. For N=82 singleton sets the new DP returns 8 in the frozen run (20,224 DP entries); this checks the dimensions at the target label count, not data-shaped runtime. It also matched or undercut the exact optimum in all 20 seeded N=2..6 controls. Total run time was 6.277 s on this host.

The pairwise-overlap formula is a relaxation of the exact union: independent pair maxima need not be simultaneously attainable, which makes its denominator only larger and its lower bound only weaker. The resulting DP is necessary, not sufficient. The final safe combined score is `max(existing_four_heavy_score, pairwise_designated_score)`.
