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

## Exact unknown-step recovery gate: October 9

An exact CP-SAT formulation was tested once as a substantive change from the
old swap annealer. It has no fitting objective or restarts. The model quantifies
over **every bijection** `x: labels -> Z83` and **every nonzero step set Q with
|Q| <= 27**, shared across bodies with independently chosen starting coordinates.
It imposes no plaintext-correspondence equations. Since Q is wholly free and
83 is prime, the declared affine equivalence `x'=a*x+b, Q'=a*Q` permits the
gauge `x[0]=0, x[1]=1`. No further key equivalence is granted.

All coordinates are distinct. Each within-body edge requires its modular
difference to select a true shared support Boolean; zero support is forbidden
and at most 27 Booleans are true. A candidate would be checked directly, then
blocked as a complete coordinate vector. Only a second solve proving
INFEASIBLE would establish coordinate uniqueness. Unused support Booleans are
not claimed recovered. See the [worker](../scripts/exact_wheel.py),
[runner/evaluator](../scripts/exact_wheel_gate.py) and
[frozen protocol](../results/exact_wheel_gate_v1/PROTOCOL.json).

Before packet creation, 233 tiny complete-permutation oracle comparisons
passed: 192 graph/bound cases at modulus 3, 40 fixed graph/bound cases at
modulus 5 and one self-loop negative. These compare feasibility and uniqueness;
they are root's execution controls, not an independent rerun. An independent
[source review](../results/exact_wheel_gate_v1/SOURCE_REVIEW.json) checked the
formulation, affine gauge, seal checks and explicit evaluator success statuses.
The [source/dependency freeze](../results/exact_wheel_gate_v1/FROZEN.json)
preceded fresh packet generation. Corrections before freezing remain recorded
in the protocol and source review.

Each of four fresh plants uses a random normalized 83-label key, 27 random
nonzero steps and iid uniform numeric source steps. Eight fitting bodies have
lengths 115, 115, 114, 114, 114, 114, 114, 114: 914 events and 906 transitions.
A separate 114-event stream was withheld. No repeated-header or natural-language
source law was imposed; these are capability controls, not a matched model
for Eye content. No plant was selected or rejected based on recovery or coverage.
All four happened to observe every label and every planted step in training.

The frozen budget was 60 seconds for the first solve, then 30 seconds for
uniqueness if a candidate existed, with a 120-second outer process cap. The
worker used OR-Tools 9.14.6206, one worker and random seed 20261009. Success
required at least 3/4 exact normalized keys, proved coordinate uniqueness,
all 906 numeric source steps and all 113 withheld output predictions.

**Result: 0/4. All four first solves returned UNKNOWN at the time limit without
a candidate.** No uniqueness solve or prediction comparison could proceed.
Zero correct-unit/output fields in the [evaluation](../results/exact_wheel_gate_v1/RESULT.json)
mean missing key/predictions, not incorrect guesses. The compact
[run record](../results/exact_wheel_gate_v1/RUN_RECORD.json) preserves all four
solver outputs and the preparation/seal hashes. After sealing, an independent
[audit](../results/exact_wheel_gate_v1/EVALUATION_REVIEW.json) verified those
hashes and physically re-encoded every training and withheld event from the
recorded keys and numeric steps. It did not rerun the optimizer.

The solver had only its copied worker and public packets in a separate folder;
answers lived in a sibling evaluator folder outside the repository. There was
no operating-system permission barrier, so this is procedural separation, not
technical blinding. A [storage incident](../results/exact_wheel_gate_v1/STORAGE_INCIDENT.json)
lost the first temporary exchange before any worker launched or answers were
read. Its packet hashes are preserved; no claim uses that discarded exchange.
Fresh packets in persistent host temporary storage were the only ones solved.

**Decision: stop this version.** No additional seeds, longer budget or tuning
on these plants; no Eye input recovery and no follow-on matched-null gate.
Timeouts exclude no family or key and prove no ambiguity. Reopening requires
substantively new structural inference and a fresh frozen capability gate,
followed by independent predictions and matched nulls. This test supplies no
Eye plaintext, language identification or mod-101 explanation.

### Reproduction

Recorded runtime: Windows CPython 3.12.10 with the
[pinned requirements](../results/exact_wheel_gate_v1/requirements.txt). From the
repository root, the following replays the published four seeds into a new,
persistent directory outside the repository. The directory must not exist;
the runner refuses to overwrite outputs. Replace the exchange path if needed.
Wall-clock search outcomes can vary by hardware. A published-seed replay is
not a fresh calibration and must not be used to tune this stopped version.

```powershell
python -m pip install --target results/exact_wheel_gate_v1/generated/_deps -r results/exact_wheel_gate_v1/requirements.txt
$wheelExchange = 'C:\Users\Vycto\AppData\Local\Temp\noita-exact-wheel-gate-replay'
python scripts/exact_wheel_gate.py prepare --base $wheelExchange --freeze results/exact_wheel_gate_v1/FROZEN.json --seeds 18051061279430851636 18372251993728584524 17087415397606763423 10433667814510990009
python scripts/exact_wheel_gate.py run --base $wheelExchange --deps results/exact_wheel_gate_v1/generated/_deps
python scripts/exact_wheel_gate.py seal --base $wheelExchange
python scripts/exact_wheel_gate.py evaluate --base $wheelExchange --output results/exact_wheel_gate_v1/generated/replay-result.json
```

Packets, truth and worker bytes are pinned in the committed records and can be
regenerated from these seeds. Dependency installations and replay outputs stay
in ignored storage; no bulk plaintext or dependency archive is committed.
