# Hidden wheel graph constraint: edge coloring adds no degree-free test

## Model

Let the 83 ciphertext labels be vertices and let one unknown bijection `x` map them to `Z_83`. For each observed directed pair `u -> v`, the wheel relation is

`x(v) - x(u) = q (mod 83)` for some `q` in one fixed unknown set `Q`, with `|Q| <= k` (the contemplated bounds are 27 or 30). Bodies may reset arbitrarily; this condition is still global because `x` and `Q` are shared. No plaintext equality or motif assumption is used.

Collapse repeated events to the simple directed support graph. Form its bipartite incidence graph with a left and right copy of every label. If an observed edge has difference `q`, color that incidence edge by `q`. For fixed `q`, distinct left endpoints cannot share a right endpoint: translation by `q` is a bijection on `Z_83`, and `x` is injective. The same holds with left and right exchanged. Thus each color class is a matching, so the bipartite graph has an edge coloring with at most `|Q|` colors.

For a bipartite graph, Konig's line-coloring theorem says its edge-chromatic number is exactly its maximum degree `Delta`. Therefore this condition is simply `Delta <= k`, where `Delta` is the maximum of distinct outdegree and indegree. That is precisely the existing degree necessary bound. The graph relaxation cannot narrow an unknown-Q wheel beyond that test.

This equivalence is only about the relaxed graph coloring. A coloring need not arise from any common coordinate assignment `x`, and it does not certify a wheel embedding.

## Tiny controls

The frozen synthetic control uses `Z_7`. A planted coordinate map `x(i)=i`, `Q={1,3}`, and ten selected edges satisfy the literal relation; the support has maximum degree 2. This is a positive embedding control.

A directed 3-cycle has maximum bipartite degree 1, so the singleton-color relaxation passes. Yet no injective coordinate assignment and singleton `Q={q}` can realize it: summing its three equations gives `0=3q mod 7`. Since 3 is invertible mod 7, `q=0`, which forces all three coordinates equal, contradicting injectivity. The synthetic program exhausts all injective assignments and all `q in Z_7` and finds no witness. This negative control shows why graph coloring is not sufficient; tightening it through cycle sums would return to the excluded additive/cycle-consistency family.

## Prior-work overlap and recommendation

The bounded prior-work review covered `notes/COMPLETION_AUDIT.md`, `notes/MODULAR_SHUFFLE_EDGES.md`, `notes/AFFINE_SHUFFLE_FOUR.md`, selected cyclic-wheel passages of `notes/INVESTIGATION_LOG.md`, and `scripts/wheel_constraints.py`. Those notes already document arbitrary cyclic-wheel work, fixed-difference graph constraints, degree/injectivity reasoning, triangle/common-neighbor additive projections, and conditional cycle equations. This proposal adds no new ciphertext discriminator and should not be run on the actual stream. A broader “colored Cayley completion” would require coordinate/cycle consistency and overlap with those prior additive/cyclic-completion tests, rather than supplying an independent cheap bound.

No actual ciphertext, numeric input, result time set, corpus, private fixture, or ninth record was read or used here.
