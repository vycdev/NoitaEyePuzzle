# Starting-deck peel repair · Step 2058

The frozen peel read all four fresh practice sheets with four wrong cards and one of four with eight. All five reads recovered 1,027 characters and re-encrypted all nine bodies exactly. The eight-card result fell short of the required 3/4, so P3 failed and the heavier trials stayed closed. The reader received the true space move and site and zero known letters. [Fresh results](../results/peelrepair_2058_20261129/STAGE2.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2058 | Conflict-guided swap peel with supplied move and site | pr2058-v1 | 0 | Fresh e=4 4/4, e=8 1/4, e=24 0/2 exact reads. P3 failed. | 600 CPU s per sheet and at most 3e+4 swaps per path. Fresh panel 53.962 CPU s. |

## Checks and pilot

The step 2012, 2050, 2055 and 2057 build hashes matched. All 288 toy paths on 13 and 17 cards matched literal greedy enumeration across 64,684 candidate replays. A retained true deck read unchanged in 5.603 CPU s. A planted swap on that sheet moved the break from 57 to 1,027 when undone in one step and read exactly in 5.613 CPU s. The 2055 generator’s opening tree and 18 copy windows were reconstructed using only retained practice inputs. The reconstructed copy classes reproduced all nine archived synthetic source projections. [Checks](../results/peelrepair_2058_20261129/STAGE0.json)

Each cell gives **exact read, wrong cards left, accepted swaps, CPU seconds**. The three settings share the same starting corruptions per sheet and error count.

| Sheet | K=4 greedy, e=4 | K=4 greedy, e=8 | K=16 greedy, e=4 | K=16 greedy, e=8 | K=16 width 3, e=4 | K=16 width 3, e=8 |
| --- | --- | --- | --- | --- | --- | --- |
| EN1 | yes, 0, 8, 5.719 | no, 10, 2, .036 | no, 3, 10, .140 | no, 11, 3, .047 | no, 8, 5, .247 | no, 5, 18, .602 |
| EN2 | no, 3, 4, .070 | no, 9, 1, .027 | no, 3, 4, .071 | no, 10, 4, .064 | yes, 0, 2, 5.648 | no, 9, 6, .231 |
| FI1 | no, 10, 8, .127 | no, 8, 3, .057 | no, 7, 4, .074 | no, 10, 4, .070 | yes, 0, 2, 5.651 | yes, 0, 4, 5.663 |
| FI2 | yes, 0, 2, 5.624 | no, 4, 2, .038 | yes, 0, 2, 5.597 | no, 4, 2, .038 | yes, 0, 2, 5.621 | no, 4, 4, .293 |

Greedy read 2/8 at K=4 and 1/8 at K=16. Width three at K=16 read 4/8 and earned the fresh run. The pilot took 41.756 CPU s. Each swap received the sum of the two positions’ 2057 votes. Among the top K, exact replay selected the deepest strictly improving paths. The three-wide search kept distinct decks at each step. Commit `38e6f98bb` was pushed before the fresh draw. Outputs were sealed before grading. [Pilot](../results/peelrepair_2058_20261129/STAGE1.json) · [Freeze](../results/peelrepair_2058_20261129/PROTOCOL.json) · [Seal](../results/peelrepair_2058_20261129/STAGE2_SEAL.json)

## Fresh controls and stalls

| Arm | Exact reads | Legal keys | CPU s |
| --- | ---: | ---: | ---: |
| True deck, zero accepted swaps in every run | 4/4 | 4/4 | 22.369 |
| Four wrong cards | 4/4 | 4/4 | 22.620 |
| Eight wrong cards | 1/4 | 1/4 | 7.105 |
| Twenty-four wrong cards | 0/2 | 0/2 | .992 |
| Uniform random decks | 0/2 | 0/2 | .658 |
| Synthetic W4 glyphs with the practice deck | 0/1 | 0/1 | .111 |
| Matched glyph shuffle | 0/1 | 0/1 | .108 |

At the final deck of every failed paired case, rank 1 was a wrong position. Still, none of the swaps that restored **both** cards moved the break later. No one-card restoration improved any eight-error stall. The only improving restoration among the five failures was EN2 at e=24. Swap rank 88 restored one card and moved the break from 176 to 177, below the observer’s two-cell minimum for rescue votes. Among remaining wrong positions, the e=8 ranks were EN1 **14, 18, 1, 40, 49**, EN2 **18, 61, 62, 66, 82, 1** and FI2 **11, 17, 18, 3, 29, 1, 34, 35, 5, 40, 44, 45, 47, 53, 59, 62, 70, 78**, in starting-position order. The diagnostic lists the ranks and trial depths for both e=24 stalls as well. [Diagnostic](../results/peelrepair_2058_20261129/STAGE2B.json)

The run began at 02:35:47 UTC. The diagnostic finished after 532.653 awake seconds and used .096 CPU s. The 2.73 MB of ignored builds, synthetic sheets, packets and outputs remain available for replay. The only readable text came from practice sheets. [Retained files](../results/peelrepair_2058_20261129/RETAINED.json)

NEXT: Test two-swap lookahead on synthetic eight-error decks, allowing a first swap that leaves the replay break unchanged or moves it earlier.
