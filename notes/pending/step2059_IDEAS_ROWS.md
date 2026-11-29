# Step 2059 · Tier 1 handoff

Whole-message descent repaired all eight fresh paired corruptions and all five starting decks left by the earlier peel, with exact nine-body replay and no legal keys in any negative control. It replayed both 32-card paired trials and one of two 16-card scrambles, whose failed run had no lower-scoring single swap.

| Step | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2059 · Tier 1 · Near-truth descent | Whole-message score can repair unmarked starting-deck errors given the true space move and site. | Literal score audit and paired A/B/C pilot, followed by sealed bilingual P4 with random decks, W4 and glyph shuffle. | **PASS.** A and B each replayed 4/4 at e=8 and 4/4 at e=16 in development, with 2/4 identical texts per rung. C read 0/4 at both. A repaired all five archived stalls and replayed all eight fresh runs. Three of four fresh reads at each rung were letter-identical and the fourth differed by one certified equivalent character. All true controls read without swaps. Negative controls yielded 0/4 legal keys. [Report](../NEARREPAIR_20261129.md) |
| 2059 · Tier 1 · Local minima | The same solver can handle larger paired errors and arbitrary cycle shapes. | Two fresh sheets per paired rung at 24, 32 and 48, plus two shared fresh sheets at 8 and 16 scrambled cards. | **PARTIAL.** Paired 2/2, 2/2, 0/2; scramble 2/2, 1/2. All three failed extended runs had zero downhill single swaps. All 13 first-break lookahead stalls had a downhill swap toward the planted deck. [Extension](../../results/nearrepair_2059_20261129/STAGE3.json) |

| Date | Step | Solver and version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2059 | Supplied-space-move and supplied-site whole-message descent, nd2059-v1 | 0 | P4 passed, exact nine-body replay 4/4 at both e=8 and e=16, 3/4 identical plaintexts at both. | 600 CPU s per run on two workers. Pilot 162.206 CPU s, P4 69.767 CPU s, extension 40.663 CPU s. |
