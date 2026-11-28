# Spaces-only Separator16 search order at 12 cells · Step 1997

**Limited-discrepancy search recovered the English practice text in 194.29 CPU seconds, and Luby restarts recovered the Finnish practice text in 428.54 CPU seconds.** Both matched all 1,027 planted characters after one ordinary-letter renaming that fixed space, and each key re-encrypted all nine messages exactly. The frozen selection rule picked limited-discrepancy search and the pilot missed its gate. Reordering cleared the Finnish development cap in one run. The 12-cell search is still too expensive to rotate through sites, and the spaces-only 12-cell sub-line rests. [Pilot](../results/spaceorder_1997_20261128/STAGE2.json)

| Search order | English EN1, site 14 | Finnish FI1, site 21 |
| --- | --- | --- |
| Original depth first, step 1994 | Exact at 209.23 CPU s, 9,560 nodes | 600 CPU s cap, 27,606 nodes |
| Limited discrepancy, step 1997 | Exact at 194.29 CPU s, 8,859 nodes, bound 5 | 600 CPU s cap, 25,807 nodes, bound 8 |
| Randomized order with Luby restarts, step 1997 | 600 CPU s cap, 29,412 nodes, 82 restarts | Exact at 428.54 CPU s, 19,566 nodes, 61 restarts |

Both schedules read one deck. Limited discrepancy used 794.29 CPU seconds summed across the two runs, against 1,028.54 for Luby. Its English read needed to finish by 52.31 CPU seconds to pass without a Finnish read. Using the 47 English and 83 Finnish unresolved sites from step 1992, the best reads project to 18,263 and 71,138 CPU seconds under the doubled site cost, against 2,400 allowed. [Frozen selection rule](../results/spaceorder_1997_20261128/START.json) · [Site counts](SITEROUND_20261128.md)

The Finnish limited-discrepancy run tried both sides of the first split eight times each. At the cap it was in the previously skipped ordinary-letter branch, 20 decisions deep with seven departures from the default order. Its first difference from the planted path was the fourth decision. The English restart run capped 100 nodes into a 128-node attempt, 11 decisions deep, after trying both first branches. Both capped in glyph-path propagation. The restart run that read Finnish reached its key 1,134 nodes into a 2,048-node attempt. A simple trap at the first split cannot account for the practical 12-cell cost seen here. [Frontiers](../results/spaceorder_1997_20261128/STAGE2.json)

## Checks and gates

The archived English K12 witness replayed on all nine messages. The oracle matched legal key sets and replay classes on all 204 archived toy cases and 109 forced-site cases. Seed zero with restarts disabled matched baseline node counts and witness bytes in every case. Limited discrepancy changed only the order of space-or-ordinary branches. Luby used seed 19971128 and a base allowance of 128 nodes. [Intake](../results/spaceorder_1997_20261128/STAGE0.json) · [Oracle](../results/spaceorder_1997_20261128/ORACLE.json)

The fresh plants, W4 copy, glyph shuffle, 24 wrong-site prices and site-withheld round-robin were gated at zero runs. The historical wrong-site sample had nine caps in 12 calls, and its three keyless exhaustions took 0.028–115.05 CPU seconds. This synthetic run started at 07:44:58 UTC and sealed the pilot after 36.1 awake minutes. The frozen binary, seeds, development inputs and replay files were kept. [Fresh gate](../results/spaceorder_1997_20261128/STAGE3.json) · [Round-robin gate](../results/spaceorder_1997_20261128/STAGE4.json) · [Retention](../results/spaceorder_1997_20261128/CLOSEOUT.json)

| Date | Step | Solver and option | Key supply | Opening clue | Development and fresh result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1997 | so1997-v1, limited discrepancy and Luby restarts | Space move and site supplied. Site-withheld run gated | Spaces only, 12 cells per message, 39 distinct cells | 1/2 exact per option. Fresh, controls and round-robin gated | 600 CPU s per dev run, two workers. [Tracked row](../results/spaceorder_1997_20261128/TRACKED_ROW.json) |
