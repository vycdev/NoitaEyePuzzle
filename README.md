# Noita Eye Messages

**Unsolved; updated October 9, 2026.** No recovered Eye plaintext, key or validated
Eye decoder. A reversible synthetic construction was built and rejected as an
Eye mechanism. No community-first discovery is established.

[Attribution correction](notes/SOURCES.md#october-9-lymms-formal-source-already-covers-two-local-theory-points):
Lymm's July 31 formal source already covers the deck-representation conclusion
and left-inverse caveat discussed in our local theory work. Our checked
implementations remain useful, but those points are not new community findings.

The [aligned plaintext profile](notes/ALIGNED_HOLD_PLAINTEXT.md) gives exact
same-position selector relations **conditional on the fixed-hold/common-reset
family**. Applying it to the existing [Finnish anthology hypothesis](notes/ALIGNED_FINNISH_SOURCE.md)
rejects all 4,056 first-trio candidates under the frozen character and framing
rules. This settles one source/model intersection, not Finnish or deck ciphers
generally, and supplies no decoded text. The broader [prefix-only test](notes/SOURCE_PREFIX_TREE.md)
remains compatible; the two tests impose different cipher assumptions.

The [recursive packet](notes/RECURSIVE_PACKET_RECOVERY.md) and
[unknown-wheel](notes/HIDDEN_WHEEL_GRAPH_BOUNDS.md#exact-unknown-step-recovery-gate-october-9)
solvers remain stopped at **0/4** planted recoveries. Their timeouts do not
exclude either cipher family; no new Eye recovery ran.

An [exact plaintext constraint](notes/DECK_PLAINTEXT_CHANGES.md) now rejects a
published one-letter-difference proposal for E1/W1: fixed-insertion decks require
a difference at full position 26 and another somewhere in 29..34. No letters
are identified, and the cipher family remains open.

The [counter-deck prototype's prediction is weak](notes/COUNTER_DECK_NULL.md).
Among 189 synthetic no-counter batches with the same final closure, 169 also
pass its no-earlier-zero test (**89.4%**). Independent code agrees on all 20,000
trials. The prototype remains a reference construction, not a selected Eye
mechanism; its three individual-message closures, frequency fit and plaintext
remain unexplained. This comparison does not settle whether mod101 itself is
intentional; [its discovery-selection limits remain explicit](notes/COUNTER_DECK_FRAMING.md).

Open the [research decision tree](research-map.html) for hypotheses, evidence,
exact scopes and stopped branches. The [detailed report](REPORT.md) retains the
historical record. The tree has 219 entries across seven routes; its 64 exclusions
apply only to their stated models and assumptions.

## Established

- The published game function and all 150 stored constants are reproduced by
  ordinary greedy base-7 packing. This explains storage, not the earlier cipher.
- The orthodox reading uniquely yields labels 0..82 among the 36 tested digit
  orders. Shared prefixes, no adjacent repeats and recurring equality patterns
  are real constraints; equal ciphertext does not prove equal plaintext.
- A static check of the October 15, 2020 retail initializer matches all **150
  packed constants, in nine ordered groups**, to the modern reference. File/chunk
  integrity and the local instruction paths were independently reviewed.
  Its [placement caller](notes/MECHANISM_SOURCES.md#october-9-tracing-the-placement-caller)
  has a side/parity check, with no special branch for the three closing IDs.
  The May build remains **unknown**, not evidence of absence.
  [Historical audit](results/historical_first_release_v1/EXECUTION_REVIEW.json).
- Provenance, scripts and scoped checks are recorded in the
  [data guide](data/README.md) and [report](REPORT.md).

## Three leads worth keeping

| Lead | Evidence | Missing step |
| --- | --- | --- |
| **Mod-101 construction** | Three message sums and the 918-edge prefix-trie sum close modulo 101. Relabeling controls give p approximately 0.0002 after the declared search correction. | A specified encoder that predicts the closure alongside the other structural patterns. The correction does not cover every historical search. |
| **Stateful/deck mechanisms** | Feedback can explain forbidden repeats and repeated structure. Community group-theory work supplies useful conditional restrictions. | One mechanism that also accounts for the numeric labels and mod-101 behavior. Shared ciphertext alone does not justify the identical-plaintext premise of an affine fixed-point exclusion. |
| **`lumikki` authoring clue** | CRC-32/BZIP2 matches E1's first high word with the documented byte-order conversion. | Evidence connecting that match to generation or content. The selected word, variant and byte order prevent a naive chance estimate; this is not a recovered key. |

The arithmetic leads were already public and are reproduced here. See the
[construction evidence](REPORT.md#construction-clues) and the
[affine scope audit](results/affine_shared_prefix_scope_review_v1/SCOPE_REVIEW.md).
A [synthetic full-S83 example](notes/DECK_DISCREPANCY.md) shows why long matching
passages alone cannot dismiss deck ciphers: outputs can agree while states differ.
The [isomorph audit](notes/DECK_DISCREPANCY.md#applying-the-bound-to-the-registered-eye-isomorphs)
connects that result to existing conditional deck rejections; a shared-action
interpretation and the reset policy determine which rejection applies.
**All nine messages already contributed to the checksum analysis.** Rechecking
message 9's published sum is not a fresh holdout. Any new test must distinguish
previously examined facts from a genuinely unexamined prediction.

## Built, tested and rejected

A [working encoder and decoder](scripts/joint_deck_cipher.py) combines an 83-card
swap/shuffle cipher with record markers and two-label checksum trailers. Its one
frozen batch roundtrips **9/9 authored texts**, preserves shared headers, has no
adjacent repeats, uses all 83 labels with approximately flat frequencies, and
reproduces both kinds of mod-101 closure. Independent replay agrees exactly.
**The checksum agreement is deliberately engineered, not evidence of the Eye
mechanism.** More decisively, real return distances reject every key in this
construction's common-shuffle, 27-rank, two-trailer family: any surviving moving
hold would need **at least 35 ranks**. No key recovery ran.
[Construction and limits](results/joint_deck_construction_v1/PROTOCOL.json) /
[whole-family rejection](results/joint_deck_construction_v1/ORBIT_RESULT.json).

## Stopped work

The legal-seed solver recovered **0/4 planted keys exactly**, with every selected
key off by one label. Independent score replay shows its objective prefers the
wrong key in **two** cases. The true key was absent from the finalists in **three**
cases, including one of those objective failures. All eight synthetic bodies
were fitted, with none held out.
More search alone cannot fix the objective failures.
[Diagnosis and replay](results/selection_state_checkpoint_v1/SCORE_PAIR_REPLAY_RESULT.json).

That solver version is stopped. The large-block coordinate search is also
deferred: all full-size controls capped, and the latest proposed bound tied the
existing bound on its one comparison. Historical exclusions remain valid only
within their recorded assumptions; neither result excludes a whole language or
cipher family.

The [pairwise insertion-graph route](notes/INSERTION_GRAPH_LIMIT.md) is also
closed on its old controls: existing coloring certificates cap its bound at
13, so a more exhaustive graph search cannot reach the required inventories.

## Working rules from here

New research must propose a concrete generator accounting for the known patterns
together, or test a property of an entire explicitly defined cipher family.
No more parameter-slice exclusions or repeated solver tuning. A solver must
recover at least **3/4 fresh planted keys exactly within a frozen budget** before
an actual-data run is considered, with matched nulls and independently checked
predictions also required. Passing is necessary, not proof of validity.

Use separate worktrees for concurrent implementation and evaluator-held answers
outside solver worktrees. Commit compact evidence and reproducible code, with
hashes for large generated outputs. See [agent rules](AGENTS.md).

To refresh the offline tree: `python scripts/build_research_map.py`, then
`node tests/test_research_map.cjs`. Before committing results, run
`python scripts/check_artifact_budget.py`.
