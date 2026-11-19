# Step 1454 · READVOTE

| ID | Hypothesis | Expected observation | Test | Tier 1 result |
| --- | --- | --- | --- | --- |
| 1454-PROP | Known prefixes narrow the exact reader domains in the 29-card L1249 puzzle. | At least 10 bits removed per qualifying case, with the combined bite gate requiring two cases including a random layout. | Propagate shared reset observations, structural-zero shifts, hole landings and exact matching on four opened plants and two random-layout re-plants. | NOTHING · Largest reduction 4.93 bits, with 0.00 and 0.30 bits on the random layouts. |
| 1454-VOTE | Same-glyph returns put the true reader near the top of the candidate order. | At least 14/27 in the top three, strictly ahead of shuffled votes, with two qualifying cases including a random layout. | Rank readers using known-prefix pair votes and compare against per-message shuffled glyphs on the same domains. | UNCLEAR · All six exceed the shuffled count. Only fi1 clears 14/27, and the random controls reach 9/27 and 10/27. The bite gate stops the pilot and panel. |
| 1454-EXACT | Reader propagation preserves the full legal solution set and clamped branch order. | Both arms match brute force and the deliberately unsound rule loses a key. | Enumerate 32 seven-card puzzles over all legal reader layouts, move rows and reset names. Replay both archived branch traces. | CONTROL PASS · 64/64 full-set comparisons, both 150-record traces identical, and one legal toy key lost by the unsound rule. |

Reader propagation removed too few possibilities, and same-glyph votes put at least half the true readers in the top three on only one of six puzzles. Neither random-layout control qualified, so the timed search never ran and no readable practice text appeared.

[Report](../READVOTE_20261119.md) · [Receipts](../../results/readvote_1454_20261119/)
