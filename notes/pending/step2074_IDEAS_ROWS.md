# Step 2074 · Tier 1 handoff

One Finnish practice sheet read all nine messages exactly on its first set of short descents. Only one of four sheets met the agreement rule, so the baseline comparison, site screen, fresh gate and longer trajectories stayed closed.

| Step / tier | Question | Check | Result |
| --- | --- | --- | --- |
| 2074 / 1 / replay checks | Does the consensus wrapper preserve the frozen deck repair in single-run mode? | Rebuild the step 2046 score and br2061-v1. Two known-key round trips and two archived K runs with one finisher and no restarts. | **PASS.** Both hashes match, both known decks score zero and recover 1,027/1,027, both archived outputs match after masking CPU fields. No exact repeat in the ledger review. [Receipt](../../results/consensusrepair_2074_20261129/STAGE0.json) |
| 2074 / 1 / consensus agreement | Does agreement across short runs identify correct cards on 48-card scrambles with the move and site supplied? | Four archived development sheets, four 15 CPU s K slices per sheet. Compare agreement among the top three finishers with disagreeing slots. Require at least 85% correct and a 15-point gap on 3/4. | **STOP, 1/4.** Agreed 24/28, 39/49, 83/83, 26/51, versus disagreement 28/55, 14/34, empty, 2/32. The third practice sheet read exactly before any restart. The stop closed 1b, 1c, P18 and Stage 3. [Report](../CONSENSUSREPAIR_20261129.md) |

| Date | Step | Solver and family version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2074 | cr2074-v1 with br2061-v1 K, Separator16 | 0 | 1/4 agreement passes, 1/4 exact nine-body practice reads, no fresh gate | 204.481 pilot CPU s, 22.880 CPU s for successful preflight, two workers |
