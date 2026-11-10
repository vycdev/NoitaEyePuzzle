# Step 1278 — TCROWS, lane 2

The row-only solver recovers all ten synthetic three-free-row controls and agrees with exhaustive six-card checks, but full-size completion remains untested. Exact global prefix-row certification caps on b(3) after 1186.27s, so FI completion, EN prefix, fresh rungs and the shuffled null are not run; no readable Eye text or recovery-gate credit appears.

|Tier|Hypothesis / expected observation|Test|Result / numerical scope|Evidence|
|---|---|---|---|---|
|1|Hard-fixed prefix-implied rows leave a small exact suffix-completion puzzle.|Pinned1245 free-row encoding and literal card-provenance decoder; exact single-row alternatives against the prefix.|UNCLEAR: Stage0 row partition incomplete, 83/1522 queried rows classified (identity only); 2158/2,241 total UNKNOWN; first b(3) query capped after 2,008 rounds / 26,563,936 decisions. FI completion NOT_RUN; no family exclusion.|[Report](../TCROWS_20261110.md); results/tcrows_1278_20261110/ROW_PROOFS.json|
|1|A row-only decoder preserves hard facts and agrees with finite exhaustive puzzles.|10 roundtrips,10 three-row completions,two wrong-fixed faults,66 legal six-card keys and12 prefix row classes.|PASS:10/10 roundtrips /10,270 chars;10/10 exact completions;both faults UNSAT;finite text/row sets agree. Initial180s helper cap9/10 preserved; final full suite6.65s. Supplied near-complete-key controls only.|results/tcrows_1278_20261110/STAGE0_CONTROLS.json; HELPER_HISTORY.json|

Tracked-number row: TCROWS1278 | 1249 narrow identity/3-cycle/two swaps; names supplied; k=26 | lowest passing known-letter rung UNESTABLISHED; fresh0 tested | development766/1027 known; counts[73,76,87,75,102,92,88,89,84] | classification1200s; gated prefix840s+completion900s unrun.

NEXT: Test conditional trace-preserving FI completion with witnessed prefix rows hard-fixed, explicitly making no global entailment claim.
