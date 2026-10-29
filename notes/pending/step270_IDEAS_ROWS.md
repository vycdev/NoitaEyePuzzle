# Step270 lane5 handoff

The bounded ciphertext-only TC sampler reproduced both exact N7 oracles, passed all three controls on 8/8 packets, and reached 98% on 7/8 development packets. The fresh rung passed with 4/4 plants and 0/4 accepted nulls; larger-N results are descriptive, with no readable text or owner-gate credit.

| Tier | Hypothesis / expected observation | Test | Result | Numerical receipt |
|---|---|---|---|---|
| 1 | A bounded factorized-prior search can reach the exact reduced N7 ciphertext posterior without full tuple enumeration. |2 exact oracle replays,3 required controls,8 development packets at468 characters. |PASS; 7/8 at98%. |Oracle2/2; supplied/corruption/yield8/8 each; search/info misses0/1; 483.278s. |
| 1 | Frozen N7 recovery rejects opening/no-double matched random nulls. |4 fresh plants+4 nulls; exact posterior/census after output seal. |PASS: plants4/4, nulls accepted0/4. |Nulls4/4 certified no TC key; search/info misses0/0; 482.629s. |
| 1 | The identical search remains productive at N9/11. |2 fresh plants each, 476/548 characters, same caps. |UNCLEAR for information; descriptive scaling. |N9 >=98%: 1/2 (100%/96.2185%); N11: 0/2 outputs (one 180s scoring cap, one no complete witness); 3 search-labelled misses, 0 information-labelled; no exact oracle. |

Report: [CIPHERTEXT_ONLY_RUNG_N7_20261029.md](../CIPHERTEXT_ONLY_RUNG_N7_20261029.md).

NEXT: Aggregate N9/N11 plaintext classes and prior counts inside the native search before representative-key verification and exact source scoring, then repeat the scaling probe.
