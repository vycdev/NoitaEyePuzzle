# Independent contract, step805

Written before reading step803's note, proof, witness, receipts or implementation.
Published outcomes and the IDEAS/map summaries are known; this is independence of
implementation and checking, not outcome blinding. Start: 2026-11-01T07:27:03Z.

Bodies are ordered, named by their integer index. Cut[0]=0; cut[j] is the
maximum literal common-prefix length with a body of smaller index (empty max=0).
For every i<j and every integer d, the scan domain is the integer half-open
interval [max(cut[i],cut[j]-d), min(len(i),len(j)-d)). Source p maps to target
p+d. Empty domains contribute nothing. Enumerate EVERY nonempty subinterval.
Its ordered label pairs must be a function and an inverse function. Maximal
means no strict containing bijective interval within that same scan domain;
heredity makes failure of both one-cell extensions an equivalent test.
Apply length>=L, length-distinct(source)>=R and 4*literal_equal<=length
only AFTER maximality. Native L=24,R=3; tiny L=3,R=1. Include d=0.

G is a literal, canonically sorted JSON object: ordered lengths and cuts;
positive-overlap interval unions grouped by (i,j,d), with touching intervals
separate; deduplicated named position edges [(i,p),(j,p+d)]; all active connected
components, each sorted. G omits labels, raw segmentation and label maps.
All intervals are half-open. Body names and positions must never be quotiented.

For two bodies only, a raw closure walk is an unordered pair of DISTINCT raw
windows with the same named pair/offset and strictly positive source overlap.
It traverses one window forward and the other backward. Count each window-pair
once, identifying reverse orientation; exclude the same-window immediate
inverse. Record the intersection as its exact domain. Merged closures apply
the identical rule to positive-overlap unions (therefore zero for two bodies
under this definition). No count of per-position or per-label roots is claimed.
An algebraic fixture supplied as windows is explicitly not a string witness.

Pipeline: strings -> exhaustive observer -> full G + raw/merged closures ->
JSON -> exact/capped/missing decision -> rendered actual counts -> parsed counts
-> separately expressed scanner/graph/closure validator. Only complete exact
counts authorize comparison. AT_LEAST stays a bound; absent data is UNKNOWN.
Equality is literal canonical G equality, never hash equality alone.

Freeze before pilot: ALL 94 no-adjacent-double strings over {0,1,2} with lengths
0..5; all 94^2=8,836 ordered pairs (no simultaneous-renaming quotient).
Length counts are 1,3,6,12,24,48. Include the ONE declared step803 native switch,
both resulting pairs. No outcome-driven domain expansion/shrink. Controls and
pilot fixtures are diagnostic, not additions to the census.

Limits: 600 inclusive CPU seconds across all numerical work, pilot, lifecycle,
historical comparison and rebuild. Three hours wall/awake from start, 30 minutes
delivery reserve. One serial worker, one-thread libraries. Historical scientific
implementation is forbidden until independent comparison outputs are sealed.
Scientific mismatch stops affected work and is diagnosed without tuning.
No Eye input, source/null-law design, cohorts, histogram extension or882 test.

Access chronology initially: AGENTS.md; notes/IDEAS.md; data/research-map.json;
README.md; .gitignore; filename-only notes/pending inventory. No historical
detector implementation or detailed803 proof has been read. Later accesses
are recorded with UTC stages and file pins.
