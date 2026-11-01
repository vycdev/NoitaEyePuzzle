# Source-grammar occupancy certificate — paper before historical implementation

Written from 2026-11-01T16:25:23Z; stage-one paper checkpoint below is sealed
before reading any step838 implementation. Known published outcomes are disclosed.
This is new1031 / 838-U1, one source-occupancy follow-up only.

## Objects and quantifiers

Fix one deterministic finite encoder (S,A,Z,T,E), a supplied fixed key,
current state s, and target z in Z. Each input emits exactly one label E(s,a)
BEFORE entering T(s,a); a -> E(s,a) is injective at every state. Fix a partial
deterministic source grammar (Q,A,d), current q. An absent transition is illegal.
Every finite legal prefix is permitted to stop, including epsilon: therefore
there is NO universal hit claim over arbitrary finite stopping. The grammar has
no terminal acceptance filter. Its finite prefix language always contains epsilon;
NO_NONEMPTY means that epsilon is its only finite word. EMPTY_INFINITE means
that there is no infinite legal word, not that epsilon is absent.

A grammar state is live iff an infinite legal path starts there. Compute live
states by repeatedly removing states with no outgoing edge into the remaining
set. This greatest fixed point equals the states reaching a directed cycle.
Tag a nonlive current state EMPTY_INFINITE, and additionally distinguish
NO_NONEMPTY from NONEMPTY_FINITE_ONLY. Do not call vacuous truth forced occupancy.
All subsequent eventual-hit quantifiers range ONLY over infinite legal sources
from this supplied current encoder/grammar state, without changing key or grammar.
Local injectivity is needed for the free-branching corollary, not the graph theorem.

## Exact criterion and witnesses

On S x Q_live keep the legal edges (s,q) -a-> (T(s,a),d(q,a)) for which
E(s,a) != z. Let R be the vertices reachable from the current product vertex
using only such edges, including the zero-edge path. If q is live, there is an
infinite avoiding legal source iff R contains a cyclic strongly connected
component (a singleton needs a self-loop). Necessity: an infinite finite-state
walk repeats a vertex. Sufficiency: take a finite path to that cycle and repeat
a nonempty cycle forever. This yields an explicit avoidance lasso. All grammar
states on an infinite legal source are live, so removing nonlive states loses
no infinite source. Conversely every path in this restricted graph has legal
source inputs; the lasso is an actual source intervention, not passive evidence.

If no reachable avoiding cycle exists, R is a DAG. Define h(v)=0 at avoiding
sinks and h(v)=max(1+h(w)) over its avoiding outgoing edges otherwise. Then
B=1+h(s,q) is the SHARP worst-case first-hit index over infinite legal sources,
with the first emitted label indexed1. Every avoiding prefix has at most h(s,q)
edges. A longest avoiding path has length h(s,q). Its endpoint is live, so has
a live outgoing grammar edge; all such outgoing edges must emit z, or it would
not be an avoiding sink. Append one of them and any infinite legal continuation.
This realizes first hit exactly at B. The witness stores the maximal avoiding
prefix, the hitting input and an explicit legal continuation lasso after the hit.
The rank/closed reachable graph certifies the universal bound; a single witness
alone does not. In particular B=1 is valid, and no bound is asserted for dead starts.
For M=|S|*|Q_live|, B<=M. The graph theorem is necessary AND sufficient, not
merely a finite-depth search. Failure of a check retains its counterexample and
means PROOF_PARTIAL; legality will not be redefined.

## Independent rederivation of838's free branching obstruction

Without any restricted grammar, at each history local injectivity permits at
most one input to emit a fixed z. If at least two inputs remain legal, choose
a different one (the least such input fixes a deterministic policy). Induction
constructs an avoiding source of every desired finite length; dependent choice,
or recursion on natural time, gives an infinite avoiding source. This does not
need finite state, stationarity, reversibility, or no-double outputs. In the
finite-state setting its trajectory eventually repeats and gives the above
cycle. A proper grammar can leave only the target-emitting input at a state,
so this argument then fails. This proof was written before historical executable
inspection; published838 results were already disclosed. No independent-human
or outcome-blind claim is made.

## Finite verification costs and prefix issue

With n encoder states, m grammar states, k inputs, construct at most nm vertices
and nmk labelled edges; SCC plus longest paths is linear in the product graph.
Elimination of vertices lacking an avoiding successor independently decides
cycle reachability; removing avoiding sinks in layers yields the same exact
rank in the forced case. A polynomial certificate verifier checks all physical
edges, live membership, reachable closure, lassos, hitting/continuation paths,
and strict ranks. Tiny length-layer reachability through M covers EVERY legal
avoiding prefix via its endpoint and length; it is NOT exponential word output.
It checks that a forced start has a legal avoiding prefix of length B-1, none
of length B, and that an avoiding start has one of length M.

For all8100 tiny queries the naive full binary prefix tree through2N would
have at most2916*(2^7-1)+5184*(2^9-1)=3,019,356 prefix occurrences and more
than20million symbol visits. That enumeration is forbidden by the6million
label cap. The polynomial layer verifier is fixed instead, before launch.

## Scope

This is a fixed supplied-key/grammar reachability theorem and a finite literal
catalogue, not a theorem that all keys or natural text force any label. Changing
the source grammar is an intervention. No natural-source/null law is supplied;
there is no family discrimination, passive identifiability, family weight,
actual key bit, new family coverage, Eye fit or recovery credit. Label conjugacy
is covariance only. Step838's failed tag law is neither used nor repaired.
