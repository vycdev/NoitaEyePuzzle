# READERSOFF25B · Step 1506 · November 20, 2026

**Readable synthetic text appeared in all four development pools. C1 passed on three plants, and the fresh packets are sealed for handoff.**

| Date | Step | Solver | Version | Known letters | Budget per engine and survivor |
| --- | ---: | --- | --- | --- | ---: |
| 2026-11-20 | 1506 | 1458 refuter + guarded 1493 union, C1 | L1249, readers from F withheld, 29 | 410/1,027 (2/5) | 1,200 awake s, 400 texts |

The guard returned UNSAT on toy 07’s empty emission. All 12 toys matched brute force over 461 legal layout-and-key pairs. 21 nonempty roots had identical ordered clause hashes. The supplied key passed and the prefix-preserving wrong move row was UNSAT in both engines. 182 archived census files matched their recorded hashes. [STAGE0](../results/readersoff25b_1506_20261120/STAGE0.json) · [CLAUSE_STREAMS](../results/readersoff25b_1506_20261120/CLAUSE_STREAMS.json)

The first toy launch used an empty local asset path. The retry reused the already verified tables and retained the clause comparison receipt. [STAGE0_RETRY](../results/readersoff25b_1506_20261120/STAGE0_RETRY.json)

The floor-reader grader initially tried to parse a withheld-layout JSON packet as numeric text. The committed loader correction preserved explicit layouts, the scoring code and the two completed shuffle snapshots. [IO_ADAPTER](../results/readersoff25b_1506_20261120/IO_ADAPTER.json)

### Development

| Case | Layouts retained | Lazy certs / best / stop | E+P certs / best / stop | C1 / correct |
| --- | --- | --- | --- | --- |
| EN0 | floor-02-rev | 0 / — / CAPPED | 1 / 1027 / EXHAUSTED | R2 (eager) / 1027 |
| EN1 | floor-01 | 87 / 1027 / CAPPED | 279 / 1027 / CAPPED | R2 (eager) / 1009 |
| FI0 | stride-15 | 400 / 1007 / TEXT_LIMIT | 400 / 1009 / TEXT_LIMIT | Abstain / — |
| FI1 | floor-03-rev | 13 / 996 / CAPPED | 57 / 1027 / CAPPED | guarded R0 (eager) / 1027 |
| Shuffle | floor-02-rev | 0 / — / CAPPED | 0 / — / UNSAT | Abstain / — |

3/4 passed, with 18 residual differences certified by legal exact nine-message replay. C1 selected zero wrong layouts. The shuffle was silent. FI0 missed because the pool contained a qualifying text and C1 did not select it. [DEV_GRADE](../results/readersoff25b_1506_20261120/DEV_GRADE.json)

Fresh preparation began with 130.2 measured minutes left. The four packets and matched shuffle were committed for the one-command handoff. Fresh survivor counts and recovery grades await that run. [Input seal](../results/readersoff25b_1506_20261120/FRESH_INPUT_SEAL.json) · [Handoff](../results/readersoff25b_1506_20261120/FRESH_HANDOFF.md)

The public-source audit verified two unused Project Gutenberg works and two unused Finnish works from Kielipankki’s public-domain collection. The first audit hit its nine-minute limit. The retry used a longer audit-only timeout and completed before packet generation. [Source audit](../results/readersoff25b_1506_20261120/FRESH_SOURCES.json) · [Audit retry](../results/readersoff25b_1506_20261120/FRESH_SOURCE_RETRY.json) · [Kielipankki collection](https://www.kielipankki.fi/corpora/nlfcl/)

The run started at 2026-11-20T08:12:19Z with 32.27 GiB free. At 137.1 measured minutes, 190 children were reaped and peak RSS was 3.23 GiB. The run used synthetic data only. [CLOSEOUT](../results/readersoff25b_1506_20261120/CLOSEOUT.json)

Published commits were freeze `45bf9b528`, io adapter `2fd09618a`, dev outputs `05cb4962d`, fresh input seal `d780998d8`.

NEXT: Run the frozen census and union on the sealed step 1506 fresh packets.
