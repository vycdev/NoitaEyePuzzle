# Stage 1: exact theory, fixed before enumeration and new simulation

All composition below is function composition: (AB)(i)=A(B(i)). A deck D is a
permutation from N sites to N output labels; a plaintext symbol a emits D(r_a)
BEFORE the update D <- D U_a. Readers r_a are fixed at key time and may be
letter-dependent. A constant reader is the special case r_a=r. For an injective
alphabet codec the letter-dependent readers must be distinct. Universal absence
of adjacent equal outputs is exactly U_a(r_b) != r_a for every ordered a,b.
This is an additional constraint, not a consequence of isomorph preservation.

## Definitions and source assumptions — PROVED

The two decks are equal just before plaintext time 0. At times 0,...,K-1 the
letter pairs differ, and from time K onward the letters agree. K>=1 counts the
initial differing pair. Lag ell means plaintext time ell, so lag 1 is the first
output AFTER the first differing pair. It is not time 0. With distinct readers
the initial ciphertext fork is also exactly time 0. On the later joint tree,
additional branch events are explicitly included; K=1 at each event does NOT
mean that every pair differs only once.

Let C be the last observable lag, E_ell the equality indicator, and
T=min{ell>=1:E_ell=1}, with T=infinity if there is no return. Occupancy is
o_ell=Pr(E_ell=1 | C>=ell). The binned occupancy is the ratio of expected hit
counts to expected opportunities over that bin, not a mean of conditional
per-group ratios. The first-return risk is R_ell=1{C>=ell,T>=ell}; first event
is F_ell=1{C>=ell,T=ell}. Hazard h_ell=E F_ell/E R_ell when the denominator is
positive; pooled bin hazard is sum E F / sum E R. H=h_[5,8]/h_[1,4] is undefined
if either needed denominator vanishes or the early hazard is zero. Censoring
is included in these definitions; a source correlated with C must be conditioned
jointly, rather than silently treated as independent censoring.

K's marginal distribution alone is insufficient. One also needs the differing
letter-pair law, common-letter law, temporal dependence, and their relation to
K and the initial key. Below the general formulas include that source state.
The simpler geometric formula assumes a continuation probability q independent
of letters and state: Pr(K=k)=(1-q)q^(k-1). A natural-text K histogram is not a
proof of geometricity, and does not supply a natural letter-pair process.

## Exact transfer laws through lag 8 (and every finite horizon) — PROVED

Put Delta=D^-1 E for the second deck E. For current input pair (a,b),

    E_ell = 1{Delta(r_b)=r_a},
    Delta_next = U_a^-1 Delta U_b.

This follows by cancellation of D; it is independent of the initial label deck.
Immediately after the initial differing pair, Delta_1=U_a^-1 U_b. Write z for
the complete source state, including K if pre-drawn, and let P_ell(a,b,z'|z)
be its conditional transition law. Initialize mu_1(Delta,z) by the differing
fork law. At each ell=1,...,8:

    o_ell = sum mu_ell(Delta,z) P_ell(a,b,z'|z)
                       1{Delta(r_b)=r_a};
    mu_(ell+1)(U_a^-1 Delta U_b,z') += mu_ell(Delta,z) P_ell(a,b,z'|z).

These equations are exact finite sums; censor by restricting each reward and
mass to C>=ell, with C part of z when necessary. For hazard use an initially
identical unnormalized live measure nu instead of mu, record the return mass
f_ell, and propagate ONLY terms with unequal outputs. Its total pre-reward mass
s_ell is risk; h_ell=f_ell/s_ell. The killed measure, not the unconditional
first moment, is essential. This is a constructive exact expression for every
requested lag; it is not a promise of polynomial state space for hazard.

For iid source pairs independent of the current state, the occupancy-only
matrix H_ell(i,j)=Pr(Delta_ell(j)=i) has N^2 entries and obeys

    o_ell = sum P_ell(a,b) H_ell(r_a,r_b),
    H_next(i,j) = sum P_ell(a,b) H_ell(U_a(i),U_b(j)).

For a fixed K=k use distinct-pair kernel B through time k-1 and common-letter
kernel A thereafter, always rewarding before updating. Thus o_ell(k) is
the appropriate linear functional of B^(min(ell-1,k-1)) followed by
A^(max(0,ell-k)), initialized by the first B action. The source law for the
reward at ell is B if ell<k and A otherwise. Average these exact expressions
with Pr(K=k), including Pr(K>8) for the censored differing phase. The same
mixture applied to first-event and risk numerators, THEN divided, gives hazard;
averaging conditional hazards is generally wrong.

For geometric K retain separate divergent/shared H matrices. After the initial
fork the next phase is divergent with mass q, shared with mass 1-q. Reward each
phase with B/A. Update the shared matrix by A plus (1-q) times the B-updated
divergent matrix, and the divergent matrix by q times its B update. This is a
2N^2-state exact occupancy recursion. Augment full Delta for exact killed hazard.
A non-geometric K uses its age-dependent stop probability. For actual text
add its source state; substituting iid letters is a declared surrogate only.

## T1: a one-fork early-return floor — PROVED, conditional and sharp at zero

For a specified fork a!=b put V=U_a^-1 U_b and s=|supp(V)|. Under iid common
letters with probabilities pi_c define reader weights w_i=sum_{c:r_c=i}pi_c,
wmax=max_i w_i and v_i=1{V(i)=i}. Define M_ij=sum_c pi_c 1{U_c(i)=j}.
M is doubly stochastic. Conjugation on common inputs gives exactly

    o_ell = w^T M^(ell-1) v,  ell=1,...,8.

In particular o_1=sum_i w_i 1{V(i)=i}. At every subsequent lag the moved set
still has s sites, so o_ell >= max(0,1-s*wmax). Therefore

    o_[1,4] >= (o_1 + 3*max(0,1-s*wmax))/4.

The same inequality holds averaged over any fork distribution, conditioning on
the fork before averaging. With distinct uniform A readers the generic term
is max(0,1-s/A). If each U_a has support at most u, s<=2u; for U_a=S T_a it is
the supports of T_a, not of the usually full-support U_a, that give this bound.
For m transpositions in each T, s<=4m, regardless of cycle decomposition.
Cycle type determines the number of fixed points, but not which readers or
their common-action images hit them. Thus support/cycle type alone cannot
determine the early curve. The exact formula above uses this missing alignment.

Proof: common q sends Delta to U_q^-1 Delta U_q, hence its moved set to
U_q^-1 supp(Delta), preserving its cardinality. For every realization, at most
s reader weight of size wmax can lie in that set. Average and use the exact
first-lag value. The first-moment recurrence follows directly by substitution.
No strictly positive universal bound exists: the derangement construction
below has o_ell=0 at every shared lag. For an arbitrary source the reader law
must be its conditional law given the past; replace wmax by a valid uniform
conditional upper bound. No iid conclusion is asserted for natural text.

## T2: rising hazard with exact isomorph preservation — PROVED criterion

Let f_E,s_E be the sums of first-event mass and risk over lags1..4, and f_L,s_L
the corresponding sums over5..8. With f_E,s_E,s_L>0, H>1 iff

    f_L*s_E > f_E*s_L.

The transfer laws compute these four numbers exactly. For a time-homogeneous
shared-input killed kernel K, survival after ell steps is nu_1 K^ell 1;
h_ell=1-(nu_1 K^ell 1)/(nu_1 K^(ell-1)1). A quasi-stationary initial measure
has constant hazard. A fixed mixture of geometric survival laws has a
non-increasing hazard (successive change is minus the live-mixture variance
divided by positive survival). A fork-conditioned measure need be neither.
Stationary iid INPUTS do not imply a stationary or quasi-stationary live STATE.

Isomorph preservation imposes no further restriction on that inequality.
Indeed if E=sigma D, then E U_q=sigma D U_q and both emit sigma-related labels.
Thus every common right action preserves one fixed label map sigma, for all
common suffix words, even when the first-return hazard rises. The enumerator
will report the smallest positive-hazard H>1 witness in the declared finite
classes, using exact integer cross products. This verifies the criterion and
provides a COUNTEREXAMPLE to universal non-increasing hazard; no assertion of a
uniform rising hazard across all keys or all sources is made.

## T3: what can be decided from mechanism and natural K — partial / OPEN

The claim that isomorph invariance itself forces a positive early occupancy
floor is COUNTEREXAMPLE. At N=83 take F={0,2,...,80}, G=the other42 sites,
distinct readers r_a=2a, a<A<=30, S(i)=i+1 mod83, and let T_a rotate F and G
by a places independently. U_a=S T_a. All U_a(r_b) are odd, so no doubles.
For a!=b, U_a^-1 U_b=T_a^-1 T_b has no fixed sites (0<|a-b|<41,42).
Consequently every common-suffix output differs, for every word. Isomorphs
nevertheless survive exactly. This proves that mechanisms alone can suppress
all one-fork early returns, with K=1. For geometric K with continuation q,
the unconditional occupancy at any lag is at most q in this construction:
the event K=1 has probability1-q and zero reward, and other rewards are<=1.
Thus some geometric K laws also achieve <=1/36, without any long divergence.

For a pilot candidate allowing later returns, use the same S and readers but
rotate the first38 even and first38 odd sites by a, fixing sites76..82.
Every different fork has support76 and exactly7 fixed points. For K=1,
o_1=o_2=0: readers and their images under any U_q are in the active rails.
Later reader images can enter the seven-site fixed corridor. Unlike a source
delay, this two-tick hard floor is supplied by the action geometry. Exact
curves, rather than a stationary approximation7/83, will be checked. This is
the sole new N83 pilot candidate, frozen without reading natural K or pilots.

Whether a right-action set achieves BOTH published early-bin ceilings under
the measured natural-K surrogate AND S2 in[45,95] remains OPEN until the pilot;
if this candidate fails, that does not prove that no other action set works.
The universal statements SOURCE_REQUIRED and IMPOSSIBLE require optimization
over all permitted keys/sources, not an exhaustive N7-N9 subclass or a failed
N83 candidate. Natural K alone leaves T3 underdetermined even in principle:
two differing-pair laws can select identical-action letters versus distinct
actions while sharing exactly the same K. These yield identity versus moved
relative permutations. Pair identities and source memory must be specified.
There is accordingly no universal k* identifiable from the supplied counts.
The single-fork derangement witness already makes any claimed universal
necessary k*>1 false. A candidate-specific empirical k* is not a family bound.

Stage-1 gate: T1 PROVED; T2 PROVED (finite witness follows in Stage2);
T3 COUNTEREXAMPLE to a source-only necessity, OPEN for the natural-K joint
and S2 conjunction. They are not all OPEN, so Stage2 is authorized.
