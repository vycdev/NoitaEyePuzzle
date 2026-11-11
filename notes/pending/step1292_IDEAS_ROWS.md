# Step 1292 — pending lane 1 ledger fold

At 75% known, the unchanged 1283 decoder passes Finnish at 43 cards but fails English at 43 and both languages at 59; whole text passes both languages at 43 and Finnish at 59, while English at 59 still fails. Failed selections are invalid projections below the true-key objective, matched nulls return 0/2 legal decodes, fresh validation is ineligible (0/0), and no Eye input or new cipher SIGNAL is involved.

|Date|Step / tier|Family / solver|Result|Evidence|
|---|---|---|---|---|
|2026-11-11|1292 / Tier 1 synthetic performance|L1249 A27, unchanged 1283 annealer + exact rounding, unknown names, 75% supplied prefixes|FI 43 PASS 1027/1027, 43/43 names; EN 43 FAIL 789/1027, 30/43; EN 59 FAIL 784/1027, 27/59; FI 59 FAIL 802/1027, 23/59. All failures invalid; true keys score higher. 83-card recovery untested by stop rule.|notes/TCDECK_20261111.md; results/tcdeck_1292_20261111/SUMMARY.json|
|2026-11-11|1292 / Tier 1 mechanism/control|Same solver, whole text supplied; bank/initializer audit|43 EN/FI certified, 43/43 names; 59 EN capped (28/59 names), FI certified 59/59. At 59 the rounded EN/FI moves contain 27/25 identities (planted 1); no-double identity-forbidden unknown rows: 25/11/0 at 29/43/59. 0/2 legal nulls; fresh 0/0 ineligible; owner credit 0.|DECK_STRUCTURE.json; KEY_DIAGNOSTICS.json; AUDIT.json in the same receipt directory|

|Tracked number|Value|Whole-text result at failing sizes|Frozen budget|
|---|---|---|---|
|Largest 75%-known deck, names unknown|43 FI only; EN 29 and bilingual 29 (1283 EN prior + FI replay)|43 EN/FI PASS; 59 EN FAIL / FI PASS|1,200 s inclusive/call; 2 workers|

NEXT: Run supplied-name and supplied-move controls on fresh 59-card whole-text plants to isolate the joint-search bottleneck.
