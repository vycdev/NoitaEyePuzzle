# Rotate to selected card, then fixed shuffle

This screen implements a reversible body cipher whose actions depend on the
plaintext selection through a cyclic rotation, followed by one common fixed
shuffle. The shuffle can be noncommutative with rotations. It is a different
mechanism from emit/swap-with-hold/fixed-B. No Eye plaintext is recovered.

The deck starts in one common order for each message. A plaintext position p
emits D[p], the deck rotates until that card is at index0, and a fixed
permutation B is applied as `new[i]=rotated[B[i]]`. Decryption locates the
observed card, records its index p, and performs the same update. This
recovers the numeric plaintext positions exactly given the initial order and
B. The emitted card then occupies `B.index(0)`; excluding that position from
the codebook forbids immediate repeats.

The finite declaration uses six initial orders: numeric, numeric reversed,
and first-occurrence ASCII+32 keyword orders for NOITA, MAGICK, BDMAGICK and
FINNISH. All remaining numeric labels follow the keyword. These are ordinary
hypotheses, not a recovered author key. Initial cyclic rotations would change
only the first decoded position, because rotation to the first emitted card
erases that initial rotation.

The fixed shuffles comprise identity; swap the top with every other position;
move top to every other position; move second to positions2..82; reversal;
both halves-first interleaves at cuts41/42 and their inverses; alternating
front/back dealing and its inverse; and every nonzero modular83 multiplier.
Exact permutation deduplication leaves337 shuffles and2022 total cases.

Every case decodes all1027 body symbols from the unchanged corpus, separating
the nine initial markers. The smallest common numeric plaintext-position
support is81, even omitting every first body event. Thus none of these cases,
or any initial cyclic rotation of their six orders, can use a common arbitrary
set of35 or fewer plaintext codes. No same-plaintext motif is assumed, and
the code set need not be consecutive. This is not an exclusion of the same
mechanism with an unknown shuffled initial order or arbitrary fixed B.

Three known-key positives use the actual nine body lengths and27 arbitrary
codes. Full decode/re-encryption and a separate materialized rotate/update
implementation check all3081 positions. Each withholds the ninth plaintext
stream from its training-support check, then recovers its exact positions
with the supplied key. The result explicitly makes no unknown-key recovery
claim. All337 named shuffles also pass240-step random roundtrips with shuffled
initial decks. A future small-support fit would still need a justified
letter codebook, meaningful text and independent validation.

```text
python scripts/rotation_shuffle_probe.py
```

The standard-library run takes about nine seconds on this host and writes
deterministic UTF-8/LF `results/rotation_shuffle_probe.json`. It saves every
order, shuffle and support count, with no optimizer or timeout.
