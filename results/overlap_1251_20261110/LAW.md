# Exact copy-chart closure used in step1251

Coordinates are zero based and header stripped; intervals are half open.
For pre-emission decks mapping sites to glyphs, `D <- D U_a` and
`emit D(r_a)`. Let `C_(b,t)(g)=D_(b,t)^-1(g)` be the site occupied by glyph g.
If two occurrences contain the same literal word, their corresponding decks
are `D W_k` and `E W_k`. Thus the full glyph map is `M=E D^-1` at every
before-emission state and the state immediately after the last letter.
Each observed arrow x→y forces `C_left(x)=C_right(y)` at all these states.

Two same-body-pair windows at the same alignment must share M if their
letter intervals overlap, nest, touch, or are connected by a chain of such
copies. Disjoint windows at that alignment do not automatically share M.
Sharing only one body or one glyph is insufficient. The implementation first
closes all asserted physical-letter equalities, including the specified shared
openings and mask. It extracts *every* maximal contiguous equal-class run,
including runs implied through other bodies and same-body runs. Thus copying
equalities implied after releasing a redundant flag are not silently removed.

At aligned states A,B,C, `M_AC=M_BC M_AB`; reverse edges use inverse maps.
It is the common middle **state**, not merely the middle body, that permits
composition. Inverse-chart equalities implement precisely this telescoping
composition. Common reset charts are identical. A closed walk must act as
identity wherever supported. All observed arrows are retained: no trimming,
conflict overwrite, longest-window choice, or arbitrary arrow dropping occurs.
The least equality closure contradicts a chart's injectivity exactly when one
component contains distinct glyphs from the same state row. Directly this is
one glyph sent to two targets, or two glyphs sent to one. Enumerated row
collisions are certificates, not independent edits or statistical trials.

This is an exact necessary copy-chart test. Survival does not prove existence
of one shared 83-card action table, a plaintext, a key, or even simultaneous
all-different completions beyond these checked equality collisions. It omits
additional permutation-action, reader-distinctness, language and involution
constraints deliberately. It never decodes the Eye.

For an inconsistent two-arrow run at offsets p,q, at least one physical
plaintext difference must lie on one of the two aligned spans
`[min(p,q),max(p,q)+1)`. This is a disjunction across both bodies; it does not
identify which body changed. The endpoints are included because a different
letter at either emission may change its reader. Whole-run bounds and shortest
chart-path witnesses are retained. Stronger localisation exhaustively cuts all
asserted equalities incident on each candidate physical cell and rebuilds
closure. The surviving cells are *necessary possible locations under a
one-physical-cell edit explanation*, not a recovered edit or a sufficiency
claim. Multiple independent contradictions may need more than one edit.

Window flags refer to literal plaintext equality, not an arbitrary observed
ciphertext isomorph. Minimal conflicting flag subsets produce exact clauses
`not(and(flags))`; exact minimum flag releases are hitting sets for every
minimal conflict, with a final surviving-closure check. The source openings
and mask remain explicit fixed background premises in each such statement.
