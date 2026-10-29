# Step 253 — Tier 1 handoff

Across 3,200 canonical synthetic rows and 256 completed fresh-TB3 V2 rows, all 3,456 within-cohort source/key units are singleton while the documented cross-cohort reuse remains explicit. The frozen language-stratified book-exchangeability study finds no Holm40 rejection at familywise .01, despite passing strong-effect count-level capability; sparse onset non-rejection does not establish homogeneity or a causal book effect.

| Tier | Idea/test | Result | Evidence and limit |
| --- | --- | --- | --- |
| 1 | Authenticate book/source/key units for the 19 canonical cohorts plus completed 234 V2 TB3 | COMPLETE: 3,456 rows/units, 20 cohorts; 256 shared-key, 512 shared-plaintext and 256 shared-baseline groups preserved across cohorts | [Report](../ONSET_BOOK_HETEROGENEITY_20261029.md); exact 32-file closure; no guessed trial-modulo book labels or pooled reused arms |
| 1 | Rehearse exact conditional book-heterogeneity instruments and power | PASS: 79 small exhaustive cases, ten exporter routes; .60 versus .01 gives 512/512 per design, lower95=.994166; .35 gives 511/512 and 510/512; .20 only 393/512 and 370/512 | Count-level Bernoulli instrument, 512 replicates/cell; cutoff .00025; matched controls 0/4,096; not physical source power |
| 1 | Two omnibus saved corner/onset book tests per cohort, conditional on language and margins | NO DETECTED HETEROGENEITY: 0/40 Holm rejections at .01; minimum adjusted p=.1831014; 234 corner/onset adjusted p=1/1 | 26 exact tails; 14 MC tails at 131,071 draws, floor 1/131072; complete 360-cell table and descriptive within-language leave-one-book-out rates; nonsignificant sparse onset is not homogeneity |
| 1 | Independent recount and sealed-table regeneration | PASS: 360 margins, 40 statistics/Holm decisions, all 26 exact tails and 72 production-permutation samples; byte-identical clean summaries | No post-freeze discrepancy; upstream 172/234 qualifications and T0 schema exposure retained; no Eye access, family weights, causal or recovery claim |

NEXT: Develop a conditional sparse-onset power design for moderate book differences using the frozen book margins and count-level instruments only, without new physical cohorts or Eye access.
