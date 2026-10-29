# Language prior versus complete-consistent wrong classes, step 223

The binding alternative-generator pilot **failed**: A=4 passed in **3/4** plants, but A=6 passed in **0/4**. The power pilot and all later fresh stages were stopped as required. This is a sampler stall, so it leaves the language-prior question **unassessed**. No readable decryption appeared, and no Eye body was read, hashed, scored or fitted.

UTC start: **2026-10-29 17:25:37**. The hard cap was 12,600 measured awake seconds. The eight-case research pilot ended at **17:55:56 UTC**, after **1,819.237 seconds**; verification and closeout stayed under the same cap. [START.json](../results/lm_complete_alternatives_v2_20261029/START.json), [CLOCK.jsonl](../results/lm_complete_alternatives_v2_20261029/CLOCK.jsonl), and [RUN_RECEIPT.json](../results/lm_complete_alternatives_v2_20261029/RUN_RECEIPT.json) record timing and totals.

## Exact precheck

Step 212's code was copied byte for byte into this task's `legacy212/` directory. All three required reproductions passed exactly:

| Check | Reproduced result |
|---|---|
| A=4 order-3 held-out cross-entropy, English | 1.9651252916422042 bits/class |
| A=4 order-3 held-out cross-entropy, Finnish | 1.9437120440237703 bits/class |
| A=6 anonymous continuous-window pilot | 51/64; median LLR 2.8639506617827806 nats |
| Productive A=4 case 212002100 | rank 3 among truth plus 32 wrong classes; margin −0.4486632664169292 nats |

The 51/64 result is a historical replay, **not** this task's new geometry power pilot. [STAGE0_PRECHECK.json](../results/lm_complete_alternatives_v2_20261029/STAGE0_PRECHECK.json) includes exact comparisons and source hashes.

## Frozen repair and generator

The 157 mandatory-motif prior is absent. The baseline gives every verified complete-consistent class score zero. The plus score is order-3 interpolated Kneser–Ney log-likelihood, discount 0.75, marginalized uniformly over all A! global class namings. Each shared opening transition is counted once; each child continues its own two-token history through its fork, and histories reset at body starts. This is the prescribed trie likelihood on fixed geometry; no additional normalization for distinct labels at forks is introduced.

Training books, quotas, normalization and training-only class maps are inherited from 212. English book 1342 and Finnish book 36190 remain held out. Plants contain nine unedited natural windows with lengths 13, 14, 16, 13, 18, 16, 16, 16, 15: **137 body tokens and 111 distinct trie transitions**. The deck has N=11, with two transpositions per letter; S and readers are supplied. A=4 is primary and A=6 secondary.

The generator makes simultaneous changes to **two or three distinct transposition-factor slots**, with equal probability. Every selected pair changes. A proposal starts from the true key with probability 1/8, otherwise from the current complete key; it is accepted only if legal and able to decode the complete ciphertext. Same-class moves are allowed. There is no single-factor fallback, action-menu census, language-guided sampling or yield resampling.

This choice directly tests whether coordinated changes can cross 212's incomplete single-factor intermediates without building a full SAT state model. The namespace **223,000,000**, scorer, generator, settings, success rules, analysis, verifier and finalizer were sealed before fresh draws. The preliminary seal and the final pre-draw adjustments are preserved. [PROTOCOL.json](../results/lm_complete_alternatives_v2_20261029/PROTOCOL.json), [SEAL.json](../results/lm_complete_alternatives_v2_20261029/SEAL.json), and [PRESEAL_ADJUSTMENTS.json](../results/lm_complete_alternatives_v2_20261029/PRESEAL_ADJUSTMENTS.json) give details.

## Binding generator pilot and stall profile

Each case targeted 16 distinct wrong classes, with 238 native search seconds reserved inside the 240-second generation-and-verification allowance. Passing required at least 3/4 cases at **each** A.

| A | Case | Verified wrong classes | Proposals | Complete moves | Wrong-class moves | Verified total seconds |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 223000000 | 16 | 1,387 | 30 | 20 | 0.025 |
| 4 | 223000001 | 16 | 1,227 | 33 | 23 | 0.029 |
| 4 | 223000002 | 0 | 2,370,605,056 | 73,196 | 0 | 238.086 |
| 4 | 223000003 | 16 | 1,800 | 31 | 29 | 0.022 |
| 6 | 223001000 | 0 | 1,947,361,280 | 35,278 | 0 | 238.172 |
| 6 | 223001001 | 0 | 1,888,243,712 | 34,471 | 0 | 238.131 |
| 6 | 223001002 | 0 | 1,824,546,816 | 42,707 | 0 | 238.056 |
| 6 | 223001003 | 0 | 1,878,372,352 | 34,073 | 0 | 238.018 |

Total: **9,909,133,630 proposals, 219,819 complete moves, and 48 distinct per-case wrong classes**. A=6 alone used **7,538,524,160 proposals**, finding **146,529 complete moves but zero wrong classes**. Every retained complete witness in each of the five stalled cases had the same physical action key as its root; the accepted moves changed factor representations. These finite samples do not prove global uniqueness, exhaust a neighborhood, or exclude the cipher family.

[STAGE2_GENERATOR.json](../results/lm_complete_alternatives_v2_20261029/STAGE2_GENERATOR.json) retains every case, two-versus-three-factor acceptance counts and failure-depth histograms. The sampled witness log-counts are descriptive **lower bounds**, not total class masses: at most 64 distinct physical keys are retained per class. Exact factorization counts for each sampled action are 55 for identity, 3 for a 3-cycle and 2 for disjoint swaps; these were independently checked over all 3,025 ordered pairs of transpositions, giving 1,321 distinct permutations. No witness-count score affects sampling or the language score.

## Required stop

The A=6 pilot failed the binding gate. Therefore:

| Requested result | Status |
|---|---|
| Fresh tree-conditioned power score out of 64 | Not run |
| True-class ranks for the eight fresh margin plants | Not run |
| Median plant margin and fraction of wrong classes beaten | Not run |
| Four matched-null ranks | Not run |
| LLR bits per differing token by Hamming bin | Not estimated for the margin suite |
| Length scaling and any 98%-accuracy projection | Not run |

The later stages are implemented and their decision branches were rehearsed. The task's stop rule forbids their fresh execution here; there is no external-data or missing-implementation blocker. The target-64 and minimum-16 uniform-rank reference calculations were frozen, but no margin class counts exist from which to report an attained reference floor. No null or language-ranking success is claimed from the generator pilot.

## Verification and preservation

Independent inverse card-position replay verified **102 physical key/plaintext witnesses across all eight cases and 13,974 characters**. All complete ciphertexts matched exactly, source-window coordinates matched, and the independent scalar trie-score error was **zero**. All frozen hashes remained unchanged. See [VERIFICATION.json](../results/lm_complete_alternatives_v2_20261029/VERIFICATION.json).

The pre-seal rehearsals covered pass, failure, missing-case, empty-competitor, all-tie, signed-bit, scaling, naming-invariance, illegal-key, receipt and finalizer outcomes. The full reached-case table was additionally rendered from saved pilot data before the final output seal. This final prose was edited for clarity after results; it changes no frozen code, score, case, metric or decision.

One numerical worker and one thread were used. The sandbox denied an attempt to lower the process's own priority with `nice(10)`; computation remained sequential. All helper processes exited. Initial task-local Python bytecode caches were moved into ignored `generated/` storage at closeout; subsequent commands disabled bytecode writes. No package was installed.

[ACCESS_ALLOWLIST.json](../results/lm_complete_alternatives_v2_20261029/ACCESS_ALLOWLIST.json) lists exact inputs and owned paths. [REPRODUCE.md](../results/lm_complete_alternatives_v2_20261029/REPRODUCE.md) gives commands; [GENERATED_MANIFEST.json](../results/lm_complete_alternatives_v2_20261029/GENERATED_MANIFEST.json) pins ignored bulk. Historical source copies and receipts are preserved. Shared ledgers, maps, README, AGENTS and other pending files were untouched. Forbidden steps 197/187, scratch/private fixtures, historical Eye answers, game/save/login data, other processes, system settings, power and event logs were not accessed. This gives no recovery-gate credit, actual-input authorization, new cipher SIGNAL, Tier 2 promotion or family exclusion.

NEXT: Build a SAT/CP sampler of complete-consistent wrong classes for the stalled A=6 natural plants, starting with supplied-key replay controls.
