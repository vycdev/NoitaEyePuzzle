## CLAUSE716, step 1409

The smaller clause-learning solver recovered eight readable synthetic English messages exactly, with all 30 character differences in the seventh message and 997 of 1,027 correct overall. Neither encoding met the first-certificate requirement, so the three capped cases and their matched null were left unrun.

| Tier 1 hypothesis | Expected observation | Test | Result |
|---|---|---|---|
| Building all 29-card L1249 transitions at once can fit and certify the English 1 control. | A legal first certificate with at least 1,007/1,027 correct in 600 seconds. | Names and moves unknown, readers and 449/1,027 characters supplied, one worker and 4 GiB watchdog. | NOTHING at this budget. 2,233,048 variables and 20,302,448 clauses, 0 certificates, memory stop at 58.22 s. Both toy certificates recovered. |
| Adding suffix constraints only after a failed replay makes clause learning fast enough to qualify. | At least 98% correct on the first control certificate, then a certificate or more permanently fixed values on a capped plant at 600 seconds. | Same inputs, with an exact known-prefix core and suffix clauses added when needed. | UNCLEAR for recovery. Both toy certificates recovered. English 1 certified in 51.84 s with exact nine-message re-encryption and 997/1,027 correct. Stop before the pilots and matched null. |

| Date | Step | Model and supplied information | Known level | Result | Budget |
|---|---:|---|---|---|---|
| 2026-11-18 | 1409 | L1249, 29 cards, unknown names and moves, readers supplied | 7/16, 449/1,027 | A 0, B 1 at 97.08%. Both failed control qualification. | 600 s per control, 4 GiB watchdog, one solver worker |

[Report](../CLAUSE716_20261118.md)
