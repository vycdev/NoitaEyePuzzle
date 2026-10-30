# Ciphertext-only N11 v4 rung — step425

**Pilot POWER_PASS; budget B1; development 0/8 (FAIL); fresh rung NOT RUN.** No readable unknown text appeared. Every plaintext in this task consists of anonymous synthetic symbols. No Eye input was read, hashed or fitted, and this task earns zero owner recovery-gate credit.

Owner/orchestrator Tier1, lane1; conservative UTC start **2026-10-30T01:48:34Z**, four-hour monotonic cap. Documentation checkpoint **2026-10-30T03:13:53.732099+00:00**, **5119.723s** elapsed. One computational worker at a time, numerical thread limits1, own-worker priority lowering attempted with sandbox-safe fallback. All retained task data, caches and bulk outputs are repository-local; lane5 bulk was read only. One failed diagnostic compiler retry did not explicitly override TMPDIR and may have used the system default temporary area; subsequent compiles use the repository-local temporary directory. No step417 research packet or run path was used; only its requested administrative handoff was folded. [Clock](../results/ciphertext_only_n11_v4_20261030/CLOCK.jsonl).

## Regression and frozen protocol

All **19/19**349 freeze entries match, including the archived executable. The unmodified source compiles locally. Packets349200003 and349200000 regenerate to their recorded input hashes and replay to the identical selected class hashes at distances **0 and9**, with physical re-encryption and residual-equivalence certificates. Stage0 took **244.333s**. [Source pins](../results/ciphertext_only_n11_v4_20261030/SOURCE_MANIFEST.json), [regression](../results/ciphertext_only_n11_v4_20261030/REGRESSION.json).

N11 uses exactly289's `make_case(11,4,seed)` cell: **N11, alphabet4, region5, two swaps per letter, scale4, nine reset bodies**, lengths **52,56,64,52,72,64,64,64,60**, total **548** cells. Source, fork geometry, TC base/action priors, exact source marginalization, global anonymous alignment, legal positive-source98% ball selection and physical model are unchanged. Null425100002 preserves each parent body's first7 cells and samples each tail label uniformly except its predecessor, without redraw.

Protocol and source pins were frozen before pilot generation. B1 uses min2/max4 independent60s native seeds and a **240s strict whole-pipeline cap**; stop after a pooled update at bootstrap selected-ball probability≥.8. The sole alternative B2 uses120s seeds and480s whole-pipeline cap. This task explicitly tightens349's historical420s whole-pipeline allowance to240s. Native60/120s plus scoring overhead can therefore exhaust the whole-case cap before four seeds finish; an interrupted pipeline is a failure, never a completed null rejection. In fact a clean null has no positive selected ball and must run all four seeds, so four full60s runs plus nonzero overhead cannot complete inside a strict240s wall cap (likewise four120s runs inside480s). The requested timing rule therefore prevents a clean null pipeline from completing unchanged; it is not evidence that a null contains a legal message. The bootstrap remains a Float64 diagnostic around exact Fraction selection over discovered classes, not a complete posterior.

Budget choice **B1** follows the predeclared rule. B1 native classes found: **True**; B2: **True**. B2's doubled conservative16-case forecast is **15360s**, exceeding the recorded remaining-minus-reserve allowance **10071.915s**. The choice and its hash precede every Stage2 input. [Freeze](../results/ciphertext_only_n11_v4_20261030/FREEZE.json), [protocol](../results/ciphertext_only_n11_v4_20261030/PROTOCOL.json), [choice](../results/ciphertext_only_n11_v4_20261030/BUDGET_CHOICE.json).

## Pilot

| Packet | Arm | Kind | Native classes by started seed | Planted-class seeds | Pipeline complete | Selected distance | Miss |
|---|---|---|---|---|---|---|---|
| 425100000 | B1 | plant | 40894 | 0 | False | None | DISCOVERY |
| 425100001 | B1 | plant | 0,0,0,0* | 0 | False | None | DISCOVERY |
| 425100002 | B1 | null | 0,0,0,0* | None | False | None | — |
| 425100000 | B2 | plant | 56117 | 0 | False | None | DISCOVERY |
| 425100001 | B2 | plant | 0,0,0,0* | 0 | False | None | DISCOVERY |
| 425100002 | B2 | null | 0,0,0,0* | None | False | None | — |

Pilot runtime **2160.076s**. An asterisk marks an interrupted native seed with no complete counters. A nonempty native TSV can contain complete physical classes even when later verification/source scoring exceeds the pipeline cap. The inherited wrapper emits its seed JSON only after that later work; its initial summary therefore omitted such discoveries. A post-seal reporting adapter verifies native witnesses, restores the power accounting and preserves the initial report. The search, source, budgets, stopping and selection code remain unchanged. A NOISE label on a whole-pipeline timeout is349's conservative fallback and does **not** show sampling noise caused the miss. [Pilot](../results/ciphertext_only_n11_v4_20261030/PILOT.json), [reporting correction](../results/ciphertext_only_n11_v4_20261030/NATIVE_REPORTING_CORRECTION.json).

## Development and fresh rung

A separately controlled, pre-development I/O hook copies native stderr counters immediately after the native process returns, preserving the original subprocess result unchanged; all scientific349 modules and425 frozen adapters remain untouched. Its control and new telemetry pins precede every development input. All eight development inputs and outputs were sealed and hashed before grading. PASS requires≥7/8 at98%, exact legal physical re-encryption and a two-witness certificate for every residual difference.

| Packet | Pipeline complete | Distance | Accuracy | Re-encrypt | Equivalent | Miss |
|---|---|---|---|---|---|---|
| 425200000 | False | None | 0.000000% | False | False | NOISE |
| 425200001 | False | None | 0.000000% | False | False | DISCOVERY |
| 425200002 | False | None | 0.000000% | False | False | DISCOVERY |
| 425200003 | False | None | 0.000000% | False | False | DISCOVERY |
| 425200004 | False | None | 0.000000% | False | False | DISCOVERY |
| 425200005 | False | None | 0.000000% | False | False | DISCOVERY |
| 425200006 | False | None | 0.000000% | False | False | DISCOVERY |
| 425200007 | False | None | 0.000000% | False | False | DISCOVERY |

Development result **0/8**, miss counts **{'DISCOVERY': 7, 'INFORMATION': 0, 'NOISE': 1, 'STABLE-INFORMATION': 0, 'UNRESOLVED': 0}**. Rung **NOT RUN**: Development gate failed; no rung packets generated. A skipped rung means plant/null counts are unmeasured, not0/4. [Development](../results/ciphertext_only_n11_v4_20261030/DEVELOPMENT.json), [rung](../results/ciphertext_only_n11_v4_20261030/RUNG.json).

## Search-cost anatomy

349's frozen source lacks first-event telemetry. A separate diagnostic build links that exact source with a clock-forwarding observer, retaining RNG, branches, action weights and state updates. The observer records counters at the end of the first successful base draw, when its complete class enters the catalogue, and stops that diagnostic replay. Negative-run draw/endpoint counters match end-of-run counters exactly; positive diagnostic witnesses physically re-encrypt. These are observational work counts, not new gate outputs. Shadow wall times include current load and observer overhead. Two pilot native totals were lost when postprocessing was killed; separately labeled matched-cap native replays supply new diagnostic counters, without replacing those original totals, discovery fractions or gate results. `>` retains right censoring; missing counters from an interrupted native run remain unavailable. [Observer control](../results/ciphertext_only_n11_v4_20261030/OBSERVER_CONTROL.json).

The table uses the first60s seed per case; the compact receipt retains every measured seed, including B2 separately.

| N | Packet | Draws to first class | Endpoint tests to first class | Shadow/native censor seconds | Planted found in seed | Complete classes |
|---|---|---|---|---|---|---|
| 7 | 197450000 | 611 | 3.99e+03 | 0.000623 | True | 4 |
| 7 | 197450001 | 3.22e+03 | 1.5e+04 | 0.00239 | True | 2 |
| 7 | 197450002 | 848 | 5.13e+03 | 0.000781 | True | 4 |
| 7 | 197450003 | 792 | 4.63e+03 | 0.000729 | True | 1 |
| 7 | 197450004 | 734 | 4.36e+03 | 0.000683 | True | 2 |
| 7 | 197450005 | 1.1e+03 | 6.93e+03 | 0.000991 | True | 2 |
| 7 | 197450006 | 369 | 2.58e+03 | 0.000411 | True | 1 |
| 7 | 197450007 | 1.05e+03 | 6.05e+03 | 0.000917 | True | 1 |
| 9 | 349200000 | 3 | 6.81e+03 | 0.00044 | True | 648 |
| 9 | 349200001 | 7 | 1.4e+05 | 0.041 | True | 648 |
| 9 | 349200002 | 21 | 2.72e+05 | 0.0443 | True | 648 |
| 9 | 349200003 | 9 | 3.66e+04 | 0.00135 | True | 648 |
| 9 | 349200004 | 24 | 1.52e+05 | 0.0032 | True | 648 |
| 9 | 349200005 | 6.78e+03 | 3.13e+07 | 0.213 | True | 1 |
| 9 | 349200006 | 9 | 3.87e+04 | 0.00131 | True | 648 |
| 9 | 349200007 | 11 | 3.95e+04 | 0.00145 | True | 648 |
| 11 | 425100000 | 53 | 6.87e+07 | 1.31 | False | 40894 |
| 11 | 425100001 | >4.34e+03 | >7.68e+09 | 60.2 | False | 0 |
| 11 | 425200000 | 101 | 4.63e+07 | 7.84 | True | 47495 |
| 11 | 425200001 | >2.34e+04 | >9.34e+09 | 60 | False | 0 |
| 11 | 425200002 | 168 | 2.22e+08 | 1.62 | False | 41049 |
| 11 | 425200003 | 62 | 7.43e+07 | 8.76 | False | 51988 |
| 11 | 425200004 | 137 | 3.73e+07 | 0.342 | False | 45139 |
| 11 | 425200005 | 15 | 1.37e+07 | 1.06 | False | 25422 |
| 11 | 425200006 | >4.28e+03 | >6.64e+09 | 60 | False | 0 |
| 11 | 425200007 | 112 | 8.4e+07 | 0.699 | False | 29414 |

| N | Arm | Planted class: first seeds | Planted class: all completed native seeds |
|---|---|---|---|
| 7 | B1 | 8/8 | 8/8 |
| 9 | B1 | 8/8 | 18/18 |
| 11 | B1 | 1/10 | 1/16 |
| 11 | B2 | 0/2 | 0/4 |

The all-seed fractions are descriptive because sequential stopping selects which later seeds run. N7/N9 are349's complete eight-case validation/development cohorts, not its selected miss study. N11 pilot/development cohorts remain separately identified in the receipt. A complete physical class may have zero source likelihood; first-class discovery cost is different from finding the planted class and selecting a98% answer.

Both fits use lognormal accelerated-cost regression, including no-class seeds as right-censored observations at their actual endpoint/draw counters. The exponential is `cost=exp(a+b*(N-9))`; the power model is `cost=exp(a)*(N/9)^b`. Only the first seed per plant enters a fit. Extrapolations are fitted median work counts, **not validated runtime forecasts or proven complexity laws**.

| Cost unit | Model | a | b | Events | Censored | AIC | N13 median cost | N17 median cost |
|---|---|---|---|---|---|---|---|---|
| draws | exponential | 5.4 | -0.127 | 23 | 3 | 124 | 133 | 80 |
| draws | power | 5.38 | -1.65 | 23 | 3 | 123 | 118 | 75.6 |
| endpoint_tests | exponential | 13.4 | 2.81 | 23 | 3 | 120 | 5.03e+10 | 3.87e+15 |
| endpoint_tests | power | 13.8 | 24.6 | 23 | 3 | 123 | 8.56e+09 | 6.24e+12 |

Only three sizes are available; alphabet size, action geometry, source length and packet difficulty also change. These data cannot establish a universal asymptotic law. The unchanged binary also has `MAXN=12` and supports only `m<=2`; the proportional N13/N17 cells require `m=3`. Their extrapolations are counterfactual summaries that this frozen executable cannot run. DISCOVERY means the planted class was absent from the observed native catalogue, even if other physical classes were plentiful. INFORMATION/STABLE-INFORMATION require the frozen posterior diagnostic; pipeline timeouts do not establish an information limit. No apparent speed for the first arbitrary class should be used as a forecast for recovery of the planted class.

Stage4 took **265.549s**. Its sampled physical/source phase timings and all fit data are in [SCALING](../results/ciphertext_only_n11_v4_20261030/SCALING.json). The source-phase sample is descriptive and its linear forecast does not account for all memoization.

| Packet | Native classes | Positive source among16 sampled rows | Physical replay forecast seconds | Source forecast seconds before memo savings |
|---|---|---|---|---|
| 425100000 | 40894 | 3/16 | 11.1 | 421 |
| 425200000 | 47495 | 1/16 | 13.1 | 477 |

**Decision: improve search and exact source-support filtering before another rung.** Seven development misses lack the planted exact class. The remaining plant did discover it, but the pipeline never reached a selection. There is no demonstrated INFORMATION or STABLE-INFORMATION miss and no evidence here that changing the source/language prior would fix recovery. In the sampled catalogues most rows have zero source probability; evaluating every complete candidate after native enumeration is already too costly for the whole-case budget. More budget alone is not supported by the poor planted-class discovery fraction or by the widely divergent extrapolations. The exponential endpoint fit has AIC120.455 versus123.319 for power, which is descriptive preference, not validation of a complexity law. First-class draw-count fits are almost flat/decreasing while endpoint work rises sharply; raw draw counts hide the growing work per base.

## Preservation and delivery

Frozen historical and425 adapter pins, all input/output seals, regenerated plants and every emitted certificate pass the final audit. Bulk catalogues, outputs, evaluator answers, certificates and executables remain ignored with byte sizes and SHA256s in the generated manifest. The solver receives input packets only; answers are kept in a separate evaluator directory and not read until cohort output seals exist. This is dataflow withholding, not permission-isolated blinding. [Audit](../results/ciphertext_only_n11_v4_20261030/AUDIT.json), [bulk manifest](../results/ciphertext_only_n11_v4_20261030/GENERATED_MANIFEST.json), [reproduction](../results/ciphertext_only_n11_v4_20261030/REPRODUCE.md).

Lane1 folds pending administrative rows into IDEAS, updates README and rebuilds/tests the research map. No AGENTS growth, Eye/private-fixture/historical Eye-answer access, game/saves/login/download/install/contact/external research posting, other-clone write, unrelated-process intervention, persistent setting or power/event-log access occurred. No cipher SIGNAL, family exclusion, Tier2 promotion, actual-input authorization or owner-gate credit follows.

Delivery rebase folded **35** handoffs (2 early,33 newly published), preserving their original stops and procedural qualifications. This is administrative integration only; the new418/436/445 language/replication summaries did not enter425 budget selection, grading or scaling. All frozen pins and seals were rechecked after rebase. [Delivery receipt](../results/ciphertext_only_n11_v4_20261030/DELIVERY_REBASE.json).

Final delivery rebase adds4 handoffs448/451/453/455 (**39 total**), preserving prior-misspecification and procedural/finite-scope limits. This changes no425 experiment, fit or verdict. [Final delivery receipt](../results/ciphertext_only_n11_v4_20261030/DELIVERY_FINAL.json).

Concurrent-delivery closeout adds steps450,454 (**41 total handoffs**), with all original qualifications retained and no change to425 science.

NEXT: Build exact source-support pruning inside N11 v4 search, with exhaustive tiny weighted-posterior controls.
