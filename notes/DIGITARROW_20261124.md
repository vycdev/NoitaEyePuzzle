# DIGITARROW1743 · Visible eye directions and card naming

**The visible eye directions give no supported card-naming preference.** All
six primary copy-arrow comparisons had adjusted p = 1.000. None of the six
gap-return comparisons or either descriptive copy branch passed correction.
The largest departure was beside gap returns, where the second digit was
equal or one step apart in 66.7% of comparisons versus 59.9% under relabelling
(raw p = .0592, adjusted p = .7103). Lanes 1–2 should keep free glyph naming.
No readable text appeared. [Measurement](../results/digitarrow_1743_20261124/EYE.json)

## Observed percentages and adjusted p-values

| Test | 18 copy windows (439) | 12 backbone windows (283) | 26 repaired runs (438) | Return neighbours (276) |
|---|---:|---:|---:|---:|
| Digit 1 equal | 23.69%, 1.000 | 25.80%, 1.000 | 23.97%, 1.000 | 22.46%, 1.000 |
| Digit 2 equal | 22.10%, 1.000 | 20.14%, 1.000 | 21.92%, 1.000 | 22.83%, 1.000 |
| Digit 3 equal | 16.40%, 1.000 | 17.31%, 1.000 | 16.89%, 1.000 | 14.86%, 1.000 |
| Digit 1 equal or adjacent | 66.06%, 1.000 | 66.78%, 1.000 | 66.44%, 1.000 | 68.48%, 1.000 |
| Digit 2 equal or adjacent | 60.82%, 1.000 | 57.95%, 1.000 | 60.73%, 1.000 | 66.67%, .7103 |
| Digit 3 equal or adjacent | 60.82%, 1.000 | 61.13%, 1.000 | 60.73%, 1.000 | 59.06%, 1.000 |

Digit positions follow the archived trigram order. Adjacency is numeric
±1 mod 5. Each distinct nonself arrow counts once per window or run, with
recurrences across windows retained. Each of the 138 step 1319 returns at
gaps 4, 7, …, 40 contributes two comparisons between the returning glyph
and its two inward neighbours. These use the original shared-prefix
deduplication. Each of 10,000 uniform bijections renames all 83 glyphs at
once across the nine bodies. The test doubles the smaller inclusive tail
with a plus-one correction. Bonferroni covers the six primary arrow and
six return tests. The same factor is shown for both descriptive branches.
The exact-frequency shuffle was conditional on a corrected hit.
[Protocol](../results/digitarrow_1743_20261124/PROTOCOL.json)

The frozen pilot detected **10/10** synthetic copy preferences and **10/10**
synthetic return-neighbour preferences, with **0/10** false alarms across the
12 tests. The middle digit matched on average in 35.88% of planted arrows
and 35.07% of planted return neighbours, against a 19.34% exact shuffle
baseline. The plants match each window's length, arrow count, path and cycle
shape, and repeat multiplicities. They embed windows independently and use
synthetic two-neighbour returns. This checks sensitivity to the tested
middle-digit enrichment. Smaller effects and other naming relationships
remain open. [Pilot](../results/digitarrow_1743_20261124/PILOT.json)

## Replay and minimum repairs

The ledger and map search found no exact predecessor. P1 tested whole-glyph
symmetries, P2 tested successive-glyph Hamming distance, and steps 710, 728,
1103, 1563, 1740 and 1741 used different observables. Both pinned 1740 input
receipts and the 26 explicit 1741 run records replayed byte for byte. The
18/12-window inputs agree, and all 1,036 glyphs replayed from their rows,
including four hand checks. [Replay](../results/digitarrow_1743_20261124/STAGE0.json)

Among all **940** committed two-cell repairs, **20** had largest component
80 and **920** had largest component 81. Every size exceeds 27, 25 and 2,
extending fact 68 to every minimum repair. Each repair also retains at least
seven intact original windows with fact 67's raw-label rejections. Both
conclusions depend on the retained literal-copy premises. Breadth-first
search and union-find agreed on all repairs.
[Repair census](../results/digitarrow_1743_20261124/STAGE1.json)

Start 2026-11-24 20:45:47 UTC. Measurement finished at 330.236 awake
seconds of 9,000, with one worker. An independent recount verified all
24 saved tails. Scratch holds only the ignore rule and an empty temp
directory. The committed receipts preserve seeds, checksums and
regeneration instructions. [Clock](../results/digitarrow_1743_20261124/CLOCK.jsonl)
· [Audit](../results/digitarrow_1743_20261124/AUDIT.json)
· [Reproduction](../results/digitarrow_1743_20261124/REPRODUCE.md)
