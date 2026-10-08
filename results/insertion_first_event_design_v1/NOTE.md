# First-event constraint audit (synthetic-only)

## Finding

The requested content-independent common-initial-order constraint is already represented exactly by `attempt_04/solver.py::first_constraints` once the side assignment is supplied. For an unknown side assignment, taking the union over all side assignments is a joint search, not a new necessary constraint. A stronger gate needs another premise (for example a known plaintext equality, an independently justified rank palette, or a restricted initial order); none is available in the unknown-content model.

## Derivation

Fix a pivot, side assignment, and initial left/right orders. For a first occurrence of label `c` after the body prefix has emitted set `E`, let `U = Side(c) \\ E`. The untouched labels retain their initial relative order. Previously emitted labels occupy the recent prefix/suffix of that side in deterministic last-use order. Therefore the first-event rank is determined by the number of members of `U` preceding `c` in the side's initial order: left rank `k-1-q`; right rank `k+1+|E_side|-q` (equivalently `N-1-q` with the solver's U convention). Requiring this rank to belong to an allowed palette is exactly the cardinality predicate stored by `first_constraints` and checked at every DFS prefix by `solve_fixed_palette`.

Across bodies, the same side order is used, so their predicates share the same `prefix` permutation. This is the common-initial-order coupling. The attempt_04 DFS already aggregates every such event in `cons[c]`; it does not solve each body with a separate order. The repeat-rank equation contributes the order-independent repeated-event palette `R`; first-event constraints only require their induced ranks to lie in `R` plus the selected optional ranks. Thus no further content-free equality exists between first-event ranks: without plaintext, two events are not known to encrypt the same character.

Consequently, for each fixed sides/palette candidate, feasibility of a common initial order is equivalent to the attempt_04 DFS result (EXCLUDED only after uncapped exhaustion). Unknown sides can be handled only by enumerating/optimizing those side choices jointly with the same predicate. That may be a different algorithm, but it is not a new constraint and must be calibrated as a search method.

## Small constructed control

The tiny exhaustive checker in `control.py` enumerates every side assignment with the required left cardinality and every pair of side orders for N=4..6. It compares literal deck ranks at all first occurrences in two bodies against the bitmask/cardinality predicate. This directly checks the rank derivation and the per-event common-order predicate. Synthetic only; no actual stream used.

## Consequence / next eligible step

Do not run another annealing or same-budget unknown-side search under the label of a stronger constraint. The legitimate next algorithmic step, if pursued, is a separately frozen joint CSP that branches on sides and side-order prefixes together and minimizes `|R union F|`, where `F` is the set of literal first-event ranks, then compare it against the factored per-side solver on fresh planted and null controls. It adds no model exclusion absent exhaustive coverage. To obtain a genuinely stronger logical gate, a new independent premise tying plaintext across first occurrences is required.

