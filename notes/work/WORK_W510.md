# W510 — Distinguish length-scaled homophones from a fixed inventory (Codex worker, GPT-6, 2026-12-12T06:28:50Z–2026-12-12T07:26:52Z UTC)

## Result
The requested classifier called 13 of 256 English and 74 of 256 Finnish even-allocation packets scaled. The limit was 12. It failed calibration in both languages, so I did not compare the Eyes.
A follow-up using all nine count pairs detected 84% of English and 91% of Finnish scaled packets against six rivals on held-out runos.
A stronger control using frequencies across the nine panels produced 271 false calls in 1,024 English packets.
Counts distinguish a constant budget in these simulations. They do not establish which text supplied the frequencies or whether the Eyes use homophones.

## Test as fixed before running

Fixed before simulations or E input. I2289-6 and F2289-31/33 in GATHER_2289 describe local 1–5 sign allocations and independent keys. The divisor three and the repairs are queue specifications. The corresponding IDEAS entry is marked unrun. Targeted IDEAS and research-map searches found partition and capacity arguments and singleton handling (e.g. 1131-SINGLETON_CLOCK), no matching joint forecast. W472 studied short returns. W510 tests counts only. Known all-nine lengths, forks, pooled alphabet, leading 66 and no doubles are design inputs.

* Per language use NFC uppercase alphabetic K, excluding headings, English epilogue and end matter. Order letters by descending counts in I–XVI, Unicode ties. Like W482/plant.py, choose one runo for a packet (uniform XVII–L), independent uniform full-length window starts with replacement, overwrite each shared prefix from the first deepest earlier relative in W424 registration, retry start until all pair depths exact (10,000 attempts per panel then UNKNOWN). Full body lengths include 66. No raw marker.
* Independent Python Random streams seeded with big-endian SHA256 of W510|LANG-arm|proposal (zero-based). Scaled pools min(5,ceil(f/3)), trim largest first to 83, alphabetical ties. Fixed means even split of that same pre-repair total among present letters with extras in training order. In both, promote singletons with actual adjacent repeats in alphabetical order using spare signs then largest donor above its required minimum (2 for repeats else 1), alphabetical ties. Record failures. Uniform arm draws directly from 83. Draw uniformly excluding predecessor, apply independent uniform panel permutations conditioned on first output 66. Accept only full pooled coverage. First 512 accepted per arm within 10,000 proposals or UNKNOWN.
* For each language separately fit first 256 packets per arm, using four features (panel means of distinct signs and exactly-once signs and the corresponding least-squares slopes with intercept on length). Standardize with SD across 768 training rows, drop constants. Classify remaining 256 per arm by nearest centroid in standardized Euclidean distance, ties scaled, fixed, uniform. Require at least 205 correct per arm and at most 12 false scaled per rival in both languages before E comparison. Otherwise report overlap. Replay allocations and occupancy independently.
* If qualified, reconcile E physical triangles, JSON and CSV, drop external cell, retain body head. Require scaled distance strictly below own validation 95th percentile (nearest rank) and both rivals rejected by inclusive upper distance tails (1+#≥)/(1+256), Holm .05 over four rival tests. Require both languages for support. Report each separately. Failure gives no support, with overlap distinguished from a poor absolute fit. No fitted key, plaintext claim or ciphertext fork inference.

### Follow-up 1 — Independent reproduction and leverage of the slopes

Fixed after both primary failures, before replay. Rebuild all six runs from seeds with separate K parsing, tree construction, allocation, drawing, permutation, histogram, slope and classification code. Require identical whole proposal digests, accepted counts and labels. Exercise cap and transfer branches on designed panels. Split primary validation errors into cases where the means alone or the slopes alone would misclassify. Also assess nearest centroids on slopes alone, means alone, and all four weighted by pooled *within*-arm training SD. Same numerical thresholds as primary as diagnostics only. None of the follow-ups reopen E.

### Follow-up 2 — Fixed codebook and training-frequency rivals on fresh starts

Freeze the three original centroids, full pooled SD, means-only pooled SD and within-arm pooled SD. New SHA arms LANG-strata-ARM, case = proposal counter across runos, require 32 accepted packets from each runo XVII–L in order (1,088 per arm, cap 10,000 proposals per arm). Reuse W482-style windows, repeats, permutation and full coverage. This balances runos and uses fresh seeds, not new books. Test scaled, fixed and uniform plus three harder controls.

* Static allocates max(1,min(5,ceil(114 p/3))) per alphabet letter at training proportion p, regardless of presence. This fixes pools across panels except repeat repairs. Expected substitutes actual length n for 114. Both allow absent letters and a default of one for unseen letters.
* Ranked takes the scaled pre-repair pool sizes and assigns them in descending training frequency order over present letters. This knows the local size histogram but loses its assignment.
* For each fixed classifier require ≥80% accuracy per original arm and ≤5% scaled calls per rival, including each new control for broader specificity. Report proximity and the fraction also inside the scaled 95% validation radius (primary validation distances recomputed in that metric). No new tuning. Replay sizes by separate integer formulas, occupancy by sorted runs and decisions by a linear score expansion. Report by runo to expose source dependence.

### Follow-up 3 — Integrate over sign choices and coverage

The false calls on frequency-based controls raise the question whether slope noise comes from the source or the sign draws. Freeze 512 fresh common source packets per language (LANG-moments, cases 0–511). For scaled, fixed, static, expected and ranked, propagate occupancy moments over legal draws. Include a constant-total local rival ("quota") to isolate the effect of *total* size. Set budget to nearest integer mean repaired scaled allocation over disjoint 114-letter windows in I–XVI. Start each letter at 1 or 2 as required by doubles. Add to the largest deficit f/3 minus current size up to 5, alphabetical ties. Flag any infeasibility. No E.

Derive the per-letter joint histogram of occupied and singleton counts by tracking whether the previous sign was a singleton. Convolve across letters. Condition on 83 pooled signs by inclusion-exclusion over missing nonhead names and integrate the first two moments of the four features. Report conditional means, total SD, share of variance attributable to draws at fixed source, comparison with unconditioned forecasts and direct simulation. Check the recurrence by tiny exhaustive colourings, the conditioning by a forward union-size recursion and direct sign draws. Keep stochastic uncertainty about the source separate from arithmetic checks. Use 512 fresh accepted packets per arm/language (LANG-verify-ARM, 10,000 proposals) for checks. Test whether better weighting alone can separate these controls: equal-prior linear discriminant with the average of all six model covariances and nearest centroid in that metric. Require ≥80% scaled detection and ≤5% false scaled per alternative, separately also assess binary comparisons using each pair's mean covariance at equal priors. Call no mismatch statistically significant. These are synthetic diagnostics only.

### Follow-up 4 — Can the nine complete count pairs distinguish the rules?

A four-number summary discards the shape and scatter of the nine pairs. Freeze one richer count-only test. Use three disjoint runo ranges XVII–XXXII for training, XXXIII–XL for threshold calibration, XLI–L for validation. Never change the frequency order or quotas from I–XVI. Train on 4,096 common random opening trees per language (LANG-profile-train). Integrate each panel's whole joint (D,S) distribution over legal signs exactly at each training window, average over windows separately by panel and arm. Compare the six Follow-up 3 arms and uniform. For uniform, use the same recurrence with one 83-sign pool and one full-length run. Replay exact integer reductions and independent checks of joint tables. Skip infeasible quotas as whole source packets. Include a small full-support probability floor by adding 10⁻⁹ per possible cell 1≤D≤83, 0≤S≤D before common normalization.

Use the sum of nine marginal log probabilities for scaled minus the maximum such sum among rivals. This is a composite score because panels share source text. The common coverage probability conditional on D cancels in a likelihood ratio, and the arm-dependent overall acceptance constants are estimated by averaging conditional coverage over the training trees (subtract log acceptance from each log score). Calibrate on 1,024 new full-coverage packets per arm, validate on 1,024 more (LANG-profile-ARM, continuous proposal numbers across both phases, max 5,904 proposals after training). Require strict excess over the largest rival calibration 97.5th percentile (nearest rank) then ≥80% scaled detection and ≤5% false scaled calls per rival on validation. Also report binary scores with the same per-rival calibration, plus direct comparison of trained four-feature discriminants from Follow-up 3 on these final runos. No target access, no rule replacement. These are operating characteristics on the named controls.

### Follow-up 5 — Independent probability law and source stress

Fixed after EN validation and before FI validation. Check the histogram mechanism without tracking the last sign. For each letter, delete sites assigned uniquely to designated singleton signs. Count proper colourings of the remaining disjoint paths. Invert the empty and singleton binomial transforms. Require agreement with the recurrent law at every encountered component, including uniform, on 128 common training packets per language across six assignments. Compare complete panel convolutions via packed integer products. Separately regenerate calibration and validation controls from seeds, require all accepted wire digests and binary and joint decisions in aggregate to match. Use an alternate score evaluation and replay the primary fork and draw choices explicitly.

Stress the unchanged full-profile threshold on two alternatives using XLI–L, 1,024 accepted per language per arm (10,000 proposals each, LANG-stress-ARM). Packet uses local packet-wide proportions instead of training p for expected, so each panel contributes to the common proportions. Matched takes the scaled pre-repair pool sizes but assigns them in order of decreasing packet-wide letter frequency, alphabetical ties. Both preserve the same tree, no doubles and coverage. Test whether false scaled calls stay ≤5% for both. Also use a positive control on natural independent contiguous windows, one random XLI–L runo per panel without overwriting the prefix, otherwise unchanged scaled allocation. Require ≥80% positive detection. This measures sensitivity to the artificial tree, without changing any fitted score.

### Follow-up 6 — Hide the source language

The full-profile scores assume the simulator supplies the language. Freeze a single language-unsupplied score before stress results: take the maximum scaled log score across languages minus the maximum log score across all language/rival pairs using unchanged trained tables. Threshold at the largest 97.5th percentile over both languages and all eight negative types, including packet and matched without adding fitted tables. Use fresh seeds LANG-blindlang-ARM with proposal numbers continuous across the same calibration and validation runo blocks as Follow-up 4, 1,024 accepted per block and a combined 10,000 proposal cap per language and arm. Require ≥80% detection separately per language and ≤5% calls per language and negative type. Replay using direct products. Keep the two models separate in the earlier results. The natural-window sensitivity is independent of this question and stays in Follow-up 5.

### Follow-up 7 — Is the loss just a threshold choice?

The packet-wide control set the highest threshold in Follow-up 6. Freeze a retrospective diagnostic on exactly its validation draws. Compare supplied versus hidden language crossed with protecting the original six versus all eight negative types. In each cell bound achievable detection on these packets by using the smallest strict threshold with at most 51 false calls per protected type and language (maximum 52nd largest negative). Allow a separate threshold per supplied language and a common one for hidden language. Independently invert the condition at the 820th highest positive score. If even the optimistic threshold misses, no scalar threshold on that score meets both targets on this finite sample. An attainable pair earns no validation credit.

## What was run

Run from the root with Python 3.9.6, standard library only. The interpreter on PATH is python3. The public inputs are `results/work/W424/registration.json` (lengths and 36 pair depths), `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`. All scripts are under `scripts/work/W510/`, outputs under `results/work/W510/`. Runtimes below use perf_counter and include concurrent load.

1. `python3 -B scripts/work/W510/screen.py` (20.84 s). See calibration.json for training frequencies, K digests, lengths, packet digests, allocation totals and fitted distances. EN.json and FI.json preserve the 512 × 9 count pairs in each arm, scaled / fixed / uniform in order.
2. `python3 -B scripts/work/W510/replay.py` (22.50 s, repeated in 22.86 s after factoring out the planner for reuse) writes replay.json. Rebuilds the primary draws with a line-oriented verse parser, literal common-prefix tests, explicit candidate lists, Fisher–Yates naming and a dense frequency array. Computes slopes via all pair differences.
3. `python3 -B scripts/work/W510/strata.py` (98.08 s) writes strata.json. Each runo's five entries count the three predicted classes, scaled-radius membership and their scaled intersection.

The remaining commands and runtimes appear with their results below. Run the scripts in numerical follow-up order, with training before validation and validation before the stress tests. `confirm.py` imports the replay helpers. Follow-ups load the compact receipts of earlier runs. No external libraries or installers are needed.

## Results

### Primary — both languages fail before E

Each row gives accepted train and validation packets combined (512) out of the indicated proposals, then predictions on the last 256. Columns D, S, bD and bS are training centroids. Slopes are counts per added letter.

| Language, arm | Proposals | D | S | bD | bS | Called scaled | Fixed | Uniform |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| EN scaled |559|43.596|9.103|.2881|.0234|249|7|0|
| EN fixed |677|39.241|10.789|.2818|.0314|13|243|0|
| EN uniform |512|62.342|29.112|.2506|−.1003|2|0|254|
| FI scaled |607|41.823|7.613|.2693|.0204|195|61|0|
| FI fixed |715|38.260|9.445|.2449|.0370|74|182|0|
| FI uniform |512|62.322|29.078|.2464|−.1148|2|0|254|

EN fixed had 5.078% false scaled calls and FI fixed 28.906%. FI also fell below 80% for both allocation arms. There was no E input, comparison, percentile decision or rival p-value. No texts were produced. This is a failure of calibration, independent of the Eye counts.

Across all proposals scaled needed 983 EN and 1,123 FI spare signs. Fixed needed 30 EN and zero FI. No transfers. Trimming cannot bind on these K alphabets: even before the five-sign cap the sum of ceilings is at most (length + 2 × alphabet size)/3. A designed oversized bank exercised trimming and donor transfer in replay.

### Follow-up 1 — where the errors entered

The six stream digests covering 3,582 proposals matched, including rejected draws. All 27,648 retained panel pairs and 1,536 decisions agreed. Pooled training SDs for D and S were 10.06 and 9.13 EN, 10.64 and 9.78 FI. Within-arm values were 0.80 and 1.07 EN, 0.78 and 1.04 FI. Pooling raw rows lets the distant uniform control reduce the weight on the two means. In contrast, the two slope SDs scarcely change. Both local and even allocations grow their budgets from the same frequency counts. Their mean D slopes differ by only .0063 EN and .0243 FI.

| Variant | EN correct by arm | FI correct by arm | False scaled from fixed EN / FI |
|---|---|---|---|
| Slopes alone |102,116,169|142,127,170|89 / 90|
| Means alone |256,256,256|255,256,256|0 / 0|
| Within-arm SD |256,256,256|255,255,256|0 / 1|

No original error was fixed by slopes alone. Means alone corrected every original error except one FI scaled packet. The within-arm convention also corrected all except one, introducing one new FI error. These are post-failure diagnostics.

### Follow-up 2 — generalization across runos and rival designs

Each cell gives scaled calls / calls also inside the scaled radius out of 1,088 packets per row. The range is the original scaled calls among 32 per runo.

| Language, arm | Primary | Range | Means only | Within-arm |
|---|---:|---:|---:|---:|
| EN scaled |1050 / 980|28–32|1088 / 1062|1088 / 1036|
| EN fixed |68 / 55|0–5|0 / 0|0 / 0|
| EN uniform |2 / 0|0–1|0 / 0|0 / 0|
| EN static |18 / 3|0–3|957 / 757|934 / 27|
| EN expected |830 / 730|12–30|1065 / 779|1073 / 769|
| EN ranked |710 / 649|15–27|1016 / 819|1021 / 672|
| FI scaled |775 / 740|19–29|1088 / 1007|1088 / 1052|
| FI fixed |340 / 316|5–19|0 / 0|2 / 1|
| FI uniform |3 / 0|0–1|0 / 0|0 / 0|
| FI static |17 / 16|0–2|1069 / 16|1087 / 28|
| FI expected |1039 / 639|26–32|955 / 130|1073 / 292|
| FI ranked |613 / 564|13–23|515 / 232|658 / 464|

The primary again fails even against the even allocation. Both reweightings pass the original trio on new starts. Neither separates the wider menu. Expected uses length and book frequencies alone, yet here its average distinct counts were 42.95 EN and 41.95 FI versus 43.68 and 41.87 scaled. The static codebook has much shallower D slopes (.082 EN and .099 FI). Dropping slopes loses that distinction.

### Follow-up 3 — source variation versus sign choices

`python3 -B scripts/work/W510/moments.py` (313.28 s, moments.json) uses law.py. For each distinct letter with k signs and runs of lengths r₁,…,rₘ, all kᵐ(k−1)^(Σr−m) legal sequences are equally likely. The recurrence tracks occupied d, singleton s and whether the last sign is a singleton. New signs have k−d choices. Reusing one of s removes a singleton, reusing one of d−s leaves s alone. Inside a run subtract one from the last sign's category. Between runs that sign is available again. Convolution over letters is valid because pools are disjoint.

Random naming makes the other d−1 occupied signs a uniform subset of 82 given d and s. A specified set of j nonheads is absent with probability C(83−d,j)/C(82,j). Weight each panel histogram by this factor, multiply across panels for each j and sum with alternating weights (−1)^j C(82,j). Carry the first two moments through that sum and divide by acceptance probability. Weight each source's conditional moments by its own acceptance probability before averaging. Draw share is the weighted mean of within-source variances divided by total variance, including variance of conditional means across sources.

All 252 small single-letter cases matched enumeration. Exhaustive three-name permutations on nine small panels gave joint coverage 2047/2048 and matched the conditional moments (the test uses the same fixed design weights as full panels). Forward union-size propagation by hypergeometric intersections checked 36 full packets, max absolute error below 5 × 10⁻¹² across acceptance, means and covariance. Independent Cholesky and elimination decisions agreed.

| Language, arm | Accepted probability / draw rate | D ± SD | S ± SD | bD ± SD | bS ± SD | Draw share % in column order |
|---|---|---|---|---|---|---|
| EN scaled |.897 / .914|43.61 ± .64|9.09 ± .84|.283 ± .053|.015 ± .074|33,56,37,56|
| EN fixed |.749 / .773|39.20 ± .68|10.80 ± .84|.283 ± .055|.029 ± .073|41,81,48,81|
| EN static |.853 / .852|42.09 ± .69|10.00 ± .86|.081 ± .054|−.113 ± .075|36,61,43,60|
| EN expected |.881 / .889|42.95 ± .71|10.55 ± .87|.280 ± .058|.029 ± .081|37,63,49,66|
| EN ranked |.865 / .863|42.39 ± .70|10.18 ± .88|.276 ± .057|.022 ± .077|36,59,41,60|
| EN quota 45 |.890 / .903|43.46 ± .39|9.35 ± .74|.044 ± .034|−.151 ± .064|95,72,96,72|
| FI scaled |.849 / .856|41.85 ± .66|7.75 ± .81|.266 ± .056|.014 ± .069|30,61,32,63|
| FI fixed |.703 / .715|38.27 ± .73|9.43 ± .79|.247 ± .061|.038 ± .069|34,83,38,86|
| FI static |.878 / .858|42.97 ± .80|11.13 ± .92|.100 ± .062|−.109 ± .078|37,73,45,75|
| FI expected |.854 / .835|41.92 ± .77|10.33 ± .89|.352 ± .062|.073 ± .076|36,71,42,76|
| FI ranked |.798 / .783|40.39 ± .76|9.10 ± .85|.266 ± .063|.016 ± .072|31,66,34,70|
| FI quota 43 |.836 / .826|41.55 ± .38|7.88 ± .71|.042 ± .033|−.139 ± .061|95,77,95,78|

All quotas feasible in these samples. Conditioning shifted D by at most .039, S by .019 and either slope by under .0007. The conditional expectations integrate draws given sampled sources. Direct draws on separate windows had largest mean-D discrepancy .132 (FI expected, 42.050 versus 41.918). These are two finite source samples. On scaled panels source differences account for about two-thirds of D slope variance. A constant total makes that slope shallow even when it matches the scaled means closely.

| Rival | EN scaled correct / false scaled, binary | FI same | EN / FI false scaled, six-way |
|---|---:|---:|---:|
| Fixed |512 / 0|512 / 0|0 / 0|
| Static |509 / 4|509 / 1|1 / 0|
| Expected |475 / 34|502 / 25|35 / 20|
| Ranked |490 / 27|501 / 24|17 / 18|
| Quota |505 / 0|506 / 0|0 / 0|

Denominator 512 per arm. Six-way detection 467 EN and 489 FI. FI passes the synthetic thresholds on this sample. EN still confuses expected with scaled, and the binary ranked comparison narrowly exceeds 5%. Slopes distinguish a genuinely fixed budget, while frequency assignment at the same growing budget is harder.


### Follow-up 4 — all nine count pairs

Run `python3 -B scripts/work/W510/train.py EN` then `python3 -B scripts/work/W510/validate.py EN`, likewise FI. Training took 1,656.49 / 1,896.66 s and validation including calibration took 113.70 / 115.03 s EN / FI. Receipts are LANG-fit.json, LANG-ARM.json and LANG-validation.json. The tables store log probabilities keyed by 128 D + S. Cells with mass ≤10⁻²¹ use the smoothed floor, changing any nine-panel score difference by less than 2 × 10⁻¹¹. The closest decision gap was above .0009.

The training law in profile_law.py passed 724 enumerated two-letter bank checks. All 442,368 panel distributions (2 × 6 × 4,096 × 9) matched the integer reductions to counts and first two singleton moments at every occupied size. Uniform needs only one deterministic nine-length calculation per language, with predicted full coverage .999692. The largest calibration-plus-validation proposal count was 2,911. No cap or infeasible quota occurred. The acceptance correction uses the whole sampled source packet distribution. Products of panel marginals still ignore source dependencies, so validation matters.

| Rule | EN scaled calls | FI scaled calls | EN false scaled | FI false scaled |
|---|---:|---:|---:|---:|
| Joint |863|929|0,0,9,13,0,0|0,3,6,20,0,0|
| Binary vs fixed |1024|1024|27|19|
| Binary vs static |1022|1018|14|17|
| Binary vs expected |943|980|18|17|
| Binary vs ranked |883|941|14|20|
| Binary vs quota |1024|1023|39|23|
| Binary vs uniform |1024|1024|33|18|

Each denominator is 1,024. The joint false calls follow the six binary rows in order. Ranked set both joint log thresholds (1.676041 EN, .987527 FI). All profile tests meet their stated operating limits. The earlier six-way linear discriminant on these later runos detected 920 EN and 952 FI but made up to 74 EN and 35 FI false calls. In binary comparisons its EN expected and ranked false calls were 79 and 52. This comparison changes the score and the threshold. It cannot attribute the improvement solely to keeping all nine pairs. The four-feature discriminant also had access to the full range of source runos during fitting.

### Follow-up 5 — independent checks and packet-wide controls

`python3 -B scripts/work/W510/invert.py` (123.16 s, inversion.json) checked 631 distinct (pool size, run lengths) components. If j vertices are deleted in a run of n and c surviving components remain, the number of placements is C(j+1,c) C(n−j−1,c−1), with a separate all-deleted case. Marking singleton colours gives j! bijections for j selected sites. Colour the remaining path forest from q other colours with q choices at each path start and q−1 elsewhere. Invert first over absent colours, then over marked singleton subsets. Multiply sign-count polynomials with a carry-free integer base for singleton coefficients. All 13,833 panel histograms, including the nine uniform cases, agreed exactly.

`python3 -B scripts/work/W510/audit.py EN` and the FI equivalent (99.41 and 98.60 s, LANG-audit.json) reproduced all 28,672 accepted calibration and validation packets by wire digest. All 38,912 validation decisions counted across joint and pair tests matched using direct products and an independently sorted threshold. These runs verified the supplied-language profile screen. The thresholds still apply to simulated allocation laws, without a test of absolute fit to a target.

`python3 -B scripts/work/W510/stress.py` (53.92 s, stress.json) and `python3 -B scripts/work/W510/confirm.py stress` (40.43 s, stress-replay.json) agreed across all six strata on the counts and the 5th, 50th and 95th score percentiles.

| Control | EN calls (proposals) | FI calls (proposals) |
|---|---:|---:|
| Packet proportions |271 (1111)|64 (1195)|
| Matched, packet ranking |70 (1169)|52 (1314)|
| Natural scaled |868 (1143)|938 (1188)|

Call denominator is 1,024 accepted packets in every cell. Both packet rivals breach the limit of 51 in both languages. In particular, changing from book frequencies to frequencies of the pooled nine messages while keeping the length formula makes the EN false-call rate 26.5%. The panel itself contributes to these pooled frequencies. This finding does not require the windows to be natural copies of one another. Removing the synthetic tree and sampling separate runos did not prevent detection on the positive control.

### Follow-up 6 — one classifier for either language

`python3 -B scripts/work/W510/unknown.py` took 298.66 s (unknown.json). On 43,012 proposals, 36,864 accepted, no quota failure, the maximum negative calibration threshold came from English packet proportions (7.258796). Of 1,024 validation packets per stratum, only 331 EN and 163 FI positives crossed it. False calls were 25 EN packet, one EN matched, one FI matched and zero for the other 13 negatives. Protection held at a large sensitivity cost. This changes both the language decision and the control set.

`python3 -B scripts/work/W510/confirm.py unknown` (261.35 s, unknown-replay.json) recomputed all 16 calibration cutoffs and all 18 validation counts from new draws at the same seeds, with separate simulation and direct probability products.

### Follow-up 7 — finite threshold bounds

`python3 -B scripts/work/W510/frontier.py` (157.59 s, frontier.json) reused the 18,432 validation packets from Follow-up 6. The maximum detections column protects all rivals at ≤51 false calls each. The last column instead requires ≥820 detections for each language in the row, then minimizes the worst false count. The two columns describe different operating points.

| Language information | Protected rivals | Maximum detections | Minimum worst false count |
|---|---:|---:|---:|
| EN supplied |6|960|9|
| FI supplied |6|993|5|
| Hidden |6|933 EN, 874 FI|34|
| EN supplied |8|464|211|
| FI supplied |8|937|15|
| Hidden |8|478 EN, 280 FI|264|

Against eight rivals the EN threshold must be at least 6.0815 to protect specificity and strictly below 2.2899 to protect sensitivity. With language hidden the corresponding bounds are 5.9697 and 1.5147. No such threshold exists in either case. Knowing the language removes the conflict for FI on this sample. The original six rivals permit an interval even without the language. This attributes the finite conflict to adding the packet controls under the unchanged score. The result leaves other scores open.

`python3 -B scripts/work/W510/bounds.py` (132.06 s, bounds.json) independently rebuilt the 18,432 validation packets, ranked direct probability ratios and swept every distinct decision boundary, grouping ties. All six sets of detection and false-call bounds agreed.

## Limits

The primary calibration failed. E was therefore left unopened, including the physical and CSV check conditional on a pass. The W424 registration provided published geometry only. No target count, new Eye finding, plaintext, re-encryption, key fit or recovery gate is claimed. A later synthetic success does not replace the primary rule.

The primary “fixed” arm shares the scaled total before repairs and changes with length. The static and quota controls test different meanings of a fixed inventory. Independent panel naming enforces the leading 66 but loses the shared ciphertext opening tree. Results address only counts under these allocation, repair and source laws. The divisor is a model choice. No assertion about an unpublished generator follows. The simulated packets share two books, with replacement and occasional overlapping windows. Runos held out within a particular comparison are not new external corpora. Reported rates describe the stated menus and samples. No significance claim is made from the exploratory follow-ups.

The final replay exhausted the scalar threshold choices for the last comparison. Further improvement would require a different model of the competing allocations or new source evidence. All 33 result files parse as JSON (2,615,067 bytes combined, largest 341,420 bytes). No commit or push.

## Next

Fit the packet-wide proportion alternative explicitly and compare it with panel-local allocation on fresh synthetic packets, retaining the packet's shared letter counts in the probability calculation. Budget about 60–90 minutes for a two-language simulation and independent calibration. Keep the Eye comparison closed.

WORK_SUMMARY id=W510 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=58
