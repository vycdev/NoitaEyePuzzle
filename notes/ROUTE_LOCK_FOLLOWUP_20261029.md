# Route-lock follow-up — October 29, 2026

**No readable Eye plaintext appeared.** Both S01 and S02 replicate their b failure under the frozen pooled-tail rule. A conditional phase-conjugacy law is proved, but it explains only 6.63%/12.67% of complete detected passages, below the 80% mechanism target. Neither fixed copy-dose arm passes the binding power pilot; all fresh 128 dose cards are skipped as **dose too weak to tell**. This is a synthetic supplied-key result, with no Eye fit, new Eye statistic, recovery-gate credit or cipher identification.

UTC start **2026-10-29T10:27:34Z**; three-hour measured-awake cap includes preparation, waits and delivery. Charge is max(UTC elapsed, same-venv monotonic elapsed plus initial charge); the owner declares this Mac never sleeps. Every stage has before/after checkpoints. Report checkpoint **1065.551 seconds**; final Git/check time remains charged. [Clock](../results/route_lock_followup_20261029/CLOCK.jsonl).

## Freeze and historical oracles

The [protocol](../results/route_lock_followup_20261029/PROTOCOL.json) SHA256 is `77583372e7cfb7aa6fe63f0035e83710d6d2b96cf119242168040fc3bbe19caa`, frozen before the first new or regenerated packet. [FREEZE](../results/route_lock_followup_20261029/FREEZE.json) preserves the hash of an unexecuted initial draft and its pre-plant correction: D2 uses a causal forward copy, guaranteeing exact repeated substrings even when length 30 overlaps lag 28 by 2 positions. No plant, outcome or arm was inspected before that correction. Namespaces 89000000/89100000/89200000/89300000 are disjoint from 83/85/86/87/88; the unused 89300000 dose namespace remains undrawn.

S01/S02 codec, step 76 sampler, step 82 m8/full codec, detector and card-v2 scorer are imported unchanged and hash-pinned. Only scorer output/clock globals are rebound to task-owned paths. Card SHA256 `151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb`; the 12 scoring function ASTs also match step 82. All 256 regenerated step 87 route packet lines match the old saved bytes, all 256 score fields reproduce, and the preselected first 4 of each route codec pass bit-for-bit oracles. [Oracles](../results/route_lock_followup_20261029/ORACLES.json), [source audit](../results/route_lock_followup_20261029/SOURCE_AUDIT.json).

## Mechanism: exact conditions and limits

Write the common output labelling as Λ and σδ(Λ[x])=Λ[x+δ]. S01 preserves this relation on every shared continuation once its three-event grant queues agree and previous outputs are related. Equality of the entire alphabet bank in phase-normalized coordinates gives a sufficient entrance condition. S02 reduces exactly to z=h+token, with increment s[a]+a+1 on ordinary letters and s[a]−a−1 on space; previous-output exclusion is its only other effective state. Equal normalized previous outputs, or equal alphabet banks at entry, preserve the same σδ relation.

There is **no universal finite state-convergence length**: S01 has a legal period 4 grant/deny queue cycle with two copies permanently one step apart; S02 has a legal zero-increment letter whose two exclusion states alternate forever. These witnesses refute unconditional convergence to the specified phase relation, without ruling out a different relabelling on a constant-letter stream. The complete induction, equations and scope are in [MECHANISM_LAW](../results/route_lock_followup_20261029/MECHANISM_LAW.md).

| Supplied-key measure,32 packets each | S01 | S02 |
| --- | ---: | ---: |
| Detected canonical passages | 588 | 1034 |
| Entire identical-plaintext passages | 222 | 217 |
| Entire passages proved by the strict law | 39 | 131 |
| Entire maps agreeing with predicted cyclic map, descriptive | 73 | 174 |
| Shared plaintext runs≥8 | 2289 | 2289 |
| Runs reaching sufficient-law condition | 2002 | 2289 |
| Censored before run end | 287 | 0 |
| Sufficient-law onset median, consumed characters | 5 | 1 |
| Noncommuting comparisons | 2602 | 6901 |
| Timed triangle failures | 0 | 0 |

The frozen whole-passage explained fractions are **39/588=6.63%** and **131/1034=12.67%**; respectively 93.37%/87.33% remain unexplained by this law. Even allowing every entire window whose arrows happen to follow the predicted cyclic map gives only 73/588=12.41% and 174/1034=16.83%. The 80% mechanism target fails for both. A detected maximal window can extend beyond a genuine copied/synchronized core; a proved tail does not certify its ends. There are 177/588 S01 and 509/1034 S02 windows containing certified tails of at least 24 characters. [Mechanism counts](../results/route_lock_followup_20261029/MECHANISM.json), [supplement](../results/route_lock_followup_20261029/MECHANISM_SUPPLEMENT.json).

Onsets above are the sufficient-law entrance times among runs that reach that condition, including short remaining suffixes; full histograms and censoring are retained. A separate replay requiring at least 8 remaining outputs gives observed σ-suffix medians 4/0 and sufficient-law medians 5/0 for S01/S02. Arbitrary finite-bijection suffix medians 1/0 are also reported, but those may be incidental and do not establish a state law. No one of these distinct notions is substituted for another. [Onset distributions](../results/route_lock_followup_20261029/ONSET_SUPPLEMENT.json).

All 588 S01 and 1034 S02 passage maps are well-defined partial bijections. The timed triangle C∘A=E holds by construction on its aligned positional support, independently of encoder; zero failures are therefore not independent evidence of synchronization. All 2602/6901 noncommuting comparison failures involve at least one map outside the common cyclic group. An independent audit of every possible phase delta finds 73 S01 and 180 S02 whole cyclic maps, with 0 failures on 241/1324 defined two-order opportunities. Thus this law does not explain the complete noncommuting fingerprint. [All-delta group audit](../results/route_lock_followup_20261029/GROUP_AUDIT.json).

| Key encoding upper bound | S01 EN/FI bits | S02 EN/FI bits |
| --- | ---: | ---: |
| Used mechanical parameters | 1005.828 /1024.900 | 591.928 /611.001 |
| After exact initial-phase/output-label gauge | 999.453 /1018.525 | 585.553 /604.626 |

S01 uses 2 log₂(83!)+A log₂82+log₂83 bits; S02 uses log₂(83!)+A log₂82+log₂83. Unused generated fields and S02 priority are excluded. Initial phase is absorbed into Λ exactly. These are conservative parameter-encoding upper bounds, not entropy or attack-work estimates; further equivalences can reduce them. **Zero key bits were deduced from ciphertext** here, and no required attacker bit count or lower bound is established. The attacker needs only an observationally equivalent effective key.

## Binding 64-packet copy-dose pilot

All cohorts are 32 EN/32 FI. D1 invokes the unchanged sampler with optional membership 1.2 instead of 0.6, saturating its Bernoulli probability at 1.0; its conditional position draws retain the sampler’s own random-consumption behavior. D2 adds one exact in-body repeat per body, uniform length 25–30 and lag 28–35, preserving lengths and the opening tree; it may overwrite an original optional/forced motif. Trial-paired sources are identical across ciphers. Both definitions were fixed before plants.

| Arm / control | Default b median | Dose b median | One-sided MW p | Lever |
| --- | ---: | ---: | ---: | --- |
| D1 / m8 | 90.249 | 85.322 | 0.936671 | FAIL |
| D1 / full | 76.605 | 73.573 | 0.87512 | FAIL |
| D2 / m8 | 90.249 | 86.080 | 0.851686 | FAIL |
| D2 / full | 76.605 | 80.016 | 0.117197 | FAIL |

The binding rule requires a higher median and p<.01 in at least one of these four fixed tests. None qualifies. All four raw p-values are reported without a new multiple-testing claim. No arm was retuned or selected. [Pilot](../results/route_lock_followup_20261029/PILOT.json).

| Default pilot card, n=64 | Failed items | Joint structure |
| --- | --- | ---: |
| S01 | b | 4/64 |
| S02 | none | 33/64 |
| m8 | none | 51/64 |
| full | b, T_b | 45/64 |

S02’s descriptive 64-packet pilot passes; the independently frozen 256-packet confirmation below fails b. A pilot pass is not a fresh confirmation or a cipher identification.

## Default 256-packet confirmation

Each encoder has 128 EN/128 FI. Inclusive empirical endpoints are ranks 7/250; structure requires≥26/256 for each item. Every scalar and structure item is reported; there are no closure caps.

| Scalar, stored exact Eye value | S01 central 95% / verdict | S02 central 95% / verdict |
| --- | --- | --- |
| flatness, 155.446932814 | 82.710808–159.164557 / PASS | 81.417722–156.740019 / PASS |
| b, 110.904109589 | 56.328767–104.840183 / FAIL | 55.191781–102.755708 / FAIL |
| bc, 92.269005848 | 56.275000–104.738211 / PASS | 58.471483–104.040000 / PASS |
| T_b, 7116.50865052 | 6629.805075–7587.512111 / PASS | 6896.707036–8403.918108 / PASS |
| T_bc, 6863.09311741 | 6590.031614–7367.710496 / PASS | 6814.737478–7888.348837 / PASS |
| EW_b, 0.087825570424 | -0.240341–0.230769 / PASS | -0.208367–0.201937 / PASS |

| Structure item / threshold | S01 hits/256 | S02 hits/256 |
| --- | ---: | ---: |
| passages ≥18 | 73 | 194 |
| extras ≥13 | 105 | 204 |
| max_offsets ≥4 | 51 | 196 |
| closures ≥69 | 86 | 194 |
| noncommuting ≥119 | 45 | 134 |
| triangle_agreements ≥25 | 109 | 194 |

Both pass all six individual structure frequencies and five of six scalars; **only b fails**. Joint structure is **26/256 S01**, **119/256 S02**; adjacent doubles and timed triangle failures are zero. Neither whole card passes. The joint frequency is reported separately from the card’s six individual frequency conditions. [All item receipts](../results/route_lock_followup_20261029/DEFAULT_CARDS.json).

## Pooled tails:128 historical+256 fresh per encoder

| Encoder / scalar | Plants≥stored exact Eye | Fraction | Exact binomial 95% CP interval |
| --- | ---: | ---: | ---: |
| S01 / b | 6/384 | 1.562% | 0.576–3.370% |
| S01 / flatness | 13/384 | 3.385% | 1.815–5.720% |
| S01 / T_b | 93/384 | 24.219% | 20.017–28.823% |
| S02 / b | 3/384 | 0.781% | 0.161–2.266% |
| S02 / flatness | 12/384 | 3.125% | 1.625–5.395% |
| S02 / T_b | 329/384 | 85.677% | 81.768–89.024% |

Both pooled b fractions are below the predeclared 2.5% cutoff, so both b failures are **REPLICATED** by that point-fraction rule. S01’s 95% interval crosses 2.5%, so this is not a 95% population exclusion; S02’s upper limit is 2.266%. The intervals and verdict are conditional on the frozen source/key prior, not universal cipher-family exclusions. [Pooled tails](../results/route_lock_followup_20261029/POOLED_TAILS.json).

## Copy-dose card verdicts

| Arm | S01 fresh 128 | S02 fresh 128 | m8 fresh 128 | full fresh 128 |
| --- | --- | --- | --- | --- |
| D1 | SKIPPED | SKIPPED | SKIPPED | SKIPPED |
| D2 | SKIPPED | SKIPPED | SKIPPED | SKIPPED |

All are skipped because the binding lever failed: **dose too weak to tell**. The m8/full 64-packet dose pilots were scored and retained; they are not substituted for the unrun fresh 128 cards. No dose-arm CANDIDATE exists to prompt n=400 confirmation. [Skip receipt](../results/route_lock_followup_20261029/DOSE_CARDS.json).

## Validation and delivery

**1344 scored packets /1380288 characters** all roundtrip under supplied keys, with zero adjacent doubles, correct lengths/labels/opening tree and replayed partial bijections. This includes 1088 new plants and 256 regenerated historical packets. Trial/arm source hashes match across ciphers; every cohort is language-balanced with distinct keys. Twenty seeded-random packets receive 60 independent flatness, b, T_b calculations; maximum absolute error is 9.09e-13. Two 128-packet reference files replay byte-for-byte, for another 256 supplied-key roundtrips. [Validation](../results/route_lock_followup_20261029/VALIDATION.json).

The unchanged card uses only its stored exact Eye scalar values; no raw/cached Eye packet was opened or hashed and no new Eye statistic was computed. No unknown-key fit, private fixture, scratch traversal, historical plaintext answer, game/saves/login, download/install, contact, external research post, other-process intervention, settings or power/event-log access occurred. One single-thread Node child plus a waiting Python controller at a time; all helpers finish. Public corpus reads in lane 1 are read-only and hash-pinned. All caches/temp/bulk files remain in this task’s ignored generated directory. Shared IDEAS/README/AGENTS/map files and the other lanes’ result directories are untouched.

The task-owned [pending rows](pending/step89_IDEAS_ROWS.md) supply Tier 1 entries and a two-sentence summary for lane 1. [Reproduction](../results/route_lock_followup_20261029/REPRODUCE.md), [bulk size/SHA manifest](../results/route_lock_followup_20261029/GENERATED_MANIFEST.json), [checks](../results/route_lock_followup_20261029/CHECKS.json). No shared map build is run.

NEXT: Decompose S01/S02’s noncyclic detected passages into synchronized copied cores, exclusion-boundary extensions and incidental matches on fresh synthetic packets with matched controls.
