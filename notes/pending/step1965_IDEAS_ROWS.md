# Step 1965 · Tier 1 handoff

With only the space move supplied, both practice decks and all four fresh decks read at 12 opening letters per message. Eighteen of twenty close wrong guesses exhausted without a key, two Finnish single-letter guesses capped, and none yielded a false read.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1965 space reader inference | 1 | Known spaces can constrain the unknown space site jointly with the other readers. | Compare sf1965-v1 with exhaustive replay at 0, 2 and 5 opening letters on 24 toys. Check unrelated cribs, ordinary-letter renaming and full keys. | **PASS.** 72 correct-crib and 24 wrong-crib comparisons agree, all planted keys survive, eight renamings preserve counts, and four full keys replay. [Validation](../../results/spacefree_1965_20261127/STAGE1.json) |
| 1965 withheld-space ladder | 1 | The 12-letter crib can still support a read with the space site and reader set withheld. | Frozen K24, K12 and K9 ladder on EN1 and FI1, with the space move supplied. | **2/2 read at K24 and K12.** Both K12 reads matched all 1,027 characters after uncribbed renaming and replayed exactly. FI1 capped its K12 enumeration after finding 27,736 keys. Both K9 cases capped without a key. [Report](../SPACEFREE_20261127.md) |
| 1965 controls and fresh decks | 1 | A K12 read transfers to fresh opened practice decks. | Eight development controls, four new public-corpus plants and four matched shuffles. | **4/4 fresh read.** Seven development controls exhausted keyless and one capped with zero keys. All four fresh shuffles exhausted keyless. Opened feasibility pass. [Fresh checkpoint](../../results/spacefree_1965_20261127/STAGE4.json) |
| 1965 near-miss cribs | 1 | Small wrong opening edits are usually distinguishable at K12. | Twenty frozen boundary, letter, double-letter and post-fork-swap variants on EN1 and FI1. | **18/20 exhausted keyless, 2/20 capped, 0 false reads.** Median 0.074 CPU seconds among exhaustions and 104 exhausted wrong guesses per CPU hour across the full batch. [Near-miss results](../../results/spacefree_1965_20261127/NEAR_CASES.md) |

| UTC date / step | Solver and law | Supplied | Opening letters and distinct cells | Development and fresh results | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 / 1965 | sf1965-v1, Separator16 | Space move supplied, reader set and space site withheld | 12 letters per message, 108 physical positions and 39 distinct cells per deck | Development 2/2 read at K12, both K9 capped keyless, 7 controls exhausted keyless and 1 capped keyless. Fresh 4/4 read, 4/4 shuffles exhausted keyless. | 1,200 CPU s per plant, 600 per control or shuffle, 240 per near miss, at most two workers. |
