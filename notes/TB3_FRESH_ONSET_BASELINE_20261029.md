# Fresh TB3 onset baseline — step 234

**Completed synthetic reference cohort: 11/256 onset corners (4.30%, exact 95% interval 2.16%–7.56%). No readable Eye text appeared or was sought.** The pooled cohort-v3 and provisional cohort-v5 rules both pass. This is a descriptive baseline under the stated source/key law, not a new encoder comparison, an Eye fit, a weight or actual-bit claim, or recovery-gate credit.

## Counts and uncertainty

The primary predicate is **b ≥ 110.904, S2 ≤ 66, C6 ≥ 32.5091324, and defined E8 ≤ .227**. All comparisons use exact integer/Fraction arithmetic; the last is `early*1000 ≤ 227*S2`, with S2=0 undefined and unable to pass. The corner omits C6 and E8; the triple adds C6. These are packet counts, not per-packet v5 decisions.

| Cohort | n | Corner, count (%; exact 95% CI) | Triple, count (%; exact 95% CI) | Onset, count (%; exact 95% CI) |
| --- | ---: | --- | --- | --- |
| Pooled | 256 | 194 (75.78%; 70.06–80.90%) | 160 (62.50%; 56.26–68.45%) | 11 (4.30%; 2.16–7.56%) |
| English | 128 | 95 (74.22%; 65.74–81.54%) | 76 (59.38%; 50.34–67.96%) | 5 (3.91%; 1.28–8.88%) |
| Finnish | 128 | 99 (77.34%; 69.11–84.27%) | 84 (65.63%; 56.72–73.79%) | 6 (4.69%; 1.74–9.92%) |

Intervals are Clopper–Pearson intervals under independent Bernoulli draws with a common event probability within the reported group. The deterministic nine-book allocation and finite pseudorandom source/key streams do not establish that common-probability assumption; the intervals are conditional descriptive sampling summaries, not unconditional probabilities for the Eye or a comparison with earlier counts. No historical pooling or significance test was performed.

## Pooled cohort components

The central 95% endpoints use one-based ranks 7 and 250 of the 256 valid observations, inclusive. All entries below have n=256, zero missing and zero infinite observations. The six scalar references and four marginal references are published constants, not fresh held-out targets.

| Component | Reference | Median | Central 95% endpoints | Contains reference |
| --- | ---: | ---: | ---: | --- |
| Flatness | 155.4469328 | 335.1052 | 123.9279–894.9309 | yes |
| b | 110.9041096 | 229.0559 | 83.0479–726.9612 | yes |
| bc | 92.26900585 | 178.5633 | 81.7516–480.1750 | yes |
| T_b | 7116.508651 | 7187.1592 | 6661.2053–8529.5190 | yes |
| T_bc | 6863.093117 | 7093.3957 | 6676.4255–8169.8576 | yes |
| EW_b | .0878255704 | .370548 | −.104693–.785501 | yes |
| S2 | 66 | 36 | 15–73 | yes |
| E8, primary | .227 | .457143 | .133333–.736842 | yes |
| E8, historical v3 | 15/66 | .457143 | .133333–.736842 | yes |
| F early | .0606060606 | .255844 | .025000–.583333 | yes |
| F late | .5151515152 | .278889 | .090909–.550000 | yes |
| Bin-centre log-rate slope | .0104731084 | −.049077 | −.124465–.017327 | yes |
| Early/flat ratio | .4958886781 | 4.639216 | .371981–32.000000 | yes |

C6, whose literal decimal is used for the triple predicate, has median **97.7911** and central interval **−12.0228–557.6073**. S2 has no zero cases. Separately, the mathematical-reference b=8096/73 and flatness=159644/1027 are both contained, with exact fraction endpoints and ranks in the [independent audit](../results/tb3_fresh_onset_baseline_20261029/INDEPENDENT_TABLE_AUDIT_V2.json). They do not replace the literal primary thresholds.

| Structure item | Hits / 256 | Rate | Required |
| --- | ---: | ---: | ---: |
| Passages | 240 | 93.75% | 26 |
| Extras | 249 | 97.27% | 26 |
| Maximum offsets | 250 | 97.66% | 26 |
| Closures | 237 | 92.58% | 26 |
| Noncommuting | 243 | 94.92% | 26 |
| Triangle agreements | 136 | 53.13% | 26 |

All six scalar, S2, both E8 and four 155 marginal containments, all six structure floors and zero doubles pass in the pooled cohort. Thus historical cohort-v3, which uses E8=15/66, and current provisional cohort-v5, which uses .227 plus the four marginal containments, both pass. These are **cohort** rules; there is no per-packet v5 rate. In the descriptive Finnish stratum, S2's ranks 4/125 interval is [19,65], excluding 66; the pooled rule remains unchanged. The complete component and stratum tables are in [RESULT_V2.json](../results/tb3_fresh_onset_baseline_20261029/RESULT_V2.json).

## Paired source contrasts

Each TB3 packet has a T0 companion using the same baseline source and key. T0 medians for b/C6/S2/E8 are 243.9315/119.3938/104/.607767. For TB3 minus paired T0, medians are **−5.5902/−6.0639/−67/−.110096**; central 95% intervals are **[−72.1986,45.6689] / [−73.3356,45.8584] / [−131,−16] / [−.4550,.1940]**, respectively. These are descriptive paired changes, not additional independent TB3 samples.

## Protocol, provenance and preparation

The unchanged TC-m16-L3 fixed-action encoder has 83 labels, keyed 41/42 classes, c=.015673386, emit-then-pull actions and body resets. The historical arm-A source, nine-book schedule and normalization are used. BE(3) chooses a child at each fork 2, 5, 9, 20 and 24, inserts a same-book three-letter fragment after the fork, passes edits to descendants, and lets later edits overwrite earlier edits without reinserting overwritten baseline events. Whole plans are rejected only for opening-tree violations or doubles, with the historical 100,000-attempt cap; no score selects or replaces a source or key. All accepted and rejected plans are retained. The main TB3 population had **256 accepted plans and 230 opening-tree rejected plans**, and no double rejections.

The 32 pilot and 256 main groups use disjoint group IDs in namespace 234000000, with 128 English and 128 Finnish main groups. Purpose-tagged, distinct source and key trial numbers feed the historical adapters; the edit stream uses the SHA-256/Mulberry32 tag `[234000000,"source","TB3",trial]`. Historical source and key salts remain, and source trial modulo nine preserves the book schedule. Each group shares its key and baseline source between T0 and TB3; this is 256 TB3 observations, not 512 independent TB3 cases. The seed audit found 288 distinct source trials, 288 distinct key trials, no within-run 32-bit edit or key seed collisions, and no key-seed overlap with the inspected 121 trials. This does not prove complete statistical independence of source and key streams. Main book counts are 1400:43, 1342:43, 5186:42, 13691:22, 13920:22, 36190:21, 7000:21, 45046:21 and 11940:21.

The exact [input closure](../results/tb3_fresh_onset_baseline_20261029/INPUT_CLOSURE.json), including the 121 manifest pins and observed lazy dependencies, matched before drawing. Only the nine permitted book paths were read; observed runtime reads were within the closure. One narrow ordering deviation affects the seed-overlap audit: the three original 121 job lists were read after generation, although they were absent from the pre-draw closure. They were named in 121 provenance and match the original producer manifest; they were not generator inputs or used to select cases. See [post-run input audit](../results/tb3_fresh_onset_baseline_20261029/POSTRUN_INPUT_AUDIT_V2.json). Sixteen saved 121 cases, eight each TB3/TB6 and balanced by language, replayed exactly for source, key, ciphertext, accepted plans, opening tree, available card fields, and all 64 integer lag counts and opportunities. The [replay receipt](../results/tb3_fresh_onset_baseline_20261029/REPLAY.json) records zero maximum card-score error.

The [corrected preparation](../results/tb3_fresh_onset_baseline_20261029/PREPARATION_V2.json) tested rational thresholds, neighbors and zero S2, clipped lags and all 36 opening relations, detector/structure fixtures, and a physical late-return injection redetected and fully rescored before the real aggregate export. PASS, missing, corrupt and discrepancy exports exercised pooled and language denominators. The [frozen protocol and pipeline](../results/tb3_fresh_onset_baseline_20261029/PIPELINE_SEAL_V2.json) were sealed before the fresh pilot. The 32-pair [pilot](../results/tb3_fresh_onset_baseline_20261029/PILOT_V2.json) passed paired key/source and accepted/rejected plan reconstruction, all codec/opening/no-double checks, independent recounts, structure checks and finalizer; its one-worker forecast was 1,011 seconds including verification allowance. No onset-yield threshold selected the main cohort.

## Validation, interruption and reproduction

The first attempt's premature preparation seal and interrupted 233-line partial main output remain quarantined as described in [STATUS.json](../results/tb3_fresh_onset_baseline_20261029/STATUS.json); they were neither inspected for scientific outcomes nor used in the completed cohort. The owner explicitly directed continuation. Corrected preparation and a new pre-draw seal preceded the disjoint replacement pilot and main. The complete 512 main packet, score and plan files were closed and [sealed](../results/tb3_fresh_onset_baseline_20261029/CLOSED_OUTPUT_SEAL_V2.json) before aggregation.

Independent scatter decode and re-encryption passed for all **512 packets / 525,824 characters**. Direct independent scalars and all 64 lag counts/opportunities passed on 32 fixed pairs, independent detector and structure enumeration on eight fixed pairs, and complete seed replay on eight groups. All accepted and rejected main plans were reconstructed from paired baselines. The separate table audit recomputed exact predicates, pooled and stratum component endpoints, structure frequencies, paired changes and binomial intervals. A subsequent [exact rational audit](../results/tb3_fresh_onset_baseline_20261029/EXACT_COHORT_AUDIT_V2.json) found inclusive side-rank discrepancies for two T0 fields: pooled b exact ≤/≥ counts are 43/213 versus frozen float 43/214, and pooled flatness 21/235 versus 22/235; the same discrepancies occur in the Finnish subset. Exact and float endpoints and containments agree, as do all TB3 b and flatness side counts. The affected T0 side ranks are qualified; the frozen tables and decisions are not repaired or regraded. A clean regeneration of all 256 groups reproduced packet and score file hashes byte for byte. Receipts: [validation](../results/tb3_fresh_onset_baseline_20261029/VALIDATION_V2.json), [table audit](../results/tb3_fresh_onset_baseline_20261029/INDEPENDENT_TABLE_AUDIT_V2.json), and [clean regeneration](../results/tb3_fresh_onset_baseline_20261029/CLEAN_REGENERATION_V2.json). The independent counters share the written 172 definitions and constants, and generation uses the historical source/key implementation; this is informed verification, not a source-blind replication.

Start 18:12:10 UTC; clean regeneration completed 18:21:07 UTC, 537.66 charged awake seconds. [Stage clocks](../results/tb3_fresh_onset_baseline_20261029/CLOCK.jsonl) use conservative UTC elapsed on the owner-described non-sleeping Mac. One worker and numerical/Node pools of one were used. No Eye array, pair table, private fixture, historical Eye answer, game, login, installation, external post, other process intervention or system/power setting was accessed or changed. The owner recovery gate is unchanged.

[Regeneration instructions](../results/tb3_fresh_onset_baseline_20261029/REPRODUCE_V2.md) and [ignored-bulk manifest](../results/tb3_fresh_onset_baseline_20261029/GENERATED_MANIFEST_V2.json) describe the exact frozen jobs, dependencies and outputs. The task-local [handoff](pending/step234_IDEAS_ROWS.md) is for lane 1; shared ledgers and map were not edited.

NEXT: Independently check sensitivity of the fixed TB3 onset baseline to the nine-book source mixture using a separately frozen fresh cohort, without Eye fitting or reusing these cases.
