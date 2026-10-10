# H6 syllable source preflight ? October 10, 2026

UNCLEAR as a Noita mechanism; literal community inventory resolved. **0 Eye inputs, transforms, nulls or key trials.** No fetched code was executed/imported.

[Pinned H6](https://github.com/GarethLowe/Noita-Eyes/blob/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/tools/h6_hybrid.py) calls a corpus table imported from [finnish.py](https://github.com/GarethLowe/Noita-Eyes/blob/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/tools/finnish.py); the [cached table](https://github.com/GarethLowe/Noita-Eyes/blob/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/data/finnish_syllables.json) supplies the83 ordered units below. This is a community demonstration, not Noita source. Its size matches the Eye alphabet.

Provenance conflict: module documentation says Kalevala/PG7000; cache says `fi_11940.txt`. No title, raw source or corpus hash was verified. There are211,652 tokens/2,212 distinct units; top83 totals110,773 tokens (52.3373% coverage). Count ordering descends; ties27/28,50/51,62/63 follow encounter order. The approximation emits isolated consonants. Word boundaries/punctuation are absent; unsupported units cut control runs.

## Ordered cache inventory

| Rank | Unit | Count |
|---:|---|---:|
| 0 | ta | 6496 |
| 1 | ja | 4854 |
| 2 | si | 4360 |
| 3 | tä | 4017 |
| 4 | sa | 3572 |
| 5 | li | 2939 |
| 6 | ti | 2909 |
| 7 | ka | 2579 |
| 8 | a | 2573 |
| 9 | ni | 2558 |
| 10 | me | 2183 |
| 11 | o | 2161 |
| 12 | la | 2072 |
| 13 | lä | 2042 |
| 14 | le | 1891 |
| 15 | sä | 1874 |
| 16 | ko | 1736 |
| 17 | te | 1645 |
| 18 | mi | 1632 |
| 19 | nä | 1618 |
| 20 | nen | 1608 |
| 21 | hän | 1584 |
| 22 | ke | 1533 |
| 23 | ju | 1512 |
| 24 | ha | 1438 |
| 25 | ki | 1425 |
| 26 | se | 1361 |
| 27 | mut | 1342 |
| 28 | tu | 1342 |
| 29 | sen | 1332 |
| 30 | na | 1272 |
| 31 | on | 1253 |
| 32 | ri | 1208 |
| 33 | pa | 1204 |
| 34 | vat | 1128 |
| 35 | ten | 1063 |
| 36 | niin | 1037 |
| 37 | kin | 995 |
| 38 | he | 964 |
| 39 | e | 955 |
| 40 | t | 936 |
| 41 | kuin | 933 |
| 42 | ä | 922 |
| 43 | to | 893 |
| 44 | ma | 876 |
| 45 | en | 874 |
| 46 | va | 852 |
| 47 | pi | 848 |
| 48 | an | 834 |
| 49 | nyt | 829 |
| 50 | jo | 765 |
| 51 | len | 765 |
| 52 | hä | 752 |
| 53 | ei | 709 |
| 54 | sil | 707 |
| 55 | kä | 706 |
| 56 | ku | 675 |
| 57 | aa | 669 |
| 58 | s | 663 |
| 59 | vi | 662 |
| 60 | pe | 648 |
| 61 | mo | 642 |
| 62 | ro | 639 |
| 63 | pä | 639 |
| 64 | lan | 637 |
| 65 | as | 635 |
| 66 | ai | 626 |
| 67 | po | 619 |
| 68 | taa | 604 |
| 69 | tai | 596 |
| 70 | mä | 592 |
| 71 | tuo | 589 |
| 72 | vel | 580 |
| 73 | mas | 578 |
| 74 | mie | 576 |
| 75 | toi | 572 |
| 76 | vä | 570 |
| 77 | et | 568 |
| 78 | kai | 560 |
| 79 | ra | 554 |
| 80 | vät | 543 |
| 81 | den | 539 |
| 82 | k | 530 |

## Exact encoder and framing

`enc_pt_p4_fix(p, key, pi)` consumes numeric units. Key has four used residues; `pi` is ignored. It resets previous plaintext to0, previous ciphertext to absent, phase to0. Raw is `(p[i]+p[i-1]+key[i%4]) mod83`; equality with previous output adds1 modulo83. Then previous plaintext/output advance. Every message resets.

H6 uses random four-residue keys and shuffled cached runs sliced to lengths99,103,118,102,137,124,119,120,114 (total1036). It authors no keyword derivation or special16-symbol header. Its metric normalizer1027 differs from that length sum. This preflight did not rerun it.

The prior collision audit already proves exactly2^J inverse numeric paths per fixed key/reset, J counting successor-output opportunities. The historical73-unit necessary bound under its separate marker-removed framing does not reject83 units.

## Proposed literal-key follow-up ? not executed

One normalized starter keyword folds Unicode ordinals into four phase sums modulo83. Eight starters are listed with their residues in RESULT.json. Root will separately authorize the finite menu: full forward decoding, inspect suffix16 while retaining all header state/branches. A counted inverse DAG retains every collision edge/path; no readable branch-bit selection, beam or optimizer. Render exact units without guessing word boundaries, and verify numerical reencryption.

## Pins and regeneration

- `h6_hybrid.py`: 8860 bytes; SHA256 `04ce60cf6a90a5733afb69e6d7d47f8bef0a11588f3ae03ca086301ce4d68d88`.
- `finnish.py`: 6356 bytes; SHA256 `3f33881855c9f2c5e655c47144623e0a5c2310789fd99c641f11faa1bb77d71f`.
- `finnish_syllables.json`: 2555 bytes; SHA256 `c94c935e43cb89e168616211db9216c3986158ed1bf3e979527f21e74820c571`.

Cached source paths are `results/tier1_h6_syllable_preflight_20261010/generated/{h6_hybrid.py,finnish.py,finnish_syllables.json}`. The named source-manifest path in the older root audit is absent; no neighboring results files were searched.

With these exact cache snapshots present, run `python scripts/tier1_h6_syllable_preflight.py --repo . --workspace .`. This uses only stdlib AST/JSON and exact named local receipts; it never reads Eyes or executes the snapshots. INPUTS.json records authorized paths/acquisition, RESULT.json records the size/hash manifest.

Exact fresh-cache restoration: `python scripts/tier1_h6_syllable_preflight.py --repo . --workspace . --restore-source`. Only missing snapshots are fetched and pinned before static parsing.

- `https://raw.githubusercontent.com/GarethLowe/Noita-Eyes/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/tools/h6_hybrid.py`
- `https://raw.githubusercontent.com/GarethLowe/Noita-Eyes/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/tools/finnish.py`
- `https://raw.githubusercontent.com/GarethLowe/Noita-Eyes/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/data/finnish_syllables.json`

Tracked helper: `scripts/tier1_h6_syllable_preflight.py`; its exact hash/location is in RESULT.json. Historical acquisition receipts and original generated helper remain unchanged.
