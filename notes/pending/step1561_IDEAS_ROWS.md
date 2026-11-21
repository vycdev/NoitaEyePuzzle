# Step 1561 · EASYPLANT360

The 1558 plants gave the same two reads with and without copy ties, while higher prefix-letter entropy was the only tentative clue to a search wall. The eyes had less even glyph counts than all 40 of the 83-card controls, and the ciphertext features gave no reliable easy-versus-hard placement.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1561-UNTIED | Compare fixed-background E+P and C1 with the 1558 copy-tie runs using the same four practice plants and the EN0 suffix shuffle at 360 supplied letters. | NOTHING for a change in reads. Both arms read EN0 and FI1 with 1,027 and 1,026 correct, no wrong picks, and an UNSAT shuffle. Untied CPU seconds 161/1,167/1,150/770 versus 585/941/908/772 tied, in EN0/EN1/FI1/FI0 order. [Decode receipts](../../results/easyplant360_1561_20261121/STAGE1.json) |
| 1561-SEPARATE | Use frozen ciphertext, prefix and key features to distinguish walls and C1 ambiguity across the 1544, 1554 and 1558 cohorts. | UNCLEAR. Prefix entropy versus certificate rho −0.648, exact p=0.0303, Holm p=0.394, 12/12 held-out thresholds with only two walls. Strongest ambiguity rho +0.569, p=0.114. No ciphertext candidate passed. [Rank tests](../../results/easyplant360_1561_20261121/STAGE3.json) |
| 1561-EYE | Place the public ciphertext on the frozen features against 40 controls at each card count. | Conditional Eye fact. Flatness 0.998154 falls below all 40 L1249 83-card floor-reader controls. The other six Eye measures lie inside their 83-card central 95% intervals. No difficulty placement. [Percentiles](../../results/easyplant360_1561_20261121/PERCENTILES.csv) |
