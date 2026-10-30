# Partition-preserving covariance and passage-map edges

Let L be the label set and P a partition of L. A fixed-label covariant machine
has, for the paired states s,t under consideration, a permutation C(s,t) such
that every common input continuation produces outputs related pointwise by
that same permutation. Assume each such C preserves every block setwise:
C(B)=B for every B in P. A guaranteed passage arrow is a restriction
x -> C(s,t)(x) justified by this common-continuation property. Then its two
endpoints lie in the same block. Indeed, the unique block B containing x also
contains C(s,t)(x). Taking any collection of guaranteed passage restrictions
does not change this fact; every path in their undirected union stays in one
block. Thus its largest component is at most max{|B|: B in P}. Removing edges
cannot increase that component. Fixed points and inverse arrows obey the same
statement. A partition preserved merely as a *set of blocks*, permitting block
permutations, would not suffice: setwise preservation of each block is required.

For step523, state g=(g_j) emits D[offset_j+g_j*r_a] from the fixed routed
voice j(a) and updates g_j <- g_j*h_(j,a). Paired states g,f have the blockwise
left map d_j=f_j*g_j^-1; a common input leaves it unchanged, since
(f_j*h)*(g_j*h)^-1=f_j*g_j^-1. The output partition is the images under D of
the voice coordinate sets. Consequently the largest guaranteed components
are at most 24 (DICE24), 18 (LOCK18), 32 (HARP83), and 42 (DUET83). These are
upper bounds, not assertions that a real-sized passage sample connects every
voice. For C_B+C_(83-B) the bound is max(B,83-B); the B=41 parameter has bound42.

The detector checks equality kernels, not common plaintext or covariance.
For example, two alternating strips [0,1,...] and [2,3,...] admit two consistent
bijections; their union is K2,2 and can connect two prescribed blocks. There
is therefore no unconditional block-size bound on the union of *detected*
maps. A detected map matching the covariance by numerical accident also need
not have a common-input explanation. The power pilot tests this limitation
before any inferential Eye comparison.

The frozen conservative edge certification uses the full natural C0 at the
detected window's starting states. An arrow is guaranteed if it equals C0 on
its source and an equal-input occurrence supplies that arrow while the current
full covariance is still C0. This proves each certified arrow belongs to the
same passage relabelling. All arrows in a fully common-plaintext passage are
certified; a mixed passage can have both certified and uncertified arrows.
"Accidental" in the receipts means not certified by this specific rule; it is
not a claim that no other mathematical explanation could exist. In particular
we separately record equal-input witnesses under other current covariances.
Cross-block arrows have no guarantee under any partition-preserving covariance.

An edge is one unordered label pair. Support counts distinct canonical
detected windows, suppressing reversed copies. Overlapping windows can provide
two supports, so statistic b is a sensitivity analysis, not independent
replication. The per-passage guarantee/accident counts are directed arrows once
per canonical window; statistic c counts unique unordered cross-block edges.

The finite pilot/main cohorts sample only the fixed523 public prototypes,
source prior and fresh key seeds. Their thresholds cannot exclude all possible
letter-routed machines or source laws. Even a successful requested verdict is
conditional on these finite priors. A sampled smallest consistent largest block
B* is on the tested grid, not a monotonicity theorem or an interpolated bound.
Given a known two-block partition of sizes B*,83-B*, preserving permutations
have B*! (83-B*)! possibilities instead of83!. Their log2 ratio is the reported
relative-labelling reduction. An arbitrary secret D still has83! possibilities;
this experiment does not infer a key or recover those labelling bits.
