# Shared-move opening consistency · Step 2112

**Stage 1 missed the power bar.** Three opened Separator16 plants capped at 300 CPU seconds each, so at most **7/10** could reach a complete shared-state witness under any allowed budget. Both completed matched shuffles also capped. Stage 2 drew zero sheets, Stage 3 never read the Eye transcription, and no new readable text appeared. [Calibration and cost curve](../results/sharedmove_2112_20261130/STAGE1.json)

## Checks and model

The 2109 replay used the pinned library, lexicon and packets. Both opened plants and one matched shuffle reached clock 30. The other shuffle capped at clock 22, matching the archive. A fresh supplied-key Separator16 sheet from step 2034 re-encrypted all **1,027 cells across nine bodies** with **zero adjacent doubles**. [Replay](../results/sharedmove_2112_20261130/STAGE0.json)

The shared solver uses one reset permutation, unit advance, 27 separated reader sites and one space permutation whose support has size 8–16. It uses the 2109 word class of 1–12 letters per word and at least three spaces per body. The initial depth-first pass checks shared SAT propagation at word boundaries. The symbolic continuation covers the full word class and adds necessary transport clauses when a candidate fails physical replay. A complete witness must re-encrypt every opening. Exhaustion requires a solver contradiction.

Exhaustive enumeration agreed on **12 toys**, six keyed and six keyless, covering **355,344** pattern–bank–move combinations and **99** whole-sheet or prefix verdicts. All **10/10** archived true paths admitted their legal shared state, covering 1,610 true prefixes. The retained 2109 checks refuted **10/10** fixed planted paths on the paired shuffles. Those supplied-pattern checks did not enter the glyph-only calibration. [Toys](../results/sharedmove_2112_20261130/TOYS.json) · [Path audit](../results/sharedmove_2112_20261130/OPENED_AUDIT.json)

## Glyph-only calibration

| Opened case | Complete replay clocks | Outcome | Metered CPU s |
| --- | ---: | --- | ---: |
| P01 | 25 | CAPPED | 300.438 |
| P01 shuffle | 25 | CAPPED | 300.743 |
| P02 | 23 | CAPPED | 300.494 |
| P02 shuffle | 14 | CAPPED | 300.582 |
| P03 | 25 | CAPPED | 300.454 |

At **1, 5, 15, 30, 60, 120, 180 and 300 CPU seconds**, the five completed trials give zero witnesses and zero exhaustive refutations. The three plant caps made the 8/10 bar impossible, so the worker stopped during the next shuffle and left 15 sheets unscored. No budget was selected. Completed trials used **1,502.711 CPU seconds**. Totals include the last solver poll and teardown, which can carry them slightly past the 300-second decision cap. [Stage 2](../results/sharedmove_2112_20261130/STAGE2.json) · [Stage 3](../results/sharedmove_2112_20261130/STAGE3.json)

The run began at **03:40:24 UTC** and reached research closeout after **2,371.798 awake seconds**. The frozen build, fresh known-key fixture and development checkpoints occupy **71,978 bytes** in ignored storage. The opened calibration sheets remain in their pinned 2109 locations. `keydeckjob_2091` was still running at closeout. [Build](../results/sharedmove_2112_20261130/BUILD.json) · [Retained files](../results/sharedmove_2112_20261130/CLOSEOUT.json) · [Long-job status](../results/sharedmove_2112_20261130/LONG_JOB.json) · [Reproduction](../results/sharedmove_2112_20261130/REPRODUCE.md)

NEXT: Test whether assigning space positions before building transport lets a compressed shared-move solver exhaust matched opening shuffles within budget.
