# Stationary homophones and per-letter round robin

No plaintext or decoder was recovered. The registered equal-plaintext window
assumptions force a stationary homophone class containing **73 of 83 cards**.
They therefore exclude a stationary three- or four-card-per-letter model.
Fixed per-letter round-robin emission also has an exact contradiction, even
when large pools and arbitrary starting phases are allowed. Both results are
conditional on the correspondence assumptions, not on language scores.

## Frozen assumptions

The initial marker is omitted. The nine bodies contain 1,027 symbols. The
218 aligned event pairs come from the previously registered first core, last
core, long-gap, bridge17, late30 and literal 13-symbol resynchronization
contexts. All their locations are saved explicitly in the artifact.

A stationary model uses one map from emitted card to plaintext class. Aligned
events in every registered context are assumed to be equal plaintext, so
their card labels must belong to the same class. Matching equality patterns
alone does **not** establish this premise.

A per-letter round-robin model further partitions the cards into disjoint
plaintext pools. Each pool has one fixed cyclic order. On every occurrence
of a plaintext class, its own counter emits the next card and advances by
one. The probe allows arbitrary per-message, per-letter initial phases.
It also allows forced components to merge into larger classes; it does not
assume that a union component is an entire pool.

## Exact stationary bound

Union-find computes exactly the classes forced by the aligned pairs. A
spanning forest records each union's event indices and observed card labels.
The resulting component sizes are

```text
73, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1
```

The singleton labels are `0,1,15,27,28,35,39,52,61,82`. All 83 labels occur
in the corpus. Consequently the minimum possible largest homophone class
is exactly **73**, and the maximum number of used plaintext classes is
**11**. Assigning each forced component a distinct class attains these
abstract bounds. That assignment is a constraint witness, not a language
codebook or an Eye decoding.

The individual registered nonliteral families already exceed pool capacity
four:

| Registered family | Aligned pairs | Minimum largest class | Fixed round robin |
|---|---:|---:|---|
| First core | 45 | 12 | Contradiction |
| Last core | 24 | 9 | Contradiction |
| Long gap | 42 | 19 | Contradiction |
| Bridge17 | 34 | 15 | Contradiction |
| Late30 | 60 | 16 | Contradiction |
| Literal resynchronization | 13 | 1 | Necessary conditions pass |

These are exact constraint consequences, not independent statistical tests
or probabilities of any cipher hypothesis.

## Round-robin contradiction survives optional merges

Let `S` be any mandatory component of one plaintext class. Project that
class's actual cyclic homophone order onto the labels in `S`. Even if other
components are merged into the class, this projection must still be one
fixed cycle on `S`. Removing the extra homophones cannot change which known
member follows another known member.

Therefore every observed successor in the stream projected onto `S` must
agree; predecessors must agree as well. A proper closed subcycle is also
impossible when other members of `S` exist. The probe checks these exact
necessary conditions without assigning the remaining pools.

For the 73-label Eye component, forward reading forces both

```text
2 -> 6   in east3, body indices 61 -> 62
2 -> 11  in west1, body indices 89 -> 90
```

These are adjacent observed symbols, all inside the forced class. They
require two different successors for card 2 and contradict a fixed cyclic
order. Indices are zero-based after marker removal; the corresponding raw
trigram positions are 62/63 and 90/91. The artifact includes the union forest
proving class membership and the original observed transitions.

Reversing every complete body and transforming all correspondence indices
leaves the stationary partition unchanged. Reverse reading also has a
verified projected-successor contradiction. This tests the same registered
physical correspondences in both directions.

## Controls and reproduction

Seed **831004** creates 27 randomly labeled disjoint pools: two of size four
and 25 of size three, totaling 83 cards. Random plaintext uses the real nine
body lengths and exactly the registered correspondence graph. Every message
and letter has its own random initial phase. The valid round-robin control
passes stationary capacities and projected-cycle tests in both directions.
Every inferred component remains inside its true planted pool.

The negative control changes one homophone choice while retaining its true
stationary plaintext class: east1 body index 1 changes card 12 to card 63.
The stationary model still satisfies capacity four, while the cycle model
fails with a verified successor witness in both directions. This separates
the cycle condition from the stationary-class condition.

```text
python scripts/homophone_probe.py
```

The script uses only the standard library and emits deterministic
`results/homophone_probe.json`. Its verifier rebuilds every union edge from
the ciphertext, verifies component connectivity and checks each transition
is consecutive in the projected stream.

These results do not reject randomly selected stationary homophones when
the conditional motif correspondences are removed. Shared pools, changing
codebooks, skipped counter advances, context-dependent symbols and other
encoding mechanisms are outside the tested round-robin rule. A surviving
partition would still require an independently justified decoder and
content for all nine messages.

## Plaintext-independent cyclic-pool lower bound

A separate test removes the equal-plaintext motif assumptions above. It tests
only this model: each label belongs to one fixed, disjoint pool; every
occurrence of a plaintext class emits the next label in that pool's cycle and
advances exactly once. Pool order and starting phase may differ by body.

Within one cycle, any two labels alternate when the body is projected onto
just those labels. Thus a pair such as `A ... A` with no `B` between the two
`A`s in the same body cannot share a pool. This condition is unchanged by
reversing a body. The compatibility graph joins pairs with no such conflict;
an independent set therefore certifies labels that must occupy distinct
pools. The frozen search found an independently verified set of 78 labels,
with explicit witnesses for all 3,003 pairs in that set. Only 10 of all
3,403 label pairs are compatible. An independent implementation also returned
78, and the saved small controls checked the certificate logic against an
exact oracle.

This excludes models with at most 77 pools under the stated rule. It does not
find an optimal pool assignment, key, plaintext, or language exclusion, and it
does not exclude general stationary homophony. The screen reused the isolated
first eight bodies (914 events, 83 labels) with initial markers omitted; it
did not inspect the ninth message. Skipped advances, changing membership,
overlapping pools, and other homophone rules remain outside scope.

Reproduction and audit records: [producer](../scripts/cyclic_pool_pair_bound.py),
[actual result](../results/cyclic_pool_pair_actual_v1/result.json),
[completion](../results/cyclic_pool_pair_actual_v1/COMPLETION.json),
[independent completion](../results/cyclic_pool_pair_independent_v1/COMPLETION.json),
[full comparison and witness replay](../results/cyclic_pool_pair_independent_v1/comparison_v1/attempt_04/COMPLETION.json),
and [source/protocol review](../results/cyclic_pool_source_review_v1/review.json).
The frozen protocol says “3321” pairs in one sentence; this is an arithmetic
typo: 83 choose 2 is 3,403, which is what the source's combinations loop
enumerates.

## Shuffled without-replacement pools

A broader bag model permits each class's pool to be emitted in a fresh
permutation whenever its current bag is exhausted. Pool membership stays
fixed; every bag contains every pool member once; each class occurrence
consumes exactly one member. Body starts and ends may fall partway through a
bag, and each body/refill may have an arbitrary order and phase. This differs
from the preceding fixed-cycle model, which requires the same order on every
advance.

For any pair `A,B` in one pool, each completed bag projects to `AB` or `BA`.
The body projection must therefore partition into such pairs, with at most one
unpaired symbol at either endpoint. There are two possible pair alignments.
If both alignments contain an equal adjacent pair, the labels cannot share a
pool. The first-eight screen found 876 compatible pairs and 2,527 conflicts
among all 3,403 pairs. Its independently verified 33-label certificate has
explicit witnesses for all 528 pairs, so this model requires at least 33
ordinary pools and excludes pool counts of 32 or fewer. The greedy
certificate is not an optimality claim. The independent replay compared all
3,403 pair statuses and verified the selected labels and witness coordinates;
an earlier independent graph-certificate error was preserved separately and
corrected in that replay.

The [opcode budget argument and controls](../results/pool_opcode_budget_v1/result.json)
give an additive extension: if at most `q` globally designated labels are
non-pool opcodes and their emissions do not consume, skip, or reset ordinary
bag members, deleting those labels leaves every ordinary pair projection
unchanged. A `b`-label incompatibility certificate then implies at least
`b-q` ordinary pools; here `K + q >= 33`, so one such opcode still requires at
least 32 ordinary pools. This does not apply to opcodes that alter bag state.

Reproduction and audit records: [shuffled-bag producer](../scripts/shuffled_pool_pair_bound.py),
[actual result](../results/shuffled_pool_pair_actual_v1/result.json),
[completion](../results/shuffled_pool_pair_actual_v1/COMPLETION.json),
[synthetic controls](../results/shuffled_pool_pair_controls_v1/result.json),
[corrected independent replay](../results/shuffled_pool_independent_v1/attempt_03/comparison_v5/result.json),
[source review](../results/shuffled_pool_source_review_v1/attempt_02/review.json),
[gate correction](../results/shuffled_pool_source_review_v1/attempt_02/addendum.json),
and [fixed-cycle result for comparison](../results/cyclic_pool_pair_actual_v1/COMPLETION.json).
Both screens reuse the isolated first eight (914 events, 83 labels, markers
omitted); neither decodes plaintext or examines the ninth. Other pool-selection
rules, language identification, and changing memberships remain open.

### Character-frequency ceiling, October 9

A separate, frozen test asks whether this family can support ordinary character
frequencies even when its inventory exceeds 32 classes. Every true pool must
be a clique in the same pair-compatibility graph. Weight each label by its
total occurrence count in the eight bodies. Each decoded character therefore
occurs at most **M**, the maximum clique weight, for every pool count, membership,
refill order and body phase under the stated model. This applies to spaces only
if spaces are ordinary encoded characters. It assumes one character per class.

The [exact enumeration](../scripts/pool_frequency_bound.py) finds **M=221 out of
914 events (24.18%)**, across 165 maximal cliques. Positive weights make maximal
cliques sufficient; a found clique alone would only provide a lower bound.
The [result](../results/pool_frequency_bound_v1/RESULT.json) retains all 83 weights,
the full compatibility graph and a 30-label attaining clique. Independent literal
pair projections match all 3,403 pair decisions; a different include/exclude
search with coloring bounds independently proves the same maximum. It does not
verify the producer's maximal-clique count or ordered enumeration digest.

This bound is **too loose to discriminate the registered spaced-source family**.
With eight nonempty bodies, ordinary single spaces between words, and no leading
or trailing spaces, `W=S+8` and `L=914-S`. Mean word length `L/W <= 8` requires
at least 95 spaces. The ceiling of 221 does not contradict that requirement.
It gives only the necessary lower mean `693/229`, approximately 3.026 nonspace
characters per word. No named language or plaintext is selected or excluded.
Pair compatibility is a relaxation: the attaining clique need not be a feasible
complete pool, nor extend to a legal full partition.

The [protocol](../results/pool_frequency_bound_v1/PROTOCOL.json),
[freeze](../results/pool_frequency_bound_v1/FROZEN.json) and
[review](../results/pool_frequency_bound_v1/REVIEW.json) record the exact scope.
The source and spacing predicate were frozen before this count test; the first
eight bodies and the earlier graph statistics were already used research data.
No ninth input, language corpus or unknown-key recovery ran. Before freezing,
1,024 complete five-vertex graph controls and four visible known-key pool plants
passed. An initial all-cliques implementation capped on a synthetic control;
the documented pre-freeze correction enumerates maximal cliques instead. The
60-second cap applies to enumeration, not preceding graph construction.

Decision: retain the character-count ceiling as a cheap necessary check, but
do not extend this non-discriminating result into more pool refinements, a
language menu or another recovery run. The broader shuffled-pool family stays
open subject to the existing constraints.

To recompute the maximum from the committed graph and weights without reading
any Eye packet or overwriting receipts, run from the repository root:

```powershell
@'
import json, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from pool_frequency_bound import weighted_cliques
r = json.loads(Path('results/pool_frequency_bound_v1/RESULT.json').read_text())
got = weighted_cliques([int(x, 16) for x in r['adjacency']], r['weights'])
assert all(got[k] == r[k] for k in got)
print(got)
'@ | python -
```

## Avoiding recent symbols within a pool

This separate selection model gives each plaintext class a fixed disjoint pool.
An occurrence emits a member absent from that pool's last `r` outputs, using
one uniform `r` across classes. There are no internal resets or skipped outputs;
arbitrary resets between bodies are allowed. If the same label returns with
`d` intervening ciphertext events, at most `d` outputs of its pool intervened.
Thus `d < r` makes the return impossible under every pool partition.

Two independent censuses, followed by a fresh root replay, agree on all 419
within-body consecutive same-label returns. No adjacent duplicate occurs.
Five `A-B-A` patterns give minimum `d=1`, ruling out every uniform `r>=2` in
this model. Their zero-based coordinates and labels are preserved in the
[complete replay](../results/recency_pool_root_review_v1/result.json).

At `r=1`, each such pattern forces A and B to share a plaintext class. The
five pairs are `(0,37)`, `(11,71)`, `(12,21)`, `(13,60)`, and `(19,43)`.
Their closure has 78 components over all 83 labels: a necessary **upper**
bound on pool count, not a lower bound or a full partition characterization.
With one character per class, every witness decodes to three equal adjacent
characters. This is a required property of a proposed text, not a language
exclusion. One pool trivially admits any stream without adjacent duplicates,
so mere encoder compatibility is insufficient to identify content.

The [opcode extension](../results/recency_opcode_review_v1/result.json) allows
globally fixed opcode labels outside the ordinary pools to change any recency
memory. If both A and B in a witnessed triple are ordinary, no opcode occurs
between the two As and the `r>=2` contradiction remains. Every pair must
therefore contain an opcode label. The five pairs are vertex-disjoint, so
at least **five distinct opcode labels** are necessary; four or fewer cannot
rescue this exact model. Ordinary outputs must have no additional state effects,
and hidden resets and context-dependent opcode meanings remain outside scope.
Five opcodes do not establish a feasible key or mechanism.

The opcode control source has an incorrect witness-field guard, and its proof
misnames the local reset trace. The independent review instead validates the
actual A/B fields and all five disjoint pairs from the root replay; it retains
both discrepancies. No ninth message or language corpus was used in these tests.

## Depth-one bound on observed plaintext classes

The initial full small-pool census strengthens the earlier 78-component upper bound
to **26 observed classes**. It retains fixed disjoint pools and avoids only
the immediately previous output of the emitting pool, allowing independent
resets between bodies but no internal resets, hidden outputs or opcodes.

A pool is legal exactly when each body's projection onto that pool has no
adjacent equal labels. Equivalently, every consecutive return of a member
must contain another member of the same pool between its endpoints. Both
implementations enumerate all 95,367 subsets of sizes one through three over
the 83 observed labels. One checks return-gap bitmasks; the independent audit
literally filters each body. Their complete ordered verdict streams agree,
as do all valid subsets: 3 singletons, 10 pairs and 77 triples.

For each label `a`, define `L(a)` as the smallest legal pool size found, or
the lower bound 4 if no pool of size at most 3 is legal. The histogram is
`{1: 3, 2: 8, 3: 19, 4: 53}`. Any legal pool `S` has `L(a) <= |S|` for each
of its members, so its contribution to `sum(1/L(a))` is at least one.
Summing over a partition gives
`K <= floor(3 + 8/2 + 19/3 + 53/4) = floor(319/12) = 26`.

The bound counts classes represented by observed labels. Unused symbols in
an actual pool do not affect the observed projection; wholly unused classes
do not contribute to `K`. A language with more than 26 letters is therefore
not excluded unless a separately justified content hypothesis requires more
than 26 distinct classes in these bodies. The 26 bound is not an attainable
partition claim, and `L=4` does not assert a legal size-four pool exists.
The five forced equal-character triples remain necessary. One pool still
fits structurally; no key, coherent text or all-nine mechanism follows.

The [complete independent comparison](../results/recency_cardinality_checkpoint_v1/REVIEW_RESULT.json)
checks all verdicts, valid subsets, exact rational arithmetic and source pins.
See the [literal projection result](../results/recency_small_pool_root_v1/actual/result.json),
[gap-mask result](../results/recency_small_pool_actual_v1/COMPLETION.json),
and [proof and reset scope](../results/recency_cardinality_proof_v1/proof.md).
Both actual scans completed within their frozen caps on the reused first
eight bodies; markers were omitted, and the ninth was not accessed.
The producer's execution marker uses replace-capable atomic writing despite
an exclusivity comment; the independent root replay uses exclusive creation
for all markers and results. Failed synthetic source attempts are retained.

A [weighted packing bound](../results/recency_packing_design_v1/proof.md)
was first validated with synthetic controls at that checkpoint.
If `W` is the maximum sum of `4-|S|` over disjoint legal pools of sizes 1--3,
then `K <= floor((83+W)/4)`. The family must contain every legal small pool
or a superset relaxation. An incomplete catalog or a capped maximization
incumbent cannot certify this upper bound. The completed refinement follows.

## Complete-partition eligibility and a 24-class bound

The packing refinement is now complete. On the initial 90 small legal pools,
an integer packing and a matching rational upper certificate establish exact
`W=18`, hence `K<=25`. A stronger eligibility condition then removes pools
that cannot be blocks in any full legal partition.

If `S` is a block of such a partition, its complement is a union of other legal
blocks. A union of legal pools is legal: an adjacent repeated label in its
projection would also repeat adjacently in the original block containing it.
Therefore both `S` and its complement must have legal projections. This is
stronger than checking `S` alone; for example, `{1}` is legal in `[0,1,0]`, but
its complement leaves `[0,0]` and prevents it from being a partition block.

Two independent scanners agree on all 95,367 ordered candidate verdicts.
The eligible family contains **2 singletons, 7 pairs and 52 triples**. Exact
minimum-size aggregation gives histogram `{1:2,2:7,3:19,4:55}` and reciprocal
sum `307/12`, whose floor remains 25. The producer incorrectly aggregated
maximum sizes; its `277/12` summary is withdrawn and must not support a bound.
The correction uses the independently saved root candidate family, since the
producer saved its verdict digest but omitted a complete candidate list.

Joint packing is stronger. Give labels `27,76` weight 3 each; labels
`3,7,8,15,31,53,65,70,82` weight 1 each; give every other label zero weight.
Every one of the 61 eligible subsets receives at least `4-size` weight.
No disjoint packing can reuse any label's weight, so its total is at most 15.
The saved eight-pool packing attains 15, proving `W=15` exactly. Thus every
full observed partition satisfies `K <= floor((83+15)/4) = 24`.

The [root comparison](../results/partition_rotor_checkpoint_v1/REVIEW_RESULT.json)
checks the complete candidate digest, counts, source pins and equality closure.
The [independent certificate audit](../results/recency_complement_certificate_review_v1/attempt_02/AUDIT_RESULT.json)
checks all 61 weight inequalities and the disjoint attaining packing. This does
not construct a full 24-class partition: the remaining large pools are a
relaxation. No plaintext, language identification or all-nine decoder follows.
All tests reuse the first eight bodies and omit initial markers.

A separate fixed-point equality rule merges a repeated label with the common
class of its interior labels whenever those labels are already forced equal.
Synthetic examples show propagation beyond initial ABA equalities, but the
actual closure still has only the five earlier merges and 78 components.
It adds no further actual constraint here.

## Constraint evaluation is not sufficient for text recovery

The corrected [incremental evaluator](../results/recency_decoder_controls_v2/result.json)
checks every return gap, including an empty gap for adjacent equal labels.
An independent physical simulator agrees on 29,484 additional tiny cases.
The first evaluator omitted empty gaps and compared clauses with the same
clause definition; its claimed physical validation is withdrawn and preserved.
Its synthetic pool counters also failed to reset between bodies as claimed.

Even a correct validator can trap a search. With bodies `[0,1,0]` and `[2,3,2]`,
both one pool and `{0,1}|{2,3}` are valid, but every single-label reassignment
from one pool is invalid. Swapping class IDs there changes nothing. A supplied
batch split works. Merge closure proves that suitable batch split/merge moves
connect every valid partition through one pool, but that proof does not discover
the required subsets. The [move audit](../results/decoder_gate_review_v1/review.json)
therefore prevents promoting a feasible one-pool initializer plus single-label
moves to an actual decoder. Coordinated proposals and full-text recovery controls
are still required.
