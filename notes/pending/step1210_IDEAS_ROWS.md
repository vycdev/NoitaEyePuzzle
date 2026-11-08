| Tier | Step | Direction | Result | Evidence |
|---|---|---|---|---|
| 1 | 1210 | Collect m1family1200 and independently replay SAT gate returns | 15/15 SAT gate keys re-encrypt; LETTER049/EDGE49_10/MIRROR9 4/4, KEYROW12 marginal3/4;16 nulls,4 Eye,16 parents UNSAT; no readable Eye text | notes/M1RED_20261108.md; results/m1red_1210_20261108/JOBCOLLECT1210.json |
| 1 | 1210 | Scheduling-only BASEPRE refit and submit | basepre_job_1210 accepted,1 worker,46h; deadline2026-11-10T20:45:04Z;17-call kill/resume stand-in PASS,0 Eye imports | results/m1red_1210_20261108/FREEZE_JOB1210.json; REQUEST1210.json; JOB_START1210.json |
| 1 | 1210 | Clean-room inverse-glyph M1-3 legality re-proof | Controls PASS12 reduced/6cross49,3 full keys/3081cells,3 UNSAT faults,12 mutants,reflection; full power pilot pending | results/m1red_1210_20261108/CONTROLS1210.json; PILOT_FREEZE1210.json |

The finished job's gates independently regrade as reported, with KEYROW12 marginal, and its four Eye calls produced no plaintext. The unchanged BASEPRE decoder is running as a one-worker accepted job while a new global inverse-glyph engine undergoes full-size synthetic replay before any independent Eye legality call.
