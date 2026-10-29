# Two-class fixed leak screen at m12, m20 and m24 — step 134

**SCREEN CANDIDATE.** Synthetic fixed-source screen only; no Eye input, fit, or readable Eye text. All nine cells completed after passing their binding pilots. The observed finite-menu maximum is m24-L3, 55/128 corners and 40/128 triples, with a pointwise exact 95% binomial triple interval of 23.35–40.04%. This is a selected maximum among nine correlated cells, with no multiplicity adjustment; it is not a confirmed improvement or an optimum.

## Frozen protocol and prerequisite

Start 2026-10-29 14:19:27 UTC, 10,800-second awake cap, 1,200-second delivery reserve. The owner states this Mac never sleeps, so UTC elapsed is the conservative awake measure. [Frozen protocol](../results/tc_leak_m_screen_20261029/PROTOCOL.json), its SHA and [clock](../results/tc_leak_m_screen_20261029/CLOCK.jsonl) are retained. The nine original c values are unchanged by m: L1=.066292153, L2=.025507133, L3=.015673386. Source arm A, universal no-double rejection, readers, U[p]=S[T[p]], fixed legal actions, no state-dependent repairs, and uniform control construction are inherited from step 109. No conditional crossing regime or key-prior reweighting was used.

Before fresh draws, 118 pinned dependency/manifest records were authenticated and 8 saved TC plus 8 uniform packets were regenerated exactly against authenticated saved packets and scores, including source, key, transcript, ciphertext, six scalars, S2, E8 and structure statuses. Independent scatter decode and universal no-double checks passed; maximum scalar discrepancy was 0. PRECHECK_PASS was timestamped 14:20:15 UTC. After the run, all 27 local runtime script copies were also compared against those previously authenticated lane2 pins and matched; that copy comparison was not timestamped before generation. See [precheck](../results/tc_leak_m_screen_20261029/PRECHECK.json) and [dependency inventory](../results/tc_leak_m_screen_20261029/DEPENDENCIES.json).

## Binding pilot

Each m has 64 fresh L3 and 64 source-paired uniform controls, balanced 32 EN/32 FI. Upward one-sided paired sign-permutation tests used 9,999 fixed permutations and add-one p-values. Every structure item passed at least 7/64 in each TC and corresponding control.

| m | b p | C6 p | TC structure counts P,E,O,C,N,T | Control counts | Result |
|---:|---:|---:|---|---|---|
| 12 | 0.0001 | 0.0001 | 62,63,61,60,63,34 | 52,57,55,52,55,54 | PASS |
| 20 | 0.0001 | 0.0001 | 56,59,57,55,57,33 | 50,52,51,48,52,52 | PASS |
| 24 | 0.0001 | 0.0001 | 58,61,60,56,59,43 | 50,52,51,49,51,48 | PASS |

All three advance. Pilot generation and scoring took 27.17 seconds; its throughput forecast for the 1,152-packet screen was 81.51 seconds, plus independent validation and the reserved delivery time, well within the cap. The pilot detects bias and structure; it does not establish E8 success or power to rank small corner-rate differences.

## Sealed main screen

128 per cell, 64 EN/64 FI, paired across cells with all nine books and no replacements. Packet and score hashes were [sealed](../results/tc_leak_m_screen_20261029/SEAL.json) at 14:22:58 UTC before aggregate inspection. Corner means b≥110.904 and S2≤66; triple adds C6≥32.5091324; onset corner adds E8≤15/66 and undefined E8 fails. CI is the unadjusted exact binomial 95% interval for the triple fraction. EN/FI is triple count out of 64 in each language. Structure counts are P,E,O,C,N,T; all exceed 13. JOINT uses all six card-v2 scalar intervals at ranks 4/125, all six structures, zero doubles, and S2 containment. E8 is a separate sensitivity, not part of that original JOINT.

| Cell | Corner | Triple | Onset corner | Triple 95% CI | EN/FI triples | Structure | JOINT | E8 contains 15/66 | Candidate |
|---|---:|---:|---:|---|---|---|---|---|---|
| TC-m12-L1 | 0 | 0 | 0 | [0.0000, 0.0284] | 0/0 | 106,110,109,104,107,103 | False | False | False |
| TC-m12-L2 | 0 | 0 | 0 | [0.0000, 0.0284] | 0/0 | 121,127,126,117,119,83 | False | False | False |
| TC-m12-L3 | 1 | 1 | 0 | [0.0002, 0.0428] | 1/0 | 122,126,124,119,123,69 | False | False | False |
| TC-m20-L1 | 3 | 1 | 0 | [0.0002, 0.0428] | 1/0 | 109,115,114,107,111,105 | True | False | False |
| TC-m20-L2 | 19 | 13 | 0 | [0.0552, 0.1674] | 5/8 | 117,121,122,115,118,85 | True | False | True |
| TC-m20-L3 | 21 | 15 | 1 | [0.0671, 0.1859] | 6/9 | 119,123,124,119,119,65 | True | False | True |
| TC-m24-L1 | 7 | 1 | 0 | [0.0002, 0.0428] | 1/0 | 110,112,112,109,111,104 | False | True | True |
| TC-m24-L2 | 37 | 21 | 1 | [0.1045, 0.2398] | 12/9 | 108,113,113,104,110,77 | True | False | True |
| TC-m24-L3 | 55 | 40 | 0 | [0.2335, 0.4004] | 21/19 | 119,125,126,118,120,69 | True | False | True |

The exact-published b cutoff 110.9041095890411 and published C6 32.5091324 produce the same corner and triple counts in every cell. The rounded E8=.227 and exact E8=15/66 give the same counts here. E8 is defined for all packets. m24-L1 fails card-v2 scalar T_b; the three m12 cells fail S2 containment despite passing the six scalar intervals. Eight of nine cells miss E8 containment; m24-L1 contains it but fails the T_b scalar. Even the strongest triple cell has zero onset corners and E8 median 0.634. These limited fingerprint tests do not establish a full fingerprint match.

The m12 fresh replication exactly matches step 109's screen counts at all three levels: corner/triple 0/0, 0/0, 1/1 out of 128, respectively. This is a replication anchor, not an untested setting. Exact intervals, individual six-scalar and structure statuses, C6/S2/E8 distributions, EN/FI strata and descriptive leave-one-book-out results are in [SCREEN.json](../results/tc_leak_m_screen_20261029/SCREEN.json); the samples share source trials and book omissions are descriptive. [AUDIT.json](../results/tc_leak_m_screen_20261029/AUDIT.json) records rounded and exact onset sensitivities.

## Independent validation and limits

All 1,536 pilot/main packets had correct lengths, range and 36 prefix relations, zero doubles and guards, and the universal no-double property; worker supplied-key physical round trips passed. An independent inverse/scatter decoder and direct six-scalar, C6, S2 and E8 rescore passed four preselected cases per cell (36 total), maximum difference 1.14e-12. All 32 lag-return integers were independently recounted in those 36 cases. Eight seed replays spread across cells reproduced whole packets exactly; eight packets passed repeated-window fixed-action checks at distinct physical states. See [validation](../results/tc_leak_m_screen_20261029/VALIDATION.json) and [audit](../results/tc_leak_m_screen_20261029/AUDIT.json).

The original candidate rule yields m20-L2/L3 and m24-L1/L2/L3; no confirmation was run. Card-v2 and onset summarize selected features rather than the complete fingerprint; all source, key and rejection distributions are synthetic and fixed. This screen cannot establish a global optimum, exclude the family, remove key bits, recover plaintext or earn owner-gate credit. No cipher SIGNAL or Tier 2 promotion follows. No Eye input, private fixture, game, login, external post or unrelated process was accessed.

Reproduction and ignored bulk hashes: [REPRODUCE.md](../results/tc_leak_m_screen_20261029/REPRODUCE.md), [manifest](../results/tc_leak_m_screen_20261029/GENERATED_MANIFEST.json).
