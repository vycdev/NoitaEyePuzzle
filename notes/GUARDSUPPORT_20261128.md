# The guarded Separator16 census read neither K24 deck

**No new readable text appeared.** With the move, support, readers and reset
withheld, the guarded English deck capped at block two and the Finnish deck
capped at block three. Finnish passed the pilot threshold with 48 survivors,
but its next block had 1,780. Neither deck reached a complete support. K18,
K12, spaces-only and four fresh plants stayed behind the K24 read gate.
[Full census](../results/guardsupport_1989_20261128/STAGE2.json)

## Pilot and full census

| K24 case | Guarded blocks 1 → 2 | Step 1986 blocks 1 → 2 | Guarded mean CPU s per root, blocks 1 → 2 | Full guarded run |
| --- | ---: | ---: | ---: | --- |
| English | 15 → 3,143 | 20 → 2,283 | 0.01805 → 0.07099 | Capped at block 2 in 243.273 CPU s |
| Finnish | 1 → 48 | 15 → 51 | 0.01732 → 0.06147 | 1 → 48 → 1,780, capped at block 3 in 139.106 CPU s |
| W4 | 0 → 0 | 0 → 0 | 0.00323 → — | Exhausted in 0.843 CPU s |
| Glyph shuffle | 0 → 0 | 20 → 2,235 | 0.00985 → — | Exhausted in 2.635 CPU s |

The English planted support survived both exact counts and fell outside the
first 256 carried states at block two. Finnish stayed in the carried frontier
through block three, whose 2,304 root calls averaged 0.05647 CPU s. Along the
planted paths, mandatory in-cards went 6 → 7 for English and 2 → 4 → 6 for
Finnish. The receipts record forced in/out counts and sites shared by every
survivor. The guarded decks used fresh keys over the earlier practice texts.
[Guarded pilot](../results/guardsupport_1989_20261128/STAGE1.json) · [Step 1986](ROOTCENSUS_20261128.md)

L1249 and the wrong crib exhausted at block one in 0.828 and 0.829 CPU s.
The archived unguarded English and Finnish decks also exhausted at block one
in 3.271 and 3.739 CPU s. Their input, rank and wire hashes matched step 1986
exactly. All six controls returned zero keys. The guard can therefore reject
a valid unguarded puzzle deck quickly. Its guarded practice results leave
no cheap extra branch for the guessed-opening attempt.
[Tracked result](../results/guardsupport_1989_20261128/TRACKED_ROW.json)

## Guard and validation

A required moved site excludes readers at that site and its predecessor.
A required reader excludes moves at its site and its successor. Each root
round applies both clauses, and the same guard restricts the full-support
reader. With the reader bank fixed there are 67,863,915 legal support sets.
The census kept the original one-space touch ranking, eight-site blocks and
256-state carry cap. It allowed 2,400 native CPU seconds per deck. The step
1963 checker found disjoint consecutive-depth glyph sets at all five forks
of each guarded plant and the shuffle's parent. W4 protected its space row
and kept its ordinary W4 moves.
[Freeze](../results/guardsupport_1989_20261128/FREEZE.json) · [Step 1963](PROTECTEDREADS_20261128.md)

Intake matched the rebuilt binaries, the 15-survivor Finnish frontier and
the archived 1,027-character witness with exact re-encryption of all nine
messages. The exhaustive oracle recovered all 17 keys across 16 guarded toys
and checked each key's restriction after every block, for 51 checks. Four
unguarded toys returned zero keys. The start was 05:28:33 UTC. The pilot and
full census ended at 742.033 and 903.625 awake seconds. The eight K24 decks
used 394.524 native CPU seconds, counting the pilot once. All inputs were
synthetic.
[Intake](../results/guardsupport_1989_20261128/STAGE0.json) · [Toys](../results/guardsupport_1989_20261128/TOYS.json) · [Replay](../results/guardsupport_1989_20261128/REPRODUCE.md)

The six replay binaries, 132 carried frontiers and 18 nonempty witness
streams occupy 1.00 MiB locally. The manifest pins them for replay. Seeds
and rules are tracked alongside the compact run receipts.
[Retention](../results/guardsupport_1989_20261128/RETAINED.json)
