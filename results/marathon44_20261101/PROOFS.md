# Quantified construction arguments (prospective)

PF, all N>=3 and all source ranks below2^k: the first relative label ranges over
1..N-1, and every order of the remaining N-1 labels occurs exactly once. Thus
there are C=(N-1)(N-1)! codewords, each a permutation, and exact division/unranking
inverts rank. Adding entering p modulo N is a bijection of labels. The first
emission differs from p; all remaining emissions are distinct, so no adjacent
equality occurs, including across frames when the last register is carried.
Subtracting p recovers the relative permutation and its unique rank. Both encoder
and decoder retain the actual last emitted label, so induction proves the whole
body inverse and exact re-encryption. Reversal naming is conjugated at both ends.

JP, all N>=3: C<= (N-1)^N, so each source rank has a unique exactly-N-digit
base(N-1) representation with leading zeros. Each digit selects a nonzero jump
1..N-1, hence no doubles, including boundaries. The preceding label and next
label uniquely determine that digit. Fixed N supplies frame boundaries; a rank
outside2^k is rejected. Therefore no decoder silently accepts extra source bits.
Rank0 is the N-step clockwise tour, both a full label inventory and the same
opening as PF rank0. For any entering coordinate every such protected frame is
a permutation, so all its equality patterns are all-distinct in both arms.
There is no assertion that *arbitrary* copied source substrings transport.

TC, every prime p and nonempty S subset F_p with |S|=N>=2: for each b!=0 the raw
translation is a p-cycle. Order its elements cyclically. Delete the hidden
elements; the remaining visible cyclic list has N entries, and its successor is
precisely first-return F_b. Thus F_b is one N-cycle, with no fixed points.
Return time is finite, <=p; the emitted clock is generally not the raw clock.
For S=[0,N), F_1 is the ordinary visible successor and F_(p-1) its inverse.
For N>=3 their destinations differ at every visible x, so the restricted binary
source has a local inverse. G uses a nonzero visible stride, hence a permutation
and no fixed point; all G strides commute. In the frozen cells its binary
strides differ. The full p-1 input-step menu need not be invertible; if p-1>N-1,
the no-double property and pigeonhole principle FORCE some collision at EVERY
visible state. Store collision groups instead of pretending this is an encoder.

For any iid input law on the step alphabet, independent of current state, the
transition matrix is a convex combination of permutation matrices, so each row
and column sums to1. Uniform visible state is stationary in BOTH arms. This
does not prove flat counts after finite reset or with natural source dependence.
TC's noncommutativity assertion is existential for the three *specified* cells,
proved by explicit finite witnesses from independently reconstructed full maps.
No blanket theorem that all punctures break commutativity is asserted: S=F_p,
and S of size2, are immediate legal no-change boundary examples.

The arithmetic uses actual residues mod101 and an explicit18-residue censor.
Visible S is NOT invariant under raw translations; their first-return maps
preserve S. Therefore the old invariant-subset affine obstruction cannot be
applied to this time-changed rule. It supplies no mod101 body-sum explanation.
Any unknown coordinate naming costs83! choices and generally destroys raw-label
numeric statements; arbitrary names are not an arithmetic explanation.
