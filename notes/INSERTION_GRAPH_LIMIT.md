# Why better pairwise graph coloring cannot rescue the old calibration

The fixed-insertion repeated-rank incompatibility graph is a comparability
graph. Its maximum clique and chromatic number both equal a longest chain,
computable by a polynomial dynamic program. This settles the graph problem,
not the physical key problem. No Eye plaintext, key, or new exclusion follows.

The existing twelve synthetic controls already have independently checked
colorings with at most 13 colors. Thus no exact clique or coloring algorithm
on those same graphs can reject inventories 20, 26 or 30. A proposed new
four-plant/four-null calibration was cancelled before generation after this
overlap was found. The old suggestion to improve complete coloring is closed;
the stopped joint-side solver is not reopened. No novelty relative to all
community mathematics is claimed.

## Family and quantifiers

Use the [affine rank theorem](../results/fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md)
and [its established scope](INSERTION_FORCED_EQUALITIES.md): N distinct deck
labels, one fixed reinsertion depth k, stationary injective plaintext-to-rank
map, common reset deck and common first output across bodies. All initial
orders and all depths 0 through N-1 are quantified. First occurrences have no
row and are omitted. A depth fixed in advance can give additional constraints
and is outside the exact pairwise classification below.

Let L be the N-1 owner-tag side bits, so k=sum(L). A repeated nonpivot row
A=(u,S), with u outside S, has

`r_A-k = 1 + |S| - sum(L_s for s in S) - (|S|+2)L_u`.

If L_u=0, this is one plus the number of zero bits in S. If L_u=1, it is
minus one minus the number of one bits in S. Every side vector is realizable
at its corresponding depth; within-side order does not affect these rows.

## Exact pair criterion

Rows with the same owner can tie: put their owner alone on one side. For
different owners u,v, opposite-side owners cannot tie because their offsets
have opposite signs. For same-side owners, equality asks whether the two
sets contain the same number of tags on that side.

Write a=[v in S] and b=[u in T]. If a=b, put all other tags on the opposite
side to obtain a tie. If (a,b)=(1,0), a tie is possible exactly when T minus S
is nonempty: one tag there offsets the extra v counted in S. If T is a subset
of S there is no such offset. The other case is symmetric. Consequently,

`r_A != r_B for every key iff (v in S and T subset S) or (u in T and S subset T)`.

Define A>B by the first clause. It is irreflexive, and B's set is strictly
smaller. It is transitive: if B>C then C's owner belongs to T and hence to S,
and C's set is a subset of T and hence of S. Thus incompatibility is exactly
comparability in this strict partial order.

An immediate repeat has the pivot row r=k. It is unequal to every nonpivot
row for every side vector. Add this one vertex below all other vertices.
The extended relation remains a strict partial order. This covers the
historical iid controls, which allowed adjacent repeats.

## Exact bound, with a certificate

Sort rows by set size, with the pivot first. Assign each row depth one plus
the greatest depth of a smaller comparable row, or depth one if none exists.
Predecessors give a chain of maximum depth h and hence a clique of size h.
Depths give a proper coloring with h colors, because comparable rows have
different depths. These matching certificates prove both clique number and
chromatic number are exactly h, without invoking an external graph theorem.

This is an exact answer for the pairwise graph only. A coloring need not be
realized by any single shared side vector or full deck. The prior tiny
[joint-side examples](../results/insertion_joint_gate_v1/attempt_02/REPORT.md)
already demonstrate that distinction. With no pivot, the full abstract row
universe has maximum chain N-1; adding the pivot makes it N. An observed
packet need not contain anything close to such a chain.

## Relation to the historical implementation

The frozen runner `results/fixed_insertion_rank_graph_v3/run_controls.py`
builds an edge when unrestricted signed subset sum excludes a tie of two
coefficient rows. It does not constrain the number of positive signs. Its
rows satisfy `2*b + sum(coefficients) = N-1`; therefore substituting
`L=(1+x)/2` makes row equality exactly the signed equation checked there.
Its graph is the one classified above, including the possible pivot vertex.

The [old coloring receipt](../results/insertion_joint_gate_v1/RESULT.json)
has counts 10,9,9,9,8,10 for the six plants and 11,11,13,11,13,12 for the six
iid controls. The [independent verification](../results/joint_constraints_checkpoint_v1/VERIFICATION.json)
checked all 53,624 saved edges. These upper bounds alone already established
the lack of useful inventory rejection on those graphs. This proof explains
the algorithmic structure; it is not new empirical discrimination. It does
not establish a universal 13-color limit for other data or exclude the cipher.

## Verification and ownership

Root is the sole writer. Reviewers own no paths and read only this note,
the new checker and receipts, and explicitly named historical derivations,
source and summaries. No cipher packet or historical answer artifact is
needed. The test is a deterministic algebra check, not a blinded experiment.
Source and a 45-second budget are frozen before execution in
`results/insertion_graph_poset_v1/PROTOCOL.json`.

The checker exhausts every abstract pair and Boolean assignment for 1..5
owner tags, including pivot rows; checks transitivity; and verifies matching
clique/color certificates on every induced subset for 1..3 tags. These finite
checks support, but do not replace, the proof for arbitrary N. Any mismatch
falsifies the implementation or stated classification. Python >=3.10,
standard library only; no seed or external dependency:

```text
python scripts/insertion_graph_poset.py
```
