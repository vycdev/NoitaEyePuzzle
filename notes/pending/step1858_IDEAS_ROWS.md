# Step 1858 · Tier 1 handoff

Giving the reader all the letters and the correct reading positions on two practice decks still yielded zero keys. The reader also failed to rule out any of the twenty one-position changes within the time limit, so the repair and fresh tests stayed closed.

| ID | Tier | Hypothesis and test | Result |
| --- | ---: | --- | --- |
| 1858-SOUND | 1 | Pin reader positions by assumptions and compare complete key sets with exhaustive replay under the pinned W4 rules. | PASS. Both archived keys replayed all nine messages in both directions. All 48 toy key sets matched, with 591 legal keys and 23 keyless layouts. The 23 cores replayed in isolation. |
| 1858-TRUE | 1 | Fix the true reader positions and search for a full key on the two retained 1853 decks. | UNCLEAR / POWER STOP. 0/2 keys or candidate models with all 1,027 letters. English 900.006 CPU s, Finnish 900.002 CPU s. |
| 1858-CORE | 1 | Use the exact reader to refute ten seeded one-site errors per deck. Require at least 16/20 rechecked cores of at most eight sites within 120 CPU s each. | UNCLEAR / POWER STOP. 0/20 refutations, zero cores, and both decks capped all ten probes. |
| 1858-REPAIR | 1 | Repair the three 1853 guesses per deck, then test four fresh decks and a shuffle if both repairs succeed. | GATED. Zero repair iterations, fresh draws or reader CPU seconds. The sites-withheld W4 line is closed for now. |

[Report](../SITEFIX_20261126.md) · [Tracked row](../../results/sitefix_1858_20261126/TRACKED_ROW.json)
