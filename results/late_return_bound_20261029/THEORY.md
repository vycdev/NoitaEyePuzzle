# Exact identities and the scope of a monotonicity theorem

Conventions: N sites, decks D:site->physical label, composition fg(x)=f(g(x)).
For a fixed key kappa let r_a be the injective reader, T_a the fixed letter
permutation, and U_a=S T_a. Emit D(r_a), then D'=D U_a. Actions and reader
banks are sampled once per key. A distribution of fresh actions at every
occurrence is a different model. Finite support m for T_a, an ordered product
of m transpositions (support at most 2m), and the TC two-class constructor
are restrictions of this fixed-key class. They do not change the identities.

## The exact return functional

Let d be the first differing input position, with a common reset and common
prefix. Injective readers imply that this is the first differing ciphertext
position. Define Delta_ell immediately before emission d+ell, ell>=1.

    Delta_1 = U_(a_d)^(-1) U_(b_d)
    e(Delta,a,b) = 1{Delta(r_b)=r_a}
    Delta_(ell+1) = U_(a_ell)^(-1) Delta_ell U_(b_ell)
    h(ell) = E_(kappa, complete source history)[e(Delta_ell,a_ell,b_ell)].

These h are equality occupancies, including returns after earlier returns.
They are NOT first-return survival hazards. A true first-return hazard is
P(e_ell=1 | e_1=...=e_(ell-1)=0), which requires a killed transfer operator.

For a finite source state z with transition probabilities P_z(a,b,z'), keep
the joint mass mu_ell(kappa,Delta,z). Then

    h(ell) = sum mu_ell(kappa,Delta,z) P_z(a,b,z') e(Delta,a,b),
    mu_(ell+1)(kappa,U_a^-1 Delta U_b,z') += mu_ell(...) P_z(a,b,z').

Time-dependent and history-dependent kernels use the corresponding lifted
state, including the full finite public-source random tape if necessary.
This is an exact transfer operator. A deterministic source path is a
delta-mass special case. Keeping kappa in the state is essential: averaging
actions first incorrectly resamples quenched key entries on each use.

For a general reader-bank law pi_a, average the indicator over the JOINT
key-conditioned bank distribution. If fresh reader choices are independent,
the emission factor is sum_(x,y) pi_a(x) pi_b(y) 1{Delta(y)=x}. For a static
keyed bank, its conditional joint law with Delta must be retained. In
particular a=b uses the same quenched reader, not independent draws. Marginal
pi_a, marginal laws of T_a, and one-time letter-pair probabilities are not
sufficient statistics for h. Dependence between letters, repeated actions,
bank/action legality conditioning, and the shared S all matter.

S0 is exactly the step121 TB3 source: step88 arm A (the pinned public-book
natural source, mandatory fork tree and planted phrases) followed by the
three-character child edit at every fork and whole-plan opening-tree
rejection. S-ind replaces the continuations after a fork by independent
draws from a declared source distribution. Independence of the two streams
does not remove memory within either stream. If both streams are iid with
letter frequencies p, P_z(a,b)=p_a p_b and z can be omitted; q=sum p_a^2.
The actual S0 generator cannot be replaced by its agreement probabilities.

## Concentration is a two-event collision functional

Let W_it=U_(a_i0)...U_(a_i,t-1), and X_it=W_it(r_(a_it)). Every output is
D0(X_it). Uniform or nonuniform label naming of the initial permutation
does not affect any collision. On the post-opening events used in b, define
n_i=L_i-OPEN_i, M=sum n_i (=876 in the nine-body framing), and
K_ef=P(X_e=X_f) for EVERY ordered pair of events, including different times.
Then exactly, including finite-sample diagonal contributions,

    E b = (N/M) sum_(e,f) K_ef - M,
    E C6 = (2/M) sum_(i<j) [N sum_(s,t in i,j) K_(is,jt) - n_i n_j].

The corresponding pathwise identities hold before expectation. b/C6 are
not determined by a one-time return curve or a single-site stationary
measure: they require two-event correlations, including common-key coupling.
Ratios require care: the pooled objective L/E S2, E[L/S2], and a median
packet ratio differ. This task uses the ratio of expected counts, with
L=sum_(ell17..32) E C_ell, E S2>=40. Slope is the specified four-bin weighted
log-rate slope applied to expected counts (half-count .5 convention).

## What monotonicity CAN be proved

Suppose for every tick (1) readers are injective, (2) conditional on the
current letters the relative permutation is uniform on a fixed conjugacy
class with fN fixed sites, independent of the reader bank, (3) that same f
applies at every tick, and (4) f>=1/N. Let q_ell=P(a_ell=b_ell). A uniform
conjugacy class fixes a given site with probability f, and maps any specified
different site to it with probability u=(1-f)/(N-1). Consequently

    h_ell = u + (f-u) q_ell.

If q is non-increasing, h is non-increasing. More generally, if the true
conditional law differs from this ideal by total variation at most
epsilon_ell (averaged over current letters/bank), then

    h_(ell+1)-h_ell <= (f-u)(q_(ell+1)-q_ell)
                           + epsilon_ell + epsilon_(ell+1).

This is an explicit error theorem, not a claim that epsilon is small for
TB3 or S0. A varying class/fixed-site fraction needs another error term;
unequal inputs can change cycle type and support. For f<1/N even the ideal
coefficient is negative and decreasing agreement can increase return.

For iid SHARED letters with fixed probabilities p, Delta only conjugates.
Set v(x)=1{Delta_1(x)=x}, w(x)=sum p_a 1{r_a=x}, and
M[x,y]=sum p_a 1{U_a(x)=y}. Then h_ell=w^T M^(ell-1) v. Each U_a is a
permutation, so M is doubly stochastic. On an irreducible aperiodic component
it mixes to the uniform fixed-site fraction. Without aperiodicity only the
Cesaro limit is guaranteed. Neither double stochasticity nor mixing proves
monotonicity. For a known contraction bound
||M^t-P|| <= C rho^t, |h_ell-w^T P v| <= ||w|| ||v|| C rho^(ell-1).
This bounds upward differences by the sum of adjacent errors. A sufficient
stronger condition for exact monotonicity is symmetric positive-semidefinite
M and w proportional to v: all spectral coefficients are nonnegative and
all eigenvalues lie in [0,1]. Ordinary reader laws need not have this form.

## Explicit legal refutation

N=4; readers r_0=0,r_1=1; D0=identity;
U0=[1,2,0,3], U1=[0,2,1,3]. Both are legal for all next letters:
U_a({0,1}) excludes r_a. Start two words with a common 0, fork as (0,1),
and then use shared 0 forever. The fork cancels the prefix and gives
Delta_1=U0^-1 U1=[2,1,0,3]. The subsequent return curve is
0,1,0,0,1,0,..., while q_ell=1 at every continuation tick. No state memory,
online repair, fitted Eye key, or fresh-per-tick random action is involved.
The example embeds unchanged in N=5,6 and N=83 by fixing unused sites.
It is periodic and its reader initially lies in the moved support. Thus the
unqualified early-return statement is false. It says nothing by itself
about the fixed S0 optimum or a full Eye-compatible construction.

## Exhaustive verification contract

finite.cpp exhausts N=4,5,6: all physical deck pairs and every reader pair;
all Delta,U_a,U_b triples (normalizing the left deck by a common physical
label renaming); all shared conjugations/cycle types; all legal binary keys
for readers0,1 and their 2N-tick post-fork curves; all triples of four-tick
binary words for the concentration identities; every Delta and reader
against every binary shared word through length6 for the iid matrix law.
Every integer equality requires zero disagreements. Small rational scripts
separately verify the exchangeable formula, error example, source-history
nonidentifiability and linear-fractional relaxation certificates.
