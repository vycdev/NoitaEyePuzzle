# W566 — Look for clusters of one-use signs inside panels (Codex worker, GPT-6, 2026-12-12T20:43:10Z–2026-12-12T21:37:25Z UTC)

## Result

One-use signs formed 25 adjacent pairs outside openings and the mapped passages. The two references predict about 24 pairs.
Four panels exceeded their shuffle averages. The rule required at least five and both pooled upper tails to be small.
The strongest local cluster was a run of four in E2. A scan allowing the same choice of window in every shuffle also missed.
The results give no support for widespread clustering. Isolated or weak effects remain plausible.

## Test as fixed before running

I2289-6 concerns inventory and single-use rates. W534 classifies count profiles. Targeted searches of IDEAS and research-map for singleton/one-use clusters, runs, adjacency and hapax found no matching masked edge test. This checks order conditional on counts on all nine already studied panels, with no holdout, key or text search.

Use Batch 27 E and A. Reconcile JSON physical rows, corpus triangles and CSV, discard raw 0 only, keep 66, rank ascending. Mask [0,24) and the union of both legs of all 18 atlas intervals by body clock. Count adjacent pairs of full-body singletons on unmasked cells without bridging gaps. Sum panels. Replay by summing marked lengths minus number of contiguous marked runs, independently checking labels and boundaries. Report unmasked and movable cells, runs, counts, excesses.

One score, two required upper tails. Independently uniformly shuffle all unmasked cells per panel (N), or only unmasked cells whose full counts are ≤3 (low). Reject the entire panel shuffle on any equal neighbors including fixed joins. 999 draws each, inclusive (1+ties or higher)/(1+draws), Holm .05 over two, plus strictly above its N sample mean in ≥5 panels. Both thresholds and breadth required for SIGNAL. A calibrated miss is NOTHING. Missing prerequisites, failed replay, calibration or cap are UNCLEAR for the affected inference.

First calibrate with 24 fresh W534 scaled packets alternating EN/FI, test runos XXXI–L, W510 design and emit including prefix projection, no doubles, head 66 and full union. Per packet take first eligible proposal within 10000. Subject each panel to 64 independent legal low shuffles and take first maximizing its score (positive), then an independent single legal low draw (negative). Test both separately with 199 draws per reference and identical rule. Require ≥18 positive and ≤2 negative calls. Python Random seeded big-endian SHA256(W566|arm|case) per Batch 27, zero-based cases, source, plant, pos-N, pos-low, neg-N, neg-low, eye-N and eye-low streams. Panel-major natural order, then draws. Cap 100000 proposals per legal draw.

### Follow-up 1 — Exact reference laws and detectable size

Fixed during calibration, before the Eye count. Independently compute each conditional edge histogram under N and low by counting legal distinct multiset placements. Process movable positions along each panel, tracking remaining label multiplicities, original singleton status, future fixed-neighbor conflicts and the previous label. Pool by polynomial convolution. Compare means, inclusive upper tails, breadth and Holm verdict to simulation, with discrepancies in verdict flagged rather than replacing the primary. Test the counter against exhaustive small masked multisets. Check the marginal null rejection cost against proposal acceptance. These are checks on the two original contrasts, no additional routes to SIGNAL.

To quantify sensitivity beyond best-of-64, tilt legal low placements by r to the power of the edge count, independently for each panel. Compute exact probability of passing both pooled exact cutoffs and breadth against exact N means at r=1, 1.25, 1.5, 2, 3, 4 and 8. Report r at 80% power if attained, and invert the inclusive lower tail at .05 for a one-sided 95% upper limit on this common multiplier conditional on these counts and fixed positions. This models a homogeneous preference only. The multiplier is per added edge for equally likely baseline placements.

### Follow-up 2 — Could one localized passage be diluted?

Fixed after the pooled miss and viewing run lengths (including E2's four). This is exploratory. Search all fully unmasked contiguous windows of widths 2 through 24 across all panels. For a window of width w containing k marked cells use the probability of at least k under uniform placement of that panel's unmasked marks among its unmasked cells. This hypergeometric probability is just a score. Minimize over the entire search, ties by panel then width then start. Repeat the full scan on 999 N and 999 low packets. Require both inclusive plus-one tails to survive Holm .05 over all four tails including the original two for a local lead, with no breadth clause for this single-passage alternative. Cannot change the pooled decision. Check by scanning shortest spans between marked endpoints against the direct window search. Record maximal runs under both references as descriptive context only.

Use 24 new W534 scaled packets as above, source arm local-source. Condition generation on a feasible unmasked block of six consecutive low cells and ≥6 unmasked marks in its panel. Choose uniformly over all such blocks with local-plant. Make one low draw conditioned on six marks there by dealing six shuffled marks then uniformly shuffling the remainder, rejecting doubles. All other panels use independent low draws. Use one independent low shuffle per panel as negative. Arms local-pos-N, local-pos-low, local-neg-N, local-neg-low. Same caps and case order as above. Require ≥18/24 positives and ≤2/24 negatives at 199 draws per reference with the two local tails each ≤.0125 (conservative sufficient condition for four-test Holm). Compare estimated location with the planted interval. Test only if calibrated. This directly tests a concentrated passage even if the remaining eight panels look ordinary.

### Follow-up 3 — Best possible detection of one wholly marked block

Fixed after learning that W534 controls have 57–92 full-panel marks per packet versus 247 here, and seeing the pooled exact law. Conditional sensitivity only. Under the low reference, choose a legal packet and one fully unmasked start uniformly as a pair, conditioning on all q positions there being marked, q=2…8 separately. This weights starts by their null feasibility. The likelihood ratio after hiding the planted start is X/E(X) where X counts all such windows, including overlaps. Compute the optimal size .05 randomized detection probability at known q from the exact null histogram of X. Also compute the best probability of locating the actual start, selecting one among X, and the power of the existence check when size permits. No optimization over q on the observed packet, no new lead criterion. Use a separate counting implementation, check q=2 against the full low laws, check all q by explicit enumeration on short panels. This asks which short isolated blocks any test could credibly detect against that particular reference, even granting knowledge of the planted length.

### Follow-up 4 — Preserve the order of repeated signs

Fixed after the two scan tails. N and low both scramble the repeated ranks. Condition each reference further on the entire ordered subsequence of non-singletons and the set of singletons in each contiguous movable segment. This preserves local frequency differences across mask gaps and retains the order of repeated signs while allowing marks to cluster. Uniformly reinsert the marks subject to all no-double constraints, including the two ends of each segment. Derive and convolve exact panel laws by counting occupied gaps. Replay via a left-to-right insertion recurrence, test small cases against enumeration and validate sampled strings.

Sensitivity check of the original score and breadth only, no route to a new positive. Before interpreting the two conditional tails require ≥18/24 and ≤2/24 on the original planted pairs using the same two-tail Holm .05 rule and breadth relative to order-conditioned N with 199 surrogates per packet. Streams order-{pos,neg,eye}-{N,low}, same case and draw order. For the Eyes compare exact calculations with 999 draws. Report how many unmasked marks retain any freedom to move and the range of possible scores. A calibration miss limits this comparison to descriptive accounting.

### Follow-up 5 — Transfer to imperfect passages at Eye frequencies

Fixed after the gap check. W534 controls are sparse and a forced solid block may overstate practical power. Estimate power conditional on the Eye histograms, masks and frequent-sign positions, without rescoring the observed order. Use 65,535 legal draws per panel under each original reference (arms transfer-N and transfer-low, case = panel index) to compute global minimum-score ranks for the 6,525-window scan. Keep the two ≤.0125 thresholds from local controls. Compare to the exact pooled decision (33 edges and ≥5 panels above exact N means) and an oracle told the exact window. The oracle uses the upper tail of the number of marks there under low with nominal .05, so it has both better location information and a less strict threshold. Independent replay via explicit interval enumeration and by recomputing global ranks. Check simulated edge laws against exact results. No new Eye tail or SIGNAL criterion.

Draw 8,192 low packets per cell. Include unmodified baseline. For lengths 6,12,24 use respectively 3/4/5/6, 6/8/10/12, 12/16/20/24 forced marks. Choose one interval uniformly from wholly unmasked starts with enough low positions and enough unmasked marks in its panel. Then choose the forced positions uniformly among its low cells. Uniform legal low shuffles conditional on those positions being marked, permitting additional marks. Report empty design cells as impossible under fixed frequent locations or counts. For each cell sample all other panels independently. Use transfer-W-K (width, forced count, baseline 0-0), case zero, packet then panel order. Record hits, correct-panel wins, and interval recovery (at least half the true window covered on the correct panel among calls). Cap as in primary. These are separate sensitivity estimates, with no selection to reclassify the screen.

### Follow-up 6 — How many affected panels does the primary screen need?

Fixed during transfer simulations. Model the original best-of-64 plant directly at Eye frequencies. Let an unknown subset of panels select the most clustered among K independent low draws per panel, the rest taking one draw. K = 2, 4, 8, 16, 32, 64. Use exact low CDF powers and the original exact N breadth and pooled cutoffs, varying the affected subset over all 512 possibilities at each K. Report mean and worst-case detection probability by subset size, the loss from the breadth requirement, and the weakest subset at K=64 for each size. For K=64 also invert the observed total alone against the maximum inclusive lower tail over subsets of each size at .05. This is a conservative conditional upper confidence limit on the number of such panels, even with arbitrary fixed identities. Replay the average by a second dynamic program summing over identities as panels enter and check monotonicity under adding a selected panel. This measures sensitivity to the stated artificial selection rule only. No new test for a lead.

### Follow-up 7 — Does the W534 source itself create clusters?

Fixed after the conditional power studies. Artificial selection and a randomized negative leave open how often the unselected W534 language generator clusters marks. Generate 1,024 fresh accepted scaled packets per language on XXXI–L, as before. Use the same frozen pooled rule with 199 surrogates per arm on each original, independent low draw and best-of-64 positive. Share the 199 N and 199 low reference scores among the three matched versions since histogram, mask, fixed joins and the ≥4 locations agree. Use natural-LANG-source, natural-LANG-plant, natural-LANG-N and natural-LANG-low with case 0…1023 per language, same panel/draw order. Exact edge/run replay on all three versions and first and last draws of each panel reference, assert invariance of conditioning. Require the original calibration thresholds on the first 24 pairs per language for interpretation. Report rates, mean unmasked marks, edges and mean original-minus-negative, with paired sampling error. Inspect runo concentration by recording accepted chapter frequencies. Descriptive at the generator level only. No classification of the Eyes by language, no new route to a positive. This compares a structured alternative to the null without assuming synthetic singleton rates match the Eyes.

### Follow-up 8 — Condition on identifying the same copied passages

Fixed during the source experiment. The atlas records maximal matches. Merely fixing A can lose that property or introduce extra matches. As a sensitivity check retain the original score and test rule, but in both references additionally pin clock 24 (retains opening mismatches) and the immediately preceding and following cell of every atlas leg. Score these extra fixed cells when otherwise eligible. Reject a whole legal packet unless the historical Core751 detector returns exactly the same 18 coordinate pairs. This deliberately conditions more strongly than preserving the catalogue alone. Record how often the ordinary N/low references reproduce the list, as well as acceptance and conditional means/tails for this stricter experiment. No new way to call SIGNAL.

Use the discovery rule in scripts/m61_core751.cpp, matching earliest-panel prefix cuts, bidirectional maximality, length ≥24, ≥3 repeat ties and literal fraction ≤1/4. Use signature grouping on the first 24 followed by bidirectional extension checks. Validate against direct exhaustive offset comparisons for the observed packet, planted and negative controls and sampled rejections. Compare sorted complete lists, no hit caps. Use independent random label permutations fixing 66 as an extra equality-pattern control, with literal/cut filters recomputed.

Calibrate on 24 pairs of artificial reorderings conditional on the actual counts and tightened mask, preserving all core copies. Per panel take the best of 64 legal stricter low draws, or one independent draw, resampling each whole version on a catalogue discrepancy. Since every simulated version has identical conditioning, draw independent sets of 199 accepted stricter reference packets per version. Require the original ≥18/24 and ≤2/24 before interpreting 999 per arm. Replay by runs. Use arms atlas-plant, atlas-{pos,neg,eye,ordinary}-{N,low}, case indices as before. Packet-major then natural panel order, 100000 proposals per accepted packet and the original panel cap. Catalogue survival in ordinary shuffles is a diagnostic on 999 new packets per reference. No claim that these resampled controls are independent new ciphertext evidence.

### Follow-up 9 — Source of the Finnish shift

Fixed after observing the unselected generator means. The W534 repair assigns two labels to a plaintext letter occurring exactly twice as a double. Both outputs are then forced singletons, creating an adjacent pair. On the same packets, verify generation hashes and split observed marked edges into these forced pairs, other same-plaintext-letter pairs and different-letter pairs. Under low, given any pattern of marked positions, free singleton identities are uniformly exchangeable. Thus split expected low edges by the proportions of all unordered free singleton pairs in those three classes per panel. Use a new 199 low draws per packet, same arm seed convention with split-LANG-low and case i, natural panel order. Verify against direct category counting on the shuffled signs and actual signed counts from the previous receipts.

Panels with fewer than two free marks have exactly zero edges and need no draws. For confirmation repeat the partition on 1,024 new W534 scaled packets per language with arms fresh-LANG-source and fresh-LANG-low. Same fixed generator and caps. Look for positive total excess and a forced-pair contribution at least as large as that excess in fresh FI, with no prediction of zero residual. Report packet-level paired errors. Synthetic mechanism accounting only. The plaintext letter identities are supplied by the generator. No attempt to infer such labels on the Eyes.

### Follow-up 10 — Preserve the selected list without pinning its boundary signs

Fixed after 0/1,998 ordinary packets recovered the atlas, seeing the stricter check and inspecting flank geometry and single-constraint feasibility. Drop the extra pins of follow-up 8. Condition the original two shuffled laws only on identical Core751 cuts and complete catalogue. Require original counts and no doubles, with [0,24), A and the usual low pins. Preserve all first mismatches at clock 24 needed for those cuts by rejecting cut changes. Keep both flanks of every core incompatible with extending its map. Uniformly sample indexed occurrences for movable flank variables independently with replacement within their panels, rejecting constraint failures within each connected group of variables. Reject duplicate occurrence indices within a panel across those groups. Shuffle unused occurrences uniformly into the rest. Reject adjacency violations within each connected group of panels, then assemble independent panel groups and reject on a cut or full-catalogue difference. No optimization based on surrogate scores.

Use the 24 positive and negative orderings from follow-up 8 for calibration. They all meet this looser support. Use independent 199-packet references per version then 999 for the Eyes, same pooled decision and calibration criteria. Streams selective-{pos,neg,eye}-{N,low} and case as before. Require all accepted totals to replay by runs, compare detector against direct search for sampled packets, and verify a toy coupled-flank conditional law by exhaustive indexed assignments. Record rejection workload and mean/tail shift relative to fixed flanks. Cap 100000 attempts per draw at each level. No new route to a positive. This isolates the atlas-selection issue from the extra conditioning used to make it tractable in follow-up 8.

Implementation detail fixed before selective draws. Enumerate the legal Cartesian product in each small flank component once, then sample that list uniformly. This implements the local conditional draw without retries. Use the same canonical occurrence indexing of the observed panels in every reference, since every version has identical multisets and pins. Process sorted variable and panel components, and sorted positions within them.

### Follow-up 11 — Check the local scan at the opening boundary

Fixed after the conditional pooled results. The local winner starts exactly at clock 24, pinned in follow-up 8. Also, none of 1,998 ordinary packets recovered the atlas, and W534's sparse local controls transferred poorly to dense singletons. Address both issues together. Use the same 6,525-window scan, with the selective sampler from follow-up 10, allowing clock 24 and the flanks to move. Repeat the full scan on 999 accepted packets per arm, reporting the local tails as a robustness check only. No new location or width selected for testing. Record the frequency of a fully marked E2 [24,28) among all accepted reference draws descriptively, without using this selected location as a significance test.

Calibrate on 24 pairs at the actual counts. Force one solid eight-mark block, the top length from the power envelope, chosen uniformly among starts with eight movable low sites outside the extra pins of follow-up 8 and ≥8 such marks in the panel. This gives possible sites on E1, W2, E3 and W3. Draw an independent catalogue-preserving low packet. Holding its flanks and clock 24 fixed, resample the chosen panel's remaining low cells uniformly with eight forced marks at the selected site. Reject doubles and catalogue changes. Retry the whole positive draw if infeasible. Negative is a separate selective low draw. Use 199 independent accepted packets per arm per case and the same conservative two local tails each ≤.0125 as before. Require ≥18/24 positives and ≤2/24 negatives, check localization, and report how often the pooled rule detects these same localized positives as a power comparison. Use catalogue-block for plants and catalogue-{pos,neg,eye}-{N,low} for references, same order and caps as follow-up 10. Replay each target and sampled references by direct windows. This is the final robustness check, with no change to the primary.

## What was run

Run from the root with `python3 -B scripts/work/W566/NAME.py`. Standard library only, no installation. Receipts under `results/work/W566/`. Scripts use the Batch 27 stream rule above throughout. Timings are elapsed seconds per script or stage, some overlapping on two single-thread jobs.

| NAME | Receipts (.json) | Work | Seconds |
|---|---|---|---:|
| main | controls, eye | 28 source proposals, 24 accepted, 14,040 plant/negative shuffles, 171,936 calibration and 17,982 Eye surrogate panel draws | 75.66 + 9.18 |
| exact | exact | 18 conditional histograms, 1,136 tiny checks, joint score and breadth convolution | 166.64 |
| local | local_controls, local | 37 proposals, 24 accepted, same number of surrogate panels as main | 119.72 + 61.97 |
| passage | passage | 63 conditional histograms, 126 small checks | 16.93 |
| gaps | gaps | Original 24 pairs replayed, same surrogate counts, 231 tiny checks | 64.33 |

W534's test split uses W510's `moments.parameters`, `unknown.design` and `screen.emit`, with W424 prefix depths. Choose one runo per packet, project openings, allocate ceil(letter count/3) capped at five with double repair, exclude previous output and permute panels separately fixing 66. Require packet union 83. The code only reuses the public generation path. No W534 test draws were reused. The atlas intervals are **coordinates** on synthetic packets, with no attempt to manufacture the actual copies. On the Eyes, both physical readings (including partial tails), JSON trigrams and CSV agreed at all 1,036 positions. All 18 paired intervals verified as bijective relabelings. A short byte translation table failed before any control scoring, then parsing an extra empty row after the trailing delimiter stopped the first input check. Fixed both, retaining the completed calibration before continuing the input stage. No selection change.

## Results

### Adjacent pairs

Calibration passed 24/24 positives (each tail .005 in every case, 6–8 panels above N) and 0/24 negatives. In the Eyes, 247 full-panel singletons left 108 outside the masks. They formed 83 runs, so 108 − 83 = 25 marked edges. No edge crossed a gap. Both implementations agreed on plants, negatives and every surrogate. The table gives full and retained marks, movable positions, observed edges and observed minus the respective 999-draw mean. Run lengths are in clock order. The receipt also gives zero-based run starts.

| Panel | Marks full/free | Moves N/low | Edges | Excess N | Excess low | Runs |
|---|---:|---:|---:|---:|---:|---|
| E1 |25/10|49/41|1|−0.818|−0.834|1,1,1,1,1,1,1,2,1|
| W1 |24/5|23/21|0|−0.763|−0.789|1,1,1,1,1|
| E2 |24/8|33/30|3|+1.394|+1.362|4,1,1,1,1|
| W2 |33/26|77/65|9|+0.647|+0.912|3,1,2,2,1,1,2,2,1,1,1,1,1,3,2,1,1|
| E3 |26/15|84/63|2|−0.447|−0.444|1,1,1,2,1,1,1,1,1,2,1,1,1|
| W3 |28/26|99/87|6|−0.555|−0.402|1,2,2,1,1,2,1,1,1,2,1,1,1,1,2,1,1,1,2,1|
| E4 |27/9|43/33|3|+1.390|+1.447|2,1,1,2,2,1|
| W4 |32/4|19/16|0|−0.550|−0.612|1,1,1,1|
| E5 |28/5|21/20|1|+0.148|+0.145|1,1,2,1|
| Pooled |247/108|448/376|25|+0.447|+0.786|83 runs|

Only E2, W2, E4 and E5 exceeded N. The pooled upper tails were 499/1000 for N and 460/1000 for low (498 and 459 draws at least 25). Holm-adjusted values were both .920. The 8,991 accepted panel draws per reference took 16,663 and 13,210 proposals, respectively.

### Follow-up 1 — Exact check

Each legal sequence has constant weight because the multiplicities of permuted labels are fixed. At each slot the counter multiplies by the number of labels in the chosen class, excluding the previous label if adjacent and forbidding the labels of pinned neighbors. It tracks original singletons separately from labels with one copy left. An edge shifts the polynomial by one. Packed integer coefficients have more bits than needed for the entire unrestricted multiset count. No carry can occur since prefixes at any depth admit distinct unrestricted completions.

| Reference | Exact mean | SD | Inclusive upper tail | Panels over reference |
|---|---:|---:|---:|---:|
| N |24.4791|3.7408|.492570|4|
| low |24.2097|3.7267|.463937|4|

The maximum absolute panel difference between theoretical and sampled acceptance rates was .0172 or less for N, .0136 or less for low. The first pooled score passing both exact tails was 33. Counting breadth as well, the conditional call probabilities at multipliers 1, 1.25, 1.5, 2, 3, 4 and 8 were .0144, .0925, .2702, .7012, .9844, .9995 and >.99999. The 80% point was 2.1634. Inverting the total-score law at 25 gives a one-sided upper limit of 1.6852. These probabilities use exact-law thresholds rather than finite simulation ranks.

### Follow-up 2 — Scan

24/24 positives and 0/24 negatives passed. The best window equaled the inserted block in 19 cases and contained it in all 24. The all-window and endpoint calculations agreed on both control arms, spot checks of their surrogates and every Eye replicate. At a fixed positive mark count, trimming unmarked ends only improves the hypergeometric score until both ends are marked or width two is reached.

Of 6,525 windows, E2 [24,28) won with four of four marked. Its single-window score 7/4092 became .451 against N and .438 against low after repeating selection. All four pooled/local Holm values were 1. The longest run was at least four in 679/999 and 658/999 reference packets.

### Follow-up 3 — Conditional power ceiling

A second counter keeps fixed-neighbor labels individually identified throughout, groups other unmarked signs by remaining stock, and maintains the current streak truncated to q−1. It reproduced every q=2 coefficient for each low panel and the pooled polynomial. Under the specified plant, every compatible hidden start is equally probable given the output. Thus the best locator succeeds with probability P(X>0)/E(X). The best size-.05 detector spends its allowance on largest X first, randomizing at the cutoff. The following are conditional design properties for one prespecified width at a time.

| q | Mean windows | P(any) under low | Best detection | Best localization |
|---:|---:|---:|---:|---:|
|2|24.210|≈1|.066|.041|
|3|5.413|.994|.101|.184|
|4|1.195|.636|.192|.532|
|5|.263|.192|.452|.728|
|6|.0566|.0433|1|.765|
|7|.0127|.00994|1|.781|
|8|.00276|.00227|1|.821|

For six or more in this table the existence check alone has size below .05. It necessarily detects the constructed plant. A single hidden run of four is intrinsically hard under this law, even with its length supplied.

### Follow-up 4 — Repeat order fixed

After deleting m marks, let g be the number of gaps around the remaining signs, including ends. Where equal neighbors would touch, h gaps must be occupied, including conflicts with fixed exterior neighbors. For m positive, exactly t occupied gaps give C(g−h,t−h) C(m−1,t−1) binary patterns and m−t edges. The constant m! orderings of the marks cancel. A separate recursion chooses the next mark or the next repeated sign. The sampler reserves mandatory marks then uses uniform stars and bars.

Both simulated and exact calibrations gave 22/24 positives and 0/24 negatives. Across segments with a variable mark pattern, N retained all 108 marks and low 100. The pooled ranges were 0–90 and 3–53. Exact means were 24.574 and 21.214 with tails .5034 and .1432, compared with simulated means 24.562 and 21.359 and tails .490 and .147. Four panels exceeded order-conditioned N. Conditioning further made the low comparison more favorable to clustering, still short of the required evidence.

### Follow-up 5 — Imperfect passages

Run `transfer.py N` and `transfer.py low` (137.76 and 152.99 s), then `transfer.py test 0` and `transfer.py test 1` (95.34 and 96.78 s) with the same invocation pattern. See transfer_N, transfer_low, transfer_test0 and transfer_test1. The largest absolute CDF difference between simulated and exact single-panel edge distributions was .00433 or less across 18 cells. Both ascending order and cumulative counts verified the scan thresholds. Fast endpoint scores were checked against direct windows every 1,024 calibration and 256 evaluation packets. Among 98,304 evaluation packets, each populated row had 8,192 trials. Conditional on the fixed calibration, the largest possible binomial standard error is 0.56 percentage points per row.

| Window | Forced | Eligible starts | Pooled % | Scan % | Right panel % | ≥Half covered % | Oracle % |
|---:|---:|---:|---:|---:|---:|---:|---:|
|Baseline|0|–|1.54|0.90|–|–|–|
|6|3|356|2.03|1.35|0.60|0.57|39.12|
|6|4|343|2.82|2.58|1.93|1.92|83.94|
|6|5|269|4.28|9.00|8.11|8.11|100|
|6|6|94|7.70|53.38|52.92|52.91|100|
|12|6|274|3.34|8.08|7.32|7.25|89.25|
|12|8|263|5.91|47.20|46.72|46.69|100|
|12|10|156|13.88|83.06|82.86|82.86|100|
|12|12|8|32.89|100|100|100|100|
|24|12|168|6.46|46.59|46.15|44.54|99.96|
|24|16|130|16.24|94.12|93.93|93.70|100|
|24|20|80|56.05|100|100|100|100|
|24|24|0|–|–|–|–|–|

Panel and half-coverage entries count successful calls with the indicated localization, divided by all trials. The 12/12 case is possible only in W3. Different rows have different feasible locations. The oracle has the advantage of knowing the start, using just low, and testing at .05. Follow-up 3 grants a fixed length and uses one size-.05 test with a different prior on location. These advantages explain why detecting a solid six-cell block can be certain there while the full scan detects only about half here.

### Follow-up 6 — Varying the number of clustered panels

`subsets.py` took 9.15 s (subsets.json). For K independent low draws, the maximum's CDF is the Kth power of the single-draw CDF. Difference integer powers before normalization. Enumerating 3,072 subset and intensity combinations and summing by subset size in reverse panel order agreed within 1e−12. Adding an affected panel never decreased power. With all nine affected, power for K=2,4,8,16,32,64 was .211, .798, .997, >.999, >.999, >.999. The minimum subset sizes guaranteeing 80% detection for every identity choice were unattainable, unattainable, 8, 7, 6, 6 respectively.

| Affected, K=64 | Average power | Worst power | Weakest identities | Largest P(total ≤25) |
|---:|---:|---:|---|---:|
|0|.0144|.0144|–|.6397|
|1|.0708|.0359|W4|.4751|
|2|.2343|.0896|W1 W4|.2889|
|3|.5172|.1982|W1 W4 E5|.1355|
|4|.7990|.4276|W1 E2 W4 E5|.03153|
|5|.9547|.7120|W1 E2 E4 W4 E5|.00334|
|6|.9953|.9254|E1 W1 E2 E4 W4 E5|.000086|
|7|.9999|.9959|all except W2 W3|<.000001|
|8|>.9999|>.9999|all except W2|<.000001|
|9|>.9999|>.9999|all|<.000001|

At K=64 the largest mean power loss from requiring breadth in addition to the score cutoff was .00475 or less. Inverting the total gives a conservative upper limit of three panels under this specific model at 95%. It cannot bound the number of real passages without assuming that same strong selection rule.

### Follow-up 7 — Unselected W534 language

Run `natural.py EN` and `natural.py FI` (811.38 and 851.53 s), natural_EN and natural_FI. First 24 positive/negative calls were 23/1 EN and 24/1 FI. All 20 test runos appeared, with 31–65 EN and 39–68 FI accepted packets per runo. Each language used 3,667,968 reference panel draws shared by matched versions.

| Language | Proposals | Mean free marks | Mean edges original / best / negative | Calls original / best / negative per 1024 | Paired original − negative ± SE |
|---|---:|---:|---:|---:|---:|
| EN |1,134|35.87|2.753 / 13.112 / 2.670|5 / 1014 / 5|+.083 ± .065|
| FI |1,204|30.10|2.169 / 10.814 / 1.842|9 / 991 / 2|+.327 ± .059|

The selected synthetic controls are easy to detect in this sparse regime. Unselected Finnish shows a small mean shift relative to shuffling, but even there fewer than 1% of individual packets passed the screen. These controls have much lower free-mark counts than the observed 108.

### Follow-up 8 — Reselecting the atlas

`atlas.py` took 233.35 s (atlas.json). None of 999 N or 999 low ordinary packets recovered the identical list. Every one lost an original hit and gained a different hit, which can include a changed boundary. N retained 6–16 exact windows, low retained 11–17. The core cells themselves remained fixed. Retaining those cells alone does not ensure the detector would select the same intervals.

The fast detector compares previous-occurrence distances within sliding 24-cell signatures, extends compatible prefixes, checks the left edge by next-occurrence distances and applies the literal filter. It agreed with direct partial-bijection scans of all offsets on the Eyes, 48 controls, six sampled discrepancies and an independently renamed packet (19 hits after recomputing opening and literal filters, seed arm atlas-perm, case 0).

Fixing the additional flanks and clock 24 left 420 N and 353 low movable cells. Calibration gave 24/24 positives and 1/24 negatives, using 9,607 and 9,639 respective packet proposals for 9,552 accepted per arm. The subsequent 999 accepted per arm took 1,009 and 1,011 proposals. The means were 24.841 and 24.332, tails .524 and .464, breadth four. The miss persists under this stronger conditioning. It does not estimate the effect of conditioning on the list alone.

### Follow-up 9 — Attributing synthetic edges

`split.py EN` took 156.11 + 156.02 s, `split.py FI` 144.16 + 143.19 s. See split_{EN,FI}_{natural,fresh}. Prior wires matched both original hashes and all packet scores. Fresh generation took 1,133 EN and 1,216 FI proposals. Singleton labels cannot violate the no-double constraint, so their identities are interchangeable in any legal pattern. The largest difference of mean edges per packet between the proportional split and directly counted shuffled categories was below .00075.

| Cohort | Forced double excess | Other same letter | Different letters | Total ± paired SE | Residual after forced ± SE |
|---|---:|---:|---:|---:|---:|
| Original EN |+.218|−.019|−.090|+.109 ± .048|−.109 ± .047|
| Original FI |+.218|−.004|+.092|+.306 ± .041|+.088 ± .038|
| Fresh EN |+.232|−.022|+.017|+.227 ± .048|−.005 ± .046|
| Fresh FI |+.218|−.0002|+.034|+.252 ± .041|+.034 ± .039|

The fresh FI total was positive. The forced contribution fell short of the full excess, missing that part of the prediction. The remaining .034 was smaller than its sampling error. Fresh English shows a comparable forced component. This is a property of the supplied generator and warns against attributing a small surplus of adjacent marks to special passages or a particular language. It does not identify any Eye sign as a doubled letter.

### Follow-up 10 — Selective null with movable flanks

`selective.py N` and `selective.py low` took 445.54 and 123.99 s. Use `selective.py summary` for the paired decision. Eleven N and eight low flank components were small enough to enumerate, largest accepted tables 57,145 and 33,582 indexed tuples. A pair of flank labels must violate the core bijection. This constraint is necessary since every leg starts strictly after its cut. Conditioning independent uniform occurrence-index draws on those local constraints and no index reuse leaves constant weight for each permissible partial deal. The number of ways to complete a deal before rejection is constant. Adjacency checks factor across independent panel groups. Final whole-packet rejection handles cuts and any changed catalogue. This preserves the uniform law conditional on the specified information. The toy check matched 28 indexed assignments over seven distinct legal packet outcomes.

Calibration passed 24/24 positives and 0/24 negatives. Across controls plus Eyes the sampler needed 73,225 N and 20,456 low assembled packets for 10,551 accepted per arm. Of the 7,129 N proposals in the Eye reference, 282 changed cuts and 5,848 others changed the list. Of 1,968 low proposals, 95 changed cuts and 874 others changed the list. The means were 24.776 and 24.497. Relative to pinning the boundary labels, the shifts were −0.065 and +0.165. Tails were .532 and .493 versus .524 and .464 with pinned boundaries. Breadth was still four.

### Follow-up 11 — Local result after catalogue selection

`catalogue_scan.py N` and `catalogue_scan.py low` took 416.05 and 87.63 s. Use `catalogue_scan.py summary` for the paired decision. There were 51 eligible block starts. At the observed frequencies, the local rule detected 19/24 eight-mark blocks with 0/24 negative calls. Every successful window contained its planted block. The pooled rule detected only 3/24 of the same single-block positives and called 1/24 negatives. This is a useful distinction between the two alternatives.

E2 [24,28) remained the winner. Among all 10,551 accepted reference draws per arm the particular stretch had four marks 26 times for N and 44 times for low. Its location was chosen by scanning the Eyes. The relevant comparison repeats that search everywhere. The 999 accepted Eye reference packets per arm gave full-scan tails .484 and .470. The accompanying pooled tails were .539 and .508, breadth four. Thus keeping the detector outcome, including the opening cuts, did not rescue either prediction.

## Limits

This tests the placement of signs used exactly once in their entire post-frame panel. The mask removes 579 cells and leaves sharply different amounts of information across panels. The two main shuffle laws are conditional order models. They do not model an encryption algorithm. Preserving the observed atlas cannot establish that its windows encode shared words. The additional conditional comparisons are sensitivity checks on the same nine panels. The local search was motivated by the observed runs and supplies no independent confirmation.

The pooled test has useful power for widespread, strong clustering. It can miss even a perfect block in a single panel. The local test can miss a short or mixed passage. Neither result rules out rare-letter effects in general, clusters inside excluded regions or any cipher family. No plaintext candidates, unknown-key fit or recovery gate were involved.

Final check with `python3 -B scripts/work/W566/verify.py` read the CSV independently and checked run starts and lengths, per-panel counts and excesses, pooled cutoffs, paired decisions, generator receipts and file budgets. All 23 JSON files together occupy 1,186,357 bytes, largest 210,127. No bulk files, changes outside the W566 paths, commits or pushes.

## Next

No further W566 run proposed. Exact placement laws settle the primary comparison. The scan, transfer experiments and catalogue conditioning address dilution, synthetic count mismatch and selection of the excluded regions. A different rarity definition or a separately predicted location would change the question. More draws at these same settings would only refine tails far from the decision thresholds.

WORK_SUMMARY id=W566 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
