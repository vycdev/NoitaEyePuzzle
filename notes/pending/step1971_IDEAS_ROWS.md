# Step 1971 · Learning the Separator16 space move · Tier 1

| Step | Hypothesis and test | Result | Evidence |
| --- | --- | --- | --- |
| 1971 / validation | A shared partial injection can preserve the depth-first solver's exact key counts while withholding the move. Reproduce the supplied-move K12 intake and compare against exhaustive toys. | **PASS.** Archived EN1 digest and 56 nodes reproduced. Four supplied-move crib-format checks, 72 withheld-move toy comparisons, 24 wrong patterns, eight renamings and four full keys passed. | [Intake](../../results/movelearn_1971_20261128/STAGE0.json) · [Validation](../../results/movelearn_1971_20261128/STAGE1.json) |
| 1971 / K24 pilot | Binding move arrows during glyph-path propagation can read both development decks with only their opening equality patterns. | **UNCLEAR.** EN1 and FI1 capped at 1,200 CPU seconds each with 17,332 and 37,910 nodes, zero keys, and 12 and 11 peak new arrows. K18 and K12 were gated out. | [K24](../../results/movelearn_1971_20261128/K24.json) |
| 1971 / M8 anatomy | Supplying eight planted arrows can expose where the remaining search stalls. | **UNCLEAR.** Both capped with zero keys. EN1 and FI1 reached 24 and 22 peak bound sites, with eight and six additional arrows. Glyph path passes used 98.3% and 98.8% of CPU. | [M8](../../results/movelearn_1971_20261128/M8.json) · [Report](../MOVELEARN_20261128.md) |

| Date | Step | Solver, law and supply | Lowest reading rung | Development and fresh outcomes | Budget |
| --- | ---: | --- | --- | --- | --- |
| 2026-11-28 | 1971 | ml1971-v1, Separator16, every supply withheld, pattern-only crib | None. K24 tested 107 distinct opening-tree cells per deck. | Development 0/2 at K24. Fresh 0 run of 4 planned. Controls and near misses were gated out. | 1,200 solver CPU seconds per plant or M8 case, at most two workers. |

Both fully withheld practice decks ran out of time at 24 opening cells per message after the solver learned some move arrows. Giving it eight arrows let it follow more of each message tree before both searches again ran out of time without readable text.
