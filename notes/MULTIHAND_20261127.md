# Multi-handoff prefix keys · Step 1945

**Trying alternative prefixes yielded zero usable handoffs.** T3 recovered its exact 288-letter synthetic prefix, including 67 withheld letters, but its reset differed from the plant and the frontier rejected it. The planted reset and text were absent from the first 16 on all three conflict decks. The pilot needed two of those decks to advance to retry-loop development and the fresh panel.

## What the prefix search found

The pilot used the Step 1937 depths, Arm A menus and frozen search order. It blocked each replay-valid class and resumed the same search. The first count groups move schedules that produce the same nine clipped texts with the same reset. The second also groups resets that yield identical clipped text. The grader opened the retained answers after the choices in both searches were sealed. The first frontier check used the original certified fixed moves and each candidate reset.

| Deck | Cells per message | Classes with reset | Planted rank with reset | Classes by text | Planted text rank | Frontier survivors with reset / by text |
| --- | ---: | ---: | --- | ---: | --- | ---: |
| T1 | 32 | 64, capped | Absent | 64, capped | Absent | 0 / 0 |
| T3 | 32 | 64, capped | Absent | 64, capped | 1 | 0 / 0 |
| T4 | 64 | 4, exhausted | Absent | 4, exhausted | Absent | 0 / 0 |
| D4 | 32 | 64, capped | Absent | 64, capped | Absent | 0 / 0 |

The 196 reset-and-text classes gave 182 distinct handoffs. The 196 text-only representatives also all failed. T1 and T3 had five and two wrong reset slots, respectively, fixed by their menus. The changing move rows were outside the fixed handoff. Row indices are zero-based.

| Deck | Changing move rows in the reset-and-text pass | Fixed move rows differing from plant |
| --- | --- | --- |
| T1 | 1, 2, 3, 5, 6, 16, 22, 24, 25 | 9, 15, 17, 23 |
| T3 | 1, 2, 5, 6, 16, 22, 23, 25 | 3, 4, 21 |
| T4 | 1, 2, 5, 6, 16, 23, 25 | 3, 22 |
| D4 | 1, 2, 5, 6, 15, 16, 22, 23, 25 | 17 |

Every T4 class produced the same reset and fixed moves. Row 3 alone breaks exact replay with the rest of the planted key held fixed. Row 22 alone preserves all nine messages. The reproduced handoff reached its first conflict at message 4, tick 77, both zero-based. The grader used physical replay on clipped packets after a full-length shape check gave a contradictory row-level diagnostic. Ranks and frontier outcomes came from the same sealed choices. [Pilot and grade](../results/multihand_1945_20261127/STAGE1.json)

## Checks and budget

Intake started at 18:45:38 UTC. Both freezes matched their source and binary digests. All eight plants and eight matched shuffles matched the retained input receipts. The known FA key replayed 1,027 letters across nine messages. The regenerated T4 handoff matched the archived wire byte for byte, including all 83 reset slots and the two different fixed moves. Both grouping rules matched exhaustive physical enumeration on 24 toys. [Intake](../results/multihand_1945_20261127/STAGE0.json) · [Toy checks](../results/multihand_1945_20261127/PILOT_TOYS.json)

The pilot used 709.078 solver CPU seconds, the T4 regression used 56.217, and the toys used 1.609. The gate closed before the seven development plants and two shuffles, and before drawing the four held-out plants and four shuffles. The local replay assets occupy about 41 MiB. [Tracked number](../results/multihand_1945_20261127/TRACKED_ROW.json) · [Retention](../results/multihand_1945_20261127/RETENTION.json)

NEXT: Test whether releasing only the move rows implicated by frontier conflicts restores usable handoffs on the opened Finnish decks.
