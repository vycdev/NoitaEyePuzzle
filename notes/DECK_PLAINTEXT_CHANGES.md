# Testing a proposed one-symbol difference between E1 and W1

This is a retrospective test of a specific published content claim, not a key
search or a fresh holdout. Trapperl's [September findings, section 4.2](https://github.com/trapperl/noita-eye-puzzle/blob/0c5d461d4f5129e516005ee01505c2d9c1534935/FINDINGS.md)
suggest that E1 and W1 have identical plaintext through full-message position
50 except at position 26, in the fixed-insertion family. That inference comes
from sampled rematching rates. Our [earlier source review](EYE_SOURCE_UPDATE_20261003.md)
did not establish this content relationship. Here it has an exact necessary
test, independent of the language, key, insertion depth and initial deck.

## Invariant and scope

Let each plaintext symbol p select a fixed permutation F_p. The encoder is
`D <- D F_p; emit D(h)`, with one fixed readout h and one common initial deck
for the two aligned messages. D maps positions to distinct labels. All
permutations, books and reset orders are allowed. Fixed insertion is included:
emit the selected rank's card, move it to depth k, then read that card at h=k.

For two states D,E, put sigma=E inverse(D). A common action leaves sigma
unchanged. Thus throughout a run of equal plaintext, paired outputs must fit
one partial bijection: one left label cannot have two right images, and two
left labels cannot have the same right image. The branch output also belongs
to the new discrepancy when readout follows the update. This timing matters.

Under exactly one differing symbol at position 26, outputs must be identical
before 26 and must fit one partial bijection from 26 through 50. Test this
declared boundary directly. A conflicting pair falsifies that complete
one-change proposal, not the general cipher family. Passing does not prove
one change, identify any letters or supply a physical deck/key witness.

More generally, start with the identity discrepancy and split paired outputs
into maximal successive intervals admitting one partial bijection. The number
of new intervals is a lower bound on the number of differing plaintext actions.
Each such difference can change sigma at most once. This relaxation permits
arbitrary new label permutations, much more than any particular key permits.

Greedy longest intervals minimize switches: validity is hereditary under
taking subintervals, so extending the first interval cannot make the remainder
require more intervals than an earlier cut. Apply the same argument inductively.
Extend the initial identity interval maximally for the same reason. The checker
also compares with a separate exact dynamic program on all tiny paired words.
Reported greedy boundary locations are not inferred plaintext edit locations.

State-dependent updates, different keys/resets or unaligned action counts are
outside this theorem. Action-dependent readouts need a timing adjustment at
each changed action; they are not silently included. The conclusion is about
the action stream; a stationary injective plaintext-action map makes it a
character bound. No mod-101 premise is used.

## Frozen test

Use only E1/W1 from the existing first-eight marker-removed packet. One-based
full positions 2..50 are body indices 0..48; the proposed change at full 26 is
body index 24. Report the first direct conflict, plus the exact arbitrary-map
switch lower bound on these 49 events. No other windows or source comparisons
are selected after the result. A conflict before full position 50 also covers
the conservative interpretation ending at 49.

The first eight bodies are extensively reused and all-nine public facts are
known. No ninth holdout or new blindness is claimed. Before reading the packet,
freeze this note, checker, input hash, a 45-second control budget, and the rule
that any failed/capped control forbids actual execution. The prior protocol
supplies the packet hash without reopening its contents. Root owns new files;
reviewers are read-only on specifically named files and later the same packet.

Controls compare greedy and exact segmentation on all paired binary words
through length 5. They then check all two-action permutation decks of sizes
2 and 3, every initial deck, and all paired action words of lengths 5 and 4
respectively. The bound must never exceed true action Hamming distance; every
single-change case must pass the direct boundary test. These are deterministic
visible controls, not an unknown-key recovery gate.

Python >=3.10, standard library only:

```text
python scripts/deck_plaintext_change_bound.py controls
python scripts/deck_plaintext_change_bound.py claim
```

Frozen settings and compact receipts: `results/deck_plaintext_change_v1/`.
The public source copy remains in ignored `generated/`, with a hash and exact
URL in its source receipt; it is background evidence, not executable input.
