# The sealed 700-letter practice panel passed · Step 1685

**Readable English and Finnish practice text appeared in all four sealed plants.** Each recovered 1,027 of 1,027 letters and exactly re-encrypted all nine messages. All four full shuffles and all sixteen matched nulls finished silently. The tracked 29-card W4 benchmark started at 800, moved to 780 in step 1681 during this run, and now moves to **700** with the smoother and six-row SAT prefix solver. [Grade](../results/smoothladder29_1685_20261123/GRADE.json) · [Tracked row](../results/smoothladder29_1685_20261123/TRACKED_ROW.json) · [Step 1681](EMPTYPOOL780_20261123.md)

The opened ladder passed at 740 and 700 letters and stopped at 660. All twelve crop keys independently replayed the supplied letters. Finishes include SAT formula construction and are in EN0, FI0, EN1, FI1 order.

| Supplied letters | Wrong used rows in proposal | Finish seconds | Distinct legal readings in each pool | Exact readings |
| --- | --- | --- | --- | --- |
| 740 | 1, 2, 1, 0 | 38.02, 44.69, 40.06, 37.22 | 81,307, 1, 38,212, 1 | 4/4 |
| 700 | 1, 1, 1, 1 | 37.33, 36.16, 37.25, 38.24 | 25,681, 15,491, 96, 82,099 | 3/4 |
| 660 | 0, 2, 2, 1 | 30.86, 33.14, 30.46, 31.69 | 1, 554, 884, 44,581 | 2/4 |
| 620 | Skipped after the 660 stop | — | — | — |

The fourth 700-letter reading got 1,008 of 1,027 letters and exactly re-encrypted all nine messages. Its fixed suffix letters conflicted with the plant at ten positions. Both 660 misses failed the selector's absolute mean floor. Their fixed letters agreed with the plants, but the exact text was absent from both completed one-row pools. Each rung drew new windows and keys from the same four opened books, including two English verse collections. [Opened results](../results/smoothladder29_1685_20261123/OPENED.json) · [Pool membership](../results/smoothladder29_1685_20261123/OPENED_MISSES.json) · [Opened sources](../results/smoothladder29_1685_20261123/OPENED_SOURCES.json)

A supplied-key 780-letter check recovered all 1,027 letters and re-encrypted all nine bodies, and four tiny cases agreed with 29,508 literal key checks. The archived 31-card English proposal's seven missed used rows ranked 2, 2, 6, 47, 102, 117 and 14,522 among feasible moves in the unrounded tables. The replay reproduced the recorded key and loss. [Correctness](../results/smoothladder29_1685_20261123/CORRECTNESS.json) · [Ranks](../results/smoothladder29_1685_20261123/RANK31.json)

The 700-letter random-start control exhausted its six-row neighborhood in 30.57 seconds. The paired full shuffle verified the crop in 32.71 seconds and produced an empty pool. The two English and two Finnish sealed books were disjoint from the opened books and audited reservations. The blind output commit `68a3629c1` preceded the grading reveal. Grading regenerated all 152 packet commitments. [Sealed freeze](../results/smoothladder29_1685_20261123/SEALED_FREEZE.json) · [Sources](../results/smoothladder29_1685_20261123/SEALED_SOURCES.json) · [Late source check](../results/smoothladder29_1685_20261123/SEALED_SOURCE_RECHECK.json) · [Output seal](../results/smoothladder29_1685_20261123/OUTPUT_SEAL.json)

| Sealed plant | Finish seconds | Distinct legal readings | Correct letters |
| --- | --- | --- | --- |
| EN0 | 26.35 | 8,417 | 1,027 / 1,027 |
| FI0 | 28.27 | 1 | 1,027 / 1,027 |
| EN1 | 35.53 | 1 | 1,027 / 1,027 |
| FI1 | 35.58 | 1 | 1,027 / 1,027 |

Thirteen matched nulls had nonempty pools and zero controls met the frozen eligibility guards. The lift threshold stayed at 1.574744 bits per letter. The run started at 10:06:27 UTC, and grading finished after 2,557 awake seconds. The 183 MiB retained locally include 152 sealed packets, four sealed answers, opened packets and answers, proposals, crop keys, selected keys, and pool receipts. All inputs were synthetic. [Decisions](../results/smoothladder29_1685_20261123/DECISIONS.json) · [Limits and retention](../results/smoothladder29_1685_20261123/CLOSEOUT.json)

NEXT: Test a bounded two-row repair on fresh 660-letter plants and matched controls with the prefix solver and selector held fixed.
