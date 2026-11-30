# Two-mover crib read · Step 2108

**The supplied-move baseline read 0/6. The crib-only stage stayed closed.** The baseline needed five reads at 1,200 CPU seconds per sheet. All inputs were synthetic. No actual puzzle glyphs entered the run.

The archived 2097 D2 regression recovered 1,027 characters and re-encrypted 9/9 bodies in 746.25 CPU seconds. The js2005-v1 binaries, 2097 portfolio pins, SAT backend and rf2095-v1 rebuild matched their archived hashes. The fresh known key replayed 1,027 cells in nine bodies at forks 2, 5, 9, 20 and 24 with zero adjacent doubles. The solver matched full brute-force key sets on 12/12 toys in 48 comparisons, including supplied-move, symmetry and conflicting-crib variants. [Stage 0](../results/twomovercrib_2108_20261130/STAGE0.json) · [Oracle](../results/twomovercrib_2108_20261130/TOYS.json)

## Opened practice sheets

The baseline gives the extra site's relative coordinate and its full move, whose size is implicit. The space move size and reset deck stay hidden. The development input gives only the 30-cell opening of each body and the glyph bodies. Both sizes are hard ranges. A read requires 1,007 named cells and a legal re-encryption of all nine bodies. Each mismatched cell is certified by that same replay. [Frozen solver](../results/twomovercrib_2108_20261130/CX2108_V1_SHA256.json) · [Sheets](../results/twomovercrib_2108_20261130/PACKETS.json)

| Sheet | Planted sizes, space / extra | Extra firings, tree / body total | Extra rows compatible with crib, at least | Baseline, CPU s | Development, CPU s |
| --- | ---: | ---: | ---: | --- | --- |
| EN1 | 11 / 5 | 5 / 9 | 742 | capped, 1,153.49 | — |
| EN2 | 14 / 6 | 5 / 5 | 862 | capped, 923.14 | — |
| EN3 | 15 / 12 | 10 / 14 | 4 | capped, 1,198.07 | — |
| FI1 | 10 / 4 | 10 / 21 | 67 | capped, 1,153.31 | — |
| FI2 | 12 / 7 | 5 / 9 | 497 | capped, 1,198.10 | — |
| FI3 | 8 / 7 | 4 / 7 | 352 | capped, 664.90 | — |

Keeping the planted deck, sites and space move fixed, the second row adds a certified factor of 4–862 in crib-compatible keys by swapping pairs of never-traced move wires within the support bound. These are lower bounds around the planted key. [Row counts](../results/twomovercrib_2108_20261130/PACKETS.json)

With the second row supplied, the static check left 1–24 mover-label branches per sheet, with a median of 16. Short opening probes returned 0 legal keys. Of 69 continuation arms, 29 built the full ciphertext horizon. The continuation arms returned no legal opening or full keys. The plant's sites and move wires survived on all six sheets. [Planted-branch audit](../results/twomovercrib_2108_20261130/PLANTED_AUDIT.json)

Firings versus supplied-move baseline reads. Two or more firings gave 0/6 reads.

One-mover comparison. No calls. Tree-preserving glyph shuffle and wrong bank crib. No calls. [Baseline](../results/twomovercrib_2108_20261130/STAGE1.json) · [Development and controls](../results/twomovercrib_2108_20261130/STAGE2.json)

Every sheet had at least four distinct opening firings. The cohort cannot test zero or one.

FI2 used book 76081 after book 79287 exhausted its lexical draws. A supervisor error interrupted the first two launches before progress was recorded. The restarts reserved 45 CPU seconds per interrupted call against the 1,200-second ceilings. [Source amendment](../results/twomovercrib_2108_20261130/PACKETS.json) · [Restart](../results/twomovercrib_2108_20261130/STAGE1_INTERRUPTED.json)

Started 2026-11-30T01:33:15+00:00 with a four-hour awake limit. Measured CPU totaled 7,382.37 seconds, of which 6,291.02 were baseline and 0.00 were development and comparisons. Retained 2.10 MiB for reruns. The initial unmetered source draw and interrupted startup are outside the measured total. [Retained files](../results/twomovercrib_2108_20261130/RETAINED.json) · [Reproduction](../results/twomovercrib_2108_20261130/REPRODUCE.md)

NEXT: Benchmark exact 30-cell space-move constraints on the six retained sheets with the second move and its site supplied, and record the first legal opening key.
