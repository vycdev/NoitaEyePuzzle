# Ring assignment solver — October 27, 2026

**Not gate-ready.** The nothing-supplied pipeline recovers 0/8 exact plaintexts (English 0/4, Finnish 0/4). No recovery-gate protocol is drafted or run. No Eye input is read, hashed or fitted; no new cipher SIGNAL, Tier2 promotion or family exclusion follows.

## Scope, clock and preservation

Owner/orchestrator Tier1 direction, conservative start **2026-10-27 18:31:00 UTC**, cap **14,400 measured awake seconds**, including closeout. Stage1 has a separate **3,600-second maximum from that start**. This report checkpoint is **2026-10-27T20:20:27.558383+00:00**, **6567.530 awake seconds**, wall-minus-awake **0.000000 seconds**. Windows QueryUnbiasedInterruptTime measures later intervals; the initial conservative interval is fully charged. Four task-owned workers per physical batch; per-case times are elapsed awake under shared load, not CPU time. Assignment/CP initialization is sequential, CP uses two own threads. Native workers request ES_CONTINUOUS|ES_SYSTEM_REQUIRED and reset on exit. No power/event logs or cause audit.

All task/temp/cache/build/new truth writes are repository-local and bulk stays ignored. One agent, no subagents. No install/download, historical answer/private fixture, game/saves/login, contact/external post, other-process intervention or persistent settings change. Historical sources/receipts and the owner's exact-plaintext gate remain unchanged. Commit/push is the requested closeout. Exact inputs and owned paths are in [SCOPE.json](../results/ring_assignment_solver_20261027/SCOPE.json); checkpoints are in [CLOCK.jsonl](../results/ring_assignment_solver_20261027/CLOCK.jsonl).

## Model and synthetic source

The verified ring emits first, advances every card by+1 on83sites, then applies the read site's fixed identity/single swap. Exactly27English/30Finnish sites form an independent bank; each action must also keep T_r(r+1) outside the bank. Phi is a bijection with phi(0)=0. Every proposal replays all occurrences of every action. A miss counts zero and applies identity; it is a heuristic partial trajectory, never a physical plaintext or a language-filled token.

Eight new plants (4EN/4FI),1,027characters each, retain all nine lengths and all36 exact opening relationships. Seeds are frozen before the draws. The historical all-template char/.12 Poisson-edit law and two public books/frozen4gram tables are reused. This is a same-source development prior, not independent-corpus validation. New answers are separate from explicit worker inputs under the same OS user; this is not security isolation. Both supplied cohorts seal before any truth reveal; later rungs reuse the same plants for component diagnosis. Both null cohorts seal before final pipeline comparisons. [Stage1 protocol](../results/ring_assignment_solver_20261027/PROTOCOL_STAGE1.json), [stage2/null protocol](../results/ring_assignment_solver_20261027/PROTOCOL_STAGE2.json).

## 1. Why full coverage does not identify the text

Coverage tests whether a moving observed card lands somewhere in the read bank. It does not distinguish which occupied site it reaches. Different legal swap tables can move unseen cards differently, then send occasional observed cards to different occupied sites while retaining100%coverage. Those are different token sequences, beyond unused-key or slot-name gauge ambiguity. Swaps may diverge before the first changed output because they initially affect unobserved cards. Exact differential card-state histories and every changed baseline read position are recorded in [IDENTIFIABILITY.json](../results/ring_assignment_solver_20261027/IDENTIFIABILITY.json); no claim of impossibility for every language/source prior follows.

The baseline uses the unchanged language-free solver with300awake seconds/case, early100%stop. Complete baseline tokens receive ordinary30s4gram substitution naming. Joint refinement continues180s even at full coverage, with12tempered replicas and objective **50×covered +4gram log probability**. Missing tokens contribute−12 and reset the LM history; they are never projected. It proposes both name transpositions and legal swap changes (plus bank changes when phi alone is supplied). Selection is maximum coverage, then language score. The whole comparison is fixed before plants; truth does not guide any selected output.

The phi-only baseline initializes its bank with the historical exact independent-set objective weighted by1+4exp(−t/25). The new assignment rungs below use the orchestrator's pure exp(−t/25) objective. These are declared component methods, not a post-answer weight change.

| Supplied components | Baseline full / exact unnamed | Baseline changed site positions | Joint full / exact unnamed | Exact selected plaintext | Correct characters |
| --- | ---: | ---: | ---: | ---: | ---: |
| phi and bank | 8/8 / 0/8 | 1–11 | 8/8 / 0/8 | 0/8 | 8018/8,216 (97.59%) |
| phi only | 8/8 / 1/8 | 0–10 | 8/8 / 0/8 | 0/8 | 8012/8,216 (97.52%) |

In runga, the baseline differs at **44read positions across8,216characters**, reset times **42–121** (zero-based); **29** occur at t≥83 and **0** in the first20. These are late sparse token forks, while earlier swaps can already differ on unobserved cards.

In rungb, the baseline differs at **30read positions across8,216characters**, reset times **49–122** (zero-based); **19** occur at t≥83 and **0** in the first20. These are late sparse token forks, while earlier swaps can already differ on unobserved cards.

The target was at least6/8 exact plaintexts. It was not reached. Joint search chooses wrong complete texts with higher4gram scores than the planted text in **8/8** phi/bank cases and **8/8** phi-only cases. Baseline naming had **0/8** and **1/8** exact texts respectively; joint optimization loses the single exact phi-only baseline (plant_en_2), selecting a higher-scoring one-character error. Thus language search does not remove the edited-source/rare-name ambiguity, and stronger maximization of this score can reduce exact recovery. Higher wrong scores are evaluator-only diagnostics, not permission to retune these cases. [Per-case results](../results/ring_assignment_solver_20261027/RESULTS_STAGE1.json).

| Case | Rung | Baseline site differences | Final coverage | Exact output | Exact text | Correct /1,027 | Selected−true4gram score |
| --- | --- | ---: | ---: | --- | --- | ---: | ---: |
| plant_en_0 | a | 4 | 100.00% | False | False | 1010 | 43.129 |
| plant_en_0 | b | 2 | 100.00% | False | False | 1010 | 39.139 |
| plant_en_1 | a | 8 | 100.00% | False | False | 1010 | 49.524 |
| plant_en_1 | b | 2 | 100.00% | False | False | 1010 | 49.524 |
| plant_en_2 | a | 1 | 100.00% | False | False | 1022 | 9.583 |
| plant_en_2 | b | 0 | 100.00% | False | False | 1026 | 8.718 |
| plant_en_3 | a | 2 | 100.00% | False | False | 1013 | 32.779 |
| plant_en_3 | b | 1 | 100.00% | False | False | 1013 | 32.779 |
| plant_fi_0 | a | 5 | 100.00% | False | False | 987 | 55.813 |
| plant_fi_0 | b | 7 | 100.00% | False | False | 980 | 48.975 |
| plant_fi_1 | a | 7 | 100.00% | False | False | 997 | 54.532 |
| plant_fi_1 | b | 6 | 100.00% | False | False | 998 | 50.597 |
| plant_fi_2 | a | 6 | 100.00% | False | False | 995 | 51.816 |
| plant_fi_2 | b | 2 | 100.00% | False | False | 995 | 61.873 |
| plant_fi_3 | a | 11 | 100.00% | False | False | 984 | 56.424 |
| plant_fi_3 | b | 10 | 100.00% | False | False | 980 | 55.886 |

## 2. Alternating exact assignment and independent-bank DP

For a label c and proposed initial coordinate y, use **sum over its observed times t of exp(−t/25)·1[(y+t)mod83∈X]**. Time is the full time since each body reset; only the coordinate arithmetic is modulo83. Fixed X gives an83×83maximum-weight assignment, solved exactly by Hungarian with phi(0)=0. Fixed phi gives site hit weights and an exact cardinality27/30independent-set DP on the cycle, including the wrap edge. The two conditional optimizations are exact; alternating them is not a proof of joint optimality and the pure-progressive score ignores actual disturbances.

The X-supplied rung receives the bank alone and identity coordinates; no planted phi is passed to its worker. One exact assignment is sufficient. The nothing-supplied rung gets the first feasible pure-progressive CP solution on reset horizons24/16/12/8/4/2 (10s each/max60s) as the first start; subsequent random phi starts get a DP bank. Alternate at most40iterations until no improvement, with many restarts for60awake seconds/case. No truth or LM enters this initializer. Then run the same300scoverage/30scomplete-naming/180sjoint pipeline. X-supplied freezes recovered phi and supplied bank; nothing-supplied allows all components to change.

| Initializer rung | Exact phi up to rotation | Correct of83 range | Assignment seconds (CP separate) | Full physical coverage | Exact unnamed output | Exact plaintext |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| X supplied | 0/8 | 30–47 | 0.002–0.003 | 0/8 | 0/8 | 0/8 |
| Nothing supplied | 0/8 | 13–55 | 60.001–60.003 | 0/8 | 0/8 | 0/8 |

The fixed-bank assignment takes **1.509–2.814milliseconds**. Nothing-supplied CP first-start overhead is separately **0.438–1.172seconds/case**, in addition to the60sassignment search; all time is charged to the global awake cap.

After physical refinement, exact phi is **0/8** with X supplied (coordinates frozen) and **0/8** with nothing supplied; the latter's best-rotation coordinate matches range **8–81/83**. These final coordinates are evaluated separately from the assignment initializer.

Selected weighted coverage exceeds the planted-coordinate pure score in **8/8** X-supplied and **8/8** nothing-supplied cases. On the X-supplied rung the assignment is globally optimal for the declared fixed bank and gauge: a better wrong score is an objective limitation, not lack of random restarts. With X unknown, global joint optimality is not claimed. Exact phi requires all83coordinates after a single common rotation; partial matching earns no gate credit.

| Case | Rung | Phi correct /83 | Weighted coverage | Raw early0–15 | Raw early0–23 | Full physical coverage | Assignment seconds /restarts |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| plant_en_0 | x | 36 | 93.88% | 144/144 | 215/216 | 82.38% | 0.0015 /1 |
| plant_en_1 | x | 39 | 93.86% | 144/144 | 214/216 | 83.45% | 0.0025 /1 |
| plant_en_2 | x | 47 | 93.33% | 144/144 | 213/216 | 85.20% | 0.0028 /1 |
| plant_en_3 | x | 47 | 92.60% | 140/144 | 210/216 | 83.06% | 0.0015 /1 |
| plant_fi_0 | x | 40 | 95.23% | 144/144 | 216/216 | 87.05% | 0.0020 /1 |
| plant_fi_1 | x | 38 | 93.92% | 144/144 | 215/216 | 84.62% | 0.0025 /1 |
| plant_fi_2 | x | 45 | 94.46% | 144/144 | 215/216 | 87.44% | 0.0026 /1 |
| plant_fi_3 | x | 30 | 93.29% | 144/144 | 215/216 | 84.23% | 0.0015 /1 |
| plant_en_0 | u | 36 | 94.20% | 144/144 | 214/216 | 81.89% | 60.0032 /15815 |
| plant_en_1 | u | 17 | 93.30% | 144/144 | 214/216 | 81.69% | 60.0032 /16456 |
| plant_en_2 | u | 13 | 93.18% | 144/144 | 213/216 | 81.11% | 60.0034 /15268 |
| plant_en_3 | u | 39 | 93.21% | 143/144 | 215/216 | 92.79% | 60.0007 /15748 |
| plant_fi_0 | u | 55 | 96.76% | 144/144 | 216/216 | 99.81% | 60.0024 /13797 |
| plant_fi_1 | u | 17 | 93.48% | 144/144 | 215/216 | 82.38% | 60.0014 /16293 |
| plant_fi_2 | u | 34 | 94.93% | 144/144 | 216/216 | 85.88% | 60.0010 /15788 |
| plant_fi_3 | u | 21 | 93.36% | 144/144 | 214/216 | 82.47% | 60.0027 /15345 |

Full per-case early horizons8/16/24/40/83/136, LAP timings/iterations, coordinate rotation, final coverage and exact-output/plaintext checks are in [X supplied](../results/ring_assignment_solver_20261027/RESULTS_plant_x.json) and [nothing supplied](../results/ring_assignment_solver_20261027/RESULTS_plant_u.json). Early coverage here is the declared no-swap assignment score, not a physical decode.

## 3. Matched null distributions

Eight random no-double tries and eight generic multi-cycle near-class plants (four per alphabet) retain the same lengths and exact opening tree. Generic controls use the same half-active legal swaps and source, while their common shuffle has multiple cycles; draws are checked without resampling. Random tries do not preserve all symbol/bigram counts. Every control gets identical pure CP start,60sassignment,300scoverage,30snaming if complete,180sjoint, worker count, scoring and selection as the nothing-supplied plants. Incomplete baselines start joint search with a seeded random bijection; naming fills no missing sites. Times include early coverage stops if reached, so equal budgets mean equal caps/stopping rules.

| Alphabet | Cohort | Final coverage range /mean | LM nats per character range /mean | Complete physical texts |
| --- | --- | --- | --- | ---: |
| en | plant | 81.11%–92.79% /84.37% | -5.365–-3.588 /-4.851 | 0/4 |
| en | null | 72.93%–74.20% /73.64% | -5.979–-5.884 /-5.918 | 0/4 |
| en | generic | 74.78%–78.19% /76.66% | -5.809–-5.570 /-5.677 | 0/4 |
| fi | plant | 82.38%–99.81% /87.63% | -5.274–-2.124 /-4.395 | 0/4 |
| fi | null | 77.80%–78.19% /77.92% | -5.648–-5.595 /-5.627 | 0/4 |
| fi | generic | 78.68%–82.38% /80.43% | -5.551–-5.256 /-5.425 | 0/4 |

en plant minimum minus null maximum: **6.91coverage percentage points**, **0.519LM nats/character**. A negative value means overlapping or reversed marginal ranges; no joint separator is inferred.

en plant minimum minus generic maximum: **2.92coverage percentage points**, **0.205LM nats/character**. A negative value means overlapping or reversed marginal ranges; no joint separator is inferred.

fi plant minimum minus null maximum: **4.19coverage percentage points**, **0.321LM nats/character**. A negative value means overlapping or reversed marginal ranges; no joint separator is inferred.

fi plant minimum minus generic maximum: **0.00coverage percentage points**, **-0.018LM nats/character**. A negative value means overlapping or reversed marginal ranges; no joint separator is inferred.

Across both languages and both control types, strictly ordered marginal coverage ranges: **False**; strictly ordered marginal language-score ranges: **False**. These are finite observed ranges, with no fitted cutoff or population guarantee.

LM values on incomplete trajectories include the fixed missing-token penalty and are diagnostic scores, not scores of valid readable plaintexts. Compare distributions within alphabet; there is no frozen readability/coverage threshold or universal null bound here. Optimized coverage and LM gaps on these small development cohorts do not authorize an Eye run. [All per-case distributions](../results/ring_assignment_solver_20261027/SUMMARY.json).

## 4. Gate decision and verification

**Not gate-ready.** Nothing-supplied plus selected naming fails the required at least3/4exact plaintexts separately per language. The method has both a coordinate-objective gap and a naming-objective gap. Because language optimization discarded an exact baseline even with coordinates supplied, the next proposed task first tests whether the planted source and key priors distinguish the changed token sequences among the observed legal full-coverage alternatives; this extends the earlier rare-name orbit diagnosis; no such new experiment is started here. No recovery-gate protocol is drafted, no actual-input command is made, and no Eye fit is authorized. Supplied coordinates, approximate text, unnamed equivalence and100%coverage of a different plaintext do not count as owner-gate success. Heuristic capped searches remain UNKNOWN for family exclusion.

Independent audit: **24seed-replayed packets/24648characters**, **96ring outputs**, **32complete named outputs** additionally re-encrypted by the ordinary physical-deck model, eight supplied-full-key witnesses, and all weighted assignment scores replayed. Hungarian and cycle DP pass120paired tiny exhaustive checks with zero error. Historical/frozen pins remain unchanged. [Audit](../results/ring_assignment_solver_20261027/AUDIT.json), [finite oracles](../results/ring_assignment_solver_20261027/FINITE_ORACLES.json), [manifest](../results/ring_assignment_solver_20261027/GENERATED_MANIFEST.json), [reproduction](../results/ring_assignment_solver_20261027/REPRODUCE.md).

A Windows default-codec edit damaged only report-template text before any final documents were written. It was repaired with explicit UTF8; seven scientific function ASTs were checked unchanged, and the intermediate source is retained ignored. [Correction receipt](../results/ring_assignment_solver_20261027/DOCUMENTATION_CORRECTION.json). Existing dependency versions are recorded in [DEPENDENCIES.json](../results/ring_assignment_solver_20261027/DEPENDENCIES.json); nothing was installed.

The initial adapter build stopped on a nested-main macro collision before any plants were drawn. The corrected build uses a byte-preserved historical definitions prefix in an ignored include; no historical source changed. Later controller additions only sanitize bank-only inputs, add diagnostics/orchestration and closeout. Search C++/binaries remain frozen. No gate or target result is regraded. Checks are in CHECKS.json.

**NEXT:** Test whether the planted source and key priors identify the correct token sequence among full-coverage swap alternatives, with coordinates and readers supplied. New owner/orchestrator direction required; not started here. The suppression-counter task remains retired.
