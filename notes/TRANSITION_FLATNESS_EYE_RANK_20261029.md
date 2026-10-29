# Transition flatness Eye ranks — October 29, 2026

**No readable Eye text appeared. No primary cell is rejected; the source checks preserve that verdict.**

Owner/orchestrator Tier 1. Start **2026-10-29T06:15:18+00:00**; hard cap 10,800 measured awake seconds including setup and closeout. Report preparation reached 685.94 measured seconds; subsequent validation and delivery time is charged in the clock receipt. All stage boundaries are in [CLOCK.jsonl](../results/transition_flatness_eye_rank_20261029/CLOCK.jsonl). No unknown-key method, Eye key fit, decryption attempt, recovery-gate credit, cipher SIGNAL or Tier2 promotion. AGENTS.md remains unchanged.

## Freeze and stored-cohort verification

[PROTOCOL.json](../results/transition_flatness_eye_rank_20261029/PROTOCOL.json) was written before original Eye data access; SHA256 `d8b0c57b788c8a31b37ba493c3aebf1d1ef10f72e57e1bdde5c123d445bf9d0e`. The exact step76 total eyeVariant sampler and finite-m/full key priors are reused. All 1,600 stored confirmation plants and 128 pilot plants were available. Twelve transition/EW median-and-bound checks reproduce the published Stage3 summaries to zero error. T_bc was not previously stored and was regenerated from each saved plant’s own repeat mask. No packets were replaced or selected.

Setup first encountered absent ignored corpora in the isolated checkout; an explicit read-only main-checkout data root fixed this before freeze. A local shell lacked the short `python` alias; all production commands use the venv interpreter. Pre-freeze setup failure receipts are preserved. No scientific-statistic mismatch occurred.

The existing 155.447 overall Eye flatness and all-nine structural observations were already exposed. This authorization lifts the earlier scalar-only input restriction for exactly T_b,T_bc,EW_b and the three control scalars. There is no new held-out message.

**Scope deviation:** reusing the frozen step76 helper also evaluated its unused legacy gap statistics and other ancillary fields internally. Those values were discarded without inspection, reporting, ranking or use in any decision. This exceeds the literal three-new-feature computation scope; only the three authorized values and three controls were retained. No additional Eye read or rerun occurred. [Scope receipt](../results/transition_flatness_eye_rank_20261029/SCOPE_DEVIATION.json).

## Fixed definitions and independent controls

All values use the nine c1 bodies, excluding c0. T_b counts ordered adjacent label pairs in 83×82 off-diagonal bins after removing OPEN=[24,24,24,5,9,5,20,20,20] positions. Both endpoints must remain; pairs never bridge a removed position or body boundary. T_bc also excludes the frozen passage-detector repeat endpoints, using the same endpoint convention as step76. EW_b is tied-midrank Spearman across 83 pooled east/west label counts with openings removed.

The Eye retains 876 opening-trimmed positions and 867 adjacent pairs. Removing the union mask leaves 513 positions and 494 adjacent pairs; the repeat mask marks 363 positions. The independent scalar-counter/direct-expectation implementation and scipy Spearman agree to 9.10e-13. Controls exactly reproduce 155.4469328140214,b=110.9041095890411,bc=92.26900584795321, which round to 155.447/110.904/92.269. Any mismatch over 1e-9 would have stopped the task.

| Feature | Eye |
| --- | --- |
| T_b | 7116.508650519 |
| T_bc | 6863.093117409 |
| EW_b | 0.087825570 |

## Stage1: all stored-cell ranks

Inclusive add-one raw p=min(1,2(1+min(number≤Eye,number≥Eye))/(n+1)); corrected p=min(1,4raw). Each feature has its own four-cell correction; comparisons across the three features remain descriptive. REJECTED means corrected p<.05. The attainable corrected floor is 8/401=.019950125. Counts can sum above 400 because ties enter both tails.

| Feature | m | ≤ / ≥ | Raw p | Corrected p | Reading |
| --- | --- | --- | --- | --- | --- |
| T_b | 4 | 32 / 371 | 0.164588529 | 0.658354115 | compatible |
| T_b | 8 | 251 / 157 | 0.788029925 | 1.000000000 | compatible |
| T_b | 16 | 390 / 11 | 0.059850374 | 0.239401496 | compatible |
| T_b | full | 399 / 2 | 0.014962594 | 0.059850374 | compatible |
| T_bc | 4 | 1 / 399 | 0.009975062 | 0.039900249 | REJECTED |
| T_bc | 8 | 57 / 343 | 0.289276808 | 1.000000000 | compatible |
| T_bc | 16 | 186 / 214 | 0.932668329 | 1.000000000 | compatible |
| T_bc | full | 283 / 117 | 0.588528678 | 1.000000000 | compatible |
| EW_b | 4 | 103 / 297 | 0.518703242 | 1.000000000 | compatible |
| EW_b | 8 | 227 / 173 | 0.867830424 | 1.000000000 | compatible |
| EW_b | 16 | 265 / 135 | 0.678304239 | 1.000000000 | compatible |
| EW_b | full | 317 / 83 | 0.418952618 | 1.000000000 | compatible |

Corrected-p compatible sets: T_b=[4, 8, 16, 'full']; T_bc=[8, 16, 'full']; EW_b=[4, 8, 16, 'full']. Their intersection is **[8, 16, 'full']**. The secondary T_bc rejection of m4 is descriptive across features and supplies no independent cipher SIGNAL.

For comparison only, central90 containing sets are T_b=[4, 8], T_bc=[8, 16, 'full'], EW_b=[4, 8, 16, 'full']; intersection [8]. Central90 containment is a different descriptive rule from the primary corrected test. In particular, full mixing remains compatible by the frozen primary rule despite lying below Eye T_b at its 95th percentile.

| Pilot feature | m | ≤ / ≥ of 64 | Median [central90] | Raw rank p |
| --- | --- | --- | --- | --- |
| T_b | 2 | 0 / 64 | 8592.319493 [7917.214533, 9989.629758] | 0.030769231 |
| T_b | full | 64 / 0 | 6818.206459 [6614.104960, 7022.307958] | 0.030769231 |
| T_bc | 2 | 0 / 64 | 9347.815385 [8172.403624, 10849.268336] | 0.030769231 |
| T_bc | full | 46 / 18 | 6798.491833 [6606.624060, 6984.510000] | 0.584615385 |
| EW_b | 2 | 8 / 56 | 0.268911 [0.048803, 0.466983] | 0.276923077 |
| EW_b | full | 50 / 14 | 0.025325 [-0.163133, 0.223904] | 0.461538462 |

## Stage2: source sensitivity

Every arm first passed an independent 32-plant-per-cell m8/full MW pilot at p<.01, then completed 200 fresh plants per cell. No-copy and second-half cohorts are 100 EN/100 FI per cell across all nine books; EN-only uses the three pinned English books and FI-only the six Finnish books. No-copy removes all inserted motifs while keeping the common opening tree and 12% substitution source; T_b still removes openings. The second-half arm samples background and motif windows entirely within the second half of each normalized pinned book. It does not introduce unseen books or remove the common manufactured continuation.

| Arm | Pilot MW p | m8 ≤/≥; raw p | full ≤/≥; raw p | Verdict |
| --- | --- | --- | --- | --- |
| no_copies | 3.66809e-09 | 85/120; 0.855721393 | 200/1; 0.019900498 | SOURCE-ROBUST |
| en_only | 1.08807e-08 | 129/76; 0.766169154 | 199/1; 0.019900498 | SOURCE-ROBUST |
| fi_only | 9.30129e-09 | 132/73; 0.736318408 | 199/1; 0.019900498 | SOURCE-ROBUST |
| second_half | 5.75359e-06 | 135/68; 0.686567164 | 200/1; 0.019900498 | SOURCE-ROBUST |

**SOURCE-ROBUST in all four completed arms under the frozen decision rule.** Both m8 and full remain compatible in every arm at raw two-sided cutoff .0125. Full has raw p=.019900498 in every arm; each has one inclusive upper-tail observation. At n=200, zero observations in a tail are required to attain p<.0125; this coarseness limits sensitivity. These checks show no source-arm flip on this finite menu, not a universal cipher property or proof that the source is irrelevant.

The generic rank helper also reports a raw-.05 flag; that flag is not the Stage2 decision. The final source receipt labels it explicitly and exposes the correct .0125 decision and Bonferroni-four p separately. Exact raw counts, p-values and verdicts are unchanged; its original output is retained in ignored generated storage.

## Stage3 and interpretation

**NOT RUN: no primary cell was rejected.** The predeclared condition for m2/6/12/24 narrowing is false. No narrowed interval or deduced bits-per-letter range is justified, and the conditional anomaly check was not triggered. The descriptive central90 singleton 8 above is not a recovered mixing parameter. Full XGAK is a separate historical prior, not a proved infinite-m limit of the finite dial.

## Validation, preservation and delivery

[VALIDATION.json](../results/transition_flatness_eye_rank_20261029/VALIDATION.json): 11,456 independent synthetic-statistic comparisons; maximum error 1.82e-12. All 1,856 fresh synthetic packets have distinct keys, disjoint trial IDs above 29 million, correct book/language/length allocation, zero adjacent doubles and independent physical replay plus roundtrip over 1,906,112 characters. The half-source adapter passes 256 comparisons across 32 distinct source trials before truncation. All frozen historical/source/protocol/code pins remain unchanged.

Only Stage1 reads the two exact original Eye input paths. No plaintext letters were inferred or output. No private fixture, historical answer, broad scratch/results search, game/save data, login, download, installation, contact, external research post, unrelated process, system/power setting or event log was accessed. All writes, temporary files, caches and bulk artifacts remain in this repository; one single-thread child at a time plus its controller stayed below six workers and all children exited.

Work used the isolated `codex/transition-flatness-eye-rank-20261029` checkout. Compact receipts and scripts are tracked; [GENERATED_MANIFEST.json](../results/transition_flatness_eye_rank_20261029/GENERATED_MANIFEST.json) hashes task-owned bulk files. Exact reproduction commands are in [REPRODUCE.md](../results/transition_flatness_eye_rank_20261029/REPRODUCE.md). Pending idea rows are folded and deleted if present; the daily summary has five full sentences. The existing research-map node is updated, with all 11 map tests passing; the staged artifact-budget result is recorded in CHECKS.json.

NEXT: Test transition collision counts on untouched natural-text windows from the same nine pinned books, without the manufactured common continuation, using frozen m=8/full priors and a fresh power pilot.
