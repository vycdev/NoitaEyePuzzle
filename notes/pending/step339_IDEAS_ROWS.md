# Step 339 pending Tier 1 rows

| Tier | Item | Result | Evidence |
|---|---|---|---|
| 1 | Independent N83 reader-burst replication | DISCREPANCY: initial prior wrong; fresh frozen 2,000 matched replicates per cell, zero masks; historical codec agrees for 4,116,000 supplied-key characters, but corrected factory was exposed to historical code | notes/READER_BURSTS_STEP339_CONTINUATION.md |
| 1 | Guarded equality finite cross-check | 1,448,640 cases, zero disagreements; binary N6 numerator 916259635200 and nonidentity numerator 458129817600 | results/reader_bursts_independent_redteam_20261029/FINITE.json |

Fresh data and the physical codec agree with the checked historical behavior, while the original action-prior discrepancy remains preserved. The historical producer was opened before the corrected cohort, so the requested pre-exposure ordering and independent factory construction cannot be restored.
