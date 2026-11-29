# Step 2057 · Tier 1 handoff

With the true move and space site supplied, exact replay put both wrong cards first on all four two-error practice sheets and missed at least one wrong card on every four- and eight-error sheet. All four true decks read exactly, the twelve wrong decks produced no legal read, and the blank-masking trial stayed closed.

| Date / tier / test | Hypothesis | Check | Result |
| --- | --- | --- | --- |
| 2026-11-29 / Tier 1 / 2057 supplied-move localization | Exact replay breaks localize wrong starting cards once the move and space site are known. | Freeze the 2055 observer on one supplied full replay. Compare top-2e suspects and median ranks with seeded random rankings on four fresh bilingual sheets. | **B passed 4/4. Lz2 failed.** All wrong cards inside cutoff on 4/4, 0/4 and 0/4 sheets at e=2/4/8, with median ranks 1.5/19/40.5 versus random 34.5/45/29.5. In the two clock checks, the break was at a later read of a wrong card. Gate P stayed closed. [Report](../ERRLOCAL_20261129.md) |

| Solver | Family | Supplied | Wrong cards e | Known letters | Result | Budget |
| --- | --- | --- | --- | ---: | --- | --- |
| ew2057 supplied-move probe on dh2050-v1 | Separator, unit advance, move sizes 8/12/12/14 | Nine practice bodies, starting deck, true space move and space site | 0, 2, 4, 8 | 0 | Exact reads 4/4, 0/4, 0/4, 0/4. Lz2 failed at both required error counts. | 570 CPU s for the reader plus 30 for ranking per run. 22.341 CPU s across 16 runs. [Receipt](../../results/errlocal_2057_20261129/STAGE1.json) |
