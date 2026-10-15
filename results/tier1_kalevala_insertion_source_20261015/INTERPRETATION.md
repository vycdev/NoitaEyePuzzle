Status: Tier1 NOTHING for letters-only; CAPPED/UNCLEAR for letters-and-spaces.
October15,2026. No key, newly decoded text or SIGNAL. Original results preserved.

One arbitrary common83-card initial deck, one stationary injective FI30 rank key,
one fixed insertion depth k0..82. Emit selected card, remove and insert at k.
c0 metadata/c1 text/header15 carries, common reset. The all-nine full-source
hypothesis necessarily supplies full E1/W1/E2 windows of98/102/117 characters.
All three have exactly24 common opening characters and distinct next letters.

The pinned Finnish PG7000 is658,382B, retrieved October4. NFC/uppercase encoding
L deletes everything outside A-Z/ÅÄÖ; S replaces maximal outside runs by SPACE
and trims endpoints. Neither repairs words or chooses characters from outputs.
The entire archive, including front/back matter, is eligible. Normalized zero-based
offsets and duplicate origins are in ignored generated/SOURCE_WINDOWS.jsonl.gz.
Original bytes and normalized hashes permit exact source reconstruction.

| Source encoding | Role windows | Distinct triples | Inherited single rejection | Direct triple rejection | Unvisited |
| --- | ---: | ---: | ---: | ---: | ---: |
| L,468256 characters | 4,895 | 308,406 | 113,264 | 195,142 | 0 |
| S,539802 characters | 9,115 | 6,765,528 | 1,948,709 | 271,929 | 4,544,890 |

These are source combinations, not independent statistical tests. There are
308,424/6,815,994 original occurrence triples; exact full-window aliases are
collapsed. All14,010 single windows were tested;12,355 retain modular freedom.
No executed triple survives. S is incomplete: the unvisited cases remain UNKNOWN.
The one run stopped at900.015s/10:35:13UTC; the cap was not extended.

The existing insertion owner theorem supplies integer rows C_e=2(rank_e-k)
linear in82 fixed side signs z_i in {-1,+1}. Equal plaintext letters imply
(C_e-C_anchor)z=0. A directly checked F3 combination yielding e_i forces z_i=0
mod3 and is impossible. Identical integer C rows assigned different letters
also contradict injective ranks. First occurrences have no modeled row; their
order and sign/rank completion were not searched. This reuses existing community
model/mathematics documented in AFFINE_RANK_THEOREM.md, not a new theorem.

The raw RESULT counter label is wrong:468,726 is the total proof count, comprising
63,711 F3 linear products and405,015 direct integer-form contradictions. See
METADATA_CORRECTION.json. No outcome changed and no frozen byte was edited.
No side assignment, initial-order completion, actual re-encryption or decoding.

1,569 public assertions pass: packed F3 versus ordinary arithmetic;555 literal
rank identities; four valid given-key FI30 fixtures at depths0/20/62/82 remain
possible; four deliberately wrong all-A candidates have verified certificates;
normalization and duplicate-window triple counts are checked. These are not
unknown-key recovery or blind-gate successes. No p-value/reviewer/map entry.

Root subsequently checked all11 artifact hashes,14,010 saved source windows,
481,081 trial rows and all468,726 proof records against their saved event/text
references. All63,711 linear products were multiplied again with ordinary lists;
all405,015 direct contradictions have equal saved forms/different supplied
letters. No actual cipher test was rerun. The counter correction is confirmed.

This closes the L full-source/common-reset model through its necessary trio;
it does not exclude insertion with other plaintext, editions, framing or actions.
S remains unresolved. No new source search or stopped fitter was launched.

Reproduce with Python3.12 standard library from repository root:

```
python scripts/tier1_kalevala_insertion_source.py controls
python scripts/tier1_kalevala_insertion_source.py actual --out results/tier1_kalevala_insertion_source_20261015/generated/reproduction
```

INPUTS/MANIFEST pin source, integer-row dependency, inputs and11 output artifacts.
Use a fresh output path. gzip timestamps and the exact capped frontier can vary;
the normalized catalog and every individual test are deterministic. Bulk remains
ignored, including certificates, source windows and trials. The correction and
this interpretation were added after the executed manifest.
