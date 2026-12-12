# W530 — Test whether low-diversity signs predict physical boundaries (Codex worker, GPT-6, 2026-12-12 09:43:50–10:39:55 UTC)

## Result

The six signs chosen on panels 1–5 occupied 1 of 22 retained end cells and 16 of 160 other cells on panels 6–9.
Only E4 showed enrichment. The average difference was −5.58 percentage points, with neither null supporting enrichment.
The strong positive controls passed 24/24 times, with 1/24 matched false calls. Weaker preferences were easy to miss.
Averaging over all training splits reversed the sign but failed the required comparisons. This closes only the stated positional screen.

## Test as fixed before running

Registered 2026-12-12T09:44:47Z. I2298-7 in notes/IDEAS.md asks about mixed sign values, diversity and position. Targeted searches for successor diversity, restricted successors, distinct followers and row-pair ends in that ledger and data/research-map.json found no identical test. W209 selected one predecessor split for successor prediction on a different partition. Here the unexamined contrast is held physical end occupancy of a class selected entirely on outgoing edges. The corpus and atlas were already exposed to previous research. No key fitting, decoding, phonetic inference or claim of blindness.

Use Batch 25 E, A and native layout. Compare CSV with corpus.triangles and independently reconstructed JSON triangles. Remove raw index 0, keep clock 0 = 66 in the wire. Exclude clocks [0,24) and the union of both legs of all 18 atlas intervals. Count consecutive retained neighbors within each body, including across intact row joins, never bridging holes. On E1,W1,E2,W2,E3 pool the counts and select six ranks with ≥4 edges by ascending exact distinct followers / edges, descending edges then ascending rank. On W3,E4,W4,E5 intersect the final two physical trigram positions per row pair with retained cells, without shifting flags inward. For each panel subtract selected fraction elsewhere retained from selected fraction at flags. Take the equal-panel mean.

One selector, one directional prediction, two required upper tails with Holm .05 (smaller ≤.025 and larger ≤.05). Use 999 each, inclusive (1 + exceedances)/1000. N independently shuffles retained labels uniformly per panel with rejection for any adjacent double including joins, refitting each time. Undefined null selections count against support. Second null samples flags uniformly without replacement within each retained row pair keeping flag counts, labels fixed. Require six eligible, both denominators on all four panels, ≥3 strictly positive panels and both tails. Insufficient data, replay disagreement or failed calibration give UNCLEAR. A calibrated miss gives NOTHING for this prediction. Replay with sets and bitmaps, exact integer contrasts. Report attainable sample sizes.

C uses 24 independent pairs, same lengths, masks, fixed cells and full 999+999 decision. Six random distinct ranks occur once each per training panel at disjoint retained edges, each with its own distinct fixed nonclass follower. Fill other training cells uniformly from nonclass ranks. In each evaluation panel plant each once, putting as many as fit at flags and the rest at random free sites. Fill with nonclass background. Reject doubles throughout. Paired negatives retain training and independently N-shuffle evaluation, matching frequencies exactly. Require ≥18 positive calls and ≤2 negative calls. Use Python Random seeded by big-endian SHA-256 of W530|arm|case. No wider menu earns primary credit.

### Follow-up 1 — Exact power limits and the frequency tie-break

Registered 2026-12-12T09:46:30Z after the primary Eye result. Compute the exact flag law conditional on the selected counts per retained row pair by convolving hypergeometric counts, checked by direct subsets and a second score calculation. Report the exact inclusive upper tail, upper bound on the chance of three positive panels under that law, maximum attainable panel contrasts and the least possible tail. Count observed positives for every size-six subset of the eligible signs, separately for sets retaining all strict repeats (distinct < edges) and exact cutoff ties. This is a feasibility census, with no best-set inference. Report held occupancy for the strict repeats alone and the six highest edge counts alone (rank ties), descriptively. For the training panels compare number of eligible strict repeats and total eligible excess edges (edges minus diversity) to the same primary 999 N refits, as descriptive reference ranks only. No replacement of the primary test.

### Follow-up 2 — Sensitivity at the actual held frequencies

Registered 2026-12-12T09:48:09Z. Keep the selected six and the actual held multisets, including W4's zero. Use the exact conditional flag law from Follow-up 1 and a second conditional model, uniform legal shuffles of the held panels given training (fixed excluded cells, all joins checked). For each separately tilt probabilities by ω to the power of total selected end hits for ω = 1, 2, 4, 8, 16, 32, 64. Report expected hits, probability of three positives, and probability of three positives plus the corresponding exact untilted mean tail ≤.05. These give sensitivity diagnostics for each individual null, without replacing the joint refitted rule. Invert the inclusive lower tail of total hits at .05 to report the one-sided upper odds limit under each explicit model. No signal claim from these secondary calculations. Check legal counts by exhaustive small instances, held total legal counts independently and held hit distributions by independent rejection sampling (50,000 per panel, require maximum absolute probability error below .015). Reuse as exact checks on the two implementations of the physical mask.

### Follow-up 3 — All training splits and a frequency comparator

Registered 2026-12-12T09:50:43Z. This is an exploratory stress test of the split and selector. Take all 126 five-panel training sets with the identical six-sign rule, average the four-panel contrasts over all splits (an undefined split contributes zero). Compare to a six-sign frequency rule on the same eligible signs by decreasing outgoing count then rank. Require positive average diversity score and positive paired improvement over frequency, each exceeding both upper-tail controls (Holm .05 across four tails). Use 999 full N refits and 999 simultaneous flag permutations, same packet across all splits per replicate. Never treat overlapping splits as independent. Report split coverage, recruitment, positivity and the distribution of how often the six include actual repeated followers. Check by independent per-fold selection and direct comparison against accumulated per-cell weights.

Calibration uses 24 cases with six common signs and six distinct fixed followers, one disjoint pair per sign on each panel. Fill remaining retained cells from the other 71 signs uniformly and reject doubles. In positives maximize the number of pair starts on flags subject to six disjoint retained edges, drawing uniformly from the maximizing edge sets. In paired negatives draw uniformly among all disjoint edge sets and permute the same background to match exact panel frequencies. Also use 24 negative packets under N itself. Same 999 per arm, require ≥18/24 positive and ≤2/24 in each negative arm. Any failure of calibration or replay leaves this secondary check unresolved. Even a pass cannot rescue the original prediction.

### Follow-up 4 — Joint sensitivity protocol

Registered 2026-12-12T09:54:16Z before drawing the new packets. Follow-up 2 considered each reference separately. To check the actual conjunction, keep training fixed, give each legal held packet weight ω per extra selected flag and use 5,000 independent packets per dose from the same seven doses. Sample the class count on flags by the two-bin noncentral hypergeometric law, choose sites uniformly conditional on that count, shuffle each class and reject illegal panels. Verify panel probabilities against the exact legal counts (maximum error <.035 per bin) and check class occupancy and score by replay. Keep the primary 999 refitted N scores as a common reference across packets, since all panel inventories, joins to fixed cells and masks stay the same. Apply the original three-panel and Holm rule, integrating over 999 independent flag randomizations via the exact conditional hypergeometric tail and binomial CDF. Check tail calculations against enumeration of the product of panel distributions for the first 25 packets per dose. Report detection conditional on that N reference, Monte Carlo standard errors and how much the replication requirement costs. This models varying positional strength given the actual selector, with no new Eye test or change to C.

### Follow-up 5 — Source of the split reversal

Registered 2026-12-12T09:55:32Z after seeing the positive all-split mean and its failed conjunction. Decompose the all-split diversity and frequency contrasts additively by panel, sign and physical flag type. Use clock 24, interior row ends and final pair ends as mutually exclusive strata. Assign each flag its held class indicator minus the same panel's nonflag average, divided by that panel's flag count and averaged over all 504 held panel slots. Undefined folds still contribute zero. Repeat descriptively dropping clock 24 from evaluation only, then dropping both that clock and the terminal pair's flags, keeping the original baseline. Where a panel has no such flags, report coverage and restrict to panels with support. Separately calculate the effect of deleting each sign's contribution with the nominated sets unchanged. Check by direct fold iteration and by cell weights. Report contribution from the most influential panel and sign and counts of later end hits in the fixed split. These are influence diagnostics with no new significance claim.

### Follow-up 6 — Does the largest single contribution stand out?

Registered 2026-12-12T10:19:28Z after observing the influence of rank 34. Use the maximum additive contribution over all 83 ranks in Follow-up 5, with a complete all-split diversity refit for every N replicate and the same maximum after each row-pair flag permutation. Use 999 of each, both required under Holm .05. Count distinct panels giving positive contributions for the winner, require ≥3, and report exact retained positions, followers and nominations. This diagnostic corrects for choosing the largest rank within the analysis. It is post hoc across analyses and earns no independent signal credit. Verify the score by independent selection and cell weights. Test 24 paired controls, each with a single sign followed by one fixed distinct follower on one intact edge per panel. For positives pick a uniform such edge starting on a flag. For negatives use any uniform retained edge. Match the panel background exactly within each pair, sampling from the other 81 ranks. Reject doubles. Reuse 999 label draws within a pair since the multisets match. Require ≥18/24 positive and ≤2/24 negative calls with the same rule, else the diagnostic is underpowered. No other rank or cutoff trials.

### Follow-up 7 — Sensitivity including mistakes in the six-sign selection

Registered 2026-12-12T10:21:35Z. The original C had perfect training motifs and the tilt calculations held selection fixed. Here preserve every Eye panel multiset and the original mask. Use 512 synthetic cases. Randomly choose six ranks with at least four retained training copies, using no evaluation information. Place two copies of each at intact disjoint training edges followed by one common nonclass follower per sign, choosing panels and followers subject to the actual inventory. Shuffle all remaining retained labels legally and require ≥4 outgoing edges for each planted sign. Incidental repeats are allowed. Use one paired training packet and four independent legal held placements at weights 1 (matched negative), 4, 8 and 16 per planted end hit. Apply the unchanged W530 decision including a fresh independently refitted 999 N reference per case and 999 flag permutations shared across doses within each case. The common N reference is valid across matched inventories. Check all motifs, positions, panel counts, legality, and primary score replays. Report exact and partial six-sign recovery, inadequate held coverage and calls including the negative rate. Also report the fraction meeting the three-panel criterion if the planted set were supplied. This is a power curve, without any further test on the Eye sequence. The generation cap is 10,000 attempts per case, any failure leaves that sensitivity check incomplete.

## What was run

Run from the repository root with system Python 3.9.6, standard library only, one thread per process. The queue's E files are `data/derived/messages.json`, `data/derived/trigrams.csv` and `scripts/corpus.py`. A is `results/eye_passage_context_atlas_20261029/ATLAS.json`. Native layout is `results/rowlayout_1824_20261126/LAYOUT.json`. The W530 scripts write their JSON receipts under [results/work/W530](../../results/work/W530/). The first screen launch stopped at parse time on a stray parenthesis. Removed it before scoring.

```sh
python3 -B scripts/work/W530/screen.py
python3 -B scripts/work/W530/reach.py
python3 -B scripts/work/W530/sensitivity.py
python3 -B scripts/work/W530/folds.py eye
python3 -B scripts/work/W530/folds.py 0
python3 -B scripts/work/W530/folds.py 1
python3 -B scripts/work/W530/influence.py
python3 -B scripts/work/W530/joint.py
python3 -B scripts/work/W530/maximum.py 0
python3 -B scripts/work/W530/maximum.py 1
python3 -B scripts/work/W530/inventory.py 0
python3 -B scripts/work/W530/inventory.py 1
python3 -B scripts/work/W530/verify.py
```

The first three took 139.22 s (2.76 s for the Eye part), 9.57 s and 41.88 s. The primary screen evaluated 49 packets × 1,998 randomizations. All 97,902 randomizations and the observations agreed in the integer score replay. Every refit agreed on eligibility and ordering. The selectors use successor sets versus bitmaps built by a streaming scan that resets on masked sites. The score uses membership by cell versus intersections of position bitmaps. Each panel difference is recorded in units of 1/13,680. Each row in screen.json gives end hits, end count, other hits, other count and scaled difference. The JSON triangles, independent base-5 traversal, CSV and row-pair cuts agreed for all nine panels.

## Results

### Fixed split

Dropping nine raw frame cells left 1,027 body clocks. Removing 216 opening cells and 363 atlas cells left 448 retained cells. In training, retained cells / usable edges were E1 49/47, W1 23/20, E2 33/30, W2 77/76 and E3 84/82, totaling 266/255. Of 83 ranks, 27 had at least four edges. The winning ranks (distinct/edges) were 47 (5/6), 62 (5/6), 13 (6/7), 80 (8/8), 63 (7/7) and 64 (7/7). Repeated followers were respectively 17, 13 and 47 for the first three. Frequency filled the last three slots. Both tied 7/7 signs fit.

| Held panel | Retained cells per pair (flags) | End hits | Other hits | Difference |
|---|---|---:|---:|---:|
| W3 | 1(1), 26(2), 26(2), 26(2), 20(2) | 0/9 | 7/90 | −7.78 pp |
| E4 | 1(1), 26(2), 5(0), 0(0), 11(2) | 1/5 | 6/38 | +4.21 pp |
| W4 | 1(1), 8(0), 1(0), 0(0), 9(2) | 0/3 | 0/16 | 0 |
| E5 | 1(1), 7(0), 0(0), 3(2), 10(2) | 0/5 | 3/16 | −18.75 pp |

The sole end hit was rank 47 on E4. Pooled counts were 1/22 and 16/160. The equal-panel mean was **−5.5793 percentage points**, positive on 1/4 panels. N had 798/999 at least this high (p=.799), flag permutation 690/999 (p=.691). No null refit lacked six eligible signs. Neither contrast passes even alone. These were structural scores with no plaintext outputs.

C recovered the planted class 24/24 times and called 24/24 positives (both p=.001 on each). Ten of 24 paired negatives had three positive panels, but only case 21 passed both tails (.013 and .029), giving 1/24 false calls. These positives put 19 of the 22 flags in class. This verifies sensitivity at a strong dose.

### Follow-up 1 — How much information was available?

The training counts of eligible signs with repeated followers and of total excess edges were both three. N reached or exceeded these counts in 730 and 750 of 999 draws respectively. The three strict repeats alone gave 0/9 versus 6/90, 1/5 versus 2/38, and no occurrences on W4 or E5. They cannot replicate across three panels at these frequencies. The six highest counts alone (80, 13, 63, 64, 25, 43) gave zero end hits against 8, 5, 0 and 4 other hits.

| Eligible six-sign sets | 0 positive panels | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| All 296,010 | 55,402 | 144,949 | 84,682 | 10,977 | 0 |
| Keep all three repeats, 2,024 | 0 | 1,233 | 727 | 64 | 0 |
| Exact selector ties, 1 | 0 | 1 | 0 | 0 | 0 |

The exact within-pair distribution has 566,612,307,421,875,000 flag arrangements. Counting subsets directly and convolving hypergeometric coefficients agree. The inclusive upper tail is .729219, and .086434 of arrangements give three positive panels. Maximum differences in panel order are +65.56, +49.47, 0 and +33.75 points, a maximum mean of +37.19 points with upper mass 1.63 × 10⁻¹¹. The full six therefore could meet the positional requirement, though W4 can never contribute a positive difference at these totals.

### Follow-up 2 — Fixed-inventory sensitivity

For the legal label law a dynamic program counts distinct words by remaining label multiplicities, previous label's bucket, and end hits. It tracks ranks touching future fixed joins separately. An independent count glues ordered identical copies by inclusion-exclusion for the long W3 run. For smaller panels it places join-sensitive labels first and counts disjoint forbidden adjacent pairs among the remaining singles and doubles. All four totals agree. Hit counts agreed with exhaustive words on 120 small masked examples. Maximum absolute discrepancies from 50,000 independent legal draws per panel were .00143, .00468, 0 and .00238. The conditional held-label upper tail was .858606. This conditions on the fitted class, unlike N.

| Weight per extra end hit | Flag expected hits | Flag P(≥3 positive) | Flag detection | Legal expected hits | Legal P(≥3 positive) | Legal detection |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.58 | .086 | .036 | 2.17 | .179 | .033 |
| 2 | 2.62 | .272 | .176 | 3.51 | .458 | .204 |
| 4 | 3.98 | .565 | .486 | 5.23 | .767 | .590 |
| 8 | 5.52 | .813 | .790 | 7.17 | .939 | .899 |
| 16 | 7.03 | .936 | .934 | 9.10 | .989 | .987 |
| 32 | 8.33 | .980 | .980 | 10.84 | .998 | .998 |
| 64 | 9.34 | .994 | .994 | 12.25 | >.999 | >.999 |

Detection in each column requires replication and that single model's exact .05 upper-tail criterion. The separate one-sided 95% upper limits on the weight per extra hit are 3.635 and 2.361, conditional on those two laws. These are sensitivity models for selected cells, with no cipher interpretation or joint confidence claim.

### Follow-up 3 — All 126 splits

The all-split diversity score averaged +3.161 points against +1.528 points for frequency alone. Its gain was +1.633 points. All four tails had to pass. In order of diversity and gain, N gave .092 and .152, row-pair flags .042 and .139. The smallest p exceeds .05/4. The positive pooled direction depends on the partition and gives no corrected evidence. The two comparisons also fail as a conjunction without adjustment.

Holding out E1, W2, E3 and W3 left only five eligible signs. Among the 125 defined splits, counts with 0 through 4 positive panels were 9, 39, 44, 28 and 5. Counts with 0 through 6 actual repeated-follower signs among the six were 7, 9, 17, 25, 33, 17 and 17. There were 28 distinct nominees across defined folds. Ranks 62, 47, 34, 13 and 63 were most frequent with 90, 78, 57, 51 and 50 nominations.

The paired motif test passed 24/24 positives and 0/24 random-location negatives. N controls gave 0/24 calls. All Eye resamples agreed between direct evaluation and the cell-weight calculation. Folding took 153.06 s for the Eye comparison and 1,575.01 / 1,587.75 s for the two groups of 12 control triples, running concurrently. Each packet used 999 refits of the full 126 splits plus 999 shared flag draws. The fold records give held panel indices (zero-based), both nomination lists, number of strict repeats, then panel differences in units of 1/5,266,800 for each rule.

### Follow-up 4 — Joint rule including finite flag randomization

For a conditional flag tail q, the number of exceedances has law Binomial(999,q). If the common N p is ≤.025, at most 49 flag exceedances pass. For N p in (.025,.05], at most 24 pass. Larger N p fails. Averaging this probability with and without the replication condition over the 5,000 packets at each dose gives the following rates. Standard errors condition on the common N sample.

| Weight | Mean hits | ≥3 positive | Both tails alone | Full decision | SE |
|---:|---:|---:|---:|---:|---:|
| 1 | 2.18 | .181 | .0173 | .0153 | .0017 |
| 2 | 3.53 | .461 | .1316 | .1174 | .0044 |
| 4 | 5.21 | .768 | .4559 | .4278 | .0069 |
| 8 | 7.16 | .941 | .8217 | .8039 | .0055 |
| 16 | 9.14 | .991 | .9749 | .9680 | .0024 |
| 32 | 10.84 | .997 | .9982 | .9957 | .0009 |
| 64 | 12.27 | 1 | .9998 | .9998 | .0002 |

The largest panel-level bin discrepancy from exact probabilities was .01935. Direct product enumeration agreed on the first 25 packets per dose. A direct binomial check stopped the first implementation at dose 16. Starting the recurrence at a rare upper count can underflow for tiny q. The replay starts at zero for q ≤.05, uses the same seeds and checks, and completed in 44.33 s. Only corrected results are used, including the small correction at dose 8.

### Follow-up 5 — Where the positive average came from

| Contribution to average, percentage points | Diversity | Frequency |
|---|---:|---:|
| Clock 24 singleton | −0.208 | −0.281 |
| Interior pair ends | +1.030 | +1.686 |
| Terminal pair ends | +2.339 | +0.123 |

Excluding clock 24 from evaluation gives +4.594 versus +2.179 points across all nine panels. Restricting flags to interior pairs gives +3.631 versus +5.060 points across the seven supported panels. Both use the original nonflag baseline. The diversity advantage is concentrated at message ends. The largest positive panel contribution was E4 (+1.482 points), followed by W1 (+1.303). Rank 34 alone contributed +2.345 points. Removing that contribution leaves +0.815. Rank 62 contributed −1.310. In the fixed split the only hit was rank 47 at E4 clock 50, an interior end. The direct and weighted decompositions agreed exactly in 1.05 s after correcting an input unpacking error to pass the four selector fields from the five-field receipt.

### Follow-up 6 — Maximum over 83 rank contributions

Rank 34 contributed positively on W1 and E2 only. The refitted N and flag maxima reached its contribution in 115 and 77 of 999 draws (p=.116 and .078). All 24 single-sign positives selected the planted winner and passed. None of the 24 matched negatives passed. The two runs took 128.72 and 110.89 s. The optimized ordering uses integer bins narrower than the minimum gap between unequal eligible fractions. The Eye contributions agree rank by rank with the previous calculation.

| Panel | Retained clocks of 34 → next retained neighbor if adjacent | Nominations when held, out of 56 |
|---|---|---:|
| E1 | none | 34 |
| W1 | 100 → 18 (end cell) | 22 |
| E2 | 116 → none (end cell) | 34 |
| W2 | 25 → 25, 53 → 25 | 4 |
| E3 | none | 34 |
| W3 | 56 → 51 | 22 |
| E4 | 28 → 60 | 22 |
| W4 | none | 34 |
| E5 | 28 → 60 | 22 |

### Follow-up 7 — Weaker motifs with exact panel frequencies

The training pool contained 32 signs with ≥4 retained copies. All 512 plants succeeded in at most nine placement attempts. The selector recovered 2, 3, 4, 5 or 6 of the intended signs in 5, 48, 152, 235 and 72 cases respectively (mean 4.627). Even given the class, one packet had occurrences on just one held panel and 19 on just two. Another 182 covered three panels and 310 covered all four.

| Weight per extra planted end hit | ≥3 positive if supplied | ≥3 positive after selection | Full calls | Rate |
|---:|---:|---:|---:|---:|
| 1 | 48 | 52 | 5/512 | 0.98% |
| 4 | 284 | 216 | 98/512 | 19.14% |
| 8 | 391 | 318 | 212/512 | 41.41% |
| 16 | 446 | 376 | 310/512 | 60.55% |

These weaker motifs leave appreciable selection error. In particular at weight 8, even the replication criterion alone drops from 391 to 318 passes. Comparison to Follow-up 4 also changes the planted signs' held frequencies. The full difference between those experiments cannot be attributed to selection alone.

The two batches took 956.16 and 957.37 s concurrently. They used 511,488 fresh N refits and 511,488 paired flag draws across 2,048 packets. The inventory receipts list planted ranks, selected ranks, held counts, generation attempts and four dose rows per case. Each dose row gives positive panels with selection, positive panels if supplied, both plus-one tail numerators (N then flags, denominator 1,000) and the call.

The final independent CSV replay in verify.py took 3.26 s. It derives row ends from CSV row-pair membership, rebuilds masks directly, shuffles position indices, counts ordered pairs and scores with rational arithmetic. It reproduced both complete 999-draw primary histograms and the observed mean −3,053/54,720. The receipt check also reproduced all control totals and inventory decisions. The 12 unstaged result files total 148,827 bytes, largest 42,815 bytes. The staged-only budget check had no staged files to inspect.

## Limits

The calibrated negative applies to the fixed split, two end cells, masks and ranking. Four of 22 flags were immovable singleton cells. Only three of the six winners had any repeated follower, and the 512-case check shows why a weaker or rarer real class could escape detection. The atlas and opening exclusions are fixed from earlier all-panel observations. Resampling conditions on those exclusions and cannot establish how the original layout was chosen. The secondary analyses use the same exposed panels and carry no independent discovery credit. No fitted key, text trial, gate or phonetic assignment was attempted.

## Next

No further test on the same nine panels is recommended for this prediction. The full split census, frequency comparison, influence checks and matched sensitivity experiments exhaust the useful checks here. Four fresh panels with comparable native layout would permit an independent check of the frozen six signs (under five CPU minutes once transcribed).

WORK_SUMMARY id=W530 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
