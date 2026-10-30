# Step638 Tier1 handoff

No readable text appeared. The single frozen Eye reading gave A/B/F=81/47/3, primary DICE24:K0 LR0.900943 and UNINFORMATIVE after a passing synthetic power gate.

| Hypothesis | Expected observation and test | Result | Numerical line |
|---|---|---|---|
| Disjoint passage support separates DICE24 from K0 on the Eye | Frozen F bins with J5-conditioned, equal-language LR; power gate before one Eye read | NOTHING: UNINFORMATIVE, no family-weight change | Pilot p=2.01748e-5; R0 n=180/125; heldout rates=.764137/.655769; Eye81/47/3; LR R0/R1/R2/EN/FI=.900943/.854453/.706755/.719298/1.064; B*=18, zero key bits |
| Source-aware S2 for regular product registers | Exact source-path identity/return/unequal-reader decomposition and small exhaustive checks | UNCLEAR as a predictor; exact decomposition passes, block size alone is insufficient | 39,168 exhaustive rewards; all1408 main register packets agree; DICE S2mean63.0508 |

Report: [DISJOINT_COMPONENT_EYE_READING_20261030](../DISJOINT_COMPONENT_EYE_READING_20261030.md). NEXT: Validate a source-aware synthetic filter that retains more strictly guaranteed passage edges while keeping accidental cross-block bridges rare.
