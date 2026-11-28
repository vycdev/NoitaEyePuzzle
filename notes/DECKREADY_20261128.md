# Deck-supplied Separator reader · Step 2012

**Readable practice text appeared on all four fresh sheets. co2012-v1 passed the deck-supplied recovery gate.** All four selected keys recovered the hidden size and re-encrypted all nine bodies. Three texts were exact. The fourth matched 1,026 of 1,027 characters and its one difference was certified by independent replay. None of the eight matched controls yielded a legal full key. [Panel](../results/deckready_2012_20261128/STAGE3.json) · [Seal](../results/deckready_2012_20261128/STAGE3_SEAL.json)

| Date | Step | Reader | Supplied key and crib | Result | CPU cap |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 2012 | `co2012-v1` | Starting deck and advance supplied, size withheld, 0 known letters | Pilot 5/6, fresh 4/4, legal control keys 0/2 and 0/8 | 900 s pilot and 1,200 s fresh per case, two workers |

[Tracked row](../results/deckready_2012_20261128/TRACKED_ROW.json)

## Development pilot

**Stage 2 passed with 5/6 reads and 0/2 controls yielding legal keys.** Both new off-size sheets yielded the planted move size. All five reads re-encrypted nine bodies exactly. Each residual difference passed independent physical and coordinate replay. The 900-CPU-second searches used 3,695.46 CPU seconds in total. The capped glyph shuffle and W4 control reached 627 and 631 of 1,027 covered cells, respectively. [Pilot and per-size coverage](../results/deckready_2012_20261128/STAGE2.json)

| Sheet | Planted / recovered size | Correct / 1,027 | CPU seconds to read | Total CPU seconds | Old first full coverage, CPU seconds |
| --- | --- | --- | ---: | ---: | --- |
| Archived English 1 | 16 / 16 | 1,025 | 39.58 | 54.48 | 25.01–50.01 |
| Archived English 2 | 16 / — | — | Capped at 669 covered | 900.00 | 250.01–275.01 |
| Archived Finnish 1 | 16 / 16 | 1,024 | 16.40 | 24.22 | 0–25.01 |
| Archived Finnish 2 | 16 / 16 | 1,021 | 46.59 | 52.83 | 25.01–50.01 |
| New English | 11 / 11 | 1,027 | 368.57 | 383.88 | — |
| New Finnish | 21 / 21 | 1,021 | 472.81 | 480.05 | — |

The old logs bracket the first full-coverage key by epoch. They give no timestamp for its first qualifying letter assignment. Each old search continued to 600 CPU seconds. [Archived profile](../results/cipheronly_2000_20261128/STAGE1.json) · [Pilot seal](../results/deckready_2012_20261128/STAGE2_SEAL.json)

## Fresh sealed panel

| Sheet | Planted / recovered size | Correct / 1,027 | CPU seconds to read | Total CPU seconds |
| --- | --- | ---: | ---: | ---: |
| English 1 | 2 / 2 | 1,027 | 0.032 | 6.30 |
| English 2 | 11 / 11 | 1,027 | 381.98 | 395.32 |
| Finnish 1 | 4 / 4 | 1,027 | 312.02 | 319.02 |
| Finnish 2 | 3 / 3 | 1,026 | 7.56 | 14.77 |

The uniform size draws covered 2–11 on this panel. The pilot supplied the evidence at sizes 16 and 21. The four W4 and four glyph-shuffle controls used their full budgets and covered at most 662 cells. Zero control candidates reached the A27 v3 check with a legal key. The fresh stage used 10,335.41 CPU seconds and reached its graded checkpoint at 9,304.876 measured awake seconds. [Panel profiles](../results/deckready_2012_20261128/STAGE3.json)

## Freeze and replay

The run started at 12:24:03 UTC. The co2000 executable and both n-gram tables rebuilt to their archived hashes. The rebuilt Finnish reader recovered 1,024 characters and replayed all nine bodies. The English rebuild search capped at 642 covered cells. A supplied known-key size-11 sheet replayed all 1,027 glyphs. The successor agreed with brute force on 384 candidate keys across eight toys at sizes 2–35. [Intake](../results/deckready_2012_20261128/STAGE0.json) · [Toys](../results/deckready_2012_20261128/STAGE1.json)

The solver tries two- and three-card moves, retains a capped size-16 start from co2000, then gives each size equal scout time before using coverage to seed size-changing searches. Both language tables are available on every sheet. The solver ranks complete keys by letter score. A read needs nine-body exact replay, at least 1,007 matching characters and replay certification of differences. The A27 v3 check applies to complete control witnesses. Both control laws preserve the deck, advance, opening tree, per-body glyph histograms and zero doubles. W4 also shares the reader bank and uses count-constrained text under its own moves. The code, budgets, inputs and seeds were committed before the pilot draws. [Freeze](../results/deckready_2012_20261128/FREEZE.json)

All searched ciphertext was synthetic. The ignored directory retains the frozen build, public books, both language tables, A27 assets, solver packets, sealed outputs, evaluator packets and recovered keys. [Reproduction](../results/deckready_2012_20261128/REPRODUCE.md) · [Retained files](../results/deckready_2012_20261128/LOCAL_MANIFEST.json) · [Closeout checks](../results/deckready_2012_20261128/CLOSEOUT.json)

NEXT: Test whether step 2011’s move constraints let wb2008-v1 supply an exact starting deck to co2012-v1 on fresh practice sheets.
