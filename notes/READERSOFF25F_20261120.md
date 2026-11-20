# READERSOFF25F · Step 1512 · November 20, 2026

**FAIL. Readable synthetic text appeared in both Finnish cases. Two of four plants passed the frozen gate, which required three.** The refuter kept all four true layouts. C1 made zero wrong-layout picks, and the matched shuffle was silent.

| Date | Step | Solver | Version | Known letters | Budget per engine and survivor |
| --- | ---: | --- | --- | --- | --- |
| 2026-11-20 | 1512 | 1458 refuter + 1493 lazy and guarded E+P union, C1 | L1249, readers from F withheld, 29 | 410/1,027 | 1,200 awake s, 400 texts, two workers, 4 GiB RSS watchdog, 6 GiB free disk floor |

Each pool column gives its best correct-letter count out of 1,027, followed by the number of eligible certified texts across the retained layouts. A dash indicates an empty pool.

| Plant | True layout | Refuter survivors | Lazy best / texts | E+P best / texts | C1 pick / correct letters | Outcome |
| --- | --- | --- | ---: | ---: | --- | --- |
| EN0 | floor-02-rev | floor-02-rev, floor-03-rev | — / 0 | 933 / 9 | Abstained | Search miss |
| EN1 | stride-15 | stride-15 | 1,000 / 213 | — / 0 | Abstained | Search miss |
| FI0 | floor-03-rev | floor-03-rev | 1,027 / 400 | 1,027 / 400 | R2 on floor-03-rev / 1,026 | Pass |
| FI1 | stride-01 | stride-01 | 1,022 / 400 | 1,027 / 400 | R2 on stride-01 / 1,022 | Pass |

Each selected text re-encrypted all nine messages exactly under a legal key. The replay certified FI0's one residual difference and FI1's five. FI0 had 727 distinct candidates above the readability floor, and FI1 had 614 of 799. Neither English pool reached the 1,007-letter threshold. The shuffle retained `floor-02-rev` and `floor-03-rev`. All four jobs reached evaluable endpoints with zero certified texts, and C1 abstained. [Frozen grade](../results/readersoff25b_1506_20261120/FRESH_GRADE.json) · [Census](../results/readersoff25b_1506_20261120/FRESH_CENSUS.json)

The run started at 10:35:05 UTC with 27.43 GiB free. Stage 0 passed after 73.0 awake seconds, with 115 verified hash pins, two archived executables and four scoring tables. The frozen command `~/eyeloop/venv/bin/python -B scripts/ro25b_run.py resume-fresh` finished grading at 12:39:21 UTC, after 124.3 awake minutes. The handoff clock enforced the three-hour deadline. The frozen runner's elapsed fields are 3,600 seconds higher because its display assumes a four-hour cap. The corrected timings are in the step 1512 checkpoints. [Stage 0](../results/readersoff25b_1506_20261120/FRESH_1512_STAGE0.json) · [Stage 1](../results/readersoff25b_1506_20261120/FRESH_1512_STAGE1.json)

All 58 fresh children were reaped. Peak child RSS was 3.19 GiB, and every launch had at least 26.59 GiB free. The output seal `522b3cbc2` was pushed before grading. The frozen grader reproduced the sealed packet and all four answer digests from the handoff `d780998d8`. No fresh I/O fix was needed. The run used synthetic inputs only. [Output seal](../results/readersoff25b_1506_20261120/FRESH_OUTPUTS.json) · [Grade start](../results/readersoff25b_1506_20261120/FRESH_GRADE_START.json)

NEXT: Test whether a fixed-budget local repair of replay-valid pool candidates reaches 98% on fresh English plants with 410 known letters, requiring exact nine-message re-encryption.
