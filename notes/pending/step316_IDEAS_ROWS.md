# Step 316 — lane 5 Tier 1 handoff

The four original N9 misses classify as three NOISE and one DISCOVERY under the frozen seed rule, but all three noise-labelled cases still miss 98% after pooling and no exact N9 information limit is established. V3 failed a conditional-action correctness control (4 classes/13 leaves became 3/12), so the explicit stop rule withheld N7 validation and both fresh gates; no readable text or Eye input appeared.

| ID | Tier | Idea / scope | Test and result | Verdict | Detail |
|---|---|---|---|---|---|
| S316-1 | 1 | N9/L476 v2 Monte Carlo versus information diagnostic | 30/72 requested N9 runs plus4 N7 controls within75min; all18 packets once and all4 original misses four times. 289100001/003/005 NOISE; 289100007 DISCOVERY. N7 exact TV0 and spread control pass. 42 replications time-blocked. | UNCLEAR; no information-limit proof or cipher SIGNAL | notes/CIPHERTEXT_ONLY_N9_V3_20261029.md; results/ciphertext_only_n9_v3_20261029/STAGE1.json |
| S316-2 | 1 | Pooled four-seed selection; endpoint-constrained ordering and conflict backjumping | 16 supplied-key/corruption/wrong-key controls pass. Conditional exhaustive check64pass/1fail: perturbed316100002, mode1 loses1class/1leaf (4/13 to3/12). Frozen failed code retained; suspected dropped endpoint-rejection reasons. | FAILED CONTROL; v3 invalid; no recovery credit | results/ciphertext_only_n9_v3_20261029/CONDITIONAL_ACTION_CHECK.json |
| S316-3 | 1 | Fresh N9 v3 dev gate and conditional sealed rung | NOT RUN: task’s explicit any-control-failure stop. No316200000/316300000 input generated; N7 8/8 validation and007 repair probe also withheld. | NOT RUN; rule-blocked, no new null claim, no Eye run | results/ciphertext_only_n9_v3_20261029/STAGE2.json |

NEXT: Repair endpoint-rejection reason retention in the conditional backjump proof and independently reproduce exact v2 class masses before retrying N7/N9.
