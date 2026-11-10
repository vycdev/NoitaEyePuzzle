# COMMUTEBB1252 exact scope

Decks are bijections from sites to glyphs. Emit `D(r_a)`, then replace `D`
by `D U_a`. If two source intervals are literally equal, their decks after
any common prefix are `D W,E W`. Their glyph transport is therefore the same
full permutation `E D^-1`, including the before/after endpoint states.
All bodies reset to N. If every U_a belongs to one abelian group A, all
transports belong to `N A N^-1`, hence commute. Cyclic powers are a subcase.

First apply1251 source-equality closure and extract all implied contiguous
runs. Touching intervals with the same ordered bodies and clock offset share
their full map. Post each observed arrow at all aligned before/after states.
Take inverse-chart equality closure, checking row injectivity, then re-post
new inferred arrows at all states of the same constant class until stable.
Composition uses exactly the same `(body,clock,glyph)` node, never merely a
shared body. No arrow is trimmed or overwritten. This is a necessary copy
condition, not a complete puzzle key.

Test(a) fails at x when `f(g(x))` and `g(f(x))` are both observed/closed and
different. This finite certificate proves(b) and(c) infeasible immediately.
Otherwise, sound rectangle propagation uses commutation of maps and inverses.
Every propagated arrow follows from three previous arrows. A complete
permutation witness is checked for every original arrow and every pair.
Completing within current arrow components is only a constructive shortcut;
a failed restricted construction never proves global infeasibility.

The general(b) CP-SAT model has one all-different image array per partial map,
with both element expressions for every commuting square equal. Partial
identity maps may be completed by identity; duplicate/subsumed maps may use
the containing map's extension without changing existential feasibility.

The general(c) model represents H by disjoint cycles: each glyph has its
minimum-glyph cycle root, a cycle position, and a common positive cycle length.
Each root's membership count equals that length; all `(root,position)` slots
are distinct and positions run from0 to length-1. An arrow x->y of map j
requires equal roots and `e_j+position(x)-position(y)=0 mod length(x)`.
One common integer e_j is shared across every cycle, preserving all CRT
compatibilities. Its domain is0..g(n)-1, where g is Landau's maximum
permutation order, exactly computed by prime-power knapsack. This covers
every possible H exponent modulo its actual order. Returned H/arrays are
independently checked; capped calls are UNKNOWN. Large unknown CP calls have
an own-child total cap including model construction; each solver has one
worker. The controller blocks, never busy-waits, and reaps its own child.

The smallest-H convention is minimum order, then minimum moved support. A
constructive generator earns that claim only when forced maps are complete
on every nontrivial observed component, so their orders/support are mandatory.
Otherwise a feasible witness is explicitly not a minimum certificate. For
infeasible Eye sets there is no feasible H cycle type or finite H set to count.

Quantifiers matter: even if every maximal survivor fails, an arbitrary
smaller true-copy subset need not fail. The empty subset admits identity maps.
Neither maximality nor literal equality follows from ciphertext isomorphism.
All Eye conclusions remain conditional on the stated source-copy premises.
