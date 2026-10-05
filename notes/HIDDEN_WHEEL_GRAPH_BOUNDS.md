# Hidden cyclic wheels: graph constraints without plaintext alignment

Two independently checked first-eight screens now constrain a hidden static
cyclic order without assuming that repeated ciphertext windows share plaintext.
No key, content, or all-nine decoder was recovered.

## Shared model and data scope

Let one unknown bijection x assign the 83 labels to residues modulo 83.
Every within-body directed adjacency u to v requires
`x[v] - x[u] mod 83` to belong to one shared allowed-step set Q. Each body may
begin at an arbitrary state. Initial markers are omitted. The eight bodies
are reused research data, not an untouched validation set.

The support graph contains an edge for each observed adjacent pair, with no
edge inserted between bodies. Its 764 distinct directed edges have no loops.
The tests require one common static coordinate map; they do not cover keys
that change between bodies or during a body. An arbitrary nonlinear update
need not satisfy the model.

## A small certificate for Q = {0,33,...,58}

Distinct labels have distinct coordinates, so their difference cannot be zero.
For three steps from 33 through 58 around a directed triangle, the integer
sum lies from 99 through 174. It must be 166, the only multiple of 83 in that
range. Every triangle step is therefore at least 50.

For a mutual edge u to v and v to u, let d be `x[v]-x[u] mod 83`.
Both d and 83-d must lie from 33 through 58, so d lies from 33 through 50.
A triangle u to v to w to u forces d=50 and the other two steps to be 58.
Two distinct such witnesses w would occupy the same coordinate. A triangle
in the opposite direction instead forces d=33, which cannot coexist with
the forward orientation at the same anchor pair.

The [producer](../results/wheel_triangle_actual_v1/result.json) finds 37
contradictory mutual anchor pairs out of 49. Each certificate uses six edges:
18 have two forward witnesses, 13 two reverse witnesses, and six have both
orientations. The [independent actual audit](../results/wheel_triangle_actual_independent_v1/result.json)
rebuilds the graph, verifies every edge position, and confirms that no
qualifying anchor pair was omitted. This excludes this fixed Q under the
shared model, without a plaintext-equality premise.

## All interval offsets at once: at least 40 positions

Let R2(u) be the set of distinct endpoints reached by exactly two directed
edges in the loop-free support graph. A path u to w to v yields
`x[v]-x[u] = (x[w]-x[u]) + (x[v]-x[w]) mod 83`.
The two recorded edges may come from different bodies or different times:
the equation needs only the common static coordinate map, not matching
plaintext or the occurrence of that two-step sequence in a message.

Suppose all nonzero steps are contained in a cyclic interval of k positions.
Its sum with itself has at most `min(83,2k-1)` distinct residues. Adding zero
as another allowed step does not change this upper bound for loop-free edges,
because those edges cannot use zero. Injectivity therefore gives
`|R2(u)| <= min(83,2k-1)`.

The [actual screen](../results/wheel_twohop_actual_v1/result.json) finds
**78 distinct endpoints from label 26**. Thus k must be at least 40.
This excludes every interval width from 1 through 39, at every cyclic offset.
It also covers a common nonzero scalar multiple of such an interval, because
that scalar can be absorbed into the unknown coordinate map. It does not
normalize an interval's offset away.

The [independent audit](../results/wheel_twohop_actual_independent_v1/result.json)
recomputes all 83 endpoint counts and verifies all 78 target/intermediate
paths and their 156 cited edge positions. It also independently checks the
cyclic interval arithmetic at every width and offset. Width 40 or greater is
not proved feasible. An arbitrary nonconsecutive step set is outside the bound.
The fixed-Q result above is a narrower case, with a smaller certificate; these
are not disjoint exclusions or independent statistical discoveries.

## Controls and preserved attempts

The [triangle implementation](../scripts/wheel_triangle_obstruction.py)
passes all 69 loop-free tiny graph cases through three vertices at modulus 83,
four literal-assignment negative controls, two valid mutual-edge triangles,
and 16 planted 914-event streams. An
[independent replay](../results/wheel_triangle_independent_v1/review.json)
preceded the actual run.

The [two-hop implementation](../scripts/wheel_twohop_support.py)
checks body boundaries, endpoint deduplication, self-loop removal, a negative
whose degree alone passes, and all 492 nonempty interval Cayley graphs for
moduli 3 through 11. The
[independent source review](../results/wheel_twohop_source_review_v2/review.json)
replays them. Its initial incorrect expectation of 555 cases was recorded
before inspecting outputs; the arithmetic correction to 492 and both attempts
remain preserved. A separate
[theorem calibration](../results/wheel_twohop_independent_v1/review.json)
includes full-size controls and a valid noninterval step set that violates
the interval bound, checking the scope limitation explicitly.

The parallel [interval design](../results/wheel_interval_pair_design_v1/attempt_02/SUMSET_DESIGN.md)
also passes positive and negative controls. Its earlier, more expensive
two-anchor matching attempt reached its 60-second limit and remains
UNKNOWN_TIMEOUT. It supplies no actual-data exclusion.

All actual runs created fresh STARTED records before opening or hashing the
isolated input. The expected input digest was parsed from the literal field
of the existing brief. No ninth body, raw corpus, or private language fixture
was accessed in these follow-ups. The graph bounds are exact necessary
conditions; they do not provide probabilities for the remaining methods.

## Next discriminating work

Repeating the closed interval family is unnecessary. A fixed-wheel return
needs a materially different step set or key policy, and a full-size known-key
recovery control before an actual optimization run. A surviving local filter
alone does not establish a global coordinate assignment, let alone content.

The first [unknown-step recovery prototype](../results/unknown_step_wheel_recovery_v1/COMPLETION.json)
has now tried two fixed synthetic 914-event plants with 27 arbitrary nonzero
steps. The optimizer receives only the fitting streams and step-count limit.
Neither affine-equivalent key was recovered. Training uncovered edges fell
from 495 to 281 and from 483 to 311, while held-out step coverage was only
56/113 and 46/113. The planted keys cover all 906 fitting edges and all 113
held-out edges. This bounded heuristic result is UNKNOWN and demonstrates
that this optimizer is not ready for an actual key search. It supplies no
evidence against the arbitrary-step model itself.

The producer omitted the fitted keys from its original output. The
[unchanged replay](../results/unknown_step_wheel_recovery_replay_v1/result.json)
now retains both complete candidate keys and learned step sets, and independently
recomputes their coverage and affine-equivalence metrics. All reported values
match. Earlier peer replay attempts failed during preregistration, encoding,
setup or schema handling before either optimizer call; their provenance
records remain preserved. This output-retention repair did not tune the
optimizer, change its inputs, or add an actual-data experiment.
