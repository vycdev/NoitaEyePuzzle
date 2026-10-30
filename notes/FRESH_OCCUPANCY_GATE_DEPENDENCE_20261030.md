# Fresh early/late occupancy dependence — step 639

**FAILED_CONTROL (ordering); results are exploratory. No readable unknown text appeared or was sought.** In 128 fresh paired synthetic blocks, K0 and LF4-TC6 had J/R/C counts 60/4/3 and 31/40/10 respectively. The pre-pilot writer did not include all requested J-versus-gate bootstrap summaries, and some instrument controls were completed after the initial pilot. The same pilot was replayed after those controls, but that does not restore the requested pre-pilot preparation order. Main was generated before the missing bootstrap coverage was noticed. This is not a controlled confirmation, family preference, causal finding, Eye fit, threshold change or recovery credit.

## Frozen definition and sample

The [specification](../results/fresh_occupancy_gate_dependence_20261030/SPEC.md) was recorded before the first pilot. It follows 597/598 source/key law and the 582 nine-book TB3/A+BE3 source, with namespace 582000000. The 65-file inherited closure authenticated; [pins](../results/fresh_occupancy_gate_dependence_20261030/PINS.json) include the completed input manifests and notes. K0 and LF4-TC6 share plaintext, book and key core within each block. Fixed trial selection takes the first eight IDs per language from 639000000+ for the excluded pilot and first 64 per language from 639100000+ for main. All 128 main pairs completed, with no replacements; [allocations and attempts](../results/fresh_occupancy_gate_dependence_20261030/ALLOCATIONS_AND_ATTEMPTS.json) retain source/key attempts and rejections. EN book counts are 22/21/21; FI counts 11/11/11/11/10/10.

J requires passages ≥18, extras ≥13, closure ≥69 and not UNKNOWN, noncommutation ≥119, triangle ≥25 and zero conflicts. B is 45≤S2≤95, A is recurrent occupancy1–4≤6/144, D is recurrent occupancy5–8≥8/144. Each pair must have an observed positive common opening and a first mismatch at d; lag1 is d+1. Actual observed opportunities and integer cross-products set A and D; zero opportunity is unavailable, never a pass. R=B∧A∧D, C=J∧R with zero doubles. Offset and E8 are descriptive.

## Counts and dependence

All pattern counts below are in B/A/D order 000,001,010,011,100,101,110,111. They sum to the indicated denominator; failures can overlap.

| Family | All 128 patterns | Among J patterns | J / R / C |
|---|---|---|---|
| K0 | 5, 34, 1, 2, 16, 64, 2, 4 | 1, 16, 0, 1, 8, 29, 2, 3 | 60 / 4 / 3 |
| LF4-TC6 | 5, 4, 24, 9, 10, 12, 24, 40 | 3, 2, 6, 4, 1, 2, 3, 10 | 31 / 40 / 10 |

A/D tables below are 00,01,10,11: A is the row, D the column. The conditional difference is P(D|A)−P(D|not A). Odds ratios are cross-products with no pseudocount; an unavailable denominator or zero odds denominator yields null. No main occupancy denominator was zero.

| Family / scope | A/D table | Covariance | Conditional difference | Odds ratio |
|---|---|---:|---:|---:|
| K0 / all | 21, 98, 3, 6 | −0.01025 | −0.1569 | 0.429 |
| K0 / J | 9, 45, 2, 4 | −0.01500 | −0.1667 | 0.400 |
| LF4-TC6 / all | 15, 16, 48, 49 | −0.00201 | −0.0110 | 0.957 |
| LF4-TC6 / J | 4, 4, 9, 14 | 0.02081 | 0.1087 | 1.556 |

For J-conditioned covariance, fixed-seed whole-block bootstrap percentile intervals are K0 [−0.0529, 0.0155] and LF4 [−0.0519, 0.0956]; K0 conditional-difference intervals omit 6 undefined replicates, and its odds-ratio intervals omit 249. These broad descriptive intervals do not establish independence. Paired LF4-minus-K0 J/R/C differences are −29/128, +36/128 and +7/128; respective bootstrap intervals are [−0.3203, −0.1250], [0.1953, 0.3672] and [0, 0.1094]. For J, paired K0/LF4 outcomes 00/01/10/11 are 58/10/39/21; for R they are 84/40/4/0, and for C 115/10/3/0. Conditioning on J selects different subsets in the two arms.

The [full tables](../results/fresh_occupancy_gate_dependence_20261030/tables.json) contain all J-versus-B/A/D/R tables, associations, patterns, language splits and sorted S2, occupancy, E8 and offset distributions; [book splits and paired selection](../results/fresh_occupancy_gate_dependence_20261030/MAIN_BOOKS_AND_PAIRED.json) and [bootstrap intervals and undefined counts](../results/fresh_occupancy_gate_dependence_20261030/MAIN_BOOTSTRAP.json) are separate. Bootstrap uses 2,000 paired whole-block draws within fixed language/book strata, seed 639400000. Median S2, E8, early and late occupancy are 75.5, .3952, .0972, .0972 for K0 and 60, .1890, .0208, .0556 for LF4. Reuse of nine fixed books, manufactured sources, paired-arm dependence and selection within J limit interpretation; these are not general population estimates.

## Controls, chronology and replay

The writer was exercised on all 16 B/A/D-by-J patterns, empty, missing, undefined and FAILED_CONTROL inputs; independently enumerated 128-block tables gave covariance 0, +.25 and −.25 and correct conditional rates. A nine-body packet pair traversed parsing, discovery, lag counting and writing, with independently enumerated early hits; a post-main supplemental fixture also changed an independently enumerated late hit, so it does not repair the preparation-order failure. Boundary checks cover observed openings/mismatches, recurrent returns, censoring, zero opportunities and threshold equality; wrong-lag, first-return and reversed-inequality mutants are detected. The first writer fixture failed on a missing arm; the fix and preserved ordering faults are detailed in [HARNESS_FIX](../results/fresh_occupancy_gate_dependence_20261030/HARNESS_FIX.md) and its [ordering addendum](../results/fresh_occupancy_gate_dependence_20261030/ORDERING_ADDENDUM.md). The supplement and fixed-ID pilot replay pass, but the extra J/gate bootstrap writer was added only after main.

The excluded 16-pair pilot's rerun reproduced all 32 packets; independent physical and raw recounts agreed, and four carriers passed separate discovery. Its conservative full-cost forecast, including eight-block validation and 1,200-second delivery reserve, was 1,392 seconds, below 5,400 and the remaining 7,200-second cap. No prevalence or association gate was applied. All 256 main originals independently re-encrypt and decode (262,912 characters); a second raw counter agrees on every lag/opportunity array. Eight balanced main blocks regenerated exactly from seeds, and all 16 carriers were independently rediscovered and reduced. A separate stack-based graph recount agrees for those 16; action construction was checked for all originals. Serialized tables and bootstrap rebuild exactly from saved rows. See [validation](../results/fresh_occupancy_gate_dependence_20261030/VALIDATION.json), [discovery](../results/fresh_occupancy_gate_dependence_20261030/DISCOVERY_VALIDATION.json) and [additional audit](../results/fresh_occupancy_gate_dependence_20261030/ADDITIONAL_AUDIT.json). Canonical discovery and source generation are shared in production; the independent checks do not eliminate shared-source and fixed-book limitations.

All data are synthetic; no Eye input or key fit, private fixture, historical answer, game, contact, system settings or recovery gate was accessed. Bulk hashes, sizes and exact commands are in [manifest](../results/fresh_occupancy_gate_dependence_20261030/GENERATED_MANIFEST.json) and [reproduction](../results/fresh_occupancy_gate_dependence_20261030/REPRODUCE.md). One worker and one numerical thread were used.
