# Exact physical-cell repair of necessary copy closure

Coordinates are zero-based, header-stripped body positions. S3 has 18 windows;
U is the pinned 29-window union, distinct from the 25-window discovery set.
The original source hypothesis is not authenticated plaintext.

For each eligible physical cell c introduce Boolean e[c]. Eligibility is the
union of all endpoints of all window offsets, with no body/position restriction
beyond membership. A candidate-window equality (a,b) remains iff neither e[a]
nor e[b] is true. Every background equality remains unconditionally, including
when its endpoint is selected. Thus the background policy is exactly fixed;
an edit cannot silently release an opening or mask equality. Edited positions
do not receive guessed letters or a guessed update permutation.

Rebuild the source equivalence relation from the retained edges and the fixed
background. Extract every maximal aligned contiguous run in that relation.
For each observed arrow x->y in a run, equate the inverse charts of x and y at
every aligned state, including both end states. Take the complete transitive
closure of these chart equalities. Distinct glyphs in one chart row are a
contradiction. This is the exact 1251 closure test (native mode 0), including
inverse injectivity and composition at identical intermediate states. It does
not assert commuting copy maps, reconstruct full move rows, or certify a key.

The native oracle returns a sufficient set A of retained primitive window
equalities for each contradiction. Every support is rebuilt in isolation
before use. A physical repair must remove at least one equality in A, so post
the SAT clause OR(e[c] for c an endpoint of some a in A). Fixed background
edges have no edit literal. Enumerate cardinality bounds from zero upward;
rebuild full closure at every candidate. A surviving candidate at the first
satisfiable bound is an exact optimum for this necessary closure model. A
failed lower cardinality is genuine SAT UNSAT, never a time-cap inference.

At the optimum, block only the chosen physical-cell set and repeat. Complete
enumeration means SAT UNSAT after blocking every saved optimum. The 5,000-set
cap is explicitly CAPPED; it cannot establish a full coordinate domain or a
best branch among all unenumerated sets. Every saved optimum is independently
rechecked by a separate graph flood-fill implementation without native proof
supports. Negative supports are independently replayed, and a different
cardinality encoding checks the lower bound and complete S3 enumeration.
Final replay additionally checks the lower bounds with one-worker CP-SAT.

The 252 S3 and 349 U copy-equality counts are **independent source-equality
rank increments over fixed background**, not numbers of raw window offsets.
Receipts also preserve raw window-cell counts and deduplicated asserted pairs.
The hand-off branch maximizes rank, then distinct retained pairs, then raw
window equalities, then chooses the lexicographically first edit set. If
enumeration is capped this preference applies only to the saved list.

The result is a minimum number of physical punctures needed by these necessary
copy constraints. It neither proves the eyes follow this source hypothesis nor
identifies actual changed letters, a full legal puzzle key, readable text, or
the number of changes required by stronger full-move constraints.
