# Literal LF4 extension: exact decision criteria

Quantify only over the three specified cells and all A^4 ordered pairs of
length-two prefixes from identity reset, followed by any common word. Time0
is immediately after those prefixes; a burn B discards B common emissions.
State equality is literal (D,h,p): full permutation, ordered history including
length, and previous face with -1 denoting absence. No face, phase, or previous
register quotient is permitted. Prefix-pair order is significant.

The deck D maps sites to faces. A pull action U means D'=D composed U.
S swaps j,j+A for every j<A. The COMPLETE U_a cancels from S just the pair
j=(a+1) mod A, and S is never applied a second time. Temporarily transpose
the previous face's site with spare A if that site is a reader. Emit at
(sum(h)-a) mod A, restore that temporary transpose, apply U_a to the original
deck, retain the emitted face and append a, keeping at most three inputs.
Readers are distinct and the temporary bank excludes the previous face;
the history reader is Latin in a. Thus outputs have no adjacent doubles and
the current input is uniquely decoded from the prior full state and output.
Persistent deck inversion uses U_a inverse. The history truncation itself is
not an invertible operation; no whole-state history inverse is claimed.

The independent engine stores face-to-site locations and updates with U_a
inverse. Its inverse reader first undoes the temporary site transpose, then
inverts the Latin reader. Its key arrays are independently derived by an
explicit cancellation of S, rather than imported from the deck engine.

Let sigma=E composed D inverse, directed from left faces to right faces.
Common pull actions leave sigma fixed, whether or not those actions commute.
C requires equal ordered histories/lengths and q=sigma(p) when both previous
faces are present. Two absences are compatible; exactly one is incompatible.
In C, the guard sites and readers agree. Actual arrows obey y=sigma(x), C
is closed, and one sigma works on the entire continuation tree. Equal
histories with both guards inactive enter C after the next emission. These
facts are checked on every physical edge, including arbitrary noncommuting
machinery actions. A constant persistent sigma outside C is not an output
covariance theorem.

## Three separate settling statements

1. C entrance: every common infinite word reaches C. Since C is absorbing in
   a finite total graph, this is equivalent to a uniform entrance bound. A
   reachable non-C cycle refutes it. Otherwise rank0 on C and
   rank(v)=1+max rank(successor) outside C certifies the exact bound, maximized
   over all roots. All witness loops retain previous faces and history lengths.
2. Eventual realized-tail map: for each infinite word there is some finite,
   word-dependent burn and one full face bijection for that remaining output
   tail. This holds iff every reachable cyclic SCC's INTERNAL emitted arrows
   admit one injection. Finite paths eventually stay in one SCC of the finite
   condensation DAG. A cyclic compatible SCC supplies a map for such a tail.
   Conversely, two conflicting internal arrows in a strongly connected SCC
   can be joined into one closed walk; repeating it conflicts after every
   finite burn. The walk is replayed for two complete physical laps.
3. Uniform realized-tail map: there exists one B such that every word's whole
   output tail after B admits a bijection, allowed to depend on that word.
   Compatible SCC maps alone do not establish this stronger statement.

A single map for every branch is stronger still. C supplies that property
at a compatible state. None of the word-dependent conclusions silently
substitutes a map valid across different branches or roots.

## Exact finite decision for the uniform statement

Arrows t=(x,y),u=(z,w) conflict iff (x=z) XOR (y=w). A finite or infinite
arrow sequence admits a partial injection iff it has no conflicting pair.
Over a finite N-face alphabet, every partial injection extends to a full
bijection, so this equality-kernel test is exact, not a heuristic.

Consider a nondeterministic monitor with an empty register, one stored arrow,
and a conflict sink. It follows graph edges, may choose to remember any one
emitted arrow, ignores subsequent compatible arrows, and enters the sink on
a conflicting arrow. It needs at most |V|*(N^2+1)+1 states. It accepts some
continuation from v exactly when some finite continuation from v has no
output bijection. Call those vertices bad. This is an explicit finite
decision construction, not a truncation of sampled words.

We evaluate the same product by backward reachability, without materializing
its redundant edges. For each emitted arrow type t, Q_t contains all graph
vertices from which an edge conflicting with t is reachable. Multi-source
reverse BFS starts at the sources of those edges. A first-arrow source is a
vertex with an outgoing t edge ending in Q_t. Bad is the reverse reachability
closure of all first-arrow sources. This covers arbitrary gaps before the
first and between the two conflicting arrows, in both temporal orientations.
Unemitted arrow types cannot be stored and need no product column.

Each Q_t and bad is serialized as a shortest-distance array. The verifier
checks distance0 exactly at the declared semantic seeds, and otherwise
distance=1+min(successor distance), or -1 when no successor is in the set.
Strictly decreasing finite distances rule out false positive cycles; closure
of the -1 complement rules out false negatives. Thus the certificates prove
EXACT reachability, independent of the constructor's flags.

Safe vertices (not bad) are forward closed. Uniform settling holds iff the
reachable bad-induced graph is acyclic. If acyclic, rank0 on safe vertices
and 1+max successor rank on bad ones gives the exact least B for the roots.
If cyclic, reach the literal bad cycle, loop arbitrarily many times, then
take a certified finite two-arrow conflict suffix from its entry. For every
proposed B, choose enough complete loops that both conflicting suffix arrows
occur after B. Totality extends that finite path to an infinite word. This
refutes one uniform burn even when every infinite word individually settles.
The certificate includes the full-state stem/cycle, two laps and exit suffix.

The criterion is checked before freeze against absorbing, non-C compatible
cycle, recurrent-conflict, delayed-exit-conflict (eventual yes/uniform no),
and finite-bound instruments, plus48 deterministic small random machines.
An independent exhaustive partial-bijection product checks the bad set for
every state of every instrument. These instruments are machinery controls,
not additional scientific LF4 action banks.

## Completeness, bounds, caps, and the N7 embedding

Literal BFS starts with ALL prefix-pair roots and follows every input at each
expanded vertex. A completed graph is certified by independently rebuilding
all roots, checking each full physical transition/output with locations,
checking unique states and exactly one edge per input, and proving every
vertex reachable by both a BFS and an acyclic parent chain. Independent
Tarjan SCCs must equal the constructor's Kosaraju components. A graph prefix
has checked expanded edges but UNKNOWN global properties, even if it already
contains a valid negative lasso. No quotient or relaxed cap is substituted.

The actions commute only because this task's action bank consists of disjoint
transpositions. Their binary masks span dimension2 for BOTH A2 and A3:
for A2 they are the two unit vectors, for A3 the three weight-two vectors.
Hence at most4 persistent decks occur per arm. Histories from the roots are
overcounted by A^4 at time0, A^5 after one common input, A^4 after two, and
A^3 thereafter. Previous faces are always present after the prefixes. A
justified upper bound is therefore16*(A^5+2*A^4+A^3)*N^2 literal pair states:
41472 (N6/A2),248832 (N6/A3),56448 (N7/A2). This bound does not assert all
those combinations reachable. At2048 serialized bytes per vertex the largest
graph allowance is509607936 bytes, below1GiB; actual graph/proof storage and
the whole task's generated storage are measured too. Product columns are
stored as integer distances; the frozen product cap is sixteen million monitor
states and1GiB storage, with5400 seconds per property decision. If a product
cap fails, only uniform is UNKNOWN; weaker complete results are retained.

For N7/A2 sites4,5,6 are fixed by every U and outside readers/spare; starting
from identity, faces4,5,6 never emit. Deleting site/face6 is a bijection to the
specified N6/A2 reachable machine; appending fixed6 lifts every deck, history,
previous face and edge. No complete literal state is merged. Complete N7 is
also built directly with seven-card physical engines; the exact lift is
checked on every node, root and edge. It is an inactive-card embedding, not
a second independent action mechanism. No statement generalizes over other
action banks or source/key probabilities.

The frozen construction caps are1000000 reachable literal pair vertices,
1GiB task graph storage,5400 measured seconds PER extension construction.
One serial worker, all numerical thread pools1, no helper left running.
The four-hour awake task cap includes preparation/replay and reserves1200
seconds for delivery. A conservative pilot forecast includes two complete
constructions, physical and proof checks, serialization, and delivery. The
first256 EXPANDED N6/A3 nodes are only a pilot, not graph completeness.
COMPLETE requires closure and all controls; CAPPED means a stated cap with
global UNKNOWN; FAILED_CONTROL prevents scientific promotion of that cell.
