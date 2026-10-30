# Step 612: exact one-step adaptation and support qualifications

Let x contain both persistent decks, language contexts, LF4 histories or QT queues,
last emitted faces, edit state, and deterministic mask state. For every allowed
choice c=(next edit state,a,b), the frozen source law gives q(c|x). The code
computes the two emissions with current deck/readers, applies the exact automaton
potential G(x,c), and sums g(x)=sum_c q(c|x)G(x,c). No candidate deck update is
needed to compute g. At a shared tick, the right letter copies the left even if
its right-context source mass is zero. At an edited tick, the right distribution
is conditioned on excluding a, backing off only if its allowed mass is zero.
The S2 transition probability is included in q, not sampled and discarded first.

Given an unweighted particle population, the algorithm multiplies its normalizer
by the arithmetic mean of g, selects a parent with probability proportional to
g, selects c conditional on its exact surviving source mass, then updates only
the selected decks and source/automaton state. This is multinomial fully adapted
SMC; the ordinary Feynman–Kac normalizer induction proves the product of mean g
is unbiased for each fixed key and opening. Zero g for every particle gives a
zero estimate that stays in all averages. One-step adaptation can still lose
all ancestors of a supported future path; it does not prove an event impossible.

All source options have nonnegative mass. Exact DFS counts each legal source
choice separately and multiplies its source probability, retaining every live
prefix count and mass. A capped traversal gives lower bounds on visited full
paths and event mass. The disjoint unvisited-prefix masses give an upper bound
on missing event mass. The source-only integer bound

    [A(A-1)]^8 A^17

bounds every T1/S1 full path count (eight unequal pairs and seventeen copied
letters). It is loose but valid for every fixed key and context, including
backoff. Completed finite-tree zeros certify impossibility for that key/opening.
They do not certify a prior expectation over unexamined fresh keys.

The census's K0 pruning computes the following shared tick directly as
D[U_a[read[x]]] and E[U_b[read[x]]], including the exact last-face guard if needed.
When no left-source-supported x can emit equally, the current legal prefix is
still counted with its source mass, and its continuation is certified empty.
The optimized traversal reproduces a completed unoptimized traversal's integer
counts exactly and its source masses within 1.2e-16. This optimization is only
in exhaustive truth enumeration; the particle estimator uses one-step adaptation.

An iid-output benchmark is a reference, not a certified physical-key bound.
For K0, the initial decks supply persistent face labels and different words can
reuse initial positions, so equality events are correlated. Counting finite
census zeros or quoting (1/83)^17 cannot by itself formally retire the independent
physical-key control for the entire fresh-key prior. If certified path-count
bounds straddle 0.01 at the census cap, the frozen protocol requires UNPOWERED.
