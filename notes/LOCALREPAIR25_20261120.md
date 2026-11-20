# LOCALREPAIR25 · Step 1517 · November 20, 2026

**Local repair did not improve EN1.** The six starting texts and the full 213-text pool both topped out at 1,000 of 1,027 letters. One full window pass produced zero certified alternatives. The repaired union therefore also topped out at 1,000, and frozen C1 abstained. No readable synthetic text appeared. [Output seal](../results/localrepair25_1517_20261120/PILOT_OUTPUTS.json) · [Grade](../results/localrepair25_1517_20261120/PILOT_GRADE.json)

| Step | Law | Readers | Cards | Known | Development result | Budgets |
| --- | --- | --- | ---: | --- | --- | --- |
| 1517 | L1249 | From family F, withheld | 29 | 2/5, 410/1,027 | EN1 pilot stopped at 1,000/1,027, C1 abstained | 1,800 awake s per layout, 11 s and up to 8 alternatives per window, two workers, 4 GiB per child |

The repair wrapper used the guarded E+P exact encoder on EN1's retained `stride-15` layout. It took the six best C1-ranked certificates and solved each query with every hidden letter outside the window fixed. The seeds, windows and acceptance used the archived pool and frozen C1 scores. The pool and C1 decision were sealed before the evaluator regenerated and verified EN1's committed synthetic answer. Stage 0 matched brute force on 64 queries across sixteen seven-card toys. The full-size control re-encrypted all nine messages exactly, accepted its supplied key with a 48-letter window open, and rejected a legal wrong row that matched all 410 known reads. [Design](../results/localrepair25_1517_20261120/DESIGN.json) · [Correctness](../results/localrepair25_1517_20261120/STAGE0.json)

All 156 queries hit their 11-second caps, including 120 contiguous 48-letter windows and 36 scattered 60-letter windows. After the seal, counting errors outside each window showed that 46 queries could have exceeded 1,000 and 38 could have cleared 1,007 if the free letters were unconstrained. The highest such ceiling was 1,025. Exact feasibility in those windows remained unresolved. The search produced no certified neighbour for C1 to compare. [Window diagnosis](../results/localrepair25_1517_20261120/PILOT_DIAGNOSIS.json)

The stop rule gated EN0's two layouts, the 1512 Finnish no-harm cases, 30-card FI1, both truth-removed views and the shuffle. The archived step 1512 shuffle was silent. This run sealed no fresh panel and used synthetic puzzles only. The run started at 12:45:33 UTC with 26.51 GiB free. The pilot worker used 1,748.43 awake seconds and peaked at 1.27 GiB RSS. All five workers were reaped. A clock field mismatch was corrected before the first worker launched. [Resource audit](../results/localrepair25_1517_20261120/CLOSEOUT.json) · [Reproduction](../results/localrepair25_1517_20261120/REPRODUCE.md)

NEXT: Compile EN1's fixed outside-window emissions into the exact puzzle formula and measure time to the first certified neighbour under the same layout budget.
