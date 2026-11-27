# W4 copy-tie paired pilot · Step 1876

**Readable synthetic Finnish appeared in both FI0 arms. Copy ties fixed one wrong proposal row on one of three decks and produced no extra key.** Both Finnish arms found the same legal key, which recovered 1,023 of 1,027 letters and re-encrypted all nine messages exactly. Neither arm recovered the exact planted key. The tied arm missed both pilot bars, with one certified key and fewer wrong rows on one deck. [Paired grades](../results/copypilot_1876_20261126/cp1876_STAGE1.json) · [Untied grades](../results/copypilot_1876_20261126/cp1876_STAGE1_OPTIONAL.json)

## Paired trial

Each pair used the same ciphertext and supplied floor sites. All six arms completed the 19-start step 1791 schedule, including the joint prefix and continuation starts. The English shuffle preserved every detected window, every supplied and copied cell, and each message’s glyph counts. It changed 210 glyph positions and returned no key in 2,393.90 reader CPU seconds. Its proposal inputs matched those of tied EN0, so it reused those menus. [Inputs and shuffle](../results/copypilot_1876_20261126/cp1876_STAGE1_INPUTS.json) · [Sealed decisions](../results/copypilot_1876_20261126/cp1876_STAGE1_SEALED.json)

| Deck | Known letters U → T | Wrong rows U → T | Wrong → right | Proposal CPU s U / T | Reader CPU s U / T | Certified keys U / T |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| EN0 | 600 → 660 | 17 → 17 | — | 1,008.04 / 1,008.10 | 1,438.97 / 2,394.13 | 0 / 0 |
| EN1 | 600 → 668 | 5 → 4 | Row 9 | 1,002.19 / 1,002.37 | 1,439.18 / 2,394.55 | 0 / 0 |
| FI0 | 600 → 647 | 6 → 6 | — | 972.32 / 978.76 | 371.46 / 377.22 | 1 / 1 |

The counts below give original supplied and copied occurrences at the positions where each wrong row acts before the next glyph. The row receipt also records transitions with both letters known and separates rows the planted text uses. Row 9 on EN1 had four supplied uses and zero copied uses. No deck gained a newly wrong row. [Per-row exposure](../results/copypilot_1876_20261126/cp1876_ROW_EXPOSURE.json)

- EN0 — 1 (5/0), 3 (25/6), 5 (12/0), 6 (15/3), 9 (0/0), 10 (9/0), 11 (15/0), 12 (8/3), 15 (5/0), 16 (6/0), 17 (22/2), 18 (30/3), 20 (4/0), 21 (2/3), 23 (6/0), 24 (7/2), 25 (0/0).
- EN1 — 9 (4/0), 16 (1/0), 21 (4/0), 23 (0/0), 25 (1/0).
- FI0 — 1, 2, 5, 6, 16 and 22 each had 0/0. Row 2 acts in the hidden text.

The 175 copied letters were all correct. They extended the contiguous proposal input by 0, 4 and 6 cells and added zero distinct adjacent letter-pair constraints. The original proposal scores and the reader’s prefix heuristic use contiguous input. The exact reader and physical replay check the whole crib. A prefix adapter for the heuristic reached origin before any reader ran. The tied and shuffle allowance was 2,400 CPU seconds each. With 4,374 CPU seconds left after the primary reads, the optional untied batch used a 1,446-second cap under the actual awake deadline. Both adjustments were recorded before their reader calls. [Frozen settings](../results/copypilot_1876_20261126/cp1876_PROTOCOL.json) · [Reader adapter](../results/copypilot_1876_20261126/cp1876_READER_WIRING.json) · [Untied scheduling](../results/copypilot_1876_20261126/cp1876_UNTIED_WIRING.json)

## Ciphertext-only allocation

The frozen greedy rule starts from 12 allocations and redistributes each pair of prefix lengths to increase the number of distinct unsupplied positions reached by a supplied twin. It retains at least one prefix letter per message. The range covers differences against 20 independent step 1873 allocations per deck at each quota. [Allocation rule](../results/copypilot_1876_20261126/cp1876_ALLOCATION_RULE.json) · [Allocation grades](../results/copypilot_1876_20261126/cp1876_STAGE2.json)

| Supplied | Optimized copies EN0 / EN1 / FI0 | Random means EN0 / EN1 / FI0 | Mean gain | Gain range |
| ---: | ---: | ---: | ---: | ---: |
| 600 | 126 / 117 / 103 | 65.70 / 51.10 / 42.20 | +62.33 | +43 to +101 |
| 480 | 126 / 117 / 103 | 24.10 / 19.85 / 18.20 | +94.62 | +64 to +120 |

All 692 optimized copies and 4,423 random copies were correct. The 480-letter reader panel stayed gated by the pilot result. The checkpoint also had 69 awake minutes and 1,111 CPU seconds left, below both follow-up minima. [Follow-up disposition](../results/copypilot_1876_20261126/cp1876_STAGE3.json)

The clock started November 26 at 22:07:20 UTC. The known-key control replayed all 1,027 letters after verifying the nine packet and window digests, 119 code pins and 18 native assets. The run charged 16,889.10 CPU seconds and retained 574.5 MiB of packets, proposals, menus, traces and assets under `generated/copypilot_1876/`. The step 1873 files were read-only. All runs used synthetic inputs in lane 2 and earned zero owner recovery-gate credit. [Pins and replay](../results/copypilot_1876_20261126/cp1876_STAGE0.json) · [Retention](../results/copypilot_1876_20261126/cp1876_CLOSEOUT.json)

| UTC date | Step | Solver and sites | Known letters and result | Budget |
| --- | ---: | --- | --- | --- |
| 2026-11-26 | 1876 | 1791 W4, `wr1784@5abe84da8`, floor sites supplied | 600 untied and 660/668/647 tied. Each arm 1/3 certified keys, 0/3 exact planted keys. | 19 starts per arm, 2,400 tied and 1,446 untied reader CPU s per deck. 16,889.10 CPU s total. |

NEXT: Run a fresh paired 600-letter W4 trial with the frozen window-aware allocation and measure how much contiguous supply reaches the proposer.
