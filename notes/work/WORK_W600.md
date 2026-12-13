# W600 — Check Finnish word-order scores on independent prose (Codex worker, GPT-6, 2026-12-13T04:16:35Z–2026-12-13T05:10:22Z UTC)

## Result

The Finnish score compared letter sequences at word breaks in natural and shuffled verse. On independent prose it accepted 17 of 512 originals, 9 word shuffles and 17 pair shuffles. It needed at least 410 originals.
The conditional rank rule accepted 56 intact. Both scores showed some preference for the original order, but the distributions overlapped too much.
Across all legal starts on this book the frozen contrast accepts only 3.765–3.844% of originals. At 99% confidence, no cutoff reaches both 80% sensitivity and 90% shuffle rejection under this sampling rule.
The score failed to transfer from verse to this book. One translation cannot isolate genre as the cause. The test says nothing about the Eyes.

## Test as fixed before running

I2249-8 concerns boundary selection. W578 D/G/I already tested supplied boundaries in Kalevala verse. Targeted searches for I2249-8, W578, word order, shuffled joins, within-bag and 45046 in notes/IDEAS.md and data/research-map.json found no such transfer test. The map’s 45046 insertion screen addresses another question. Synthetic only, no Eye files. Use scripts/work/W578 and its W543/W517 dependencies, K Finnish PG7000 training runos 1–16 exclusively. Reproduce all 12 FI G counts and three calibration cuts against results/work/W578/train.json using G's original draw law including its movable singleton, without changing its tables or thresholds.

Take data/raw/gutenberg_45046_finnish.txt UTF-8-sig splitlines, slice [N//10:9*N//10], rejoin with newlines. W543 NFC, uppercase, ÅÄÖÈÉ → AAOEE, alphabetic runs, concatenate for letter offsets. Python Random seeded by big-endian SHA256 of W600|main|i for i=0..511. Draw nine independent uniform legal starts inclusive, overlaps allowed, at lengths 98,102,117,101,136,123,118,119,113. In panel order for each arm use the advancing RNG to shuffle all whole words, then separately consecutive disjoint pairs from first whole word, **leaving an odd singleton last** as W600 specifies. Hold genuinely clipped fragments fixed in all arms. Draw 199 further independent single-word shuffles per packet shared by the three D decisions.

Use W578 G's difference of two mean log conditionals on crossing tetragrams counted once, natural versus mean counts over 32 shuffled versions per training runo, add one with alphabet 29. Accept at or above the stored −0.04929065853152381. TOOL iff ≥410/512 native and ≤51/512 each singles and pairs accepted, else NOTHING. One primary rule. Report D separately, pooled native training, crossing sum with each log rounded in units of 10⁻⁹, rank 1 + references ≥ target, accept ≤10/200. Report paired disagreements by arm, also original versus disruptions per judge. Quartiles use floor(4·start/legal_count) of first panel for disjoint packet summaries, plus all nine panel positions separately as conditioning variables. No assumption of one shared start. Independent parser, join recount, permutation replay, integer digest and calls required, float tolerance 1e−10. No fitted keys, gate or reading claim.

### Follow-up A — Could a different cutoff work, and do starts in one region behave differently?

Conditioning on one of nine starts can dilute location effects. Before primary totals, fix 8,192 new packets with unrestricted starts (arm global) plus 4,096 per quartile with **all nine** starts independently restricted to that legal quarter (arms local0 through local3, zero-based indices per arm). Keep primary draw order through pairs. Also reverse all whole words and permute pairs with movable last singleton as in W578 using the next RNG draws. Report G at the fixed cut and scan all possible thresholds descriptively. For each of five draws × five score distributions, simultaneous 99% two-sided DKW radius sqrt(log(5000)/(2n)). At every threshold, if intact empirical rate + radius < .80 or disruption empirical rate − radius > .10, exclude that disruption's joint target for every global cutoff under that draw law. Certify existence if intact rate − radius ≥ .80 and disruption rate + radius ≤ .10 together at some threshold. Otherwise unresolved. Treat ties inclusively. Verify via independent scores and order statistics. Conditional on the fixed book and independent draws. No regrading.

### Follow-up B — Matched ranks and a bound on combining judges

Use 2,048 new packets (arm joint, starts and three candidates as primary). For each, use D's 199 shared uniform references, then 199 paired references on the original (also used for the pair target). For paired references form blocks from the first whole word, freeze the singleton, and shuffle pairs in panel order. For the single-word target use 199 independent pair shuffles of its **own** reordered words, regrouped from its first whole word. Score both D and a conditional version of G (sum of per-crossing log differences rounded individually in units 10⁻⁹). Use the same conservative rank ≤10 rule on both reference sets. G absolute remains the original unrounded mean. Report all four rank rules, including how frequently they accept their matched disruptions and the other disruption. Require ≥1,639/2,048 intact and ≤204/2,048 false calls on each for descriptive success. Uniform exchangeability applies only to matched targets.

For each disruption, bound the best possible difference of true and false acceptance among **all** rules monotone in (i) G mean and better D uniform rank, and (ii) those two plus better G uniform, D pair and G pair ranks. On the empirical bags, match distinct originals to distinct disruptions weakly better in every coordinate. Each matched original accepted forces its partner accepted. Thus the empirical difference for any such rule is ≤1−matching fraction, including data-selected rules. Verify maximum via a minimum vertex cover and independently verify every matched edge. Use maximum matching M, whose value changes by at most two under replacing one independent packet. The population difference for every fixed rule is ≤1−E[M]/n by averaging its empirical difference. McDiarmid and union bound over four bounds give simultaneous 99% upper bounds 1−M/n+sqrt(2 log(400)/n), conditional on this source and reference law. Exclude joint .80/.10 targets for that class if any applicable upper bound < .70, otherwise unresolved. Independently reconstruct all ranks and scores, compare integer digests. No alterations to primary.

### Follow-up C — Does sampling hide a region where the cutoff works?

Bracket G original acceptance over **all** legal nine-start tuples at the frozen cutoff, unrestricted and all starts within each single quarter. Score each crossing term minus the cutoff, use 10⁻¹² fixed-point rounding and 10⁻⁷ total log slack. Form each panel's histogram of total excess rounded down to .01, convolve as exact integer polynomials with W543/integrate.py. Bracket nonnegative sums by allowing up to nine bin widths plus slack. Verify every window sum with independent training counts and ID-based rolling sums, check the integer products with mass, moments and modular identities, and exhaustive small examples. Exclude .80 sensitivity in a region only if its upper bound falls below .80. No adjustment of cutoff or rule.

### Follow-up D — What order information survives the transfer?

A's paired wins suggest some order preference despite poor separation. On all 4,608 primary panels integrate the G and D sums over **every** single and paired permutation by contracting ordered contiguous spans of up to four shuffle units. Group any two-word blocks and fixed tail as units and cancel terms internal to each unchanged unit. For each crossing term attribute its intact contribution minus expected shuffled contribution to exactly one stratum, in precedence order (1) touches a clipped token, (2) spans more than two tokens, (3) spans a directed word pair seen in K training, (4) unseen pair, both individual words seen, (5) at least one word unseen. Terms changing stratum contribute separately on the two sides. Normalize by each packet's original total crossing count. Report average contribution, original wins over conditional mean and the part outside stratum 3. Treat as descriptive evidence of order preference outside familiar pairs only if that part has positive average and >256/512 positive packets. Check short exhaustive cases and independently integrate with a different probability computation. This diagnoses the existing scores, without tuning or applying modified cutoffs.

### Follow-up E — Could it at least choose the right order?

Threshold failure need not preclude reranking. On 1,024 fresh packets (arm choose), draw starts as primary, then 199 independent word shuffles and 199 independent fixed-singleton pair shuffles, in that order. For each of the two menus compare the intact to the first 1, 4, 16, 64 and 199 alternatives. Score G unrounded and D integer. Report strict top-one fraction (ties fail), fraction where any alternative passes G at the frozen cut, and fraction where some alternative strictly beats the intact on **both** scores. Such a rival rules out a unique intact win under any nondecreasing combination of the two scores, even when using bag-specific transformations. Require ≥820/1024 strict wins for descriptive 80% selection. For a population obstruction require the lower bound on dual losses >.20 with one-sided Hoeffding margin sqrt(log(1000)/(2·1024)) over ten menu cells, 99% simultaneous. No new classifier. At 199 separately verify witnesses with ≥80% movable spellings changed and ≥80% (word) or ≥35% (pair) original indexed whole-word adjacencies broken, pooled over panels. Verify by independent permutation and score replay. All orders use supplied breaks.

### Follow-up F — Could an oracle choose a separate threshold for every bag?

Before E runs, also save per-packet counts of the 199 alternatives weakly matching or beating the original in G, D and both. Consider a call rule that can use the unordered bag (including fixed pieces and the unordered pair blocks in the pair experiment) in any way but is nondecreasing in the chosen score(s) within that bag. Even supply the correct original to the threshold chooser. Let q be the conditional probability of a weakly dominating shuffle and A the decision on the original. The false rate is at least E[Aq]. If E[A]≥.80, this is at least E[min(q,t)]−.20t for every t in [0,1]. For the empirical proportion H among 199, conditional Jensen gives E[min(q,t)]≥E[min(H,t)]. A simultaneous two-sided DKW radius sqrt(log(1200)/(2·1024)) over six CDFs bounds the latter expectation from below by the observed mean of min(H,t) minus radius times t (integrate the survival function). Maximize this lower bound less .20t on all 200 grid points, covering all breakpoints. Exclude a .10 false rate at 99% simultaneous confidence if the bound exceeds .10, otherwise unresolved. Recount weak events during the E replay and verify by fractional sorting of the most favorable bags. This does not cover candidate-specific side information or arbitrary nonmonotone language rules.

### Follow-up G — Hold lexical exposure and length fixed

D's categories can gain or lose terms when the order changes. To remove that confound, adapt W578 L to the middle prose slice. Partition adjacent word occurrences by quarter of first letter offset (floor(4·offset/letter_count)). In each quarter exhaust disjoint A→B and C→D occurrences with |A|=|C|≥3, |B|=|D|≥3, A≠C and B≠D. Score only the six unambiguous crossing terms, original versus A→D and C→B, rounding each D term and each G log difference at 10⁻⁹. Compare all eligible switches, then require none of the four pairs in K training and equal word-vocabulary membership A versus C and B versus D. Further split that restricted set by whether B,D have the same initial (preserves the left-to-right initial pairing), and separately restrict to switches fitting a single 136-letter panel with all four words complete. Report occurrence-weighted and equal-quarter results, counted ties as half. A descriptive preference requires both views above .5 and both mean gains positive for the given score and subset, else mixed or absent. No independent-trial p-values. Independent reverse enumeration and term recount. This is a local diagnostic, not a whole-packet permutation.

### Follow-up H — Could printed hyphens account for the failure?

The prose contains hyphenated compounds. Keep exactly the frozen K tables, prose letters and starts. On the intact book only, allow the scorer to suppress any subset of breaks whose intervening raw separator contains ASCII hyphen, soft hyphen, Unicode U+2010 through U+2015 or minus U+2212. This deliberately includes dialogue dashes and line-wrap hyphens. Other boundaries stay fixed. Report C-style all-start sensitivity brackets for merging all eligible breaks and for an optimistic upper bound where *each tetragram independently* may omit any negative excess term crossing only optional breaks. A term touching any mandatory break is always scored. These independent choices include all consistent segmentations, even when a window clips a merged token. Use the same numerical slack and integer convolution, audit the masks with separate parsing and exhaustive or dynamic-programming controls. Exclude an explanation based solely on these boundary choices if even the optimistic upper bound falls below .80. Otherwise unresolved. No freedom to introduce new breaks or retrain.

### Follow-up I — Resolve the two-score word-shuffle bound

F left the joint word-shuffle lower bound below .10. For that one open cell fix t=.42 and 16,384 fresh packets, arm tighten, starts as primary followed by 64 independent whole-word packet shuffles. Count a conservative dominance witness only if D is at least as high and the sum of per-term G differences rounded at 10⁻⁹ exceeds its original by more than twice the crossing count in these units. Two sums incur at most one unit per crossing in combined rounding error, leaving extra slack. Thus the event implies unrounded G dominance. Apply F's Jensen bound at this single fixed t with the one-sided 99% Hoeffding margin .42·sqrt(log(100)/(2·16384)) for the clipped fractions. Exclude only if the resulting lower bound exceeds .10, otherwise leave unresolved. Check every integer score by independent full-minus-internal replay, including the first 64 alternative draws without selection. Do not combine old and fresh observations.

### Follow-up J — Can a different balance between G and D win a two-way choice?

E's one-alternative result is unresolved for combinations. On 16,384 fresh packets, arm angle, starts then single and pair as primary, bound **all signed linear combinations** of the two within-bag scores, including negative weights. Use D log units and G log differences both summed over crossings (dividing both by the common count has no effect). Count strict original wins. For nonzero G weight normalize it to either +1 or −1. Let d be original minus alternative integer D, g the analogous integer G from B and n the crossing count. Bound a win from above by t·d ± g + 2n > 0 for arbitrary real t, in 10⁻⁹ units. This allows both unrounded G and rounding slack. For d=0 assign constant wins to the increasing component. Include pure D via the large-|t| limit. Sweep rational breakpoints of these half-lines, preserving ties. The empirical maximum plus twice sqrt(log(1600)/(2·16384)) bounds population success at 99% simultaneous confidence, using DKW on eight subdistributions (two disruption laws × two signs × increasing/decreasing, with never and always events encoded at infinities). Also count conservative joint dominance as in I for each law, using one-sided 99% Hoeffding over two counts (margin sqrt(log(200)/(2·16384))). Exclude 80% unique selection for linear scores if the corresponding upper bound is below .80, and for monotone scores if the dual lower bound exceeds .20. Otherwise unresolved. Independently replay from full scores and verify the extrema with a second sweep. No choice of new weights for deployment.

## What was run

From repository root run `python3 -B scripts/work/W600/NAME.py` with the names below in table order. Python 3.9.6 standard library. The source, threshold and principal W578 dependencies are pinned in results/work/W600/primary.json. The independent replays also use scripts/work/W543/recount543.py and scripts/work/W578/{replay578,audit_rank,audit_train,audit_switch}.py. C and H reuse scripts/work/W543/integrate.py. G reuses scripts/work/W578/switch578.py. A and E reuse scripts/work/W578/contrast578.py. Scripts in scripts/work/W600/ write compact receipts to results/work/W600/. Timings are elapsed seconds per successful script and can overlap.

| Stage | Script names | Seconds in order |
|---|---|---|
| Primary | prose, recount | 65.67, 112.08 |
| A | frontier, audit_frontier | 92.74, 237.25 |
| B | joint, audit_joint, matching | 540.64, 1054.61, 6.18 |
| C | population | 33.56 |
| D | decompose, audit_decompose | 128.78, 69.11 |
| E/F | selection, audit_selection, bags | 400.46, 760.60, .56 |
| G | switches, audit_switches | 50.90, 69.99 |
| H | hyphen | 26.94 |
| I | tighten, audit_tighten | 529.43, 952.37 |
| J | angle, audit_angle | 43.50, 72.01 |

A preflight fixture assertion caught use of W578's generic sample helper with the label traincal, which would draw test rather than calibration runos. The actual G driver draws calibration runos explicitly. I used that code before generating prose packets. One recount started before the primary receipt was ready and was rerun from scratch. No outcomes were dropped.

## Results

### Frozen test

A packet here consists of nine passages, one per panel length. G calls a packet natural when the mean score difference at word breaks reaches its stored cutoff. D calls it natural when at most nine of 199 reshufflings equal or exceed its pooled score. Both use four-letter sequences that cross a word break, counting each sequence once.

The middle slice of *Koti-satuja Lapsille ja Nuorisolle* (Grimm, Gutenberg 45046) yielded 55,783 tokens and 338,417 letters. Each packet had 1,000 tetragrams, of which 435–528 crossed a break (mean 483.39). Every arm used exactly the same denominator per packet because each token of length L accounts for max(0,L−3) internal terms whatever its position.

G fixture counts exactly matched, in original / word / reverse / movable singleton pair order. Pooled 506/415/408/486, crossing-only 507/406/419/489, contrast 509/25/50/405. All three original cutoffs matched exactly using W578. Independent counts used whole strings minus token interiors and reproduced the cuts within 2×10⁻¹⁵.

| Prose arm | G calls | D calls | Both | Only G | Only D | Neither | Mean G | Median D rank |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 17 | 56 | 11 | 6 | 45 | 450 | −.08947 | 68 |
| Word | 9 | 25 | 3 | 6 | 22 | 481 | −.09815 | 99 |
| Pair | 17 | 46 | 8 | 9 | 38 | 457 | −.09318 | 83.5 |

For comparison, W578 I reported Finnish G acceptance of 12,512 originals, 687 word shuffles and 9,581 pair shuffles out of 12,800 each on held-out verse. Its pair singleton was movable. These historical figures provide context only.

Out of 512, G accepted only 3.32% intact and D 10.94%. The original-only versus disruption-only disagreements were G 17 vs 9 for words, 14 vs 14 for pairs, D 53 vs 22 and 38 vs 28. D's matched word target is exchangeable with its references conditional on each bag, giving ≤5% population false calls with conservative ties. No such argument applies to pairs against single-word references.

| First start | Packets | G original / word / pair | D original / word / pair |
|---|---:|---|---|
| Q1 | 114 | 3 / 3 / 7 | 14 / 5 / 11 |
| Q2 | 131 | 6 / 3 / 5 | 15 / 9 / 12 |
| Q3 | 133 | 2 / 1 / 3 | 13 / 5 / 13 |
| Q4 | 134 | 6 / 2 / 6 | 14 / 6 / 10 |

primary.json by_start gives this split and disagreements for each of the nine starts. Each packet appears once per position. GD arrays use both / G only / D only / neither. intact_disrupted uses both / intact only / disruption only / neither for G word, G pair, D word, D pair. packets.json rows hold starts, crossing count, G means, D ranks and integer score digest. Independent character IDs, shrinking-pool permutation draws and subtraction replay verified all calls, including 103,424 integer scores by digest. Maximum discrepancy over 1,536 G scores was 9.33×10⁻¹⁵.

### Follow-up A — Thresholds and location

The following rows use fresh packets. Entries after n are in original / word / pair / reversal / movable singleton pair order for calls, and omit original for minimum false calls.

| Starts | n | G calls at frozen cut | Minimum false calls retaining ≥80% original |
|---|---:|---|---|
| Unrestricted | 8192 | 308 / 96 / 182 / 141 / 185 | 5208 / 5948 / 5604 / 5957 |
| All Q1 | 4096 | 154 / 35 / 92 / 61 / 82 | 2703 / 3022 / 2802 / 3049 |
| All Q2 | 4096 | 173 / 38 / 94 / 48 / 77 | 2497 / 2899 / 2599 / 2895 |
| All Q3 | 4096 | 183 / 44 / 97 / 76 / 113 | 2554 / 2939 / 2767 / 2921 |
| All Q4 | 4096 | 100 / 43 / 59 / 60 / 52 | 2793 / 3072 / 3156 / 3052 |

A threshold with population sensitivity ≥.80 must retain at least .80 minus the band radius empirically. Even at that relaxed target the unrestricted minimum false counts for word and pair are 4,968 and 5,737. Subtracting the .022801 radius from the corresponding fractions gives population lower bounds above 58% and 67%. For local quarters the radius is below .032245 and the smallest relaxed minimum across all 16 cells is 2,315/4,096. **Every G cutoff fails at least one target** for each of the 20 comparisons with simultaneous 99% confidence under this draw model. This covers the full continuum of cuts using the 25 empirical CDFs.

Original G strictly beat word and pair scores in 5,318 and 4,937 of 8,192 unrestricted draws. Some paired preference can coexist with poor separation. The independent pass compared 122,880 scores to stored 10⁻¹² units within 5.01×10⁻¹³ and swept the empirical CDF steps to verify all frontiers. global.json and local0–3.json use the five-arm order above.

### Follow-up B — Conditional ranks and combinations

| Judge | Original | Word | Pair |
|---|---:|---:|---:|
| G fixed | 73 | 28 | 46 |
| D word rank | 207 | 105 | 156 |
| G word rank | 265 | 117 | 173 |
| D pair rank | 179 | 101 | 124 |
| G pair rank | 238 | 97 | 106 |

Counts out of 2,048. Neither reference distribution restores original sensitivity. In joint0–7.json each row has the three candidate vectors (G mean then four ranks in the order above) and the score digest. Comparisons are of marginal call rates for the given scoring procedure. Pair references on the word target use that candidate’s own grouping.

| Coordinates | Disruption | Matched | Cover left + right | Upper bound on sensitivity minus false rate |
|---|---|---:|---|---:|
| 2 | Word | 1546 | 673 + 873 | .322 |
| 2 | Pair | 1770 | 646 + 1124 | .213 |
| 5 | Word | 1300 | 502 + 798 | .442 |
| 5 | Pair | 1460 | 615 + 845 | .364 |

For example, even with five inputs the matching pairs 1,300 distinct originals with separate word shuffles at least as favorable on all five. At most 748 net true calls remain possible. Replacing one draw removes one vertex from each side and can destroy at most two matched edges. The simultaneous upper margin is .076493 rounded up. Every bound falls short of the .70 required difference. The population statement holds simultaneously because the expectation of the same matching bound dominates the population difference of every monotone rule. The bitset search outputs matching and cover in matching.json. Direct coordinate comparisons checked every matched edge, distinct partners and absence of edges outside the cover. Full-minus-interior replay matched 1,228,800 D/G integer score pairs by digest, all ranks and all decisions. The absolute G discrepancy was at most 9.33×10⁻¹⁵.

### Follow-up C — Finite intact population

| Legal starts | Acceptance bracket, percent rounded outward |
|---|---:|
| Unrestricted | 3.765–3.844 |
| All Q1 | 3.704–3.781 |
| All Q2 | 4.388–4.477 |
| All Q3 | 4.657–4.754 |
| All Q4 | 2.597–2.656 |

A nonnegative sum of log differences minus the cutoff for each crossing term is exactly the mean-score decision in real arithmetic. Each combination of one bin per panel has an integer multiplicity given by multiplying the nine histograms as polynomials with a common shifted origin per factor. The coefficient base exceeds the total tuple count, preventing carries. Rounding down each panel loses less than .09 overall. A sum of bins above the numerical slack guarantees acceptance and one below −.09 minus slack guarantees rejection. The W543 routine conservatively brackets these limits. These are deterministic discretization bounds subject to the stated numerical tolerance, not sampling intervals.

The two computations of all 3,044,735 window sums agreed to 10⁻¹² total log units per window. All mass, first moment, modular evaluation and 32 small exhaustive checks passed. population.json gives exact counts for the bounds, including the unrestricted denominator of about 5.8045×10⁴⁹. No source quarter comes close to the required 80% sensitivity.

### Follow-up D — Conditional order advantage

Each row is original minus the conditional mean of all permutations of the supplied units. Contributions use a common denominator of all original crossing terms per packet and average packets equally. D here uses its integer score divided by 10⁹ and the crossing count for comparable units.

| Score and units | Clipped | ≥3 tokens | Familiar pair | New pair, known words | Unknown word | Total | Positive /512 | Outside familiar pairs, positive /512 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| G word | .00103 | .00088 | .00114 | .00193 | .00447 | .00945 | 338 | 344 |
| G pair | .00072 | .00053 | .00046 | .00115 | .00196 | .00482 | 321 | 311 |
| D word | .00055 | .00203 | −.01103 | .01811 | .00049 | .01014 | 331 | 371 |
| D pair | .00010 | .00125 | −.00520 | .00935 | −.00138 | .00412 | 292 | 328 |

Outside familiar pairs the average gains were .00831, .00436, .02118 and .00932 respectively. All four pass the descriptive criterion. Categories are assigned separately on each side, so counts can shift across them. In particular, a negative contribution can simply mean more negative log terms landed in a category. This is a decomposition of a total, not a comparison of conditional per-category rates. gain1/2.json rows contain five G contributions, five D contributions and five changes in term fraction.

With m movable units, a specific ordered span of k consecutive units occurs with probability (m−k+1)!/m! by contracting it into one item. With one fixed endpoint, k−1 specified units must occupy the adjacent positions, giving the same probability. Four letters touch at most four units. Clipped ends and a fixed odd tail are incorporated in the anchored units, and terms internal to units cancel. Below four movable units direct enumeration suffices. All 24 exhaustive toy cases passed. A separate integration exposed predecessors of each target in reverse order, including a possible start sentinel. It checked 9,216 panel/width combinations, with packet differences below 1.22×10⁻¹⁵.

### Follow-up E — Choosing from a menu

Out of 1,024 packets per row. G and D wins are strict original wins. Any G false means at least one alternative reached the stored G cut. Dual means at least one alternative strictly beat both original scores. Severe counts require the **same** alternative to meet both movement conditions. The last column is a simultaneous lower bound on dual loss rounded down.

| Units | Alternatives | G wins | D wins | Any G false | Dual | Severe dual | Lower |
|---|---:|---:|---:|---:|---:|---:|---:|
| Word | 1 | 669 | 634 | 13 | 227 | 227 | .163 |
| Word | 4 | 351 | 323 | 46 | 493 | 493 | .423 |
| Word | 16 | 153 | 121 | 146 | 762 | 762 | .686 |
| Word | 64 | 56 | 39 | 415 | 912 | 912 | .832 |
| Word | 199 | 27 | 22 | 716 | 958 | 958 | .877 |
| Pair | 1 | 616 | 609 | 20 | 263 | 238 | .198 |
| Pair | 4 | 311 | 287 | 60 | 550 | 532 | .479 |
| Pair | 16 | 123 | 97 | 145 | 785 | 773 | .708 |
| Pair | 64 | 42 | 26 | 254 | 940 | 936 | .859 |
| Pair | 199 | 13 | 8 | 365 | 993 | 989 | .911 |

With four or more alternatives in the tested menus, even a monotone combination cannot uniquely select the intact order 80% of the time at 99% simultaneous confidence. The one-alternative bound leaves that combination question open. A tie broken using an extra feature is outside the result. Single-draw G false calls are rare, yet trying 199 word orders produced at least one on 716 packets. These are selection effects with known words and breaks. choose0–3.json store first hit indices (200 means absent) for G loss, D loss, G false, dual and severe dual, the integer score/decision digest and F counts. An independent pass using invariant interiors and indexed movement sets checked 408,576 candidate evaluations, including the 1,024 originals. All comparisons agreed. The smallest absolute G gap to the original or cutoff among the alternatives was 7.84×10⁻⁸ or larger.

### Follow-up F — Bag-specific rules

The table gives simultaneous 99% population false-rate lower bounds at ≥80% original acceptance, rounded down. These apply even when equal or higher scores trigger acceptance only within the given bag. Randomness shared across candidate comparisons can be conditioned on. Marginal acceptance functions must respect the same ordering.

| Shuffle | G | D | Both coordinates |
|---|---:|---:|---:|
| Word | .1667 | .1884 | .0859 |
| Pair | .1867 | .2121 | .1019 |

Either score alone fails even with arbitrary bag-specific thresholds. Both together fail on pairs. The single-word joint cell is unresolved here. The survival-integral calculation and fractional trimming of the largest conditional proportions agree within 10⁻¹². The six histograms and maximizing split indices are in bags.json, in table order.

### Follow-up G — Word switches with matched vocabulary exposure

For each pair of numbers the order is D / G. A win is a strictly higher score at the original two joins, with half credit for ties. Gains are per crossing term.

| Switches | Count | Pooled wins | Equal-quarter wins | Pooled gain | Equal-quarter gain |
|---|---:|---|---|---|---|
| All | 4,945,342 | .5095 / .5117 | .5095 / .5116 | .00844 / .00747 | .00836 / .00744 |
| Restricted | 1,742,532 | .5091 / .5110 | .5091 / .5109 | .00798 / .00685 | .00793 / .00685 |
| Restricted, same initial | 145,978 | .5034 / .5074 | .5035 / .5075 | .00243 / .00233 | .00245 / .00235 |
| Restricted, different initials | 1,596,554 | .5097 / .5113 | .5096 / .5113 | .00848 / .00726 | .00843 / .00726 |
| Restricted, fits one panel | 4,829 | .5115 / .5139 | .5114 / .5140 | .00788 / .00886 | .00796 / .00868 |

Both scores prefer the original in every descriptive comparison. In the restricted set no word pair is known from training and corresponding words have matching training-vocabulary status. Even there the preference is only about one percentage point above half. These comparisons share many occurrences. They cannot establish a population effect, or isolate initial letters as a cause. An independent reverse scan reproduced all counts, ties and integer sums by quarter. switches.json contains raw rows [n, D wins, D ties, D sum, G wins, G ties, G sum].

### Follow-up H — Compound breaks

Of 55,782 token boundaries, 1,432 were optional under the dash rule. Only 4,280 tetragram positions could switch crossing status. Two parsers agreed on every break and every term mask. Merging all optional breaks gives a full-population sensitivity bracket of **3.918–4.001%**. Permitting each affected term to make its own favorable choice gives 5.735–5.846% for that relaxed procedure. Thus even a passage-specific choice of which hyphenated compounds to merge cannot lift original acceptance above 5.846%.

In 1,777 of 4,608 primary panels there was an optional break. A two-bit dynamic program tracks the last two retained gap indicators. At each new gap it chooses whether to retain an optional break, adds the ending tetragram's excess if any of three gaps is retained, and keeps the best history for each new state. It checked the relaxation on every panel. Primary original / all merged / best consistent per panel / relaxed acceptance counts were 17 / 20 / 23 / 25 out of 512.

### Follow-up I — Joint word-shuffle bound

On fresh packets the mean of the conservatively counted dominance fractions capped at .42 was .1924798584. Subtract .084 for omitting up to 20% of bags and .004979058 for sampling uncertainty. The resulting one-sided 99% lower bound is **.1035008**, above .10. This resolves F's open word case under the same fixed-book assumptions. Independent replay by full scoring minus token interiors matched all 1,064,960 score pairs by digest and every per-bag witness count. Recomputing the clipped mean with integer arithmetic reproduced the bound within 10⁻¹⁴. It concerns a population rule monotone in both G and D at fixed bag. It does not apply to a rule using additional order-sensitive features.

### Follow-up J — One rival and arbitrary weights

| Rival | Maximum relaxed wins, positive / negative G | Upper win rate, all linear weights | Joint losses | Lower joint loss rate |
|---|---:|---:|---:|---:|
| Word | 10,548 / 9,832 | .674 | 3,883 | .224 |
| Pair | 9,894 / 9,508 | .634 | 4,330 | .251 |

Denominators are 16,384. The relaxed sweep is an upper bound because it credits even near ties within the specified numerical slack. A zero coefficient on G gives a subset of wins at sufficiently large positive or negative t. Each breakpoint can only lose strict wins relative to at least one adjacent open interval. Grouping identical rational breakpoints before stepping therefore suffices. The two sign branches and both rivals are covered by the simultaneous 99% bounds on linear weights. The separate 99% lower bounds on dual losses rule out 80% unique selection even for combinations monotone in both scores against just one rival. These are separate confidence families. Independent integer replay checked all 49,152 score pairs, and a binary-search calculation matched both sign maxima for both rivals.

## Limits

This tests the frozen verse-trained judge on one historical Finnish translation, including its punctuation-derived breaks, chapter material and occasional embedded verse. It does not isolate genre from vocabulary, author, edition or normalization. The single-word and pair disruptions are conditional on supplied tokens, including genuine clipped ends. The fixed final singleton differs from the original W578 implementation, which includes it in the permutation. A's movable-singleton control also failed.

All probability bounds condition on the fixed book, models, reference laws and independent pseudorandom packet draws. Overlap between windows is allowed. Confidence levels apply within the stated families, with no claim of joint coverage across the entire note. The multiple follow-ups do not alter the primary grade. Monotonicity and linear bounds apply only to the named scores. Other language features and unknown segmentation remain open. No Eye data, fitted key recovery, gate run or candidate reading was involved.

The frozen verdict is settled. Exhausting starts, checking cutoffs, combining the judges and testing selection all address this book under the supplied-boundary assumptions. More draws from the same translation cannot distinguish genre from book or author effects.

## Next

Test the same unaltered K models on two additional Finnish prose authors and a separate verse source, matching panel draws and including the fixed singleton. Budget about 60–90 minutes once public texts are identified.

WORK_SUMMARY id=W600 verdict=NOTHING readable=no gate=none eye_data=no minutes=54
