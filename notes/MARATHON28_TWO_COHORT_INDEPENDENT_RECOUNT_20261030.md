# Marathon 28 two-cohort independent recount — step 491

**Both historical verdict tables reproduce; no readable unknown text appeared or was sought.** Each manifest-pinned synthetic cohort contains 32 groups and 384 packets, with 16 English and 16 Finnish groups and six original arms plus their matched nulls. All 768 independently measured packet rows match the corresponding producer fields at 1e-9 tolerance; the selected producer aggregate fields and numerical prose also match. This is an informed numerical replication with a pre-pilot chronology defect, not a blind confirmation or exclusion of non-deck ciphers.

| Arm | First cohort: original rule | First cohort: amended rule, retrospective | Fresh replacement: amended rule |
|---|---|---|---|
| K0 | PARTIAL | NULL_REACHES | PARTIAL |
| SUM83 | NONE | NULL_REACHES | NULL_REACHES |
| AFF83 | PARTIAL | NULL_REACHES | NULL_REACHES |
| HASH8 | NONE | NONE | NONE |
| TAB83 | NONE | NONE | NONE |
| LCG82 | NONE | NONE | NONE |

The original rule uses the null's full AND predicate; after viewing the first results, the producer amended this to the partial OR predicate and generated a fresh replacement cohort. Both rules also require at least one original joint hit before NULL_REACHES, and doubles kill first. In the first cohort K0, SUM83 and AFF83 nulls meet the amended partial predicate but not the original full predicate; the counterfactual is not a historical verdict. In the replacement cohort the SUM83 and AFF83 nulls meet the partial predicate, while K0's null does not. The other three nulls meet neither predicate in either cohort.

| HASH8 original | First cohort | Fresh replacement |
|---|---:|---:|
| Median S2 / E8 | 61 / 0 | 69.5 / 0.035292 |
| Median Lmax / N4 / N8 | 11.5 / 8.5 / 1.5 | 12 / 8 / 2 |
| Median RF | 0.800520 | 0.792674 |
| Groups with Lmax ≥13 | 15/32 | 15/32 |
| Six floor hits and joint hits | 0/32 each | 0/32 each |

The complete original/null arm medians, floor hits and joints, run counts, RF, b/bc and Lmax≥13 counts are in [first-cohort original](../results/marathon28_two_cohort_independent_recount_20261030/MAIN_ORIGINAL_NUMBERS.md), [first-cohort counterfactual](../results/marathon28_two_cohort_independent_recount_20261030/MAIN_AMENDED_COUNTERFACTUAL.md), and [replacement](../results/marathon28_two_cohort_independent_recount_20261030/MAIN_V2_NUMBERS.md). Values are medians of whole-group measurements; floor and Lmax≥13 values count groups. The sealed machine-readable aggregates also retain pooled 64-lag counts separately. Each arm has zero doubles in 32,576 transitions in each cohort. SUM83 has one zero-S2 group in each cohort, so each cohort's E8 median is undefined; no finite median of the remaining groups is used for its threshold.

The required full serialized 32-group delayed-return/floor-loss instrument and rehashed producer-prose mutation control were **not complete before the pilot**. The initial preparation receipt incorrectly said PASS. The [correction](../results/marathon28_two_cohort_independent_recount_20261030/PREPARATION_CORRECTION.md) preserves this error. At the owner's subsequent direction to continue, the controls were completed after pilot exposure: all 32 planted groups showed the delayed run and passage floor, and all 32 loss controls lost the passage floor; altered, rehashed counts and prose were rejected. The historical rules and measurement route did not change. This late preparation cannot be credited as pre-pilot validation.

The first EN/FI group in each cohort was selected from jobs without scores; all 48 corresponding packet rows were sealed before the streaming reader deserialized only matching producer rows. The pilot matched and its doubled census-plus-rebuild forecast was 104.93 seconds. After the later controls and their freeze, the full census and both-rule matrices were sealed before the remaining producer score rows or summaries were read. Both complete cohorts then rebuilt from the sealed answer-free projections in empty task-owned storage; rebuilt rows, aggregate matrices, rendered numerical tables and producer comparisons agree. The independent prose comparison helper was added after the pilot and its report-route rebuild was performed after the census; these timing limits remain material.

The projection retains trial, arm, parent/control identity, language, ciphertext S and saved passages H; packet JSON was transiently deserialized but plaintext and keys were neither inspected nor retained. Two structurally different run/lag implementations agree, and each supplied H map was checked in both directions against its bodies. Graph certificates use the copied producer algorithm and are separately serialized; floor status, UNKNOWN handling, triangle-conflict veto and joint arithmetic are independently applied to those shared certificates. The detector, graph algorithm, protected-block null, source and saved ciphertext are shared dependencies, not independent graph discovery or evidence of null mixing. The [receipts and commands](../results/marathon28_two_cohort_independent_recount_20261030/REPRODUCE.md) pin inputs, outputs, controls and comparison.

Start 2026-10-30 04:49:19 UTC; elapsed UTC charged as awake. One worker and numerical pools of one. No Eye input, fit, readable-text search, fresh cohort, private fixture, historical answer, game, network fetch or external contact occurred. No recovery-gate, Eye-bit, cipher-family weight, SIGNAL or Tier 2 credit follows.

NEXT: Independently reconstruct the graph certificates from saved synthetic passages, including capped closure and triangle-conflict cases, and compare both cohorts without using the producer graph algorithm.
