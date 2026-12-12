# W502 — Test whether merged sign pairs transfer across panels (Codex worker, GPT-6, 2026-12-12T05:01:50Z–2026-12-12T05:22:38Z UTC)

## Result

Five learned pairs saved zero tokens on E4, W4 and E5 outside the openings and registered copies. Both adjusted upper tails were 1.
No held-out adjacent pair occurs in two training panels, so changing greedy choices cannot help.
Even restoring all the copies after clock 23 leaves no ordered pair in four panels, the minimum for a rule to pass the reuse test.
The test caught all 24 dense shared-pair plants and no panel-specific controls. It often missed sparse plants after masking.
These results weigh against a recurring literal layer at this density. Rare compounds and signs whose labels change remain possible.

## Test as fixed before running

Fixed before scoring or loading E. W502 only. Targeted searches of IDEAS and research-map for byte pair, BPE, merged signs, I2289-2 and digraph transfer found [I2289-2](../gather/GATHER_2289.md) unrun and I2264-11 on context profiles, no prior identical screen. [W471](WORK_W471.md) studied maximal matches under renaming. Here literal ranks must transfer. No class fitting, decoding of language or key recovery. All panels and A were previously exposed.

Use Batch 24 E, independently reconstruct the triangles and check W346 controls.load_corpus. Use W346's table-checked A, masking both legs of all 18 spans and [0,24). Freeze those cells for N and split at each hole. Train only on first six panels in natural order. Count current ordered token pairs by nonoverlapping left-to-right replacements per run, sum over panels and require ≥2 training panels. Greedily choose largest sum, then least concatenated expanded rank tuple (then left and right expansions, then IDs if necessary). Mint one new ID, repeat to exhaustion or 16. Apply in order to E4,W4,E5. Savings S = net token reduction, U = number of rules used at least once on test, D = number used in ≥2 distinct test panels, including intermediate applications. Verify by reversing all merges and separately scanning original intervals. Check overlap, holes, ties and broken predictions.

For each packet refit in each of 999 N (uniform multiset on free positions by panel with rejection of any doubles including seams) and 999 R (independent uniform full 83-rank permutations of each entire panel, preserving every local repeat, same cuts). Two primary upper tails on S, inclusive plus one, Holm .05 over both, require both and D≥3. U and D distributions descriptive. One split, one cap, no best depth selection. SIGNAL only for this conjunction with calibration and checks, NOTHING for calibrated miss, UNCLEAR on failed calibration/check or cap on computation.

C before Eye interpretation. Synthetic lengths per queue and same mask (geometry checked from A), leading rank of glyph 66 from chart, uniform 83-rank background excluding immediate repeats. Draw four directed digraphs from eight different random ranks, shared in positives, independently per panel in negatives. Randomize two copies of each among eight disjoint legal free edges per panel sampled by shuffling starts and taking compatible ones, retry if necessary. Fill background conditional on no doubles including joins. Check plants independently. 24 independent packets each arm, run full test on each with own nulls. Require ≥18 positive and ≤2 negative calls. SHA256 W502|arm|case as big endian integer for Python random.Random, cases from 0, pos/neg for plants and packet name with index followed by -N/-R for nulls (eye-N/eye-R for E). Draw in natural panel order.

### Follow-up 1 — bound the best possible split and dictionary

Before seeing the Eye score, fix an algorithm-independent diagnostic. Every expanded rule used on ≥2 training and ≥2 test panels must occur literally on ≥4 panels. Enumerate every substring of length ≥2 with that property, using a separate direct search for the coordinates. Check all 84 splits (six train, three test) with the fixed BPE learner and compare against all eligible literal strings in each split, including an upper bound on savings from marking every test edge that occurs on ≥2 training panels. Count overlapping and nested candidates generously. Repeat descriptively with prefix removed but atlas restored, and full bodies to separate known structure. For the main mask compare the maximum across splits of S, D, and number of ≥4-panel strings (last independent of split) to N and R using original 999 packets each, Holm across six tails. No promotion or change to primary. This tests whether lexical ties, a poor split or a short merge budget could hide a layer meeting the reuse condition.

### Follow-up 2 — fixed training dictionary, exact transfer opportunity

The split bound is zero on the target. Hold the six training panels fixed and ask whether zero savings should surprise us even for this particular learned dictionary. For each held panel list every trained elementary pair whose two letters are both available among free cells. Compute the exact N probability of any hit by counting legal multiset words with/without those forbidden transitions inside runs, respecting fixed seams. For R use the directed graph of distinct held adjacencies, mapping the learned elementary pairs back by a random injection. Use exact first and second inclusion-exclusion bounds on the chance of any hit, sharpen to exact when practicable. Combine independent panels by products. A first match must be elementary, and the earliest matching elementary rule fires, so this diagnostic is insensitive to nesting. Check against exhaustive small words and 9999 conditional draws per law (arms fixed-N and fixed-R). No lower-tail discovery claim. Also tabulate how many units could possibly pass D under the fixed training dictionary and N test inventories alone.

### Follow-up 3 — plants placed before masking

C forces 16 of W4's 19 available cells into compounds. To estimate visibility when positions are chosen independently of A, use four shared disjoint-alphabet digraphs with 1, 2, 3 or 4 copies each per panel, placed uniformly among non-touching edges (no shared cells, successive pairs allowed) in [24,end) before applying A. Same fill, no doubles, SHA arms pre1..pre4, null packet tags pre{dose}.{case}, 24 independent packets per dose. Run unchanged primary including 999+999 draws per packet. Record calls, savings, D, recovery of the four true pairs, and visibility of each planted rule. Descriptive power only, no additional Eye search or gate. Check the high-dose result also against 24 independent panel-specific controls with four copies each (arm local4). Count ≥18/24 and ≤2/24 as in C, no recalibration of primary.

Independently calculate exact geometry probabilities at those doses. For each panel count size-k matchings of the suffix path by number of visible edges. Distribute visible edges among the four planted labels by sampling copies without replacement. Combine panels by dynamic programming, cap panel support at two per side for the reuse criterion and at four pooled for the universal bound. Report probability of ≥3 true pairs with ≥2 training and ≥2 test panels, no true pair with ≥2 training and ≥1 test, and no true pair on ≥4 panels. These are visibility events, not BPE power or significance. Validate on exhaustive tiny paths and a separate Monte Carlo sample of 9999 placements per dose. The fixed mask is treated as external, not regenerated from each synthetic packet.

### Follow-up 4 — rare or reversible compounds

A distributed dictionary could leave fewer than four panels per entry. Test a weaker necessary feature without requiring two training hits. Use the same mask. For every unordered panel pair collect all pairs of matching two-cell windows across them (each window is two consecutive free cells), ordered or allowing reversal. Score maximum number of matches with no cell reused within that panel pair, summed over all 36 panel pairs or only the 18 crossing the fixed split. Separate analyses allowing and excluding equal start clocks because four E4/E5 literal pair matches occur at equal clocks. These eight scores are deliberately generous about dictionary size and do not require a common parse across different panel pairs. Independently solve the packing by branching on conflict edges and by interval scan on one panel tracking occupied cells on the other. Also check the ≥4-panel edge prerequisite with either orientation, both with A and on entire post-24 suffixes, as a descriptive bound.

Use 999 N and 999 R from primary plus 999 permutations independently within equal positive free-frequency groups per panel, applied on free cells only and rejecting seam doubles (arm eye-F). This preserves the prefix, A, free inventories and local equality patterns simultaneously. Holm across 24 upper tails. Treat as exploratory, require all three references for any excess. Verify tiny and unchanged-panel controls, then assess sensitivity on the existing 24 pos and 24 neg packets by repeating the cross-split, different-clock ordered score under all three nulls with the same Holm family size (conservative Bonferroni .05/24 for that score on each law). To avoid dense repeated plant graphs hitting exponential cost, solve only the crossing score on controls and decompose disconnected components exactly. No primary rescue.

### Follow-up 5 — maximum coverage of a shared dictionary

I2289-2 also asks whether merging could substantially shrink the working inventory. Compute the most generous globally consistent literal parse with each selected non-singleton used in ≥2 distinct panels. Unlimited dictionary, arbitrary lengths, disjoint cells per panel, no training or greedy restriction. Independently maximize covered cells, saved tokens, and covered held-out cells when each selected word must be used on both sides (≥1 panel each). A selected length-k word saves k−1 per occurrence. Count distinct labels at positions that can never enter such a word, a lower bound before class mapping. Compare this with the minimum achievable vocabulary including new types (maximize eliminated original types minus selected types). Use the main mask and post-24 without A. Exact finite bounds only, no statistical test. Verify witnesses, small exhaustive cases and independent upper bounds or second enumeration. If a component exceeds 10 million search nodes, retain bounds only. This addresses sparsely distributed compounds without requiring every unit on all nine panels.

### Follow-up 6 — can positives fit the observed free inventories?

Check for all 83×82 directed pairs the number of training and test panels with enough free labels for one or two copies. This is a feasibility upper bound ignoring positions. Then try the weakest direct three-rule positive on the exact Eye margins, requiring one site in two training and two held panels per rule. Sample 24 independent three-rule and 24 four-rule plants (arms margin3 and margin4), choosing rank-disjoint qualifying pairs uniformly sequentially from remaining candidates, and two feasible panels per side uniformly per pair. Reject failed selections, pick disjoint edges inside the required free runs by random sequential placement, permute remaining free labels and reject doubles including seams. Allow 1000 attempts per panel and 1000 dictionaries per case. For 24 negatives (margin0) use fresh N on the same margins. Use the same primary test and C thresholds, sharing the primary 999 N draws since margins and fixed cells are identical, fresh R per case (tags margin{d}.{case}). Also quantify losses to greedy choice, the D requirement and significance separately. Check planted positions and counts and report the particular selection prior. This is a sensitivity test, not a change to the original C criterion.

### Follow-up 7 — trace false negatives on real margins

Before examining the actual conflicts, fix a diagnostic for all 48 positive margin packets and the Eyes. Reconstruct the seed draws and tag the first merge consuming either endpoint of each planted occurrence. For each of the seven missed packets test whether some greedy order can recover ≥3 planted rules in ≥2 held panels, keeping maximum training count, support and cap fixed but allowing any tie. Explore states until witness or exhaustion, 100,000 unique states per packet, recording a witness or UNKNOWN at cap. Also check the largest achievable D on E using the deterministic bound in follow-up 1. Independent replay of witnesses by literal segment matching and reverse expansion. No new p-values, selection, changes to C or application of a fitted tie policy on E.

### Follow-up 7 verification — split losses

Among the 84 recorded splits, 45 permit one boundary and 25 actually save one. Account for the other 20 by recording the first merge consuming the relevant 47 or 17 in each fixed lexical parse. Use no new tie order, alternative model or significance test. Check against the recorded split scores and direct interval replay.

## What was run

From the repository root, using Python 3.9.6 on PATH (python3), the standard library, and installed clang++ as follows.

```sh
export TMPDIR="$PWD/generated/work_W502"
mkdir -p "$TMPDIR" results/work/W502
clang++ -std=c++17 -O3 -Wall -Wextra scripts/work/W502/merge.cpp -o "$TMPDIR/merge"
for script in run splits conditional dose geometry rare coverage margins ties losses check
do
  python3 -B "scripts/work/W502/$script.py"
done
```

All source paths in that command are under [scripts/work/W502](../../scripts/work/W502/). Receipts in [results/work/W502](../../results/work/W502/) include the integer merge traces (left ID, right ID, nine panel counts, IDs from 83), null histograms, split bounds, controls and witnesses. Python seeds use the full SHA-256 digest and decimal zero-based case number, independently per packet. Synthetic C draws sample eight ranks in order, pair consecutive entries, shuffle legal starts and accept disjoint ones, shuffle the eight copies across them and fill remaining cells from the other ranks allowed by the immediate neighbors. Only leading rank 66 is imposed before planting. The unscored background may contain additional accidental matches. In the pre-mask series draw starts by sampling k sorted positions in [24,n−k) and adding offsets 0 through k−1. Simulation arms geom1 through geom4 shuffle those starts among the four types.

## Results

### Fixed split

The 1,027 body values reconcile across CSV, JSON, corpus.py and an independent physical reconstruction joining each upper triple to the reversed lower triple, including partial rows. Ranks here equal values 0–82. After cuts there are 448 cells in 19 runs, with 353 training and 76 test adjacencies. Free lengths are 49, 23, 33, 77, 84, 99, 43, 19, 21. The three held panels retain only 83 cells combined.

| Merge in order | Training panel and start clock | Test applications |
|---|---|---:|
| 47 17 | W2 67, E3 101, W3 41 | 0 |
| 16 44 | E1 86, E2 103 | 0 |
| 35 50 | E3 31, W3 103 | 0 |
| 47 43 | W2 85, W3 67 | 0 |
| 62 9 | W1 98, W3 31 | 0 |

The first merge breaks 13 47 at W2 clock 66, leaving its E1 occurrence unsupported. No sixth rule qualifies. Training saves 11 tokens from 365. The held-out 83 remain 83. Both S and U are zero, as is D.

| Reference | S and U histogram (0 / 1 / 2) | D = 0 | Raw S tail | Holm |
|---|---:|---:|---:|---:|
| N | 910 / 86 / 3 | 999 | 1 | 1 |
| R | 926 / 71 / 2 | 999 | 1 | 1 |

C passed before Eye interpretation. All 24 shared-pair packets called (24–27 saved, 4–7 distinct used, 4–5 used in at least two held panels, both adjusted p=.002). No panel-specific call (23 zero, one single saving, D always zero). Primary took 201.63 s for 49 × 1,999 fits plus checks. Every C++ fit counts disjoint occurrences, checks chosen replacement counts per panel with a separate scan and decodes each run by reverse expansion. Python independently keeps original interval endpoints and scores candidate occurrences from the right, then rewrites from the left. It reproduces all 49 traces and three replicates of each of their two references, plus 3,281 small cases including inserted holes. No language strings were proposed or judged.

### Follow-up 1 results

Every merge consumes one distinct original boundary. Its two flanking ranks must have been adjacent in ≥2 training panels. On the fixed split **none** of the 76 held-out boundaries satisfies this, even retaining 13 47. No different tie, larger budget or deeper merge can save a token under this support rule.

Of 412 different masked ordered pairs, 398 occur in one panel, 13 in two and only 47 17 in three. No pair occurs on four panels, a prerequisite even for a single rule in D, since any longer expanded token contains such a pair. This remains true throughout the 811 post-24 cells with A restored. That alone rules out any four-panel literal digraph in this region.

| Geometry | Fixed S / U / D | Maximum S over 84 | Maximum D | Strings on ≥4 panels |
|---|---:|---:|---:|---:|
| Masked | 0 / 0 / 0 | 1 | 0 | 0 |
| Post-24 | 1 / 1 / 0 | 4 | 0 | 0 |
| Full | 3 / 1 / 1 | 22 | 7 | 38 |

Exactly 25 masked splits save one token and 59 save none. Upper tails for maximum S are .179 N and .154 R (both .924 Holm), remaining four tails 1. This includes all 84 splits in each draw. Direct all-substring enumeration reproduces the support-pruned extension search, and the interval replay checks all 252 observed fits. Runtime 69.58 s. Full-body gains include known openings.

### Follow-up 2 results

With training fixed only 47 17 has both ranks available, and only on E4. D is forced to zero under this conditional N. Exact probabilities of any saving are .046021 N and .054467 R. The independent 9,999-draw checks gave 459 and 575 hits respectively. For R the individual probabilities are .029791, .011707, .013890.

The N recursion tracks named seam and target ranks, grouping other labels by remaining multiplicity and excluding the previous label. For R sum inclusion-exclusion over all 31 nonempty rule subsets. Each numerator counts injective placements of the incident labels on the panel's distinct directed edges, divided by the falling factorial of 83 at the number of incident labels. Combine no-hit probabilities across panels. Exhaustive checks on short words and permutations passed 5,398 cases. Runtime 23.95 s. These conditional results explain why a zero by itself is unremarkable.

### Follow-up 3 results

| Copies per type per panel before masking | Exact chance ≥3 types retain 2+2 | Placement check / 9,999 | Full calls / 24 | Significant S under both / 24 | True types reaching D / 96 |
|---:|---:|---:|---:|---:|---:|
| 1 | .01444 | 146 | 0 | 21 | 19 |
| 2 | .21693 | 2,193 | 5 | 24 | 42 |
| 3 | .57955 | 5,827 | 15 | 24 | 64 |
| 4 | .83694 | 8,332 | 22 | 24 | 76 |

The four-copy panel-specific series gave 0/24 calls in 127.30 s. The learner picked all 384 planted types in training. In each of 96 packets the call agreed with the simple visibility event. Only the four-copy series reached 18 calls. Lack of visible two-panel reuse is the practical bottleneck here. The exact chance that **none** of the four types has two training and one test panel visible is .01342, .00007775, 1.43×10⁻⁷ and 5.09×10⁻¹¹. The chance none has four visible panels pooled is .0001568, 7.21×10⁻¹¹, 1.33×10⁻¹⁸ and 7.15×10⁻²⁸. The Eye absence is incompatible with these literal types recurring in every suffix even before masking. The geometry probabilities describe only this independent placement model.

For each panel, either leave the last suffix cell unused or pair it with the previous cell, recording whether both are free. Given v visible pairs among 4d, the visible count vector x has weight proportional to the product over four types of choose(d,xᵢ), summed at fixed v. Accumulate binary presence by panel. Exact enumeration of 2,388 small path/mask cases and independent counts by marking one chosen edge pass. Geometry took 24.32 s and the four positive series took 94.23, 103.94, 112.90 and 136.59 s.

### Follow-up 4 results

| Match and start clocks | All panel pairs | Crossing split | Raw tails N / R / F for all | Raw tails N / R / F crossing |
|---|---:|---:|---|---|
| Ordered, any | 14 | 4 | .305 / .227 / .312 | .666 / .543 / .690 |
| Ordered, different | 12 | 4 | .515 / .418 / .520 | .661 / .536 / .682 |
| Either order, any | 29 | 11 | .110 / .060 / .105 | .239 / .122 / .268 |
| Either order, different | 26 | 10 | .256 / .166 / .268 | .362 / .202 / .395 |

All 24 adjusted tails equal 1. No unordered pair reaches four panels under the mask. Without A after clock 23 just {63,79} does, with 63 79 in E1 at 82, W4 at 88 (masked) and E5 at 30, and 79 63 in E3 at 108. This lone unordered candidate cannot supply three reusable rules. The ordered different-clock crossing score detected 24/24 positives and 0/24 negatives. Other views are exploratory.

The first identical-panel check was interrupted during exponential enumeration before any score. For long diagonal matches the rerun first checks a disjoint witness against half the cell count rounded down separately on each consecutive stretch, and verifies that diagonal optimum by path dynamic programming. Otherwise it uses the two exact searches. All 521 checks passed. The completed run took 313.06 s. A separate direct enumeration of all match subsets on the Eyes reproduced the eight packing scores.

### Follow-up 5 results

| Input | Words eligible | Cells in eligible words | Maximum cells jointly covered | Max tokens saved | Max held cells with ≥1 use on each side |
|---|---:|---:|---:|---:|---:|
| Masked | 16 | 52 | 50 / 448 | 26 | 8 / 83 |
| Post-24 | 125 | 179 | 166 / 811 | 97 | 34 / 278 |

The 16 masked candidates are 14 pairs and the two triples 18 28 76 and 34 60 63 shared at identical clocks in E4 and E5. Only four pairs can cross the fixed split even with one training occurrence (63 79, 62 64, 80 17 and 46 20). None of these four transfers to a second test panel.

For each word enumerate subsets of nonoverlapping occurrences satisfying support. Bundles conflict if they share a cell or word. Within each connected component branch on the earliest cell and either leave it alone or select one bundle containing it. Verify all three optima by separately including or excluding a highest-degree bundle with memoization. Direct enumeration of all cuts on 256 two-panel binary inputs passed. Largest total visit count for any geometry was 165,016. Runtime 1.19 s. The separate singleton certificate marks a position forced if neither incident edge is shared. Every rank present has such a position, so even the minimum total vocabulary is exactly the original inventory (82 masked, 83 post-24), attained with zero merges. Any nonempty shared parse adds types. A subsequent class map is a different operation.

### Follow-up 6 results

Only 102 of 6,806 directed pairs have both labels in ≥2 panels on each side. All 102 have exactly two eligible test panels. For two copies per panel the number is zero. This makes the original C useful as an implementation check but too dense to emulate these particular inventories.

| Exact margins | Savings significant under both | D ≥3 and called | Chosen true rules learned | True rules used across ≥2 held panels |
|---|---:|---:|---:|---:|
| Three planted | 24/24 | 19/24 | 67/72 | 66/72 |
| Four planted | 24/24 | 22/24 | 89/96 | 89/96 |
| Fresh N | 0/24 | 0/24 | — | — |

Each dictionary drew successfully on the first attempt, with at most 11 fill attempts per panel. The sequential prior favors sets reachable by many legal choices. These controls reuse the target's margins and do not provide additional independent evidence for the Eye claim. Runtime 81.39 s.

### Follow-up 7 results

In the three-rule arm, five planted rules were lost in training and one learned rule failed to transfer twice. In the four-rule arm all seven rule losses occurred in training. In margin3.5, for example, the first merge 18 79 at E5 clock 106 consumed the first cell of 79 64 at 107. Changing only tied choices recovered all planted rules across two held panels in every one of the seven missed packets (6–14 visited states per witness). This used plant identities for the diagnostic, so the misses stand. Independent byte replacements and backward expansion reproduced the original traces and checked all witnesses in 0.93 s. On E the upper bound remains D = 0 for every order.

Of 45 splits with a potentially transferable 47 17, the 20 zeroes all lose it to 13 47 at W2 clock 66. Exactly those splits keep E1 and W2 in training and hold out one of E3 and W3 along with two of the other five panels (2 × 10). Both pairs have training count two and the smaller tuple wins. The fixed primary split has all three occurrences in training. Replay took 0.31 s.

The final check.py audit reconstructed free cells from CSV and atlas data, verified the three split tables, parse witnesses and forced labels, recomputed all primary and sensitivity calls and checked the rare-pair tails. All 15 JSON receipts together occupy 370,498 bytes. No result file exceeds 1 MiB. The compiler reported a denied system cache write but produced the verified local binary, removed after use.

## Limits

The atlas is a fixed, previously published selection. The nulls do not regenerate it. The split holds out applications of rules, with no claim that these panels were previously unseen in the project. Count-preserving and label-permutation nulls both commonly save nothing. The direct bound applies to literal contiguous strings with the stated panel support, and to no larger class of ciphers. Prefix-only compounds, interrupted strings, changing alphabets, within-panel units and sparsely used dictionary entries remain open. No key fit, recovery gate or plaintext trial was attempted.

## Next

No further W502 run proposed. All eligible literal strings and panel splits have been checked. More merges, ties or shuffles cannot change the zero transfer bound. A different rendering model would require a separate prediction.

WORK_SUMMARY id=W502 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
