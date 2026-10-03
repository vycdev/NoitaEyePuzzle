# Shared-key multiplier-shuffle certificates

This first necessary test rejects **81 of 82** modular shuffles for every
initial deck under the declared rank book. Multiplier **50** passes these
layers, then fails the independently checked
[coordinate propagation test](MODULAR_SHUFFLE_M50_FULL_KEY.md). Together the
tests reject all 82 zero-offset modular shuffles in this model. The Eye
Messages remain unsolved.

The saved [certificate](../results/modular_shuffle_edge_certificate.json)
contains every branch, finite witness, independent audit and control record.
The [checkpoint archive](../data/generated/modular_shuffle_edge_checkpoint_archive.json)
preserves 27 exact source/authority/result members. This experiment uses no
equal-plaintext window correspondence.

## Model and necessary equation

There are 83 cards. Emit the card at rank q, rotate it to slot zero, then pull
the fixed shuffle B: `new_deck[i] = rotated_deck[B[i]]`. This test takes
`B[i] = m*i mod83`, with every multiplier m from 1 through 82. Exact full-vector
comparison confirms all 82 are members of the earlier deduplicated 337-shuffle
menu, including its retained aliases for m=1,2,42.

The rank book is `Q={0,33,...,58}`: space and uppercase ASCII after subtracting
32. Each message body has a fresh common reset. One textual leading marker is
omitted; no marker action is inferred. Let x(c) be the unknown initial
coordinate of ciphertext card c. All 83 coordinates must be distinct.

At zero-based body event t, the deck has the form
`D_t[i] = D_0[a_t + m^t*i]`. Emission and the following update give
`a_(t+1) = x(c_t)`. Consequently, for every t>=1,

```text
x(c_t) - x(c_(t-1)) = m^t*q_t mod83.
```

These shuffles fix slot zero. A subsequent rank-zero emission would repeat
the preceding ciphertext card. The parser checks that no selected adjacent
cards repeat, so all interior ranks belong to `L={33,...,58}`. Rank zero
remains allowed at the first event. First-rank/common-offset equations are
omitted, making this a necessary relaxation. Fixed Q permits translation of
the difference coordinates, but supplies no free scale normalization.

## Fixed finite predicate

For each observed directed pair a,b, intersect all sets `m^t*L` from its
literal edge sites, and intersect the reversed pair with their negatives.
Call these original sets S0. An empty set is an immediate contradiction.

One simultaneous triangle pass then intersects each observed S0(a,b) with
`S0(a,c)+S0(c,b)` for its observed common neighbors c, modulo 83. Both operands
always come from the original snapshot. There is no iterative triangle
closure. An empty revised set supplies a finite triangle witness.

Finally, each root's observed neighbors need distinct coordinate differences.
If their revised domain union has fewer residues than neighbors, Hall's
necessary inequality fails. Two equal singleton domains also contradict
injectivity. The test performs no matching or key search.

## Accepted outcome and checks

The input consists of all 914 body events and all 906 within-message edges
from East1, West1, East2, West2, East3, West3, East4 and West4. Exponents reset
with the bodies; no crop, wrap or cross-message edge is added.

| Outcome | Multipliers |
|---|---:|
| Empty direct domain | 42 |
| Empty triangle domain | 38 |
| Duplicate singleton differences | 1 |
| No exclusion from the fixed layers | 1: m=50 |

The producer uses 83-bit masks and cyclic shifts. The independent checker
reconstructs ordinary sets from the input, forms Cartesian modular sums and
checks literal union cardinalities. It verifies all 81 saved witnesses and
fully replays the fixed predicate for m=50. The latter is a verified
non-exclusion, not SAT or a recovered key.

Both implementations check 82 independently generated identity-key controls,
each with 128 emissions and ranks `33+t%26`, and two impossible tiny graphs.
The independent controls transport each card's slot through the inverse
shuffle, rather than using the producer's deck slicing implementation.
Known true coordinate differences survive both domain layers.

The sole producer and independent post processes both exited zero. Sources,
authorities and input bytes passed their final held-file checks before
publication. The 3,714-byte raw CSV is hashed completely, including opaque
ninth-record bytes. Only the header and first eight physical records enter
UTF-8/CSV/integer decoding; the ninth message is not numerically decoded.

## Portable preservation and next work

```text
python scripts/modular_shuffle_edge_checkpoint_archive.py
python scripts/modular_shuffle_edge_checkpoint_archive.py --extract scratch/edge-checkpoint-copy
```

The default command checks exact member bytes, UTF-8, Python syntax and
authority links. It does not rerun arithmetic proofs. Extraction requires a
new directory and preserves the consumed receipts alongside their source.
The archive contains no raw CSV, private fixture, native dependency or cache.
The source drivers, rank/control definitions and independent verifier are
included for review and a separately scoped reproduction. These optional
artifacts do not add a scientific command to the default rebuild.

The subsequent full-key propagation test for m=50 finds a contradiction,
independently verified by replaying its domain removals. Its separate source,
receipt and certificate archive preserves this later result without changing
the earlier 81-exclusion checkpoint. Four other affine members of the old menu
have shifted rank constraints and remain a separate source proposal.
