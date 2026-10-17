# Noita Eye Messages: reproducible checks and affine-test outcome

**Unposted draft, October 17, 2026.** The puzzle is unsolved. The user requested
an early wrap-up before the planned October 19 deadline.

## Affine deck test

We tested recovery of unknown initial decks with per-letter affine position
actions over 83 positions, or 101 positions containing 83 cards and 18 holes.
The declared framing removes c0 as metadata, processes the 15 header positions,
resets one common deck, reads forward, and applies each action before reading.

**0/4 fresh original keys were recovered:** all four 850-second solver checks
timed out. Withheld predictions were not assessed. The gate therefore released
**zero Eye or matched-null recovery runs**. No affine-family or C83⋊C41
exclusion follows. [Final record](https://github.com/vycdev/NoitaEyePuzzle/blob/1c232ff407b312e4f951810b59cc8dfa032be304/notes/AFFINE_WINDOW_SUMMARY_20261017.md),
[protocol and receipts](https://github.com/vycdev/NoitaEyePuzzle/blob/1c232ff407b312e4f951810b59cc8dfa032be304/notes/TRACK_A_AFFINE_OUTCOME_20261017.md).

A reviewed construction shows that a common unknown first action can be
absorbed into the arbitrary initial deck, preserving every output. The user
retained the original-key gate; historical timeouts remain failures.
[Correction and limits](https://github.com/vycdev/NoitaEyePuzzle/blob/1c232ff407b312e4f951810b59cc8dfa032be304/notes/SHARED_FIRST_KEY_IDENTIFIABILITY_20261017.md).
Prefix-reversal recovery also timed out on its public full-size example;
tail-rotation controls used known keys only. A 50-label bound applies only
to total, unrestricted 101-position encoders, leaving the declared
restricted-input model unresolved.

## Mod-101 and selection

We reproduced mvelzel's closures and tested sums, differences, alternating sums
and XOR across nested selection families. Label-permutation nulls preserve
lengths, shared headers, equality patterns and no adjacent repeats.

Cells show **unrestricted / marker-fixed exceedances**, each out of 20,000:

| Family | All moduli 2..257 | Primes 2..257 | Fixed 101 |
| --- | ---: | ---: | ---: |
| SMALL | 2 / 2 | 1 / 0 | 0 / 0 |
| MEDIUM | 15,284 / 16,226 | 5,273 / 5,356 | 26 / 28 |
| LARGE | 20,000 / 20,000 | 7,820 / 7,698 | 35 / 39 |

Broad prime-search rates are 38.49-39.10%; fixing 101 beforehand gives add-one
p=0.0018-0.0020. The frozen verdict stays **UNDETERMINED**, reflecting selection
and prior sensitivity. [Methods, limitations and reproduction](https://github.com/vycdev/NoitaEyePuzzle/blob/1c232ff407b312e4f951810b59cc8dfa032be304/REPORT.md).

**Discovery order:** mvelzel found the message/trie closures before scanning 74
wand comparisons. Fixed 101 assumes a prior absent at discovery; the no-prior
comparisons are relevant. The wand coincidence is weak, separately searched
support. [Archived account](https://github.com/vycdev/NoitaEyePuzzle/blob/1c232ff407b312e4f951810b59cc8dfa032be304/data/raw/mvelzel_readme.md#L434-L470).

## May 2020 comparison

Complete archive indexes contain 10,609 May and 12,144 October entries: 9,289
identical, 1,112 changed, 1,743 October-only and 208 May-only. Six later eye
decorations do not identify earlier ciphertext; the established message path
is native code. Five structural code patterns match October but neither May
executable. Changed implementation could evade them. **UNDETERMINED:** no May
message data or absence proof was obtained. [Inventory, matcher and limits](https://github.com/vycdev/NoitaEyePuzzle/blob/1c232ff407b312e4f951810b59cc8dfa032be304/results/may_phase_v1/INTERPRETATION.md).

Credit mvelzel for the numerical leads and Lymm for existing deck theory.
The superseded Lymm issue draft remains unsent.
