# Depth-one recency decoder gate: synthetic controls

The script `recency_decoder_gate.py` implements the fixed-pool depth-one
necessary condition on arbitrary label-to-class keys. For every consecutive
same-label return A...A within a body, at least one label inside the gap must
map to A's class. Bodies are evaluated independently, so no gap crosses a
body boundary.

The evaluator indexes each gap by its endpoint label and every distinct
interior label. A one-label key edit can only affect gaps in that incidence
list; those clauses alone are recomputed. Exhaustive tiny controls compare
these incremental results with the literal full gap projection for every
three-label word through length seven, every two-class map, and every single
label reassignment. The deterministic synthetic control has eight bodies,
914 events, and 83 labels. A physical cyclic-pool plant passes; a deliberate
wrong key merging two pool classes fails. The recorded receipt includes exact
counts and agreement.

This is a hard candidate-key feasibility gate for the specified model, while
the inspected annealer scores quadgram likelihood times symbol entropy and
has no such recency clauses. Integrate as a rejection predicate on each
proposed map (incrementally via the incidence index); alternatively expose
violated-gap count as a lexicographically prior objective, never as a soft
tradeoff that allows an impossible map to win. Build/index the actual bodies
only after review, preserving body boundaries. This gate is conditional on
fixed disjoint pools, one emitted symbol per class occurrence, and no hidden
resets/opcodes inside bodies. Passing it does not establish language,
plaintext, the encoding model, or an Eye solution.

Only the explicitly authorized methodology notes and `scripts/homophonic_anneal.cpp`
were inspected. No game-input data or language corpus was accessed.


