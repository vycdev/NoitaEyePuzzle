# W046 — Bound direct riffles in the published glyph order (Codex worker, GPT-6.2 Sol, 2026-12-03T09:13:42Z–2026-12-03T09:19:43Z UTC)

## Result

The four registered left-to-right passage arrows gave 9, 10, 16 and 13 rising runs in their partial inverses.
Every count exceeds the cap of eight runs for three forward riffles, so each window fails all three depth bounds in the published numeric order.
The CSV and JSON replays agreed on all 44 descents, and the closest window had an adjusted unrestricted-null lower-tail probability of .281.
The result is conditional on the fixed chart, direction and direct entrance-map attribution. The copy relationships and underlying cipher remain unresolved.

## Test as fixed before running

Frozen at 2026-12-03T09:16:13Z, before loading either Eye data file or running controls. The inputs are the public orthodox `data/derived/trigrams.csv` and the corresponding `data/derived/messages.json` for replay via `scripts/corpus.py`. The rank chart is the ascending numeric order of the 83 distinct published values in all nine messages, zero-based. The first value in each message is excluded from passage indexing. Use only these four zero-based half-open body intervals from the atlas, in its canonical left-to-right orientation.

| Window | Left body | Right body | Expected distinct pairs |
| --- | --- | --- | ---: |
| P01 | E1 [52,77) | E2 [64,89) | 22 |
| P03 | W1 [28,56) | E2 [33,61) | 21 |
| P09 | E4 [67,101) | W4 [70,104) | 27 |
| P18 | W4 [33,66) | E5 [32,65) | 27 |

Read each canonical arrow as a restriction of the displayed-deck permutation `q[new slot rank] = old card rank`. Invert the aligned map, sort its known right-hand ranks (old cards), and count decreases in the corresponding left-hand ranks (new slots). Record adjacent sorted rank pairs, their glyph values and all aligned zero-based body coordinates. Rebuild the inverse map and descent witnesses by scanning JSON body slices for each right glyph in chart order. Require consistent forward and inverse assignments, the stated distinct counts and exact agreement of both data paths. [Queue](IDEA_QUEUE.md#w046--bound-direct-riffles-in-the-published-glyph-order) · [Passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

A forward riffle cuts a deck at any one slot and interleaves its two packets while preserving each packet's order. Starting from the sorted chart, after each step any contiguous interval of original cards still in order splits into at most two such intervals, because the current cut divides their increasing positions at one threshold. Hence after depth `k` the full inverse has at most `2**k` rising runs. Each observed descent requires a full descent between its two sorted domain ranks, in a disjoint interval of adjacent comparisons. Thus the partial inverse has `1 + descents` runs and can only lower the bound. A replayed result above 2, 4 or 8 runs falsifies the corresponding attribution for that window. A result at or below a cap passes this necessary condition alone. The fixed menu has four arrows and three nested caps, giving 12 deterministic comparisons. It includes no alternative charts, arrow directions, interventions, copy selections or fitted keys. [Gathered idea](../gather/GATHER_2143.md#ideas) · [Checker](../check/CHECK_2143.md)

The hand control uses eight cards cut 4+4 and alternating drops starting with the left packet. The displayed deck must be `[0,4,1,5,2,6,3,7]` (four runs), its inverse `[0,2,4,6,1,3,5,7]` (two runs), and its inverse restricted to positions `[1,2,4,6]` must have two runs with its sole descent from 2 to 4. Generate 32 independent 83-card decks at each depth 1, 2 and 3, using Python's `random.Random(46001)`, a binomial cut from 83 fair bits at each step and packet drops proportional to remaining packet sizes. Replay each cut and drop trace by composing old-slot-to-new-slot maps, independently of the simulated deck arrays. Require matching full permutations and matching run counts within the cap on full domains and on each Eye inverse-domain mask. Use `random.Random(46002)` to draw 4,096 unrestricted full permutations per window and retain exactly the same inverse-domain positions. Check the exact unrestricted null with exhaustive permutations of lengths 1 through 7. A uniform full permutation restricted to a fixed mask has a uniform relative ordering on that mask, so Eulerian counts give the exact inclusive lower tail for the observed run count. The simulations provide a descriptive check. The inferential menu has one lower-tail statistic per arrow (four tests, Bonferroni factor four). Report a SIGNAL only if a window survives the 8-run cap and reaches adjusted `p <= .05`. If all four exceed the 8-run cap, report NOTHING for the fixed attributions. If some survive without a signal or a completed control disagrees, report UNCLEAR. If required inputs or controls cannot be run, report BLOCKED. No gate or decryption trial.

Targeted ledger and research-map searches found no prior fixed-chart inverse-run test on these four arrows. The checked overlaps are prepared-packet Gilbreath ideas, word-driven and fixed tail riffles, and earlier copy-map swap, conjugation and movement bounds. W046 tests arbitrary order-preserving interleavings within the fixed depth bound, using the published rank chart and already known windows. This is a new measurement on exposed data. [Prior audit](../check/CHECK_2143.md) · [Word-driven riffle](../MARATHON67_20261103.md) · [Tail riffle](../VARIABLE_RIFFLE_DECK_20261016.md) · [Earlier sigma bounds](../ISOMORPH_SIGMA_DECK_MOVES_20261024.md)

## What was run

Run from the repository root using Python 3.9.6 on PATH and one serial process.

```sh
python3 -B scripts/work/W046/check_riffles.py > results/work/W046/riffle_bounds.json
```

The first attempt at 2026-12-03T09:17:53Z stopped before computing any passage. The input check looked for the shared opening glyph 66 in the frame cell. The two corpus exports agreed on all 1,036 cells, including that glyph at CSV index 1. I corrected the assertion to index 1, consistent with the frozen `values[1:]` rule. The completed run started at 2026-12-03T09:18:22Z and took 1.504 seconds. The 1.486-second repeat reproduced every receipt field except elapsed time. The 58,910-byte receipt contains the input hashes, inverse maps, descent coordinates and control histograms. [Script](../../scripts/work/W046/check_riffles.py) · [Receipt](../../results/work/W046/riffle_bounds.json)

The hand shuffle gave four runs in the display and two in its inverse and masked inverse. All 96 shuffled plants, 32 per depth, replayed exactly through 192 physical riffle steps. The full inverses attained their respective 2-, 4- and 8-run caps in every plant. The 384 partial inverse checks all respected their caps. The exact null recurrence matched all 5,913 permutations of sizes 1 through 7 by exhaustive counting. The unrestricted comparison used 16,384 full shuffles in total.

## Results

The published values are exactly 0 through 82, so glyph values and chart ranks coincide. The two data paths agreed on 120 aligned cells, 97 distinct pairs counted by window and 44 descent witnesses. A right-hand rank is the input of the partial inverse.

| Window | Distinct pairs | Descents | Runs | Depths surviving | Unrestricted mean runs (simulated) | Exact lower-tail p | Adjusted p | Null draws ≤8 / 4,096 |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| P01 | 22 | 8 | 9 | None | 11.501 | .07020 | .28081 | 40 |
| P03 | 21 | 9 | 10 | None | 11.013 | .35369 | 1.00000 | 103 |
| P09 | 27 | 15 | 16 | None | 14.016 | .95214 | 1.00000 | 0 |
| P18 | 27 | 12 | 13 | None | 13.999 | .37012 | 1.00000 | 1 |

The first descent in each window is shown below. Coordinates are zero-based in the two bodies, with the left position first. The receipt gives both endpoints and all occurrences for every descent.

| Window | Increasing right ranks | Decreasing left ranks | Aligned positions at first rank | Aligned positions at second rank |
| --- | --- | --- | --- | --- |
| P01 | 4 → 11 | 49 → 20 | (58, 70) | (66, 78) |
| P03 | 10 → 13 | 59 → 44 | (51, 56) | (40, 45), (49, 54) |
| P09 | 5 → 6 | 57 → 7 | (68, 71), (94, 97) | (87, 90) |
| P18 | 8 → 10 | 54 → 43 | (59, 58) | (45, 44) |

I inspected all four descent lists and the corresponding control summaries. P01 missed the weakest cap by one run. All 12 deterministic comparisons rejected their window-specific attributions, and zero lower-tail comparisons met the adjusted threshold. No plaintext outputs or recovery gate were part of the run.

## Limits

The deterministic result covers a single displayed transport of up to three successive direct forward riffles, conditional on the published chart and the four canonical arrow assignments. Deeper riffles, different charts, and models relating two separately shuffled entrances remain open. The unrestricted null describes ordering within each fixed domain mask. It supplies no probability for discovering these passages or for their copy attribution. The shared corpus and previously selected windows give four checks on known data.

## Next

For a separate two-entrance model, test whether a cut on each rank axis can separate every inverted pair of observed map points. This is necessary if the two entrances each came from one forward riffle of the chart and the aligned reads share slot positions. Estimated cost is one hour including synthetic controls.

WORK_SUMMARY id=W046 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
