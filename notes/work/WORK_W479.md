# W479 — Look for four hidden label blocks on unseen panels (Codex worker, GPT-6, 2026-12-12 01:09:43–02:04:55 UTC)

## Result
The four groups learned on panels 1–6 put 20 of the last three panels’ 76 adjacent pairs together. Random order predicts 20.12. The small advantage in count similarity was common under both controls.
The required test missed all 24 four-block plants, so its negative result is **UNCLEAR**.
A separate nine-fold test detected 23/24 fresh plants and 0/24 matched shuffles. It found no comparable pattern on the Eyes.
Even after fixing the observed counts, strong shared preferences produced more transfer than seen here. Weak preferences and other uses of marks remain open.

## Test as fixed before running

I2329-2 in notes/gather/GATHER_2329.md draws on the row/page construction (F2329-6) and four different marks in a Reims key (F2329-13). Neither example guarantees that adjacent signs prefer the same section. This screen tests that stronger prediction together with similar frequencies. Targeted searches of notes/IDEAS.md and data/research-map.json for four blocks, mark blocks, block partitions, clustering, neighbour profiles and average linkage found no equivalent transfer test. The step 1061 SD_TRIPLE and WALL9 ideas concern exact common partitions of maps. W479 learns from local neighbours alone. The masks, inventory and opening structure are known from all nine. The unseen quantity here is transfer on the last three under this rule, with no claim of fresh data.

One menu entry. Validate E via corpus.load and triangles and the CSV in natural order. Rank the sorted full body inventory after setting aside each raw c0. Remove body clocks [0,24) and A (both sides of all 18 ATLAS.json rows). Never join across a removal or panel boundary. Count every remaining training occurrence on panels 1–6. On those ranks with positive count concatenate counts of immediate left and immediate right neighbours (83 each), normalize to unit length, keeping zero vectors at zero. Merge clusters by maximum mean cross cosine until four remain. Resolve ties at 1e-12 precision by lexicographically smallest pair of minimum ranks. No size repair.

On panels 7–9 discard unseen ranks without bridging. Pool same-group adjacent edges minus expected number, divided by total eligible edges. Under a random permutation of each panel's retained eligible cells the probability is sum_g m_g(m_g−1)/(n(n−1)) using its group totals m and n cells. This centering allows repeats. For each distinct unordered pair of training ranks take the mean absolute difference of their three panel counts (zeros included), then subtract the within-group mean from the between-group mean. Undefined scores fail. Require both strictly positive, minimum size five and all four one-sided upper tails passing Holm .05. Use (1+#≥)/(1+draws) with 1e-12 tie tolerance. Include small clusters in null scores to avoid rewarding a valid size by itself.

* M uses 1,999 independent membership permutations within four nearly equal slices of ranks sorted by (training count,rank), extra ranks in earlier slices. This preserves group sizes and quartile composition.
* N uses 999 independent packets, shuffling each whole body suffix after clock 23 uniformly with rejection of any double including the prefix seam. Reapply the same positional mask A after shuffling and redo training, omission and both scores. This preserves pre-mask panel totals. M instead conditions on the exact scored data.
* Use SHA-256 of W479|arm|case as big-endian PCG64 seed per stream. Generate 24 balanced 21/21/21/20 random rank partitions. In each panel start uniform, then choose the same block with probability .65 or another uniformly, then uniform member excluding the previous rank. Use full body lengths, same masks, fixed synthetic first 24 for N. Pair each plant with an independent-order packet from that suffix multiset conditional on no doubles and seam. Run the entire rule on both. Require ≥18/24 positive hits and ≤2/24 false calls. Replay cluster and score calculation independently including direct edge sums. Failed calibration or replay gives UNCLEAR even for a miss. With passing controls a joint hit gives SIGNAL, otherwise NOTHING for this prediction. No decryption or key inference.

### Follow-up 1 — locate power loss (fixed after primary runs)

Use the same 24 pairs as paired diagnostics. Supply true memberships on training-present ranks for each packet including its own N replicates, rerun M using the same streams, and keep the original score and thresholds. Report Holm across all four as before and separately within each endpoint's two tails as an ablation, plus training partition agreement by adjusted Rand index. No new Eye decision. Also repeat the Eye control with 999 draws shuffling only retained cells, holding out all atlas cells from exchange and rejecting doubles against every seam (arm fixed-N, case 0). Evaluate the original deterministic groups against this alternative retraining null and M. Report as sensitivity only.

### Follow-up 2 — use all nine panels out of sample (fixed after the oracle diagnostic)

The learned rule went 0/24 and the oracle only 9/24. To distinguish an uninformative conditional count prediction from a weak split, use nine leave-one-panel-out folds and average over candidate four-way assignments rather than relying on a single dendrogram cut. This is a separate sensitivity experiment. It cannot change the primary verdict. No fitted cipher model, plaintext or key search. All masks and non-bridging rules stay fixed.

* Training target on 83 ranks in groups 21/21/21/20 is proportional to exp(beta × number of same-group training edges), beta = log((.65/20)/(.35/62)). This approximates the balanced Markov alternative, treating the smaller group identically. Randomly swap two ranks with Metropolis acceptance. Six independent random starts per fold, 16,384 proposals each, first half discarded, save every 512 thereafter. No convergence assumption for the test. The sampler defines a finite statistic. Training-absent ranks remain latent fillers and are omitted from scoring. Reuse an identically generated schedule for all packets within a fold (common random numbers, SHA-256 W479|schedule|fold to initialize deterministic generator). Include every saved state with equal weight. No state selected by its test performance.
* For each held panel use the original adjacency excess averaged over states. Use between minus within absolute count difference with pair totals pooled across states in that fold. Combine adjacency by eligible edge count and count differences by equal panel weights. Evaluate both the new method and an oracle using the true partition on synthetic data. Use N (999) as the inferential control, repeating every fold and assignment. Cross-fold M shuffles do not preserve training dependence, so do not treat them as exchangeable. As a dependence-preserving second control on Eyes repeat with atlas cells fixed as in Follow-up 1. Require both scores positive and both N tails ≤.025 (Bonferroni two endpoints), same requirement for the fixed-atlas version on Eyes. Report adjacency alone at .025 as a component diagnostic. No additional candidate selection or Eye signal credit.
* Fresh 24 .65 cases from arm cv-plant, same law as above, paired with an independent matched suffix permutation from cv-null. Both use a shared reference set of 999 draws from cv-N, independent of both cases. Both have identical suffix multisets and seams. Require ≥18/24 joint detections and ≤2/24 false calls to interpret joint sensitivity, same limits separately for the adjacency diagnostic. Eye arms cv-eye-N and cv-fixed-N case 0. Replay all original fold scores by direct sums and check swap updates against full energies. If calibration fails, report raw results only.

### Follow-up 3 — fixed-count alternatives (fixed while the nine-fold controls ran)

Ordinary Markov plants can have very different counts from the Eyes. Test the sharp counter-hypothesis that local block preference survives even if **every retained per-panel rank total** is fixed. Here the count endpoint cannot have the intended generative interpretation. Use the nine-fold adjacency statistic alone. This is a separate finite model check, conditional on the published masks and frequency table, without claiming that the masks would have been rediscovered on simulated packets.

* For each packet first draw a uniform 21/21/21/20 rank partition. In each panel fill retained positions from exactly its retained multiset with probability proportional to r^s, s the number of immediately consecutive retained edges within a block. Keep excluded cells fixed, forbid every identical neighbour including both seams. Set r=(p/20)/((1−p)/62) for p=.45,.55,.65,.75,.85, plus r=1 as reference. These are nominal settings. Measure actual same-block fractions. All panels share the draw of the partition. No fitting to Eye order.
* Draw block words exactly by suffix weight recurrence on four remaining counts and last block, dropping the dependence at gaps. Shuffle individual occurrences uniformly inside blocks then reject the **whole panel draw** if any double occurs. Limit 100,000 trials per panel, failure means UNKNOWN for that arm. Check small words by enumeration, verify all margins and seams, and compare r=1 to the independent fixed-atlas N. Use 4,095 draws per arm, streams W479|tilt-index|case (indices 0 through 5 in increasing r). Record empirical sensitivity against Follow-up 2's cv-fixed-N upper .025 tail, with r=1 false-call rate. Demand at most .05 calls at r=1 and ≥.75 sensitivity for an informative setting.
* For each of the five alternatives, locate the Eye adjacency statistic in the **lower** tail, inclusive plus-one with Holm .05 over five. Treat only a calibrated low rank as evidence against that precise random-partition order law. This cannot establish a positive Eye lead, exclude all partitions, or give a continuous bound between grid points. Independently replay the fold scores on the lowest .65 draw and one reference draw.

### Follow-up 4 — separate training method from panel split (fixed during Follow-up 3)

Use the original primary 24 paired cases and Eyes, including their original 999 N draws. Compare the original 6→3 split under the swap sampler to the original linkage, then compare nine-fold transfer under both on those very same packets. This paired diagnostic controls case difficulty. One scheduled sampler fit on 1–6 uses the Follow-up 2 schedule for fold index 6, holding out all three last panels. Use the same assignment draws for all three and pool as in Follow-up 2. For M apply the same quartile permutation to every draw of a packet before scoring. Require minimum five for every estimated group in all draws. For linkage in nine folds report both the size-free endpoint diagnostic and how often the minimum is met across all folds. No alteration to the primary size requirement. Compare counts of each positive endpoint at N p≤.025 and their conjunction across all four cells, separate from the primary rule. Also report full Holm and M on the new 6→3 estimator. Replay the 6→3 estimated scores independently. No new Eye decision. This uses earlier packets for diagnosis, with no independent validation credit.

### Follow-up 5 — panel-specific blocks and alternative section counts (fixed before this challenge)

A test for *stable* groups should ignore blocks remade on each panel. Its response to a different number of sections determines whether success would identify four. Use a stricter order-preserving null R and nine-fold estimation, with the same two positive endpoints and .025 per endpoint. In each of 999 draws independently relabel the retained ranks on each panel uniformly within exact retained-count strata and reject any double at a fixed seam. Thus every panel's equality pattern, intact local runs up to relabelling and every rank total survive. Relearn inside every draw. This null conditions away much of the frequency effect. Count results are diagnostic, with adjacency the direct stability test.

Generate 24 fresh shared four-block plants at .65 and 24 panel-specific controls obtained by independently permuting their 83 names on each complete panel. Also generate 24 shared two-block and 24 shared eight-block packets to probe specificity. For k sections use near-equal sizes, uniform other sections and same-section probability 1/k+(1−1/k)×(8/15), giving the same nontrivial block transition eigenvalue as .65 at four. No change to the four-group estimator. Use arms shape-k, shape-local for panel permutations, shape-k-R or shape-local-R for the nulls and shape-eye-R case 0 for Eyes. Require ≥18/24 four-block and ≤2/24 panel-specific calls for the respective endpoint or conjunction. ≥18/24 on either other k demonstrates the detector also responds to that alternative. Replay one full observed set of folds per kind, verify all equality patterns and count constraints. This is diagnostic only. It cannot change the primary verdict.

### Follow-up 6 — eliminate arbitrary section names (fixed after the conditional grid)

Holding the observed rank totals fixed makes Follow-up 3 depend on a prior over partitions. Return to the *unconditional* .65 Markov plants and ask whether arbitrary fixed memberships could explain the result. In each fold renumber the training ranks in first-observed order using retained cells from the other eight panels. Skip held-out ranks unseen in training. Leave absent ranks as latent slots in the balanced sampler. Under any global bijection, those training arrays and eligible test arrays are then identical. Thus a single simulation law for each size profile covers **every fixed assignment** of that profile under exchangeable within-section emissions, with the same position masks. No section labels learned from test data. Report the nine-fold adjacency component only, with the estimator otherwise unchanged. Require exact agreement after 100 global relabellings of Eyes and direct replay of observed fold scores.

Use three size profiles, 21/21/21/20, 10/15/25/33 and 5/5/5/68, to check sensitivity to section imbalance down to the requested minimum. Use the same initial uniform rank, uniform choice of a different section when leaving and uniform member other than the previous rank. Keep the primary masks as fixed positions, independent of the simulated packet. One common reference is independent uniform ranks excluding the previous rank, also on 83 symbols. Use 8,191 packets per law (arms invariant-0 through invariant-3, reference first), 4,095 separate reference packets (invariant-check) to set an upper .025 detection tail. Require ≤.05 reference calls and ≥.75 sensitivity per profile before interpreting an inclusive lower tail against the model, Holm across the three profiles at .05. This checks only the named unconditioned Markov laws. Conditioning them on observed totals or selecting spans adaptively would change the argument.

### Follow-up 7 — similar neighbour profiles without same-section adjacency (fixed before running)

A section mark could predict a consistent *other* section on the right, and another on the left. The original prediction would miss this even with supplied groups. Test just the nearest directed counterpart, four sections in cyclic order with .65 probability of the next section, otherwise uniform on the other three including the current section. Same uniform rank selection with no doubles. The ordered groups specify the cycle on each assignment. No search over alphabet orderings or other transitions. Use the same nine-fold sampler, changing the training reward and held adjacency credit to directed successor edges. The random-order expectation becomes sum_g m_g m_{g+1 mod 4}/(n(n−1)). Keep the count contrast as a secondary diagnostic. Use N for calibration and both N and R for Eyes. Require positive excess and p≤.025 for successor transfer, report the count endpoint at .025 separately and joint results. Use the same 18/24 and 2/24 thresholds separately for the successor and joint calls. Test 24 fresh cycle cases from cycle-plant, with paired cycle-null shuffles and 999 shared cycle-N draws, as well as the 24 shared same-section cases from Follow-up 2 with their original N as a specificity check. Use cycle-eye-N and cycle-eye-R case 0. Check directed energies by full recomputation and replay observed scores from pair probabilities. This final counter-hypothesis probes the phrase “similar neighbour profiles” in I2329-2. No positive promotion from this extra diagnostic.

## What was run

From repository root, put the existing ~/eyeloop/venv/bin on PATH (Python 3.12.15, NumPy 2.5.4). The default python3 lacked NumPy. Use one thread per process and at most two processes. Build with the installed clang++ (C++17, -O3, macOS shared libraries). The launcher warned it could not create an xcrun cache outside the workspace but produced loadable libraries. No installation. Bulk arrays and native builds live in generated/work_W479. The numbers below are elapsed seconds measured by the scripts. The following commands reproduce the calculations, shown serially.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=scripts/work/W479
bash "$d/build.sh"
python -B "$d/screen.py" controls
python -B "$d/screen.py" eye
python -B "$d/replay.py"
python -B "$d/diagnose.py"
python -B "$d/cv.py" 0
python -B "$d/cv.py" 1
python -B "$d/audit_cv.py"
python -B "$d/tilt.py" tiny
python -B "$d/tilt.py" 0 1 2 3 4 5
python -B "$d/report.py"
for part in 0 1 2; do
  python -B "$d/split.py" "$part"
  python -B "$d/shape.py" "$part"
done
python -B "$d/invariant.py" check 0 1 2 3 summary
for part in 0 1 2; do python -B "$d/cycle.py" "$part"; done
python -B "$d/verify.py"
```

Per-arm SHA seeds follow Batch 23. Primary cases 0–23 use plant, independent, positive/negative-N and positive/negative-M (suffix -N or -M on each arm). Eye case 0 uses eye-N and eye-M. Draw order is partition then panels in natural order, and for shuffles all pending rows of each panel, retrying rejected rows. M goes by ascending quartile. Native schedules use the low 64 bits of each digest. Swap proposals use SplitMix64. Fixed-count and invariant sampling use mt19937_64 with libc++. The 100 invariance checks use invariant-relabel, cases 0–99. Compact files are in results/work/W479. The order of primary arrays is adjacency then count, and M before N for p-values.

## Results

The 18 forward maps agree with both endpoint slices of the body carrier. Counts before omission of training-absent ranks are as follows.

| Panel | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Retained cells |49|23|33|77|84|99|43|19|21|
| Unbroken edges |47|20|30|76|82|98|41|16|19|

Training gives 365 cells, 353 edges and 82 ranks, omitting rank 27. The learned groups have 18, 18, 21 and 25 ranks. Only 472/999 N retrainings meet the minimum size. The partition is in eye.json as minimum-rank IDs with −1 for omission.

| Primary endpoint | Eye | M central 95% | M p | N central 95% | N p | Fixed-atlas N p |
|---|---:|---:|---:|---:|---:|---:|
| Adjacency excess |−.001595|−.10105 to .08863|.4395|−.09698 to .08345|.480|.444|
| Count difference |.003542|−.01975 to .02954|.367|−.07981 to .06891|.369|.344|

Of 76 eligible edges, 20 stay in the same group against 20.121 expected. The three panels contribute 11/41, 3/16 and 6/19 against 11.306, 3.930 and 4.886 expected. All 83 held cells survive. The absolute count differences sum to 1,208 over 3 × 816 within pairs and 3,735 over 3 × 2,505 between pairs (details.json).

All four primary Holm values are 1. Fixed-atlas M (new random draws) gives .423 and .3685. There was no text output to read. Primary timings were 48.06 s for 48 synthetic packets and .95 s for Eyes. Independent replay (84.93 s) recomputed mean cosine directly from original cross pairs at each merge, summed edges and ordered expected pairs explicitly and enumerated rank pairs for counts. All 49,000 partitions and all tail counts matched exactly. Maximum error over 146,951 score pairs was below 1.5 × 10⁻¹⁶. Follow-up 1 including fixed-atlas replay took 6.92 s. See controls.json, replay.json and diagnose.json.

### Follow-up 1 results

| Method / data, each of 24 | Valid sizes | Adjacency alone | Counts alone | Full rule | Median adjacency | Median count contrast |
|---|---:|---:|---:|---:|---:|---:|
| Learned / plants |12|5|0|0|.07536|.00552|
| Learned / shuffled |8|0|0|0|−.00723|.01011|
| Supplied / plants |24|24|9|9|.32380|.03565|
| Supplied / shuffled |24|2|1|0|−.01581|.00697|

Endpoint-only columns include the size requirement. Learned adjusted Rand agreement with truth on plants ranged from .0045 to .4459 (median .2302), versus median .0012 after shuffling. Two problems are visible. Clusters often fragment or merge, and three small test panels seldom give convincing count similarity even with perfect group assignments.

### Follow-up 2 results

All 24 new plants and matched packets finished, along with both Eye comparisons. Elapsed times were 213.80 and 212.83 s in parallel. In cv0.json and cv1.json axes are [plant, shuffled], [estimated, supplied], [adjacency, count]. Only the first cell of each of the first two axes refers to Eyes. The other Eye method slot is unused. Code in audit_cv.py independently compared explicit pair-weight matrices to all 882 observed method/fold scores, maximum absolute difference 2.85 × 10⁻¹⁴. All 27 independently regenerated chains (first chain of each fold on the first synthetic pair and Eyes) gave identical saved memberships. The C++ check also recomputes energy for each retained draw on unshuffled inputs and matched negatives. Audit elapsed 4.59 s.

| 24 cases each | Adjacency calls | Count calls | Joint calls | Median adjacency | Median count contrast |
|---|---:|---:|---:|---:|---:|
| Estimated / plants |24|23|23|.23363|.02913|
| Estimated / shuffled |0|0|0|−.00976|−.00100|
| Supplied / plants |24|13|13|.37790|.04695|
| Supplied / shuffled |1|0|0|−.01154|.02597|

The supplied partition has a larger median count effect on positives but retains part of it on matched shuffles too. N preserves full suffix counts. When groups are supplied, those counts still reflect the original block visits. Retraining on shuffles breaks the connection. Those two tests therefore use different null distributions. A hit on both endpoints need not reflect two independent mechanisms.

Eye adjacency .001754 (N p=.237, fixed-atlas p=.231) and count contrast −.000440 (.529, .564) miss even with the calibrated estimator. N central 95% ranges are [−.03349,.02182] and [−.00594,.00774]. The median adjacency under N is slightly negative, consistent with centering on permutations allowing doubles while the draws forbid them. Each panel was held out once, so this is internal cross-validation of the same nine panels.

### Follow-up 3 results

Follow-up 3 used 24,570 complete fixed-count packets. There were 429 within-mask edges before omissions. A recurrence state stores four remaining multiplicities and the previous section. For each nonempty section the contribution is the suffix weight after removing one, multiplied by r if consecutive and staying within the section. A uniformly shuffled bank for each section makes the number of rank words per block word constant. A failed seam or internal check restarts the whole panel including its block draw. No retries hit the cap (maximum 274 attempts). The recurrence's path probabilities agree to 1.12 × 10⁻¹⁶ with enumeration on 36,504 combinations of tiny words, gaps and tilts. Direct replays on the reference and lowest .65 draw agree to 1.07 × 10⁻¹⁴. See tiny.json, tilt0.json through tilt5.json and details.json.

| Nominal setting | Median realized within fraction | Median adjacency excess | Detected / 4,095 | At or below Eye / 4,095 | Lower Holm p | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| r=1 |.2401|−.00907|85|3167|reference|125.75|
| .45 |.4382|.00807|896|1444|.35278|132.54|
| .55 |.5315|.06134|3838|16|.00830|131.47|
| .65 |.6270|.21134|4095|0|.00122|122.86|
| .75 |.7249|.39274|4095|0|.00122|128.54|
| .85 |.8205|.53208|4095|0|.00122|127.98|

At r=1, 2.08% upper calls and median −.00907 agree closely with cv-fixed-N (median −.00938). The Eye excess .001754 is unusually low under the four stronger random-partition models. At .55 it is inside the simulated range, below all but 16 draws. At .65 and above it is below the minima. The .45 model is poorly detected. These are five discrete tilts on fixed multisets, with the nominal parameter distinct from the realized fraction.

### Follow-up 4 results

These are paired comparisons on the **original** cases, using N alone and .025 per endpoint. Columns for individual effects and both effects ignore size to isolate its impact. The last column also requires size ≥5 throughout. All entries count plants out of 24.

| Method / held panels | Valid sizes | Adjacency | Count | Both | Both with size |
|---|---:|---:|---:|---:|---:|
| Linkage / last 3 |12|10|0|0|0|
| Swap samples / last 3 |24|24|16|16|16|
| Linkage / each of 9 |1|23|2|2|0|
| Swap samples / each of 9 |24|24|24|24|24|

No matched negative gave both effects in any cell. On negatives the respective numbers of single-endpoint calls were (0,1), (0,1), (0,0), (2,0). With M and Holm restored the swap estimator on the last three panels gives 14/24 positives and 0/24 negatives, still short of 18. Both changing the grouping method and scoring more panels helped on these cases. Linkage fragments badly across folds. See split0.json and split1.json (610.13 and 585.45 s in parallel). Replayed swap score components on the last three agree within 5.33 × 10⁻¹⁵, including separate checks of the first and last M permutations.

On Eyes, the last-three swap estimate was −.012719 and −.000112 (M p=.551,.4755 and N p=.563,.437). Nine-fold linkage gave .003510 and −.003377 (p=.305,.461) with a singleton. Nine-fold swap estimates on these N draws give p=.234,.526 for the same scores as Follow-up 2. None are positive on both endpoints.

### Follow-up 5 results

The stricter relabelling null R gives Eye p=.224 for adjacency and .520 for counts. Within each panel every retained equality pattern and full histogram survived relabelling. The same estimator separates shared blocks from blocks unique to each panel, but it does not identify their number.

| Generating sections | Adjacency / 24 | Counts / 24 | Both / 24 | Median adjacency | Median count contrast |
|---|---:|---:|---:|---:|---:|
| Four shared |24|24|24|.21405|.02748|
| Four remade per panel |0|0|0|−.01295|.00005|
| Two shared |23|12|11|.05090|.00802|
| Eight shared |24|23|23|.25277|.02821|

Even the joint rule responds to eight sections. The two-section control passes the adjacency threshold only. Maximum replay discrepancy across all 97 observed packets was 3.91 × 10⁻¹⁴. See shape0.json and shape1.json (801.32 and 785.34 s in parallel).

### Follow-up 6 results

Renaming ranks by first training use gave −.004888 on Eyes. This differs slightly from .001754 because finite swap schedules act on the renamed slots. All 100 relabelled copies had exactly the same canonical arrays, retained assignments and scores as the canonical original. Independent pair sums agreed within 7.11 × 10⁻¹⁵. Under a fixed membership, permuting rank names carries the uniform start and every transition to those of the corresponding renamed membership. Together with the canonical arrays this removes the choice of rank names from the statistic's sampling law.

| Sections at .65 | Median excess | Minimum excess | Upper calls / 8,191 | At or below Eye | Lower Holm p | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Uniform no-double reference |−.00949|−.05472|226|5197|reference|124.88|
| 21/21/21/20 |.22813|.06359|8191|0|.000366|117.18|
| 10/15/25/33 |.19799|.08729|8191|0|.000366|122.80|
| 5/5/5/68 |.21681|.09928|8191|0|.000366|166.66|

The separate 4,095-packet calibration took 62.38 s. The independent reference gave 2.76% calls. Mean realized within fractions were .65027, .64985 and .64977. Each lower tail is 1/8192 before Holm. Under the fixed positional masks the Eyes transfer substantially less than these three .65 laws predict. This is Monte Carlo evidence, with no deduction of logical impossibility. See invariant.json. The reference profile's zeros denote the absence of blocks.

### Follow-up 7 results

| Packets | Successor / 24 | Counts / 24 | Both / 24 | Median successor excess |
|---|---:|---:|---:|---:|
| Directed cycle |24|0|0|.23221|
| Matched permutation |1|0|0|.00459|
| Original same-group law, fresh CV cohort |1|0|0|.00478|

The directed adjacency estimator distinguishes these two transition patterns. Count similarity fails calibration for the cyclic law. Eyes gave .001125 successor excess and −.002155 count contrast, N p=.566,.771 and R p=.529,.747. There is no successor lead. The joint test on this variant remains underpowered. Maximum observed fold replay discrepancy was 1.07 × 10⁻¹⁴. See cycle0.json and cycle1.json (416.93 and 414.56 s in parallel).

Final verification (6.92 s, verify.json) generated the lowest-score packet of each Follow-up 6 law again using a scalar Python MT19937-64 and explicit lists of eligible ranks. All four minima and all tail counts matched. An independent directed-edge implementation replayed the first chain in all nine folds on Eyes and one cycle plant (18/18). The receipt also records byte sizes and SHA-256 for the 87 generated arrays. The directory was visible to Git, so the reproducible bulk files, binaries and execution logs were removed after verification. The invariant arrays include elapsed times, which change on regeneration. The 23 compact JSON receipts total 147,029 bytes, largest 30,731 bytes.

## Limits

The original test fails its required synthetic calibration. The follow-ups are separate experiments motivated by that failure. Corrections apply within their stated menus. They reuse published data and do not provide independent discoveries. The stronger negatives concern fixed positions and particular transition laws. The atlas itself was selected from these panels. Simulating the full selection of those spans could change the distributions. A historical mark can organize a dictionary without causing any local transition preference. Neither the original test nor the follow-ups exclude that use, weak associations, arbitrary section sizes or nonuniform entry choice. No cipher key, plaintext, recovery gate or authorization resulted.

## Next

The split, estimator, count conditioning, section sizes, stability across panels and a directed counterpart have all been checked. More permutations would leave the primary power failure unresolved. A new test would need a reason to expect a particular transition law from the use of marks. Without that constraint, even the calibrated version responds strongly to eight sections.

WORK_SUMMARY id=W479 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=55
