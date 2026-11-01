# Step801 prospective mathematical target

Start 2026-11-01T05:41:44Z; hard deadline 08:41:44Z; reserve begins08:11:44Z.
UTC elapsed is charged awake on the supplied never-sleeping Mac. Stage caps:
35min definitions,25min instrument,40min catalogue,40min native,40min closeout;
the overall180min cap takes precedence over their sum. One serial worker.

The independent observer801.py is written before reading historical observers.
Distinct body pairs i<j only; positions are zero based, intervals half open.
For delta=q-p !=0, scan the clipped common diagonal domain. Maximal equal
runs [e,f) qualify iff f-e>=T=L+s. Retain [e+s,f). Merge intervals per
(i,j,delta) only when intersection has positive length, not at adjacency.
Position vertices (body,clock) are joined at each retained aligned pair.
R is the number of vertices in nonsingleton components; J is their count;
M is the number of merged intervals, separately from graph rank R-J.

Final provenance is the last surviving write at each clipped physical position:
donor ID, normalized book ID and coordinate, donor column, write/occurrence ID;
otherwise an explicitly known residual/opening role or UNKNOWN. A forced
donor run requires the same donor and column continuously for >=T before its
own first s columns are removed. A detected donor-position edge outside that
forced set is context-admitted. Other categories: distinct donors sharing a
book coordinate; remaining literal edges (including periodic/residual/mixed).
Incomplete provenance is UNKNOWN, never an assigned cause. Equality is not
evidence of provenance. Categories are descriptive, not unique causation.

Target theorem: for any surviving maximal same-donor aligned interval [a,b),
let alpha,beta be its maximal literal left/right extensions in the final,
clipped bodies. It lies in a detected run iff delta!=0 and
(b-a)+alpha+beta>=T. Its retained donor-position intersection is exactly
[max(a,a-alpha+s),b); this may be empty. Boundary, clipping and overwrite are
handled by deriving [a,b) from final provenance and bounding extensions by
the actual bodies. Overwritten old intervals have no such certificate.

Component target: contract all forced components, INCLUDING isolated vertices.
Attach weights equal to their position counts. Context/shared/other edges
induce an incidence graph; each final component has exactly the sum of weights
of its incidence component. No degree-only literal bound is expected. Seek
a fixed degree-two family with >=2k literal class size from k donors sharing
one normalized-book interval, legal fork and same-clock no24, and arbitrarily
long bodies. Fixed native lengths impose a separate finite packing limit.

Unknown residual completion target: lower graph uses equality windows proved
by known letters/provenance, upper graph unions edges from individually
feasible equal T-windows (equality constraints with fixed letters). All literal
completions lie between these graphs; component-incidence sums give sound
largest/R bounds, not a generally monotone J or M bound. A possible-edge union
need not be simultaneously realizable. Additional no24/opening constraints
can only reduce possible completions. No search for a completion is authorized.

Native witnesses fixed before building: CONTEXT_SHORT and matched CONTEXT_BREAK;
SHARED_TWO and matched COORDINATE_BREAK; CLIPPED_CONTEXT; OVERWRITE_CONTEXT;
PERIODIC_BOUNDARY; UNKNOWN_RESIDUAL. Evaluate each at L24,s0 ands3. Reuse only
synthetic theorem constructions, no natural sources or historical populations.
Use primitive-compatible nine-body lengths/openings if available; label any
law or no24 failure explicitly. Native lift status is separate from theorem.

Final first-match order: FAILED_CONTROL; CONTROL_ORDER_MISSED;
INPUT_LIMITED/INCOMPLETE; INSTRUMENT_WEAK/PILOT_TOO_SLOW; THEOREM_COMPLETE;
THEORY_PARTIAL. Freeze domain and budget before outcomes, test the actual
serialized finalizer, renderer/parser and independent validator before pilot.
