# Step 1461 pending Tier 1 rows

The original solver recovered the English 29-card practice text, and the combined rules recovered the Finnish text but lost the English replay. At 31 cards the new rules moved two stalled branches deeper and kept a Finnish branch in the queue, but none of the four runs recovered readable text.

| Date | Step | Tier | Model and test | Result | Budget | Receipt |
|---|---:|---:|---|---|---|---|
| 2026-11-19 | 1461 | 1 | L1249, names unknown, readers supplied, 29 and 31 cards, 7/16. Pinned replay, supplied-key control and stalled-case profile. | PRACTICE. Exact 29 en0 replay and exact nine-message 31-card known-key replay. Propagation and legality took 98.4% of stalled-case time. Audited en1 and fi1 first scored suffixes were at depths 77 and 54 after 61 and 39 binary ties. | 600 s replay, 2,000 expansions per profile. | [Replay](../../results/decksched31_1461_20261119/STAGE0.json) · [Profile](../../results/decksched31_1461_20261119/DIAGNOSIS.json) |
| 2026-11-19 | 1461 | 1 | Frozen round-robin ties and eight depth-band reservations, 3,215 states. L1249, names unknown, readers supplied, 7/16. | UNCLEAR. 0/4 certificates at 31. Planted depths en0/en1/fi0/fi1 were 83/27/34/25. Combined 29-card regression check was 1/2 exact. Frozen gate withheld the 31-card panel and matched shuffle. The tracked deck size remains 29. | 600 s per pilot case. | [Pilot](../../results/decksched31_1461_20261119/STAGE2.json) · [Report](../DECKSCHED31_20261119.md) |
