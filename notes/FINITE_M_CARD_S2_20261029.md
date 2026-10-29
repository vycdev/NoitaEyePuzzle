# Finite-m decks: joint fingerprint card and post-divergence returns — October 29, 2026

**No readable Eye plaintext appeared. The fitting set under the frozen joint rule is m16** among m8, m16, m24 and m32. A FIT is compatibility with this sampled source/key prior, not cipher identification or recovery.

Owner/orchestrator Tier 1, step 92/lane 2. UTC start **2026-10-29T10:51:25Z**; three-hour measured-awake cap includes preparation, waits and delivery. Charge is max(UTC elapsed, monotonic elapsed plus initial setup); the owner declares this Mac never sleeps. Every stage has before/after checkpoints in [CLOCK.jsonl](../results/finite_m_card_s2_20261029/CLOCK.jsonl). Report checkpoint: **835.052 seconds**.

The [protocol](../results/finite_m_card_s2_20261029/PROTOCOL.json) was sealed before any new or regenerated plant, SHA-256 **`fe69ff518b13d9f8a33824c272cf604309301a300cc5cbeba56f2bd409638181`**. Namespace base **92,000,000**; pilot 92,000,000, main 92,100,000, secondary routes 92,200,000 and arm B 92,300,000 are disjoint. No draw was replaced or source/key setting tuned.

## Unchanged source, encoder and measurements

**Step 90 arm A is exactly the card default.** It calls the unchanged step-76 `totalEye(trial,.6)` sampler: nine pinned public books, natural-text background with 12% substitutions, the same opening tree, optional copies and four forced motif copies. Its function body matches the step-89/card sampler after removing comments and whitespace; all eight replay sources also match complete plaintext arrays. Arm A is primary here, so there is no different arm-A comparison to add. All historical sources and implementations are hash-pinned in PROTOCOL; the lane-1 clone supplies only read-only public books and saved synthetic step-90 packets.

The unchanged step-90 m-deck key factory accepts integer m=24. It composes m sampled transpositions per letter with its common shuffle, rejecting illegal read banks as before; this does not require distinct/disjoint swaps. The full control retains its original full-XGAK output convention. The exact step-89 import `scripts/marathon8b_card_20261029.py` supplies the card scorer, with only output/clock paths rebound. All 12 scoring ASTs equal step 82. The unchanged step-90 S2 implementation is imported from `s2_robust_null_20261029.cjs`; no historical research CLI or Eye adapter is invoked.

Only the stored exact card-v2 Eye scalars and owner-supplied **S2=66/1,152**, **drop-E1/W1=48/1,120** are used. No raw or cached Eye messages are opened or hashed, and no new Eye statistic is computed. Synthetic S2 counts matching labels at distances 1–32 strictly after the first mismatch, for every pair with a nonempty exact prefix; bodies truncate at the shorter length. Drop removes the entire E1/W1 pair only.

## Oracles and binding power pilot

**All oracles pass.** The first four saved step-90 arm-A m16 and first four m32 packet lines regenerate byte-for-byte, including every S2/per-pair/source/key field. Four saved step-89 default m8 pilot packets regenerate exactly, and every card-score field plus all six float hex values rescores exactly. Any mismatch would have stopped before new plants. [ORACLES.json](../results/finite_m_card_s2_20261029/ORACLES.json).

The pilot uses **64 each m8/m16/m32/full**, 32 English/32 Finnish and all nine books. One-sided asymptotic Mann–Whitney, with ties and continuity correction: **S2 m8>m32 U=4096, p=8.50307925519e-23**; **b full<m8 U=1179, p=1.74370017259e-05**. Both required gates **PASS**. The central-95% b alternative also passes.

| Pilot law | S2 median [central95%] | b median [central95%] | Stored Eye b inside? |
| --- | --- | --- | --- |
| m8 | 212 [133–287] | 87.216895 [58.413242–128.527397] | yes |
| m16 | 96 [59–163] | 80.2054795 [56.1392694–109.009132] | no |
| m32 | 34 [10–79] | 79.826484 [56.1392694–110.90411] | yes |
| full | 13 [5–29] | 79.2579909 [53.6757991–105.02968] | no |

Pilot central95% uses ranks 2/63 of 64. The pilot is a binding power check, and none of its packets counts toward the fresh main or pooled-b fresh denominator. [PILOT.json](../results/finite_m_card_s2_20261029/PILOT.json).

## Main card: the same 256 packets per m

Every main law has **128 English/128 Finnish, all nine books and 256 distinct keys**. Source draws are paired across m. Inclusive empirical scalar endpoints are ranks **7/250**; each of the six structure items independently requires at least **26/256** threshold hits. Zero adjacent doubles is mandatory. Triangle hits require zero timed failures. Joint structure is reported separately, without adding a new joint-frequency threshold.

| Scalar / stored exact Eye value | m8 central95% / verdict | m16 | m24 | m32 |
| --- | --- | --- | --- | --- |
| flatness / 155.4469328140214 | 104.046738–205.230769 / PASS | 94.8334956–179.692308 / PASS | 90.3076923–161.75073 / PASS | 83.842259–161.912366 / PASS |
| b / 110.9041095890411 | 67.6986301–136.486301 / PASS | 58.2237443–111.851598 / PASS | 59.9292237–106.166667 / FAIL | 58.0342466–109.19863 / FAIL |
| bc / 92.26900584795321 | 67–128.473773 / PASS | 60.2302158–112.709343 / PASS | 58.2771739–106.056198 / PASS | 59.7630162–106.852071 / PASS |
| T_b / 7116.508650519031 | 6724.00577–7524.71165 / PASS | 6645.50519–7163.609 / PASS | 6582.70473–7100.80854 / FAIL | 6567.00461–7069.4083 / FAIL |
| T_bc / 6863.093117408906 | 6772.66667–7669.89926 / PASS | 6628.35294–7281.0973 / PASS | 6619.41206–7092.70508 / PASS | 6601.58577–7081.92991 / PASS |
| EW_b / 0.08782557042401293 | -0.122659048–0.310084309 / PASS | -0.182097386–0.265731758 / PASS | -0.21647222–0.211116939 / PASS | -0.194462881–0.212866517 / PASS |

| Structure item / per-packet threshold | m8 hits/256 | m16 | m24 | m32 |
| --- | ---: | ---: | ---: | ---: |
| passages ≥18 | 200 | 208 | 193 | 208 |
| extras ≥13 | 204 | 213 | 203 | 218 |
| max_offsets ≥4 | 199 | 215 | 201 | 220 |
| closures ≥69 | 194 | 204 | 191 | 205 |
| noncommuting ≥119 | 203 | 212 | 195 | 212 |
| triangle_agreements ≥25 | 204 | 209 | 191 | 212 |
| Joint six structure items | 183 | 192 | 178 | 195 |
| Adjacent doubles | 0 | 0 | 0 | 0 |

There are **0 timed closure caps/UNKNOWN counts**. Closure output is a certified count capped at 69 for threshold testing, not an invented exact count above 69. All main timed triangle failures are zero. [CARDS.json](../results/finite_m_card_s2_20261029/CARDS.json) records every scalar, individual structure frequency and hard-item verdict.

## Main returns and frozen joint result

| Law | Failed card items | Joint structure | S2 median [central95%] | 66 inside? | Drop median [central95%] | 48 inside? | FITS? |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| m8 | none | 183/256 | 230 [136–340] | no | 225 [135–337] | no | no |
| m16 | none | 192/256 | 102 [51–187] | yes | 99 [48–183] | yes | yes |
| m24 | b, T_b | 178/256 | 60 [26–117] | yes | 59 [25–116] | yes | no |
| m32 | b, T_b | 195/256 | 40 [13–81] | yes | 39 [13–80] | yes | no |

| Law | 66 upper add-one rank | 66 lower add-one rank | 48 upper rank | 48 lower rank |
| --- | --- | --- | --- | --- |
| m8 | 257/257 | 1/257 | 257/257 | 1/257 |
| m16 | 231/257 | 28/257 | 251/257 | 8/257 |
| m24 | 104/257 | 156/257 | 183/257 | 76/257 |
| m32 | 25/257 | 234/257 | 84/257 | 179/257 |

**Primary fitting set: {m16}.** FIT requires every card item and primary 66 containment. The 48 pair-removal comparison is descriptive robustness and does not change this rule. There is no interpolation, post-result m selection, parameter estimate, whole-family exclusion or cipher identification. These predictive checks are conditional on the frozen source/random-key priors and already-exposed stored Eye values. [S2.json](../results/finite_m_card_s2_20261029/S2.json), [JOINT.json](../results/finite_m_card_s2_20261029/JOINT.json).

The m16 pass has limited margin: only **9/256** plants have b at least the stored Eye value, and **48 is exactly the inclusive lower endpoint** of its drop-pair interval. Those facts do not change the frozen verdict, but make independent source replication more informative than treating m16 as an identified parameter.

## Secondary descriptions

The nonblocking stage started with **10199.8 seconds** remaining, exceeding the required 45 minutes. Each secondary cell has 128 plants, 64 English/64 Finnish and all nine books. Routes use the unchanged step-89 S01/S02 codecs and default source. Arm B uses the unchanged step-90 no-copy source; only the source law changes.

| Source / law | S2 median [central95%] | 66 inside? | Drop median [central95%] | 48 inside? |
| --- | --- | --- | --- | --- |
| A_S01 | 11 [3–37] | no | 11 [3–36] | no |
| A_S02 | 10 [2–90] | yes | 9 [2–89] | yes |
| B_m16 | 113 [54–184] | yes | 111 [51–175] | no |
| B_m32 | 43 [17–78] | yes | 41 [15–74] | yes |

These use inclusive central95% ranks 4/125 of 128. Neither route secondary gets a new full-card verdict here; the arm-B comparisons do not alter the primary default-source fitting set.

| Law | b ≥ stored Eye / pooled n | Fraction | Exact binomial95% interval | Historical n |
| --- | --- | --- | --- | ---: |
| m8 | 93/720 | 12.9167% | 10.5534–15.5884% | 464 |
| m16 | 9/256 | 3.51562% | 1.61994–6.56862% | 0 |
| m24 | 4/256 | 1.5625% | 0.427327–3.95208% | 0 |
| m32 | 4/256 | 1.5625% | 0.427327–3.95208% | 0 |

Clopper–Pearson intervals describe the pooled b tail probability under the common sampler. They do not override the fixed main card or FIT rule. Historical identities are deduplicated by law/trial/key hash; this run’s power pilot is excluded. Eligible history: step76 (400 saved m8 rows), step89 (64 saved m8 rows).
Historical step82 skipped: exact named bulk path absent; no recursive discovery or regeneration; exact path `/Users/vycdev/code/NoitaEyePuzzle/results/card_redteam_20261029/generated/fresh_scored.jsonl`.

[SECONDARY.json](../results/finite_m_card_s2_20261029/SECONDARY.json) stores all add-one ranks and history pins.

## Validation, limits and delivery

**1,792 fresh supplied-key packets / 1,840,384 characters** all decode exactly, have zero adjacent doubles, correct body lengths/83-label range and all 36 opening relationships. All cohorts have equal languages, all nine books and distinct keys; sources pair across laws. Every S2 denominator is 1,152 and every drop denominator is 1,120. Twenty seeded-random primary packets independently reproduce flatness, b and T_b (maximum absolute error **9.095e-13**) and every S2/per-pair field. 8 main packets regenerate with every field exact. All historical/model/source pins remain unchanged. [VALIDATION.json](../results/finite_m_card_s2_20261029/VALIDATION.json), [CHECKS.json](../results/finite_m_card_s2_20261029/CHECKS.json).

This is a supplied-key synthetic compatibility study, not an unknown-key recovery attempt. Natural corpus source texts are planted inputs; no readable Eye plaintext is sought or produced. No recovery-gate credit, cipher SIGNAL or Tier 2 promotion is claimed. The owner’s 98%-plus-proven-equivalence gate remains unchanged.

One Python controller and one awaited single-thread Node worker run at a time, with numerical/UV pools set to one; all helpers finish. No installation or download is needed. All new temporary files, caches and bulk packets remain in this task’s ignored generated directory, with a committed [size/SHA manifest](../results/finite_m_card_s2_20261029/GENERATED_MANIFEST.json) and exact [reproduction instructions](../results/finite_m_card_s2_20261029/REPRODUCE.md). The lane-1 clone is read-only.

No shared IDEAS/README/AGENTS/map file or other pending file is edited, and the step-91 red-team directory is not accessed. No raw/cached Eye read/hash, new Eye statistic, private fixture, historical plaintext answer, scratch search, game/save/login, contact, external research post, other-process intervention, system/power setting change or power/event-log access occurs. [Step 92 pending rows](pending/step92_IDEAS_ROWS.md) provide the Tier 1 record and two-sentence summary for lane 1. Artifact-budget and Git delivery occur under the same cap.

NEXT: Replicate the frozen m16 joint card-and-S2 check on independent pinned English/Finnish books with matched m8/full controls, using synthetic packets only.
