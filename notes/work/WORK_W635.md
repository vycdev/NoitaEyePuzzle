# W635 — Distinguish aliases from unrelated letters with similar neighbors (Codex worker, GPT-6, 2026-12-13 22:17:02–23:26:39 UTC)

## Result

On synthetic English and Finnish verse, true aliases shared more neighbors on new text than matched unlike pairs in all four primary cells.
A Finnish one-to-one control also passed after correction (Holm p=.0192), so the primary identification test is UNCLEAR.
A larger repeat passed, but matching before seeing labels weakened the Finnish cycle result. Against the closest other letter, Finnish choices were near chance.
With eight held packets the top-pair cutoff accepted 85–92 correct English pairs per 128 keys and only 3–6 Finnish pairs.
This is evidence about synthetic pair ranking only. The Eyes were untouched.

## Test as fixed before running

Synthetic only. I2151-2 in notes/IDEAS.md motivates recurrence prediction. Targeted searches for alias transfer, neighbor residuals and matched false pairs in that ledger and data/research-map.json found no identical comparison. W619 follow-ups 4–5 already show unlike pairs can transfer and examine count strata and top false lists. Here every selected true pair competes with a specific unlike pair chosen by training frequency and overlap. The planted map is supplied to form the comparisons. This is neither a decoder nor a gate.

Use W589 verse.book and encode on the two K editions, seats learned on I–XVI, W619 lengths and fixed spans only (448 free sites, 429 within-span directed steps). Independently per language × cycle/iid draw 64 new uniform rank permutations for the pools, nine distinct runos per side, random contiguous n−1 letters within each, prepend 66, reject immediate repetitions as in encode. A uses XVII–XXXIII, B uses XXXIV–L. C re-encodes B under fresh pools. Independently draw one-to-one token keys per case using W619 literal and W589 unique, same split and legal starts, shared across D and E. Use A's letter map on those ranks only for pseudo-truth. SHA256(W635|arm|i) big endian, i=0..63. Arms are language-mode plus stream suffix as in script.

For each packet use W619 shared distinct predecessors plus shared distinct successors minus mean over 199 M shuffles as in transfer.py. Audit every graph by direct enumeration. For A and separately D, sort 3,403 unordered rank pairs by descending residual then ascending numeric tuple. In top-34 order for each true pair take the unused false pair from the entire universe minimizing lexicographically L1 of sorted free endpoint counts, absolute training residual gap, numeric tuple. Endpoints may recur. Carry A matches to B and C, D matches to E. Report count and residual imbalance and vowel composition (AEIOU in EN, AEIOUYÄÖ in FI, pseudo letters for D).

Each key contributes mean held true minus matched residual, zero if empty. For each of 12 cell × arm means use 9,999 independent fair whole-key sign flips, upper inclusive plus-one tail (integer scaling for ties), Holm .05 over all 12. Require positive adjusted hits for all four shared cells and none for either control in any cell, plus exact independent assignment and graph replay, for TOOL. Otherwise UNCLEAR for identification. The sign reference assumes sign symmetry under the null. No Eye packet, plaintext judgment or gate credit.

### Follow-up 1 — training balance and forced comparisons

An exact frequency match can still have a much lower training score. Before the primary summary, fix three diagnostics on those same assignments. Keep exact counts and |training gap| ≤ 0.25 shared neighbors, separately keep comparisons with training gap ≤ 0 (false scored at least as high), and separately keep only V–VV or C–CC matches (without either score filter). Report coverage, held advantage and forced choice success (higher held residual wins, half for a tie). Compare against choosing the higher training residual alone. These are descriptive subsets, no additional significance decisions. Also report whole-list forced choices. Reuse assignment replay and compare two independent counts.

### Follow-up 2 — placebo selection bias on fixed graphs

The FI cycle one-to-one control crossed the primary threshold. On the existing 256 cases, hold A–E graphs and residuals fixed. Resample an independent uniform 83-rank pseudo-map with identical letter multiplicities 9,999 times per key (arm placebo-CELL, index i, sequential permutations). Share that map across arms within replicate, repeat top-list labeling and greedy assignment including exclusions, and take the same key means with empty zero. The top list itself depends only on the fixed graph. For each of 12 cells compare observed mean with this conditional random-label reference (inclusive upper plus-one, Holm .05 over 12). Report expected means and central 95% ranges. Under E this is a randomization test of independence. Under B and C it measures departures from random labeling of A, which genuinely used the map even for C. It need not center at zero. Verify by a separate reranking implementation. No replacement of primary judgment.

### Follow-up 3 — fresh replication and a label-blind match

A true pair always enters from the top 34. Its foil can come from much farther down. That asymmetry could reward any stable neighborhood, even in a one-to-one code. Use 256 fresh keys per cell (fresh- prefix) with identical A–E generation to (i) replicate the requested rule and (ii) remove that asymmetry. On A and separately D, form all edges between two members of the top 34, restricting sorted count L1 to ≤2 and absolute score gap to ≤0.25. Order edges by L1, absolute gap, lower pair index, higher pair index. Greedily take edges with neither pair already used, without consulting the labels. Only then keep discordant edges, orient true minus other and score as before. No ban on shared endpoints. This permits small count differences to gain much closer training balance.

Use the same 9,999 sign procedure with Holm over all 24 new tests, require all four positives and no controls per method to count as a clean replication for that method. Report coverage, forced-choice performance, balance, and same vowel/consonant class breakdowns descriptively. Independently replay packets, preference order, assignments and totals. No change to W635's primary verdict.

### Follow-up 4 — a shared sign and the closest other letter

Fix before examining fresh estimates. On the follow-up 3 cases, build harder comparisons using only I–XVI to name each letter's closest other letter of the same vowel class. For each c form the vector of predecessor and successor counts by neighboring letter, divided by c's pool size. Minimize the sum of squared differences of square roots of these rates, alphabetical tie. This measures context shape and exposure per rank jointly. Include both directions separately, skipping runo joins. Keep zero counts.

Compare (a,b) against (a,d) where a,b encode c and d encodes that closest other letter. Require at least one pair in the training top 34, endpoint count difference ≤2 and absolute training score difference ≤0.5. Either side can qualify the comparison. Greedily avoid reusing rank pairs, sorting by count gap, score gap then sorted pair indices. Repeat on the one-to-one control using pseudo-labels. Report retained keys, letters, signed gaps, held forced choices and mean differences with the same empty-key convention. Use 12 sign tests, Holm .05 as a separate exploratory family. Require all four shared positives and no controls for consistent discrimination in this harder setting. Independently rebuild neighbor choices and assignments. This comparison uses supplied information unavailable to a solver.

### Follow-up 5 — more independent verse for the same difficult comparisons

The closest-letter FI results are near chance. Test whether more verse resolves those exact candidates, with no new training selections. Keep the 256 follow-up 3 keys and assignments per cell. For each B, C and E add seven held packets under the same respective keys. Each packet samples nine distinct runos from XXXIV–L. For each panel take a random order of remaining runos, first with at least one valid contiguous window disjoint from all earlier held windows in its own series, then a uniform legal start. No reused text positions across eight packets within B (C has the same sources) or within E. The two series use separate coordinate systems. Abort that cell as incomplete if no eligible runo remains. Same lengths, encoder, M and residual. Use dose-CELL-j arms for extra packets j=1..7 and the same key index. Check disjointness and replay all graph totals.

At eight packets, average each pair's eight held residuals before applying the key mean and 9,999-flip procedure. Holm over 24 contrasts covering label-blind and closest-letter matching × four cells × B/C/E. Same all-positive/no-control criterion per matcher as follow-up 3. Report forced choice and key means at 1, 2, 4 and 8 packets, intermediate results descriptive only. Report which underlying closest-letter comparisons have ≥20 instances, with held choices at 1 and 8. This is a sensitivity test on the existing selections. It cannot replace a fresh primary pass.

### Follow-up 6 — identification without a guaranteed true member

Before computing the longer-test summaries, fix a practical stress test. Score all 34 candidates from A by their mean held B residual at one and eight packets, and similarly for A→C and D→E. Take the largest score, ties by numeric pair. Per cell and dose use keys 0–127 to calibrate an abstention threshold. For each calibration key take the maximum of all A false-pair B scores within the shortlist and all C and E shortlist scores. Use the 123rd smallest of these 128 maxima (ceil(.95 × 129)). Require strict exceedance. C counts every call against the common-map hypothesis even if an accidental alias exists. E has no aliases.

For keys 128–255 report unthresholded top-one correctness, comparison with choosing the A leader, correct calls, wrong calls, abstentions, C/E calls, and all candidates' precision in aggregate. At a given dose require ≥64/128 correct calls and ≤6/128 wrong and ≤6/128 for each negative per cell for useful identification across all four. This is a fixed descriptive utility benchmark on reused keys, without p-values or a new primary decision. Replay held encodings from coordinates and recompute scores for the expanded lists, cross-check all previously stored entries, and independently verify threshold decisions.

### Follow-up 7 — accidental aliases after rekeying

The eight-packet EN iid closest-letter C control crossed its adjusted threshold. As a diagnostic on all four C cells for that matcher, split contributions according to whether the original true side only, foil only, both or neither is an alias under C. Retain the original key denominators to decompose the mean exactly. In the neither stratum, separately report how many times the original true side versus foil has higher C residual and give its contribution. Check key generation by reversed slicing and totals by fractions. No retest, exclusions or revised grade.

## What was run

Run from the root with sh scripts/work/W635/build.sh, then python3 -B scripts/work/W635/NAME with the arguments below. Only system python3 (3.9 standard library) and clang++ needed. The shell lacked python and system NumPy. common.py loads W589 verse and unique, W619 transfer, literal and replay with local builds, W635 seed prefix and SPANS in place of atlas access. Neither Eye file was used. Case streams use CELL-key, -new, -tokens, -A, -B, -D, -E, -emitA/B/C and -MA/B/C/D/E. Sign bits use flip-CELL-ARM and index 0. Fresh runs add fresh- to generation tags and fresh-METHOD- to the test names. M uses seed_seq on eight big-endian digest words and mt19937_64, uniform Fisher–Yates per panel with rejection at any double including fixed joins. CPU-heavy jobs ran at most two at a time. Timings are elapsed seconds, overlapping across jobs.

- main.py EN FI generated 256 keys × five packets, 254,720 M draws, 28.86/31.01/29.96/31.84 s by EN cycle, EN iid, FI cycle, FI iid after book setup. Each graph was also recounted by direct neighbor combinations in W619 pairs.cpp with audit on.
- stats635.py computed integer sign tests with rational denominator scaling, independently verified using subset tables, then checked Holm by direct counts. An assertion caught the verifier initially reversing the sign-bit convention. Corrected its lookup to sum the zero bits and reused the same streams and unchanged data. Completed in 3.46 s. balance.py counted forced choices two ways.
- check.py EN FI regenerated all 1,280 packets, re-encoded with rotating queues or explicit allowed lists, shuffled position indices via W619 replay.cpp and independently intersected Python neighbor sets for all 256,000 graphs. Every residual, assignment and stored score agreed for 2,590 matches. A count-bucket search verified the greedy choices. Times were 273.28/272.30/265.22/264.48 s.
- tokens.py independently rebuilt the 83-token dictionaries by string replacement and compared all legal starts by splitting at repeated-token edges. All 483,124 EN and 372,568 FI starts across the nine lengths agreed in 18.96/16.82 s. W589 learns merges on I–XVI, uses the entire verse alphabet and retains only windows without adjacent equal tokens, also avoiding a repeat against head 66.
- fresh.py EN FI then fresh.py without arguments for follow-up 3. Generation took 129.71/135.34/127.88/131.52 s and summary 26.73 s. The 1,024 keys contribute 5,120 packets and 1,018,880 M shuffles. verify_fresh.py EN FI replayed all 17,423,360 residuals via position shuffles and direct membership enumeration in recount.cpp in 35.03/38.70/35.06/38.80 s. An alternative greedy search recomputed the minimum feasible edge after each removal.
- hard.py used the same fresh graphs for follow-up 4 in 11.93/11.88/12.03/12.02 s, checking profiles by inner products and enumerating triples independently from each top pair.

- dose635.py EN and dose635.py FI added 21,504 packets, 4,279,296 M shuffles. The four generation and full replay times were 522.96/587.54/538.35/601.23 s. All 8,144 held source positions per series were distinct. dose_stats.py recomputed each prefix difference both ways and took 26.17 s. Seeds use dose-CELL-j-B or -E for starts, -emitB or -emitC for emissions and -MB/-MC/-ME for shuffles.

- identify.py EN and identify.py FI rebuilt all 24,576 held packets including dose one from saved coordinates. Direct set intersections on position shuffles agreed with W619 bit counts for all expanded lists and previous entries. Pair-indexed calibration ranks verified each decision. Runtimes were 704.90/761.64/715.66/760.62 s.
- accidental.py took 1.46 s. Run manifest.py last for input and ignored bulk hashes, byte sizes and result limits. The 37 JSON files total 1,247,181 bytes, largest 241,837 bytes.

Compact receipts are under results/work/W635/. In each CELL.json rows[i], A and D contain matches in greedy order. Fields are true and false indices in lexicographic combinations(range(83),2), alias letter, foil letters, two sorted counts for each, two training residual numerators, then the held numerators in the same pair order for B and C or E. Divide by 199. Digest covers A through E concatenated as rank bytes. Full vectors for regeneration checks stay in generated/work_W635/.

## Results

### Primary decision

Each row uses 64 keys, including zeros. Pairs are matched comparisons. Δ is mean over keys in units of shared neighbors. Signs count positive/zero/negative key differences. E uses pseudo-labels on an independently selected one-to-one list. Its cycle/iid suffix identifies the source of the pseudo-map only. Both E groups use the same one-to-one mechanism.

| Cell | Arm | Pairs | Empty | Signs | Δ | p | Holm |
|---|---|---:|---:|---|---:|---:|---:|
| EN cycle | B |681|0|62/0/2|1.0389|.0001|.0012|
| EN iid | B |691|0|62/0/2|1.0242|.0001|.0012|
| FI cycle | B |354|1|42/1/21|.2357|.0018|.0162|
| FI iid | B |445|0|45/0/19|.3202|.0001|.0012|
| EN cycle | C |681|0|29/0/35|−.0354|.8185|1|
| EN iid | C |691|0|32/0/32|.0111|.3948|1|
| FI cycle | C |354|1|30/1/33|−.0187|.6310|1|
| FI iid | C |445|0|31/0/33|−.0098|.5639|1|
| EN cycle | E |71|20|22/20/22|−.0198|.5623|1|
| EN iid | E |79|18|22/19/23|.0194|.4467|1|
| FI cycle | E |134|2|41/2/21|.3959|.0024|.0192|
| FI iid | E |135|7|27/7/30|−.0887|.7405|1|

The FI cycle E result violates the no-control-hit condition. It even exceeds the corresponding B point estimate. In this control the pseudo-aliases themselves have negative pair-weighted mean held residual (−.155), but their foils score still lower (−.503). The contrast alone cannot certify aliases.

### Balance

A supplies both B and C. D supplies E. All averages here weight matches equally. Signed gaps are alias minus foil. Most counts agree exactly. Greedy frequency priority can leave substantial residual differences.

| Cell | List | Exact counts | Mean L1 | Max L1 | Mean gap | Mean absolute gap | Max absolute gap |
|---|---|---:|---:|---:|---:|---:|---:|
| EN cycle | A |679/681|.003|1|.947|1.011|7.07|
| EN iid | A |686/691|.010|2|1.311|1.355|7.77|
| FI cycle | A |352/354|.006|1|.533|.610|5.36|
| FI iid | A |441/445|.013|2|.850|.901|6.85|
| EN cycle | D |71/71|0|0|.885|1.024|4.61|
| EN iid | D |78/79|.013|1|.974|1.049|4.21|
| FI cycle | D |133/134|.007|1|1.035|1.066|4.19|
| FI iid | D |134/135|.007|1|1.044|1.095|4.29|

B by vowel class, each entry gives comparison count and pair-weighted mean held difference. V–VV means a repeated vowel against two different vowels. summary.json includes both controls, each side's mean, signed endpoint imbalances, wins and ties.

| Cell | C–CC | C–CV | C–VV | V–CC | V–CV | V–VV |
|---|---:|---:|---:|---:|---:|---:|
| EN cycle |228 / 1.21|109 / 1.68|73 / .72|108 / .71|73 / .94|90 / .65|
| EN iid |246 / 1.09|113 / 1.57|78 / 1.03|88 / .79|66 / 1.00|100 / .39|
| FI cycle |52 / .15|31 / .78|35 / −.20|88 / .20|41 / .68|107 / .25|
| FI iid |96 / .47|45 / .50|32 / .69|94 / .03|45 / .62|133 / .25|

### Follow-up 1 results

B forced choice accuracy in percent, with comparison counts for the three overlapping restrictions. All pairs have exactly one true candidate by design. Training choices exploit the selection asymmetry. See balance.json for both choices on each subset and arm.

| Cell | Training all | Held all | Held close | Held when training tied or lost | Held same class |
|---|---:|---:|---:|---:|---:|
| EN cycle |86.1|72.7|216 / 73.6|97 / 76.3|318 / 73.3|
| EN iid |88.9|74.3|169 / 70.1|79 / 70.3|346 / 70.7|
| FI cycle |74.0|57.1|191 / 55.5|95 / 53.7|159 / 56.6|
| FI iid |80.0|59.9|161 / 64.0|91 / 59.3|229 / 62.2|

The close subset's mean held differences were 1.028, .750, .206 and .439. Finnish cycle remains close to a coin toss even with one true candidate guaranteed.

### Follow-up 2 results

placebo.py took 112.19/113.12/115.61/111.57 s. Per cell it used 64 × 9,999 random maps and reran both matchings. A separate count-bucket implementation verified every preference prefix, which needs at most 195 aliases + 33 used foils + 1 eligible pair. An alternate alias-set implementation checked every original assignment and every hundredth randomization. Recomputed observed means agree with primary values.

| Cell | B null mean | B Holm | C null mean | C Holm | E null mean | E central 95% | E Holm |
|---|---:|---:|---:|---:|---:|---|---:|
| EN cycle |.044|.0012|−.007|1|.058|[−.212, .330]|1|
| EN iid |.131|.0012|.004|1|.087|[−.186, .358]|1|
| FI cycle |.026|.2296|.006|1|.114|[−.134, .367]|.1341|
| FI iid |.025|.0400|−.005|1|.073|[−.173, .314]|1|

All four one-to-one placebo means are positive, as selection of high-scoring pairs can favor stable contexts under arbitrary labeling. The original FI cycle control is still unusual under this reference (148 exceedances, unadjusted .0149), but misses after Holm. So does FI cycle B (286 exceedances). This alternative check does not rescue the four-cell claim.

### Follow-up 3 results

Each row shows total B matches, nonempty keys, mean training gap, key-weighted held gap, adjusted B p, percentage of individual B comparisons won (half ties), and key-weighted control gaps. All controls missed Holm .05. Smallest control adjusted p was .2278 (original FI cycle E). The original rule passed on this separate larger cohort. That does not undo the primary control failure.

| Method | Cell | Pairs | Keys | Train | B | Holm | Win % | C | E |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | EN cycle |2790|256|1.028|1.023|.0024|72.4|−.024|.003|
| Original | EN iid |2856|256|1.245|1.062|.0024|73.6|.009|.143|
| Original | FI cycle |1482|254|.633|.202|.0024|57.4|−.031|.138|
| Original | FI iid |1749|256|.853|.304|.0024|60.1|.002|.104|
| Label-blind | EN cycle |1301|254|.005|.903|.0024|70.1|.026|.018|
| Label-blind | EN iid |1168|255|−.0005|.951|.0024|72.3|−.008|.045|
| Label-blind | FI cycle |956|250|.003|.084|.591|53.7|.013|.017|
| Label-blind | FI iid |1019|255|−.001|.334|.0024|60.6|−.031|.059|

Label-blind matching reduced mean absolute training gaps to .064–.089 with mean count L1 .485–.683. The training score alone won 48.6–51.9%. In Finnish cycle the 312 V–VV matches averaged only .016 held advantage, compared with .191 for the 152 C–CC matches. Identification remains sensitive to comparator choice. The stricter matcher also changes which pairs survive.

### Follow-up 4 results

Closest-letter comparisons retain very similar training scores. B wins show the percentage of pair comparisons, with ties split. The last two columns show pair-weighted mean held gaps within classes. C and E show key-weighted mean differences as in B.

| Cell | Pairs | Keys | Train | B | Holm B | Win % | C | E | C–CC | V–VV |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN cycle |294|179|.027|.462|.0012|67.0|.088|.022|.725|.630|
| EN iid |283|181|−.001|.473|.0012|65.0|.080|−.021|1.249|.366|
| FI cycle |342|193|−.007|.042|.946|48.2|.048|.061|.170|−.027|
| FI iid |319|188|.020|.074|.7404|51.6|.008|−.017|.323|−.009|

Finnish comparisons mostly involve vowels (275/342 and 249/319). The nearest foil for A is E, for E is A, and for I is A. Those three letters alone give 229 and 179 comparisons. No control passed, but E has only 11/16/58/54 matches across the four cells. The two EN rekeyed contrasts have raw p=.0423 and .0275, adjusted .3807 and .275. These sparse or mildly positive controls warrant caution.


### Follow-up 5 results

The table shows B forced-choice percentages followed by key mean gaps at each dose. The final column is the eight-packet adjusted p. Only dose eight enters the family of 24. dose-summary.json includes all C and E curves.

| Matcher | Cell | Win % at 1 / 2 / 4 / 8 | Δ at 1 / 2 / 4 / 8 | Holm B |
|---|---|---|---|---:|
| Label-blind | EN cycle |70.1 / 77.8 / 84.7 / 91.2|.903 / .951 / .940 / .962|.0024|
| Label-blind | EN iid |72.3 / 78.3 / 85.7 / 91.5|.951 / .946 / .975 / .964|.0024|
| Label-blind | FI cycle |53.7 / 55.4 / 60.2 / 66.4|.084 / .112 / .134 / .172|.0024|
| Label-blind | FI iid |60.6 / 62.2 / 67.2 / 72.0|.334 / .313 / .296 / .311|.0024|
| Closest | EN cycle |67.0 / 71.6 / 72.6 / 77.9|.462 / .440 / .386 / .429|.0024|
| Closest | EN iid |65.0 / 72.8 / 78.3 / 85.2|.473 / .490 / .447 / .454|.0024|
| Closest | FI cycle |48.2 / 50.3 / 55.6 / 54.4|.042 / .069 / .059 / .059|.0288|
| Closest | FI iid |51.6 / 54.4 / 57.7 / 63.3|.074 / .129 / .116 / .103|.0024|

Label-blind passes this longer comparison, with all eight control adjusted p-values 1. Its eight-packet control gaps range from −.032 to .019. Closest fails because EN iid C wins 57.1% with Δ=.075, raw p=.0003 and Holm .0051. A longer sample reduces noise but does not guarantee specificity.

For each qualifying alias letter, entries below give its closest foil, number of comparisons, and win percentage at one → eight packets. A/E means AA against AE. Finnish A/E and I/A remain near chance in cycle mode.

| Cell | Comparisons with at least 20 matches |
|---|---|
| EN cycle | A/I 29 55→69, E/O 75 76→80, I/A 35 60→57, N/R 58 69→91, O/E 38 61→79 |
| EN iid | A/I 20 60→70, E/O 74 68→89, I/A 36 53→81, N/R 51 73→100, O/E 40 55→68, T/C 23 65→96 |
| FI cycle | A/E 97 45→48, E/A 54 50→54, I/A 78 52→51, N/R 21 50→67, O/A 23 35→52 |
| FI iid | A/E 70 51→69, E/A 43 37→56, I/A 66 55→56, O/A 30 57→73, T/S 20 53→55, Ä/A 27 44→44 |

### Follow-up 6 results

Each row evaluates 128 keys. Pool is the true share of all 4,352 shortlisted pairs. A and held are counts of correct leaders before thresholding. The final five columns count decisions after thresholding. leaders-CELL.json gives unrounded thresholds and integer numerators.

| Cell | Dose | Pool | A | Held | Cutoff | Correct | Wrong | Abstain | C | E |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN cycle |1|32.3%|77|102|4.508|13|2|113|1|3|
| EN cycle |8|32.3%|77|128|1.861|92|0|36|5|2|
| EN iid |1|33.6%|82|110|4.824|8|1|119|1|1|
| EN iid |8|33.6%|82|125|1.971|85|1|42|3|1|
| FI cycle |1|17.4%|30|28|4.206|1|2|125|1|3|
| FI cycle |8|17.4%|30|46|1.503|3|2|123|0|3|
| FI iid |1|20.2%|37|48|4.452|2|6|120|1|0|
| FI iid |8|20.2%|37|78|1.514|6|0|122|1|5|

No one-packet cell met the utility benchmark. Both English cells did with eight packets. Even then Finnish cycle produced just three correct calls with two wrong, and Finnish iid only six correct calls. An average advantage can coexist with poor separation at the top of a list.

### Follow-up 7 results

Contributions to eight-packet C means, retaining all original denominators. True-only refers to the original alias side also being an alias under C. The last column is wins/losses/ties for that original side among neither comparisons.

| Cell | True-only | Foil-only | Both | Neither | Neither outcomes |
|---|---:|---:|---:|---:|---|
| EN cycle |.04174|−.01940|0|.00091|130/112/23|
| EN iid |.03536|−.01879|0|.05846|139/101/23|
| FI cycle |.01908|−.00873|−.00064|.02389|152/151/2|
| FI iid |.00971|−.01274|.00439|.01090|149/136/2|

In EN iid, 11 comparisons had a new alias on the original side only and nine on the foil only. Their net .01656 accounts for 22% of .07502. The other 263 comparisons contribute the remaining 78%. The cause of the residual imbalance is unresolved.

## Limits

The original 12-test rule controls the verdict. The later families have separate exploratory corrections, with no global correction across follow-ups. A new cohort passed the original rule, but the control failure on the specified cohort stands. Sign flips assume a symmetric key contrast, questionable when selecting the true side first. Fixed-graph relabeling showed how the null can shift. Pairs share signs and verse, so the sampling unit is the key, conditional on these books and generators. Reuse across keys means the experiment cannot establish generalization to other texts. The letter strata follow the fixed vowel lists, including treating rare accented English letters outside AEIOU as nonvowels.

A supplied key was used for judging and matching. Label-blind matching still uses truth to retain discordant comparisons. The cutoff test uses known synthetic calibration labels and additional verse under the same map. None of these comparisons demonstrates recovery from a single unknown packet. No candidate plaintext was generated for reading. No Eye data, gate, family exclusion or cipher identification.

## Next

- Test the fixed label-blind and top-one rules on an independent Finnish verse collection with frozen seats and vocabulary. About 45–60 CPU minutes at 128 keys per emitter with eight held packets and replay.
- Estimate the false call rate of the original sign test over repeated independent one-to-one pseudo-label assignments on the fixed graphs, including the complete four-cell decision. About 10–20 CPU minutes for a simulation using cached preference lists and batched signs.

WORK_SUMMARY id=W635 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=70
