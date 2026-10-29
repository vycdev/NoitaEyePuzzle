# TC plus block edits: lag profile — October 29, 2026

**Frozen reading: SHAPE OBSTRUCTION — no knob moves the shape in the binding six-arm pilot. No readable Eye plaintext appeared.** All six source arms retain the structure card, but none improves the frozen shape statistic over saved TB3 at p<.01. Screens and confirmations are **NOT RUN**, as required by the stop rule. This is a bounded source-prior result, not a cipher-family exclusion, recovery-gate result, cipher SIGNAL or Tier2 promotion.

Owner/orchestrator step140, lane2, Tier1. Start **2026-10-29T14:23:43+00:00**; cap12,600 measured-awake seconds. UTC elapsed is charged conservatively on the owner-described non-sleeping Mac. Protocol frozen **2026-10-29T14:27:45.546383+00:00**, SHA-256 `e9fef87b886aacd73b918c4c4c946b86ce789664872774cfc1be4c9f250dc8a6` before saved-score evaluation or new draws. [CLOCK.jsonl](../results/tc_lag_profile_20261029/CLOCK.jsonl) records before-stage checks and after-stage checkpoints. No step122 output was read.

## Frozen shape item

For each of the36 body pairs, find the first same-clock mismatch d; exclude d, then count equal ciphertext labels at d+k for k=1..64. Sum counts and valid opportunities into bins1–4/5–8/9–16/17–32/33–64. The first four bins alone define the primary statistic. Every admitted packet has144/144/288/576/1,152 opportunities.

The published Eye counts are4/11/17/34/17; rates are .0277778/.0763889/.0590278/.0590278/.0147569. The early-to-plateau ratio is **R_early=14/31=.4516129032**; the late-to-near plateau ratio is **R_flat=51/56=.9107142857**. These ratios are descriptive diagnostics, not additional pilot tests.

Exactly one primary statistic is frozen: **D66=132 Σ pᵢ log(pᵢ/qᵢ)**, where pᵢ is each first-four-bin share of the packet’s returns, and qᵢ is proportional to opportunityᵢ×(14/31,1,1,1). Thus the template has the Eye’s early deficit and a flat5–32 rate; the overall rate is profiled out. Scaling every profile to66 returns prevents low-return packets from automatically looking compatible. Zero-return packets receive1,000,000 and fail. The fixed Eye region is **D66≤7.8147279033**. This chi-square3 reference cutoff is a predeclared geometric tolerance, **not a calibrated95% probability** for dependent pairs or normalized fractional counts.

The Eye’s **D66=0.568639415451** is positive because its three plateau bins are slightly unequal. Hand template counts14/31/62/124 give D66=0; the Eye’s hand calculation is2[11log(77/62)+51log(119/124)]. [HAND_FIXTURE.json](../results/tc_lag_profile_20261029/HAND_FIXTURE.json) and [shape.py](../results/tc_lag_profile_20261029/shape.py) specify both cases and the per-packet calculation.

## Complete saved-packet checks, sealed before Stage2

**PASS:544/544 packets**, all TB3/TB6 confirmations256 each and the entire T0 pilot32. The four complete saved packet/score files authenticate against step121’s committed bulk manifest. All64 lag counts/opportunities, S2, E8, P8, median onset, return-pair count and every card scalar/structure/status/hit field agree. An independently written vectorized lag counter and expected-count deviance agree to maximum error **8.53e-14**. The full saved shape scores and receipt were hashed in STAGE1_SEAL.json before Stage2’s implementation commitment and first draw.

| Saved cohort | n | D66 median [central95] | Eye lower add-one rank | Shape-region hits | Corner/triple/onset/onset+shape |
| --- | ---: | --- | ---: | ---: | --- |
| TB3 | 256 | 43.9138 [5.07249, 137.56] | 0.00389105 (0/256≤Eye) | 11 | 191/151/19/4 |
| TB6 | 256 | 55.8655 [7.33177, 182.194] | 0.00389105 (0/256≤Eye) | 9 | 183/149/9/3 |
| T0 | 32 | 96.3404 [33.5291, 167.762] | 0.030303 (0/32≤Eye) | 0 | 1/1/0/0 |

Rank convention is(1+#D66≤Eye D66)/(n+1), inclusive. The Eye is below the minimum of all three cohorts. TB3 and TB6 have4 and3 onset+shape packets respectively, below the requested5/256 lead threshold. Their ordinary onset-corner lead does not establish a shape lead.

## Binding pilot: source knobs and results

All arms preserve unmodified **TC-m16-L3,c=.015673386**, the nine pinned books, opening tree,1,027-character framing, source armA and key law. Source RNG is SHA256([140000000,"source",arm,trial]) first32LE into historical Mulberry32; key salt109 remains unchanged. The32 trial IDs per arm are paired across all arms,16EN/16FI, namespace140020000. Later descendant edits overwrite ancestors; baseline substitutions/motif events are not reinserted. Whole plans are conditioned only on the exact opening tree; the universally inactive TC guard proves zero ciphertext doubles.

- **B1:** BE(1): one same-book length1 replacement immediately after each fork. Smaller block might reduce persistent damage and slow the later hazard fall; early excess may defeat the joint shape test.
- **B2:** BE(2): one same-book length2 replacement immediately after each fork. Two-token disturbance tests short-block duration between B1 and TB3.
- **SP3:** One child per fork; three independent same-book singleton replacements at offsets1,9,17 after fork. Separated disturbance endpoints may spread pair returns across later bins, with an explicit risk of further late suppression.
- **D4:** BE(3) delayed4 positions: replace positions fork+5 through fork+7. Separating fork and block onset tests whether disturbance timing rather than length moves the plateau.
- **MX:** Per fork independently choose length1 or12 with equal probability; immediate same-book block. A short/long duration mixture may smear the recovery-time distribution.
- **P12:** Immediate same-book block length12, skipping any site covered by a baseline copied-motif event in any selected descendant; do not fill skipped sites elsewhere. Long disturbance suppresses short lags while motif protection addresses TF structure loss; no common-tail rewrite.

Each arm must have one-sided asymptotic tie/continuity-corrected Mann–Whitney D66<TB3 p<.01 against the authenticated fixed TB3 n256, and at least4/32 hits for each of the six structure items, with zero doubles. These are the frozen individual pilot p-values; no menu-adjusted significance claim is made.

| Arm | D66 median | U | p toward Eye | Corner/triple/onset/onset+shape | Shape hits | Structure pass |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| B1 | 67.0633 | 5637 | 0.999740240995 | 15/8/0/0 | 0/32 | True |
| B2 | 47.5219 | 4181 | 0.576321610812 | 22/17/0/0 | 0/32 | True |
| SP3 | 74.9693 | 5587 | 0.999607339382 | 18/11/0/0 | 1/32 | True |
| D4 | 160.345 | 7759 | 1 | 10/6/0/0 | 0/32 | True |
| MX | 64.3958 | 5256.5 | 0.995523452694 | 18/11/0/0 | 0/32 | True |
| P12 | 48.6181 | 4267 | 0.650292333585 | 22/17/1/1 | 2/32 | True |

**0/6 arms advance.** P12’s isolated1/32 onset+shape packet is retained in the record and earns no promotion. The binding rule stops generation after192 pilot packets. **Screen128 and fresh confirmation256: NOT RUN for every arm; their counts, JOINT and language results are unavailable, not zero.** No fresh confirmation evidence exists.

Structure order below: passages≥18, extras≥13, max offsets≥4, closures≥69, noncommuting≥119, triangle agreements≥25 with zero failures. UNKNOWN closures do not count as hits.

| Arm | Six structure hit counts /32 | All-six same-packet hits | Plans / opening rejects | Reject rate | Pilot cardv2+S2 JOINT |
| --- | --- | ---: | --- | ---: | --- |
| B1 | 31/32/31/30/32/16 | 15 | 32 / 0 | 0.000% | True |
| B2 | 31/32/31/30/32/16 | 15 | 32 / 0 | 0.000% | True |
| SP3 | 29/31/18/28/30/14 | 8 | 32 / 0 | 0.000% | True |
| D4 | 31/32/30/30/31/17 | 16 | 62 / 30 | 48.387% | True |
| MX | 31/32/29/29/32/16 | 13 | 73 / 41 | 56.164% | False |
| P12 | 31/32/31/30/31/16 | 15 | 148 / 116 | 78.378% | False |

Opening rejection varies from0% to78.378%; these are accepted, opening-conditioned populations. Long/delayed ancestor edits can overwrite later fork distinctions. Conditioning is not a fit to any score and is not a universal unconditioned source law. P12 skips motif positions; its effective edited length can be less than12. All realized edit plans, changed-position counts and masks remain in the generated packet receipts.

## What the source knobs changed

The empirical result does not identify a knob that produces the target profile. Smaller blocks and delayed edits mainly enlarge the unwanted short-lag spike. P12 lowers early returns relative to TB3, but also lowers the plateau; all six pooled profiles still fall from5–16 to17–32. These pooled diagnostics do not replace the per-packet binding test.

| Cohort | Rate1–4 | Rate5–8 | Rate9–16 | Rate17–32 | Rate33–64 | Pooled R_early | Pooled R_flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eye | .027778 | .076389 | .059028 | .059028 | .014757 | .451613 | .910714 |
| TB3 | 0.075222 | 0.047607 | 0.035536 | 0.019124 | 0.014645 | 2.69785 | 0.483429 |
| TB6 | 0.075792 | 0.036296 | 0.026123 | 0.016418 | 0.014204 | 3.44028 | 0.556296 |
| B1 | 0.155599 | 0.097656 | 0.051649 | 0.022569 | 0.015788 | 3.73994 | 0.336933 |
| B2 | 0.081814 | 0.061415 | 0.039822 | 0.020399 | 0.016466 | 2.57212 | 0.433846 |
| SP3 | 0.137804 | 0.099609 | 0.036567 | 0.021050 | 0.015625 | 3.75422 | 0.365578 |
| D4 | 0.302300 | 0.042535 | 0.037543 | 0.018175 | 0.013970 | 11.1186 | 0.463561 |
| MX | 0.113281 | 0.075521 | 0.046007 | 0.018446 | 0.015218 | 3.28597 | 0.330311 |
| P12 | 0.061849 | 0.031901 | 0.029839 | 0.017198 | 0.014757 | 2.69959 | 0.563389 |

The predeclared shape obstruction is limited to these six source interventions at32 packets each. A nonsignificant pilot does not prove that small effects are absent, and noTC-family exclusion follows. The source duration/timing choices affect the early spike, but **none tests positively as the controller of a flat5–32 plateau**.

| Pilot arm | EN S2 median [95%]; Eye66 inside | FI S2 median [95%]; Eye66 inside | b / S2 / C6 containment |
| --- | --- | --- | --- |
| B1 | 52.5 [26, 125]; True | 62.5 [27, 106]; True | True / True / True |
| B2 | 41.5 [14, 99]; True | 45.5 [20, 73]; True | True / True / True |
| SP3 | 58 [18, 82]; True | 60 [14, 107]; True | True / True / True |
| D4 | 68 [31, 108]; True | 68 [24, 121]; True | True / True / True |
| MX | 46.5 [23, 83]; True | 50.5 [22, 117]; True | True / True / True |
| P12 | 32 [17, 47]; False | 32 [13, 60]; False | True / False / True |

These small pilot strata use inverse empirical ranks1/16; they are diagnostic. Full six-scalar intervals, all per-language fields and conditioning counts are in PILOT.json. The existing card constants are reused unchanged; the only new Eye inputs for the lag item are the quoted bin counts/opportunities. No Eye arrays were accessed.

## Validation, artifacts and delivery

**PASS:192 new supplied-key packets /197,184 characters**, all lengths/ranges/opening relations, zero doubles and zero guard firings. Independent physical scatter decoding and scalar/lag/shape checks cover24 packets,4 per arm; maximum scalar/shape discrepancy **9.95e-13**. Sixteen complete packets seed-replay exactly, including key/source/ciphertext, edits, attempts and rejection counts. No unknown-key search or readability scoring was performed.

A waiting Python controller invokes one single-thread Node worker; numerical/UV/V8 pools are limited to1. **Priority limitation:** nice -n10 was attempted, but the workspace sandbox returned “setpriority: Operation not permitted”; the workers completed at inherited priority. There was no escalation, settings change, process inspection or intervention in another process. All task/temp/cache/bulk writes are repository-local; other-clone accesses are read-only pinned public corpora and the historical C6 implementation. No installation or download occurred.

PROVENANCE.json records exact read paths and historical-pin checks. GENERATED_MANIFEST.json seals ignored jobs/packets/scores/logs; REPRODUCE.md supplies commands and dependencies. Step121’s files, historical protocols and the owner98%-plus-proven-equivalence gate remain unchanged. Lane1 owns IDEAS/map/README/AGENTS; only this task’s pending handoff is written. No research-map build was run. CHECKS.json records staged artifact-budget validation.

NEXT: Test whether resampling the post-fork substitution rate, with TC and block-edit timing fixed, changes the conditional5–32 return-hazard slope on fresh synthetic packets.
