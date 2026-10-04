# Common within-trigram axis permutation screen

## Model boundary and synthetic validation

The prior [fractionation source](../../scripts/breadth_fractionation.py) applies canonical base-five digit expansion, then block deinterleaving for periods 1–136 in forward and full-digit-reversed directions. Its scope note explicitly leaves arbitrary digit-position shuffles inside visible trigrams outside that screen ([BREADTH_SCREEN](../../notes/BREADTH_SCREEN.md)). The tested extension here is one global permutation from S3, applied to the three canonical digits of every cipher trigram before flattening and period deinterleaving. It is common to all labels (six choices total), not six independent choices per label.

An independently written matrix-oracle control agreed with the tested transform on 162,456 synthetic sequences covering all six permutations, both directions, periods through final-short-block cases, and base-five boundary values. A planted period-4 example with one nonidentity permutation roundtrips all eight synthetic bodies at support 20, while the identity transform of the same observed bodies has pooled support 101. Since merely renaming output axes preserves support, this is a counterexample to treating the input-axis permutation as an output-axis rename. Controls passed before the actual `STARTED.json` was written.

## Frozen first-eight screen

The exclusive start record froze the producer SHA256 `f70512ba1d9780ff7c97409bf88f8a593752199a8c31fa2bf1a9083df3a809fa`, original fractionation source SHA256 `26df7d89578e259efcbfadf45094bac69c4df821e402669e9e864d2e86b0a46e`, synthetic controls, source note and design. It parsed the expected input SHA256 from the v3 brief before reading the input; the observed isolated first-eight snapshot hash matched `f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa`. The input had eight bodies and 914 labels. No ninth data was accessed.

The frozen menu was five nonidentity S3 permutations × periods 1–136 × forward/full-digit-stream reversal = 1,360 complete settings. Every body reset block alignment; the final short block used its actual width. Fit support pools bodies 1–6, held support bodies 7–8, and the fixed criterion was pooled reconstructed-triple support ≤30. Periods beyond 136 are whole-body equivalent, so the period menu covers all distinct periods for these body lengths. The screen completed in about 1.08 seconds.

No setting passed the support cap. Minimum full support was 83; all ten permutation/direction groups had minimum 83. Fit minimum was 82 and held minimum 78 in every group. The complete full-support histogram across 1,360 settings was: 83:10, 108:1, 109:3, 115:3, 117:1, 118:2, 119:6, 120:33, 121:104, 122:196, 123:301, 124:411, 125:289. Each group's exact histogram and all per-period counts are retained in `actual_worker_result.json`.

This excludes only the fixed small-alphabet coordinate-block support criterion under these five common within-trigram permutations, periods, directions, resets and canonical base-five interpretation. It does not recover plaintext and is not a general fractionation, transposition, or cipher-family exclusion. The earlier identity result is described in `notes/BREADTH_SCREEN.md`; it was not rerun here.

## Artifacts

- `STARTED.json` SHA256 `1f37ff3fa03f81cc29a354c5bf6ba83c4a538aa4b67db25e3b92b4ea0ea47485`
- `synthetic_controls.json` SHA256 `a046519219b88cac584704ca754b9c0ef84261399ccdf62be59b21cdc8a75200`
- `input_binding.json` SHA256 `4121de74bf6e972569f1a3aa4ded8f647cb293c8d0bc21502346cbe5ac2dc9f2`
- `actual_worker_result.json` SHA256 `93f4f50f1527ed08275f0dc96996e353121c22faab698b2b6547b8c078262bbe`
- `completion.json` SHA256 `494d0623c53588d1a490bd651ec971227a9579cfbb5d43d3a41e3c43e2bbff0a`

A first preflight stopped before STARTED because the brief digest parser expected a Markdown quote prefix not present in the file. It had not opened or hashed the input. The parser was corrected to read the literal `SHA256:` field, and the complete frozen run above followed.
