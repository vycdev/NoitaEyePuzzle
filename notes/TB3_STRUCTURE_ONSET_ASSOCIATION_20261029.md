# TB3 structure and onset association — step 257

**The 256-packet synthetic cohort contains 11 primary onset packets; none of the nine associations passes Holm-9 at familywise .01.** The five easily met structure floors hit in 10 or 11 of 11 onset packets, while triangle agreements hit in 5 of 11; all six hit together in 4 of 11. No readable Eye text appeared or was sought. The result is conditional on this cohort and has two documented procedural deviations below; it is not an equivalence result, a structure-preservation theorem, a family discriminator or recovery-gate evidence.

## Population, selection and hit contrasts

The replacement V2 job, packet and score files match their closed seal and generated manifest. Exactly 256 TB3 originals were used, with 128 English and 128 Finnish, excluding T0, pilot, first-attempt and regeneration records. There were 256 distinct group, source-trial and key-trial IDs, recorded source and key hashes, and independently hashed canonical synthetic plaintext packets and supplied keys. Distinct identifiers and hashes do not establish independent draws. The 256 group/book/language/source/key joins are in [JOIN_AND_PRECHECK.json](../results/tb3_structure_onset_association_20261029/JOIN_AND_PRECHECK.json); all nine book counts agree with 234.

Primary onset used the full literal rule `b>=110.904`, `S2<=66`, `C6>=32.5091324`, `S2>0`, and `early*1000<=227*S2`: 5/128 EN and 6/128 FI. The separately exported E8-only predicate hits 6/128 EN and 6/128 FI, 12/256 pooled; it is descriptive sensitivity, not a replacement onset predicate or additional test. The structure floor hits are passages >=18, extras >=13, maximum offsets >=4, closures >=69, noncommuting >=119, and triangle agreements >=25 with any disagreement veto. UNKNOWN closure is a miss.

Each table cell below is **hits/misses**; onset sample sizes are 5 EN, 6 FI and 11 pooled, and the respective non-onset sizes are 123, 122 and 245. The final column is pooled onset hit rate minus non-onset hit rate in percentage points.

| Floor | EN onset | EN other | FI onset | FI other | Pooled onset | Pooled other | Difference, pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Passages | 5/0 | 115/8 | 6/0 | 114/8 | 11/0 | 229/16 | +6.53 |
| Extras | 5/0 | 120/3 | 6/0 | 118/4 | 11/0 | 238/7 | +2.86 |
| Maximum offsets | 4/1 | 119/4 | 6/0 | 121/1 | 10/1 | 240/5 | −7.05 |
| Closures | 5/0 | 114/9 | 6/0 | 112/10 | 11/0 | 226/19 | +7.76 |
| Noncommuting | 5/0 | 116/7 | 6/0 | 116/6 | 11/0 | 232/13 | +5.31 |
| Triangle agreements | 3/2 | 66/57 | 2/4 | 65/57 | 5/6 | 131/114 | −8.01 |

The all-six intersection is EN 2/5 onset versus 60/123 non-onset, FI 2/6 versus 62/122, and pooled 4/11 versus 122/245. There were **zero UNKNOWN closures and zero triangle-disagreement vetoes**, in both onset and non-onset strata. Exact risk differences by language and all cells appear in [RESULT_257.json](../results/tb3_structure_onset_association_20261029/RESULT_257.json).

## Scalar distributions and inference

The table gives minimum / median / maximum; these are descriptive, and the onset group is **truncated by the defining b, C6 and S2 inequalities**. Values are rounded here; exact fractions are in the result receipt.

| Language | Scalar | Onset min / median / max | Non-onset min / median / max |
| --- | --- | --- | --- |
| EN | b | 151.267 / 322.952 / 506.765 | 75.658 / 230.098 / 739.847 |
| EN | C6 | 40.658 / 164.400 / 351.055 | −28.888 / 97.886 / 572.199 |
| EN | S2 | 28 / 33 / 41 | 13 / 36 / 87 |
| FI | b | 136.676 / 367.105 / 549.402 | 67.888 / 210.485 / 860.936 |
| FI | C6 | 34.025 / 218.217 / 392.744 | −14.107 / 81.115 / 692.530 |
| FI | S2 | 23 / 34 / 44 | 13 / 36 / 73 |
| Pooled | b | 136.676 / 322.952 / 549.402 | 67.888 / 216.075 / 860.936 |
| Pooled | C6 | 34.025 / 164.400 / 392.744 | −28.888 / 87.842 / 692.530 |
| Pooled | S2 | 23 / 33 / 44 | 13 / 36 / 87 |

The six hit tests convolve the exact language-specific hypergeometric distributions. The three scalar tests convolve exact tie-aware distributions of doubled within-language midrank sums. All tails use inclusive absolute deviation from the conditional expectation, and Holm adjustment covers all nine two-sided tests. Every raw p-value below has the common exact denominator **1,434,905,290,183,680,000**. No adjusted p-value is <=.01.

| Outcome | Exact p numerator | Raw p | Holm-adjusted p |
| --- | ---: | ---: | ---: |
| Passages | 904299558142905792 | .630216 | 1 |
| Extras | 1434905290183680000 | 1 | 1 |
| Maximum offsets | 317950271709011550 | .221583 | 1 |
| Closures | 879863522626535769 | .613186 | 1 |
| Noncommuting | 947285336610811884 | .660173 | 1 |
| Triangle agreements | 1091040052338642080 | .760357 | 1 |
| b | 52153549979140762 | .036346 | .327117 |
| C6 | 61822046167051902 | .043084 | .344675 |
| S2 | 257976355131799995 | .179786 | 1 |

Exact adjusted fractions and decisions are in the result receipt. Conditional exchangeability within language is an assumption: onset was not randomized, and book/source heterogeneity can confound an association. The defining inequalities make b/C6/S2 comparisons selected by construction and incapable of providing independent evidence for a mechanism. Eleven onset packets do not establish equivalence or exclude modest differences when a test is nonsignificant.

## Pilot, verification and limits

Before the census, the fixed first four groups per language passed independently implemented integer/Fraction b/C6 and 64-lag recounts, a separately implemented full detector and structure audit, and supplied-key decode and re-encryption. Complete 256-row production-route fixtures passed; distinct missing, duplicate, corrupt hit, corrupt scalar, wrong-stratum, wrong-onset and truncated files all returned discrepancies. The zero-onset route correctly returned no significance. Tiny exhaustive permutations checked binary and tied-rank distributions, complements, degenerate strata, inclusive tails and Holm. The slowest fixed physical audit was 1.033 seconds; a conservative all-256-audit plus 300-second allowance was 565 seconds.

The frozen score-level power pilot used 2,048 seeded replicates, namespace 257000000, 5 EN/6 FI onset, binary probabilities .10 versus .95 and N(2,1) versus N(0,1) raw continuous shifts rounded to one decimal for ties; matched nulls used equal probabilities or distributions. After Holm-9, planted rejections were **2048, 2048, 2048, 2048, 2048, 2048, 2048, 2047, 2047** in floor order then b/C6/S2; the smallest one-sided 95% power lower bound was **.997686**. Null rejections in that order were **2, 0, 0, 0, 1, 0, 1, 4, 6**; 14/2048 had any rejection, exact 95% interval .00374–.01144. Individual binomial intervals and independent exact checks of four fixed planted/null replicate decisions are in [POWER_257.json](../results/tb3_structure_onset_association_20261029/POWER_257.json). These score-level instruments are not physical encoders and do not establish power for modest effects.

After the pilot passed, the pre-pilot code/input seal was rechecked and the analysis and inputs were frozen. Every ciphertext received a fresh b/C6/S2/early recount; 18 distinct packets (the fixed eight plus all eleven onset packets, with one overlap) were independently decoded and re-encrypted and received a full independent structure audit. A separate integer subset-sum implementation reproduced all nine exact p-values, independent table checks passed, and a clean owned rebuild matched census and aggregate bytes. No numerical discrepancies were found. Receipts: [frozen protocol](../results/tb3_structure_onset_association_20261029/FROZEN_257.json), [closed rows](../results/tb3_structure_onset_association_20261029/CLOSED_CENSUS_257.json), [validation](../results/tb3_structure_onset_association_20261029/VALIDATION_257.json), and [additional aggregate audit](../results/tb3_structure_onset_association_20261029/ADDITIONAL_AUDIT_257.json).

**Procedural deviations:** The 256 individual output rows were closed and hashed before aggregation, but the aggregate file was not separately hashed until after its table was inspected; it was independently regenerated byte-for-byte, but that later hash is not an earlier seal. During preparation two local step-234 audit scripts and a validation receipt not named in the requested manifests were also inspected. Neither deviation is erased by the passing numeric checks; see [sealing deviation](../results/tb3_structure_onset_association_20261029/SEALING_DEVIATION_257.json) and [access deviation](../results/tb3_structure_onset_association_20261029/ACCESS_DEVIATION_257.json). No Eye array, private fixture, historical answer, prohibited running output or source clone was modified.

Start 2026-10-29 19:02:25 UTC; the independent audit checkpoint was approximately 20:31 UTC, 5,315 awake seconds. All execution was serial, numerical pools were limited to one, and temporary/bulk outputs stayed in task-owned `generated/`. Reproduction commands and SHA-256/size entries are in [GENERATED_MANIFEST_257.json](../results/tb3_structure_onset_association_20261029/GENERATED_MANIFEST_257.json). Shared ledgers, map, README and AGENTS were not edited.

NEXT: Re-run this association with a fresh presealed aggregate and a separately frozen book-stratified design to assess source-mixture confounding without Eye fitting.
