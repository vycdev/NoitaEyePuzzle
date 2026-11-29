# Step 2055 · Tier 1 handoff

Replay conflicts put both misplaced cards in the top eight on only one of four practice sheets, so the repair trial stayed closed. No fresh sheet read, and the archived eight-blank sheet reproduced all 1,027 characters.

| Date / tier / test | Hypothesis | Check | Result |
| --- | --- | --- | --- |
| 2026-11-29 / Tier 1 / 2055 archived reader | The frozen deck-hole reader reproduces the archived English eight-blank read. | Rebuild against Lane 1's pins, then replay within 400 CPU s. Check the conflict observer on 13- and 17-card toys. | **PASS.** Exact 1,027-character read in 336.44 CPU s, all nine bodies re-encrypted and 1,952 toy prefixes matched. [Report](../DECKERR_20261129.md) |
| 2026-11-29 / Tier 1 / 2055 wrong-card localization | Exact replay failures locate every wrong starting card in an eight-position suspect list. | Four fresh bilingual Separator sheets, 2/4/8 independent unmarked wrong positions and matching true-deck baselines. Move withheld, zero known letters. | **Lz failed.** All errors in the top eight on 1/4, 1/4 and 0/4 sheets. Median ranks 19, 15 and 34. Zero legal keys on 12 wrong starts and four true decks. The observer saw full candidates only at move size 16. Gate P and the sealed panel stayed closed. [Ranks](../../results/deckerr_2055_20261129/STAGE1.json) |

| Solver | Family | Supplied | Known letters | Result | Budget |
| --- | --- | --- | ---: | --- | --- |
| ec2055-probe on dh2050-v1 | Separator16, unit advance and variable-size space move | Nine glyph bodies and deck with 2, 4 or 8 unmarked wrong positions, move withheld | 0 | Lz failed at all three counts. No legal key or read on 12 altered decks. | 300 CPU s per run, 4,482.04 CPU s across 16 pilot runs including true-deck baselines. |
