# Cycle3 three-body scaling replication, October 30, 2026

Verdict: **MEASURED_EDGE**. Synthetic known-text only; native search cap **600 seconds**, whole worker cap **660 seconds**. No readable Eye text appeared; no Eye input was used.

| N / A | SAT | search UNKNOWN | build/load limit | error / UNSAT | exact 95% conditional interval | successful-case median native s |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 16 / 6 | 4/4 | 0 | 0 | 0 / 0 | [0.3976, 1.0000] | 0.392 |
| 20 / 6 | 3/4 | 1 | 0 | 0 / 0 | [0.1941, 0.9937] | 53.446 |
| 24 / 6 | 2/4 | 2 | 0 | 0 / 0 | [0.0676, 0.9324] | 249.174 |

The exact Clopper–Pearson intervals are conditional reference intervals for four seeds from this synthetic law, not precise success rates. Medians include successful cases only. Censored times are not completed solve times. No N83 runtime law, family exclusion, uniqueness claim or recovery-gate credit follows.

Per-case statuses, construction, load, search, extraction, physical verification, total worker times, counts and available statistics are in [AUDIT.json](../results/cycle3_three_body_scaling_replication_20261030/AUDIT.json). A null field or absent field means unavailable, not zero. Worker watchdog durations include scheduling and termination overhead.

Preparation, controls, pilots, immutable code hashes, case order and forecast are in [PREPARATION.json](../results/cycle3_three_body_scaling_replication_20261030/PREPARATION.json), [PILOT.json](../results/cycle3_three_body_scaling_replication_20261030/PILOT.json), and [PROTOCOL.json](../results/cycle3_three_body_scaling_replication_20261030/PROTOCOL.json). Closed outputs and report were sealed before generating keys were opened; this is dataflow separation, not technical blinding. Post-seal independent physical and seed replay, and clean rebuild are in [REBUILD.json](../results/cycle3_three_body_scaling_replication_20261030/REBUILD.json).

The unchanged 291 encoder uses the 274 action enumeration and clauses, CaDiCaL195, supplied readers 2a, +1 shuffle, reset deck, identity/oriented three-cycles, universal ejection and 40/48/56 source lengths. Another legal witness is valid without establishing uniqueness. No solver/source tuning or historical case substitution was used. [Reproduction and manifest](../results/cycle3_three_body_scaling_replication_20261030/REPRODUCE.md) describe ignored generated artifacts.

## Post-seal comparison and checks

The exposed step 330 counts were 4/4, 4/4 and 2/4 SAT at N16, N20 and N24; this fresh cohort yielded 4/4, 3/4 and 2/4 under the same source, clauses and nominal caps on this shared Mac. The difference of one case at N20 is within the wide conditional reference intervals and does not establish a change in capability. Step 358 stopped on its incorrect nine-body requirement and is not counted as a replication.

The independent N4/A2 enumeration found 600 physical keys across 108 nonempty and 148 empty ciphertext fibers. All 256 CNF SAT/empty statuses agreed; the complete projected CNF key set equaled the physical set in every fiber, and all 600 supplied-key controls passed. The N16 and N24 supplied-key and obvious duplicate-reset contradiction controls passed; solver UNSAT is uncertified. The real SAT, search timeout, build/load timeout, early exit and contradictory UNSAT statuses passed the serialized 12-row rehearsal; missing, duplicate, truncated, rehashed invalid witness and altered status/time/count rows were rejected. Its full report was independently reconstructed in an empty directory. Rehearsal rows repeat real small-fixture results, not twelve separate full-size searches.

The unhinted N8 and N20 pilots passed with native times 0.014 and 32.099 seconds and whole-worker times 0.328 and 35.951 seconds, respectively. Their caps were 600 and 660 seconds. All twelve main source/key/ciphertext packets regenerated identically and their reconstructed CNF hashes matched; all nine SAT keys passed independent physical replay. The audit and sealed report were reconstructed in empty destinations, the complete report byte-for-byte by a separately written frozen reducer. No long timed search was repeated. The generating keys were constructed and checked on the evaluator side before the searches and stored separately from solver packets; their stored values were reopened after the output seal. This is dataflow separation, not technical isolation.

The physical law uses Python `random.Random(seed)` without salt, the original draw order, A6, readers 2a, a supplied +1 shuffle, a common unknown reset deck, identity or either oriented three-cycle with universal ejection, and three reset bodies of lengths 40/48/56 with common prefixes 16/16/8. Preparation comparisons cover deduplicated action lists, source tree and resets. The copied CNF and CaDiCaL195 are shared with step 330; no hints, branching, clause, source or resource tuning was introduced.

| Seed | N | Status | Native search seconds | Whole worker seconds | Variables / clauses |
| --- | ---: | --- | ---: | ---: | --- |
| 373100000 | 16 | SAT | 0.245 | 2.103 | 60,604 / 555,738 |
| 373100100 | 20 | SAT | 242.259 | 246.059 | 101,213 / 1,121,209 |
| 373100200 | 24 | UNKNOWN_SEARCH | 600.008 | 610.061 | 146,908 / 1,903,098 |
| 373100001 | 16 | SAT | 30.990 | 34.639 | 66,122 / 609,316 |
| 373100101 | 20 | SAT | 53.446 | 59.989 | 98,600 / 1,090,590 |
| 373100201 | 24 | UNKNOWN_SEARCH | 600.005 | 610.514 | 144,370 / 1,868,268 |
| 373100002 | 16 | SAT | 0.539 | 3.030 | 65,161 / 599,985 |
| 373100102 | 20 | UNKNOWN_SEARCH | 600.003 | 604.867 | 96,884 / 1,070,482 |
| 373100202 | 24 | SAT | 394.523 | 402.452 | 147,378 / 1,909,548 |
| 373100003 | 16 | SAT | 0.053 | 2.312 | 66,680 / 614,734 |
| 373100103 | 20 | SAT | 33.327 | 37.244 | 105,152 / 1,167,366 |
| 373100203 | 24 | SAT | 103.824 | 110.527 | 143,665 / 1,858,593 |

The three UNKNOWN search times above are censored at the native limit; extraction and solver statistics are unavailable. Case times include ordinary shared-machine scheduling; they are not estimates of a runtime law. Forecast and clock receipts record 7,920 seconds for all whole-worker caps, 186.947 seconds for twice measured overhead, and a 1,200-second delivery reserve; the forecast fit at 250.568 seconds elapsed. Start 2026-10-29 23:41:05 UTC; freeze 23:45:15; seal 2026-10-30 00:32:03; reconstruction finished 00:33:11 UTC. The preflight was restarted before pilots to add projected enumeration and independent rehearsal; no pilot or main case was retried.

This synthetic known-text capability study supplies no owner-gate credit, Eye authorization, family exclusion, uniqueness or information-ceiling claim. No Eye input was read, hashed or fitted, and no readable Eye text appeared.
