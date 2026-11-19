# Step 1450 · SELECT38

| ID | Hypothesis | Expected observation | Test | Tier 1 result |
| --- | --- | --- | --- | --- |
| 1450-POOL | The 3/8 search produced gate-grade text that R2 rejected. | At least two of three nonempty pools contain a legal witness with at least 1,007 correct characters. | Replay every retained witness and planted key across nine messages, then count exact matches against the planted text. | NOTHING · 1/3 selection misses. fi0 was exact and C1 returned it. en1 and fi1 peaked at 980 and 977 among retained witnesses. en0 had zero certificates. |
| 1450-CONTROL | The same pool audit reproduces the 7/16 and 3/8 practice returns. | All four 1412 R2 returns pass and both 1436 C1 returns agree with their published counts. | Replay the 1412 and lane-1 1436 retained pools and compare decisions. | CONTROL PASS · 1412 R2 4/4 exact at four cutoffs, 1436 C1 2/4 at 1,014 and 1,027, matched controls clean. |

The existing fallback recovered one Finnish practice text exactly, while the best retained candidates for two other plants fell below 98% and one plant produced none. Only one case cleared the threshold for selector repair, so the run stopped before testing a new selector or requesting a fresh gate.

[Report](../SELECT38_20261119.md) · [Receipts](../../results/select38_1450_20261119/)
