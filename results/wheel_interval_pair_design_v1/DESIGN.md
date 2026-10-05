# Two-anchor interval-domain matching for a hidden cyclic wheel

For an unknown injective coordinate map x and interval Q_a={a,...,a+29} mod 83 (optionally Q_a union {0}), examine all 83 interval starts. For each unordered anchor pair u,v and each d=x[v]-x[u] in 1..82, translate x[u] to 0 and x[v] to d. Every distinct witness w adjacent to either anchor has a finite domain for y=x[w]-x[u]. Each observed incidence contributes one intersection:

- u->w: y in Q_a
- w->u: y in -Q_a
- v->w: y in d+Q_a
- w->v: y in d-Q_a

Remove y=0 and y=d because x is injective and w differs from both anchors. A candidate d is locally possible only if the bipartite graph from distinct witnesses to their allowed residues has a matching covering every witness. The anchor pair is retained if at least one d passes; Q_a is retained only if every anchor pair passes. Every valid global x supplies one such d and a distinct residue assignment for each witness, so this is a sound necessary filter. It does not require plaintext equalities or a shared state across bodies.

This extends one-anchor degree/neighbor bounds by using simultaneous directed incidence to two anchors and exact Hall matching. It does not establish joint consistency among different anchor pairs: each pair may use a different d and unrelated local matching. It also does not recover Q or x. The fixed-interval anchor-pair condition may have prior overlap with general neighborhood-Hall work; its novelty claim is only the explicit four-orientation two-anchor domain construction and full interval-offset sweep, pending independent review.

The frozen synthetic menu contains exhaustive tiny directed graphs, two seeded full-83-label planted interval models, and a bounded search for a proper Hall subset. No actual ciphertext, numeric archive, private fixture, or corpus is used.

