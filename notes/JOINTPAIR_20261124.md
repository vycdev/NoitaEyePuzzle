# JOINTPAIR1746 · Global copy-window solver

**Readable synthetic English appeared on both archived 57-card misses.** EN0 recovered 1,023 of 1,027 letters and EN1 recovered 1,025. Each legal key reproduced all nine messages exactly, certifying all six differences. The matched shuffle had no compatible branch among the 940 allowed copy repairs. [Pilot](../results/jointpair_1746_20261124/STAGE2.json)

The fresh 57-card known-key control checked 1,027 letters and all 18 constant glyph relabellings against independently composed prefixes. On 11, 13 and 17 cards, the global solver found exactly the same 1, 2 and 1 legal keys as full enumeration of 55,964 candidates. The interruption test killed the worker after roughly two minutes, then resumed from 36,885 saved keys and reached 37,089 with no repeated certificate. [Round trip](../results/jointpair_1746_20261124/STAGE0.json) · [Exactness](../results/jointpair_1746_20261124/EXACTNESS.json) · [Resume](../results/jointpair_1746_20261124/RESUME.json)

## Archived 800-letter pilot

| Case | Result | Recovered rows outside v6 | Rows forced by copies with other key parts fixed | Search / total CPU s | Decisions / closed flag assignments |
| --- | --- | --- | --- | ---: | ---: |
| EN0 | 1,023/1,027, 9/9 exactly | 16, 23 | 23 | 1,644.95 / 1,731.26 | 6,286,757 / 1,655 |
| EN1 | 1,025/1,027, 9/9 exactly | 16, 25 | None certified | 1,393.43 / 1,508.58 | 6,059,266 / 3,460 |
| EN shuffle | Keyless under the 940-branch source rule | — | — | 0.055 / 0.055 | 0 / all |

Neither full model fixed an entire unsupplied row by root propagation, with or without copy links. The separate row tests held the recovered reset and other 26 rows fixed. EN0 row 23 admitted an alternative with the links removed. EN0 row 16 admitted alternatives with the links, EN1 row 25 was unique with either formula, and both EN1 row 16 tests capped. This distinguishes recovery of a legal outside-menu row from proving that the windows force the planted row. The two English texts were graded against source reconstructions that resolved all 1,027 positions from the supplied letters and pinned public prose. The archived evaluator locks were left in place. [Row tests](../results/jointpair_1746_20261124/CONDITIONAL_FORCING.json) · [Grades](../results/jointpair_1746_20261124/PILOT_GRADES.json)

The v3/v6 exact engine already posts every read and transport globally. It has no S3 copy clauses. Step 1548 tried global copy-start links on 29 cards and read 0/4 at 300 supplied letters. This run incorporates all 18 windows as clean runs around the two inferred edits, adds redundant relabelling anchors near the hidden letters, and permits every legal move row. The previous work and stopping points are itemized in the ledger audit. [Prior work](../results/jointpair_1746_20261124/PRIOR.md) · [Model and reproduction](../results/jointpair_1746_20261124/MODEL.md)

## Fresh opened comparison at 760 letters

| Case | Joint result / CPU s | Frozen v6 result / CPU s |
| --- | --- | --- |
| English | 1,027/1,027 / 1,310.49 | 1,027/1,027 / 1,425.59 |
| Finnish | 1,027/1,027 / 44.32 | 1,027/1,027 / 1,402.56 |
| English shuffle | Copy-model keyless proof / 0.054 | No key at cap / 190.76 |

All four plant outputs replayed nine messages. The v6 CPU column includes generating the proposal used to order the joint search. The joint column measures its subsequent search. The shuffle proof rules out the joint source hypothesis for this control and gives no verdict on the wider model without copies. [Opened comparison](../results/jointpair_1746_20261124/STAGE3A.json)

The solver and protocol reached origin in `2bb1143f9` before any sealed draw. Six packet commitments and four answer commitments reached origin in `679e799aa`. Four answers are closed locally, and the sealed solver has started zero cases. The `jointpair_1746` request uses two workers and a 47-hour job cap, with up to nine CPU hours and fourteen awake hours per case. Both shuffled controls receive the same allocations, and decisions are pushed in fixed order. [Protocol](../results/jointpair_1746_20261124/SEALED_PROTOCOL.json) · [Commitments](../results/jointpair_1746_20261124/SEALED_INPUTS.json) · [Request](../results/jointpair_1746_20261124/STAGE3B.json)

Started at 21:19:57 UTC on November 24. All scored runs used one worker. A tiny restart smoke test used two workers for under 0.3 CPU seconds, outside the one-worker limit. The initial filename inventory recursed through results, and subsequent content reads used named public receipts and synthetic inputs. Closeout removed about 159 MiB of control and intermediate files. About 17 MiB of solver data remain for the blind job and for replaying the pilot and opened cases during grading, plus four closed local answers. [Closeout](../results/jointpair_1746_20261124/CLOSEOUT.json)

NEXT: Collect and independently grade the sealed 760-letter panel after all six decisions are pushed.
