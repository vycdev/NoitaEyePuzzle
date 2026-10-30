# QT reader and tape grid: pre-group theory

Composition is (UV)(i)=U(V(i)). Emit before committing the oldest queued
input. Blank commits S. Time0 is the first unequal input; lag1 is the next
output. The guard changes only that output bank, never the persistent deck.
QT uses modulus A; RAIL uses modulus floor(N/2), exactly the548 reader.

## Isolated early zero: true without the guard, false with it

From equal states, after a single fork a!=b and common continuation, the
decks stay equal through outputs1..d. The queue shifts differ by a-b moduloA
(modulo41 for RAIL), which is nonzero. Injective read sites therefore imply
zero equality at every one of those lags without the guard.

Let rL,rR be the two distinct ordinary read sites and s the common spare.
With guard, output equality in this equal-deck interval occurs **if and only
if both selected sites contain their respective last outputs**: both banks
then substitute D[s]. No other collision is possible, because s is outside
the entire read set and rL!=rR. Bank guard firings at unselected letters do
not suffice. Thus QT does not inherit RAIL's universal isolated-fork zero.
Multiple unequal inputs can also cancel queue sums; no general multi-fork
zero claim is made even without a guard.

## Settling: d for queue/deck covariance; guarded output requires a condition

After d common input letters, the queues agree. All subsequent readers and
right deck updates agree. At that boundary sigma=E D^-1 is fixed forever,
since (EU)(DU)^-1=ED^-1. This d is the sharp general queue/deck bound; some
states settle sooner. Without a guard, every later common output follows
sigma, giving a length max(0,L-d) guaranteed suffix of a common L-letter
passage. The ordinary detector's length24/repeat3/equality-quarter conditions
must still be rechecked; counts18/13 are not reduced by d.

For the guard, put p=D^-1(lastL), q=E^-1(lastR), with the absent initial last
outside the read set R. The *whole output bank* follows sigma exactly iff

    p=q, OR (p outside R AND q outside R).

At a particular requested common read site r, the condition is weaker:
the two effective sites must agree, where f(r,p)=s if r=p, else r.
If p!=q, violation occurs exactly when r is one of p,q lying in R.
If any common output has matching effective sites, its two last-output
locations agree after the common U, and the whole future stays equivariant.
Until then the guard can break the deck relabelling. The finite location
recursion is

    p' = U^-1(f(r,p)), q' = U^-1(f(r,q)).

A reachable cycle avoiding p'=q' refutes a universal finite settling bound
based only on d; GUARD_CYCLE is a constructive toy witness. Stage2 counts
both the bank condition and actual output violations after d common letters.
There is therefore no unconditional guarded passage-suffix guarantee from d
alone. The physical detector must measure the six original floors.

## 490 moment route and the strength prediction, before new groups

For a fixed pair of input paths let H_t(i,j)=1[D_t(i)=E_t(j)]. For committed
letters x,y and U_x^(m)=S T_x^(m),

    H_(t+1)(i,j) = H_t(U_x^(m)(i),U_y^(m)(j)).
    o_t(m,d) = E[ H_t(f(rL,p), f(rR,q)) ].

For unguarded paths f is identity. The exact expectation uses548's bookwise
NATURAL_K episode law and letter probabilities, with both pending queues and
last-output locations retained in the conditional moment state. Averaging
the above pullback over the unequal-letter law defines B_m; averaging common
letters defines C_m. The delayed clock commits max(0,t-d) fork updates, but
the moving reader is correlated with those updates: replacing conditional
moments by a queue-independent N² matrix is not an exact QT formula. The
guard adds the two location variables; omitting them would falsely predict
the early zero and exact output settling. This is the corrected490 route.

The late-background function to test is

    L_(m,d) = sum_(t=9..64) E[H_t(f(rL,p),f(rR,q))] / 56,

with the above B_m/C_m/queue recursion and548's fixed book/source weights.
This defines the expectation, not a fitted exponential or a computed TB3
forecast. The historical548 pilot gives PIPE4 median bin rates
.133681/.121528/.051215 at9–16/17–32/33–64, versus K0
.097222/.040799/.016927. Those whole-group medians motivate the hypothesis
but do not evaluate this isolated-episode functional.

At dose m, a transposition changes at most2m sites per letter; two distinct
letter tapes can disturb at most4m sites before overlap/cancellation.
RAIL has only two transpositions per letter, one on each rail. Extra tape
pairs can spread the fork discrepancy more quickly and should reduce the
late excess: the pre-group directional hypothesis is

    L_(TC4,d) >= L_(TC6,d) >= L_(core8,d), each d fixed.

This inequality is **not a theorem**. Noncommuting products can cancel,
finite-time returns can rise, and the guard/reader is correlated with state.
Even a perfectly mixed two-class law can have background
wFF/41+wNN/42 rather than1/83; weak cross-class mixing and common suffixes
retain other invariant components. Stronger tapes change transient eigenmodes
and their source-weighted coefficients, not necessarily the invariant part.
RAIL->TC4 also changes reader modulus and guard, so is a separate mechanism
comparison. Paired group estimates, not a monotonicity assumption, decide
the requested tape-strength answer. Shape is a frozen secondary statistic;
the corner and all six floor thresholds are unchanged.
