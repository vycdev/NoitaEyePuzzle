# What a guessed Eye crib is worth · Step 1891

**Following the shared opening tree was cheapest. On Eye geometry it took an estimated 324–327 correct guesses to match the distinct adjacent pairs in random 480-letter practice supply, and 370–397 to match random 600.** Matching the number of fixed cells took 397–399 and 528–557 guesses. Even an arbitrary 50-letter crib can expose at most **49 distinct pairs** on hard Eye ties, below half either random-480 benchmark. No new readable text appeared.

## What the practice decks measured

The three placements grow every branch of the opening tree, fill the shortest messages first, or grow one block per message just beyond its last fork. The tree charges each shared opening letter once. The shortest-first design charges the full length of each message and the next prefix. Every placement uses only glyph geometry. On the five opened W4 decks, the original 1876 random rule drew 20 nine-prefix allocations per quota and deck. The random-360/480/600 medians were **128.75/150.5/167.75** distinct pairs in English and **106/128.5/140** in Finnish. The original one-hop rule produced the same per-deck pair medians as full tie propagation. [Frozen design](../results/cribworth_1891_20261127/cw1891_FREEZE.json) · [Practice and full ranges](../results/cribworth_1891_20261127/cw1891_STAGE1.json)

Each entry is the first guessed length matching random **480 / 600**. A row use needs both letters of the transition. The row measures omit letters that never act before another glyph. Zero as a length means the reference minimum was already zero. A dash means the entire design could never reach that target.

| Placement | Language | Distinct pairs | Fixed cells | All adjacent uses | Minimum row uses | Fewest zero-use rows |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Opening tree | English | 366 / 499 | 378 / 519 | 378 / 518 | 208 / 598 | 208 / 318 |
| Opening tree | Finnish | 377 / 502 | 375 / 507 | 375 / 501 | 0 / 0 | 143 / 143 |
| Shortest first | English | 408 / 580 | 374 / 530 | 374 / 528 | 295 / 554 | 327 / 554 |
| Shortest first | Finnish | 525 / 648 | 377 / 511 | 378 / 510 | 0 / 0 | 377 / 377 |
| Beyond forks | English | 474 / 671 | 493 / 663 | 491 / 655 | 391 / — | — / — |
| Beyond forks | Finnish | 490 / 671 | 493 / 633 | 493 / 628 | 0 / 0 | 484 / 484 |

Across all five decks, pair thresholds were **354–386 / 498–518** for the tree, **379–525 / 558–776** for shortest first, and **419–568 / 618–724** beyond forks. Values above 600 come from continuing the same placement past the main dose grid. Shuffling changed 886–910 letters per deck and preserved per-message counts, ties, forks and fixed-cell geometry. The no-double controls raised random-480/600 pair counts to **184/216.25** in English and **156/181** in Finnish. The tree still matched both at **348/490** and **372/492** guesses. [Per-deck and shuffle counts](../results/cribworth_1891_20261127/cw1891_STAGE1.json)

The best measure across five archived reads and five misses was **fixed cells**, with 72% read-versus-miss concordance when ties count half. Total adjacent uses scored 68% and distinct pairs 36%. All three ranked all five Finnish reads above the single Finnish miss. Every archived English arm missed, so the pooled comparison mixes language, deck and supply. The FA/FB archived runs used the copy-count-optimized allocation. The archive audit restored the untied FI0 read from the final optional receipt. [Archived counts and labels](../results/cribworth_1891_20261127/cw1891_ARCHIVE_AUDIT.json)

## Eye translation

Pair estimates multiply the Eye count of neighboring class pairs by the practice fraction that remains distinct after naming letters, matched by language, placement and dose. The bundle gives zero named letters, so Eye row exposure remains unknown.

| Placement | Eye cells fixed at 10 / 25 / 50 / 100 / 200 / 300 / 400 / 600 | English pair match 360 / 480 / 600 | Finnish pair match 360 / 480 / 600 |
| --- | --- | ---: | ---: |
| Opening tree | 49 / 84 / 129 / 207 / 309 / 409 / 509 / 709 | 251 / 327 / 397 | 252 / 324 / 370 |
| Shortest first | 42 / 85 / 110 / 158 / 272 / 349 / 478 / 634 | 307 / 389 / 495 | 253 / 389 / 491 |
| Beyond forks | 10 / 25 / 50 / 100 / 200 / 300 / 400 / 600 | 286 / 392 / 478 | 244 / 357 / 453 |

At 50 guesses the three placements give roughly **42–43, 39–41 and 34–35** distinct pairs. The hard class graph has at most one predecessor per class and moves deeper at each step, giving the 49-pair bound for any 50 guesses. Assuming all 148 retained window links were true changes the projections, but the three 50-letter placements retain the same counts. [Eye geometry, estimates and window sensitivity](../results/cribworth_1891_20261127/cw1891_STAGE2.json)

All 45 planted messages, 28 archived wrong-row records, all 27 FA-at-480 exposures, the 918 hard Eye classes and the legacy 42/85/110 counts replayed. A shuffle precheck exposed existing plaintext doubles. The corrected freeze reached origin before any allocation was measured. The measured stages and archive audit took **54.22 CPU seconds** from the 03:13:12 UTC start. The copied practice inputs and reproducible curves remain in ignored storage. [Replay](../results/cribworth_1891_20261127/cw1891_STAGE0.json) · [Closeout](../results/cribworth_1891_20261127/cw1891_CLOSEOUT.json)
