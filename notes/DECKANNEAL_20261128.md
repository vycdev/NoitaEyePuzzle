# Forced-replay deck annealing · Step 2046

**The frozen random-start search recovered zero of four planted decks.** Scores improved toward the known deck on all four landscapes. The search ended 76–78 swaps away and produced no readable text. [Pilot results](../results/deckanneal_2046_20261128/STAGE2.json)

## Forced replay and correctness

Each body begins at the same reset deck and clock zero. The glyph locates a unique site. The deck advances one slot after emission and applies the supplied pull permutation only when the read site is the separator. The bank must exclude the site whose pull source is the separator's predecessor, even when that exclusion rules out the separator itself. Equal ciphertext prefixes force the same state and decision by induction. The replay takes zero branch bits per body. Step 2014 also annealed decks with the move supplied. Its search mutated the separator separately and used a copy-window and concentration guide. [Earlier search](MOVEDECK_20261128.md) · [Intake and oracle](../results/deckanneal_2046_20261128/STAGE0.json)

At each possible separator, the score counts ordinary reads outside the maximum-weight legal bank, adjacent space pairs, and every window of 21 consecutive letters. Opening ties always hold. A score of zero yields a legal bank and full replay. The native score and an independent literal recount matched on all 47,040 decks across the 24 step 2033 toys. Brute force over 697,320 deck/bank pairs found the same 142 legal decks. The initial intake reused the archive generator and seed. Missing the intervening proposal draws produced a separate cohort. The original 24 were reconstructed and checked after the pilot using the frozen scorer. All eight planted decks scored zero and re-encrypted 72 bodies and 8,216 glyphs. Incremental replay updates the changed card reads until a separator decision changes, then recomputes that body's suffix. It evaluated 8,933–9,976 swap neighbors per CPU second, versus 3,199–3,353 per second from scratch. [Frozen score](../results/deckanneal_2046_20261128/FREEZE.json) · [Archive audit](../results/deckanneal_2046_20261128/STAGE0_ARCHIVE_AUDIT.json)

## Gate L2 passed on 4/4 sheets

Each cell is **median score / median changed space decisions**, counted across physical body positions. Each distance uses 50 exact-distance decks. The random column uses 200 uniform permutations per sheet.

| Sheet | 1 swap | 2 | 4 | 8 | 16 | 32 | Random | Random score, 5th percentile |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English 1 | 139 / 32.5 | 261.5 / 54.5 | 486.5 / 96.5 | 718 / 132.5 | 949 / 169 | 1,062 / 211.5 | 1,091 / 216 | 1,026 |
| English 2 | 75 / 19.5 | 151.5 / 37 | 354.5 / 73.5 | 512.5 / 98 | 740 / 133 | 941 / 157.5 | 1,085 / 193 | 1,033 |
| Finnish 1 | 70 / 12.5 | 146 / 22.5 | 296.5 / 43.5 | 485.5 / 68.5 | 738.5 / 97 | 973 / 133 | 1,086 / 148 | 1,020 |
| Finnish 2 | 90 / 14.5 | 131.5 / 25 | 309 / 53 | 470.5 / 69.5 | 692.5 / 100 | 940.5 / 122.5 | 1,090 / 149 | 1,027 |

All 2,000 samples had a single swap that reduced both score and distance to the planted deck. The minimizing separator matched the planted site on 184/200 decks at 16 swaps, 118/200 at 32 swaps, and 7/800 random decks. The oracle needed the planted deck to identify which swaps reduced distance. The landscape took 5.114 CPU seconds. [Landscape and individual sample receipts](../results/deckanneal_2046_20261128/LANDSCAPE.json)

## Gate P failed, closing Gate G and the reader

The freeze used random starts, 30 CPU-second cooling epochs, swaps, 3-cycles and short reversals. Each of eight cases used 300 CPU seconds. All outputs were sealed before grading. [Pilot freeze](../results/deckanneal_2046_20261128/P_FREEZE.json) · [Seal](../results/deckanneal_2046_20261128/P_SEAL.json)

| Case | Best score | Swaps to truth | Selected / planted spaces |
| --- | ---: | ---: | ---: |
| English 1 | 365 | 78 | 65 / 202 |
| English 2 | 350 | 78 | 68 / 180 |
| Finnish 1 | 362 | 76 | 62 / 132 |
| Finnish 2 | 352 | 76 | 78 / 132 |
| English shuffle | 375 | — | 64 / — |
| English wrong move | 374 | — | 69 / — |
| Finnish shuffle | 373 | — | 72 / — |
| Finnish wrong move | 349 | — | 64 / — |

The two English plants beat their control minimum of 374. Both Finnish plants scored above 349, their control minimum. No plant finished within 16 swaps or recovered an exact deck, and 0/4 controls yielded a legal replay. The random-deck median distance was 78 on every sheet. The pilot made 19,637,400 proposals in 2,400.000 CPU seconds. Gate G drew zero sheets, and co2012-v1 made zero attempts. The UTC start was 22:12:57 and the pilot checkpoint was at 1,965.180 measured awake seconds. The frozen build and eight pilot packets and seals are retained locally. The run used synthetic inputs only. [Retention](../results/deckanneal_2046_20261128/RETAINED.json) · [Reproduction](../results/deckanneal_2046_20261128/REPRODUCE.md)

NEXT: Test whether supplying the separator site breaks the sparse, far-from-truth search minima on fresh synthetic decks.
