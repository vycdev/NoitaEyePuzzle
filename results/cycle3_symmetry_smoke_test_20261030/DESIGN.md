# Design fixed before fresh tests

The only reduction tested is the naming symmetry of ciphertext-unobserved card labels.
Let U be the sorted labels in 0..N-1 absent from all three ciphertext bodies. For
any permutation pi of U, extended by identity on observed labels, replace each
face label c in the reset deck by pi(c). Keep reader sites, semantic plaintext
letters, S and every complete oriented action unchanged. At every time the deck
is the face-relabelled old deck, since face relabelling commutes with positional
pull updates. Emissions are unchanged because every emitted face is fixed by pi.
This is a genuine physical-key group action; it is not a permutation of sites.

The representative orders initial positions of U increasingly in label order.
For adjacent u<v in U add (-i[u,x] OR -i[v,y]) for every x>=y. A permutation deck
has distinct positions, so each orbit has exactly one such representative. To
normalize, sort the sites occupied by U and assign the sorted U labels to them.
Actions and every observed-card trajectory stay identical. Initial rows of U
are permuted. The sequential-counter auxiliary values are re-extended from the
new one-hot rows/columns; no literal automorphism of their ordered representation
is assumed. Every physical solution orbit retains a representative, and every
variant solution is a baseline physical solution. Exact original-key grading is
separate and cannot count noncanonical planted labels as solver errors.

The supplied cyclic shift has only rotations in its positional centralizer; a
rotation fixing reader 0 is identity. Thus no nonidentity positional symmetry is
used. Semantic letters are supplied and never reordered. In particular D0 is not
fixed, planted coordinates are never consulted, and observed labels never move.
If |U|<2 the added-clause list is empty and the variant is byte-identical in CNF.
This may make the N20 comparison inactive; it does not justify a speed claim.

N20/A6, r(a)=2a, S(p)=p+1, emit before pull
D_new[p]=D_old[(T_a(p)+1) mod N], identity/oriented-three-cycle actions, universal
all-next-reader legality, and body lengths 40/48/56 are unchanged. A byte-identical
copy of step 274's entire script is preserved as baseline_274.py. The harness
executes its scientific function with common timing/serialization bookkeeping;
only the variant adds the representative clauses. No menu or alternative
reduction will be tried on pilot or main answers.
