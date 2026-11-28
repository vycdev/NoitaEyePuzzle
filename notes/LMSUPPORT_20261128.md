# Separator16 language-guided support pilot

**The four development texts read exactly after one evaluator renaming when the full support was supplied. The 24-cell pilot gave no language signal for finding that support.** All 400 sampled plant guesses at lower overlaps were proved keyless even on the crib alone, so there was no score to guide the search. The power gate closed before the withheld-support runs. [Pilot](../results/lmsupport_2004_20261128/STAGE1.json) · [Replay audit](../results/lmsupport_2004_20261128/SUPPLIED_REPLAYS.json)

## Scores at each overlap

Each cell is the median total log probability in bits across 20 calls. — means no finite median. The number in parentheses is the count of scored calls when fewer than 20 were scored. At 16 of 16 each deck has one support, so the 20 calls there repeat that support for timing.

| Sheet | 0 | 4 | 8 | 12 | 14 | 16 | Median CPU s per call |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English 1 | — (0) | — (0) | — (0) | — (0) | — (0) | −2,614.89 | 0.00646 |
| English 2 | — (0) | — (0) | — (0) | — (0) | — (0) | −2,833.69 | 0.00469 |
| Finnish 1 | — (0) | — (0) | — (0) | — (0) | — (0) | −2,965.80 | 0.00426 |
| Finnish 2 | — (0) | — (0) | — (0) | — (0) | — (0) | −2,899.67 | 0.00992 |
| Finnish W4 | — (0) | — (0) | — (0) | — (0) | — (0) | — (0) | 0.00342 |
| English glyph shuffle | — (0) | — (0) | — (0) | — (0) | — (3) | −5,081.08 | 0.00501 |

The shuffle kept the entire crib, opening tree, glyph counts and zero adjacent repeats. Its three 14-of-16 scores had a finite-only median of −5,198.90 bits. Its completions projected a median of 468 of 1,027 readable-site cells at overlap 14 and 477 at overlap 16. W4 used an independent 16-site reference and yielded zero crib completions. Both controls were proved full-replay keyless for every sampled support. No call capped. The pooled median was 0.00532 CPU seconds, the slowest call took 0.15671 seconds, and the 720 calls used 10.23248 CPU seconds. Zero of four plants had the required median rise or a finite interquartile separation between overlaps 0 and 12. [Per-call receipts](../results/lmsupport_2004_20261128/POWER_CALLS.json)

## What the supplied-support reader recovered

The archived su1981-v1 replay reproduced its key hash and all 1,027 cells in 0.047642 CPU seconds. The new completion kernel matched exhaustive enumeration on 12 toy decks and 24 support guesses, covering 14 full-body and 27 crib-only key classes. Before opening the pilot, its two development checks read all 1,027 cells after a shared crib-anchored renaming in 0.073203 seconds for English and 0.061181 seconds for Finnish. Across the four supplied-support decks in the pilot, median read times were 0.079097, 0.072439, 0.070521 and 0.072712 CPU seconds. Each recovered key re-encrypted all nine messages independently. The language model’s automatic letter names matched only 125–202 cells per deck. The evaluator’s renaming supplied the readable names. [Stage 0](../results/lmsupport_2004_20261128/STAGE0.json) · [Toy oracle](../results/lmsupport_2004_20261128/TOYS.json)

ls2004-v1 rotates the space reader to site zero and keeps the deck, ordinary readers and arrows free. It tries the full ciphertext first, then the exact crib alone. It scores all projected bodies with the pinned co2000-v1 English or Finnish 1–4-gram table. A suffix glyph outside the reader sites is treated as an erasure and takes the regular advance. All plant editions were disjoint from the model books. An intake assertion caught a changed token-numbering order after cropping the archived 36-cell patterns. The corrected adapter restored canonical numbering without changing the equality classes, the solver or the gate. [Freeze](../results/lmsupport_2004_20261128/FREEZE.json) · [Intake erratum](../results/lmsupport_2004_20261128/INTAKE_ERRATUM.json)

| Date | Step | Solver and family version | Pattern cells per message | Development and fresh result | Budget |
| --- | --- | --- | ---: | --- | --- |
| 2026-11-28 | 2004 | ls2004-v1, Separator16 m=16 | 24 | 0/4 plant score gradients, 4/4 supplied-support replays. Withheld-support development and fresh runs gated. | 720 calls, 10.23248 CPU s, two workers. Guided allocation was 1,800 CPU s per case. |

The run began at 09:21:36 UTC and the power gate closed after 556.745 awake seconds. The pilot sampled overlaps through 14 and the exact support at 16. The outcome leaves 15-of-16 and other completion rules unmeasured. The retained binary, seeds, and witnesses occupy about 1.5 MiB locally. [Retention](../results/lmsupport_2004_20261128/RETAINED.json) · [Reproduction](../results/lmsupport_2004_20261128/REPRODUCE.md)

NEXT: Test whether 12-cell completions provide rankable support scores for the exact 24-cell reader.
