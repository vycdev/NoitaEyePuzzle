# Step 1775 · NOADJ1775

Random non-adjacent reader banks produced zero doubles on 77–91% of bounded-move draws and covered both Eye flatness and early empty domains in English and Finnish. The layout costs 53.281 bits relative to a fixed floor and saves 18.829 bits relative to choosing any 27 sites.

| Test | Tier | Result |
| --- | ---: | --- |
| 1775-REPLAY | 1 | PASS. Exact fact 79 replay gives zero doubles in 1,018 pairs, flatness 0.9981541438144013, and 9 empty domains at depth 18. Pure advance gave doubles on 0/50 non-adjacent and 48/50 unrestricted banks. Another 48 supplied-key controls passed. [Replay](../../results/noadj_1775_20261125/STAGE0.json) |
| 1775-POWER | 1 | PASS. With 40 draws per cell, floor L1249 missed flatness and empties in both languages while non-adjacent W8 passed both. Frozen before pilot. The timing rule allocated 300 fresh draws per cell. [Pilot](../../results/noadj_1775_20261125/STAGE1.json) |
| 1775-NATURAL | 1 | Bilingual passes on natural zeros. Non-adjacent L1249 272/274, W4 270/268, W8 243/230, and free 25/26. Unrestricted L1249 22/27 and floor W8 232/249 also passed, out of 300 per language. Unrestricted W8 passed Finnish only and unrestricted free passed English only. Four settings failed both. The all-draw view gave ten bilingual passes. [Scores](../../results/noadj_1775_20261125/CELL_SCORES.csv) |
| 1775-HANDOFF | 1 | Use non-adjacent L1249 and W4 in sealed practice panels with W8 as a wider-move comparison. The exact subset count is 10,945,539,997,639,940. No readable Eye text or recovery-gate credit. [Report](../NOADJ_20261125.md) |
