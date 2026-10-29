# Step 237 pending Tier 1 rows

| Tier | Finding | Evidence | Status |
|---|---|---|---|
| 1 | Fresh physical keys and copy streams over the fixed five-arm source library yield TC ±.07 counts 4/16, 11/16, 12/16 at c=.2/.3/.4. | 576 paired synthetic packets; 32 source/key groups; direct and physical audits pass. | Descriptive replication failure; full finalizer rehearsal was post-main, so the requested complete pre-main barrier was not met. |
| 1 | Graph rank reflects both new copies and background source sharing. | All three mechanisms show overlapping errors; arm E TC predictions round to .4. | No Eye estimate, exclusion, score change, or recovery-gate credit. |

Fresh synthetic keys and copy streams did not make this estimator accurate enough on the three required held-out levels. The source plans were reused, and a late finalizer rehearsal means the replication does not meet the full requested pre-main procedure.
