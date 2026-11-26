# Eye row seams and reading order · Step 1824

**The Eye copy windows and opening forks do not cluster at physical row seams.** Only 1 of 72 copy ends or starts landed on a seam, and 5 were within one glyph. None of the five shared-opening forks landed exactly on a seam. The deepest fork, at body position 24, was one glyph before the first seam in all three messages that share it. The smallest exact upper-tail p-value was 15/26 (0.577), so the alternate-order pilot and Eye counts stayed closed. Lanes 1 and 2 should use the standard glyph order. No readable text appeared. [Counts and nulls](../results/rowlayout_1824_20261126/STAGE1.json) · [Stage 2 decision](../results/rowlayout_1824_20261126/STAGE2.json)

## Layout and controls

The ledger check found no earlier seam-alignment test. A70 and A27 scored other scans for readability. Step 1228 used row geometry in proposed encoders, and A84 tested row checksums. An independent reader split the committed layout at each row delimiter and took alternating triangles across each pair of staggered rows. Its 3,108 individual eyes gave 1,036 trigrams including nine framing glyphs. All 1,027 body glyphs and all full-message trigram coordinates matched the canonical files. Every trigram uses both rows of its pair, so only 34 of the 77 boundaries between adjacent physical rows fall between glyphs. The draft reader's first check caught an indexing error in how it traversed three-column blocks. The corrected reader covers each eye exactly once. [Rebuild](../results/rowlayout_1824_20261126/STAGE0.json) · [Physical row and pair indices by message](../results/rowlayout_1824_20261126/LAYOUT.json)

The frozen test used the 18 original S3 windows carried through steps 1246 and 1267, with zero trim and half-open starts and ends. The 72 boundary occurrences include each side of each window. The five shared-opening forks were counted once per node of the opening tree. Two practice decks each planted two known copies. The unchanged Core751 detector returned all four windows and all 16 boundaries exactly, with no extra windows in those decks. [Frozen protocol](../results/rowlayout_1824_20261126/FREEZE.json) · [Practice replay](../results/rowlayout_1824_20261126/PRACTICE.json) · [Observed boundaries](../results/rowlayout_1824_20261126/BOUNDARIES.json)

## Seam counts

The copy null kept each side's message and length, the original opening tree and the historical detector's opening cutoff. A second copy null shifted overlapping or touching windows together within each message. The fork null shifted the entire tree together over the 26 possible row-pair phases, preserving its lengths and branches. Each null used 10,000 draws. Exact upper-tail p-values include ties. The intervals below are the central 95% of the sampled counts.

| Boundary occurrences | Distance | Observed | Null interval | Exact p | Draw-based p |
| --- | --- | ---: | ---: | ---: | ---: |
| Copy starts and ends | On seam | 1/72 | 0–7 | 0.948394 | 0.946505 |
| Copy starts and ends | Within one glyph | 5/72 | 3–15 | 0.922502 | 0.925207 |
| Copy starts and ends, overlap-preserving null | On seam | 1/72 | 0–8 | 0.868171 | 0.873313 |
| Copy starts and ends, overlap-preserving null | Within one glyph | 5/72 | 2–18 | 0.793730 | 0.795420 |
| Opening forks | On seam | 0/5 | 0–1 | 1.000000 | 1.000000 |
| Opening forks | Within one glyph | 1/5 | 0–1 | 0.576923 | 0.581942 |

A second calculation reproduced all 34 seams, the counts and the six exact tails. The exact null intervals are the same except for the overlap-preserving one-glyph interval, which is 1–18. This result supports keeping the current order for frozen runs. It leaves open whether an alternate order could lengthen copies for reasons unrelated to seams. [Independent check](../results/rowlayout_1824_20261126/VERIFY.json)

Started at 08:37:39 UTC with 121 GiB free. The successful measurement and replay used 2.26 CPU seconds including the practice detector build. The temporary build was removed after verification. Replay the retained receipts with `python3 -B scripts/rl1824_verify.py --read-only`. [Clock and checkpoints](../results/rowlayout_1824_20261126/CLOCK.jsonl)
