# An arbitrary-codebook test of the period-four collision cipher

This asks how many plaintext units the published arithmetic rule needs,
without assuming consecutive numeric codes. It is a family-level necessary
condition, not unknown-key recovery or a language-scoring experiment.

## Family and cancellation

Fix modulus 83, any nonzero scale a, any shared four-term key k, and one common
previous-plaintext reset p_-1. Every body resets the key phase to zero and has
no previous ciphertext: its first output is unbumped. Plaintext units map
injectively to an arbitrary fixed subset P of the 83 ranks. The rule is

`raw_i = a (p_i + p_(i-1)) + k_(i mod 4) (mod 83)`;

`c_i = raw_i + [raw_i = c_(i-1)] (mod 83)` for i>=1.

At later positions, the correction epsilon_i can be 1 only when
`c_i = c_(i-1)+1`. At those positions both choices are allowed; elsewhere it
is zero, including epsilon_0. The exact full-alphabet inverse analysis is in
[the collision-bump note](COLLISION_BUMP_AMBIGUITY.md). All choices are included
here; restrictions imposed by a smaller codebook can only remove choices.

Define

```text
R_i = sum_(j=0..i) (-1)^j (c_j - epsilon_j)
D   = k_0 - k_1 + k_2 - k_3
K_r = sum_(j=0..r) (-1)^j k_j.
```

Alternating summation cancels all interior plaintext terms. For i=4t+r,

`R_i - t D = a p_-1 + K_r + (-1)^r a p_i (mod 83)`.

For each phase r this is one common affine bijection across every body.
Therefore, for a fixed drift D and correction path, the number of distinct
values `R_i-tD` in phase r equals the number of distinct plaintext ranks
observed in that phase. Its maximum over four phases is at most |P|.
Minimize that maximum over all 83 drifts and all correction paths to obtain
a lower bound on every feasible codebook size. The other key components,
common reset, scale and arbitrary rank placements cannot reduce this bound.

Combining different phases may require more ranks: this method ignores that
coupling. It does not find the exact minimum full codebook or a physical key.
A small phase bound supplies no feasibility or decipherment claim.

This differs from the [older consecutive-book result](COLLISION_PERIOD.md):
rank placements are now unrestricted, but the earlier result allowed
independent initial states and a larger key-schedule relaxation. Neither
family contains the other. Independent resets/phases, a nonlinear output
relabeling, other repairs or longer key periods remain outside this test.

## Frozen question and evidence boundary

Test the existing first-eight marker-removed packet, in order
E1,W1,E2,W2,E3,W3,E4,W4. All observations in it have been extensively reused.
The historical table lists eight correction opportunities for these bodies,
giving 256 paths. The ninth body's two opportunities are not included.
The old all-nine count and public facts remain known; no holdout is claimed.

Before opening the packet, freeze this note, script, packet hash, complete
drift/path enumeration, budgets and a codebook cap of 40. A bound above 40
rejects this complete declared family at that cap; otherwise retain it as
inconclusive and stop. Report the numerical bound, without trying new body
orders, phases, resets, directions, caps or language models after the result.
No mod-101 assumption or plaintext correspondence is used.

The cap is an explicit source-unit assumption. A result above it would require
more units, not reject every character inventory, language, or syllable model.
The published source uses 83 syllable codes; this test cannot reject that
choice from a bound of 83 or less. The question is whether a smaller arbitrary
character codebook rescues its small-alphabet interpretation.

## Controls and reproduction

Literal encoders enumerate every period-four key and every one-body plaintext
of length 6 for moduli 2 and 3. Separately, enumerate every pair of length-4
plaintexts starting with zero for those keys. Group the actual encodings by
ciphertext packet and compute their minimum largest per-phase plaintext
inventory. Compare each complete minimum with the signed-integral method.
These are exact small encoder oracles, not sampled planted recoveries.

Four fixed nonzero scales on modulus 83 also check the cancellation identity
with known common resets on visible synthetic streams. Any mismatch or cap
forbids the Eye execution. Control budget: 60 seconds; actual budget: 30 seconds.
The checker preserves existing results and verifies frozen hashes on replay.
Python >=3.10, standard library only:

```text
python scripts/collision_period_inventory.py controls
python scripts/collision_period_inventory.py eye
```

Root is the sole writer. Reviewers own no paths and receive exact allowlists.
The protocol and compact receipts live in `results/collision_period_inventory_v1/`.
