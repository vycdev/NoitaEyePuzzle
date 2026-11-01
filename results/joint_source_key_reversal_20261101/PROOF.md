# Joint source and persistent-key reversal contract — paper first, step833

This is an assumption theorem, not a source prior or a passive bridge. It is
derived here from a bijection of complete paths; finite calculations below are
corroboration only. No actual cipher input is needed.

## 1. Full conditional path contract, including the unobserved endpoint

For each once-drawn, conserved key k, let S_k be finite and U^k_a:S_k->S_k
be bijections. A source word a=(a1,...,an) has its **full** conditional law
q^k_n(a). Conditional initialization may depend on the entire word:
r^k_n(x0|a). Write x_i=U^k_ai(x_(i-1)), F^k_a=U^k_an ... U^k_a1,
and M_n(k,a,x0)=w_k q^k_n(a) r^k_n(x0|a). This includes n=0.
All masses can be zero. Conditional distributions on zero source events can
be assigned arbitrarily; it is their product in M, not a division, that matters.

Retain a key involution k->bar k, a letter involution a->a*, and bijections
theta_k:S_k->S_bar k with theta_bar k theta_k=id. Assume

    U^(bar k)_(a*) = theta_k (U^k_a)^(-1) theta_k^(-1).             (A)

In particular, with unchanged key and physical state coordinates, inverse
pairing means exactly U^k_(a*)=(U^k_a)^(-1). Mere invertibility is insufficient.
Define a^R*=(an*,...,a1*). The complete path transformation is

    T(k,a,x0,...,xn)=(bar k,a^R*,theta_k xn,...,theta_k x0).

It is an involutive bijection on the finite physical path set, by (A).
Require, for every n,k,a,x0, the **joint boundary/source/key condition**

    w_k q^k_n(a) r^k_n(x0|a)
      = w_bar k q^(bar k)_n(a^R*) r^(bar k)_n(theta_k xn|a^R*).    (B)

The right initialization is evaluated at the transformed **final** state xn,
not at x0. Thus neither a reset nor its endpoint may silently be discarded.
The forward endpoint conditional law is (F^k_a)_*r^k_n(.|a); the reverse
experiment's prescribed initial law is r^(bar k)_n(.|a^R*). Equation (B)
specifies their weighted relationship point by point. On summing, the reverse
endpoint law is theta_* of the forward initial law, while the reverse initial
law is theta_* of the forward endpoint law, at the full joint (key,word) level.
An arbitrary pushforward endpoint need not be the stated reset distribution.

Use an unchanged state reader g_k at every observed state. Boundary-inclusive
emission is (g_k(x0),...,g_k(xn)): n actions, n+1 observations. If
g_bar k(theta_k x)=tau(g_k(x)), for an output involution tau, then (A),(B)
give invariance under **tau followed by reversal** of every finite emitted
boundary word. Ordinary reversal uses tau=id. If no output tau factors through
g, compare instead with the explicitly transformed reader
g^T_bar k(z)=g_k(theta_k^(-1)z); an ordinary same-reader conclusion is unavailable.

Proof: (A) makes each reversed edge legal; applying T twice restores every
coordinate, including both endpoints and the key. Equation (B) preserves its
mass. The reader condition maps each full emission fiber onto the transformed
reverse fiber. Sum equal path masses over the fiber, including zero masses.
There is no cancellation argument, one-step averaging, division by support
mass, hidden Markov assumption, or removal of xn in this proof.

For the operational **pre-update** convention with n letters, emit x0,...,
x_(n-1), including epsilon for n=0, and still retain xn in the path law.
T relates this to the reversed **post-update** convention x1,...,xn. These
two experiments are not generally identical. A separate stationarity or
consistent-prefix argument is required to obtain ordinary pre/pre reversal.
Directed edge emission e_k(x,y) transforms to
e^T_bar k(z,z')=e_k(theta_k^(-1)z',theta_k^(-1)z); it is not automatically even.

## 2. Useful supplied sufficient conditions

With bar k=k and theta=id, it suffices, separately for every occupied key, that
(i) the entire source family satisfies q^k_n(a)=q^k_n(a^R*) for all n;
(ii) x0 has a key-conditioned probability rho_k independent of the entire
source word, at every horizon; and (iii) rho_k(U^k_a x)=rho_k(x) for every a,x.
Together with exact inverse pairing, these imply (B): rho_k(xn)=rho_k(x0).
Uniform rho_k always has (iii); uniformity alone supplies neither (i) nor (A).
The endpoint law conditional on every word is then rho_k, as is the start law.
For a projectively consistent stationary source family, every time-shifted
source block has the same law, and x_t remains rho_k independent of that
entire source realization. The source/state process is stationary. Hence
pre- and post-update n-word laws agree, and the operational pre reader has
ordinary reversal symmetry. Equivalently pre n uses the reversible
boundary law of its first n-1 actions, after summing the last source letter.
This argument explicitly pays for the unobserved last action and endpoint.

For a finite first-order Markov source with nu and T, the following finite
checks suffice: T stochastic, nu a probability, nu T=nu,
nu_(a*)=nu_a, and

    nu_a T_ab = nu_(b*) T_(b*,a*)  for every a,b.                 (C)

Then q_n=nu_(a1) product T_(ai,a(i+1)) is star-reverse invariant for all n.
Inductively move nu through each adjacent factor using (C); star invariance
identifies the next nu, and scalar factors commute. This multiplication-only
proof includes zero nu, zero edges, disconnected/reducible and periodic
sources. No irreducibility, aperiodicity or strictly positive support is
assumed. The n=0 law is one. For ordinary letter reversal rather than
star-reversal, replace star by identity throughout. A reversible binary
source is not necessarily invariant under the additional letter swap:
biased iid letters violate that extra condition.

Finite state-rho invariance and (C) are checkable sufficient premises for
this factorized construction, not necessary conditions for observed symmetry.
More general correlated sources must supply their full q_n identity or an
appropriate finite presentation proving it. Merely matching letter marginals,
pair counts, or a source's ordinary reversibility does not suffice.

Key/state involutions can also be retained in this sufficient specialization:
pair complete conditional source laws with their bar-key laws, require the
weighted source relation w_k q^k_n=w_bar k q^(bar k)_n(reverse-star), and
rho_bar k(theta_k x)=rho_k(x), with action-invariant rho_k. This proves (B).
Alternatively (B) itself allows correlated key/source/reset laws without
factorization. A once-drawn key is never replaced by a resampled one here.
An arbitrary fixed mixture of per-key ordinary-reversible complete path laws
is reversible. A mixture paired by bar k also works if its weights obey (B).
The identity sum w_k P_k^n=(sum w_k P_k)^n is generally false: a persistent
key conserves a coordinate across all edges. Check the complete conditional
path law, not its averaged one-step matrix.

## 3. Necessity and observation limits

(B) is necessary and sufficient for invariance of the fully labelled physical
path measure under this specified T, once (A) defines a legal path bijection.
It is only sufficient for a projected emission law. Noninjective readers can
hide every violated premise, including with a constant reader. Even an
injective state reader does not identify hidden action labels or a persistent
key if different labels/keys produce the same path. To infer (B) from output
symmetry requires observation injective on the **complete labelled path**, or
an independently proved identification of those labels/keys and both endpoints.
No converse for a short finite-word census, generic encoder class, or finite
ciphertext is claimed. Failing a sufficient premise predicts no asymmetry.

## 4. Actual finite shared-shuffle/deck instance

Let S contain all six arrangements D of three distinct cards at three sites.
Read the card at fixed site0, or its indicator/parity. Compose site maps as
(p q)(i)=p(q(i)). Choose a once-drawn fixed shuffle Q=(01), input swaps
T0=(12), T1=(02), and update D' = D compose Q compose T_a. Thus site actions
f0=Q T0 and f1=Q T1 are inverse three-cycles; U1=U0^-1 on the full six-deck
state space. This is an actual persistent shared-shuffle update, not a
state-transition average. Uniform initial deck, independent of the entire
stationary fair/sticky/alternating source, meets the contract. The literal
fixture uses sticky T with diagonal3/4 and uniform initial source letter.
Its endpoint is again uniform over all six decks, even conditional on a word.

This example supplies highly restrictive inverse-paired input swaps and the
reset/source law. Generic shared-shuffle D<-D Q T_a need not obey
Q T_(a*)=T_a^-1 Q^-1; different read sites tied to the current input are not
the unchanged state reader used here. Fixed authored decks are not uniform
stationary resets. Natural correlated language need not satisfy (C), especially
under an artificial letter involution. No independently motivated source prior,
key prior, reset mechanism, reader framing, or passive bridge has been obtained.

## 5. Increment beyond step830 and finite boundary recipes

This is not a new general projection theorem beyond known reversible-path
projection. It adds a checkable labelled-action **sufficient contract** for
correlated sources and conserved keys, including endpoints and physical
involutions; it does not assert that the augmented chain obeys ordinary detailed
balance. For example a deterministic alternating letter source can require a
source-phase transformation, while a driven action path still satisfies (B).
The proof applies directly to arbitrary finite-word source laws rather than
silently declaring the state-only process Markov. It cannot exclude any
surviving Eye family without independently supplying these missing premises
and an observable-law bridge. No Eye statistic, likelihood, family-weight
movement, recovered bit, gate exercise or natural-source validation follows.

The eight literal recipes in recipes.py include biased source, invisible biased
source, nonstationary reset, source/key dependence, physical odd-state reversal,
directed edge reversal, persistent-key average trap, and the six-deck example.
Boundary state observations retain four emitted symbols at horizon3, so genuine
asymmetry need not be forced into pair/triple marginals. Legal naming, transformed
odd-state and transposed-edge companions are positive consistency checks, not
null-sensitivity credit. Actual failure of a supplied premise is reported as
NO_CONTRACT, even if its finite output happens to be reversible.
