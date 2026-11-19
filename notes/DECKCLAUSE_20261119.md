# DECKCLAUSE · Step 1483

**The compact clause engine did not cross the 31-card wall in the two-case pilot.** En1 and fi0 used the full search budget and returned zero legal nine-message certificates. Both formulas loaded well below 4 GiB. The pilot stop rule withheld the rest of the practice panel, its shuffle null, the fresh gate and the larger-deck search. [Stage 1 receipt](../results/deckclause_1483_20261119/STAGE1.json)

| Law | Readers | Cards | Plaintext supplied | Result | Budget |
| --- | --- | ---: | --- | --- | --- |
| L1249 | Supplied floor(31x/27) | 31 | 7/16, 449/1,027 | 0/2 pilot certificates. C1 abstained on both. | 1,200 awake s and 400 texts per case, two workers, 4 GiB each |

## 31-card comparison

Counts in the engine columns are distinct certificates / best correct characters / C1 correct characters, out of 1,027. A dash means no text to score.

| Plant | Compact clause | First clause certificate | Clause peak RSS | 1457 F1 | 1457 F2 |
| --- | --- | --- | ---: | --- | --- |
| en0 | Unrun | — | — | 600 / 938 / — | 0 / — / — |
| en1 | 0 / — / — | None by cap | 0.702 GiB | 0 / — / — | 0 / — / — |
| fi0 | 0 / — / — | None by cap | 0.716 GiB | 0 / — / — | 0 / — / — |
| fi1 | Unrun | — | — | 0 / — / — | 0 / — / — |

En1 loaded at 0.241 GiB and reached 1,230,183 conflicts at 1,031.2 per search second without a SAT model. Its 1457 branch stalled at depth 3 in both frontier runs. Fi0 loaded at 0.214 GiB and reached 1,174,803 conflicts at 983.7 per search second. Its first SAT model arrived at 135.28 s. All three models failed full replay as the formula added suffix constraints. The 1457 frontiers had evicted fi0's planted branch at depth 34. F1's en0 was the only earlier 31-card case with any certificate, first seen at 984.20 s. Both searches were reaped at 1,199.19 s using the pinned runner's 0.8 s shutdown margin. The finite result leaves the cipher family unresolved. [Paired inputs and frontier receipts](../results/deckclause_1483_20261119/STAGE1_PILOT_INPUTS.json)

## Correctness and scope

The opened 1466 en0 replay with its supplied floor-02-rev readers recovered readable English at **1,027/1,027** under C1. All 400 certificates independently re-encrypted all nine messages. The first certificate arrived at 174.75 s and peak RSS was 0.813 GiB. The pinned and generalized ordered clause streams had identical SHA-256 hashes before search and with the suffix fully materialized. Initial counts were 170,538 variables and 1,234,140 clauses. Final replay counts were 286,304 variables and 2,176,568 clauses. Both match commit `2c8154cd2`'s published replay counts. [Hash and replay receipt](../results/deckclause_1483_20261119/STAGE0.json)

All 24 seven- and nine-card toys matched exhaustive key and text sets, totaling 6,044 keys and 32 distinct texts summed across cases. Supplied-key tests at 31 and 33 cards each replayed nine messages and rejected a legal replacement move row. The largest unknown-key search was 31 cards. The largest supplied-key control was 33 cards.

The run began at 20:59:01 UTC with 52.64 GiB free. The pilot decision took 1,692.5 awake seconds. The filename-only search for source manifests traversed more of `results/` than the exact-path rule allows. The run used only opened synthetic packets and accessed no Eye input. [Clock and bulk hashes](../results/deckclause_1483_20261119/BULK_MANIFEST.json)
