# Step 1415 · BANKEXACT

The decoder read the entire English practice message set when given the planted moves. With the moves unknown, the banked and unrestricted searches reached the same point and read nothing, so the quarter-known tests stayed unrun.

| ID | Tier | Test | Result |
| --- | ---: | --- | --- |
| 1415-REPLAY | 1 | Rebuild the pinned fast decoder and compare fixed branch records. | Two 5,000-record matches, byte-identical stock rebuild and independent re-encryption of all 36 planted messages. |
| 1415-DOMAINS | 1 | Restrict each letter to its Bridge moves while keeping flagged rows open. | Four seven-card checks match brute force. The supplied EN_c move rows recover 1,027/1,027 and re-encrypt all nine messages. A wrong legal row is unsatisfiable. |
| 1415-PILOT | 1 | Pair Bridge plus open row 14 against unrestricted EN_c at 600 seconds. | Both reach planted depth 7. Queue ranks 35/39, rates 43.33/43.30 nodes/s and zero certificates. All 56,421 root-supported moves are shared. Pilot stop, quarter-known panel unrun, zero gate credit. |

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-18 | 1415 | Fast exact decoder, Bridge and open row 14 | L1249, 29 cards, names unknown, readers supplied | 385/1,027 | Both arms reached planted depth 7 with zero certificates. Quarter-known runs stopped at pilot. | 600 s per arm, two workers |
