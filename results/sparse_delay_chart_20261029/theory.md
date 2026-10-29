# Sparse temporary chart: exact conditional law

Sites are partitioned into reservoirs of sizes n_j; R_j has r_j readers. An allowed
unordered transposition stays in one reservoir and touches at least one reader.
There are M=sum_j[choose(n_j,2)-choose(n_j-r_j,2)] choices. Each decoded letter a
gets a fixed ordered k-tape of iid uniform choices with replacement. The same
letter reuses its tape; neither tapes nor charts are redrawn per tick. Histories
are length w, padded by a sentinel with identity tape. Q(h) is the oldest-first
pull product of these tapes. Emission uses D Q(h), then the inherited ephemeral
previous-label exclusion; the persistent deck advances by the fixed TC8 U_a.

Let theta include deck, readers, U_a and all tapes. A complete paired state z is
(D,E,h,g,last_D,last_E,source_state). Let B_theta(z),C_theta(z) be the two fully
guarded site-to-label banks. Append a partial injection f and its inverse. For a
common copied input a, x=B[r_a],y=C[r_a]. Retain the transition exactly when
f(x) is absent or y, AND f^-1(y) is absent or x; extend the injection and update
both complete states. For a specified word a_0...a_(L-1),

    p_L = sum_theta mu(theta) v_theta K_(a_0)...K_(a_(L-1)) 1.

For a source law P(a|source_state), use K=sum_a P(a|state) K_a instead. Keys
belong to the state or outer sum: averaging one-step matrices and then powering
would incorrectly redraw a keyed tape on repeated letters. Uniform tapes give
the exact denominator M^(A*k). This is a finite exact recurrence in k,w,n_j,r_j
and the explicitly specified key, start-history and source distributions.

The condition is necessary and sufficient: the two observed equality kernels
are identical iff all new arrows extend one partial injection. A scalar formula
depending ONLY on k,w,n_j,r_j cannot exist without those distributions: distinct
ordered histories can yield the same product (including cancellation), or
different products at the same sizes; sources that never revisit an output can
survive while another source exposes its first conflicting repeat. Ephemeral
guard state must be included. Unlike a persistent physical guard, discarding
its swap does not make a w-tick unconditional settling theorem valid.

For occupancy remove the partial injection and use the full, non-killed state
transition H. Let f(z)=sum_i 1[B(i)=C(i)], r(z)=sum_(i in R)1[B(i)=C(i)],
and e_a(z)=1[B(r_a)=C(r_a)]. Exact expectations at lag ell are mu H^(ell-1)f,
mu H^(ell-1)r and mu H^(ell-1)e (or ordered H_a for fixed text). Subtract the
same expression at k=0 with the same persistent decks, history/source law and
key coupling. Average ell=1..4 and ell=17..32 for the requested contrast.
Conjugacy preserves global fixed sites only for common *persistent* right
actions; chart/guard orientation changes reader occupancy. There is no general
sign or monotonicity assertion in k*w.

Exact verification ensemble: N=3..7; one or two readers at 0..r-1; reservoirs
[max(r+1,N-2), N-max(r+1,N-2)] and [N,0]; every k=0,1,2 and w=1,2,3;
every ordered keyed tape (including duplicate products); identity reset decks;
U_0 is +1 rotation and U_1 is -1. Enter from 0^w versus 1^w (one-reader case:
0^w versus empty). Exhaust all r^4 copied words and compare live injection to
the independently computed equality kernel. Also compare pull decks to scatter
card locations at every tick of a 34-symbol periodic copied word. This supplies
exact finite-sum survival and occupancy, without independence approximations.

Evaluate survival at the published 18-passage length multiset
34,33,33,28,30,25,25,27,25,28,28,28,26,33,28,28,28,28, taken only from the
published table in notes/ISOMORPH_SELECTION_MATCHED_20261028.md. This length-only
functional is mean_L p_L; no Eye arrays, maps or labels are inputs. Numeric
values are conditional toy-law evaluations, NOT probabilities for natural
83-site packets. The recurrence can be applied to the latter with their full
source/key distributions, but sizes and passage lengths do not identify them.
