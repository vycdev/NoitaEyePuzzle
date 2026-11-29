# Exact-score move descent · Step 2064

**Eight fresh practice runs produced qualifying reads from nearby moves. All eight random starts stalled, so the joint move-and-deck gate stayed closed.** The planted move ranked strictly first on all four sheets. The wall was reaching its basin from a random move. [Landscape](../results/exactmove_2064_20261129/L3.json) · [Pilot](../results/exactmove_2064_20261129/STAGE1.json)

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2064 | em2064-v1 | Separator, 83 cards, unit advance, supplied space site, sizes 10–14 | 0 | Stage 0 and L3 passed. Pilot reads 6/8 at distance 4, 2/8 at distance 8, 0/8 random. P7 closed. | 10,800 measured awake s, one worker. Pilot 300 CPU s cap per run, 87.177 CPU s total. |

## Score and archived decks

The scorer now maximizes covered reads over exactly 26 ordinary sites on full decks. The dynamic program either skips a path vertex or takes it with an exactly one-smaller set ending before its neighbor. A forbidden site forces a skip and breaks adjacency. Infeasible sizes have no score.

The archived witness changed from 62 to the exhaustive answer of 64. The scorer matched 6,000 exhaustive banks, 241 literal move-edit recounts, 240 literal deck-swap recounts, and 40 complete toy descent paths with 16,732 neighbor comparisons. The archived 16-wrong-card repair followed the same eight swaps to score zero, recovering 1,027/1,027 characters and re-encrypting all nine bodies in 5.551 CPU s. [Stage 0](../results/exactmove_2064_20261129/STAGE0.json)

| Sweep | Neighbors | Old CPU s | Exact CPU s |
| --- | ---: | ---: | ---: |
| Move, both labelled directions | 6,806 | 0.240425 | 0.241461 |
| Move, distinct edits | 3,403 | 0.120285 | 0.120925 |
| Deck swaps | 3,403 | 0.007173 | 0.005910 |

Timings are medians of three sweeps through the same wrapper on the archived sheet. Left and right compositions generate the same candidates. The search scores each distinct move once and lets its support change within 2–35 cards.

All three lane 2 stalls retain the same score and no downhill swap. Their score and best-neighbor pairs are 398/398 for paired-48 English, 114/115 for paired-48 Finnish, and 69/71 for scrambled-16 Finnish. The English deck has two equal-score neighbors. [Lane 2 comparison](../results/exactmove_2064_20261129/STAGE0.json)

## Four fresh practice sheets

All four planted moves scored zero, with no ties among the 3,402 legal neighbors per sheet. The lowest wrong scores were 128, 124, 65 and 60. Each median below uses 20 seeded draws. Random moves started at the planted support size.

| Sheet / size | Distance 1 | 2 | 4 | 8 | 16 | Random |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EN1 / 10 | 275.5 | 426 | 632 | 758.5 | 897.5 | 862.5 |
| EN2 / 12 | 289.5 | 459.5 | 646 | 808.5 | 935.5 | 884 |
| FI1 / 12 | 134 | 260.5 | 461.5 | 642.5 | 794 | 758 |
| FI2 / 14 | 171 | 333 | 462.5 | 672 | 840.5 | 860.5 |

| Pilot start | Reads | Nine-body replays | Identical texts | Total CPU s |
| --- | ---: | ---: | ---: | ---: |
| Distance 4 | 6/8 | 7/8 | 4/8 | 43.424 |
| Distance 8 | 2/8 | 3/8 | 0/8 | 27.865 |
| Random | 0/8 | 0/8 | 0/8 | 15.888 |

All ten score-zero runs recovered the planted move. On two EN1 runs, the language reader named 956/1,027 characters correctly with exact re-encryption, below the 98% threshold. Four qualifying Finnish runs each had four certified character differences. Every search stall followed a full neighbor sweep. The six nearby stalls had scores 323–507, distances 7–18 and support 22–33. [Pilot seal](../results/exactmove_2064_20261129/PILOT_SEAL.json)

| Random start | Stall scores | Distances | Support sizes |
| --- | --- | --- | --- |
| EN1 | 500, 516 | 26, 23 | 25, 24 |
| EN2 | 539, 517 | 31, 29 | 31, 24 |
| FI1 | 465, 490 | 31, 32 | 27, 30 |
| FI2 | 522, 463 | 35, 34 | 35, 34 |

The single predeclared two-support-card kick on the first random stall lowered its score from 500 to 495 in 1.623 CPU s. It still produced no legal key. Distance moved from 26 to 32 and support from 25 to 31. With 0/8 random reads against a 5/8 requirement, P7 A and B, all controls, and Stage 3 had zero runs. [Kick](../results/exactmove_2064_20261129/KICK.json) · [Closeout](../results/exactmove_2064_20261129/CLOSEOUT.json)

The run started at 03:48:43 UTC. Research and retention checks finished within 445 awake seconds. The exact scorer and reader, frozen development sheets, and final decks and moves remain in ignored storage. The corpus and framing inputs retain their step 2062 pins. The run used synthetic practice data throughout. [Retention](../results/exactmove_2064_20261129/RETAINED.json) · [Reproduction](../results/exactmove_2064_20261129/REPRODUCE.md)

NEXT: Test exact descent from fixed-budget co2012-v1 prefix scouts on fresh true-deck practice sheets.
