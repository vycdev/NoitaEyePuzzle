# Step 2095 · Tier 1 rows

The old reader favored rows that moved too many cards and gave coverage credit to hundreds of cells at the wrong sites. With the 12-card cap and a 900 CPU-second budget, it read three of the four original misses, and the fresh batch passed.

| Step / tier | Hypothesis and expected observation | Test | Outcome |
| --- | --- | --- | --- |
| 2095 / 1 / intake | The archived reader and coverage can be reproduced. | Rebuild both pinned binaries, replay a fresh known key, and test the archived success and misses. | **PASS.** Nine fresh bodies re-encrypted exactly. Archived English success repeated at 1,027 and Finnish miss at 682. Five search replays gave 2/4 EN and 0/1 FI reads. [Intake](../../results/readfix_2095_20261129/STAGE0.json) |
| 2095 / 1 / diagnosis | Over-limit extra rows can win the bank score ahead of legal keys. | Audit four planted paths, first divergences, over-width proposal counts and one doubled-budget replay. | **PASS.** Four legal truths and four over-width winners. The winners diverged by cell 4–8, with 452–504 wrong-site cells credited. The 600 CPU-second replay gave 664 cells and no key. [Diagnosis](../../results/readfix_2095_20261129/STAGE1.json) |
| 2095 / 1 / opened pilot | Enforce the 12-card maximum before scoring and qualify at 15/16. | Freeze rf2095-v1 and run sixteen opened sheets and four controls with both sites supplied. | **PASS.** 15/16 certified, 7/8 EN and 8/8 FI, 10 exact. All earlier reads retained. Zero keys in two shuffled sheets and two wrong decks. [Pilot](../../results/readfix_2095_20261129/STAGE2.json) |
| 2095 / 1 / confirmation | The frozen cap reads at least seven of eight fresh sheets. | Four new English and four new Finnish synthetic sheets. | **PASS.** PASS, 8/8 certified (4/4 EN, 4/4 FI), 6 exact. Optional race closed. [Confirmation](../../results/readfix_2095_20261129/STAGE3.json) |

| Date | Step | Solver | Family and supplied inputs | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2095 | rf2095-v1 | Separator two-mover, exact deck, advance and both sites | 0 | Opened 15/16, 10 exact, controls 0/4 keys. Fresh PASS, 8/8 certified (4/4 EN, 4/4 FI), 6 exact. | 900 CPU s per pilot or fresh case, one worker, 10,800 awake s total. [Tracked row](../../results/readfix_2095_20261129/TRACKED_ROW.json) |
