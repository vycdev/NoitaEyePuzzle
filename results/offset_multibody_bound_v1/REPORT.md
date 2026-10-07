# Multi-body offset relaxation v1

## Result

The compact offset-invariant relaxation tested here cannot exclude `|Q| <= 30` at the eight-body shape `[98,102,117,101,136,123,118,119]`—or at any other shape. It discards the shared-coordinate and cross-body offset structure, leaving only pairwise differences of within-body phases. A single 11-element difference basis `D` in `Z/83` has `D-D = Z/83`, so every possible pair difference passes this relaxation. That is a mathematical power limit, not a failed actual-data run. No actual inputs, scratch data, or ninth body were opened.

## Derivation

For a label `a` in body `b`, let `R_ba` be its within-body occurrence phases. The support formulation has a body/label translation `t_ba` (formed from the shared label coordinate and the body offset) such that `t_ba + R_ba` lies in `Q`. Therefore every pairwise difference from `R_ba` must belong to `Q-Q`, regardless of the unknown translation. This is a valid necessary condition, but it forgets that the translations must have the shared form `x_a - delta_b` and that `x` is bijective.

The diagnostic constructs `D` with 11 points and verifies all 83 residues occur in `D-D`. Consequently, for every possible phase pair, this relaxation has a witness support of size 11, already below 30. Its lower bound is at most 11 for every input; it cannot exclude the target model. Recovering power requires retaining cross-body rectangle consistency among translations and the bijection constraint. No compact bounded method for those joint constraints was established here, so no stronger candidate was run against actual data.

## Synthetic diagnostic

`calibration.py` freezes the model dimensions, 24-element planted support, eight-surrogate menu, and seeds before generating either dataset. It creates an eight-body positive with a genuinely bijective `x`, distinct coordinate values, independent offsets, and a shared `q` whose image has size 24. The model equations are checked event by event. It then generates eight uniform label-stream surrogates at the frozen lengths. The relaxation passes the planted positive and all eight surrogates, as predicted by the difference-basis argument. This is a negative discrimination result, not evidence about the real streams.

Run: `python results/offset_multibody_bound_v1/calibration.py` → `PASS`; difference-basis size 11, difference coverage 83, planted support 24, all 8/8 surrogates pass. Seed `2026100608`; surrogate seed `2026100609`.
