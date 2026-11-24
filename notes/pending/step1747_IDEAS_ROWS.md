# Step 1747 · DEFERROW43

The deferred-row solver recovered a readable archived Finnish passage at 1,011 of 1,027 letters and proved that its key reproduced all nine ciphertexts. The pilot stopped because no eligible English passage read, and the three surviving missing rows each had thousands of candidates.

| Step / Tier | Hypothesis and test | Result |
| --- | --- | --- |
| 1747 / Tier 1 | A shared reset and bidirectional read constraints can narrow unresolved L1249 rows without choosing a whole row. Compare 60 random tiny decks to literal enumeration, then open 2, 4 and 6 planted rows on a fresh 43-card deck. | PASS for exactness. 60/60 exact projections over 367,630 keys and 55/60 root-only matches. Every fresh opened row ended at one candidate with zero planted eliminations. |
| 1747 / Tier 1 | Open 2–6 rows chosen from incumbent conflicts, rarity and blocked routes. Require six of 11 previously missing rows in sets of at most 64, one eligible English read and a keyless prefix-matched shuffle with no additional separation. | NOTHING for the frozen gate. Three of 11 survived in sets of 3,991, 13,296 and 13,536. Zero of three met 64 and zero of three eligible English runs read. The diagnostic Finnish run read 1,011/1,027 in 11.58 CPU s with 16 certified residuals. The shuffle was already infeasible on the prefix at all five rungs. |

| Deck | Rule | Supplied | Result | Budget |
| ---: | --- | ---: | --- | --- |
| 43 | L1249 / DEFERROW | 600 | Pilot failed, fresh M43/M43D and sealed freeze withheld. | 210 native CPU s per rung, k=2–6, one worker with 5 GiB pre-exec limit. |

[Report](../DEFERROW43_20261124.md) · [Receipts](../../results/deferrow43_1747_20261124/)
