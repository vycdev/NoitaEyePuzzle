# Period-83 position schedules cannot enforce the observed no-repeat rule

October 8, 2026. **A conditional family exclusion, not a decoder.** Three
within-body repeat pairs contradict a position-only encoder whose output maps
repeat every 83 positions and guarantee no adjacent equal outputs for every
plaintext word. No wheel key, plaintext guess or numerical label interpretation
is needed. These are reused first-eight bodies, not a fresh holdout.

## Model and proof

For one body, suppose

```text
c_i = F_((i+offset) mod 83)(p_i).
```

Each F is an arbitrary deterministic map from the plaintext alphabet to output
labels. Every plaintext word is legal, and the encoder forbids adjacent equal
outputs for all such words across the entire phase cycle. The maps need not be
injective. Different bodies may have unrelated alphabets, maps and phase origins.
No state depending on earlier input or output changes those maps.

Let S_t be the image of phase map F_t. If S_t and S_(t+1) share a label, choose
its two plaintext preimages as adjacent input symbols at those phases. That
legal word emits the same label twice. Universal no-repeat therefore requires
neighboring phase images to be disjoint, including the last-to-first wrap.

Positions whose distance is +1 or -1 modulo 83 have neighboring phases. Their
outputs cannot be equal. This is true for every phase origin and every possible
map. In the registered bodies, the nontrivial distances are 82 and 84.

## Exact contradictions

Indices below are zero-based in each complete marker-omitted body.

| Body | First index | Second index | Equal label | Gap | Gap modulo 83 |
| --- | ---: | ---: | ---: | ---: | ---: |
| E3 | 19 | 101 | 47 | 82 | 82 |
| W3 | 12 | 96 | 48 | 84 | 1 |
| W3 | 23 | 107 | 11 | 84 | 1 |

For example, E3 puts label 47 in phase images 19 and 18 (before any common
phase shift), which are neighbors. Either occurrence proves that its plaintext
preimage exists; unrestricted adjacency would allow those preimages to produce
a forbidden double. Any one row suffices to reject the stated family. Separate
keys and phase origins for every body cannot repair a within-body contradiction.

The [protocol](../results/periodic_norepeat_v1/PROTOCOL.json) and
[source](../scripts/periodic_norepeat.py) were frozen before this calculation.
Controls exhaust 7,290 small phase-map assignments against literal adjacent
plaintext pairs, including 96 valid maps. Positive transcripts cover 5,238
small-model events and 12,000 events from twelve shuffled 83-cycle encoders.
An independent implementation enumerated all **52,347 within-body pairs** and
found exactly the three witnesses above, checking the pinned framing and hashes.
See the [result](../results/periodic_norepeat_v1/RESULT.json) and
[review](../results/periodic_norepeat_v1/REVIEW.json).

## Relation to clocked wheels and earlier work

The public [Azertinv illustrative encoder](https://github.com/Azertinv/noita_eyes_cipher/blob/359a5162d76bbc51f8fc5cc30e777eb16a829091/cipher.py)
uses a fixed shuffled wheel and its
[constant-clock scheduler](https://github.com/Azertinv/noita_eyes_cipher/blob/359a5162d76bbc51f8fc5cc30e777eb16a829091/scheduler.py).
It motivated this review; it is not an authored Eye mechanism or a claimed
solution. Only its README and these two source files were inspected; they were
not executed, and its sample plaintext file was not read.

More generally, every constant-clock 83-cycle wheel
`c_i = W(q(p_i) + s*i + offset mod83)` is included, for every nonzero clock
step, arbitrary wheel permutation and arbitrary plaintext rank codebook.
This test consequently covers more than consecutive rank alphabets. It makes
no claim that the public example's particular sample words satisfy the extra
universal no-repeat premise.

The earlier [translated-support bound](../results/clocked_rotor_peer_v1/DESIGN.md)
needs at least 37 codebook positions for a common-reset wheel and does not
assume universal no-repeat. It remains a different result. This new rejection
applies only when a position schedule is proposed as the structural reason
that doubles cannot occur. The broader wheel nodes remain open without that
premise. The proof is elementary; no community-first claim is made.

## Limits and reproduction

The observed absence of doubles does **not** prove they are universally
forbidden. A period-83 encoder that permits doubles but happens not to emit
one in these messages is not rejected here. Restricted input grammars, feedback,
history-dependent schedules and other periods also escape. This result supplies
no mod-101 closure rule and recovers no plaintext or key.

```powershell
python scripts/periodic_norepeat.py --controls-only
```

To reproduce the actual test, use the protocol's command with a fresh output
path. The script refuses to overwrite evidence, checks controls before opening
the pinned eight-body packet, and needs only Python's standard library.
