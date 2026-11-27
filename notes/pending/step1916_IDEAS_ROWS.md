# Step 1916 · Reset-supplied W4 split

FA-480 still reached the search limit after the solver was given the starting deck and every position each letter changes. That stopped the frequent-versus-rare split and the position-inference test before either ran.

| Step / tier | Hypothesis and test | Result |
| --- | --- | --- |
| 1916-P / 1 | Fix each row's true changed sites with the reset supplied, then search the remaining permutations in the frozen circuit. | UNCLEAR. FA-480 capped at 299.025 solver CPU s with 27/27 row support recall and no model. The planted key replayed 1,027 letters. The FA-360, FB-360, random-reset and shuffle trials stayed behind the FA-480 stop. [Oracle decision](../../results/resetsite_1916_20261127/rs1916_STAGE1.json) |
| 1916-H / 1 | Compare position choice for the 13 most frequent and 14 least frequent letters in separate FA-360 oracle arms. | GATE CLOSED. FA-480 capped with all changed positions supplied. [Oracle freeze](../../results/resetsite_1916_20261127/rs1916_ORACLE_FREEZE.json) |
| 1916-INFER / 1 | Infer position candidates from replay mismatches and test full replay with the known reset. | GATE CLOSED before build and frozen run. [Stage 2](../../results/resetsite_1916_20261127/rs1916_STAGE2.json) · [Stage 3](../../results/resetsite_1916_20261127/rs1916_STAGE3.json) |
| 1916-TRACKED / 1 | Find the lowest supply that reads on three of four decks with clean controls. | FLOOR UNESTABLISHED. Opened feasibility only, 0/1 at 480 and no 360 attempts. [Tracked result](../../results/resetsite_1916_20261127/rs1916_TRACKED_ROW.json) |
