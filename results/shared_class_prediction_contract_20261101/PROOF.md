# Quantified algebra (frozen before computation)

Write composition PQ=P o Q, (PQ)(i)=P(Q(i)). For a word w let
P(w)=S[g(w0)]...S[g(w_last)], P(empty)=I. Induction gives the incoming deck
D0 P(w[:t]) and output z_t=D0(P(w[:t])(r[w_t])). This is forward composition,
not inverse motion of a labelled card. The supplied-key decoder compares the
current ciphertext to all A distinct current readouts, emits the unique matching
letter or rejects, and applies its class update. Induction proves exact replay;
there is no claim to recover a key or plaintext without it.

## Necessary AND sufficient no-double condition, including reset reachability

Let R={r[a]} and R_c={r[a]:g(a)=c}, with sizes A,n_c. For consecutive a,b
from ANY reachable incoming permutation D, equality is exactly
D(r[a])=D(S_c(r[b])) iff r[a]=S_c(r[b]), c=g(a). Thus
S_c(R) intersect R_c=empty for c=0,1 is sufficient at every time. It is necessary
even if the only assumed reachable deck is the reset: if it fails choose a,b
witnessing it and start the legal plaintext word ab directly at D0. That word
has an adjacent double. No transitivity/full-state reachability assumption is
needed. Restricting source pairs would change necessity; this contract allows
all words independently of the later source-relation test domain.

For each c a permutation must inject A read sites into N-n_c allowed targets.
It exists iff N>=A+n_c. Choose any such injection and extend arbitrarily to a
bijection on the remaining N-A sites; this proves sufficiency, including equality
at the boundary. With both onto classes the exact nonempty domain is
A>=2, 1<=n0,n1, n0+n1=A, N>=A+max(n0,n1). Some partition exists iff
N>=A+ceil(A/2); possible n0 range is max(1,2A-N)..min(A-1,N-A).
For83/A27 or30 EVERY surjective two-class map is legalizable (threshold at most
53 or59). This says nothing about authentic EN27/FI30 class membership.
The old36-symbol three-class tables are historical controls only.

The number of legal S_c for fixed r,g is
K_c=(N-n_c)_A * (N-A)!, where (m)_A=m!/(m-A)!.
This counts ordered allowed images on R and every completion, without omissions.

## Full trace obligations and timing

For ANY two words x,y and clocks t,u, common named outputs are equal iff
P(x[:t])(r[x_t])=P(y[:u])(r[y_u]). This equation retains all clock information;
neither equal literal letters alone nor an unspecified offset cancels P.

SchemaI: equal class histories imply identical P at corresponding t, hence
z_t=z'_t iff x_t=y_t. Every unequal within-class letter gives a different
readout but leaves the next decks equal. With independent naming lambda,mu,
this becomes equality only AFTER an unknown common label correspondence
mu o lambda^-1 is supplied. It does not by itself fix the within-body equality
partition at different times, since the P_t differ. H1 need not hold.

SchemaII: U=P(p)S[g(a)], V=P(q)S[g(b)], W_j=P(s[:j]). The suffix outputs at
t=|p|+1+j, u=|q|+1+j obey
z_t=D0 U W_j(r[s_j]), z'_u=D0 V W_j(r[s_j]). Thus z'_u=f(z_t) with the SINGLE
permutation f=D0 V U^-1 D0^-1, independent of j. With independently named bodies,
the correspondence is mu f lambda^-1. Therefore EVERY pair of suffix clocks
j,k satisfies (z_j=z_k) iff (z'_j=z'_k), including empty/one-symbol suffixes.
This is exactly old198/common-right-action covariance, not a new prediction;
490's recurrence is not being rediscovered. It says nothing about the fork
readout or arbitrary preceding prefixes. Literal matching of suffixes is possible
or impossible depending on the key; unequal whole decks never merge under a
common continuation, but unvisited coordinates need not be observed.

In general, two finite aligned traces admit one injective output correspondence
iff their full within-trace equality partitions coincide: necessity follows
from injectivity; sufficiency defines the map on used labels and extends it to
a permutation of N labels. This is ciphertext-observable AFTER a span/offset is
declared. The source schema, unknown g/r/actions, and the assertion that spans
are literal copies are not ciphertext-observable. Arbitrary independent naming
preserves partitions/isomorphs but changes cross-body literal-equality masks.

## Constructive obstruction at native sizes; no extrapolation from tiny frequencies

For every A>=2, N>=2A+1 and EVERY surjective g, let r[a]=a. Let T swap i with
A+i for every i<A and fix the remaining sites. Set S0=S1=T. It is legal for
every class because T(R) is disjoint from ALL R. At sources aaa versus baa,
a!=b, outputs are (a,A+a,a) and (b,A+a,a). Their full traces (and fork+suffix)
are NOT isomorphic: ABA versus ABC. Suffixes match exactly forever under any
common literal continuation after that fork, regardless of whether g(a)=g(b).
If N>=2A+2 the two shuffles can be made distinct by additionally swapping the
two spare sites in S1 only. All read paths remain in the invariant2A bank, so
the same statement holds although full post-fork decks differ for a class fork.

Replace T's a<->A+a swap by the3-cycle a->A+a->2A->a, retaining other swaps.
Use this T' for both classes. No-double is still legal. Now aaa and baa output
(a,A+a,2A) and (b,A+a,2A), both ABC, so full isomorphism DOES hold for the
SAME source pair and g. Thus stronger isomorph/non-isomorph claims cannot be
key-uniform for this fixed pair. If g(a)=g(b) this refutes H1 (available when a
class has>=2 letters); if classes differ it refutes H2. Both cases exist in all
surjective native27/30 maps, with the within-class pair chosen in a nonsingleton
class.83>=2A+2 for both A. Literal traces here are proofs by construction, not
a sampled native experiment. The shuffled common suffix always preserves the
copied-block equality partition, which is exactly the historical obligation.

H3 counterconstruction: N>=2A+2, common T as above, choose different-class
a,b. Set S[g(a)]=T, and S[g(b)]=T composed on the right with a transposition of
two reader indices i!=j. Both send R outside R and are legal. With empty p,q
and suffix i, left suffix is A+i, right is A+j: different. Equal-shuffle T gives
matching suffixes for the same relation. No arbitrary output-name null is used.

These witnesses refute ONLY H1/H2/H3 or any universal claim forcing one of
those outcomes for these fixed pairs. They do NOT prove that all conceivable
family invariants disappear after existential elimination of latent classes.
No general realization theorem over all no-double traces is asserted. The
appropriate scoped result if no additional theorem is proved is
NO_NONTRIVIAL_PREDICTION_READY, with old source-conditional baselines retained.

## Nominal description length versus unproved recoverable entropy

Fixed class sizes(n0,n1) and named letters/classes: legal key tuples number
N! * (N)_A * binom(A,n0) * K0*K1. Nominal ideal code bits are the log2 factors:
reset/output-label arrangement log2 N! (counted ONCE), reads log2(N)_A,
class assignment log2 binom(A,n0), and two shuffle terms log2 K_c.
If sizes are not fixed, sum binom(A,n0)K0K1 over n0=1..A-1 rather than using a
favorable class prior; unconstrained class field alone has log2(2^A-2) bits.
For an external alphabet of M names replace the label arrangement by(M)_N;
this task uses M=N. Additional independent output naming can be described with
log2 N! per body but is nuisance metadata, NOT an additional reset or recovered
key field. These are nominal combinatorial description lengths, not entropy of
an identifiable statistical model, prior, recovery cost or removed-bit claim.

Proved symmetries only: swapping both class names and their S tables preserves
outputs (free twofold action on onto g). Position-coordinate change h gives
r'=h^-1 r, S'_c=h^-1 S_c h, D0'=D0 h, preserving named traces. On full key tuples
this is free because D0 h=D0 forces h=I; its orbit size is N!. Global output
renaming lambda sends D0 to lambda D0 and preserves all within-body equality
and aligned isomorphism estimands. Choosing lambda=D0^-1 fixes D0=I, legitimizing
the tiny-domain restriction for those estimands. Cross-body named equality is
also preserved under this ONE common renaming; independent renaming need not.
We do not combine these quotient factors as independent entropy reductions:
joint stabilizers and unobserved-action ambiguity have not been counted.
