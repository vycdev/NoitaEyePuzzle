| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2003 DECKREPAIR | 1 | Crib-free Separator16 search can repair a perturbed starting deck using first-space constraints and reader-bank refits. | Verify eight known-key sheets. Run two English shuffles and two Finnish W4 controls, then the same four held-out plants from 16 and four transpositions at 900 CPU seconds each. | **NOTHING.** Controls gave 0/4 exact replays. Both rungs gave 0/4 reads, with 742–766 best coverage at k=16 and 745–751 at k=4. The initializer corrected zero positions on all eight starts. The basin rule closed k=40 and the withheld-deck-and-advance stage. [Report](../DECKREPAIR_20261128.md) |

| Date | Step | Reader | Known letters | Deepest condition with a read | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-28 | 2003 | dr2003-v1, Separator16 | 0 | None. Four transpositions 0/4, 16 transpositions 0/4, deck and advance withheld gated. | 900 CPU s/case, 10,800.004 CPU s total. [Tracked number](../../results/deckrepair_2003_20261128/TRACKED_ROW.json) |

The search read none of the four synthetic sheets from a 16-swap starting deck or from a four-swap starting deck, and the matched controls produced no exact replay. The opening-based initializer corrected no cards, and the test stopped before hiding the starting deck completely.
