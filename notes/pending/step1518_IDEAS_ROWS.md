# Step 1518 · LOCALREPAIR25B

Compiling the fixed letters made the EN1 puzzle formulas smaller and both solvers finished all ten windows with zero certified neighbours. The repair pilot stopped at its entry gate, leaving the earlier EN1 best of 1,000 letters and C1 abstention as the latest graded result.

| Date | Step | Tier | Hypothesis and test | Verdict | Budget | Receipt |
| --- | ---: | ---: | --- | --- | --- | --- |
| 2026-11-20 | 1518 | 1 | Substituting outside letters into the L1249 formula preserves exact window completions. Compare against exhaustive seven-card text sets and a legal 29-card key and wrong-row control. | CORRECTNESS PASS. 64/64 exact text sets. Nine-message replay and supplied key SAT, legal wrong row UNSAT despite matching all 410 known reads. | 48-letter full-size window. | [Stage 0](../../results/localrepair25b_1518_20261120/STAGE0.json) |
| 2026-11-20 | 1518 | 1 | L1249, 29 cards, readers from F withheld, 2/5 known. Compiled EN1 windows should return at least 5/10 certified neighbours on paired positive controls. | NOTHING for timed repair. Compiled 0/10, legacy 0/10, clauses 4,195,913 to 3,009,281 median. All compiled controls left 25 move rows free. No readable text or fresh panel. | 120 awake s per query, two workers, 4 GiB each. | [Report](../LOCALREPAIR25B_20261120.md) |
