# Phase certificates across messages · Step 2016

**With separated readers, an equal glyph at clocks one apart modulo 83 forces a space to move that card.** The implication held on all four separated known-key sheets and all eight fresh plants. The statistical deficit flagged only **1/8** plants, and the space-only clauses removed **0 bits** from the existing opening schedule census. Both gates failed. The Eye glyphs stayed unopened and no readable text appeared. [Correctness](../results/phasecert_2016_20261128/STAGE1.json) · [Pilot](../results/phasecert_2016_20261128/STAGE2.json) · [Eye gate](../results/phasecert_2016_20261128/STAGE3.json)

## What a match forces

A card's phase is its reader site plus its clock modulo 83. Pure advance keeps that sum constant. Equal phases at neighboring residues would place the two readers next to each other. In one body, the card must therefore move at a space from the earlier read up to, but excluding, the later read. Across bodies, it must move before at least one read. Common space updates before the earlier read cancel in the following sense. There must be a prior clock where only one body spaces and that update moves the card, or a space moving the card in the interval between reads in the later body. This follows by tracking the two trajectories together until the earlier read. The shared reset deck and clock are essential. [Frozen proof and rules](../results/phasecert_2016_20261128/PROTOCOL.md)

All **407** clauses from four separated known-key sheets had a physical witness, including **19** within-body and **147** wrapped clauses. Four zero-double sheets with unrestricted readers falsified **8/441** reset-wide and **10/441** stronger clauses. An independent exhaustive check covered **24,000** five-card keys. All **73,800** clauses under separated readers passed, while **90,000/144,000** stronger clauses failed under adjacent readers. The toy census also matched brute force on **40,960** schedule assignments. [Correctness receipt](../results/phasecert_2016_20261128/STAGE1.json)

## Matched pilot

Count equal pairs across different bodies at cyclic offsets ±1. Keep only the lowest body index for each shared opening cell. The primary first 40 clocks have **1,555** eligible pairs, and the whole sheet has **9,251**. Each sheet has **399** zero-double shuffles preserving per-body counts, the opening tree and both ends of the 246 repaired copy pairs. The closest earlier screen, step 1782, used six fork-local clocks and suffix relabels. It called **77/240** relabelled nulls small. Step 1961 counted distinct glyphs at actual gap one. The other audited steps used wider lag bands, same-clock ties or within-body lag profiles. [Ledger and protocol](../results/phasecert_2016_20261128/PROTOCOL.md) · [Step 1782](DIVOFF_20261125.md) · [Step 1961](MARKEDCARDS_20261128.md)

| Eight sheets per arm | Early mean hits / null mean | Early flags | All-clock flags | Median bits removed at 12 / 24 |
| --- | ---: | ---: | ---: | ---: |
| Separated Separator16 | 12.63 / 17.55 | 1/8 | 0/8 | 0 / 0 |
| W4 | 13.00 / 18.08 | 2/8 | 0/8 | 0 / 0 |
| Matched glyph shuffle | 18.88 / 17.50 | 0/8 | 0/8 | 0 / 0 |
| Unrestricted Separator16 | 14.38 / 18.89 | 2/8 | 2/8 | 0 / 0 |

Gate A required at least six early flags on plants and at most one in each control at the .05 lower tail. Gate B required all eight truths to survive and a 24-clock median gain of at least three bits. All eight truths survived both depths and all **850** plant clauses had physical witnesses. Every before/after opening count was positive and identical. At these depths only actual gap one fits. Step 1967 already disallows an equal next-clock read when both bodies share the same anchor and the later body has kept advancing. The projected clause encodes that same restriction. The full physical clauses still constrain which cards a move must carry. No Eye certificate file was produced. [Per-sheet counts](../results/phasecert_2016_20261128/STAGE2.json) · [Step 1967 proof](../results/opensched_1967_20261128/PROOF.md)

The freeze was pushed before any draw. The correctness and pilot packets occupy **2.1 MiB** together and are retained with hashes and replay commands. The initial file discovery listed result filenames broadly. Subsequent reads used exact allowlisted paths. [Freeze](../results/phasecert_2016_20261128/FREEZE.json) · [Replay](../results/phasecert_2016_20261128/REPRODUCE.md)
