# Language-prior rung (c) v2, N9 — step 448

**Verdict: PRIOR_MISSPECIFIED.** No human-readable text appeared. All plaintexts use three anonymous classes; this is a synthetic calibration experiment, with no Eye access or owner recovery-gate credit.

Owner/orchestrator direction, lane3. Conservative start **2026-10-30T02:50:10Z**, four-hour monotonic cap. One computational worker; all numerical thread pools fixed to1. Process niceness adjustment was denied by the sandbox; computation continued with one worker and no system change. Shared ledger/map/README/AGENTS and other pending files were untouched.

## Diagnosis of the sealed 436 catalogues

The original posterior drop is reproduced exactly. The following is a telescoping attribution: remove A’s coupled source likelihood first, then add the six token-origin groups in the displayed order, marginalising all six namings at every step. Token origins are reconstructed from deterministic replay of the sealed plants. Each LM term retains its actual preceding context, including manufactured tokens. These group effects are order-dependent; they are not uniquely defined causal shares of a coupled posterior. B2 never receives origin labels.

| Contribution to truth log-posterior (bits) | 436100000 | 436100001 |
|---|---:|---:|
| remove_A_joint_source | -4.867018 | +0.000000 |
| background | +1.667723 | -0.473467 |
| motif | +0.000000 | +0.000000 |
| BE | -7.876717 | -3.115823 |
| edit | +1.848382 | +0.000000 |
| fork | -7.514057 | -10.115560 |
| opening | +4.169084 | -2.726363 |
| Total B−A | -12.572602 | -16.431212 |

With the planted naming fixed, B’s truth log-posteriors are -1.384407 and 0.000000. Summing six names instead changes them by **-13.925412** and **-18.131652 bits**. The truth’s own naming mass is almost entirely on its planted name; competing classes can nevertheless exploit a different naming. The six-name implementation is algebraically correct. Its bad behavior here follows the misspecified emitted-token likelihood, not a numeric log-sum bug.

B2’s historical truth-posterior gains are **+0.223081** and **+0.137073 bits**. Full named scores, origin counts, normalization checks and uniform-source comparisons are in DIAGNOSIS.json.

## B2 source likelihood

B2 applies the frozen pooled order5 Markov model to the latent common background once, the latent motif once, and each independent one-token BE window once. It retains349’s uniform distinct fork assignments, independent12% substitution channel, uniform motif geometry and accepted BE-child mixture. A forward sum over at most81 suffix states integrates every background string. Outer finite sums integrate every consistent motif placement, BE child and all six global symbol namings. A’s conditional key-class masses are unchanged. No opening cribs are added.

The source rejects exactly5/6 of BE-child geometries: three early BE choices would overwrite forced-distinct fork letters. Conditioning leaves the accepted child sets at clocks2/3/4/5 as {012}/{3 or5}/{4}/{6 or7 or8}; clock6 keeps {0 or1 or2}. This rejection probability does not depend on language tokens. Missing background emissions are integrated, including latent positions overwritten by manufacturing. The implementation is an exact finite sum in its specified model, evaluated in Float64.

Literal436 plants draw empirical heldout book windows. B2 uses their frozen Markov surrogate, so “exact” refers to marginalisation under that surrogate, not an assertion that empirical books are order5 Markov. P0 is the declared finite calibration hurdle; its verdict does not by itself prove a normalization error or a universal claim about priors. No evaluator source window, book identity, origin map or planted key enters scoring. The nine pinned source books, symbol map and original split boundaries remain unchanged.

Tests exhaustively compare the forward DP against strings of lengths1–7, check a normalized toy with noisy copies/fork/motif/BE, and recover the frozen349 source probabilities when every Markov transition is uniform. Results and numerical errors are in DIAGNOSIS.json. Kernel and model hashes are byte-identical to436 (KERNEL_PINS.json).

## P0: full-length calibration

Status: **PRIOR_MISSPECIFIED**. Mean B2 planted-class log-posterior gain across eight fresh plus two historical plants: **undefined**, with **6/10** positive. Required: mean>0 and at least six positive. Fresh tags 448000000–007. All fresh A/B2 outputs were sealed before grading.

The required ten-case mean is **undefined**, because plant **448000005** has no discovered exact planted class (its catalogue is empty). Both finite-catalogue truth posteriors are 0, so log2(B2/A) has an undefined 0/0 ratio and is not assigned a made-up gain. The pre-generation P0 plan explicitly fails this case. The **9 finite-case mean is 0.015290 bits**; the seven discovered fresh cases average **-0.031792 bits**. These are post-seal descriptive subsets and do not replace P0’s required ten-case mean. Six of ten gains are positive, but the mean criterion is not established.

Fresh A classMAP misses: {'DISCOVERY': 1, 'POSTERIOR': 2}; B2 misses: {'DISCOVERY': 1, 'POSTERIOR': 2}. B2 rescues 1 A miss and loses 1 A success. The mandated PRIOR_MISSPECIFIED stop therefore includes a discovery limitation; this result does not establish that the repaired generative prior has negative average gain.

Fresh98% successes: A classMAP **5/8**, B2 classMAP **5/8**; A’s original ball **6/8**.

| Tag | A rank | B2 rank | B2 truth gain (bits) | A/B2 98% |
|---:|---:|---:|---:|---|
| 448000000 | 3 | 4 | 0.217723 | 0/0 |
| 448000001 | 2 | 5 | -0.152425 | 1/0 |
| 448000002 | 4 | 3 | 0.302678 | 0/1 |
| 448000003 | 2 | 2 | 0.404530 | 1/1 |
| 448000004 | 2 | 1 | 0.428222 | 1/1 |
| 448000005 | None | None | unmeasured | 0/0 |
| 448000006 | 1 | 3 | -1.163110 | 1/1 |
| 448000007 | 1 | 2 | -0.260161 | 1/1 |

## Miss-regime finder

Status: **NOT RUN**. Selected f: **None**.

At each f, the preserved opening includes the forced fork at clock opens[b]; new body length is opens[b]+1+floor(f×(old length−opens[b]−1)). The original34998% ball grades the A-only finder, as requested, and classMAP is reported alongside. The first qualifying f must have A≤2/4 with at least2POSTERIOR misses.

| f | A original ball | A classMAP | DISCOVERY | POSTERIOR | Qualifies |
|---:|---:|---:|---:|---:|---|
| 0.6 | NOT RUN | NOT RUN | unmeasured | unmeasured | unmeasured |
| 0.4 | NOT RUN | NOT RUN | unmeasured | unmeasured | unmeasured |
| 0.25 | NOT RUN | NOT RUN | unmeasured | unmeasured | unmeasured |

No f was sampled because the earlier binding stage stopped the run.

## Prepared comparison and pilot

Every comparison arm selects a classMAP witness, breaking exact ties lexicographically; A uses exact Fraction comparisons and B2/O use Float64 log scores. A’s unchanged original98% ball is also reported. Every complete witness is independently physically re-encrypted under a legal key, globally aligned to the plant and graded at98%. Both full witnesses and all residual coordinates certify ciphertext equivalence. An absent planted class is DISCOVERY; a present but unsuccessful choice is POSTERIOR. Posterior ranks and masses are conditional on the finite discovered catalogue.

The oracle is pilot-only: an order5 ngram trained on its own planted text, used after input-only A/B2 outputs are sealed. Pilot power requires at least one A classMAP miss become an O98% success, with the null unreadable in every arm. Readability requires a complete witness and raw six-name book score per character above the linear99th percentile of200 order0shuffles of an independent mapped book window of the same total length, reset at the same body boundaries. All arms share one threshold per packet. This replaces the degenerate random-key control.

Pilot status: **NOT RUN**. Oracle rescues: **unmeasured**. Successes: unmeasured. Readable nulls: unmeasured. Binding P0 failed: mean truth-posterior gain>0 and>=6/10 positive were required. No later plants generated.

## Development and fresh rung

Development status: **NOT RUN**. A/B2 successes: unmeasured. Binding P0 failed: mean truth-posterior gain>0 and>=6/10 positive were required. No later plants generated.

DEV PASS requires B2≥6/8 and B2≥A+2. Forecast uses twice the maximum pilot cost and leaves30minutes for closeout; a shortened run must have at least4development plants. No rung is generated before full DEV PASS.

Rung status: **NOT RUN**. A/B2 successes: unmeasured. Readable nulls: unmeasured. Binding P0 failed: mean truth-posterior gain>0 and>=6/10 positive were required. No later plants generated.

RUNG_C PASS requires B2≥3/4 with physical/residual certificates and0/4readable nulls. Unrun cases are unmeasured, never counted as failures. No actual-input run is part of this task.

## Receipts and preservation

Compact receipts live in results/language_prior_rung_c_v2_n9_20261030/: DIAGNOSIS, P0, MISS_REGIME, FREEZE, PILOT, DEVELOPMENT, RUNG and CLOCK. Bulk catalogues, answers, executable, source caches and certificates remain ignored, with byte sizes and SHA256 hashes in GENERATED_MANIFEST.json. REPRODUCE.md records exact commands. Intermediate seals preserve stage output hashes.

Last recorded charged time: **1939.636 seconds**, UTC **2026-10-30T03:22:29.639194+00:00**. This includes setup, diagnosis, trials and closeout to that checkpoint; final artifact-budget/commit/push checks remain under the same cap.

No Eye input, private fixture, historical Eye answer,418continuation or425products were read, searched, hashed or fitted. No unicity/crib-bit laws were computed. No game, save, Steam/login, contact, external research post, system/power setting, event log, global installation or other-process intervention occurred. Frozen436 files were read-only. All new writes remain repository-local. No new cipher SIGNAL or recovery-gate credit is claimed.

NEXT: Validate B2’s prior gain on fresh N7 synthetic plants with exhaustive key-class catalogues, separating source fit from discovery failures.
