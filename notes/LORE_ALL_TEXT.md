# Every-English-cell finite crib screen

Every exact-body-length excerpt of every installed English translation cell fails to supply a joint nine-message plaintext under the precise common-reset prefix premise below. Unlike the narrower book pool, two normalization policies pass every binary prefix test, but both required three-message branch tests have exactly zero support. This is a finite source-pool assessment, not an Eye decoder or a claim that lore supplies the intended plaintext.

Run `python scripts/lore_all_text_probe.py --game-root "C:/Program Files (x86)/Steam/steamapps/common/Noita"`. With no argument it uses `source.installation` in the existing `results/game_assets.json`. This optional stdlib probe reads the installed CSV without starting the game, writing to its installation, changing the earlier book-lore files, or entering the offline corpus pipeline. It imports the frozen normalization, excerpt and support routines from `scripts/lore_crib_probe.py`; that source's hash is recorded in the result.

## Frozen source and enumeration

The version metadata is `9dbd52ced019a643169a2db02f46c77f8766c6e5`. The local `data/translations/common.csv` is 1,538,604 bytes, SHA256 `65bf2afded9ffaccb402eeae58685378448cf605c00ec0217d6da19869e9bc06`. Every data record having the English `en` field is retained: 3,706 cells, including 3,686 nonempty cells and all duplicate CSV records. The CSV has no Finnish `fi` column; this does not exclude Finnish material elsewhere. No new historical-build or Steam-signature provenance is asserted.

Each cell is independently normalized by one of the three previously declared rules: uppercase ASCII letters and space; uppercase ASCII letters only; uppercase with punctuation preserved. Literal `\n` becomes a newline before uppercasing, and whitespace is collapsed and stripped in the two space-preserving policies. The full literal rules remain in the imported helper and earlier note. No cells are concatenated, titles appended, placeholders expanded, padding invented, or phrases rewritten.

For body lengths `98,102,117,101,136,123,118,119,113` in E1,W1,E2,W2,E3,W3,E4,W4,E5 order, every contiguous excerpt at every valid normalized offset is enumerated. The leading marker remains separate. This is deliberately an unanchored source pool, including UI, spell and dialogue cells without semantic source ranking. Equal excerpt strings are deduplicated, with one exact source-key/CSV-record/offset/hash reference retained. Eligible source metadata and complete enumeration digests describe the pool without publishing game text. All partial binary supports on the two triples' six edges are saved as references and hashes, not proposed plaintext.

## Exact three-message prefix certificates

The prefix premise is selected-rank emission `c=D[p]`, one fixed **injective** character-to-rank map, a common initial full deck/reset state, and deterministic updates. Equal plaintext prefixes give equal states and outputs; the first different character selects different ranks and cards. Thus plaintext and ciphertext longest common-prefix lengths agree exactly. This does not hold automatically for arbitrary fixed-slot GAK actions whose emission preimages can coincide. No repeated-phrase interpretation is needed here.

E1, W1 and E2 have pairwise ciphertext prefix length 24. Their candidate clips must share one 24-character prefix and have **three distinct next characters**. E4, W4 and E5 require the analogous three-way branch after 20. For each shared prefix group, the exact support count sums products of clip counts over triples of distinct next characters.

| Policy | Eligible cells | First-trio shared groups / largest next-character union | Last-trio shared groups / largest union | Exact supported triples, first / last |
| --- | ---: | ---: | ---: | ---: |
| Letters and space | 79 | 5,259 / 2 | 5,148 / 2 | 0 / 0 |
| Letters only | 49 | 3,504 / 1 | 3,440 / 1 | 0 / 0 |
| Punctuation preserving | 86 | 5,727 / 2 | 5,606 / 2 | 0 / 0 |

Eligible means normalized length at least 98. Every group offers fewer than three next characters, so neither triple has any assignment. Either zero triple count excludes a full nine-clip assignment under this premise. Letters and space and punctuation preserving each pass all 36 binary prefix tests; this demonstrates why pairwise support alone is insufficient. Letters only has six zero binary supports. Whole-cell length matches also fail to supply all nine lengths.

The producer separately reuses the 177 conditional normalized-character equalities, omitting the first two columns of each registered window pair. This arc-consistency lane empties E1/W1/E2 for all three policies, without using the prefix premise. It remains a separate conditional interpretation of ciphertext isomorphs, not an established fact about plaintext. Surviving other domains do not prove any joint assignment.

## Calibration and reproduction

Grouped three-way counts match independent Cartesian enumeration in 240 synthetic cases. A two-next-character fixture passes all three binary edges but has zero triples; a three-next-character fixture has six supported triples. The imported controls additionally check 840 exact binary counts and a materialized nine-record synthetic anthology: all 1,027 characters encrypt and inversely replay under a literal common-reset 83-card selected-rank cipher, and all prefix and conditional-character support lanes accept its known assignment. Synthetic material is calibration, not game text or Eye plaintext.

Root independently parsed all 3,706 cells, applied separate regex normalizations, and rebuilt the pools without importing this producer. Direct comparisons reproduced all 108 binary support counts, 27 deduplicated pool sizes, and all six triple group counts, union maxima and zero support counts. Its set-based next-character enumeration found the same certificates.

A complete second run reproduced all 345,496 result bytes exactly. Outputs use UTF-8 with LF and contain no game snippets, source-prefix text, guessed phrases or timing-dependent values. Source offsets, keys, hashes, lengths and finite counts remain available for replay. No spoken video content was accessed and no new hint is attributed to FuryForged.

Other sources, reset policies, homophones, variable units, blocks, compression and framing remain outside scope. No plaintext, key or reencryption of the Eye bodies has been recovered.

Result `results/lore_all_text_probe.json` SHA256: `613faa0086a548bfa3390d93ecdc9fc0c5258dbfdcaba273092a096cf0939475`.
