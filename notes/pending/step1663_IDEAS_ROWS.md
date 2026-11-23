## Daily summary — November 23, 2026 UTC, step 1663

The two-row search matched all six small practice puzzles, but the first English pilot timed out before finishing its first pair and produced no readable pick. Its first shuffled control produced too many legal readings and abstained, so the remaining checks stopped and the tracked threshold stayed at 899 supplied letters.

## Step 1663 · Exact two-row repair at 770 letters

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1663-TWOROW-EXACT | Verify the retained prefix and compare exact two-row search with literal enumeration. | PASS. Verified 770 supplied letters across nine bodies and matched all six toys across 207,936 pair/key assignments. |
| 1663-TWOROW-EN0 | Run the frozen all-pairs search on EN0 and time a matched shuffled suffix. | CAP. EN0 visited 90,983,456 assignments on the first pair in 298.203 s and found 0 legal readings. Null 0 overflowed at 200,001 distinct readings in 13.244 s and abstained. |
| 1663-TWOROW-FALLBACK | Keep earlier picks and verify control silence before freezing a fallback. | UNRUN after the pilot failed. Fifteen matched nulls, the EN0 full shuffle and the three earlier picks remain unchecked under the two-row protocol. No fallback or tracked-table change. |

[Report](../TWOROW770_20261123.md) · [Protocol](../../results/tworow770_1663_20261123/PROTOCOL.json)
