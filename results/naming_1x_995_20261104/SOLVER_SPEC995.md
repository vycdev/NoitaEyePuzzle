# Solver semantics and soundness, step 995

The puzzle state and literal CL law are the pinned ENGINE_SPEC992.md model.
For A4, only the action generator changes, through the pinned 988/991 adapter.
Every body resets the same unknown naming. A naming maps glyphs bijectively to
83 initial sites; the 27 reader sites are 0, 3, ..., 78. No language score,
corpus lookup or latent copied-passage equality reaches the search.

All-body forced propagation and body-progress letter branching are copied
from 992. At a branch, the distinct readers partition every legal next output.
Changing body ties or letter order changes traversal, not the completion set.
Unobserved glyphs receive one lexicographic completion unless the reduced
control requests every completion. Nominal keyword tuples are not quotiented.

Depth histograms count every recursive node, including immediate conflicts.
Body and first-occurrence-glyph histograms count branching selections. The
reader-count histogram records completed branch loops; interrupted ancestors
do not contribute a completed-loop count.

## V1: restart completeness

The final Luby unit is 33,554,432 search nodes. Each restart uses one of the eight
Stage 1 seeded body/letter permutations, cyclically, with its Luby node budget.
A fully exhausted pass proves the whole fixed-keyword naming subtree exhausted.
Any interrupted restart proves nothing about absence, even if other interrupted
passes visited overlapping states. Witnesses are independently valid and are
deduplicated across passes. The keyword is marked finished only after a complete
pass. The ordinary elapsed-time cap still returns UNKNOWN.

The initial 1,048,576-node version and its timing remain preserved. The larger
unit is a documented development repair, not a regrade or a fresh gate retry.

## V2: explained naming conflicts

Each naming binding has a bitset of branch-decision dependencies. Each body has
the union of dependencies used by its transition history. An opening-derived
binding inherits that body's history. An unknown letter decoded from a bound
glyph adds its binding dependencies to the history. A branch adds its decision.
These are conservative explanations: irrelevant decisions may remain included.

A conflicting binding combines the requested history with the existing binding
or occupied site's owner. A named glyph outside the readers combines its naming
dependencies with the body history. Induction over transitions shows that fixing
these decision assignments reproduces the contradictory prefix, independently
of all omitted decisions.

The explanation is a forbidden conjunction of concrete glyph/site assignments.
Clauses are scoped to one keyword. At most 512 clauses, each with at most ten
decision literals, are retained; discarding a clause only loses pruning. The
final implementation indexes every literal and checks a clause when a new
binding touches it. At the last matching binding, every fully matched forbidden
tuple is detected. Reusing a clause slot removes all of its old index entries.

If a child conflict omits the current decision, its explanation also refutes
the other values of that decision, so search backjumps. Otherwise the decision
is resolved away after all legal readers fail. Occupied readers contribute their
owners' explanations, and the selected body's history is always included.
Clauses are learned for an exhausted subtree only if it produced no witness.
A satisfying subtree is never converted into a failure clause. The initial
full-clause-scan implementation is retained separately, with its repeated
controls and measurements. This is reason-carrying learning/backjumping,
rather than 988's plain memo of visited naming states.

## V3: lazy CP-SAT encoding

The finite master contains a site variable for each glyph, AllDifferent,
all supplied or forced bindings, reader domains at each forced frontier, and
exact necessary two-output relations. One CP-SAT search worker is used.

Each proposed complete permutation is checked by the exact puzzle transducer.
On failure, the consulted glyph assignments determine that entire failed prefix:
every earlier letter and action is fixed by those assignments. A forbidden tuple
over those glyphs therefore excludes no legal completion. Unconsulted glyphs
are omitted from the cut. Valid solutions are emitted and blocked at the observed
naming level, or at the full permutation level for reduced exhaustive controls.

Every iteration either proves infeasibility, removes at least one finite master
assignment, or emits a valid naming. Thus unlimited iteration enumerates all
legal observed namings. A finite cap supplies no such completeness result.
Whole-text inputs have no naming branch: the 992 forced preprocessor enumerates
keywords, then CP-SAT validates each resulting permutation. The reduced controls
exercise the actual lazy master, not that whole-text shortcut.

## Caps, controls and fresh evaluation

EMPTY and EXHAUSTIVE require every supplied keyword to finish. UNKNOWN and
WITNESS_LIMIT do not prove absence. Native caps exclude process/import and common
action-table startup; every receipt also records full wall and child CPU times.
The original and repaired implementations each pass the 12 complete reduced
sets, four unique whole-text controls and three fault types before timing.

Development answers are historical and known. Fresh ladder outputs are globally
sealed before evaluation; the solver receives no answer fields. This is a
same-executor workflow without an operating-system barrier to answer files.
No owner-gate or Eye authorization follows from development results alone.
