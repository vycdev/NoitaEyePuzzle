# TAILSOLVE · step 1437

Freeing one message suffix raised the Finnish certificate from 1,005 to 1,012 correct letters, but C1 still withheld it. The two readable English returns kept C1 at 2/4, and the matched null produced zero certificates.

| Hypothesis | Expected observation | Test | Tier 1 result |
| --- | --- | --- | --- |
| Propagating repeated glyphs makes exact enumeration of a full hidden suffix practical. | A whole suffix exhausts within 120 seconds in the pilot. | Frozen 29-card, 3/8 practice search after replaying the 1426 pools. | Passed the pilot on fi0 messages 2 and 3 in 0.038–0.061 seconds. EN_a message 8 timed out and fi0 message 8 reached 2,000 fillings. |
| R2 surprise targets repairs that a uniform message draw misses. | TAIL finds a better legal leader on EN_a or fi0. | Compare the 1,200-second TAIL and fixed-seed RANDOM arms for those cases. | fi0 gained seven correct letters under TAIL. EN_a stayed at 1,001 and neither RANDOM control improved. |
| Three C1 returns and a clean null justify a fresh-gate handoff. | At least three returns at 1,007 correct with exact re-encryption and a null abstention. | Replace each saved R2 leader with the final repair and rerank under frozen C1. | No handoff. C1 stayed 2/4, fi0 failed the guarded selection, and the saved null was UNSAT with zero certificates. |

[Report](../TAILSOLVE_20261118.md)
