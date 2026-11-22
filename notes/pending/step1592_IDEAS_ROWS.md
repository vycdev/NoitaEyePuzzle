# Step 1592 · KEYPART33

Giving the solver some of the card movements let it reproduce all nine practice messages at 33 and 43 cards. The search stopped at 57 cards, all three shuffled controls were ruled out, and no new readable text appeared.

| ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1592-KEYPART33-S | The route formula wastes time on interchangeable choices. Canonicalize unused glyph names and unused letter actions, compare against brute force, and search the 33-card English plant. | UNCLEAR. All 105 base and arm key-set comparisons passed over 21 toys. All 33 glyphs were seen and only one row was unused on the main plant. S added one clause and capped at 1,200 awake seconds. |
| 1592-KEYPART33-ARMS | Move uncertainty drives the 33-card wall. Supply moved positions, the starting deck, or 13 exact rows in separate searches. | K1 and K3 certified in 6.03 and 13.66 CPU seconds with 842/842 move entries each. K2 reached the 1,200-second cap. Both triggered 33-card shuffles were UNSAT. |
| 1592-KEYPART33-TRANSFER | The least informative certifying arm transfers to larger decks. Carry the same 13 K3 rows to 43, 57 and 83, stopping at the first cap. | PART-K3-READS-43. K3 certified 43 in 84.73 CPU seconds with 1,084/1,084 move entries and an UNSAT matched shuffle. It capped at 57 after 1,800 awake seconds. The 83-card search was untriggered. |

| Date | Step | Solver | Version | Cards certified | Budget |
| --- | ---: | --- | --- | --- | --- |
| 2026-11-22 | 1592 | W4 route, CaDiCaL | 3.0.0, step 1588 route with step 1592 clauses | 33 K1 and K3, 43 K3 | 1,200 awake s per 33-card arm, 1,200/1,800/2,400 s at 43/57/83, 600 s per triggered shuffle |

[Report](../KEYPART33_20261122.md)
