# Second-move inference · Step 2092

**On exact decks, residual seeding recovered the planted second move and a certified read on 7/8 sheets. Random starts gave 5/8 with the size withheld and 7/8 with it supplied. The required three-read lead over each control was missed. P26 passed separately, and the 24-card repair and P27 stayed closed.**

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2092 | tr2087-v1 | tm2073 two-mover Separator | 0 | P26 passed. 3/4 certified plants and all three controls keyless. | Frozen 1,800 CPU s per case. Random-deck rerun used 1,798.009 CPU s. |
| 2026-11-29 | 2092 | sm2092-v1 | tm2073 two-mover Separator, exact deck | 0 | Residual 7/8, random 5/8, true-width random 7/8. The margin test failed. | 900 CPU s per arm and sheet. |
| 2026-11-29 | 2092 | Stage 2 and P27 | tm2073 two-mover Separator, 24 scrambled cards | 0 | Stage 1 stopped both stages. | 0 CPU s. |

## Closing P26

P26 passed under step 2087’s frozen settings, with three certified plants out of four and all three controls keyless. The random-deck rerun finished all 26 scouts and all three repairs at score 372. It used 1,798.009 measured CPU seconds of the 1,800-second allocation, with the original two-second wrapper reserve. W4 and glyph shuffle finished at 386 and 397. [P26 receipt](../results/secondmove_2092_20261129/P26.json)

The two repair executables and the 2046 scorer matched their frozen hashes. The 2087 P-EN2 repair replayed all 21 swaps and produced the same named output. The new known-key sheet scored zero, read 1,027/1,027 and re-encrypted all nine bodies. [Intake checks](../results/secondmove_2092_20261129/STAGE0_CHECKS.json)

## Withheld second move on the exact deck

The space-only replay gives the exact path up to the first second-mover read in each body. The solver back-projects the subsequent conflicts to candidate card displacements and extends partial assignments across bodies. It checks candidate widths 4–12 by exact replay and move descent. Weakly localized conflicts can also come from an earlier error in the inferred timing of either move.

The residual bank and replay agreed with brute force on 74,520 moves across 24 toys. Twenty toys had overlapping move supports. Each toy had one body without the second mover. [Toy audit](../results/secondmove_2092_20261129/TOYS.json)

The eight true moves scored zero in 0.131 total CPU seconds. All 24 outputs were pinned before grading. Each read had at least 1,007 correct characters and re-encrypted all nine bodies under a legal key. The residual and size-matched random arms each recovered the exact planted move on the same seven sheets. Their one nonidentical read was 1,023/1,027 with exact re-encryption. Both random arms used up to 72 starts, with eight per width when width was hidden. [Frozen protocol](../results/secondmove_2092_20261129/PROTOCOL.json) · [Pilot grades](../results/secondmove_2092_20261129/STAGE1.json)

| Start | Certified reads | Exact text | Median seed edits | CPU s |
| --- | ---: | ---: | ---: | ---: |
| Residual seed | 7/8 | 6/8 | 3 | 519.712 |
| Random start, widths 4–12 | 5/8 | 5/8 | 9 | 168.944 |
| Random start, true width | 7/8 | 6/8 | 14.5 | 152.249 |

An edit swaps two destinations. The seed columns use the lowest exact-score move before descent. Overlap counts shared displaced cards.

| Sheet | True width | Best seed edits | Best seed overlap | True-width seed edits | Final S2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| G-EN1 | 10 | 3 | 9/10 | 4 | 0 |
| G-EN2 | 12 | 7 | 6/12 | 8 | 0 |
| P-EN1 | 4 | 0 | 4/4 | 0 | 0 |
| P-FI1 | 4 | 0 | 4/4 | 0 | 0 |
| R-FI | 8 | 8 | 4/8 | 8 | 0 |
| P-EN2 | 5 | 0 | 5/5 | 0 | 0 |
| P-FI2 | 12 | 16 | 5/12 | 16 | 359 |
| G-FI1 | 10 | 3 | 9/10 | 7 | 0 |

On the stalled Finnish sheet, the clean prefixes exposed only the two supplied sites. Five early conflicts remained available for localization even though the space-only score was 885. The best seed was 16 edits away and shared five of 12 displaced cards. Descent ended three edits away on ten of the right cards at width 10 and score 359. The fixed-width descent could not grow that candidate to width 12.

The run started at 15:29:36 UTC. The pilot sealed after 3,817.108 measured awake seconds. The pilot retained the single-worker schedule frozen during the lane 3 long job. The frozen builds, pinned books, sealed synthetic sheets and output certificates remain in ignored storage for replay. [Retention manifest](../results/secondmove_2092_20261129/RETAINED.json)

NEXT: Test width-changing exact descent on fresh sheets where the second mover fires before ordinary reads expose the bank.
