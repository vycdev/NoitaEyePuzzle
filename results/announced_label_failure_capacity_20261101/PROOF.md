# Announced fixed-mask capacity: paper before computation

Start 2026-11-01T17:25:07Z. This paper addresses Take1035 / 838-U5 only.
No Eye inputs, source populations, fitted keys, tag repair, step842 outputs or
step843 outputs are used. One author; algorithmic checks are not human independence.

Fix a finite labelled set Q={0,...,N-1}, a PUBLIC fixed subset F announced before
encoding, C=Q\F, M=|C|, and a supplied predecessor/reset p in C. The source is
the unrestricted free monoid on {0,...,A-1}, A>=1. A deterministic causal encoder
emits exactly one label of C per source letter, immediately. At EVERY reachable
history its next-letter map is injective and cannot emit its previous output
(the supplied p at the empty history). Universal means every source continuation,
not sampled natural text. State can otherwise be arbitrary, even unbounded.

At the reset at most M-1 outputs are available. At every subsequently reachable
history the same count applies because its last output lies in C. The pigeonhole
principle therefore requires A<=M-1 for a nonempty operation. Finite stopping at
a supplied positive length does not change this: every nonterminal history still
has all A next-letter branches. A terminal history has no next-step obligation.
Epsilon alone needs no transition, is always its own inverse, and does not prove
positive-length feasibility. If M=0 there is NO LEGAL RESET under this contract,
even for an externally empty body; the abstract empty string still exists but
there is no configured encoder. M=1 admits a reset and epsilon but no nonempty
operation for A>=1. A=1 is feasible exactly when M>=2. If N=0 the same no-reset
case applies; the experiments use positive N only. A=0 is outside the source
contract; a legal ZERO trace catalogue control is an empty collection, not A=0.

Sharp construction: supply the increasing cyclic order C[0],...,C[M-1]. Keep
current coordinate i=rank_C(p). On letter a emit C[j] where j=(i+1+a) mod M,
and enter j. For 0<=a<A<=M-1, offsets 1,...,A are distinct nonzero residues;
thus outputs are locally injective, allowed, and different from the predecessor.
Given next label y, reject if y is outside C; otherwise d=(rank_C(y)-i) mod M.
Accept this step iff 1<=d<=A, recover a=d-1 and enter rank_C(y). Induction gives
exact left inverse and exact re-encryption of every accepted wire. Invalid wire
rejection is partial inversion, not correction. Fixed external length/body/reset
framing is supplied; there is no delimiter, trailer or automatic resynchronization.

Shared openings: identical source prefixes with the same supplied rule/reset
produce identical output prefixes by deterministic induction. For any copied
source block b, of ANY finite length, entering coordinates i and k give coordinate
sequences j_t=i+sum_{s<=t}(1+b_s) and j'_t=j_t+(k-i), modulo M. Thus the SINGLE
translation tau_d(C[x])=C[(x+d) mod M] maps every output in the first block to
the corresponding output in the second. It preserves AND reflects every equality
among arbitrary positions, not just adjacent positions. Extend tau_d to all Q
by fixing each member of F (or any consistently supplied permutation of F).
This is a permutation of Q, preserving F as a set. Length0 has empty partition
and length1 a singleton. Repeated/all-distinct source letters need no assumption;
equal source letters do not in general mean equal emitted labels. Literal equality
of blocks under DIFFERENT entering coordinates is not asserted. Whole-rule
relabelling pi transforms Q names, F, C's supplied ORDER and p together; numerical
sorting after relabelling instead of transporting order defines another rule.

For any fixed locally injective encoder under the hypotheses, A>=2 implies at
most one next letter can emit a chosen z in C. Choose another at each history.
This gives every finite avoiding length and an infinite avoiding source (finite
alphabet, e.g. choose the least admissible alternative). No finite-state,
stationarity or probability assumption is needed. If p=z this concerns emitted
body labels, not the supplied predecessor. For A=1 the choice argument fails:
in this construction the sole source emits consecutive cyclic coordinates, so
every allowed label is hit within M outputs; a DIFFERENT legal A1 encoder can
alternate two allowed labels and avoid a third when M>=3. For M=2 its no-repeat
single-input trajectory must alternate and visit both; arbitrary finite stopping,
including epsilon, still gives no guaranteed coverage. For M<=1 no positive
operation exists. These qualifications refute an unrestricted A1 avoidance claim.

If F is nonempty, no body can cover all N labels because every forbidden label
has occurrence count zero. This is an announced channel restriction, not evidence
that any observed 83-label messages suffered failed symbols. It explains neither
mod101 nor actual Eye failures. No stationary-flatness or natural-source claim.

Price the contract: a prospectively fixed public F has zero SELECTION bits;
if chosen secretly among size-f masks it costs log2 binom(N,f) bits (exact integer
choice count retained). Increasing identity order is a public convention; an
arbitrary supplied secret cyclic ordering costs at most log2(M!) as a full linear
order description, with cyclic/reset gauge possible ONLY if explicitly quotiented.
An arbitrary global naming costs log2(N!) absent a specified quotient; source
naming costs log2(A!) if chosen. Do not add a naming cost twice to an already
named order. A supplied reset has M possible values, log2 M description bits,
zero selection bits when prospectively fixed. State is M possible current
coordinates, ceil(log2 M) storage bits, not M independent secret parameters.
External framing, length and reset availability are real side information, not
free in-band delimiters. One emitted label carries log2 A source-choice bits;
the local wire ceiling is log2(M-1), not log2 N. Counts, not floating rounding,
certify capacity; descriptive bit costs use logarithms only for presentation.

Announced avoidance gives NO unknown-error correction: at the final step two
different legal input branches (A>=2) yield wires differing in one legal label;
a substitution can turn one into the other with an exact accepted inverse.
For A1 there is only one source per length, a degenerate statement that supplies
no general error-correcting rate. Unexpected substitutions, deletions and failed
outputs during transmission require a new received-space/error contract.

A time-varying F_t is outside this theorem. A public schedule, timing, reset
legality and state/description costs must first be supplied. With previous label
r_t the pointwise available count is |Q\F_t|-1 if r_t remains allowed, otherwise
|Q\F_t|; this necessary count alone is not a complete covariance/sufficiency
theorem. Never fit such a schedule as hidden free state in this result.

The theorem is SHARP_FIXED_MASK_CAPACITY only if all frozen controls, full pilot,
empty rebuild and complete-report consumer pass. Exhaustive finite checks
corroborate the construction; this general proof supplies the universal scope.
