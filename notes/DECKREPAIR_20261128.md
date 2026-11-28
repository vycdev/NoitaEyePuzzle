# Separator16 ciphertext-only deck repair · Step 2003

**No new synthetic sheet read at either 16 or four starting-deck transpositions.** The closest starts had seven to eight misplaced cards. The first-space initializer corrected zero positions on all eight starts, and each selected deck finished farther from the planted deck. The k=16 result closed k=40 and the deck-and-advance-withheld stage. [Basin decision](../results/deckrepair_2003_20261128/STAGE2.json)

## Matched controls

All four optimized controls used a 16-transposition starting deck and 900 CPU seconds. None gave a legal nine-body replay. Best coverage was 735 and 744 of 1,027 glyphs for the English shuffles, and 732 on both Finnish W4 sheets. The best optimized letter scores were −4,869.00 bits in English and −4,907.39 in Finnish. Adding 10% of each score's magnitude froze secondary flags at −4,382.10 and −4,416.65 bits. No plant crossed its language's flag. Acceptance used exact replay and, for plants, at least 1,007 matching characters after a single replay-certified bijection of non-space names. [Control results](../results/deckrepair_2003_20261128/STAGE1.json) · [Freeze](../results/deckrepair_2003_20261128/PROTOCOL.json)

## Deck-error ladder

Each rung used the same four held-out sheets with separate perturbation seeds and supplied advances. Deck counts show correctly placed cards out of 83 at input, after the initializer's top proposal, and in the selected output. Character counts are direct matches in the selected projection. Coverage is the maximum across evaluated keys. Each row used 900 CPU seconds.

| Transpositions | Sheet | Correct deck positions, input → initializer → selected | Correct characters / 1,027 | Best coverage / 1,027 |
| ---: | --- | --- | ---: | ---: |
| 16 | English 1 | 57 → 57 → 13 | 36 | 766 |
| 16 | English 2 | 56 → 56 → 19 | 22 | 750 |
| 16 | Finnish 1 | 60 → 60 → 33 | 100 | 766 |
| 16 | Finnish 2 | 56 → 56 → 26 | 81 | 742 |
| 4 | English 1 | 75 → 75 → 9 | 26 | 751 |
| 4 | English 2 | 75 → 75 → 26 | 31 | 749 |
| 4 | Finnish 1 | 76 → 76 → 42 | 73 | 750 |
| 4 | Finnish 2 | 76 → 76 → 31 | 35 | 745 |

All eight plants completed their budgets with zero exact replays. The selected k=4 decks lost 34–66 correct positions relative to their inputs despite the search's penalty for deck edits. The frozen search used 0 known letters and produced comparable partial coverage at both rungs and on controls. The receipts include the best-coverage curves sampled every five CPU seconds and the separately sealed outputs. [k=16](../results/deckrepair_2003_20261128/STAGE2_K16.json) · [k=4](../results/deckrepair_2003_20261128/STAGE2_K4.json)

## Checks and scope

The rebuilt Step 2000 executable matched its frozen SHA-256 and reproduced all nine bodies from one sealed read. Eight fresh known-key oracles replayed 8,216 characters after checks of 27,224 transpositions, 155,536 block relocations and their inverses. The freeze was pushed before any blind draws. Research began at 08:59:13.973 UTC and completed its last checkpoint at 11:10:25.921 UTC, using 7,871.986 awake seconds and 10,800.004 search CPU seconds on two workers. The synthetic ladder earned zero owner-gate credit. The ignored task folder retains both verified binaries, the language tables, and the sealed packets, outputs and progress logs. [Oracle](../results/deckrepair_2003_20261128/STAGE0.json) · [Closeout](../results/deckrepair_2003_20261128/CLOSEOUT.json)

NEXT: With the true space site and 16-card move supplied, test crib-free deck repair on fresh synthetic four-transposition sheets.
