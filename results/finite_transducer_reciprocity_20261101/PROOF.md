# Exact finite source-transducer reciprocity (paper first, step850)

Paper start 2026-11-01T19:04:47Z. This proof precedes execution of scientific
tables. One author; synthetic deterministic transducers only.

Let Q be a nonempty finite state set, A a nonempty finite alphabet, q0 a
reset, pi_q a permutation of A, and delta:Q x A -> Q arbitrary. On source a,
emit b=pi_q(a), then replace q by delta(q,a). Reset is used separately for
each application. T_q maps all finite words, including epsilon, from state q;
T=T_q0. Letter-to-letter timing and finite stopping are fixed.

## Composition theorem and finite certificates

On states (q,r) in Q x Q, start (q0,q0). An input a emits

    b=pi_q(a), c=pi_r(b),
    (q,r) -> (delta(q,a), delta(r,b)).

Induction on prefix length proves this is exactly the physical source
composition T(T(x)), not path reversal. T squared is the identity on EVERY
finite source iff every edge out of a reachable pair emits c=a. Necessity:
follow a source prefix reaching the edge; if some earlier symbol already
disagreed, that prefix is a counterexample, otherwise this edge gives one.
Sufficiency follows coordinate by coordinate. Epsilon always agrees.

A YES certificate is a finite set R containing (q0,q0), closed under every
letter successor, with c=a on every outgoing edge. These finite checks alone
prove the universal assertion. The canonical certificate is the exact reachable
set with every labelled edge, plus the complementary unreachable pairs. A NO
certificate is a source word with a full chronological first and second pass
showing a mismatch. Breadth-first search with ascending letters gives the
shortest, lexicographically first shortest counterexample. Preserve BFS parents
and all predecessor-depth edges to certify minimality (or independently repeat
BFS); an arbitrary disagreeing word alone proves NO but not shortestness.

If the shortest word has length L, all its proper-prefix edges agree. Its L
pre-final prefix pairs (depths 0 through L-1) are distinct: deleting a loop
would produce a shorter disagreeing word. Consequently 1 <= L <= |Q|^2.
The same argument gives L <= |R| for the reachable composition set R.
The final edge, rather than its destination, is the failing event. No witness
has length zero; a one-state non-involution can fail on a single edge. A BFS
may inspect all |Q|^2|A| edges to certify YES. No sharp-attainability claim is
made. The bound permits a third tiny oracle over all words through |Q|^2.

## Separate inverse construction and equivalence algorithm

Define an inverse Mealy machine I on a separate copy of Q: on transformed
input b in state q, recover a=pi_q^-1(b), emit a, then update delta(q,a).
Induction proves I_q(T_q(x))=x and T_q(I_q(y))=y on every finite word.
Updating from b instead of recovered a is generally wrong. Thus T is
reciprocal iff T_q0=I_q0 as entire functions. This supplies algorithm B:
construct all inverse tables, compute the greatest output-preserving
bisimulation between original and inverse states by product refinement,
and test the reset pair. A refinement failure can be followed recursively
to a shortest separating input y; x=I_q0(y) is a source counterexample.
For canonical source order, B may choose among all shortest separating y
the recovered x that is lexicographically first. B never needs A's pair graph.

The inverse-equivalence product takes input a simultaneously to T and I;
its successors are (delta(q,a),delta(r,pi_r^-1(a))). This differs from the
composition graph above. Equality T=I and the bijection T justify their
equivalent decisions; identical state trajectories are not required.

## Observable qualification, not raw-state necessity

Two states are observably equivalent when their ENTIRE residual source
functions T_q and T_r agree, equivalently their output tables and recursively
their successors agree in the greatest Mealy bisimulation. Raw distinct state
names can be redundant. Under locally involutive pi, the condition
delta(q,a)=delta(q,pi_q(a)) on reachable states is sufficient by aligned
induction. Equality may be replaced by observable equivalence, since the
observable quotient has well-defined transitions and output tables. Neither
raw state equality nor that sufficient test is asserted necessary in general.
The exact residual relation for reciprocity is instead T_r=I_q at every
reachable COMPOSITION pair. This is inverse equality, not generally T_r=T_q.
Full-function equality, trajectory equality and key-description equality are
three different assertions. No tiny enumeration establishes a converse.

## Sealed fixture tables, before outcomes

Alphabet {0,1,2}. States are listed in reset-first order. All unspecified
extra letters in native embeddings are fixed by every pi.

* GOOD: Q={0,1}, reset0, pi0=(0,1,2), pi1=(1,0,2).
  delta(s,a)=s xor [a>=2]. Native extra letters ALSO toggle.
* BAD: same pi/reset, delta(s,a)=[a=1]. Native extra letters set state0.
* REDUNDANT: Q={0,1}, reset0, both pi identity, delta(s,a)=a mod2.
  This includes all native extra letters. T is identity though state update
  depends on source. To witness failure of RAW alignment necessity with a
  nontrivial local involution as well, its naming covariance is not enough;
  the separate declared REDUNDANT_SWAP control below has both pi=(1,0,2),
  delta(s,a)=a mod2 and is also reciprocal.
* FORK: Q={0,1,2}, reset0; pi0=(1,0,2), pi1=(1,2,0),
  pi2=(2,0,1). delta0=(1,2,0), delta1=(1,1,1), delta2=(2,2,2).
  At reset native extra letters stay at reset; child states stay in their
  selected child on EVERY letter, including extras.

FORK is globally reciprocal: leading 2s (and native extra letters) are fixed
and keep reset. First 0/1 is swapped and routes the two applications into
opposite children; their inverse 3-cycles then cancel for the entire suffix.
Child states are reachable and locally non-involutive. Thus local involutions
are not necessary. GOOD has the invariant-update proof. BAD has
T(100)=110, T(110)=101. REDUNDANT is identity. REDUNDANT_SWAP's uniform swap
gives reciprocity with delta(0,0)!=delta(0,pi0(0)); its two states have the
same residual function. It is an extra small CONTROL, not a catalogue model.

All 128 rooted Q2/A2 models: pi tables in lexicographic product of the two
binary permutations, delta in lexicographic {0,1}^4, resets0 then1. Also both
Q1/A2 permutations, six Q1/A3 permutations, and the four ternary fixtures.
Words length0..2 for the first136 models, length0..3 for the four fixtures.
Additionally include the canonical shortest NO witness if absent. Eight native
fixture embeddings A27/30 use ONLY epsilon,0,1,2,100,012210. Base total
910+78+160+48=1196 traces; at most128 extra binary NO witnesses. Q1/A3 NO
witnesses have length1; BAD's 100 is already included. At most1324 traces.

Carrier reset p=0, N=7 for tiny and83 for native: p'=p+1+b modN. Since
0<=b<A<N, every step changes coordinate. Decode b=(p'-p-1)modN and reject
b>=A; then use supplied I to recover source and replay the carrier. Carrier
invertibility is separate from T squared; source reciprocity is the question.

## Scope and overlap

This is an exact decision theorem for arbitrary FINITE deterministic
letter-to-letter locally permuting transducers. It neither excludes unbounded
stack machines nor provides a natural source law. Copied-prefix covariance
needs the complete source state and carrier coordinate; no longer-copy claim.
IM15-GI is a static inverse-paired deck-action prior, not source-function
composition. Step833 concerns reversal of joint labelled path laws with
source/key/boundary mass assumptions, not this identity. Step845's sufficient
S2 and counterexample are context, historically partial; no step848/849 input
or result is used. No natural-source likelihood, passive discrimination,
new family coverage, Tier2, recovery or independent cadence credit.

Ranked unstarted follow-ups: (1) minimize reciprocal transducers by observable
residual equivalence; (2) decide reciprocity with finite terminal outputs;
(3) characterize reachable inverse-residual pair structure; (4) study exact
witness bounds under extra transition restrictions; (5) specify complete-state
copy covariance for finite sources; (6) characterize finite quotients of bounded
stack laws. None is started by this run.
