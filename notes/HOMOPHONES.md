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
