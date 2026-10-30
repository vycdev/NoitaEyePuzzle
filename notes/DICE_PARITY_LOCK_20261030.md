# Step 662: DICE24 parity lock and the parity-free corner arm

No unknown readable text appeared or was sought. **DP_LOCK_DEPENDENT; Eye LOCK_ABSENT.**

Start: 2026-10-30 10:41:25 UTC. The owner-described never-sleeping host is charged by UTC elapsed time; three-hour cap with 20 minutes reserved for delivery. One research worker and one numerical search thread. All new bulk, caches and temporary files stay in this clone’s ignored generated directory.

## Exact lock and controls

DICE24 parity lock. The copied 523 factory composes permutations by its multiplication table. Its three S4 voices have only even reader elements, and each letter right-multiplies every one of them by an odd element (not just the routed voice). Starting at the identity, multiplicativity of the sign gives sign(g_j(t))=(-1)^t before emission. Output coordinate g_j(t)r_a therefore has sign (-1)^t. Each of the 72 distinct S4 coordinates, and thus each of their labels under a fixed bijection D, occurs at only one position parity. Every body uses the same initial state and D, so the parity assignment agrees across all nine bodies. A different common initial state merely reverses an entire voice's parity convention. Separate arbitrary initial states would invalidate this pooled claim and are outside the literal code. The 11 C11 labels are unrestricted, hence U<=11. Delete those labels from the within-body adjacency graph. Each remaining edge joins positions t,t+1 and therefore opposite fixed label parities; this is an explicit two-colouring, proving OCT<=11. Cross-body edges and a continued parity origin after an odd-length body would invalidate the inference and are tested faults. U is descriptive and not the frozen Eye decision; OCT is the invariant graph obstruction.

DP24 correctness. Each voice uses distinct readers, disjoint output-coordinate blocks, and a bijective output lookup, so at every state its full reader bank is injective and decoding recovers the unique letter before applying the same state update. If a emits coordinate g_j r_a, the exact routed-voice guard h_(j,a)R_j excludes r_a: the next bank in that voice consists of g_j h_(j,a)R_j and cannot contain the emitted coordinate, while all other voices have disjoint blocks. This proves no doubles for any input, with C11 unchanged. For states g and f, the blockwise left maps x -> f_j g_j^-1 x conjugated by D map every output of any common continuation from g to the output from f. Associativity commutes these maps with all right updates, proving the same covariance. Allowing odd readers and both signs of nonidentity updates removes the compulsory parity clock; it does not prove absence of every accidental finite-sample lock.

Other literal locks. R_BATCH_SUM emits L[2*address(a,q)+t%2], with a fixed L and common phase zero, so its graph is bipartite without deletion (OCT=0, U=0). HARP83 has an even-reader/odd-update S4 voice and a rotation-reader/reflection-update D16 voice, hence 56 parity-locked labels and the necessary bounds U,OCT<=27 after deleting H27. These are necessary constraints, not sufficient tests for those models. No universal <=11 lock is claimed for the remaining reference arms. No finite synthetic maximum is a mathematical universal bound.

The graph controls enumerate all 1,099 simple graphs on one through five vertices against brute-force deletion, nine clique plants and five disjoint-triangle plants (including OCT 12 and 20). The separate certificate checker rejects a repeated cycle vertex and an even cycle; direct independent recounts detect cross-body edges and a parity origin continued across bodies. One logic repair was consumed before reference generation: the first cross-body fault fixture added an edge already present in the correct graph. It was replaced with disjoint bodies, then the entire suite passed. The original failure and correction are preserved in CONTROL_REPAIR.json. No second repair is permitted. One formatting-only repair compacted prototype JSON with identical parsed values; the originally sealed pretty bytes remain in generated/pre_reference_PROTOTYPES.pretty.json and both hashes are recorded.

## Frozen synthetic reference census

64 paired blocks, 32 English and 32 Finnish, each on all ten arms. Four fixed public prototypes per alphabet for every small-register arm, rotated by language-local block ordinal modulo four; full per-prototype/language quantiles are in REFERENCE_QUANTILES.csv and REFERENCE_TABLE.json. The source is the copied 646 TB3/A+BE3 source and its one-position book rotation within language. Prototype, source and output-label seeds are fresh in namespace 662000000+. No source, key or detector parameter was selected against the Eye reading.

| Arm | U min / median / max | OCT minimum lower / maximum upper | exact / 64 | packing lower min / max |
|---|---|---|---:|---|
| DICE24 | 0 / 11 / 11 | 0 / 11 | 64 | 0 / 11 |
| DP24 | 72 / 81 / 83 | 19 / 52 | 0 | 19 / 25 |
| K0 | 41 / 74 / 83 | 18 / 53 | 28 | 13 / 25 |
| R_6_3 | 72 / 78 / 83 | 22 / 53 | 0 | 22 / 25 |
| LF4-TC6 | 43 / 70.5 / 83 | 19 / 52 | 31 | 13 / 25 |
| QT_TC6_3 | 43 / 71.5 / 83 | 19 / 52 | 29 | 14 / 25 |
| HARP83 | 23 / 27 / 27 | 21 / 27 | 62 | 16 / 24 |
| LOCK18 | 70 / 81 / 83 | 19 / 52 | 0 | 19 / 25 |
| DUET83 | 76 / 81 / 83 | 19 / 53 | 0 | 19 / 26 |
| R_BATCH_SUM | 0 / 0 / 0 | 0 / 0 | 64 | 0 / 0 |

Reference exactness: **BOUNDED_STAGE_TIME_LIMIT**, 278/640 optima proved; 362 retain certified intervals. 40-minute Stage-2 limit: CP-SAT has not proved optimality on the listed graphs; all intervals retain independently checked feasible colourings and odd-cycle packing lower certificates.

An interval table is not an exact OCT census. Every reported upper bound has a separately checked two-colouring after deletion; every group also has a separately checked vertex-disjoint odd-cycle packing. Each odd cycle needs a deleted vertex, and vertex-disjoint cycles need distinct deletions, which proves the packing lower bound. The CP-SAT model uses one deletion bit and one colour bit per observed label; for each undeleted edge its two Boolean clauses force opposite colours, minimizing the number of deletions. CP-SAT may prove a stronger lower bound than the packing. Finite maxima do not create universal model exclusions. The final reference table and statistic/reader code were sealed before raw Eye access.

## Single Eye graph reading

The one c1 reading gives **U=82; OCT in [24, 50]**, not proved exact, with an independent packing of 24 vertex-disjoint odd cycles. Frozen label: **LOCK_ABSENT**. EYE_RECEIPT.json retains every packing edge as a zero-based (body, c1 position) reference, the deleted labels and checked colouring, plus placement against every reference arm. There was one raw read, no raw hash and no fitting. All rebuilding consumes this receipt, never the raw Eye file.

Literal exclusions from the proved locks: DICE24 (necessary U,OCT<=11); R_BATCH_SUM (necessary U=OCT=0); HARP83 (necessary U,OCT<=27 from its 56 locked labels). DP24, K0, R_6_3, LF4-TC6, QT_TC6_3, LOCK18 and DUET83 have no proved incompatible lock here and are not excluded by this reading. This does not exclude the non-deck family or different reset conventions. A finite reference-tail placement is descriptive only.

## Fresh paired corner cohort

1024 blocks, half EN and half FI, excluded 16-block timing pilot. DICE24, DP24 and K0 share each source; DP24 has its own copied protected null. The five floors are passages>=18, extras>=13, closures>=69 without UNKNOWN, noncommutations>=119, triangle support>=25 without conflicts. C5 is those five floors jointly, S2 in 45–95, occupancy1–4<=6/144 and occupancy5–8>=8/144, using actual opportunity counts. E8 and the offset-four floor do not enter this rule. No step-661 event was read or tested.

| Arm / language | J5 count and exact 95% interval | C5 count and exact 95% interval |
|---|---|---|
| DICE24 / pooled | 726/1024 [68.01, 73.67]% | 173/1024 [14.65, 19.33]% |
| DICE24 / en | 359/512 [65.95, 74.05]% | 84/512 [13.30, 19.90]% |
| DICE24 / fi | 367/512 [67.56, 75.55]% | 89/512 [14.20, 20.95]% |
| DP24 / pooled | 722/1024 [67.61, 73.29]% | 57/1024 [4.24, 7.15]% |
| DP24 / en | 363/512 [66.75, 74.80]% | 29/512 [3.83, 8.03]% |
| DP24 / fi | 359/512 [65.95, 74.05]% | 28/512 [3.66, 7.81]% |
| DP24_NULL / pooled | 806/1024 [76.07, 81.18]% | 5/1024 [0.16, 1.14]% |
| DP24_NULL / en | 409/512 [76.14, 83.27]% | 1/512 [0.00, 1.08]% |
| DP24_NULL / fi | 397/512 [73.67, 81.08]% | 4/512 [0.21, 1.99]% |
| K0 / pooled | 473/1024 [43.10, 49.30]% | 39/1024 [2.72, 5.17]% |
| K0 / en | 231/512 [40.75, 49.54]% | 23/512 [2.87, 6.66]% |
| K0 / fi | 242/512 [42.87, 51.69]% | 16/512 [1.80, 5.03]% |

Null cap failures: 0/1024, retained without replacement. Primary exact paired p is the worse completion, assigning each missing null either binary outcome; both endpoint completions and all observed 00/01/10/11 counts are retained in MAIN_REPORT.json. More than 1% failures takes precedence as INCONCLUSIVE_NULL.

| Comparison | 00 / 01 / 10 / 11 complete pairs | missing | worst-completion one-sided exact p |
|---|---|---:|---:|
| DICE_vs_DP | 801 / 50 / 166 / 7 | 0 | 4.937056784e-16 |
| DP_vs_K0 | 929 / 38 / 56 / 1 | 0 | 0.039487774 |
| DP_vs_NULL | 967 / 0 / 52 / 5 | 0 | 2.220446049e-16 |

| Arm / language | S2 | E8 | first-event H | flatness | b | Lmax | R | J | M | U | OCT lower / upper | 13-runs | doubles |
|---|---|---|---|---|---|---|---|---|---|---|---|---:|---:|
| DICE24 / pooled | 16/60/169 | 0/0.1964/0.6182 | 0/1.075/28.2 | 92.09/199.2/515.4 | 60.88/152.9/439.5 | 2/4/16 | 0/250/396 | 0/1028/4297 | 1/13/46 | 0/11/11 | 0/11/11 / 0/11/23 | 2 | 0 |
| DICE24 / en | 20/59.5/169 | 0/0.1951/0.6182 | 0/1.108/25.15 | 107.3/248/515.4 | 72.06/187.7/439.5 | 2/4/16 | 0/252/387 | 0/1022/4297 | 1/13/46 | 1/11/11 | 1/11/11 / 1/11/16 | 1 | 0 |
| DICE24 / fi | 16/60/131 | 0/0.1967/0.6 | 0/1.066/28.2 | 92.09/169.8/440.7 | 60.88/125.1/364.1 | 2/4/16 | 0/248/396 | 0/1030/4149 | 1/12.5/41 | 0/11/11 | 0/11/11 / 0/11/23 | 1 | 0 |
| DP24 / pooled | 8/33/166 | 0/0.1711/0.7347 | 0/0.8262/23.51 | 87.72/221.3/585.7 | 62.01/169.3/441.4 | 1/3/11 | 0/245/407 | 0/1024/1.444e+04 | 1/12/166 | 68/81/83 | 18/22/26 / 36/48/54 | 0 | 0 |
| DP24 / en | 8/32.5/166 | 0/0.179/0.7027 | 0/0.7896/23.51 | 113.6/312.9/585.7 | 87.97/247.5/441.4 | 1/3/11 | 0/245.5/407 | 0/1014/1.444e+04 | 1/12/166 | 68/79/83 | 18/21/25 / 36/44/53 | 0 | 0 |
| DP24 / fi | 10/33/115 | 0/0.1644/0.7347 | 0/0.858/21.71 | 87.72/162.8/349.9 | 62.01/122/289.4 | 1/3/9 | 0/245/396 | 0/1037/3809 | 1/13/48 | 74/82/83 | 19/23/26 / 42/50/54 | 0 | 0 |
| DP24_NULL / pooled | 2/15/108 | 0/0.1875/0.8947 | 0/0.2214/21.39 | 87.72/221.3/585.7 | 62.01/169.3/441.4 | 1/1/5 | 0/265/443 | 0/1155/1.743e+04 | 1/15/183 | 68/81/83 | 18/23/26 / 38/49/55 | 0 | 0 |
| DP24_NULL / en | 2/16/108 | 0/0.2/0.8276 | 0/0.2656/18.23 | 113.6/312.9/585.7 | 87.97/247.5/441.4 | 1/1/5 | 0/265.5/443 | 0/1146/1.743e+04 | 1/14/183 | 68/80/83 | 18/22/25 / 38/45/53 | 0 | 0 |
| DP24_NULL / fi | 2/15/73 | 0/0.1716/0.8947 | 0/0.1654/21.39 | 87.72/162.8/349.9 | 62.01/122/289.4 | 1/1/5 | 0/265/423 | 0/1160/8321 | 1/15/123 | 74/82/83 | 21/23/26 / 43/51/55 | 0 | 0 |
| K0 / pooled | 19/78/213 | 0.125/0.428/0.7818 | 0/0.9223/31.24 | 98.71/434.3/1206 | 63.72/308.6/990.9 | 1/3/24 | 24/261/456 | 24/1016/3371 | 2/12/42 | 41/75/83 | 13/21/31 / 28/43/55 | 1 | 0 |
| K0 / en | 21/81/213 | 0.125/0.4269/0.7818 | 0/0.8613/31.24 | 104/475/1197 | 73.19/337.2/990.9 | 1/3/24 | 75/261/405 | 95/1015/3371 | 3/12/36 | 41/73/83 | 13/20/29 / 28/41/55 | 1 | 0 |
| K0 / fi | 19/75/195 | 0.1455/0.4286/0.75 | 0/1.054/29.07 | 98.71/415.4/1206 | 63.72/285.5/990.2 | 1/3/12 | 24/261/456 | 24/1016/3316 | 2/12/42 | 41/76/83 | 13/21/31 / 30/43.5/55 | 0 | 0 |

Cells above are min/median/max; full seven-quantile arrays, undefined counts, per-prototype strata, all five occupancy bins and pooled first-event hazard ratios are in MAIN_REPORT.json. H is hazard5–8/hazard1–4; repeat-map R is sum(class size−1), J is sum choose(class size,2), M is the largest class, using detected passage joins without opening joins. OCT in the main descriptive census uses a 0.05-second CP-SAT cap and retains bounds; it is not asserted exact. The independently checked packing bound is reported separately.

For literal DICE24, the proved OCT≤11 bound additionally tightens the main-census intervals. The table retains the raw capped-solver upper bounds, which can be looser than that analytic bound.

| Arm / language | occupancy1–4 | 5–8 | 9–16 | 17–32 | 33–64 |
|---|---|---|---|---|---|
| DICE24 / pooled | 0/0.02083/0.2847 | 0/0.04861/0.2569 | 0/0.05208/0.3368 | 0.01389/0.05208/0.1146 | 0.01562/0.04167/0.07726 |
| DICE24 / en | 0/0.02083/0.2847 | 0/0.04861/0.2569 | 0/0.05208/0.3368 | 0.01389/0.05208/0.1146 | 0.0191/0.04167/0.07639 |
| DICE24 / fi | 0/0.02778/0.2153 | 0/0.04861/0.25 | 0/0.05208/0.2535 | 0.02083/0.05208/0.1042 | 0.01562/0.0408/0.07726 |
| DP24 / pooled | 0/0.006944/0.2222 | 0/0.02083/0.2569 | 0/0.02778/0.2639 | 0.005208/0.02778/0.1024 | 0.006944/0.02257/0.05469 |
| DP24 / en | 0/0.006944/0.2014 | 0/0.02083/0.2569 | 0/0.02778/0.2639 | 0.005208/0.02778/0.1024 | 0.006944/0.02344/0.05469 |
| DP24 / fi | 0/0.006944/0.2222 | 0/0.02083/0.2569 | 0/0.02778/0.2049 | 0.005208/0.02951/0.1024 | 0.006944/0.02257/0.05208 |
| DP24_NULL / pooled | 0/0.006944/0.2361 | 0/0.006944/0.2361 | 0/0.01042/0.1806 | 0.001736/0.01389/0.04861 | 0.005208/0.01389/0.03125 |
| DP24_NULL / en | 0/0.006944/0.1458 | 0/0.006944/0.2361 | 0/0.01389/0.1806 | 0.001736/0.01389/0.04861 | 0.006076/0.01476/0.02951 |
| DP24_NULL / fi | 0/0/0.2361 | 0/0.006944/0.1806 | 0/0.01042/0.1771 | 0.001736/0.01302/0.03993 | 0.005208/0.01302/0.03125 |
| K0 / pooled | 0.006944/0.09722/0.4375 | 0/0.1111/0.4028 | 0.006944/0.07986/0.2847 | 0.005208/0.03472/0.09896 | 0.002604/0.01736/0.0408 |
| K0 / en | 0.006944/0.1042/0.4375 | 0/0.1111/0.4028 | 0.01042/0.07986/0.2847 | 0.006944/0.03472/0.09896 | 0.005208/0.01823/0.0408 |
| K0 / fi | 0.006944/0.09722/0.3681 | 0.006944/0.1111/0.4028 | 0.006944/0.07639/0.2708 | 0.005208/0.03472/0.09028 | 0.002604/0.01736/0.03646 |

Frozen first-match verdict: **DP_LOCK_DEPENDENT; Eye LOCK_ABSENT**. Descriptive language labels: {'en': 'DP_LOCK_DEPENDENT', 'fi': 'DP_LOCK_DEPENDENT'}. These qualify, and do not replace, the pooled label. All J5/C5 paired transitions by language are retained.

## Power, validation and limits

markdown-it-py and its mdurl dependency were installed only into the authorized venv, with repository-local pip cache. The sandbox refused nice -n10 with Operation not permitted; the programs continued at permitted priority with the one-worker/thread limit. No privilege escalation or system-setting change was attempted.
The excluded pilot took 22.392 seconds including validation. Doubled 1,024-block forecast 2866.131 seconds; selected n=1024. Exact whole-rule planning power is 0.999999823. POWER_*.json records serialized-cohort checks through the actual finalizer. Planning assumes independent arm Bernoulli outcomes at DICE24 .13, DP24 .12, own null .03, K0 .035; it is not a guarantee for unknown outcome correlations.

Before the main groups, all eight verdicts and precedence cases passed the actual entry point, production JSON/Markdown writer and markdown-it HTML renderer in frozen DICE24/DP24/DP24_NULL/K0 row order, with injected control and reading failures. Missing-null completion extrema were checked against full enumeration.

Validation passed: all 3072 original groups physically re-encrypted and decoded independently (3,154,944 characters), including every C5 group; all 1024 successful nulls checked against protected-block relabelling, histograms, openings/forks and no doubles. The slow independent detector, second floor and lag code, U recount and independent graph/certificate route matched on 16 distinct balanced blocks, 64 packets across all arms. Eight balanced blocks truly regenerated from seeds. The full JSON table rebuilt canonically in an empty directory with byte-identical Markdown and rendered HTML. No second Eye read.

A further empty-directory rebuild also matches the full reference JSON and per-prototype CSV, saved-receipt Eye placements, and available pilot/main JSON, Markdown and rendered HTML. EMPTY_REBUILD.json records zero raw Eye reads in this rebuild.

INPUT_AUDIT.json records an unplanned historical-summary exposure during an R/J/M definition lookup: a search in the exact old public repeat-map note returned position-equality-map summaries including 363 constrained positions/111 classes, after the models, prototypes and statistic were frozen. It returned no transition-graph U or OCT and no raw Eye data. No model, threshold, solver or verdict changed; the exposure is recorded as prior information in EYE_STARTED.json.

Exact binomial intervals are conditional arithmetic, not an iid or common-rate claim across reused books and four public prototypes. The inherited null is feasibility conditioned, with no proven uniformity or mixing. The DP24 intervention changes reader and step pools together; a DP_LOCK_DEPENDENT label is the frozen operational comparison, not proof that parity alone causes the difference. No actual-input key fit, plaintext search, decoder, family-weight update, cipher SIGNAL, Tier 2 promotion or recovery-gate credit occurred; the owner’s 98%-plus-proven-equivalence gate is unchanged.

Input discipline: no prohibited in-flight step content was read. An initial filename-only discovery over results was broader than the exact-path rule; subsequent content access used exact named paths, including the additional historical-note lookup disclosed above. No private fixture, historical answer, game/save/login, contact, external research post, unrelated-process intervention, system setting or power/event-log access. Shared ledger/map/README/AGENTS were not edited. Only this task’s pending handoff is written.

NEXT: Run a matched-prototype parity-breaking dose study to locate which DICE24 constraint drives the synthetic corner advantage.
