# Step 1862 · SITEPROP

The pinned reader reproduced readable English and Finnish practice text when it received every letter and the true reading sites. Its score ranked 16 of 20 true sites first in isolation, but changing sites one at a time produced no verified keys, so the sites-withheld line rests.

| Row | Tier | Hypothesis and test | Result |
| --- | ---: | --- | --- |
| 1862-PINS | 1 | Verify the frozen reader, opened packets and archived site guesses. Replay the known key across nine messages. | PASS. 119 code pins and 18 native assets matched. The known key replayed all nine messages forward and backward. |
| 1862-ORACLE | 1 | The 1791 move proposer and exact reader can recover both opened 1853 keys with true sites and 1,027 letters supplied. | PASS. 2/2 exact keys. English took 1,451.52 proposal and 21.67 reader CPU s. Finnish took 1,411.18 and 21.72. |
| 1862-SCORE | 1 | Score alternative sites with the proposer's repeated-glyph path fit while holding the other 26 sites. | PASS. True site first for 16/20. Shuffle maximum margin 0.082, below the practice median 0.248. All 573 site scores retained. |
| 1862-REPAIR | 1 | Use the score to repair both archived layouts without planted sites and verify all nine messages. | UNCLEAR / POWER STOP. 0/2 keys and 20/20 exact reads capped. English wrong used sites went 6 → 5 → 8, Finnish 1 → 1 → 4. Fresh pilot gated. |

| Date UTC | Step | Solver and version | Known letters and result | Budget |
| --- | ---: | --- | --- | --- |
| 2026-11-26 | 1862 | `sp1862-v1` with `wr1784@5abe84da8`, 83-card W4 | 1,027 supplied. 2/2 exact with sites supplied, 0/2 after site repair. | 3,000 CPU s per supplied-site deck, 3,600 per repair deck, 120 per repair read. |

[Report](../SITEPROP_20261126.md) · [Tracked row](../../results/siteprop_1862_20261126/TRACKED_ROW.json)
