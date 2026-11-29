# First-space move inference · Step 2060

**The supplied-move reader recovered both new practice texts exactly. With the move hidden, the first-space inferrer and reader recovered 0/8 retained sheets and 0/2 development sheets.** Gate B passed at move sizes 12 and 14 in 11.623 and 38.087 CPU seconds. All nine bodies re-encrypted for each read. The pilot needed five exact retained reads to open P5. The fresh draws, four controls and Stage 3 rungs stayed gated. [Gate B](../results/moveinfer_2060_20261129/GATE_B.json) · [Pilot and output seal](../results/moveinfer_2060_20261129/STAGE1.json)

| Date | Step | Solver and version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2060 | mi2060-v1 with dh2054-diagnostic | 0 | 16 holes, space site supplied. Gate B 2/2 exact with the move supplied. Hidden-move pilot 0/8 retained and 0/2 dev. | 300 CPU s per Gate B sheet, 600 per pilot sheet, two workers |

The inferrer shared one reset completion and one bank of reader sites across nine bodies. It modeled all reads through each first space and up to the next space or 16 further reads. It sampled exact-size permutations from sizes 2–14, ranked the 512 distinct moves by how far one compatible deck and reader bank could read into the first 54 cells of each body, and learned required reader sites from failed continuations. The binder screened the first 64 ranks and gave deeper runs to candidates that reached more cells. The solver received glyphs, the masked deck and the space site, with zero known letters. The rebuilt reader hashes matched, and the retained English EN2 read reproduced in 10.508 CPU seconds versus 10.453 originally. On eleven 13–17 card toys, the first-space test agreed with 73,356 brute-force move and hole-filling checks. All 13 fully consistent toy moves survived the learned clauses. [Correctness](../results/moveinfer_2060_20261129/STAGE0.json) · [Freeze](../results/moveinfer_2060_20261129/FREEZE.json)

| Sheet | Size | True or replay-equivalent rank | Inference / binding CPU s | Same-size moves preserving the first word |
| --- | ---: | --- | ---: | ---: |
| Retained EN1 | 8 | Absent | 3.07 / 81.50 | 65,653,310,903,544 |
| Retained EN2 | 5 | Absent | 3.12 / 49.31 | 393,224,832 |
| Retained FI1 | 4 | Absent | 2.60 / 238.98 | 3,555,090 |
| Retained FI2 | 2 | Absent | 2.95 / 576.68 | 2,145 |
| P2 EN1 | 3 | Absent | 2.54 / 120.16 | 100,232 |
| P2 EN2 | 4 | Absent | 3.27 / 289.57 | 2,846,259 |
| P2 FI1 | 4 | Absent | 3.38 / 162.15 | 3,243 |
| P2 FI2 | 5 | Absent | 2.66 / 210.45 | 773,300 |
| New EN | 12 | Absent | 2.65 / 0.60 | 7.65 × 10²¹ |
| New FI | 14 | Absent | 5.32 / 444.98 | 4,890,480 |

**The wall was observing too little of the move.** The nine bodies exposed only 1–5 distinct source slots on the first read after a space. Through the following word, seven sheets still exposed zero moved edges. On every sheet, fixing the planted deck, reader bank and all destinations reached during the first word still left at least 2,145 legal permutations of the planted size that preserved those observations. Those alternatives concern the prefix. The pilot spent 31.568 CPU seconds inferring moves and 2,174.389 binding them. Its deepest strict replay reached 253 of 1,027 cells. The per-sheet receipt records the missed moves and the available evidence. [Failure diagnosis](../results/moveinfer_2060_20261129/STAGE2B.json)

The run started at 02:52:58 UTC on November 29 and sealed the pilot after 2,223.418 awake seconds. All inputs were synthetic. The frozen inferrer, two new development sheets and masks, retained-sheet packets, ranked lists and sealed transcripts were kept. They use about 12 MiB on disk. [Reproduction](../results/moveinfer_2060_20261129/REPRODUCE.md) · [Retained files](../results/moveinfer_2060_20261129/RETAINED.json)

NEXT: Infer the hidden move from the first three space transitions on the same 16-hole sheets and measure whether the true move enters the ranked list.
