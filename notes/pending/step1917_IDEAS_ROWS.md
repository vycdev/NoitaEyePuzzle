# Step 1917 · CLAMPDFS

The lazy backtracker recovered every letter of a Finnish practice puzzle when it was given the starting deck and each row’s moved positions. With the starting deck alone it reached the time cap, so the 360-letter tests stayed closed.

| Tier | ID | Hypothesis and test | Result |
| --- | --- | --- | --- |
| 1 | 1917-CLAMPDFS-CHECK | A clamped starting deck supports complete lazy W4 search at 83 cards. Compare exact sets on 36 toys and replay the full-size supplied key. | PASS. 3,623 matching toy keys across 116,385 legal tuples, seven keyless toys, both injected negatives rejected. |
| 1 | 1917-CLAMPDFS-P480 | Trace reads with the 104 moved positions supplied. | READ. FA-480 returned 1,027/1,027 and nine exact re-encryptions in 0.019595 CPU s, 184 trials, and all 83 starting slots. |
| 1 | 1917-CLAMPDFS-D480 | Repeat with only the starting deck and readers supplied. Compare a random reset and a matched glyph shuffle. | Capped, unresolved at 1,200.000 CPU s and 419,224,904 arc trials. Random reset keyless in 0.003175 CPU s. Shuffle capped in 480.001 CPU s. |
| 1 | 1917-CLAMPDFS-TRACKED | Opened feasibility rung, fewest known letters for three reads in four decks. | Unestablished, 360-letter stage closed. Zero owner-gate credit. |

[Report](../CLAMPDFS_20261127.md)

NEXT: Search the moved-position sets implied by short FA-480 card routes before testing their permutations with the Arm P backtracker.
