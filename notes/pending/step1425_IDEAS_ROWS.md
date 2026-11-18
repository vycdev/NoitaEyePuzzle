<!-- BEGIN_JOINT43_1425 -->
## Step 1425 · JOINT43

Repeated-card paths reduced median 43-card move domains by 1.38% for English and 0.73% for Finnish, short of the frozen 20× entry bar for the decode pilot. The 29-card control returned the same readable Finnish text as before, and both fresh 43-card count runs also fell short of a twentyfold reduction.

| Tier 1 ID | Hypothesis and test | Result |
|---|---|---|
| 1425-PATHS | Test whether the same legal row can support every occurrence of its move letter along each repeated-card path. | NOTHING under the frozen 20× rule. EN 288,533 → 284,557, FI 316,115.5 → 313,816.5. Planted rows held. |
| 1425-CONTROL | Exhaustively check removed seven-card rows and replay the 29-card control with the filter enabled. | All 61 removals had no legal completion. The 29-card median was 370 → 368. R2 returned 1,027/1,027 with all nine ciphertexts replayed. |
| 1425-FRESH | Repeat the root count check on new English and Finnish sources and generated keys. | EN 20,538 → 19,813, FI 318,115.5 → 291,760.5. |

| Deck | Model | Card names | Known fraction | Tracked gate result |
|---|---|---|---|---|
| 29 | L1249 | Unknown | 3/8 (385/1,027) | gate38_1411 running at closeout. Grade and fg1412 submission pending. |

[Report](../JOINT43_20261118.md) · [Receipts](../../results/joint43_1425_20261118/)
<!-- END_JOINT43_1425 -->
