# Where to add W4 practice letters · Step 1918

**No readable synthetic text appeared.** At 480 letters, gap filling and run extension tied the better random draw on FA and gained one row on FB. The required advantage was three rows on both decks.

Each cell gives replay-equivalent move rows recalled, log10 of the raw union product, and fixed reset slots after prefix propagation. The union receipt gives all 83 slot counts. A dash marks an arm that did not run.

| Supplied | Placement | FA | FB |
| ---: | --- | --- | --- |
| 360 | Original | 12/27 · 73.24 · 2 | 14/27 · 74.18 · 1 |
| 408 | R1 | 12/27 · 73.24 · 2 | — |
| 408 | R2 | 12/27 · 73.24 · 2 | — |
| 408 | G | — | — |
| 408 | O | 12/27 · 73.61 · 2 | — |
| 480 | R1 | 14/27 · 73.10 · 2 | 14/27 · 74.20 · 1 |
| 480 | R2 | 12/27 · 73.27 · 2 | 17/27 · 74.03 · 1 |
| 480 | G | 14/27 · 73.66 · 3 | 18/27 · 73.64 · 1 |
| 480 | O | — | — |

The FA +48 oracle recalled 12/27, against 12/27 and 12/27 for random placement. The oracle exposed 492 adjacent known pairs. The two random draws exposed 447 and 447. The required three-row lead against both draws failed, so the main comparison used only the +120 rung. [Pilot](../results/supplyshape_1918_20261127/sp1918_PILOT.json) · [Panel](../results/supplyshape_1918_20261127/sp1918_STAGE2.json)

At 480, the pair rule exposed 564 adjacent known pairs on FA and 592 on FB. The random draws exposed 473 and 470 on FA and 495 and 506 on FB.

## Read attempt

The frozen selection chose **R1 at 480 letters**. Recall uses the all-row union. The frozen reader uses arm A, which holds rows with more than four originally supplied unequal-glyph pairs. The 24-row recall bar governed whether to try a lower count. The shuffle changed 365 glyph cells and preserved the crib and the three proposer input digests. No solve ran below 480. [Decisions](../results/supplyshape_1918_20261127/sp1918_STAGE3.json)

| Case | Verdict | Correct | Solver CPU s used / allowed |
| --- | --- | ---: | ---: |
| FA | Keyless in arm A | — | 2.42 / 1200 |
| FB | Keyless in arm A | — | 1.17 / 1200 |
| shuffle | Keyless in arm A | — | 2.46 / 1200 |

## Reproduction and scope

Both 360-letter unions reproduced byte for byte, including all 27 menu sizes, and both known keys re-encrypted and decoded all 1,027 letters. The baseline sums were 18,486 and 21,049 options. The baseline cost 41.26 CPU seconds. [Baseline](../results/supplyshape_1918_20261127/sp1918_STAGE0.json)

Step 1900 is the closest ledger row. It reallocated the whole crib at a fixed count and lost the FB 480 read. Step 1890's oracle balanced row exposure and step 1891 counted adjacent pairs. Here the original 360 guesses remain fixed. Exact Eye window alignment left only 54 FA and 63 FB hidden positions in the matching geometry, so E was dropped on both rungs. The freeze reached origin at `88e16dbab7`. [Step 1900](SHORTMSG_20261127.md) · [Freeze](../results/supplyshape_1918_20261127/sp1918_STAGE1.json)

The opened practice run began at 10:52:46 UTC. Completed stage receipts account for 6,169.31 CPU seconds, including 6,117.50 for the recall cases and 6.04 inside the reader. The 1886 bundle supplied geometry for the alignment check. The study earns zero Eye recovery-gate credit. Cleanup removed 791 MiB of generated starts and weights and kept 239 MiB of packets, menus, assets and logs for replay. [Retention and regeneration](../results/supplyshape_1918_20261127/sp1918_CLOSEOUT.json)

The last proposal finished before a CPU accounting assertion interrupted the controller. Its saved output passed the frozen work and prefix checks and completed the union. The CPU total uses an elapsed-time bound for that case because the assertion prevented the controller from recording its final timing. [Continuation](../results/supplyshape_1918_20261127/sp1918_CPU_CONTINUATION.json)

NEXT: Compare reset-prefix extension against detached gap filling at the same added-letter count on fresh W4 practice decks.
