# W125 — Distinguish two column passes from a single pass (Codex worker, GPT-6.2 Sol, 15:34:57–16:09:48 UTC, 2026-12-03)

## Result

The original 20-rank stencil predicted every length-136 break in 16/16 reused-order plants. Neither of the two 16-case controls qualified.
The expanded model menu found distinct-order explanations for 8/16 reused plants, so the original stencil is a consistency filter.
A different 20-anchor layout identifies both passes and the width exactly in this menu. It recovered all 256 fresh keys and held-out rank maps.
Seven extra anchors protect against any change to one pass when at most two ranks are ambiguous. A fresh full-menu check also passed all 128 cases.
The screen used only synthetic rank data.

## Test as fixed before running

Fixed on 2026-12-03 at 15:36:26 UTC. The targeted ledger and map search found I2151-5 and I2147-3 and the historical `adfgx-direction-stream` packing test. The M67-DG ledger entry uses a two-pass route to name glyphs in an alphabet, a different observable. W020 and W035 transfer correspondence links and signed cuts under a single ragged pass with width supplied. W125 uses absolute occurrence ranks, an unknown width, two applications of the same route, and a disjoint holdout without any rank disclosures in the primary arm. [Check 2151](../check/CHECK_2151.md), [W020](WORK_W020.md), [W035](WORK_W035.md)

- Generate 16 matched triples, four at each width in 5–8, using case numbers 1–16 and `random.Random(20261203153500 + 100*case + stream).sample(range(width), width)`. Stream 1 supplies the first order, stream 2 supplies an independent second order, and any coincident draw is retained. The three arms use first order twice, first then independent second order, and first order alone, respectively. Orders are fixed across all three lengths within a case. In each pass write the input row-major, read columns top-to-bottom in the selected order, and include the short tail in its physical columns without padding. A second pass starts from the first output at index zero. Source ranks and positions are zero-based.
- At lengths 98 and 117, disclose source ranks at output positions 0, 1, 2, 11, 12, 23, 37, 53, and the final two cells. Give the primary solver the positions and ranks and exhaust all `5!+6!+7!+8! = 46,200` reused-order settings per packet, 2,217,600 setting–packet pairs across the 48 packets. Keep all survivors. The stage writes and hashes each survivor's forward and inverse permutations for length 136 before grading reconstructs the holdout from its commitment. The seeds are public and make the stages reproducible.
- Grade every adjacent output pair at length 136, covering offsets `0..134` with an edge indexed by its left cell. Record consensus on the ordered pair of source ranks, the signed difference, and the break indicator. For a route of width `w`, a break is a signed difference other than `+w²`, the stride within two consecutive reads of the same interior column. Judge controls against that same stride using their planted width. Also record how many consecutive source ranks remain consecutive in the output, in either direction. A consensus prediction requires a nonempty survivor set and agreement among every survivor on the scored quantity. The exact menu qualifies if at least 12/16 reused positives cover at least 90% of true break locations by consensus with zero wrong break or non-break calls, and at most 1/16 controls qualifies in either arm. A complete run that satisfies the counts earns TOOL, with excess control passes classified UNCLEAR and too few positive passes with both controls in range classified NOTHING. A replay discrepancy is UNCLEAR and an unfinished search leaves the affected result UNKNOWN.
- For the secondary ambiguity score, supply two true holdout anchors at fixed output positions 29 and 89, each mixed with two distinct alternative ranks from the same length. For arms indexed 0–2 in the order above and probes indexed 0–1, sample decoys from the other 135 ranks using stream `10 + 2*arm + probe`. Sort the three options and filter the full primary survivor set by membership at both sites. Score the same quantities on edges touching neither disclosed site. Report survival and qualification separately, with the same case threshold applied to the smaller denominator. This sensitivity score cannot qualify the primary menu.
- Independently enumerate the same candidate menu using physical grids and replay every surviving forward and inverse map. Also exhaust all one-pass orders and all ordered pairs of pass orders at widths 2–4 and lengths `0..4*w+1` inclusive and compare the physical and arithmetic maps in both directions. Use a second count check at length 136. Within a second-pass column the first tape is traversed by steps of `w`; a step crossing a first-pass column boundary breaks the stride. At these lengths each first-pass boundary contributes one edge per second-pass column, and the second-pass joins also break the stride. Compare to `w²−1` breaks for either two-pass arm and 135 for the single-pass arm. Cap each stage at 180 seconds in one process. This synthetic discrimination benchmark uses no text, Eye labels or owner plaintext-recovery gate.

## What was run

Python 3.9.6 on PATH ran each stage in one process. No additional dependencies were required. Each candidate solver used synthetic ranks drawn by the declared seeds. The input and prediction SHA-256 pins are in the receipts, with larger generated packets retained under the ignored `generated/work_W125/` directory.

| Run | Candidate accounting | Measured seconds |
| --- | --- | --- |
| Primary | 46,200 reused models per packet, 48 packets and a complete literal replay | 0.030 generate, 1.046 fit, 10.353 grade |
| Follow-up 1 | 46,200 singles and 1,651,636,800 ordered pairs per packet, 64 packets and a second exact sieve | 0.046 generate, 12.840 fit, 15.042 grade |
| Follow-up 2 | Same full menu for each of 128 packets and both 20-rank layouts | 0.082 generate, 49.864 fit, 47.403 grade |
| Follow-up 3 | All eligible second orders and exact first-order multiplicities for 64 packets and three panels | 18.966 total |
| Follow-up 4 | 256 exact and 256 random ternary training packets, 2,368 one-pass transposition neighbors, and 82 full-menu replay packets | 0.717 generate, 0.363 fit, 20.076 grade |
| Follow-up 5 | Full menu within two errors on 16 calibration and 64 fresh validation packets, in both search directions | 12.937 calibrate, 37.792 validate |
| Follow-up 6 | All 2,493,600 one-pass transposition rivals with literal replay across three schedules | 27.399 generate, 44.266 grade |
| Follow-up 7 | All 3,303,181,200 unilateral rivals by exact pruning, with an independent complete sieve | 200.095 total |
| Follow-up 8 | Full menu within two errors on 128 fresh validation packets, in both search directions | 74.294 total |

Regenerate from the repository root with these commands, in the order shown. Keep the generated directory ignored with its local `.gitignore`.

```sh
mkdir -p generated/work_W125
printf '*\n' > generated/work_W125/.gitignore
for script in rank_transfer competing_orders anchor_layout; do
  for stage in generate fit grade; do
    python3 -B "scripts/work/W125/$script.py" "$stage" || exit
  done
done
python3 -B scripts/work/W125/break_profiles.py
for stage in generate fit grade; do
  python3 -B scripts/work/W125/prefix_and_grid.py "$stage" || exit
done
python3 -B scripts/work/W125/redundant_anchors.py calibrate
python3 -B scripts/work/W125/redundant_anchors.py validate
python3 -B scripts/work/W125/transposition_certificate.py generate
python3 -B scripts/work/W125/transposition_certificate.py grade
python3 -B scripts/work/W125/unilateral_certificate.py
python3 -B scripts/work/W125/full_menu_robustness.py
```

## Results

### Original W125 screen

| Arm | Exact-anchor qualifying cases | Ternary holdout qualifying cases | Reused-order candidate sets |
| --- | ---: | ---: | --- |
| Reused order | 16/16 | 16/16 | One survivor in every case |
| Independent second order | 0/16 | 0/16 | Empty in every case |
| Single pass | 0/16 | 0/16 | Empty in every case |

The primary hits include 2,160/2,160 exact neighboring rank pairs, 680/680 true breaks and 1,480/1,480 non-breaks. The ternary holdout filter retained every reused plant and gave all 662 true breaks among the graded edges. As the original training survivors were already unique, those holdout probes did not test ambiguity in the training ranks. All 11,448 tiny forward/inverse cases and both full survivor sieves agreed. [Script](../../scripts/work/W125/rank_transfer.py), [receipt](../../results/work/W125/rank_transfer.json)

### Expanded menus and column coverage

All 64 Follow-up 1 plants survived the full menu. Training evidence identified the class in 8/16 reused, 16/16 independent, 16/16 single and 15/16 adjacent-swap cases. Seven reused cases admitted one distinct competitor, and the remaining ambiguous reused case admitted three. The two or more explanations made different full rank maps at length 136. The sole adjacent-swap case with a reused explanation failed the primary break score. Eighteen tiny oracle packets verified both expanded search directions. [Script](../../scripts/work/W125/competing_orders.py), [receipt](../../results/work/W125/competing_orders.json)

| Fresh arm | Class unique with original stencil | Class unique with column coverage | Exact key unique with column coverage | Reused-order break score with column coverage |
| --- | ---: | ---: | ---: | ---: |
| Reused order | 16/32 | 24/32 | 24/32 | 32/32 |
| Independent second order | 32/32 | 32/32 | 24/32 | 0/32 |
| Single pass | 32/32 | 32/32 | 32/32 | 0/32 |
| Adjacent swap | 28/32 | 30/32 | 24/32 | 2/32 |

The coverage stencil cleared all eight width-7 reused ambiguities. All eight width-8 reused cases still had distinct-order competitors and the stencil missed the registered 28/32 threshold. In every surviving width-8 distinct explanation for a reused plant, the second order was the generating order and the first order differed. Some first-pass columns remained unprobed in the intermediate tape. [Script](../../scripts/work/W125/anchor_layout.py), [receipt](../../results/work/W125/anchor_layout.json)

### Break profiles and what they determine

Full break tapes at length 136 alone admitted a distinct-order competitor for every reused plant. The number of distinct-order competitors was 23–46 at width 5, 94 at width 6, 286–572 at width 7, and 40,319 at width 8. The original three-length panel also admitted competitors in 16/16 reused cases. Intersecting with the original exact ranks left one ambiguous case if only length-136 breaks were known, or zero if breaks at all three lengths were known. For that surviving length-136 case, the two full rank maps differ despite identical break locations. [Script](../../scripts/work/W125/break_profiles.py), [receipt](../../results/work/W125/break_profiles.json)

At a tested length a first-pass boundary at intermediate position `b` causes one break in each second-pass column. Their intermediate left indices are exactly `b−w,…,b−1`. Every second-pass join also breaks the stride. This gives `w²−1` break locations and makes the first-pass contribution depend on the sequence of column heights. Keeping the second order fixed and permuting first-pass columns of identical height profiles preserves all breaks in that panel. At width 8 and length 136 all columns have height 17, so any of the 40,320 first orders has the same break tape for a fixed second order.

The eight-length panel 136–143 identified a unique model for every two-pass case. There is also a direct argument. For each width this panel has a rectangular length `w*H` with `gcd(H,w)=1` (140, 138, 140 and 136 for widths 5 through 8). Split its breaks at the known second-pass joins. Within a second-pass column `c`, the crossing row for cut `k*H` is `floor((k*H−1−c)/w)`. As `k` runs from 1 to `w−1`, the nonzero remainders visit every threshold between adjacent physical columns. The crossing rows therefore distinguish every second-pass column. Knowing that order recovers the first-pass height vectors from the other panels, whose distinct remainders distinguish every first-pass column. This inference requires independently observed break positions over the whole panel.

### Exact reconstruction and ambiguous training ranks

Follow-up 4 recovered all 256 full keys and all 34,816 held-out ranks with the same total number of training anchors as W125. Its direct decoder agreed with the 82 independent menu replays and all 478 first-column and height-pattern checks. All 256 cases also retained unique keys with two randomly generated ternary training anchors.

An adversary choosing the ambiguous rank positions does better. Across the 64 reused plants, the closest one-pass transposition was one anchor away in 31 cases, two away in 27, and three away in six. Every one of the 58 adversarial masks constructed from a one- or two-anchor rival retained both classes. All 58 still qualified on breaks when scored using reused-order candidates alone. [Script](../../scripts/work/W125/prefix_and_grid.py), [receipt](../../results/work/W125/prefix_and_grid.json)

### Redundant rank anchors

The five-point supplement removed all 150 wrong-class calibration rivals. On fresh validation it increased class robustness from 3/32 to 26/32 for reused plants and from 18/32 to 32/32 for adjacent-swap plants. The six residual cases were all width 8. The supplement missed the 28/32 reused threshold. [Script](../../scripts/work/W125/redundant_anchors.py), [receipt](../../results/work/W125/redundant_anchors.json)

The exhaustive transposition selector found seven additional ranks. Their positions in selection order were `(117,21), (98,44), (98,64), (117,112), (117,37), (98,50), (98,74)`. The 20-anchor stencil protected 1,990,536/2,493,600 plant–rival pairs. The five-point supplement protected 2,463,168, and the 27-anchor stencil protected every pair. The disjoint constraint packing requires at least three extra anchors, so the exact minimum for this transposition menu lies between three and seven. [Script](../../scripts/work/W125/transposition_certificate.py), [receipt](../../results/work/W125/transposition_certificate.json)

The 27-anchor stencil also protected against all 3,303,181,200 rivals obtained by replacing one entire pass order while holding the other fixed. The 20-anchor stencil left 881,784 of these pairs at Hamming distance at most two. The prefix-cost search and independent bitset sieve agreed across every plant and both choices of altered pass. [Script](../../scripts/work/W125/unilateral_certificate.py), [receipt](../../results/work/W125/unilateral_certificate.json)

| Fresh full-menu arm | Class unique with up to two ambiguous ranks, 20 anchors | Class unique with up to two ambiguous ranks, 27 anchors | Key unique with up to two ambiguous ranks, 27 anchors |
| --- | ---: | ---: | ---: |
| Reused order | 2/32 | 32/32 | 32/32 |
| Independent second order | 32/32 | 32/32 | 32/32 |
| Single pass | 32/32 | 32/32 | 32/32 |
| Adjacent swap | 17/32 | 32/32 | 32/32 |

In the fresh full-menu search all 320 wrong-class rivals within distance two on the 20-anchor stencil changed just one of the pass orders. The 27-anchor stencil removed every wrong-class and same-class alternative in these 128 packets. This is a finite validation against changes in both orders, width and pass count. The universal certificate is for changes confined to one pass. [Script](../../scripts/work/W125/full_menu_robustness.py), [receipt](../../results/work/W125/full_menu_robustness.json)

## Follow-up 1 as fixed before running

Fixed on 2026-12-03 at 15:39:21 UTC after the primary result. Ask whether the exact training anchors distinguish one pass, two reused passes, and two distinct passes when the solver admits all three models. Reuse the primary training packets without their holdout probes. Add 16 fresh near-null cases, four per width in 5–8, with IDs N01–N16. For index `i` use `Random(20261203153900 + 100*i + 1)` to draw the first order and `Random(20261203153900 + 100*i + 2).randrange(w-1)` to choose an adjacent pair of emission slots to exchange for the second order. Apply this same pair of orders at all three lengths. Generate their exact anchors and holdout commitments under the same geometry.

Exhaust 46,200 single orders and 1,651,636,800 ordered pairs per packet, including the 46,200 reused pairs, by exact pruning over widths 5–8. For each first order, lift every source-rank anchor to its intermediate offset. That intermediate offset fixes a physical second-pass column and its required emitted start at that length. Enumerate every second order compatible with the required starts by enumerating legal prefixes. Independently enumerate second orders and use each anchor's resulting intermediate offset to constrain the first order's starts instead. Use a bitset index of all first orders for that replay. Replay every surviving map with physical grids and in both directions. Seal the primary expanded-menu survivor keys and permutations before grading. Validate both pruned searches against full Cartesian grids at widths 2–4 at lengths `2*w+1, 3*w+2`. Use identity alone, reversed twice, and identity then reversed, once anchored at position 0 at each length and once anchored at positions `0, n//2, n-1` at each length. Cap each stage at 180 seconds in one process.

An unambiguous case has at least one survivor in its generating class and zero survivors in either other class. A coincident independent draw, if any, is counted in the reused class for this diagnostic. Report unambiguous cases, exact key multiplicity, and distinct length-136 maps. Apply the W125 break score to any reused model surviving a distinct or single case. This follow-up corroborates class identification if at least 12/16 per arm are unambiguous, every planted key survives, and no greater than 1/16 near-null cases qualifies under the reused model. Cross-class cases are evidence of training ambiguity even when their holdout maps agree. The 48 reused packets are an extension of the model menu on the original inputs, and the 16 adjacent-order cases add a fresh control.

## Follow-up 2 as fixed before running

Fixed on 2026-12-03 at 15:43:39 UTC after the competing-order replay. Compare W125's original 20 exact anchors with 20 exact anchors guaranteeing coverage of every final-pass column at both lengths. For length `n` use `sorted({1} ∪ set(range(0,n,n//8)))`. Every column at widths 5–8 contains at least `n//8` cells, so each column interval meets the regularly spaced grid. With the true first order fixed, such a probe inside each second-pass column determines its physical column via the intermediate rank modulo width. Test whether any competitor survives when both orders and the width are allowed to change.

Generate 32 fresh matched groups, eight per width, with IDs 1–32. Use streams `Random(20261203154300 + 100*i + stream)`. Stream 1 supplies the first order, stream 2 supplies the independent second order, and stream 3 chooses the adjacent slots exchanged for the near-null. Use the same first order for the reused, independent, single and adjacent-swap arms in each group. Retain all draws. For both sketches enumerate exactly the same full single/reused/distinct menu as Follow-up 1 and seal all survivor keys before grading. Independently repeat the full solve with the reverse-order bitset sieve and replay every survivor on the physical holdout grid. Report per-sketch class and key uniqueness, cross-class conflicts by width and arm, break-score qualifications under reuse and the paired gain. Call the coverage layout an improvement if it gives strictly more class-unique reused cases than the original, recovers at least 28/32 class-unique cases in each arm, and falsely qualifies at most 2/32 cases in each control arm under the W125 break rule. Cap each stage at 180 seconds in one process. This tests placement at fixed anchor count and is independent of the primary 16-case draw.

## Follow-up 3 as fixed before running

Fixed on 2026-12-03 at 15:45:46 UTC. Ask whether complete break locations, independent of rank values, could rule out a distinct second order. Use the existing 48 primary and 16 adjacent-order keys from Follow-up 1. Supply only break offsets defined by the planted width's `+w²` stride, with no training ranks in this diagnostic. Use panels `(136,)`, `(98,117,136)` and `(136,137,138,139,140,141,142,143)`. The last panel includes all length remainders for each width. For each panel, count every single/reused/distinct explanation at widths 5–8. A single-pass target has every edge marked as a break. For a two-pass target, only a width satisfying `#breaks = w²−1` at each length is eligible. Exhaust every eligible second order and count all compatible first orders exactly from their required column-height profiles.

For a trial second order, match its joins and split the remaining break offsets by second-pass column. In each column the kth remaining break crosses the kth first-pass cut. Convert the break's left edge to its intermediate index `j`. These indices form the integers `b−w,..,b−1` for the unknown first-pass cut `b`, since each comes from a different residue modulo width. Recover the required first-pass column heights from the cut differences. At all lengths each first-pass slot then has a height vector and accepts precisely the physical columns with that vector. Multiply the factorials of the matching bucket counts to count all assignments. This enumerates both pass orders without expanding every first-order assignment. Separately reconstruct cuts from intersecting the physical middle-edge intervals and compute their full signatures with a representative first order. Audit the solver against all single orders and all ordered pairs at widths 2–4 for lengths `w²..w²+w−1`, for both one fixed remainder and the full panel, including checks of the physical break count.

Report a reused case as uniquely identifying its class only if the break panel admits at least one reused explanation and no distinct or single explanation. Report the exact alias count and the fixed-second-order lower bound from permuting first-order columns with the same height vectors. A surviving distinct-order witness refutes identification for its packet. Zero distinct witnesses in a panel is an exact result for the tested break tapes and menu. Replay every stored witness physically, including its forward and inverse maps and any rank differences from the generating route. Separately intersect each panel with the full, sealed exact-anchor survivor lists from Follow-up 1 and count which training aliases still survive. Cap each stage at 180 seconds in one process. This tests the information in already observed exact break positions. W125's primary score predicts break positions from supplied ranks.

## Follow-up 4 as fixed before running

Fixed on 2026-12-03 at 15:50:11 UTC after Follow-ups 2 and 3. Replace the original 20 anchors with the first 13 cells at length 98 and positions `14,28,42,56,70,84,98` at length 117. Infer the width and pass count from the positive signed difference repeated in the length-98 prefix. With two passes the within-column stride `+w²` appears at least `min(13, floor(98/w))−w` times. A step crossing a first-pass cut has signed difference `w*(w − height_of_previous_column) + (next_column − previous_column)`, which is negative for these lengths. The 13-cell prefix has at most one second-pass join. A single pass instead repeats `+w` and its joins are negative. The two stride menus are disjoint.

For two passes, the order in which source residues modulo width first appear in the prefix gives the first order, with the sole remaining residue appended if necessary. Within the first second-pass column the intermediate offsets progress by width, and every first-pass column has at least that many cells. The prefix reaches the penultimate first-pass column because either it contains the whole first second-pass column or the maximum penultimate start `98−2*floor(98/w)` is at most `12*w`. A partial next second-pass column only revisits the first residue within this prefix. With the first order reconstructed, lift each length-117 anchor to its intermediate rank. The regular grid hits every interior second-pass column, since their starts lie in `14..89` and their lengths are at least 14. The length-98 anchor at offset zero identifies the leading second-pass column. Any remaining column is last. Sort by the recovered starts at length 117 and replay all 20 anchors to accept the key. For single pass use the same second-stage rule directly on the source ranks. This is an exact decision rule on the full width 5–8 menu for valid exact data.

Generate 64 fresh matched groups, 16 per width, with IDs 1–64 and seed `20261203155000 + 100*i + stream`. Use the same stream and arm assignments as Follow-up 2, and retain every draw. At length 136 score the exact full maps and all break predictions. Examine two cases of rank ambiguity. For every case, use stream `20+arm_index` to choose one anchor in each training length and two distinct uniformly sampled alternative ranks at each. Exhaust the nine allowed assignments, replaying all surviving models. For each reused case also exhaust the `2*binom(w,2)` one-pass transposition neighbors, changing exactly one pass by exchanging two emission slots. Record the minimum Hamming distance in the 20-rank signature. If a distinct competitor lies within two ranks, use a minimum-distance witness with ties resolved by first pass before second and lexicographic slot pair. Mask the differing anchors and, if needed, the earliest unchanged anchor to make exactly two. Each option set contains the true and rival ranks when different and is completed by the lowest unused ranks at that length. This construction is a worst-case ambiguity control.

The exact decoder qualifies only if every fresh case gives the generating key and exact holdout, all physical forward and inverse replays agree, and the complete reverse-order sieve independently agrees on the first four groups of each width. Also replay all nine ternary assignments on the first width-5 reused and width-8 adjacent-order packets with the reverse-order sieve. Report ternary fit and class ambiguity separately from break-score qualification. Independently validate the bounded geometric inequalities at all four widths. Cap each stage at 180 seconds in one process. This tests exact or set-valued source-rank evidence on synthetic cases and supplies no Eye anchors.

## Follow-up 5 as fixed before running

Fixed on 2026-12-03 at 15:54:43 UTC after the random and adversarial masks. Ask how many fixed extra exact-rank positions would protect the 20-anchor stencil against two arbitrarily ambiguous ranks. Two true ranks can share their option sets with a rival precisely when the two signatures differ at no more than two disclosed positions. Use the first four groups per width of Follow-up 4, reused arm only, to choose extra positions. Exhaust every legal single or two-pass model within Hamming distance two of the exact 20-rank signature. Keep all cross-class competitors. Repeatedly add the rank position, among all unused positions at lengths 98 and 117, that separates the most still-unresolved calibration competitors. Break ties by earlier length and position, skip locations with zero gain, and stop at eight added positions or when every cross-class competitor is at distance at least three. Record and seal the chosen sequence before generating validation.

Generate 32 fresh matched groups, eight per width, with IDs 1–32 using `Random(20261203155400 + 100*i + stream)`, with first-order stream 1 and adjacent-swap stream 3 as in Follow-up 2. Compare reused and adjacent-swap plants. Search the complete width 5–8 menu for all models at distance at most two on the original 20 anchors, then replay each survivor at the sealed extra positions and update its distance. Independently enumerate by fixing the other pass first. Both searches may use a start-position bitset index whose Hamming states represent at most zero, one or two violations, updated for each anchor. Compare these states with literal enumeration at widths 2–4 for lengths `2*w+1, 3*w+2` and sites `0,1,n//2,n−1`, for identity single, reverse twice and identity then reverse. Physically replay every final survivor. An exact class-robust case has no wrong-class key at distance two or less, while same-class key ambiguity is counted separately. The fixed augmentation qualifies if at least 28/32 cases in each validation arm are class-robust within eight added positions. Cap each stage at 360 seconds in one process. This experiment uses noiseless correct ranks or lists containing the true ranks. It does not certify performance under incorrect anchors.

## Follow-up 6 as fixed before running

Fixed on 2026-12-03 at 16:00:19 UTC after the fresh redundancy test. Seek a finite two-ambiguity certificate against every one-pass transposition, including nonadjacent pairs, rather than choosing anchors from another draw. For each of the 46,200 reused plant orders and each of the `2*binom(w,2)` rivals, form the exact support of differing rank values at lengths 98 and 117. Swapping two same-height columns changes the two emitted intervals. Swapping columns of unequal height also moves the intervening intervals. For a first-pass swap, pull back that support through the common second-pass permutation. There are 2,493,600 ordered plant–rival pairs in this narrower competing family.

Certify a schedule only when it intersects every support at least three times. Report the exact protection of the unaugmented stencil and the five-point augmentation from Follow-up 5. For a universal augmentation, deduplicate identical unmet support constraints with the same residual count. Greedily add the position covering the largest number of still-unmet constraints, breaking ties by earlier length and position, until all are met or a cap of 20 extra positions is reached. Report the greedy cost and a lower bound obtained by packing disjoint unmet supports in order of increasing size, then by the support's numeric bitmask. This selector makes no claim of an optimal schedule. Replay the three schedules directly against literal forward rank values for the entire 2,493,600-pair menu. Also check the complete supports for every tiny width-2–4 pair and both swap placements at lengths `w²` and `w²+1`. No broader error-correction claim follows. Cap each stage at 360 seconds.

## Follow-up 7 as fixed before running

Fixed on 2026-12-03 at 16:03:00 UTC after the transposition certificate. Hold either pass fixed to the reused plant and permit any different order for the other pass. Compare the 20-anchor stencil and the certified 27-anchor stencil from Follow-up 6 against all `2*sum(w!*(w!−1)) = 3,303,181,200` such ordered plant–rival pairs at widths 5–8. Select no additional sites. For a fixed-pass comparison, an observed rank specifies the emitted start of one physical column of the altered pass. Traverse subsets of emitted columns, adding one column at a time. Charge a mismatch per observation whose required start disagrees at the time its column is placed. For each prefix the total emitted size at either length depends only on the subset. Keep all orders with cumulative cost at most two, and count the rest as protected. Recheck all counts with the Hamming-state bitset index of column starts, deriving the constraints from literal position tags. Check all retained rivals on physical forward tapes. For a separate tiny oracle use widths 2–4, lengths `w²,w²+1` and sites `0,1,n//2,n−1`, and compare against exhaustive literal tapes for both choices of the altered pass. Cap the stage at 360 seconds.

The 27-anchor stencil qualifies for this family only with zero wrong-class neighbors within Hamming distance two. Report one physical witness per width and altered pass if any survives. This extension covers arbitrary changes confined to one pass and leaves jointly changed orders outside the certificate.

## Follow-up 8 as fixed before running

Fixed on 2026-12-03 at 16:05:06 UTC, after the transposition certificate. Test the fixed 27-anchor stencil against the full alternative menu on 32 fresh matched groups, eight per width, including independent and single-pass controls. Use `Random(20261203160500 + 100*i + stream)` and the four arms and stream assignments from Follow-up 2. Run the exact two-direction Hamming sieve from Follow-up 5 at the base 20 anchors. Grade every candidate within distance two on the seven previously sealed extra sites. A wrong-class candidate may change both orders, width, or pass count. Count such candidates explicitly and distinguish them from same-class key ambiguity. Physically replay all candidates and disclose any wrong-class witness that remains. The fresh benchmark qualifies if at least 30/32 cases in each arm have zero wrong-class candidates within two ranks under the 27-anchor layout. Report any residual cases even if the threshold passes. Cap the stage at 360 seconds in one process. This tests a fresh finite set against the complete competitor menu.

## Limits

These results apply to the stated row-major fill, top-to-bottom ragged column read, and a reset at each length. Width is in 5–8, and each pass uses one order shared across lengths. Exact reconstruction assumes independently supplied occurrence ranks. A three-option mask includes the true rank by construction. Incorrect anchors, other routes, and evidence without independently sourced ranks are outside these tests.

The original break score checks consistency of the reused model. Distinct second orders can match all its training anchors and, in one tested case, its length-136 break tape. Complete break panels require more independent information than the primary rank disclosure.

W125 generated synthetic rank tapes only. It recovered no plaintext, used no Eye data and did not run the owner’s plaintext recovery gate. With an unconstrained source string, applying any candidate route’s inverse gives a source that re-encrypts to the observed tape. The fixed screen, complete-menu counterexamples, reconstruction proof and redundancy tests answer what this item can establish under supplied ranks. The useful evidence still missing for an Eye application is a defensible source of occurrence ranks.

## Next

Audit any independently proposed source of rank anchors against the 20-position exact stencil and the seven extra positions. About 45–60 minutes once a source with fixed rank and framing rules exists.

WORK_SUMMARY id=W125 verdict=TOOL readable=no gate=none eye_data=no minutes=34
