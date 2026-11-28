# Learning the Separator16 space move · Step 1971

**No fully withheld pilot read at 24 opening cells per message.** EN1 and
FI1 both hit 1,200 solver CPU seconds with zero legal keys. The frozen ladder
therefore stopped before K18 and K12. Those rungs would have 69 and 39
distinct opening-tree cells per deck, respectively. [Freeze](../results/movelearn_1971_20261128/FREEZE.json) · [K24](../results/movelearn_1971_20261128/K24.json)

| K24 case, 107 distinct opening-tree cells | Result | CPU seconds | Nodes | Legal keys | Peak new move arrows |
| --- | --- | ---: | ---: | ---: | ---: |
| EN1, every supply withheld | Capped | 1,200.001 | 17,332 | 0 | 12 |
| FI1, every supply withheld | Capped | 1,200.001 | 37,910 | 0 | 11 |

The solver received the equality pattern and the space positions, with no
ordinary-letter identities. As in step 1966 Stage 0, rotating the deck,
reader coordinates and move together puts the space site at zero.
The solver treats the move as a shared partial injection. Glyph paths narrow
its arrows at forced spaces, and disjoint path endpoints constrain its
16-position support. Matching and support bounds propagate before branching.
The K24 runs never selected a move row for branching. Their new arrows
were inferred within explored reset or action branches. Glyph path passes
used 99.1% of CPU in EN1 and 99.0% in FI1.
[Space-site symmetry](../results/joinlow_1966_20261128/SYMMETRY_TOYS.json)

## Validation

The step 1965 supplied-move EN1 K12 read reproduced 1,027 aligned characters,
56 nodes and witness SHA-256
`ef520137292afb7e5ee8d75acb647b4567082affce4ee778ca183327f44ebaae`.
Four toys gave equal verdicts and
key counts with exact and pattern cribs. With the move withheld, the new
solver matched all 72 exhaustive comparisons at K0, K2 and K5 on 24 toy
decks. Every planted key survived. All 24 wrong patterns were keyless, eight
letter renamings preserved verdict and count, and four supplied full keys
replayed all 36 messages. [Intake](../results/movelearn_1971_20261128/STAGE0.json) · [Validation](../results/movelearn_1971_20261128/STAGE1.json)

## Eight supplied arrows

The K24 diagnostic supplied one deterministic set of eight planted arrows per
deck, with the reset and ordinary readers still withheld. Both cases capped
without a key. At the deepest connected action prefix, EN1 reached 256 cells
and FI1 reached 174, up from 115 and 141 with the move withheld. The peak
bound-site and arrow counts can come from different visited branches.

| M8 case | CPU seconds | Nodes | Keys | Bound sites root → deepest (peak) | New arrows root → deepest (peak) |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN1 | 1,200.002 | 46,943 | 0 | 3 → 18 (24) | 0 → 3 (8) |
| FI1 | 1,200.002 | 26,799 | 0 | 11 → 16 (22) | 0 → 1 (6) |

The medians of the reset, named-reader and move-destination domains fell from
79/66/71 to 52/8/30 in EN1 and from 52/18/58 to 25/1/39 in FI1 at those
nodes. EN1 took 29,226 move-row decisions and 17,708 action decisions. FI1
took 13,646 and 13,176. Glyph path passes still used 98.3% and 98.8% of CPU,
respectively. All four timed searches observed zero replay classes and left
their counts unresolved at the cap. [M8](../results/movelearn_1971_20261128/M8.json)

## Closeout

With no reading rung, the eight controls, four fresh plants and their
shuffles, and the near misses were gated out. The recorded UTC start was
00:07:25 on November 28, the first clock observation available after the
loop restart. The final verification checkpoint was 49.0 awake minutes later.
The four timed cases used 4,800.006 solver CPU seconds with two workers.
All solver packets were synthetic. The 2.9 MiB of local scratch holds the
binary, packet wires, logs and toy witnesses for replay. Source, frozen
rules and receipts are tracked. No fresh seeds were drawn.
[Stage decisions](../results/movelearn_1971_20261128/STAGE2.json) · [Closeout](../results/movelearn_1971_20261128/CLOSEOUT.json) · [Reproduction](../results/movelearn_1971_20261128/REPRODUCE.md)

NEXT: Build exact relative-offset components within ordinary runs, join them across the known spaces with one shared 16-position move, and retest the fully withheld synthetic K24 pilots.
