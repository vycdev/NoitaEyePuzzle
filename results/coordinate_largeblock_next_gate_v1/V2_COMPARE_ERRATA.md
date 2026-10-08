# Comparison proof correction

The first draft of `V2_COMPARE.md` incorrectly claimed a cross-projection five-label domain intersects at most one member of a fixed pair family. It can intersect up to five members when the two projections share one fixed digit. That dominance argument was removed.

What remains valid: pair domains of one fixed projection are mutually disjoint, so an exact maximum-domain packing contains at least as many domains as any one pair family. The corrected v2 code is greedy rather than maximum; it is not proven to dominate the pair bound in every state. On the one saved B=7 witness, both bounds are equal to 7. Therefore this example provides no new pruning beyond v2 and does not justify promoting a separate gate. No further benchmark was run.
