#74 one clock-dependent shared-shuffle GAK

Status: completed Tier1 compatibility negative, October16,2026. No SIGNAL.

One declared guessed key schedule, ASCII lumikki, motivates a changing rather
than stationary shuffle. mvelzel's public lumikki CRC observation motivates
the literal; it does not establish this schedule. Action order is the retained
FI30 keyword order LUMIK ABCDEFGHJNOPQRSTVWXYZÅÄÖ, rank1+index(ch). Pre-event
read D[r], swap0/r, then gather D_new[i]=D_swapped[S_t[i]]. S_t fixes0; the
emitted card stays there, excluding immediate repeats from nonzero ranks.

Seed1+CRC32/BZIP2(lumikki)=1955002029 resets once per message atc1. For every
event, generate a NEW permutation of1..82 by removal sampling from one
continuous Park-Miller stream,82 advances including size1. No RNG sampling
for the initial deck; no reseed per row/letter. The whole initial deck is free.
The preflight/source specify sampler binary64 arithmetic and update timing.

Preserve c0 metadata head-swap, decoded c1..15 header and carried body state.
The effective E1 deck is ANY permutation with E[0]=c0. Original-slot output
tokens under known plaintext must have the same equality pattern as observed
cards, including initial slot0<->c0. A two-way partial-bijection conflict is an
exact contradiction for EVERY original base deck. Compatibility alone would
not establish a common base across nonces or a complete decoder.

| Accounting | Count |
| --- | --- |
| Literal schedule / unchanged tablet first98 sources |1 /24 |
| Slot-two-cards / card-two-slots contradictions |15 /9 |
| Latest first contradiction / witnesses using c0 |c12 /1 |
| Compatible E1 maps / other-message trajectories |0 /0 |
| Reading arrays / full keys / substantive plaintext |0 /0 /0 |

This closes these24 fixed current-English-tablet L/S guesses under this ONE
schedule/frame for any initial deck. It does not exclude clock-dependent
GAK, other sources/keys/frames, or a common deck with different actions. No
keyword/phase sweep follows. The rule differs from70's stationary Q and73's
per-letter reset Q_r. No general isomorph, flatness or mod101 claim is made.

## Verification and reproduction

Before actual input, four public controls use seeds74300..74303 and c0 values
0/82/17/66. Gather and inverse-permutation scatter agree on560 states/token
events; given-key inverse/re-encryption returns all560 characters. Independent
modular-power RNG states reproduce all11,480 draws/140 clock rows. Source
maps recover57/59/65/59 true effective slots and correctly available novel
prefixes0/0/6/0 before unknown stops. Two negative-bijection toys pass.
These establish implementation correctness, not useful/full/blind recovery.
The unchanged alternate transition then verifies all24 certificates/2352
target events. No unknown entries filled, fitted solver or fresh holdout.

Python3.12 standard library; exact input SHA256/size and generated artifacts
are in MANIFEST.54's manifest regenerates the source pack if absent.

```powershell
python scripts/tier1_clock_shuffle_gak.py prepare
python scripts/tier1_clock_shuffle_gak.py actual
python scripts/tier1_clock_shuffle_gak.py check
```

Receipts are write-once. For fresh reproduction, import unchanged source,
set OUT to a NEW workspace generated/reproduction directory and DEADLINE to
a future operational UTC limit; prepare(), then actual() only after controls
PASS, then check(). Preserve all seeds, input pins, ranks, clock phases,
framing and stopping rules. Bulk clock rows and executed source stay ignored
with committed hashes. No new Tier2 entry/reviewer campaign was warranted.
