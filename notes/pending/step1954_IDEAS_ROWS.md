# Step 1954 · Tier 1 handoff

Supplying the unlabelled reader bank, the space site and the space move recovered both practice texts up to letter naming. Inferring the bank with the space site and move supplied found zero keys on either deck in 600 CPU seconds per plant, so the all-site trial stayed gated.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1954 reader inference validation | 1 | Observed reads can determine the reader bank once the reset deck and space action are fixed. | Rebuild the three step 1950 baseline cases, compare with exhaustive toys with and without the space site, and replay all four full keys. | **PASS.** Baseline input and key digests and 39/9/69 nodes match. Exact agreement on 24 supplied-site and eight withheld-site toys. All 36 supplied-key messages replay. [Intake](../../results/bankinfer_1954_20261127/STAGE0.json) · [Validation](../../results/bankinfer_1954_20261127/STAGE1.json) |
| 1954 reader inference ladder | 1 | Reader constraints can narrow reset domains enough to read with the space site and move supplied. | Compare A1 with the bank supplied and A2 with the bank inferred. Both rungs use EN1, FI1 and six matched controls with zero letters supplied. | **PASS at A1, UNCLEAR at A2.** A1 read both decks at 1,027/1,027 up to naming with one mechanical key each, and all six controls exhausted keyless. A2 capped both plants with zero keys. The English L1249 control exhausted keyless and the other five controls capped with zero keys. B2 stayed gated with zero branches. [Report](../BANKINFER_20261127.md) · [Anatomy](../../results/bankinfer_1954_20261127/ANATOMY.json) |

| UTC date / step | Solver and law | Supplied | Letters supplied | Result | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 / 1954 | bi1954-v1, Separator16 | A1 unlabelled bank, space site and move. A2 space site and move. B2 move only, gated. | 0 | A1 EN1/FI1 exact up to naming, 39/9 nodes, 1/1 mechanical keys. A2 capped, 23,625/22,937 nodes, 0/0 keys. B2 zero branches. | A1 300 and A2 600 solver CPU seconds per case, including controls, with up to two workers. |
