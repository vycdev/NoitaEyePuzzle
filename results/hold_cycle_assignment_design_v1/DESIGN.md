# Exact distinct-label cycle assignment: proposed arbitrary-hold invariant

## Derivation

For a fixed hold, let `X` be the 82 nonheld coordinate labels. For each label `x`, let `T_x` be its observed return-time/event indices in the held frame. A base cycle containing `L` coordinates assigns every label in that cycle one distinct address `a(x) in Z/LZ`; a cycle rotation lets one address be fixed to zero. The labels in a cycle are a block `C` of size `L`.

For a fixed block and address bijection, the cycle's required code support is the union

`U(C,a) = union_{x in C} { (t - a(x)) mod L : t in T_x }`.

The sign convention can be reversed with no change in the minimum. Distinct cycles occupy disjoint coordinate orbits, so define

`S* = min over set partitions Pi of X, and bijections a_C:C->Z/|C|Z, of sum_{C in Pi} |U(C,a_C)|`.

Any actual fixed-hold arbitrary-base/common-reset model with a common code-position support of size `k` must have `S* <= k`. Therefore `S* > k` is a sound exclusion. Unlike the recorded four-heavy relaxation, this formulation assigns every label exactly once across all cycles, and it accounts for the exact union of translated residue sets for every label in each cycle. It cannot reuse a favorable nonheavy label in separate cycles. It also ranges over every cycle partition rather than selected fixed partitions.

A direct exact implementation has cycle-block enumeration over label subsets and injective address assignments, then subset DP over set partitions. This is finite and exact but plainly exponential/factorial at 82 labels; the small synthetic demonstration does not establish practical runtime on the real 82-label case. A useful production route would need branch-and-bound, symmetry reduction, and/or safe relaxations that preserve the all-label distinct assignment constraint.

## Frozen synthetic demonstration

`STARTED.json` records the script hash and fixed menu before execution. The six-label negative relaxation fixture has `T_x={0}` for all labels. Every cycle block of size `L` must put its `L` distinct labels at `L` distinct residues, hence its exact union cost is `L`; the global exact minimum is 6. The previous quantile/reuse relaxation has cost 1 (one length-6 cycle, with each label's residue count one). Thus support <=5 survives the old relaxation but is rejected by the exact distinct-label assignment.

The planted 2+4 positive fixture has a valid assignment: each label receives one distinct address, and the chosen singleton event time equals that address, so every label contributes residue 0 and the total support is 2. The solver reports minimum 2, so the planted support-2 witness remains feasible. Thirty seeded small random instances also agree with a direct brute-force enumeration of every label set partition and every injective address vector.

This is synthetic mathematical evidence only. No Eye numeric values, actual inputs, corpus, or private fixture were read.
