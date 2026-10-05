# Cached pair-overlap bound

This is a separate performance-only implementation. For each cycle length it computes each designated label's residue-set size and each designated label pair's maximum overlap over all nonzero relative shifts exactly once. For every designated subset, it then sums cached pair maxima by subset recurrence and evaluates the same Cauchy formula and quantile maximum as the reference. The designated selection, integer rounding, cost table, and DP recurrence are unchanged.

The frozen controls require bit-exact value and metadata equality on 20 seeded small abstract cases and on a deterministic regenerated copy of the physical synthetic fixture in `hold_assignment_physical_calibration_v1`. The physical case additionally checks the literal known-key frame/address recurrence and all-label coverage. The fixed expected bound is 15 with designated labels [42,49,14,64,77,74,82,59]. No actual input is read.

## Frozen timing and equivalence

On the regenerated 83-label physical synthetic fixture, the reference returned 15 in 17.493 s and the cached implementation returned the identical 15 in 6.913 s. Its designated labels and cost-table/DP metadata also matched exactly. All 20 seeded abstract cases matched value and metadata exactly. Full run time was 24.438 s, below the frozen 60-second cap. This single synthetic profile is only a per-case timing observation; it does not authorize or predict any actual-input run.
