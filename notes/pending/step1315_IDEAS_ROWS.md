# Step 1315 — pending lane 1 ledger fold

The frozen 43-card pilot with 75% known certifies 0/3 EN schedules after 2400 s each, while the FI control recovers all 1027 synthetic characters and 43 names in 1200 s. Gap reductions 7.81%/0%/0% trigger PLATEAU, so no fresh plants, nulls or long-job request are produced; owner-gate and 83-card credit remain 0.

|Date|Step / tier|Hypothesis / test|Result / evidence|
|---|---|---|---|
|2026-11-11|1315 / Tier 1 synthetic performance|TCTIME43: restarts/time rescue unknown names at 43 cards, supplied readers, 75% known|PLATEAU: EN 0/3 schedules at 2×1200 s; FI 1/1 at 1200 s. EN correct 791/795/792, names 30/33/32, gaps 11559.86/12492.97/12164.32; FI 1027/1027, 43/43, gap 0, exact replay. Gap reductions 7.81%/0%/0%. [report](notes/TCTIME43_20261111.md).|
|2026-11-11|TRACKED_NUMBER1315|1283 annealer / L1249 A27, 43 cards, names unknown, 766/1027 supplied (75% per-message floor)|Reused-dev pilot only: EN 0/3, FI 1/1. Budget 2400 s per EN seed, 1200 s FI; 1 worker. Fresh 0/0; prior 43 FI/29 bilingual frontier unchanged; no owner-gate or 83-card credit.|
|2026-11-11|1315 / Tier 1 mechanism/control|Supplied-key and historical replay; initialization diagnostics|Stage 0 PASS: 2 native/physical round trips, 2054 characters; 1292 EN 789/30 and FI 1027/43 reproduce with scores; 45 s child checkpoint. EN initializations 8–11 identities versus 1 true, 11–13 exact action rows/27; all 8 timed children reaped. No causal ablation. Stage 2 not admitted; tctime43_1315 not requested/accepted; fresh-answer hash NA.|

Receipts: results/tctime43_1315_20261111/. No Eye read/hash/fit, private fixture/historical Eye answers, other job clone/process intervention, settings changes, installation or external posting; shared ledgers left to lane 1.

NEXT: Test prefix initialization with fewer identity moves against the unchanged initializer on fresh 43-card EN/FI plants with 75% known, keeping the annealer and exact certifier fixed.
