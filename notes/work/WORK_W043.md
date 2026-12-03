# W043 — Test cyclic pools with one omitted draw per body (Codex worker, GPT-6.2 Sol, 2026-12-03 09:11:11–09:18:49 UTC)

## Result

The nine Eye suffixes after the first 24 body glyphs have 1,802 label pairs that need at least two insertions in one body to restore alternation.
A 22-coloring separates every such pair, and an independent physical-coordinate replay verified the coloring and a 20-clique.
The pairwise test therefore leaves the model with at most 30 pools and one omitted draw per body viable at cutoff 24.
Whether a single omission in each body can satisfy all the pairs together remains unknown, as do the actual encoder and plaintext.

## Test as fixed before running

Frozen at 2026-12-03 09:12:51 UTC. The only Eye inputs are `data/derived/trigrams.csv` for the screen and `data/derived/messages.json` for the independent replay. Use E1,W1,E2,W2,E3,W3,E4,W4,E5 and the 83 labels 0 through 82. Exclude the panel marker at index 0. Body offset 0 is CSV and JSON trigram index 1. Screen body offsets 24 onward, beginning at trigram index 25. Never join bodies. Use the existing corpus conventions and read-only physical extraction helper. [Corpus conventions](../../data/README.md)

The family has at most 30 disjoint pools with shared membership. After a common warm-up of 0 through 24 observed body glyphs, each activation advances its pool by one in a fixed cyclic order. Interleaving and starting phases are arbitrary. A body may omit the output of one activation in the entire suffix, with the advance still taking place. The exclusion also allows each body to choose its own fixed order within the shared pools.

For each of 3,403 unordered label pairs, project each suffix onto that pair, checking only bodies in which both labels appear. Put an edge between the labels when one body has at least two adjacent equalities in its projection. Store the first such body in canonical order, the first two faulty gaps in projected order, and the first occurrence of each partner label. A true same-pool pair alternates before omission. Each equality forces an opposite draw into the open gap between its endpoints. Two different such gaps have disjoint interiors, even if they share an endpoint, so one omitted draw cannot repair both. Prepending observed draws to use an earlier cutoff leaves both labels present and cannot insert an observed draw into either interior gap. The cutoff-24 edges therefore hold for every earlier allowed cutoff, even if the single omitted draw fell before cutoff 24.

The menu is one graph with 3,403 pairs across nine separate suffixes. Use W019's 83 degree-ordered greedy clique starts with its deterministic tie breaks. If they give fewer than 31 vertices, try W019's greedy coloring and then greedy DSATUR (maximum saturation, then degree, then lowest label, assigning the lowest available color). If neither uses at most 30 colors, run W019's exact size-31 branch-and-bound with a 600 process-CPU-second cap. An independently verified clique of at least 31 gives SIGNAL and excludes the stated family. A verified coloring with at most 30 colors or a completed exact search proving the clique number at most 30 gives NOTHING for this screen. A coloring supplies only pairwise compatibility. A capped search without a qualifying witness is UNKNOWN and gives UNCLEAR. A failed control or replay blocks grading. Independently re-extract from physical rows, compare all body values and all 3,403 pair classifications, and verify both gaps and the partner presence for every reported clique edge. Check a coloring against the independently reconstructed edge set if one is reported.

Before opening the Eye inputs, run three 30-pool, nine-body plants with balanced pools, independently phased per body and W019's shuffled round-robin scheduling, using seeds 43001–43003 and body lengths `98,102,117,101,136,123,118,119,113`. Append one legal draw to each W019-generated body by advancing the first pool whose label did not end the body. Remove one internal draw after the cutoff per body using seeds 43101–43103, choosing among draws whose pool appears both earlier and later in the suffix and whose immediate neighbors differ. Reinsert and replay each removed draw, verify all known same-pool pairs remain nonedges and require the strict screen to flag at least one true pair in each packet. Compare descriptively with three bodywise suffix-histogram and no-double matched shuffles (seeds 43201–43203, at most 10,000 attempts per body). There is no statistical threshold. The hand projection `AAABB` needs three insertions, so use the two-fault suffix `[0,2,0,2,0,2,1]`, whose `AAAB` projection needs two insertions in distinct gaps sharing one endpoint. Its one-fault counterpart drops the first 0. Also check that a missing partner and one fault in each of two bodies cannot create an edge. Exhaustively enumerate deletion subsequences of both phases of alternating strings through length 15 to recover the exact insertion minima for every binary word through length 8, including the empty word. Compare these minima with the adjacent-equality count and verify persistence under earlier cutoffs on tiny words. Replay the reused search on all four-vertex graphs at targets 2 through 4 and its zero-budget path. Use only the scoped W043 scripts, note and compact receipts for new writes.

The targeted idea-ledger and research-map search found I2158-1 and the strict full-body 78-pool certificate. W019's guarded cutoff-24 graph certified 47 labels with just one qualifying fault per edge. W043 requires two faults in the same body, so its edges still hold after allowing one missing output per whole suffix. The earlier tests found by the search did not run that rule. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [W019](WORK_W019.md) · [W019 screen](../../scripts/work/W019/screen.py)

Synthetic-control correction at 2026-12-03 09:16:18 UTC, before opening either Eye file. The initial attempt stopped on the requirement that the strict graph flag a true pair in every random packet. Replaying all three fixed packets gave zero relaxed false edges in each and strict false-edge counts of 0, 1 and 0. An omitted draw can remove the last visible occurrence of a partner or fall outside a projected repeated interval, so the both-present guard can leave it undetected. Keep all original plants, omissions and shuffles. Require at least one strict false edge across the three packets and verify directly that reinserting a single 1 in the one-fault hand control restores alternation while W019 flags its observed version. The Eye graph, cutoff, search and verdict criteria are as originally fixed.

## What was run

Ran the following commands from the repository root with Python 3.9.6. The successful controls started at 09:16:36 UTC and took 3.751 seconds. The Eye screen and physical replay completed from 09:16:44 to 09:16:45 UTC in 0.182 and 0.085 seconds respectively. [Screen](../../scripts/work/W043/screen.py) · [Independent replay](../../scripts/work/W043/verify.py)

```sh
python3 -B scripts/work/W043/screen.py controls
python3 -B scripts/work/W043/screen.py eye
python3 -B scripts/work/W043/verify.py
```

The screen used one cutoff, nine suffix lengths of `74,78,93,77,112,99,94,95,89`, 811 suffix glyphs, 3,403 unordered pairs and 83 greedy clique starts. W019's greedy coloring supplied the qualifying coloring. The script computed the DSATUR fallback eagerly, but only the first coloring was recorded and verified. The exact search was unnecessary and consumed none of its 600 CPU-second budget. The three compact receipts total 120,947 bytes.

## Results

The Eye graph has 1,802 edges and 1,601 nonedges. The verified 20-clique puts a lower bound of 20 on the number of colors or feasible pools for the cutoff-24 graph. Its 22-coloring bounds the graph's chromatic number and largest clique above by 22, so a size-31 clique is impossible in this graph. The independent replay rebuilt 1,036 triangles from the physical rows, compared all 1,027 body values by digest and reproduced all 3,403 pair classifications and all 190 clique edges. [Eye graph and coloring](../../results/work/W043/eye.json) · [Verification and physical coordinates](../../results/work/W043/verification.json)

```text
2 5 6 11 13 19 20 21 22 30 37 40 42 43 47 57 58 64 66 68
```

For the clique pair `(2,5)`, E3 has glyph 2 at body offsets 35, 40 and 61. The open gaps `(35,40)` and `(40,61)` contain neither label. Glyph 5 is present at offset 106. The receipt gives the zero-based row and column coordinates and orientation digits of all four triangles. Each gap would need a separate glyph 5 to make the two labels alternate.

| Plant seed | True pairs checked | True pairs flagged by strict rule | True pairs flagged by relaxed rule | Plant edges | Matched shuffle edges | Shuffle greedy clique |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 43001 | 76 | 0 | 0 | 0 | 254 | 8 |
| 43002 | 76 | 1 | 0 | 0 | 234 | 7 |
| 43003 | 76 | 0 | 0 | 0 | 233 | 9 |

All 27 omitted draws independently replayed in their fixed cycles. The two-fault hand case produced gaps `(24,26)` and `(26,28)`, with the shared endpoint at 26. The one-fault case restored alternation with a single insertion. The absent-partner and split-body cases produced no edge. All 511 binary insertion minima, 3,402 tiny cutoff checks and 192 small graph search checks agreed, and the zero-budget search capped as expected. The shuffles were descriptive controls. The selected Eye witness was inspected as a glyph sequence. There were no plaintext outputs. [Control receipt](../../results/work/W043/controls.json)

## Limits

The coloring is a compatibility witness for the pairwise condition at cutoff 24. Different pairs in a proposed pool partition may require different omitted labels or positions in the same body, and a single fixed cyclic order must also satisfy the complete per-pool sequence. The 1,802 edges persist at any earlier common cutoff, where additional edges may invalidate this coloring. The exact clique and chromatic numbers are both bounded by 20 and 22. Full-model feasibility, later cutoffs, internal resets and changing or overlapping pools remain outside the conclusion.

## Next

For the verified 22-coloring, intersect the missing-label and insertion-position constraints from every within-color fault separately for each body. An empty intersection would reject that particular partition. Budget five CPU minutes.

WORK_SUMMARY id=W043 verdict=NOTHING readable=no gate=none eye_data=yes minutes=8
