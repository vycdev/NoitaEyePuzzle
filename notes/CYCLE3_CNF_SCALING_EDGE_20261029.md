# Cycle3 CNF scaling edge, October 29, 2026

Verdict: **MEASURED_EDGE**. Synthetic known-text only; native search cap **600 seconds**, whole worker cap **660 seconds**. No readable Eye text appeared; no Eye input was used.

| N / A | SAT | search UNKNOWN | build/load limit | error / UNSAT | exact 95% conditional interval | successful-case median native s |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 16 / 6 | 4/4 | 0 | 0 | 0 / 0 | [0.3976, 1.0000] | 0.410 |
| 20 / 6 | 4/4 | 0 | 0 | 0 / 0 | [0.3976, 1.0000] | 124.270 |
| 24 / 6 | 2/4 | 2 | 0 | 0 / 0 | [0.0676, 0.9324] | 220.965 |

The exact Clopper–Pearson intervals are conditional reference intervals for four seeds from this synthetic law, not precise success rates. Medians include successful cases only. Censored times are not completed solve times. No N83 runtime law, family exclusion, uniqueness claim or recovery-gate credit follows.

Per-case statuses, construction, load, search, extraction, physical verification, total worker times, counts and available statistics are in [AUDIT.json](../results/cycle3_cnf_scaling_edge_20261029/AUDIT.json). A null field or absent field means unavailable, not zero. Worker watchdog durations include scheduling and termination overhead.

Preparation, controls, pilots, immutable code hashes, case order and forecast are in [PREPARATION.json](../results/cycle3_cnf_scaling_edge_20261029/PREPARATION.json), [PILOT.json](../results/cycle3_cnf_scaling_edge_20261029/PILOT.json), and [PROTOCOL.json](../results/cycle3_cnf_scaling_edge_20261029/PROTOCOL.json). Closed outputs and report were sealed before generating keys were opened; this is dataflow separation, not technical blinding. Post-seal independent physical and seed replay, and clean rebuild are in [REBUILD.json](../results/cycle3_cnf_scaling_edge_20261029/REBUILD.json).

The unchanged 291 encoder uses the 274 action enumeration and clauses, CaDiCaL195, supplied readers 2a, +1 shuffle, reset deck, identity/oriented three-cycles, universal ejection and 40/48/56 source lengths. Another legal witness is valid without establishing uniqueness. No solver/source tuning or historical case substitution was used. [Reproduction and manifest](../results/cycle3_cnf_scaling_edge_20261029/REPRODUCE.md) describe ignored generated artifacts.

## Post-seal case details and audit

The following details and supplemental independent generator were added after sealing; the exact sealed report is retained in `generated/clean_rebuild/report.md`, and its hash is in OUTPUT_SEAL.json. The frozen report renderer was rerun in the clean directory; the separate comparator independently reconstructed the cell counts and intervals and checked their report lines, rather than independently typesetting every prose paragraph. A separately written post-seal [report renderer](../results/cycle3_cnf_scaling_edge_20261029/independent_report.py) reconstructed the entire sealed report byte-for-byte from the closed rows and fixed prose ([receipt](../results/cycle3_cnf_scaling_edge_20261029/INDEPENDENT_REPORT.json)); this additional renderer was not part of the frozen preflight. The post-seal [independent generator](../results/cycle3_cnf_scaling_edge_20261029/independent_replay.py) regenerated all twelve packets and keys, and the separate scatter validator checked all twelve generating keys and all ten SAT witnesses ([receipt](../results/cycle3_cnf_scaling_edge_20261029/INDEPENDENT_REPLAY.json)).

| Seed | N | Status | build / load / search / extraction / verify / whole process seconds | variables / clauses | conflicts |
| --- | ---: | --- | --- | --- | ---: |
| 330100000 | 16 | SAT | 1.396 / 0.780 / 0.178 / 0.016 / 0.002 / 2.491 | 65,688 / 605,102 | 770 |
| 330100100 | 20 | SAT | 2.670 / 1.229 / 55.934 / 0.024 / 0.003 / 60.023 | 103,241 / 1,144,973 | 84743 |
| 330100200 | 24 | SAT | 4.359 / 1.877 / 50.360 / 0.032 / 0.003 / 56.883 | 139,952 / 1,807,638 | 48033 |
| 330100001 | 16 | SAT | 1.194 / 0.697 / 0.521 / 0.012 / 0.002 / 2.544 | 65,595 / 604,199 | 1311 |
| 330100101 | 20 | SAT | 2.305 / 1.170 / 197.060 / 0.022 / 0.003 / 200.722 | 99,692 / 1,103,386 | 206702 |
| 330100201 | 24 | UNKNOWN_SEARCH | 3.997 / 1.929 / 600.003 / unavailable / 0.003 / 605.972 | 152,031 / 1,973,403 | unavailable |
| 330100002 | 16 | SAT | 1.236 / 0.651 / 0.299 / 0.013 / 0.002 / 2.309 | 63,394 / 582,828 | 778 |
| 330100102 | 20 | SAT | 2.277 / 1.182 / 69.112 / 0.025 / 0.003 / 72.753 | 99,575 / 1,102,015 | 77638 |
| 330100202 | 24 | UNKNOWN_SEARCH | 4.670 / 2.051 / 600.005 / unavailable / 0.001 / 606.773 | 151,138 / 1,961,148 | unavailable |
| 330100003 | 16 | SAT | 1.969 / 0.920 / 0.896 / 0.018 / 0.007 / 3.992 | 64,882 / 597,276 | 1414 |
| 330100103 | 20 | SAT | 3.459 / 1.949 / 179.428 / 0.031 / 0.003 / 185.098 | 102,422 / 1,135,376 | 150406 |
| 330100203 | 24 | SAT | 6.506 / 2.915 / 391.570 / 0.031 / 0.003 / 401.329 | 136,897 / 1,765,713 | 159947 |

The two N24 UNKNOWN cases reached the native watchdog; extraction and conflict statistics are unavailable. The 660-second whole-process cap did not truncate search in any case. Per-case process time includes worker launch, cleanup and watchdog overhead; physical verification is measured separately.

The N4 barrier reproduced 600 legal keys and 108 nonempty / 148 empty fibers. Supplied-key SAT and contradictory-reset UNSAT controls passed at N16 and N24; UNSAT is native and uncertified, with the duplicate-reset first-output contradiction independently evident. The N8 and N20 unknown-key pilots both produced physically valid witnesses in 0.009 and 13.129 native seconds respectively. The complete rehearsal included real SAT, search timeout, build/load timeout, early exit and UNSAT statuses; missing, duplicated, truncated, invalid-rehashed, altered-status, altered-time and altered-count rows were rejected. The 12-case rehearsal uses serialized copies of real small-fixture worker results and production-shaped rows, not twelve distinct full-size searches.

Measured preparation took 25.324 seconds, and the disjoint twelve-seed physical regeneration measurement took 1.694 seconds. The frozen forecast reserved 7,920 seconds for case caps, twice measured preparation plus validation (54.036 seconds), and 1,200 seconds for delivery. Start was 21:54:58 UTC; the final preflight restarted after a development interruption, freeze occurred at 21:57:45, seal at 22:34:27, and the first rebuild completed at 22:34:31 UTC.
