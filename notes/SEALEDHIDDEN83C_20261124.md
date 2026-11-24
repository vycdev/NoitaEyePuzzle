# Sealed 83-card hidden-letter panel, session 2

The panel passed. 3/4 practice texts qualified and 2/2 shuffles stayed silent.

The session started at 2026-11-24T10:36:07+00:00 with 146.9 GiB free. All six packet pairs, the freeze and the stored selections matched their pushed hashes. The four answers were locked at precheck. The 64 MiB probe was killed, the 256 MiB probe completed, and FI0 reproduced all nine messages exactly. [Precheck](../results/sealedhidden83_1723_20261124/S2_STAGE0.json)

| Session 2 case | Decision | CPU s | Overrun s | Peak footprint GiB | Decision commit |
| --- | --- | ---: | ---: | ---: | --- |
| EN-SHUFFLE | TIME_CAP | 1501.861954 | 1.861954 | 4.500 | `08ca14260` |
| EN1 | CERTIFIED | 384.285906 | 0.000000 | 0.574 | `9a8ae8b98` |
| FI1 | CERTIFIED | 15.774000 | 0.000000 | 0.618 | `7fb5f3933` |

The frozen order was exact repair, one v2 pass, exact repair again, then ranked search. As in session 1, a legal replay ended the case early. Peak footprint is the largest sampled kernel lifetime value for an owned worker. The fatal spawn limits were 5 GiB and 4.5 GiB for ranked search. [Reading receipts](../results/sealedhidden83_1723_20261124/S2_READOUT.json)

EN-SHUFFLE showed a sampled lifetime peak 6,984 bytes above its configured threshold. Its separately measured resident-memory peak was 7.77 GiB.

EN0 no reading, EN1 1,026/1,027, FI0 1,027/1,027, FI1 1,025/1,027. EN-SHUFFLE TIME_CAP, FI-SHUFFLE TIME_CAP. Every returned plant key replayed all nine messages, and any residual letters were certified by the same exact ciphertext replay. [Grade and six decision seals](../results/sealedhidden83_1723_20261124/S2_GRADES.json)

Each miss was compared with the planted key after grading. The component replays below keep the other part of the selected key fixed. Counts cover nonfixed rows used anywhere before a message's final emission.

| Miss | Wrong rows | Wrong reset names | Planted rows absent | 960-letter hits with planted rows / names / names plus stored planted rows |
| --- | ---: | ---: | ---: | --- |
| EN0 | 23/23 | 37/83 | 18/23 | 574 / 259 / 307 |

EN0 reached 318/960 at best. Across all 16 starts, the lowest error counts were 23 move rows and 35 reset names. 0/16 starts recovered both components exactly. The selected reset relabeling moved 15/27 reader seats and disagreed with 24/24 conjugated move rows.
Reranking raised the match to 373/960, with 19/23 wrong move rows and 16/23 planted rows still absent.
[Miss diagnostics and reranked proposals](../results/sealedhidden83_1723_20261124/S2_STAGE2.json)

EN0 starts, in supplied hits / wrong used rows / wrong reset names order.

0=284/23/37, 1=299/23/39, 2=299/23/39, 3=299/23/39, 4=299/23/39, 5=303/23/38, 6=308/23/38, 7=308/23/38, 8=307/23/36, 9=314/23/39, 10=310/23/37, 11=305/23/37, 12=307/23/41, 13=318/23/37, 14=314/23/35, 15=300/23/36. [All EN0 start records](../results/sealedhidden83_1723_20261124/S2_EN0_STARTS.json)

EN-shuffle was made from EN0 and changed 55 hidden ciphertext cells. Both cases gave the proposer the same 960 supplied positions and root domains. 15/16 paired proposals matched apart from runtime. Start 13 and 318/960 therefore match as expected. Each decision pointed to its own full packet. [Audit](../results/sealedhidden83_1723_20261124/S2_STAGE3.json)

Start 0 differed after 141/143 EN0/EN-shuffle iterations under the archived 120-second wall cap. Both proposals scored the same supplied hits.

Kept 153.2 MiB. The six decisions, selected and reranked proposals, all EN0 starts and summaries, packets, answers, replay keys, phase evidence and pinned assets are available for replay and follow-up. The test used synthetic data only. [Closeout](../results/sealedhidden83_1723_20261124/S2_CLOSEOUT.json)

NEXT: Use the retained EN0 proposals to test an initialization that can recover the reset names and move rows together.
