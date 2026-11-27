# Relabelling persistence across breaks · Step 1952

**The practice gate failed, so the Eye survival count is unmeasured.** Neither group separated at the planned seven-link sample size. Their central 90% predictive intervals were **50–100%** for advance-dominant laws and **63.3–88.0%** for per-letter laws. The AUC was **0.763**, below the **0.85** threshold. The same-opening controls yielded **0 links** across 960 replacement panels versus **201 links** in 120 related panels. The Eye input stayed sealed. No readable Eye text appeared. [Gate](../results/relabelpersist_1952_20261127/STAGE2.json)

| Move law | Links | Surviving / shared, raw gap 1–4 | Raw gap 5–8 | All short gaps | Seven-link 90% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| L1249 | 41 | 141/178 | 32/41 | 173/219 (79.0%) | 67.9–88.9% |
| W4 | 41 | 114/149 | 38/60 | 152/209 (72.7%) | 60.0–86.7% |
| Separator16 | 24 | 81/90 | 24/33 | 105/123 (85.4%) | 80.0–96.7% |
| Separator32 | 34 | 83/126 | 22/48 | 105/174 (60.3%) | 39.1–82.8% |
| Shared2-75 | 32 | 127/137 | 33/35 | 160/172 (93.0%) | 85.7–100% |
| Shared2-875 | 29 | 124/126 | 33/33 | 157/159 (98.7%) | 100–100% |

The frozen pilot used 20 fresh nine-message decks per law. Each source used the inherited opening tree and T(q) edits, with seven planted resumes across two triples and one pair. The detector kept the 1933 window guards, 24-glyph minimum and four-glyph end trim. It compared consecutive windows on the same offset from −6 through +6 when their raw windows had a positive gap and one relabelling could not span both trimmed flanks and the intervening cells. The statistic pooled survival over raw gaps of at most eight clocks, equivalent to 16 clocks between trimmed flanks. Predictions pooled seven distinct links with 20–30 shared glyphs. Five laws supplied 10,000 accepted subsamples each. Shared2-875 supplied 1,698 within the frozen attempt cap. Its degenerate interval applies to this sample and denominator band. [Freeze](../results/relabelpersist_1952_20261127/DISJOINT_FREEZE.json) · [Exact gap curves and predictive tables](../results/relabelpersist_1952_20261127/PREDICTIVE.json)

Intake reproduced two archived 1951 source draws and all 12 corresponding law summaries. The inherited recipe alone gave zero links across 72 decks. Planting explicit resumes exposed a boundary error in the first implementation. The trim gave 118 overlapping windows apparent gaps, with wrong survivor sets on 56 of those links. Requiring a real intervening clock gave **95/98** exact survivor sets on fresh validation decks and **197/201** on the pilot. Independently tracking card slots verified that pre-gap counterparts keep their image exactly when they finish in corresponding slots. This measures net relative disturbance, which allows movements to cancel. [Intake](../results/relabelpersist_1952_20261127/STAGE0.json) · [Boundary audit](../results/relabelpersist_1952_20261127/PLANTED_STAGE1.json) · [Fresh validation](../results/relabelpersist_1952_20261127/DISJOINT_STAGE1.json)

The awake clock started at **20:07:03 UTC**. The pilot checkpoint was **638.693 awake seconds** after start. Intake, validation and pilot used **156.848 CPU seconds**. The frozen detector, seeds, per-link counts and predictive tables are retained. The task generated no bulk scratch. [Seeds](../results/relabelpersist_1952_20261127/DISJOINT_SEEDS.json) · [Closeout](../results/relabelpersist_1952_20261127/CLOSEOUT.json)

NEXT: On fresh practice decks, test whether exact planted gap boundaries and full deck permutations can separate the move-law groups before testing another glyph-only statistic.
