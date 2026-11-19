# Step 1439 — WIDEMASK43

| ID | Hypothesis | Expected observation | Test | Tier 1 result |
|---|---|---|---|---|
| 1439-EXACT | Widened masks preserve puzzle search. | Stock R2 and all legal toy keys agree. | 29-card replay, 24 finite controls, 43-card supplied key and root counts. | PASS |
| 1439-SCALE | The frozen fg1412 search transfers to 43 cards. | C1 returns 1,007/1,027 or better at 90% and the null abstains. | Frozen practice ladder. | NOTHING. 0/2 C1 passes at 90%, 0/2 at 75%, 0 distinct plant certificates. |

| Date / step | Model | Known | Tracked result | Budget |
|---|---|---|---|---|
| 2026-11-18 / 1439 | L1249, 43 cards, fg1412 widened, unknown card names | 90% (920/1,027), 75% (766/1,027) | 0/2 C1 passes at 90%, 0/2 at 75%, 0 distinct plant certificates | 1,800 s per plant, 900 s per null |

The widened solver passed the exactness checks and recovered 0 of 2 90%-known synthetic 43-card texts at the 98% threshold. The capped practice runs recorded 0 distinct plant certificates, and 2 of 2 shuffled-suffix controls were clean.

[Report](../WIDEMASK43_20261118.md) · [Receipts](../../results/widemask43_1439_20261118/)
