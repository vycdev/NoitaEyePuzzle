# Joint second-move and deck repair · Step 2096

**The joint search certified 3 of 8 completed synthetic sheets. The pilot missed its pass bar.** All readable output was synthetic. P30 was closed.

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2096 | Width-changing descent | tm2073 two-mover Separator, exact deck | 0 | 24 toy checks, 432 neighbors. Archived P-FI2 score 359 to 0. | 0.300 of 900 CPU s for P-FI2. |
| 2026-11-29 | 2096 | tr2087-v1 | tm2073 two movers, 24 scrambled cards, true second move supplied | 0 | 8/8 baseline reads and 0 replacements. | 134.767 CPU s, 1,800 per attempt. |
| 2026-11-29 | 2096 | jm2096-v1 | tm2073 two movers, 24 scrambled cards, second move and width withheld | 0 | Joint 3/8 completed (1 exact, 3 score zero). | 10,170.853 CPU s, 1,800 per case. |
| 2026-11-29 | 2096 | jm2096-v1 fixed move | tm2073 two movers, 24 scrambled cards, random size-matched second move | 0 | Control 0/7 completed (0 exact, 0 score zero). | 11,302.444 CPU s, 1,800 per case. |
| 2026-11-29 | 2096 | jm2096-v1 P30 | tm2073 two movers, 24 scrambled cards | 0 | Closed. The joint arm missed the five-read bar. | 1,800 CPU s per attempted case. |

The three rebuilt tools matched their frozen hashes, and the archived P-EN1 read matched the saved output. Every toy had overlapping supports. Exact replay checked 344 insertions and 88 deletions. The archived Finnish stall grew from width 10 to 12 in 3 downhill steps. The new known-key sheet read 1027/1,027 and re-encrypted nine bodies. [Intake](../results/jointmove_2096_20261129/INTAKE.json) · [Width audit](../results/jointmove_2096_20261129/WIDTH_TOYS.json)

The baseline and the two pilot arms shared the same decks and search seeds. On 5/8 sheets the second mover fired by clock 20 in at least five bodies. The early stratum needed 1 redraw before baseline screening. A read required at least 1,007 matching characters and legal exact re-encryption of all nine bodies. The awake cutoff left one fixed-move control unstarted and shortened two others to 1,563.628 and 740.018 CPU seconds. Five controls used their full allowance. All seven returned positive scores. The primary arm finished all eight budgets or stopped early at score zero. [Frozen protocol](../results/jointmove_2096_20261129/PROTOCOL.json) · [Pilot](../results/jointmove_2096_20261129/STAGE1.json)

At each stalled result, the first regression is the first logged strict score improvement that increased component error. The last column swaps in the true deck or true move separately.

| Sheet | S2 | Wrong cards | Move edits | Support overlap | First regression | True deck / true move S2 |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| G-EN1 | 317 | 65 | 19 | 2/11 | move | 796 / 730 |
| G-EN2 | 116 | 9 | 7 | 8/10 | move | 212 / 248 |
| P-EN1 | 89 | 7 | 1 | 8/8 | move | 73 / 116 |
| P-FI2 | 294 | 54 | 16 | 5/12 | move | 772 / 501 |
| R-FI | 115 | 17 | 0 | 5/5 | move | 0 / 115 |

All five stalled searches first moved farther from the true second move on a logged score improvement. R-FI then recovered the exact move but retained 17 wrong deck cards. Repair with that move supplied from the original scramble read R-FI in 15.479 CPU seconds. The three joint reads matched 1,023, 1,024 and 1,027 characters. Each recovered the true deck and second move.

The run started at 16:38:32 UTC and reached closeout at 12,447.268 measured awake seconds. The pilot used at most two workers. Two intake filename inventories covered more of the results tree than the named inputs. Content reads stayed on named inputs. The Eye Messages and private fixture stayed closed. [Retention](../results/jointmove_2096_20261129/RETAINED.json)

NEXT: On fresh synthetic sheets, restart deck repair from the original scramble whenever move descent finds a better second move.
