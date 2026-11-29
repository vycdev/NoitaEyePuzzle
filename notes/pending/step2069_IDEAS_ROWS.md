# Step 2069 · Tier 1 handoff

Growing the forced-replay horizon from early reads left 77–81 deck cards wrong at handoff and produced no reads from random starts, so the fresh gate stayed closed. On two fresh 24-card scrambles, the withheld-site check found the planted site as the sole zero-score winner and reproduced both full practice texts.

| Step / tier | Question | Check | Result |
| --- | --- | --- | --- |
| 2069 / 1 / replay check | Does truncated forced replay preserve the puzzle score? | Rebuild 2046 and br2061-v1, check 570 archived decks, 24 toys and four full-size development sheets against full or independent physical replay. | **PASS.** Both frozen build hashes match. Truncated scores are nondecreasing in the horizon, with zero on every planted prefix. [Receipts](../../results/horizondescent_2069_20261129/STAGE0.json) |
| 2069 / 1 / curriculum | Can early clocks seed br2061-v1 from uniform decks with the move and site supplied? | Eight paired starts, 600 CPU s per arm. Check touched reset slots at zero score and compare against full-message K. | **FAIL.** Neither arm read any sheet. 0/8 handoffs qualified. At clock 24 five zero-score decks had 0–3 of 59–61 touched positions correct. At 48 none reached zero. P13 and controls gated off. [Report](../HORIZONDESCENT_20261129.md) |
| 2069 / 1 / site | Can frozen K identify the space site from a fresh 24-card scramble with the move supplied? | Two fresh sheets. Consider all 83 sites per sheet and try each legal site at 10.7 CPU s. | **REPORT ONLY.** Sites 7 and 45 are unique zero-score winners. Both decks exact and both reads 1,027/1,027. [Receipts](../../results/horizondescent_2069_20261129/STAGE3.json) |

| Date | Step | Solver and family version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2069 | hd2069-v1 and br2061-v1 K, Separator16 family | 0 | Pilot failed, P13 closed, two exact report-only site reads | Two workers. Pilot 9,600.060 CPU s, site 1,756.189 CPU s, 12,600 measured awake s cap. |
