# Plaintext alignment and predecessor anchors

The two late 30-symbol ciphertext motifs cannot encode identical plaintext
actions from their first symbol in a fixed-slot permutation-action cipher.
They remain consistent with equal actions from the second symbol onward.
This corrects an alignment assumption; it does not recover the Eye plaintext.

Run `python scripts/predecessor_anchor_probe.py`. Its deterministic standard
library artifact checks all fourteen registered comparisons, preserves the
counterexamples, and exercises 300 actual random permutation/deck controls.

Let a deck map physical slots to ciphertext labels. Each plaintext action
applies a pull permutation, and then the fixed slot h emits a label. Immediately
before an equal action word, the previous ciphertext label occupies h in both
entry decks. The same word visits the same initial physical-slot trajectory
in both decks. Because each entry deck is bijective, the equality patterns
of `[previous ciphertext] + window` must match even when those decks differ.

Pairs 12 and 13 fail this necessary test:

| Window | Previous label | Positions within the window equal to that label |
| --- | ---: | --- |
| east4 at 68, length 30 | 26 | 22, 26 |
| west4 at 71, length 30 | 26 | none |
| east5 at 69, length 30 | 54 | none |

Indices refer to the original arrays, including the leading marker. For example,
equal full words would require the east4 return at relative 22 to have a return
to west4's predecessor too. It does not. This excludes the conjunction of this
emission convention and those full-word plaintext correspondences, rather than
every permutation cipher or the existence of an encoded message.

If the first compared action is unconstrained, its emitted label becomes the
predecessor anchor for the matching suffix. The original L-symbol ciphertext
window then consists of that anchor and L-1 subsequent outputs. Its ordinary
equality pattern must match. All fourteen registered windows pass this weaker
test, leaving 191 conditional action-equality columns instead of 205.

For a common label lookup and a physical action group G, the entry states after
the unconstrained actions still belong to the same conjugated group. Their
relative state map belongs to that group and maps all L observed ciphertext
labels, including the first anchor. Existing affine and projective coordinate
equations can therefore retain every original ciphertext pair under the weaker
suffix-action assumption. A solver equating the plaintext codes directly must
instead remove the first plaintext equality of every compared window.

The controls independently compare literal labelled decks with original-slot
trajectory simulation, using sizes 5, 11 and 83, arbitrary noncommuting actions,
and unrelated entry decks. Identical full action words always pass the augmented
test. Different entry actions followed by equal suffixes always pass the ordinary
window test; many fail the external predecessor test, as the Eye motifs do.

An emit-before-update mechanism is covered when its update always places the
just emitted card at one fixed physical slot, as in rotate-and-fixed-shuffle
models. Moving emission slots and ciphertext-dependent update rules require
separate analysis. No plaintext, alphabet assignment or key is supplied here.

An independent review reconstructed all28 full/suffix comparisons and every
saved raw conflict. A different old-to-new push-map/card-position simulation
reproduced all300 controls,61800 emissions and exactly239 different-entry
external-anchor conflicts.
