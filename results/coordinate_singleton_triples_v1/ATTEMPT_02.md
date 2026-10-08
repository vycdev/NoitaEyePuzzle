# Second synthetic control attempt

Revision 2 passed the tiny exhaustive controls, including the new crossing-block singleton events at B=5 and B=7, and completed all four positive round trips. It then stopped before the null cases because the harness requested a top-level `widths` field while the frozen menu stores the matched width list on the positive-control entries. No control result was written. Revision 3 reads those same four widths from the positive menu entries; it changes no bodies, seeds, or case definitions and does not resample.
