## Step 1678 · RUNG800B · November 23, 2026 UTC

Three of four fresh practice plants recovered all 1,027 letters with 800 supplied letters, and all 20 controls finished silently, moving the sealed benchmark from 840 to 800. The four already-opened plants each recovered exactly at 780, including one whose prefix key had a wrong used row.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1678-RUNG800B-CAL | Recompute the gap using only completed controls that pass the frozen non-threshold guards. | PASS. Zero eligible lifts among 36 controls, 12 correct opened leaders, minimum leader 2.418477 bits. Gap 2.418477, cutoff 1.574744 unchanged. |
| 1678-RUNG800B-SEALED | Test a fresh sealed English and Finnish 2+2 at 800 supplied letters against four full shuffles and 16 matched nulls. | PASS. Three exact singletons and 27 exact body re-encryptions, one empty-pool abstention, zero caps or wrong accepts, 20 silent controls. Highest null lift 1.619330, rejected by the absolute mean floor. Zero Eye recovery-gate credit. |
| 1678-RUNG800B-OPEN780 | Crop the four opened step 1676 plants to 780 and measure used-row mismatches and pool results. | Four exact singletons in 44.392–279.939 prefix seconds, one wrong used row repaired in FI1, lifts 5.004381–5.477751 bits per letter. |

[Report](../RUNG800B_20261123.md) · [Grade](../../results/rung800b_1678_20261123/GRADE.json) · [Opened probe](../../results/rung800b_1678_20261123/PROBE780.json)
