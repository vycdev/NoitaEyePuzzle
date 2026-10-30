# Source-aware S2 for product registers (report-only)

Let voice j be a group G_j acting regularly on its n_j sites, with injective
readers r_a in the voice v(a). The state emits g_j r_a and then updates
g_j <- g_j h_(a,j). A common output-label permutation has no effect on equality.
For two bodies put d_j = g_(left,j)^(-1) g_(right,j). Their exact reward before
the next update is

    R(d,a,b) = 1[v(a)=v(b)] 1[r_a = d_(v(a)) r_b],
    d'_j = h_(a,j)^(-1) d_j h_(b,j).

At the first unequal input the states agree, so d starts at identity. For any
correlated source law P, including the inherited edited natural-text source,

    E S2 = sum_(36 body pairs) sum_(lag=1..32)
             sum_(paired source prefixes w) P(w) R(d_lag(w),a_lag,b_lag).

This is a function of the block groups, reader/action tables and full paired
source cylinders. Block sizes alone do not determine it. In particular, they
do not determine update collisions or which voice the source reads next.

For a common rewarded letter, regularity gives R=1[d_(v(a))=identity]. A
nonidentity relative element moves every site in that voice. After a single
fork a!=b followed by a common suffix, the moved fraction in voice j is

    m_j(a,b) = 1[h_(a,j) != h_(b,j)].

Common updates conjugate d_j and preserve this zero/nonzero distinction.
If the source's next common letter selects voice j with conditional probability
w_(j,t), its expected lag-t reward is

    1 - sum_j w_(j,t) m_j(a,b).

Under uniform sampling of the A reader letters, w_j=A_j/A, so the expected
L-lag reward is L*(1-m), with m=sum_j (A_j/A)*m_j. For the proportional two
cyclic BLOCK arms, A_1=round_half_up(A*B/83), A_2=A-A_1 and n=(B,83-B).
Replacing the conditional source weights by n_j/83 is generally wrong; even
replacing them by A_j/A requires the stated uniform-reader assumption.
Further unequal inputs can return a relative state to identity or produce
unequal-reader matches. The single-fork moved fraction then ceases to suffice.

The exact common-letter term decomposes into identity paths (all earlier paired
updates in the currently read voice identical) and identity returns after an
excursion. Together with unequal-reader rewards, these terms sum to S2. Unlike
the nonregular dihedral action in step554, no nonidentity element here fixes a
common reader within a voice. K0's arbitrary permutation action is outside this
product-register formula.

Pre-execution expectation for theory638.py: all legal two-letter product
registers of sizes (2,3), (3,4), (3,5), all paired length-three words and all
single-fork/common-suffix words agree exactly with the reward formula and the
uniform-reader moved-fraction average. Every Stage4 product-register packet's
identity-path + identity-return + unequal-reader counts must equal its saved
S2. These are exhaustive finite identities and an empirical decomposition,
respectively, not a prediction fitted to the Eye or a gate.
