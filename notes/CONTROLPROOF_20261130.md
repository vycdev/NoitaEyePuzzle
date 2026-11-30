# Control proofs for 30-cell Separator cribs

**The control pilot failed.** The inverse-glyph engine proved all nine
tree-shuffle sizes keyless in **115.09 CPU seconds**. It proved W4 sizes
**8–12** keyless in a **2,380.38 CPU-second** sheet run. W4 sizes 13–16 remain
open, so P37 stayed gated. The only readable text was the exact replay of
an already opened synthetic plant. [Pilot receipts](../results/controlproof_2106_20261130/STAGE2.json)

## Control results

K means a separately checked keylessness proof for that size. U means open.
Times include formula construction, search and checking.

| Move size | W4 new | W4 js2005-v1 | Tree new | Tree js2005-v1 |
| ---: | ---: | ---: | ---: | ---: |
| 8 | K 16.23 | K 38.78 | K 9.70 | K 22.44 |
| 9 | K 36.74 | K 171.52 | K 10.38 | K 25.29 |
| 10 | K 62.42 | K 381.15 | K 11.31 | K 40.43 |
| 11 | K 109.73 | U 451.32 | K 11.28 | K 82.38 |
| 12 | K 218.12 | U 451.28 | K 12.22 | K 341.13 |
| 13 | U 482.92 | U 272.94 | K 12.87 | K 409.36 |
| 14 | U 497.33 | U 210.75 | K 12.85 | U 575.43 |
| 15 | U 490.17 | U 210.74 | K 17.16 | U 451.20 |
| 16 | U 466.72 | U 210.72 | K 17.32 | U 451.31 |
| **Total CPU s** | **2,380.38** | **2,399.20** | **115.09** | **2,398.96** |

W4 proof cost rose 13.4-fold from size 8 to 12. At size 13 the solver
reported UNSAT after 394.25 CPU seconds and the independent check timed out.
The cap cleanup discarded that unchecked trace. Search capped at 14–16.
A faster certificate check has a concrete target at size 13. The larger
sizes still need a solver contradiction or a legal witness. A finer CPU
sampling interval and 20-second reserve were applied after size 15. The
reported size-16 cost includes an eight-second charge for the interrupted
startup. [Cap adjustment](../results/controlproof_2106_20261130/CONTROL_CAP_ADJUSTMENT.json)

## Correctness and clock zero

**Clock-zero word reset HOLDS.** The two glyph files matched step 2101's
hashes. Its committed model returned infeasible in 21.46 CPU seconds using
all 1,036 observations and each body's first glyph at age zero. A second formulation supplied a
checked DRAT certificate. Total CPU was **43.84 seconds**. The exclusion
uses 1–12-letter words and a separated bank of 27 readers.
[Clock-zero receipt](../results/controlproof_2106_20261130/STAGE0B.json)

The frozen fixed and range models matched the archived pins. The EN2
replay reproduced the archived key and all 1,027 characters across nine
bodies. The planted deck and move matched in the normalized coordinates.
Three unused reader sites differed, and the original planted key was
also replayed. The corrected engine matched exhaustive enumeration on
24 toy sheets, with 14 keyed and 10 keyless verdicts.
[Builds](../results/controlproof_2106_20261130/BUILDS.json) · [EN2 replay](../results/controlproof_2106_20261130/ARCHIVE_REPLAY.json) · [Toys](../results/controlproof_2106_20261130/TOYS.json)

Truth safety passed on the eight opened sheets across all 72 size calls.
All eight true sizes stayed open, and 14 wrong sizes were certified
keyless. An early encoder allowed letter readers at the space site.
The corrected freeze forbids that alias. The early calls were retired
and charged against EN1's 300-second cap.
[Correction](../results/controlproof_2106_20261130/CORRECTION.json) · [Freeze](../results/controlproof_2106_20261130/PREREG.json) · [Safety receipts](../results/controlproof_2106_20261130/STAGE1.json)

The new model tracks inverse positions of crib glyphs through shared move
histories. It adds necessary short-interval constraints throughout the
suffix. If a candidate survives, a physical replay can add exact constraints
for mismatching glyphs. Every credited refutation ended in a checked
contradiction for its exact size. The tree-shuffle size-16 proof also checked
after reconstructing the CNF from the retained packet.

The measured clock started at 00:18:02 UTC and the receipt audit finished
after 5,932.5 awake seconds. The failed primary pilot stopped the optional
2097 controls and P37. Only the fixed clock-zero check used the Eye glyphs.
Kept 89.30 MB locally, including pinned builds, synthetic packets, checked
proofs and replay logs. [Retained artifacts](../results/controlproof_2106_20261130/RETAINED.json) · [Replay commands](../results/controlproof_2106_20261130/REPRODUCE.md)

NEXT: Benchmark a hinted proof and independent checker on W4 size 13 within the same combined CPU budget.
