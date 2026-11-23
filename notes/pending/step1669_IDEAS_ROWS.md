## Step 1669 · SEALED840 · November 23, 2026 UTC

At 840 supplied letters, the opened English pilot produced a candidate with 1,025 of 1,027 letters correct, but the frozen selector abstained because the candidate's score lift fell short. Both matched nulls stayed silent, and the pilot stop rule left the full shuffle and fresh sealed panel unevaluated, so the tracked number remains 899.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1669-SEALED840-CHECK | Reproduce the 1652 freeze and the known-key toy at 840 supplied letters. | PASS. All 26 direct pins and 87 prefix code pins matched, and all nine toy messages replayed. |
| 1669-SEALED840-PILOT | Read the opened 1652 EN0 at 840 under the unchanged selector. | PILOT_STOP. Prefix verified in 715.076 s. The complete pool contained 14,768 readings. The unselected leader had 1,025 correct letters and nine exact re-encryptions. Its 3.270-bit lift fell short of 3.500. |
| 1669-SEALED840-CONTROLS | Evaluate the matched controls and start a fresh 2+2 if the pilot passes. | 2/2 matched nulls silent. The full shuffle and sealed panel were unevaluated. Tracked number 899. |

[Report](../SEALED840_20261123.md) · [Pilot decision](../../results/sealed840_1669_20261123/PILOT.json)
