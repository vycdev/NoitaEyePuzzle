# Step 1387 — pending Tier 1 rows

BANKRETRO stopped at the mandatory input-pin check: all five original 1362 banks, five seed pools and 50 saved builder components are missing from the allowed lane-3 bulk directories, although all five answer-free puzzle packets match their 1372 hashes. No recovery or null result was measured, no readable text appeared, and no fresh-gate handoff was written.

|Date|Step|Tier|Idea / scope|Status|Evidence|
|---|---|---|---|---|---|
|2026-11-17|1387|1|BANKRETRO: input-only repair + 1381 probing + 1385 arm A on the opened 1372 builder-made banks|BLOCKED: Stage 0(e), missing exact historical banks; no solver conclusion, gate credit or Eye run|[Report](../BANKRETRO_20261117.md); [input audit](../../results/bankretro_1387_20261117/INPUT_AUDIT.json)|

|Date|Step|Solver|Model / information|Known fraction|Dev result on builder-made banks|Decode budget|
|---|---|---|---|---|---|---|
|2026-11-17|1387|Input-only repair + root probing + frequency arm A; acceptance rule unselected|L1249, names unknown, 29 cards|3/8|UNMEASURED: 0/4 attempted; gate_null unmeasured; missing pinned bank inputs|1,200 s per decode planned; 0 s executed|

NEXT: Restore and hash-verify the five original 1362 banks from their archived builder outputs, then rerun BANKRETRO on these same opened dev cases.
