# EAGERSUFFIX30 · Step 1487

**Joint eager constraints gave fi0 its first legal 30-card text. Adding prefix card paths recovered readable English on en1 and passed the sealed 30-card gate.** Plain E produced one 866/1,027 text on fi0 and left en1 without a model.

## Encoding and checks

E materializes routing and deck transport through all 1,027 reads, including 578 hidden reads, in one formula with a common key for the nine messages. The puzzle is L1249 with 30 cards, supplied `floor(30*x/27)` readers and 449 supplied characters. The count-only build gave 3.84–4.21 million clauses and 497,000–538,000 variables. The estimated maximum load was 0.83 GiB and the conservative search estimate was 2.37 GiB. E loaded at 0.55–0.66 GiB on the two pilot cases. [Size receipt](../results/eagersuffix30_1487_20261120/SIZE.json)

All 12 seven- and nine-card toys matched brute force, totaling 3,366 keys and 16 distinct texts summed across cases. E accepted both supplied planted keys and all 746 archived en0/fi1 certificates. A legal replacement move row still reproduced all 449 opening reads and became UNSAT with the suffix encoded. Independent exact re-encryption rejected zero E models. The Finnish archive check resumed from its saved count after its first timed child was reaped. [Correctness receipt](../results/eagersuffix30_1487_20261120/STAGE0.json)

## Pilot

First model and first certificate times include startup. Peak memory is RSS. Best and C1 counts are out of 1,027. The 1484 comparator had 1,200 seconds per case, and each new pilot had 600.

| Case and arm | First model / certificate | Models rejected / certificates | Best / C1 | Conflicts | Peak GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| fi0 · 1484 lazy | 83.91 s / — | 5 / 0 | — / abstain | 685,012 | 0.91 |
| fi0 · E | 283.37 s / 283.44 s | 0 / 1 | 866 / abstain | 509,808 | 1.99 |
| en1 · 1484 lazy | — / — | 0 / 0 | — / abstain | 1,006,255 | 0.77 |
| en1 · E | — / — | 0 / 0 | — / abstain | 550,800 | 2.06 |
| en1 · E+P | 574.17 s / 574.26 s | 0 / 44 | 1,020 / 1,020 | 289,015 | 2.08 |

The 1482 prefix card paths added 141,846 clauses on en1 and passed the same 12 toys. One legal key certifies all seven en1 C1 deviations by re-encrypting all nine messages. The en1 certificate gain selected E+P for the panel. The final 1484 snapshot counts five fi0 rejections. The stall analysis located three. [E pilot](../results/eagersuffix30_1487_20261120/STAGE1.json) · [E+P pilot](../results/eagersuffix30_1487_20261120/OPTIONAL.json)

## 30-card development panel

**E+P passed 3 of 4 plants under C1, with an unsatisfiable shuffle control.** Each run had 1,200 seconds and a 400-text cap. The paired 1484 clause results used the same packets. Each result cell gives certificates / first certificate / best / C1.

| Case | 1484 lazy | E+P | Conflicts, lazy → E+P | Peak GiB, lazy → E+P |
| --- | --- | --- | ---: | ---: |
| en0 | 346 / 108.27 s / 1027 / 1027 | 341 / 169.31 s / 1027 / 1027 | 500,086 → 519,043 | 0.82 → 1.93 |
| en1 | 0 / — / — / abstain | 400 / 590.39 s / 1023 / 1023 | 1,006,255 → 382,342 | 0.77 → 2.07 |
| fi0 | 0 / — / — / abstain | 0 / — / — / abstain | 685,012 → 750,844 | 0.91 → 1.98 |
| fi1 | 400 / 125.25 s / 1023 / 1019 | 400 / 82.57 s / 1021 / 1019 | 682,780 → 457,613 | 0.99 → 1.79 |
| Shuffle | 0 / — / — / abstain | 0 / — / — / abstain | 88,617 → 53,627 | 0.57 → 1.90 |

En0’s first certificate took 1.56× the archived time. All 1,141 panel certificates passed independent replay. The en1 and fi1 C1 residuals are certified equivalent. The fi0 pilot certificate came from plain E. [Development panel](../results/eagersuffix30_1487_20261120/STAGE2.json)

## Sealed gate

**Three of four fresh plants passed. C1 recovered en1, fi0 and fi1 exactly.** En0 reached 998/1,027 at best and C1 abstained. The shuffle control was unsatisfiable. All 1,137 certificates re-encrypted nine messages, with zero replay rejections. Peak RSS was 2.27 GiB. The protocol and inputs were separately committed before search, and the outputs were committed before grading. [Freeze](../results/eagersuffix30_1487_20261120/GATE_FREEZE.json) · [Input seal](../results/eagersuffix30_1487_20261120/GATE_INPUTS.json) · [Output seal](../results/eagersuffix30_1487_20261120/GATE_OUTPUTS.json) · [Grade](../results/eagersuffix30_1487_20261120/STAGE3.json)

The gate used 36 disjoint, unedited prose passages. The development cohort used related messages. Both cohorts shared the cipher and crib framing. [English en0](https://www.gutenberg.org/ebooks/73040) · [English en1](https://www.gutenberg.org/cache/epub/18060/pg18060-images.html) · [Finnish fi0](https://www.gutenberg.org/ebooks/73871) · [Finnish fi1](https://www.gutenberg.org/ebooks/50946)

## 31 cards

E+P gave en1 61 certificates in 1,200 s. The first took 910.51 s, and best and C1 both reached 1,026/1,027. Replay certifies the one difference. Fi0 reached the same cap without a model. Conflicts and peak RSS were 669,463 / 2.25 GiB on en1 and 796,622 / 2.00 GiB on fi0. [31-card trials](../results/eagersuffix30_1487_20261120/DECK31.json)

The two-worker long job was requested after the code was pushed. Its 149 disjoint initial-deck branches cover four 31-card plants and a shuffle, with at most eight hours per case and a 44-hour request cap. The termination test resumed the interrupted branch and preserved the finished branch. [Plan](../results/eagersuffix30_1487_20261120/LONGJOB_PLAN.json) · [Restart test](../results/eagersuffix30_1487_20261120/LONGJOB_RESUME_TEST.json) · [Request](../results/eagersuffix30_1487_20261120/STAGE4.json)

The run began at 23:24:52 UTC on November 19 with 48.07 GiB free. All targets were synthetic. The initial checks inherited an older scratch setting. The timed pilots used the byte-identical 1484 replay helper with step-local scratch paths. [Closeout](../results/eagersuffix30_1487_20261120/CLOSEOUT.json) · [Replay helper check](../results/eagersuffix30_1487_20261120/REPLAY_HELPER.json)
