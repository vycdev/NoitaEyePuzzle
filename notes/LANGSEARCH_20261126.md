# Language-guided letter search with sites withheld, step 1832

**No readable synthetic text was recovered.** Neither English deck read when the frozen reader received 10 or 15 correct extra letters per message. All four trials reached their CPU caps, so the supply check stopped the language-guided pilot.

| Deck law | Sites | Starting supply | Result | Budget |
| --- | --- | ---: | --- | --- |
| Eye-like L1249, 83 cards | 27 withheld | 720 letters | 0/2 legal keys with an oracle extension to 810 or 855 letters. The language-guided search stayed gated. | 450 reader CPU s per trial |

## Oracle supply curve

| Step 1822 deck | +10 per message (810 total) | +15 per message (855 total) | Smallest tested extension yielding a key |
| --- | ---: | ---: | --- |
| Fresh English 0 | Cap at 446.84 CPU s | Cap at 446.96 CPU s | None |
| Fresh English 1 | Cap at 446.96 CPU s | Cap at 446.94 CPU s | None |

The correct extra letters came from public source windows compatible with the opened 720-letter prefixes and the synthetic copy recipe. Every compatible window agreed on each of the first 15 hidden letters per message. The reader kept the archived 720-letter proposals and chose its releases from the extended prefixes. With +10 capped on both decks, the adaptive curve tested +15 on both. The four caps consumed **1,787.70 reader CPU seconds** and leave both decks unresolved. [Power receipt](../results/langsearch_1832_20261126/STAGE1.json)

## Character models

Both models use the same 27 symbols as the reader, including space. A five-character model backs off to shorter contexts with smoothing. Book IDs, normalized titles and available hashes were checked against the 1817, 1820, 1822 and 1830 rosters, including the development sources. The holdouts are separate books from training and both are editions of the Kalevala. [Model freeze](../results/langsearch_1832_20261126/MODELS.json)

| Language | Training book | Held-out symbols | Bits per symbol | Top 1 | Top 5 |
| --- | --- | ---: | ---: | ---: | ---: |
| English | Great Expectations | 785,954 | 2.738 | 46.47% | 81.66% |
| Finnish | Seitsemän veljestä | 521,476 | 2.930 | 37.05% | 79.52% |

## First-hidden positions

The 720-letter proposals had 1,117 and 649 prefix contradictions, so their rows and sites served only as phase hints. The probes kept all proposed holds open. They used the frozen reader's exact card paths to compare each candidate against the root position of the observed glyph. The 18 positions each retained all 27 symbols as possible after **486 unresolved checks** in **284.03 reader CPU seconds**. The rank filter therefore made no change. The position-by-position receipt lists every candidate and its status. [Power receipt](../results/langsearch_1832_20261126/STAGE1.json)

| English deck | True ranks from the English model, message order | English top 3 before and after exact checks | Finnish model top 3 before and after |
| --- | --- | ---: | ---: |
| Fresh English 0 | 3, 3, 1, 1, 1, 1, 1, 3, 1 | 9/9 | 4/9 |
| Fresh English 1 | 2, 2, 11, 1, 6, 1, 1, 1, 2 | 7/9 | 3/9 |

The English model met the rank threshold at **16/18** positions. The supply threshold failed. The search wrapper, five-case pilot and fresh panel stayed gated, with zero model commitments, key recoveries or fresh draws. The conditional fresh-panel criteria are retained for a later eligible wrapper. [Stage decisions](../results/langsearch_1832_20261126/GATES.json)

## Checks and retention

The run started at 11:21:44 UTC on November 26, 2026. The power check finished 40.53 awake minutes after the start. The frozen rule and reader matched `c97c7f58c`, the 1822 and 1830 pins matched, and the known key replayed 1,027 letters in all nine messages in both directions. The ledger and map check found no exact repeat. All six children ran serially with a confirmed pre-exec 5 GiB limit, and all were reaped. Eye input access was zero. [Pins](../results/langsearch_1832_20261126/PINS.json) · [Postcheck](../results/langsearch_1832_20261126/POSTCHECK.json)

Kept the frozen models, pinned asset copies, oracle inputs and traces, and per-letter rank receipts in the step's ignored workspace. The manifest records sizes, hashes and replay instructions. [Retention](../results/langsearch_1832_20261126/RETENTION.json) · [Reproduction](../results/langsearch_1832_20261126/REPRODUCE.md)
