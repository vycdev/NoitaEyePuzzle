# Step 1253 — lane 2 pending rows

The exact first-hit solver passed its correctness checks, but certified 0/2 fresh practice cases even with the whole text, card names and shared shuffle supplied.
Both searches capped, so the ladder stops; no new readable text appeared and the full-family known-letter minimum remains unestablished.

|Tier 1 hypothesis|Test and expected observation|Result|Numerical evidence|
|---|---|---|---|
|SWAPFIND1253: failed endpoint paths can discover small per-letter changes with B supplied.|Exact first-divergence branches, frozen before fresh EN/FI s=2 pilots; expect legal full-message replay within 300s.|UNCLEAR; search capped, no family exclusion or recovery-gate credit.|0/2 certified; 298.217s, 298.200s; no cohort/null/wider/unknown-B runs.|
|SWAPFIND1253 semantic qualification.|Known-key replay, full reduced solution-set equality, injected ciphertext faults.|PASS; semantics only.|10,270 characters; 19 exhaustive sets/11,850 keys; 2/2 faults rejected.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1253|Exact first-hit discovery v1|83 cards/A27, U_a=B∘T_a, support≤2; B supplied (more given than family allows), whole text and card names supplied.|Not established: all 98–136 letters/body (1,027 total) fail.|300s/pilot; 600s cohort not reached.|

Report: [SWAPFIND](../SWAPFIND_20261110.md). Receipts: `results/swapfind_1253_20261110/`. No shared ledger/map changes, Eye input, new SIGNAL or gate credit.

NEXT: Add sound multi-endpoint support propagation to first-hit discovery with B supplied at s=2, proving it against reduced exhaustive sets before fresh pilots.
