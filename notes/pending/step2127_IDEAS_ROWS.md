# Step 2127 · Tier 1 rows

The range checker left 62 of 95 near misses open and rejected every random bank crib. The checked ladder fell short on fresh sheets.

| Date | Step | Solver | Family and setting | Known cells per body | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-30 | 2127 | tt2127-v1 triage | Separator, move size 8–16 withheld | 30 | Development 14/20 wrongs refuted, 2/2 truths survive. Fresh 20/32 wrongs refuted, median 75.0%, 4/4 truths survive, 3/4 controls refuted. | 300 CPU s per case, two workers, 125.7 CPU s mean per wrong in the main, four measured awake hours maximum. [Tracked row](../../results/cribtriage_2127_20261130/TRACKED_ROW.json) |

| Step | Tier | Hypothesis | Test | Result |
| --- | ---: | --- | --- | --- |
| 2127 / 1 · Range survivors | 1 | Fork-preserving near misses remain after the fast range check. | Four new sheets and two opened sheets with five edit classes and matched random bank guesses. | **SUPPORTED on practice sheets.** 62/95 near misses stayed open. 12/12 bank cribs refuted. [Report](../CRIBTRIAGE_20261130.md) |
| 2127 / 2 · Checked proof triage | 1 | A short checked ladder refutes most surviving wrong openings while retaining true ones. | Prove over all nine sizes at 42, 68 and full depth, with a fixed-size fallback and independent LRAT checks. | **FRESH FAIL.** Development 14/20 wrongs refuted, 2/2 truths survive. Fresh 20/32 wrongs refuted, median 75.0%, 4/4 truths survive, 3/4 controls refuted. [Report](../CRIBTRIAGE_20261130.md) |
