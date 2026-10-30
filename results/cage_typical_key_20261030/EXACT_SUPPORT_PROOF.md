# Exact supported-key gap certificate

This explains the pre-source rational certificate. It introduces no new key,
choice, input, statistic or eligibility result after the source freeze.

For DESCENT_SHUTTER or CAGE_COMMUTATOR, write U[h,a]=C V[h,a]. The deck
is a bijection, so comparing a later output to D[a0] cancels the unknown D.
Track that one card's site x and the previous index h. After selecting a,
its site becomes U[h,a] inverse(x), and h becomes a. This is a finite chain
on A times83 states, with A equiprobable transitions per state.

Initialize the count array after the starting emission by adding one at
(a0,U[h,a0] inverse(a0)) for each h,a0. For a reset start use only h=0;
otherwise use every h, because a prior iid letter is uniform and independent
of a0. At each later tick scatter every integer count through all A inverse
actions. Before the gap-g emission, sum counts at x in R and multiply by
1/A for the independent final index. The exact denominator is A^(g+1) for
the reset start and A^(g+2) for the uniform-previous start. No approximation
of a deck distribution is involved. A full body has one reset opportunity
at each g and L-g-1 stationary-previous opportunities. Sum these nine-body
expected counts before dividing O by O+V. This is a ratio of expectations;
it is not an expectation of finite-block ratios.

The selected commutator keys are explicit permutations. Each generator acts
inside a reader or complement block of size2^(m+1), representing (x,z) as
x in F2^m and z in F2. A generator (p,q) sends (x,z) to
(x+p,z+q dot x). Pair commutators flip z precisely when the symplectic inner
product is1. The supplied clique has pairwise inner product1; unfilled sites
are fixed. All P_a therefore preserve R and its complement. Actual stored
permutations, their inverse actions and all rational counts are regenerated
and checked, rather than inferred from a group name.

At m=3, the two pre-source certificates give expected Omega .0975895273
(EN27) and .0965988315 (FI30). The exact fractions are in
EXACT_SUPPORT_CERTIFICATES.json. Independent physical simulations at those
same legal keys agree. Since each of A-1 independent free tables can take
its displayed permutation, the deficient-key event has mass at least
(A! (83-A)!)^-(A-1) under the declared full uniform mathematical law.
Arbitrary deck naming and letter bijection do not change iid equality counts.
This is a positive lower bound, not a population estimate, a MASS_GAP_KILL,
a claim of finite-PRNG reachability, or an Eye inference.
