# A sourced recursive deck shuffle: exact equality-pattern test

This is a test of a particular published encoder, not a proposed Eye solution.
The source describes a solved practice cipher, separate from the Eye messages:
[mvelzel's practice #5 implementation](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/src/eye_mystery/practice_cipher5.py),
Git blob `1d41351bbcf7aed46b7add052f850679b8b1fbb2`.
The source supplies the operation and 42-rank alphabet; these are not selected
by scoring the Eye messages. We generalize its identity initial deck to every
permutation. No alternative shuffle, output convention, alphabet size, framing
or language search is included. No novelty claim is made.

## Encoder and inverse

With 83 distinct cards and plaintext rank p in 0..41, emit the card at position
p. Cut the deck from the front into packets of sizes p+1, p+2, p+3, and so on,
with a possibly shorter final packet. Reverse the packet order while preserving
the order within each packet. A known-key decoder locates the emitted card,
recovers p, and applies the same operation. This is a reversible construction.

The selected card is last in the first packet, and therefore moves to position
82. Since 82 is outside the plaintext ranks, adjacent outputs cannot repeat.
Identical plaintext prefixes from identical keys have identical ciphertext
prefixes. Uniform random label permutations give uniform label marginals, but
this is not a flatness guarantee for a selected key and source. No mod-101
observation follows. This mechanism is not a joint explanation of the Eyes.

This differs from a fixed insertion that preserves the unselected suffix:
the source shuffle reorders packets throughout that suffix.

## Exact test over every initial key

A label permutation of the initial deck only relabels every output. Hence the
equality pattern of a fixed rank word is independent of that permutation.
After the first output, the emitted card is at position 82; all other cards
are distinct and unseen. Each shuffle is invertible, so for every desired
post-first deck with that card at 82, there is an initial deck producing it
with first rank zero. Thus fixing that rank does not restrict the possible
subsequent patterns. This does not assert that the actual first plaintext
rank is zero. Relabeling this initial deck to the identity preserves the
equality pattern for the resulting rank word, providing a simple witness.

Track only the positions of labels that have already appeared in a canonical
pattern (first label 0, next unseen label 1, and so on). For a repeated label,
its next selector is its current position and must be in 0..41. For a new
label, branch over the unoccupied positions in 0..41. Apply the shuffle's
old-position-to-new-position permutation to every tracked label. Unseen cards
never need individual identities: their positions are exactly the complement
of the tracked positions. Memoizing failed states preserves exactness.

This search is necessary and sufficient for existence of a rank word producing
the pattern. Every successful word is independently encoded by the pinned
recursive source function and its output is canonicalized. A fully exhausted
failure excludes that pattern for every initial deck and every rank word of
this encoder. A capped search is UNKNOWN, never a forbidden pattern.

For example, an ABA ciphertext pattern forces the third selector to be the
new position of the last card after the second selector's shuffle. That map
has 24 possible values on the 42 selectors. This restriction alone can realize
every lag-two equality mask and does not identify plaintext. The full search
checks all label equalities and inequalities together, not just that mask.

## Frozen decision

First compare against literal enumeration of all rank words for deck sizes
2..6 and lengths 1..6, using selectors 0..ceil(N/2)-1. Compare every canonical
pattern without adjacent repeats, including impossible ones. The iterative
packet operation must also match the pinned recursive source for every
selector below the last position at those sizes and at size 83.

Then decide every canonical pattern of length 1..8 at size 83, selectors
0..41, with 200,000 search nodes per pattern and a 120-second total search
deadline. No threshold is tuned afterward. Only proven forbidden patterns
permit an Eye-input scan. If none is proved, stop without reading that input.

The conditional scan uses the historically reused first-eight body packet,
within-body windows only. All-nine public information is already exposed;
this is not a fresh holdout. Any forbidden window falsifies the entire stated
encoder family. Absence of such a window is compatibility only. No key search,
plaintext recovery, source identification or mod-101 claim follows either way.

Root is the sole writer. Reviewers own no paths and receive exact file
allowlists. Python standard library only. Reproduce in order:

```text
python scripts/recursive_packet_patterns.py controls
python scripts/recursive_packet_patterns.py patterns
```

Run `python scripts/recursive_packet_patterns.py eye` only if the saved pattern
result authorizes access. The protocol records source/input hashes, budgets,
prior knowledge and interpretation. The full public source copy is ignored;
only the one reviewed shuffle function is extracted through its AST and run.
