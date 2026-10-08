# Addendum: upstream geometry and variant scope

This addendum follows a source-only inspection of `scripts/corpus.py`, `scripts/structure.py`, and the body-local fractionation ledger/source. These files were read as text only; none was executed or imported.

## Upstream physical-eye-to-value mapping is specified in source

The original report conservatively called the physical-eye-to-integer step source-referenced because its reviewed script began at `n`. `scripts/corpus.py` closes that documentation gap at the implementation-definition level:

1. `decode_engine` (lines 57–76) decodes the game's stored constants into an orientation-digit string. It removes the storage base-7 zero digit, extracts digits in base 7, subtracts one, and rejects values outside the expected orientation range. This is storage decoding, distinct from the later base-five trigram value.
2. `triangles` (lines 80–105) traverses paired physical rows in order. For each three-column cell it declares an up triangle as upper-left, upper-right, lower, and a down triangle as lower-right, lower-left, upper. It takes the three orientation digits in that listed order and computes `25*d0 + 5*d1 + d2`. It rejects incomplete/overlapping triangles and checks that every physical eye cell was used.
3. The inverse used downstream is exactly `n -> (n//25, (n//5)%5, n%5)`, as previously cited from `scripts/aki_25cell_source_screen.py:116–128`. These formulas are inverses on the orientation triples 0–4; this is positional base five, with leading zero retained. No observed-symbol sort or dense-rank mapping intervenes in this source path.

This establishes the declared and implemented transformation from decoded orientation rows to numerical trigrams. It is not a fresh run against raw constants or a byte-for-byte replay of archived corpus records; no raw input was opened. `scripts/structure.py:15,61–74` separately identifies the identity slot order as one of six permutations, tests all 36 independent up/down slot-order pairs, and also enumerates orientation-label renamings. Those are explicit alternatives, not silent stages in the canonical conversion. The source does not establish that base-five arithmetic is the cipher mechanism.

## Correction to the proposed marker variant

The first report proposed a fixed cyclic slot rotation selected by `marker mod 3`. That transform is already contained in the six-permutation-per-body superset of the recorded `body-local-fractionation-small-codebook` test. The test's scope is limited to its declared fractionation and shared-injective-codebook condition, but it means the marker-selected rotation cannot be presented as a new transform-level test of that same `<=30` codebook family. Its marker-to-order relation itself was not tested. Do not infer that the marker is understood or that larger/noninjective codebooks are excluded.

## A distinct open finite combination

A concrete untested representation combination remains outside the two neighboring menus:

> For body `i`, the leading marker selects a fixed slot permutation by `marker_i mod 6` in a named ordering of the six permutations. Omit the marker after it selects the order. Apply one common coordinate-fractionation block width `B` to the concatenation of the resulting body digit streams, carrying the block phase across body boundaries; do not reset the phase per body.

This couples each body's axis to its marker and fixes cross-body block alignment from cumulative body lengths. For body `i`, the phase is determined by the total preceding payload length modulo `B`; it is not a free per-body phase. A finite test can enumerate a predeclared bounded `B` menu and require the complete ordered decoded-vector record. Its distinguishing predictions are: (a) bodies with equal marker residue use equal digit-slot permutations; (b) a one-unit change in a preceding body length shifts all later block boundaries by one modulo `B`; and (c) the same shared codebook must explain vectors crossing every body boundary. The existing `joint-fractionation` node uses a common digit permutation, while `body-local-fractionation-small-codebook` permits per-body permutations but resets blocks by body and omits markers. The combined marker-coupled, carried-phase rule is therefore not asserted to have been tested by either result. This addendum proposes no actual-data test and changes no ledger status.

**Scope:** source audit only; no raw/corpus/scratch input read, no test run, no mismatch claimed.

## Source-chain detail and precision correction

The earlier sentence that `decode_engine` rejects values outside the expected orientation range was too broad: the function's check is `x not in range(6)`, so it accepts integer 5 as well as 0–4. In the canonical stream, 5 is used as the row delimiter: `normalize` checks the stream ends in `5`, removes that terminal delimiter, and splits rows on `5` (`scripts/corpus.py:109–149`). The normalized payload declares the five orientation labels as `center, up, right, down, left` and the row delimiter separately as 5. No actual decoded stream was opened to check its contents.

The source path now visible in `normalize` is: decode engine constants; compare that text with the named orientation transcription; split rows on delimiter 5; form physical trigrams with `triangles`; compare resulting integer values against the numeric CSV; and store the orientation labels, rows, triples, and values. This is an implementation-level provenance chain and cross-check specification. It was inspected as source only; this audit did not execute the chain or verify raw-byte identities.
