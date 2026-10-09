# Constructive baseline: a deck and a trie-counter stopping rule

October 9, 2026. **Executable synthetic baseline; not an Eye solution.**

The user requested a construction and a prediction instead of another chain
of checksum exclusions. This baseline uses the existing reversible deck family
and gives a mod-101 counter an explicit framing role. It emits no checksum
trailer and does not choose labels to hit a desired terminal residue.

## Exact mechanism

Use 83 cards, a secret initial permutation q0, hold position82, selectors
0..25 and81, and B=(0 1 ... 80), fixing81 and82. Each plaintext unit chooses
a selector p. Emit the old card at p; update q to q swap(82,p) B. A known-key
decoder locates the emitted card, recovers its selector, and performs the same
update. This is the [previously proved fixed deck family](DECK_DISCREPANCY.md).
The held card cannot be emitted next, so adjacent repeats within a record are
impossible. Each externally framed record resets to q0, giving identical
ciphertext headers for identical plaintext headers. Labels lie in0..82.

Maintain a ciphertext prefix trie across the records in one batch and one
counter z, initially zero. Whenever a record introduces a **new trie edge**
with label c, update z=(z+c) mod101. Previously present edges do not update it.
At the end of each nonempty record, close the batch if z=0. Thus the first
record boundary returning z to zero is the mandatory batch ending. The decoder
can reconstruct the same trie and stopping decision from ciphertext alone.
After a closed batch a new batch starts with an empty trie and counter.

Record boundaries and record order are external inputs. A finite source may
end with an open batch; the encoder does not append padding or guarantee a
return within a particular length. It cannot encode an arbitrary prescribed
nine-record source as a closed batch on demand. These are material limits.

The counter has exactly101 values, but the whole encoder also stores the
deck, trie and framing state. The trie is needed to recognize previously used
edges. This is a compact explicit specification, **not a proof of global
minimality**, nor an application of the earlier conditional101-per-deck lower
bound to this different, history-dependent state space.

## What is generated and what is still unexplained

Range, within-record no-repeat, shared headers and terminal trie closure follow
from the mechanism. Label frequencies are measured in a frozen synthetic batch;
flatness for one key is not a theorem, especially with repeated headers and
stopping-time selection. Uniform plaintext fixtures are controls, not a model
of an unknown natural language.

The trie-closing condition was selected because that feature is already known.
Reproducing it provides no new evidence for this model. Individual full-message
sums are not constrained: this does not explain why E1, E3 and E5 close while
the other six do not. Those published sums include markers, whereas the known
trie calculation omits them. Treating game markers as external framing would
be an additional unproved choice, not a hidden step in a complete explanation.

## Frozen prediction, before an actual-input test

Adopt the existing canonical record order
E1,W1,E2,W2,E3,W3,E4,W4,E5 and the already published marker-omitted body trie.
If these nine records are one complete first-return batch, **none of its first
eight record-prefix tries may sum to zero modulo101**. A zero at any earlier
boundary falsifies that framing rule; it would have stopped there.

The frozen protocol selects this order once. Do not try another order, skip
boundaries, add minimum lengths, or change resets after observing the result.
The first-eight packet is sufficient for this falsifier; no ninth raw data is
needed. The final ninth closure, 83-label reading and body framing were already
used to choose the model. This is therefore a retrospective necessary-condition
test, **not blind validation**. We cannot assert nobody in the community has
checked it. It is newly registered here; earlier researchers' complete search
histories are unavailable.

Passing would be weak evidence. A no-counter generator may also avoid the
eight earlier zeros, and must be compared under the same record/key/header
assumptions and conditioning on the already used terminal closure. No likelihood
ratio or successful holdout claim is authorized by this protocol. No actual
packet is opened by the demonstration script.

## How much weight mod101 deserves

The reported p approximately0.0002 belongs to a specified relabeling search
over primes, message subsets, trie constructions, offsets and directions,
with a separate marker-fixed policy. It is not a global probability covering
the original choice to investigate sums or prefix tries, or every later search.
The full historical selection process is unknown.

Message sums and the trie sum use the same labels and overlapping data. They
are not independent replications, even if their equations are linearly
independent. Do not multiply their significance values. The pattern is a clue
worth testing, with substantial selection uncertainty; it supplies no support
yet for a particular counter, deck, language or plaintext. A counter deliberately
framed to close is a construction demonstration, not confirmation of intent.
See the [original scoped review](../results/mod101_next_test_design_v1/review.json)
and [public source attribution](../REPORT.md#construction-clues).

## Reproduction

`python scripts/counter_deck_framing.py --output <fresh-result-path>`

The [protocol](../results/counter_deck_framing_v1/PROTOCOL.json) freezes four
visible keys/source seeds, an eight-unit shared header, fixture record lengths
80..140, a4096-record cap per batch and a60-second total budget. The length
distribution belongs only to the synthetic fixtures; it is not an inferred
Eye law. Full known-key roundtrip, header equality, repeat avoidance and
counter agreement must pass. Frequency summaries and stopping lengths are
reported without tuning thresholds afterward. These controls do not meet or
claim the gate for unknown-key recovery.
