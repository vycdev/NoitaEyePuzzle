# Canonical census and historical fold red team — step 201

**Numerical census: DISCREPANCY. Historical fold: INCOMPLETE for prior cumulative evidence. No readable text appeared or was sought.** All 3,200 saved synthetic rows in 19 separate cohorts were independently redetected and rescored. The sealed comparison agrees on the reported cohort gates and onset counts, but five exact inclusive lower-rank counts differ by one because equivalent scalar formulas round a mathematical tie differently. The requested post-seal stop rule therefore prevents a numerical PASS or a repair and rerun under this seal. This is exposed computational validation, not a fresh draw, an Eye fit, recovery search, packet-v5 region or an Eye probability.

## The discrepancy

The 3,200 row identifiers, detected passages and arrows, all available original scalar/structure/lag score fields, and all 19 cohort decisions matched. The maximum difference against available original scalar fields was 1.2050804798491299e-11, below 1e-9. After the independent result seal, comparison with the step172 per-row export and cohort tables agreed on every compared row value within tolerance, endpoints, missing/infinity counts, all structure statuses, four marginal intervals, covariance, old/current onset totals and v3/v5 decisions. It disagreed on five integer inclusive lower counts and their add-one numerators, one each in TB6 confirmation, 134 TC-m24-L1, 134 TC-m20-L1, 148 TS4 shuffled screen and 148 TS4 shuffled confirmation. [Validation receipt](../results/canonical_census_fold_redteam_20261029/VALIDATION_201.json) records every field comparison and the exact failure.

For the three b witnesses, the exact statistic is 8096/73; our calculation yields 110.90410958904113 while step172 and the published floating reference yield 110.9041095890411. For two flatness witnesses, the exact statistic is 159644/1027; our result is 155.44693281402147 and step172/reference is 155.4469328140214. Each difference is below 1e-9, but the frozen inclusive `<=` count is sensitive to which side of the reference the last bit falls. The frozen implementation was not changed or rerun. All five affected packets independently physically decode to their saved synthetic text, and a second implementation agrees on lag opportunities, counts and marginals. The individual [witnesses and rational checks](../results/canonical_census_fold_redteam_20261029/RANK_WITNESS_201.json) make the discrepancy reproducible. The fixture suite tested literal tied ranks, but did not catch this cross-formula floating tie.

The following are the independent sealed counts, which agree with step172; Old is the original producer convention and Current includes C6 for every cohort. For step134, Old omits C6 and uses exact 15/66, whereas Current uses the triple and .227. V5 is a provisional **cohort** conjunction, not a packet acceptance rule. The discrepancy does not change these reported gates or counts, but their agreement does not override it.

| Cohort | n | Corner | Triple | Old onset | Current onset | Cohort-v5 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| marathon13 / confirm / TS4 / original | 256 | 73 | 58 | 30 | 30 | FAIL |
| marathon13 / confirm / TS4 / shuffle | 256 | 68 | 58 | 25 | 25 | FAIL |
| marathon13 / screen / Q4 / original | 128 | 0 | 0 | 0 | 0 | FAIL |
| marathon13 / screen / Q4 / shuffle | 128 | 0 | 0 | 0 | 0 | FAIL |
| marathon13 / screen / TS4 / original | 128 | 30 | 20 | 9 | 9 | FAIL |
| marathon13 / screen / TS4 / shuffle | 128 | 30 | 21 | 10 | 10 | FAIL |
| tb3_fresh_shape_marginals / fresh / TB3 / none | 256 | 182 | 145 | 10 | 10 | PASS |
| tc_be3_redteam / confirm / TB3 / none | 256 | 173 | 139 | 11 | 11 | PASS |
| tc_late_onset / confirm / TB3 / none | 256 | 191 | 151 | 19 | 19 | PASS |
| tc_late_onset / confirm / TB6 / none | 256 | 183 | 149 | 9 | 9 | PASS |
| tc_leak_m_screen / screen / TC-m12-L1 / none | 128 | 0 | 0 | 0 | 0 | FAIL |
| tc_leak_m_screen / screen / TC-m12-L2 / none | 128 | 0 | 0 | 0 | 0 | FAIL |
| tc_leak_m_screen / screen / TC-m12-L3 / none | 128 | 1 | 1 | 0 | 0 | FAIL |
| tc_leak_m_screen / screen / TC-m20-L1 / none | 128 | 3 | 1 | 0 | 0 | FAIL |
| tc_leak_m_screen / screen / TC-m20-L2 / none | 128 | 19 | 13 | 0 | 0 | FAIL |
| tc_leak_m_screen / screen / TC-m20-L3 / none | 128 | 21 | 15 | 1 | 1 | FAIL |
| tc_leak_m_screen / screen / TC-m24-L1 / none | 128 | 7 | 1 | 0 | 0 | FAIL |
| tc_leak_m_screen / screen / TC-m24-L2 / none | 128 | 37 | 21 | 1 | 0 | FAIL |
| tc_leak_m_screen / screen / TC-m24-L3 / none | 128 | 55 | 40 | 0 | 0 | FAIL |

Thus 121 TB3/TB6 retain 19/9, 141 TB3 has 11 and 148 TS4 original confirmation has 30. The separate 166 cohort has 182 corners, 145 triples and 10 onsets; the four passing v5 cohorts are 121 TB3/TB6, 141 TB3 and 166 TB3. In 134 TC-m24-L2 the original onset is 1 and current is 0. These are saved-data comparisons and no historical decision is regraded. Under the original rules, both 121 arms remain ONSET_CORNER_LEAD, 141 remains REPLICATED, selected 134 TC-m24-L3 remains SCREEN CANDIDATE, and 148 TS4 original confirmation remains WEAK (24 shape hits and four onset-plus-shape hits, with J failing). The 166 original four-marginal reading remains REPLICATED, while its original overall task remained INCOMPLETE.

## Preparation and coverage

The [specification](../results/canonical_census_fold_redteam_20261029/SPEC.md) and first independent [code seal](../results/canonical_census_fold_redteam_20261029/INDEPENDENT_CODE_INITIAL.sha256) preceded consultation of step172's runner and counters; that later consultation is informed, not blind. The formal [seal](../results/canonical_census_fold_redteam_20261029/FORMAL_SEAL.sha256) pins task-owned code, the source-input allowlist, pilot and preparation receipts. The step172 cohort inventory itself was read before the seal but was not separately included in that seal; the pilot identity list was pinned. This is a further limitation of the freeze record.

The 37 explicit original-input and definition pins matched at start and end. The step134 original was read at its exact authenticated lane14 pin; the lane2 location named in the prompt was absent. No 165 quarantined census, 173 note or packet, raw Eye array, private fixture, historical answer, or running 187/193–200 output was opened or hashed. The step172 note discloses its author's accidental excluded-173-note read; this independent run cannot undo it. During the prematurely stopped first turn, this audit opened the allowed step172 fold receipts before the full-census seal, a stage-order deviation. Census comparison outputs were not opened until after the full census seal.

Preparation included 1,364 exhaustive binary partial-bijection cases; unequal lag opportunities; missing, zero, infinity, tied-rank and threshold checks; positive and negative whole-cohort v5 fixtures; a C6-only onset flip; and deliberate arrow, score and cohort-verdict corruptions rejected by the actual verifier. PASS, DISCREPANCY and missing-input finalizer branches exercised export and hash verification. The actual scanner and physical decoder ran on a fixed two rows per cohort, followed by a complete 38-row pipeline rehearsal. One prefreeze tie fixture had an incorrect expected upper count and was corrected; a bytecode compile attempt was denied access to the default Apple cache, and syntax was checked without bytecode instead. [Preparation](../results/canonical_census_fold_redteam_20261029/PREPARATION_201.json) and [capability](../results/canonical_census_fold_redteam_20261029/CAPABILITY_201.json) record the checks and the conservative 4,468-second forecast.

All 19 cohorts retained trial, arm, control, source, language and book identity. The full pass compared available original fields in every row and independently decoded one fixed packet per cohort; all 512 step140 shape references also matched. Some original producer score fields were absent: D66 in 1,920 rows, marginals in 2,944, and P8, median onset, return-pair count, 64 lags and opportunities in 1,152. Those original fields are UNVERIFIED, rather than inferred from aggregates. Reuse remains explicit: 256 semantic-key groups cover 512 rows, 512 exact-plaintext groups cover 2,176 rows, and 256 baseline groups cover 512 rows. [Generated manifest](../results/canonical_census_fold_redteam_20261029/GENERATED_MANIFEST_201.json) pins the ignored bulk and [census seal](../results/canonical_census_fold_redteam_20261029/CENSUS_SEAL.sha256) pins the frozen outputs.

## Historical fold

Read-only git objects at 2cc7cc0e and its parent show 11/11 frozen handoff hashes and pending bytes preserved, all 40/40 rows and each complete handoff text preserved after relative-link normalization, 11 unique markers and an unchanged old ledger suffix. A task-owned second marker-based fold simulation is a no-op. The prior map's 93 history entries, all 229 node IDs and all old content of its one amended node remain, and the pinned map and README link step172. The old README states 51/130; adding 11/40 gives 62/170 and matches the step172 receipt. The underlying earlier 51/130 cannot be independently recounted: the allowed step172 fold receipt does not name the exact earlier receipt paths, and the requested contract prohibits opening them without those names. The fold is therefore **INCOMPLETE** for cumulative provenance, despite the positive 11/40 checks. See [fold receipt](../results/canonical_census_fold_redteam_20261029/FOLD_201.json). Neither live ledger nor map was edited.

## Timing and reproduction

Start 16:55:19 UTC on October 29; first-turn partial results were committed prematurely. Continued preparation passed and the final independent code was sealed at 17:03:41; full census sealed at 17:08:35 after 293.82 seconds; comparison found the post-seal discrepancy at 17:08:41; witness analysis ended 17:09:30 and fold checks 17:10:19. Closeout remains inside the original three-hour awake cap. The Mac is stated not to sleep; no power/event logs were consulted. One worker and numerical pools of one were used.

Run the task-owned `fixtures201.py` and `pilot201.py` with Python `-B`, then `census201.py` and `validate201.py` only in a separate restored checkout with the exact pinned originals and frozen receipts; these commands otherwise overwrite task-owned outputs. `witness201.py` independently reproduces the five rank witnesses. The source/result seal and [final pin check](../results/canonical_census_fold_redteam_20261029/FINAL_PIN_CHECK_201.json) remain unchanged; all temp and bulk artifacts are under this task's ignored `generated/` directory. No shared ledger, state file, map, README or AGENTS file was edited.
