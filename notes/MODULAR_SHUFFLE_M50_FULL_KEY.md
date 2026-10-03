# Multiplier50 coordinate propagation

The last survivor of the [82-multiplier test](MODULAR_SHUFFLE_EDGES.md) is
excluded by a finite, independently verified contradiction. For m=50, 630
coordinate-domain reductions leave ciphertext card 13 with no possible initial
position. Together the two tests exclude all 82 zero-offset modular shuffles
for arbitrary common initial decks under the stated rank/reset premises.
The Eye Messages remain unsolved; no key or plaintext was recovered.

The [certificate](../results/modular_shuffle_m50_full_key_certificate.json)
saves the full removal trace, independent audit and controls. The
[checkpoint archive](../data/generated/modular_shuffle_m50_full_key_checkpoint_archive.json)
preserves 29 exact source, authority and result members, including 9 Python
sources. The archive has 825,889 bytes, containing 615,300 decoded member bytes.

## Fixed model and gauge

The model emits the card at plaintext rank q, rotates that card to slot zero,
then pulls the fixed shuffle `B[i]=50*i mod83`. All eight bodies reset to the
same unknown deck of 83 cards. The rank book is `Q={0,33,...,58}`: space and uppercase
ASCII after subtracting 32. One leading marker is removed as text; its action
is not inferred. No equal-plaintext windows, crops or cross-message edges are
used.

If x(c) is a card's initial coordinate, every body event i>=1 must satisfy

```text
x(current) - x(previous) = 50^i * q_i mod83.
```

No adjacent selected cards repeat, so interior q_i lies in33..58. The fresh
reader independently confirms that every first body card is 66. Rotate the
unknown common initial deck to put 66 at 0: first rank becomes 0, which belongs
to Q, and the selected-card-front deck after the first rotation is unchanged.
This justifies `x(66)=0` without losing a possible key. It provides no scale
normalization. The intended first character remains unresolved.

## Finite propagation and contradiction

The producer rebuilds every observed directed relation S0 from all906 edges
and their reversed signs. All 83 coordinate domains initially contain 0..82,
except the proven anchor singleton. It applies two necessary rules:

- Remove a coordinate u for card a when its neighbor b has no coordinate v
  with `v-u` in the original S0(a,b).
- When one card has a singleton coordinate, remove that coordinate from
  every other card's domain.

A sorted, deduplicated queue revisits affected relations until a contradiction
or fixed point. No matching, search, guessed completion or language score is
used. Every recorded ARC or SINGLETON step preserves all feasible keys. The
actual trace removes 2,624 coordinate values, including the 82 removed by the
anchor gauge, and ends with an empty domain for card 13.

The mathematical work limits are 6,889 total coordinate removals, 566,710 arc
events, 47,036,930 bitset support queries and 6,889 singleton-target checks.
These are finite bounds for monotone propagation, rather than adjustable
search caps. A resource or boundary failure would supply UNKNOWN, not an
exclusion.

## Independent verification and boundaries

The independent post freshly isolates and parses the first eight bodies,
rebuilds S0 as ordinary sets, and checks every removal against the domains
that existed at that trace step. It reconstructs the empty-domain witness
without loading the producer core or trusting queue telemetry. Both processes
exit 0. Root acceptance binds those actual process terminals to their receipts.

Two 128-event known-key positives use the identity initial deck and
`D0[p]=17*p+9 mod83`. All 166 true normalized coordinates survive. A fixed
six-edge bidirected triangle at phase 82 supplies the negative control; it is
an abstract impossible constraint subset, not a complete message fixture.
The independent controls generate outputs by transporting old slots through
inverse 5, independently of the producer's deck slicing.

The actual input is 914 body events and 906 interior edges from eight resets.
The exact 3,714-byte CSV envelope is hashed completely; only its header and
first eight physical records enter UTF-8, CSV and integer decoding. Actual
ninth-message bytes stay opaque. Each scientific process has its own marker
before custom code, controls or input access. Held source, authority and input
bytes pass final extent/hash/identity checks and handle closure before result
publication. These are observed stability checks, not atomic OS snapshots.

## Portable check and next work

```text
python scripts/modular_shuffle_m50_full_key_checkpoint_archive.py
python scripts/modular_shuffle_m50_full_key_checkpoint_archive.py --extract scratch/m50-checkpoint-copy
```

The default command checks byte hashes, UTF-8, Python syntax and authority
links. It does not interpret the numerical result bodies or rerun arithmetic
proofs. Extraction requires a new directory and preserves consumed receipts.
No raw CSV, private fixture, native dependency or cache is included.

This closes the zero-offset family under Q and the shared-reset model; it
does not establish the author's mechanism. The completed
[four offset-affine test](AFFINE_SHUFFLE_FOUR.md) separately rejects the four
related menu variants `B[i]=m*i+b mod83`, retaining legal interior rank 0.
Together these stages exclude all 86 affine actions in the original
337-shuffle menu under the stated premises. The other 251 actions and
arbitrary offsets remain outside this conclusion. Decoding all nine
messages with a reproducible, independently verified mechanism remains the
active goal.
