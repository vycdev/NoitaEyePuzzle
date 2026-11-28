# Step 2006 · Tier 1 handoff

The coincidence search failed to rebuild any practice deck closely enough to try reading it. 3 of the four practice sheets beat the stronger optimized control, and no readable text appeared.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2006 advance and scoring oracle | 1 | Conjugating the coordinates removes the positive advance, and undisturbed glyph phases can identify the reset deck. | Exact frame and physical replay, transposition perturbations, and two coincidence objectives on eight known-key sheets. | **Gauge proved, objective oracle missed.** 1,910 toy replays, eight full-size sheets, and 72 distance checks passed. True capped scores were 59.8–69.7% of the best measured scores. [Oracle](../../results/deckchain_2006_20261128/STAGE0.json) |
| 2006 language-free deck pilot | 1 | Weighted phase coincidences recover a close enough starting deck without a crib or letter model. | Freeze and push dc2006-v1. Compare 300-CPU-second fits on four held-out plants and two matched controls, then apply the 16-transposition gate. | **NOTHING for this search.** 0/4 qualified, planted scores 2,827,980, 2,835,693, 2,859,240, 2,942,447, controls 2,795,685, 2,828,767, distances 73, 71, 67, 69. 1797.049 CPU s. [Report](../DECKCHAIN_20261128.md) |

| Date | Step | Solver and family | Known letters and supplied key | Chained reads | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 2006 | dc2006-v1 + dr2003-v1 (gated), Separator16 | 0, deck and advance withheld | 0/4 observed, 0 reader attempts | 300 CPU s for deck search, 900 CPU s for reader per sheet, two workers. [Tracked row](../../results/deckchain_2006_20261128/TRACKED_ROW.json) |
