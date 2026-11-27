# Step 1920 · POSINFER

Short card routes narrowed one moved-position row substantially, but the FA-480 search stopped at the pilot cutoff without reading the practice puzzle. The random reset was ruled out, the matched shuffle reached its cap, and the 360-letter stage stayed closed.

| Tier | ID | Hypothesis and test | Result |
| --- | --- | --- | --- |
| 1 | 1920-POSINFER-CHECK | Compare position-set inference and the clamped solver with exhaustive enumeration, then inject supports at 83 cards. | PASS. 4,299 matching toy keys, 6 keyless toys, exact Arm P witness at 0.024054 CPU s and one wrong set rejected. |
| 1 | 1920-POSINFER-GIVEN | Supply different numbers of real position sets to the frozen checker. | Six of six replays with 13 or 20 rows in 0.020–1.211 CPU s. All three six-row cases capped at 120 CPU s. |
| 1 | 1920-POSINFER-480 | Infer all moved-position sets from the clamped reset with short routes and checked nogoods. | UNCLEAR. Pilot cap at 60.001 CPU s, 3,182 calls, 1,659 nogoods, five rows decided, 0/918 chronological reads. All 27/27 true sets survived. |
| 1 | 1920-POSINFER-CONTROLS | Compare the seeded wrong reset and matched glyph shuffle. | Random reset keyless in 0.000056 CPU s. Shuffle capped, unresolved at 1200.010 CPU s. |
| 1 | 1920-POSINFER-TRACKED | Find the fewest known letters for three reads in four planted cases with clamped resets. | Unestablished. 360-letter gate closed. Zero owner-gate credit. |

[Report](../POSINFER_20261127.md)

NEXT: Project longer anchored card routes onto joint moved-position constraints and measure how much they shrink the large row domains on fresh synthetic decks.
