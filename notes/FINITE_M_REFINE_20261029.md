# Finite-m refinement — October 29, 2026

No readable Eye plaintext appeared. This supplied-key synthetic comparison tests predictive compatibility under the frozen nine-book source and key priors; it supplies no cipher identification, recovery-gate credit or Tier 2 promotion.

Owner/orchestrator Tier 1, step 94/lane 2. Start **2026-10-29T11:10:50+00:00**, cap 10,800 measured-awake seconds including preparation, waits and delivery. Report checkpoint **560.344s**. The Mac is owner-declared never-sleep; charge is max(UTC elapsed, monotonic elapsed plus setup). Stage clocks are in [CLOCK.jsonl](../results/finite_m_refine_20261029/CLOCK.jsonl).

[PROTOCOL.json](../results/finite_m_refine_20261029/PROTOCOL.json) was frozen before any plant, SHA256 **`d2e92854d2f9c544dd9623c9db6777299f38e86fb5c49856c430062fbdfe8b1c`**. Namespaces: pilot94,000,000; main94,100,000; disjoint from 76–93. No source draw replaced and no fitted parameter tuned. Only stored card-v2 Eye scalars and S2=66/1,152, drop-E1/W1=48/1,120 were accessed; no raw/cached Eye read/hash or new Eye statistic.

The step76 totalEye(trial,.6) default sampler, step90 m-deck factory (including full-control convention), card scorer scripts/marathon8b_card_20261029.py and S2 implementation scripts/s2_robust_null_20261029.cjs are unchanged and hash-pinned. The card scorer is imported exactly as in step92, with only output/cache paths rebound. Nine public books and old synthetic packets are read-only, with lane1 supplying public books. Step92 protocol SHA fe69ff518b13d9f8a33824c272cf604309301a300cc5cbeba56f2bd409638181 and its dependencies remain unchanged.

The per-letter wrapper calls the intact m8 and m24 factories with the same key trial, verifies their common deck/shuffle/read bank, and selects each letter’s action and rejection count from its requested size. The four all-m16 controls exercise that selector and reproduce complete m16 key bytes. This freezes a coupled per-letter key prior, rather than defining a new sequential variable-size RNG stream.

Frequency ranks pool the unchanged normalized source books separately by language, counting all plaintext symbols including SPACE and breaking ties by alphabet index. N1 assigns 8 to the top 8 and 24 to the rest; N2 reverses this. These rankings use source text only.

| Language | Descending source-frequency rank (SPACE shown as ␠) | N1 mean m | N2 mean m |
| --- | --- | ---: | ---: |
| en | ␠ETAONIHSRDLMUWFCGYPBVKJXQZ | 13.507696 | 18.492304 |
| fi | ␠AINTESLÄKUOMHVRPJYDÖGBFCZWXÅQ | 13.179424 | 18.820576 |

All 8 historical oracle lines (4 m16,4 m8) regenerate byte-for-byte with line SHA receipts; every saved card-score field, all float hex values and S2/per-pair field rescore exactly. All 4 all-m16 wrapper keys are byte-exact. Any mismatch would have stopped the run. [ORACLES.json](../results/finite_m_refine_20261029/ORACLES.json).

Binding pilot: 64 per m12/m20/N1/N2,32EN/32FI and all nine books. One-sided asymptotic Mann–Whitney S2(m12>m20), ties/continuity corrected: **U=3869.5, p=1.99212261545e-18**, PASS. N1/N2 roundtrip exactly and emit zero doubles. Pilot packets do not count later.

| Pilot law | b median [central95%] | S2 median [central95%] |
| --- | --- | --- |
| m12 | 86.0799087 [63.9086758–115.83105] | 147 [77–250] |
| m20 | 83.8059361 [57.086758–103.703196] | 74 [37–134] |
| N1 | 82.2899543 [61.4452055–112.988584] | 87 [37–153] |
| N2 | 86.4589041 [61.2557078–119.052511] | 134 [78–275] |

Main: 256 per law, 128 EN/128 FI, all nine books, globally distinct keys and paired source draws. Every card item is required: scalar endpoints inclusive ranks 7/250, each structure count ≥26/256 independently, triangle hits require zero timed failures, zero doubles. Joint structure is descriptive. FIT also requires 66 inside S2 central95%; drop 48 is descriptive and cannot rescue/kill FIT.

| Law | Card failures | Joint structure | S2 median [95%] | Drop median [95%] | FIT | b tail (CP95) | Corner (CP95) |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| m12 | none | 177/256 | 152 [87–226] | 149 [83–222] | no | 15/256 (5.859%; CP95 3.316–9.48%) | 0/256 (0%; CP95 0–1.431%) |
| m16 | b | 178/256 | 103 [50–180] | 101 [47–179] | no | 6/256 (2.344%; CP95 0.8649–5.031%) | 0/256 (0%; CP95 0–1.431%) |
| m20 | b | 194/256 | 81 [37–141] | 78 [36–140] | no | 3/256 (1.172%; CP95 0.2423–3.386%) | 1/256 (0.3906%; CP95 0.009889–2.157%) |
| N1 | none | 192/256 | 96 [43–182] | 95 [42–181] | yes | 10/256 (3.906%; CP95 1.889–7.066%) | 4/256 (1.562%; CP95 0.4273–3.952%) |
| N2 | none | 181/256 | 126 [60–223] | 124 [58–221] | yes | 9/256 (3.516%; CP95 1.62–6.569%) | 0/256 (0%; CP95 0–1.431%) |

The corner is the predeclared b ≥110.9041 AND S2 ≤66 event. Its interval and the b-tail intervals are exact two-sided Clopper–Pearson 95%; they are descriptive, with no new FIT threshold. b tails use the stored exact b =110.9041095890411.

| Card scalar / exact stored Eye | m12 | m16 | m20 | N1 | N2 |
| --- | --- | --- | --- | --- | --- |
| flatness / 155.4469328140214 | 98.2278481–196.987342 / PASS | 93.7020448–178.722493 / PASS | 89.4995131–175.651412 / PASS | 94.8334956–176.782863 / PASS | 97.7429406–189.390458 / PASS |
| b / 110.9041095890411 | 63.9086758–117.726027 / PASS | 60.4977169–108.061644 / FAIL | 56.5182648–106.356164 / FAIL | 61.06621–112.799087 / PASS | 59.739726–113.36758 / PASS |
| bc / 92.26900584795321 | 64.7683824–117.428571 / PASS | 61.5957821–112.106195 / PASS | 56.0998217–109.932692 / PASS | 58.3333333–118.711443 / PASS | 58.1673307–115.369979 / PASS |
| T_b / 7116.508650519031 | 6629.80507–7289.20992 / PASS | 6614.10496–7163.609 / PASS | 6598.40484–7132.20877 / PASS | 6661.20531–7195.00923 / PASS | 6645.50519–7226.40946 / PASS |
| T_bc / 6863.093117408906 | 6676.90019–7279.79433 / PASS | 6626.07407–7209.03937 / PASS | 6603.33591–7091.57812 / PASS | 6627.20187–7139.50649 / PASS | 6653.16667–7317.06944 / PASS |
| EW_b / 0.08782557042401293 | -0.167426319–0.235985768 / PASS | -0.164191918–0.253338046 / PASS | -0.209628657–0.192491056 / PASS | -0.192511704–0.227661542 / PASS | -0.177375117–0.254556839 / PASS |

| Structure item / threshold | m12 | m16 | m20 | N1 | N2 |
| --- | --- | --- | --- | --- | --- |
| passages ≥18 | 193/256 / PASS | 195/256 / PASS | 209/256 / PASS | 208/256 / PASS | 201/256 / PASS |
| extras ≥13 | 203/256 / PASS | 202/256 / PASS | 215/256 / PASS | 214/256 / PASS | 207/256 / PASS |
| max_offsets ≥4 | 196/256 / PASS | 201/256 / PASS | 211/256 / PASS | 212/256 / PASS | 202/256 / PASS |
| closures ≥69 | 191/256 / PASS | 193/256 / PASS | 206/256 / PASS | 205/256 / PASS | 198/256 / PASS |
| noncommuting ≥119 | 198/256 / PASS | 197/256 / PASS | 212/256 / PASS | 214/256 / PASS | 203/256 / PASS |
| triangle_agreements ≥25 | 202/256 / PASS | 202/256 / PASS | 212/256 / PASS | 212/256 / PASS | 202/256 / PASS |
| Adjacent doubles / must be 0 | 0 / PASS | 0 / PASS | 0 / PASS | 0 / PASS | 0 / PASS |

Timed closure caps: **0**. Counts stopped at 69 are certified lower bounds, not exact counts above 69. [CARDS.json](../results/finite_m_refine_20261029/CARDS.json) preserves every item/verdict.

| Law | 66 upper add-one rank | 66 lower rank | 66 inside? | 48 upper rank | 48 lower rank | 48 inside? |
| --- | --- | --- | --- | --- | --- | --- |
| m12 | 257/257 | 1/257 | no | 257/257 | 1/257 | no |
| m16 | 233/257 | 26/257 | yes | 249/257 | 9/257 | yes |
| m20 | 174/257 | 84/257 | yes | 225/257 | 35/257 | yes |
| N1 | 214/257 | 46/257 | yes | 245/257 | 15/257 | yes |
| N2 | 250/257 | 8/257 | yes | 252/257 | 6/257 | no |

**The uniform fitting band is empty. Fresh m16 fails to replicate** under the unchanged joint rule. The nominal approximation 12·m gives 144, 192 and 240 bits per letter for m12, m16 and m20, respectively, but none belongs to a passing uniform band. These are conditional descriptions of sampled transpositions, not measured key entropy or recovered key size; no interpolation between tested values is justified.
N1 beats uniform: **no**; N2: **no**. Beating requires both FIT and a corner CP95 interval entirely above m16’s interval. No verdict is selected from an unplanned metric.

Descriptive m16 b tail pooled with step 92’s 256: **15/512 (2.93%; CP95 1.649–4.786%)**. All 512 law/trial/key identities are distinct; pilot excluded.

Robustness is descriptive, with no new primary verdict. EN/FI use 128 each and ranks 4/125, requiring 13/128 per structure item. Leave-one-book-out uses the same inverse-ECDF rule at the remaining sample size (ranks ceil(.025n)/ceil(.975n)); these are reanalyses of the same nine books, not independent-book replication.

| m16 split | n | b tail (CP95) | S2 median [95%] | 66 inside | FIT | Flip from pooled? | Failed card items |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| en | 128 | 3/128 (2.344%; CP95 0.486–6.697%) | 101 [51–178] | yes | no | no | b |
| fi | 128 | 3/128 (2.344%; CP95 0.486–6.697%) | 106 [45–184] | yes | no | no | b |
| leave_book_1400 | 213 | 4/213 (1.878%; CP95 0.514–4.738%) | 105 [50–182] | yes | no | no | b |
| leave_book_1342 | 213 | 6/213 (2.817%; CP95 1.041–6.03%) | 103 [49–180] | yes | yes | yes | none |
| leave_book_5186 | 214 | 5/214 (2.336%; CP95 0.7629–5.368%) | 105 [49–180] | yes | no | no | b |
| leave_book_11940 | 235 | 5/235 (2.128%; CP95 0.6944–4.895%) | 105 [50–180] | yes | no | no | b |
| leave_book_13691 | 235 | 5/235 (2.128%; CP95 0.6944–4.895%) | 104 [50–182] | yes | no | no | b |
| leave_book_13920 | 234 | 6/234 (2.564%; CP95 0.9467–5.497%) | 103 [49–180] | yes | yes | yes | none |
| leave_book_36190 | 234 | 5/234 (2.137%; CP95 0.6974–4.916%) | 102 [51–180] | yes | no | no | b |
| leave_book_7000 | 235 | 6/235 (2.553%; CP95 0.9426–5.474%) | 103 [50–182] | yes | yes | yes | none |
| leave_book_45046 | 235 | 6/235 (2.553%; CP95 0.9426–5.474%) | 103 [49–180] | yes | yes | yes | none |

**Flipping robustness splits:** leave_book_1342, leave_book_13920, leave_book_7000, leave_book_45046. Each retains the same six b-tail events while reducing the denominator enough to cross the empirical card boundary. These dependent splits do not establish that a particular book causes the discrepancy.

The fresh m16 result (6/256 b-tail events) and step 92 (9/256) straddle the fixed card boundary. The pooled descriptive interval, 1.649–4.786%, spans 2.5%; this illustrates the limited margin without changing either frozen verdict. N1 has a larger corner point rate, 4/256 versus m16’s 0/256, but their intervals overlap. N2 passes the primary rule while its drop-48 comparison fails; drop containment remains descriptive.

Validation: **1,536 supplied-key packets / 1,577,472 characters**, exact roundtrip, zero doubles, exact lengths/83-label range and all 36 opening relations on every packet. Cohorts use equal languages/all nine books/distinct keys, with source draws paired. All S2 denominators are 1152/1120. Independent recomputation of b,T_b,flatness and every S2/per-pair field on 20 seeded-random packets passes; max scalar error **1.819e-12**. 10 packets regenerate with every field exact. [VALIDATION.json](../results/finite_m_refine_20261029/VALIDATION.json), [CHECKS.json](../results/finite_m_refine_20261029/CHECKS.json).

All production/source/history pins remain unchanged. All new task/temp/cache/bulk writes are local under this task, bulk ignored with size/SHA [manifest](../results/finite_m_refine_20261029/GENERATED_MANIFEST.json) and [reproduction instructions](../results/finite_m_refine_20261029/REPRODUCE.md). One Python controller plus one awaited single-thread Node child, numeric pools 1; no helpers left running. No package install/download needed.

No shared ledger/README/AGENTS/map or other pending file edited; no concurrent step 93/step 84 output accessed. No raw/cached Eye read/hash,new Eye statistic,private fixture,historical plaintext answer,scratch search,game/save/login,contact,external research post,other-process intervention,system/power settings or power/event logs. The owner 98%-plus-proven-equivalence gate is unchanged. Staged artifact-budget check and Git delivery stay inside the same cap.

NEXT: Compare m16, N1 and N2 with full card-v2 and S2 under the unchanged no-copy source, using fresh paired synthetic packets.
