# Window-seeded space move · Step 2068

**The solver read 4/8 practice puzzles with the exact deck and 2/8 with sixteen wrong cards.** The sixteen-error rung needed five reads and the control comparison had to pass. P12 stayed closed. Stage 3 stayed closed.

| Date | Step | Solver and supplied pieces | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2068 | wm2068-v1, space site and copy ties, exact deck A or 16 unmarked errors B | 0 | A 4/8, B 2/8. P12 stayed closed. | 600 CPU s per pilot run, 7840.203 CPU s total, 2 workers, 12,600 awake s cap. |

Stage 0 matched every rebuilt binary to the archive, including em2064-v1 at `6b4c887a7` and br2061-v1 at `00432cfdf`. The archived score was 62 and the corrected and exhaustive scores were both 64. An exhaustive toy check matched all 45 neighboring scores. All 72 planted bodies independently re-encrypted, covering 8,216 characters. All 246 retained unequal-clock ties held on every sheet. The geometry uses trimmed spans inside the longer published windows. The standalone frozen repair and its embedded call also matched on the sixteen-error English read after removing only CPU timings. [Build and toy checks](../results/windowmove_2068_20261129/INTAKE_BUILD.json) · [Practice checks](../results/windowmove_2068_20261129/STAGE0.json)

The seed search traced mismatched tie endpoints backward through the candidate's space events and voted for edits that could bring them together. It ranked widths 8–16 by tied-site agreement and exact whole-message score S, which counts unexplained reads and space-rule penalties. Move edits kept widths in that bracket. One move edit alternated with 12 CPU-second calls to the frozen K24 deck repair across twelve ranked starts. Both rungs allowed repair to change the starting deck. Each final score is the lowest reached across its starts. A qualifying read needed all ties, exact replay of nine bodies and at least 1,007 named characters matching the plant. [Settings](../results/windowmove_2068_20261129/STAGE1_PLAN.json)

| Sheet / moved cards | A seed edits | A final S and wrong cards | A correct chars | B seed edits | B final S and wrong cards | B correct chars |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P-EN1 / 10 | 0 | 0 / 0 | 1027 | 21 | 363 / 64 | — |
| P-EN2 / 11 | 19 | 374 / 63 | — | 19 | 378 / 62 | — |
| G-EN1 / 12 | 0 | 0 / 0 | 1024 | 0 | 0 / 0 | 1024 |
| G-EN2 / 14 | 23 | 378 / 59 | — | 21 | 381 / 60 | — |
| P-FI1 / 14 | 26 | 364 / 60 | — | 24 | 361 / 64 | — |
| P-FI2 / 13 | 17 | 338 / 52 | — | 22 | 368 / 55 | — |
| G-FI1 / 12 | 0 | 0 / 0 | 1026 | 19 | 358 / 62 | — |
| G-FI2 / 10 | 0 | 0 / 0 | 1027 | 0 | 0 / 0 | 1027 |

Control seed edits against random medians were W4 20/21, shift-P-EN1 20/21, shift-P-FI1 24/24. The W4 seed also took 14 edits to the actual W4 space row against a random median of 16. The English shifted seed and W4 seed were closer than their random medians. The controls emitted 0 physical keys. [Sealed scores and comparisons](../results/windowmove_2068_20261129/STAGE1.json) · [W4 check](../results/windowmove_2068_20261129/CONTROL_AUDIT.json)

At sixteen errors, 6 failures had a primary seed more than eight edits away and 0 stalled after a seed within eight edits. Even the best of the twelve starting moves was at least 17 edits away on each seed failure. With the planted support and space clocks given for diagnosis, the copy ties alone forced all 10–14 active move edges on every exact-deck sheet and zero with sixteen unmarked errors. Adding up to four early space emissions per body made the ties contribute 0, 1, 0, 0, 0, 12, 12, 10 edges beyond those emissions alone on B, in sheet order. Using all space emissions forced every active edge on both rungs without the copy ties. The four-emission comparison was added after the full-emission check. [Per-sheet edge and replay proofs](../results/windowmove_2068_20261129/STAGE1B.json)

The UTC start was 2026-11-29T04:36:29Z. The pilot sealed after 6338.8 awake seconds. The retained files include the builds, sheet generator, public source copies, synthetic inputs, evaluator answers and final moves. The gated fresh sheets were never drawn. The run used published coordinates and synthetic glyphs. [Retention](../results/windowmove_2068_20261129/RETAINED.json) · [Reproduction](../results/windowmove_2068_20261129/REPRODUCE.md)

NEXT: Test whether opening paths and copy ties can recover reliable space clocks with sixteen unmarked wrong cards and the move support supplied.
