# W780 — Can one swap per letter explain both E4/E5 and the shifted copies? (Codex worker, GPT-6, 2026-12-14 21:47:51–22:46:32 UTC)

## Result

**UNCLEAR under the seven-statistic rule.** A single E4/E5 edit of random length 1–4 failed in all six settings. Five edits survived in English and Finnish at half activity and Finnish at three-quarter activity. Eight of the 18 settings lacked power.
**The exact-copy premise fails a [separate mathematical check](#follow-up-4-results).** At most 12 of the 18 atlas rows can represent simultaneous exact plaintext copies under these deck updates. P09 and P10 alone would require one card to map to two different cards.
The summary test misses this conflict because it scores overlapping rows separately. Allowing three local changes in the shifted passages helps reproduce their repeats, but matching the early equality patterns and same-clock count remains difficult.
These are conditional tests on exposed data. The general one-swap family remains open. Nothing was decoded.

## Test as fixed before running

Fixed by 21:49:10 UTC before consistency check, simulation or target scoring. Follow-ups 1–6 were specified before their respective tests by 21:53:16, 21:56:34, 22:00:36, 22:05:45, 22:07:21 and 22:10:28 UTC. Follow-ups 7–11 were fixed by 22:16:25, 22:17:49, 22:23:45, 22:32:43 and 22:40:52 UTC. Tier 1, W780 only, using the batch 49, 47 and 46 conventions where applicable. This is a predictive check on exposed summaries, conditional on supplied copies. No unknown-key fit, decryption, language inference or gate. Known from W773, W767 and the queue are the four returns by 4,4,4,1, S2=53, S3=0, S4=62, S5s=1, S6=13 and 13 distinct cards on mismatches. The new quantities at the time of fixing were the ranks in these joint models.

Prior overlap. Targeted searches for shifted copies, moved cards, near-class hybrids, swap per letter, W767/W773 and the atlas in notes/IDEAS.md and data/research-map.json locate the October 25 hybrid, earlier support bounds, recovery and atlas work. [W766](WORK_W766.md) bounds support. [W767](WORK_W767.md) counts from a detected return on single edits. [W773](WORK_W773.md) tests the shorter ties with other combinations and adds activity and strict repeats post hoc. Here the card window is fixed even for late or missing returns. The new comparison puts three explicit edit policies under the same seven marginal tests.

* Rebuild values of data/derived/messages.json from the digits in data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json by rounded draws from 234899046, check the stops at 9, 82 and 83, c0 against slots 74..82, 66,5 and the opening tree. Keep c0 external, reset D at c1. Use results/eye_passage_context_atlas_20261029/ATLAS.json with payload half-open coordinates shifted by one. Use the two whole Kalevala texts in data/reference_texts (pg5186 EN27 and pg7000 FI30, W766 normalization).
* W773 P for all 18 copy links, opening ties, first differences, E1/W1 edits at c25,33 of independent uniform lengths 1..4, equal elsewhere through c49, difference c50. For E4/E5 use **P** unchanged (edit c21 length uniform 1..4 and c28 length 1, equal elsewhere through c31, different c32), **one** (c21 length uniform 1..4) or **five** (c21,28,32,36,41 lengths 4,1,3,2,1). The latter two tie every other position through c42, with no forced c43 difference. Replace only this pair's special ties/differences, keep the c21 first difference. All edits require different endpoints, interiors may coincide. Check every length configuration for equality vs inequality conflicts before generation. Any contradiction stops that scope. Use W773 natural panel order, linked previously assigned letters take precedence over sampled spans, exact span and excerpt sampling ranges, 50 panel attempts then redraw the packet with lengths, 200 packet attempts then stop. Count redraws.
* Use W773 posthoc.nc_key with W767's gather encoder, one key shared across bodies. Reader injection uniform or slots 0..A−1, S uniform with S(R) disjoint from R. Each letter independently active with probability .50, .75 or 1. Active letters get one fixed uniform swap T redrawn until S(T(R)) avoids their emitted slot, inactive identity. Check the slot-conjugacy argument below by coupled replay. Menu 3 edits × 3 activities × 2 readers × 2 languages = 36 nominal, 18 distinct. Per distinct cell 10,000 fresh reference packets plus 500 independent own packets. Also 500 W773 G8 on P per language shared across tests, plus 500 matched G8 per changed edit model and language for an extra control. Use Random with numeric job ID 780 and distinct purpose/cell labels. Descriptive X4 per batch 49 with 2,000 W767 isolated edits per k=1..4 per language per activity and for G8.
* Scores in order R, S2, S3, S4, S5s, S6, M. R counts W773 fork_X offsets ≤4,4,4,1 with Q=4,13,3,3 in its original windows, missing always fails. Use W773 s2 exactly (prefix classes through current c, exclusions through 55,42,2), unequal-clock raw triple pairs, mean distinct glyphs per body, strict atlas share (isomorphic with at least the supplied repeats in that row), longest equal run after a mismatch in E1/W1 c25–49 or E4/E5 c21–31. M is size of the union of both glyphs on every unequal E4/E5 pair c25–42. Store S4 and S5s as numerators over 9 and 18. Independently rescore at least first 100 per cell and eyes, check encoding and constraints. Use 99 fresh W773 N3, eight common bijections of body glyphs and eight random deck heads preserving c0, latter two invariant checks through the same decision code.
* Before target scoring measure rejections against each reference. For each statistic take p=min(1,2(1+min(#≤,#≥))/10001), inclusive. Reject at min(1,7 min p) ≤ .01. Separately drop S5s, replace 7 by 6 and repeat all control and target decisions. Require ≤10/500 own and ≥400/500 original G8 rejections per cell and rule. Report matched G8 too. A failed check or cap leaves that scope UNKNOWN. Exclude an edit policy only when all its cells reject with power (intersection across nuisance choices). Primary verdict NOTHING only if all three excluded, otherwise UNCLEAR. Report N3 acceptance even if power fails. No independent discovery or model identification from survival.

### Why reader placements coincide

For any ordered reader injection R choose a slot permutation h with h(R[a])=a. Send S and each T to their conjugates by h. This bijects the conditional uniform S samples and the legal swap sets, preserving activity and every rejection condition. Starting both decks at D, define the single card permutation b by b(D[j])=D[h(j)]. At each reset and after every gather the new deck at h(j) contains b of the old card at j, by substitution into new[j]=old[S(T(j))]. All nine outputs thus differ by just b, which preserves every score, including distinct-card counts and equality between panels. This also explains invariance to initial deck order. The proof uses no c0 comparison or absolute glyph test on simulated payloads.

### Follow-up 1 — simultaneous fit, fixed while the reference simulation ran

Bonferroni can miss several moderate tensions. On precisely the same 18 cells and statistics, freeze a second, descriptive test before scoring. Use the first 5,000 reference rows per cell to define doubled inclusive plus-one marginal tails as above, multiply them, and rank the product low against the remaining 5,000, inclusive plus one. This empirical calibration preserves dependencies and ties and uses no fitted chi-square law. Use exact integer products with the common denominator removed, check against log products, repeat for six. Calibrate first with the same own, original and matched G8 and N3 controls, same power bars. Flag at .005 each (.01 over these two additional combinations) only for powered comparisons. Do not alter the queue verdict. Count packets satisfying all four deadlines, S6 ≥ 13, M ≥ 13, S2 ≤ 53 and full strict copies together, also with M ≤ 13 instead (P could overshoot) and without the strict requirement. These selected conjunctions are frequencies only, never p-values. Record M vs actual number of differing E4/E5 c25–42 pairs and length of first edit to distinguish a thin tail from a structural obstruction.

### Follow-up 2 — tail resolution and strict-copy conditioning

Fixed after the main results. Four to five hits are close to the seven-test cutoff of six. Also, strict repeats were selected in the eyes. Check both effects without replacing the original verdict. Use a second simulator on fresh draws with contiguous slots by the proof above, the same source, redraws, activities and conditional shuffle. Use a compiled helper from Python for the large sample and Python Random(780-labelled substream) for each seed. Benchmark on synthetic packets only. Aim for 750,000 reference + 50,000 own per cell. If the measured two-process projection exceeds 40 minutes reduce both together to 375,000 + 25,000, or 150,000 + 10,000 if still over. Check 100 per cell against W767/W773 in memory, including true text links, all scores and updates.

* Re-estimate M tails in both directions overall, and separately for k=4. Give exact binomial uncertainty against .01/14 (two-sided .01/7). Use simultaneous 99% Clopper–Pearson intervals over 18 cells × two directions × two samples (all lengths and k=4). Report k ≤ 3 impossibility separately under one. Repeat seven- and six-statistic comparisons with the larger references and the original controls, and measure between-policy rejection on the fresh own samples. Report the frequency of S5s=0 to explain G8 power.
* Restrict both reference and own samples to S5s=18, then repeat the six-statistic rule at .01 for these conditioned samples. Compare to the other two edit policies at the same activity and language conditioned likewise. Report own rejection and cross-policy power. G8 and N3 lacking all 18 strict copies cannot be controls inside that conditioning. Keep conditional ranks descriptive. This stress test models threshold selection at fixed windows only.
* Check the counter-hypothesis that the exact timing of the returns matters more than just the deadline. Summarize the match to both entire aligned equality masks (E1/W1 c25–49 and E4/E5 c21–42), and to M=13 given seven mismatches on c25–42. Also count matches to both masks plus M=13 and S5s=18. These are selected patterns, and raw frequencies have no exclusion threshold. No new key, policy selection or change to W780's rule.

### Follow-up 3 — deterministic checks on the edit and copy links

Fixed before testing derived intervals. The shifted copies and same-clock ties may jointly force more repeated plaintext runs than the 18 supplied ones. In every one of the 144 length choices take the transitive closure of all P links as modified for the policy, enumerate maximal aligned runs of equal components between any two different starts (including within a body), and check equality of the entire glyph kernels. Also check that a required next difference cannot reuse a forced glyph pair in the same orientation. The partial card permutation is constant across the run, including the state at its far boundary, and equal slots are equivalent to equal letters. A violation rules out that length choice under these ties.

For the two edited pairs also check necessary action costs at every clock. Each differing update contributes at most two transpositions to the change in the relative permutation. A forced equal-letter interval needing d transpositions cannot follow fewer than ceil(d/2) potential differing positions. For a partial permutation count edges minus directed cycles, including fixed loops, as d. Across successive intervals also bound the union of moved labels on forced equal-letter positions by four times all potential earlier differences. These are necessary tests only. Check both using direct links vs graph components and two kernel routes, supplied-key positive controls from 100 reference packets per cell, a deliberately broken equality kernel, and tiny exhaustive completions of partial permutations. Report surviving length counts and first contradictions, no inferred letters. This structural audit is separate from the fixed statistical decision.

### Follow-up 4 — minimum inconsistent copy sets

The full set fails three kernel checks. Before relaxing any row, fix two independent tests. Use only the atlas links, without any opening or edit assumption. Enumerate all row subsets, factor disconnected endpoint components, count the passing subsets by size and find all inclusion-minimal failures and all largest passing subsets. Test every induced contiguous alignment for a conflicting repeat. Independently combine the direct same-offset rows, give explicit two-column conflicts for each incompatible union from the CSV and confirm the full subset result using reachability on a separate representation. Check the largest subsets again with all length-4 early edits under each W780 policy. Report any further failures. A failed check proves inconsistency. A pass establishes only the absence of a kernel contradiction. Check every individual atlas row and all 18 together on generated packets, and verify invariance under the 16 header controls. Earlier work distinguishes overlapping maximal isomorphs and map conflicts (October 29 atlas, November 1 conflict-window certificate). Here the question is how many entire rows can simultaneously be plaintext copies under these deck actions.

### Follow-up 5 — plant the maximum compatible subset, score all 18

Fixed after the exact subset enumeration. Keep P01–P09, P14, P17, P18 as exact plaintext links, removing just P10–P13, P15 and P16 from the generator. Leave all eye scores and the original **18** windows for S5s untouched. Keep the 18 cells and original seven/six decision functions. Use 300,000 fresh contiguous-slot draws and 1,000 additional own per cell with 100 independent replays. Also retain unthresholded isomorph counts and how often the six unplanted windows are simultaneously isomorphic. Reuse the original G8 and N3 and add 500 independent G8 per policy and language under these 12 links. Use the same own ≤2% and original G8 ≥80% bars, report the matched control separately. Check whether every cell fails with power at .01 for this one alternative. No adjustment of W780's primary verdict. Both which subset to use and where to score are selected on these data. This tests the sensitivity of the comparison to a coherent but strongly conditioned copy hypothesis.

### Follow-up 6 — local breaks inside the shifted passages

Fixed before the site census. Dropping whole rows overstates the number of underlying text changes that may be needed. Consider the three aligned vectors A=E4[j], B=W4[j+3], C=E5[j+1] at raw j. The full copy closure demands AB equality on 65–107, AC on 57–99 and BC on 65–99. The first three AB sites follow through C. Count a column with a two-way split as one changed site from a common template and three distinct letters as two. Ignore E3 and all outside constraints for a lower bound. Check both unrestricted breaks and breaks keeping all 12 surviving rows.

For each pair enumerate all sets of up to four differing positions. Check the equality kernel between differences. For a stronger test, a mismatch immediately after a run cannot repeat an arrow in that run. Compare every two equal runs by the minimum transposition distance between completions of their partial maps. Require at most twice the intervening mismatch count, by the relative-map update proof. Verify the distance formula exhaustively on small partial maps. Combine the pair masks subject to transitivity per column and find the minimum changed-site cost through four, for kernels alone and with the additional constraints. Cross-check minima and counts by joining masks versus enumerating template-site splits, and check the necessary tests on supplied-key planted changes. If none pass through four report a lower bound of five, leaving the true minimum open. Count patterns only, no fitted letters, keys, or recovery. A surviving mask is only a pass of necessary conditions.

### Follow-up 7 — joint consistency at a local break

With the 12 retained links, Follow-up 6 leaves one three-site split pattern under pairwise costs. Fix a stronger necessary check before simulating it. At each normalized column take a majority letter as an abstract common template (try either majority in a two-body tie, all three choices for three different letters). When a body deviates, start a new interval for that body after the emission. Relative to the moving template the body's card permutation is constant on each interval and changes by at most two transpositions at its boundary. Matching emissions in different bodies at the same column represent one template card. Join those labels, preserving the interval and body as part of each vertex. Reject a component containing distinct labels of the same interval, or a forced equality at different letters of that column. Across intervals of one body use common components to derive a partial label map. Reject if its minimum cost exceeds two per separating change. Include E3 at its fixed links. Use component traversal and a second closure implementation, test synthetic known changes, try all cost-three and cost-four patterns passing the pairwise tests with 12 rows, and give the least surviving cost or ≥5. This remains a bound, with no attempt to choose unknown permutations.

### Follow-up 8 — interrupted copies and moving the endpoints

Fixed after the local bounds. The single minimum and all 26 four-site patterns pass the extra check. Test those two additional copy priors, alongside the 12-link baseline, without changing any original decision. Keep the 12 exact rows. For three and four, tie the remaining A/B/C positions in the three stated intervals according to the allowed split pattern and require different classes to differ. For four sample uniformly among the 26 patterns before packet rejection. Use W773 natural-order excerpts and panel rejection for these additional links and differences, preserving the original span draws for the early edits. There are 54 secondary cells (three copy priors by the original 18). Use 100,000 fresh references + 1,000 own per cell and independently replay 100 each. Score the same seven and six as before. Use the same original G8 and N3 controls and .01 decision and power criteria, as sensitivity only.

The exact atlas endpoints were selected for repeats, so also let endpoints move. On the fixed E4/W4 +3, E4/E5 +1, W4/E5 −2 offsets scan the shared domain with both raw clocks >20. Take all inclusion-maximal bijective intervals, then keep length ≥24, at least three repeats and at most one quarter literal matches, following the conflict-window certificate. On each offset find the largest group connected by positive overlap, subtract one (floor zero) and sum over offsets to give H. Expect 1+3+2=6 from P09–17. H counts the extra overlapping rows without requiring particular endpoints or their exact repeat thresholds. Substitute H for S5s in a separate seven-test comparison, inclusive two-sided at .01 with the original power bars. Also report raw H ≥ eye rates. Check a sliding-window implementation against a separate maximal-interval enumeration and reproduce the atlas rows. These offsets, early edit sites and proposed site changes all use exposed data. Neither endpoint treatment gives a discovery p-value.

### Follow-up 9 — one packet must produce all the features

Fixed after Follow-up 8. Focus on the five early edits with the three-site interrupted template. These six cells include the most favorable joint settings in the new comparison. Their high-activity S2 fit may disappear among packets with the actual returns. Generate fresh samples conditional on matching both entire early equality masks and M=13. Filter by resetting a common deck at each first difference (a common relabelling within each pair preserves both masks and M). On every hit re-encode all nine bodies from D and require both masks and M exactly. Independently check the fast filter on the first 100,000 unconditional draws per cell. Compare S2, S3, S4, S5s and H within hits against fresh unfiltered samples. Count trials where all three offset groups have at least the observed overlapping multiplicities in sorted order (2,3,4), avoiding a preference for a named pair. Among strict 18/18 hits also count those having all ten incompatible row pairs, so one longer isomorph cannot supply several rows. Independently replay at least the first 100 unfiltered samples and up to 100 conditional samples per cell. Give descriptive distributions and inclusive plus-one tails for S2, no exclusion decision on conditioned samples. They do not have conditioned G8 power.

Budget per language, with a separate 500,000 unfiltered per cell. For the conditional stream aim for 2, 10 and 40 million proposals at activity .50, .75 and 1, respectively. Benchmark on 100,000 filtered proposals at .50 EN and 1 FI. Use the largest of 1, 1/2, 1/4, 1/8, 1/16 of those fixed budgets with conservative projection ≤16 minutes at two processes from the slower pilot. If none fit, use 1/16. Stop on the prechosen proposal count regardless of hits. Tag precision limits rather than count a zero as impossibility. No further policy search.

### Follow-up 10 — compare like selections

Fixed after Follow-up 9. Strict copies without conflicting unions may be one long isomorph. Instead of requiring the original endpoints, compare properties of windows selected the same way. Replay the six unfiltered and six mask-conditioned streams of Follow-up 9. For each of its three offsets retain the largest positive-overlap group of qualifying maximal intervals (earliest on ties). Require the same balanced event as Follow-up 9, sorted sizes at least 2,3,4. Also tabulate the stratum with sorted sizes exactly 2,3,4. Compare four geometric properties within these strata.

* Sum of the three span lengths, and length of the common intersection of all three spans on the normalized E4 clock (subtract 3 from W4 source indices).
* Total distinct constraints, counting a pair of consecutive occurrences of a repeated glyph once per axis if covered by any retained interval of that group.
* Number of conflicting column pairs on the three spans, equal on just one side of the alignment, counted once per axis.

Use the first 80% of qualifying unfiltered packets per cell for four two-sided inclusive plus-one tails, report Bonferroni minimum and .01 rejection counts on the remaining 20%. Report conditional S2 and how often the early mask hits remain in the strata. Independently re-enumerate the geometry for the eyes and at least 20 balanced samples per cell in the unfiltered stream, check counts against the earlier detector. No negative family decision or lead from these post-selected descriptive comparisons. No new model settings.

### Follow-up 11 — replay the rare overlap result

One balanced packet also reached the S2 threshold. It was outside the first 100 conditional replays. Before closing, replay all six conditional streams byte-for-byte, check all retained packets with Python using their supplied synthetic keys, literal equalities, source ties, independent scores and physical push updates. Recount the 10 overlapping map conflicts on strict hits. For the balanced and low-S2 intersection report just counts and summary scores, no keys or decoded strings. A disagreement invalidates the affected supplemental result.

## What was run

Python 3.9.6 on PATH, from the repository root, at most two CPU workers. Run these scripts in order. The replay variable pins the two timing-based sample sizes actually used. Do not disable assertions.

```sh
export W780_REPLAY=1
for stage in model generate test joint precision estimate closure subsets reduced local epochs moving conditional geometry replay verify
do
  python3 -B "scripts/work/W780/$stage.py" || break
done
```

* model.py copies named sources into generated/work_W780/src. This Python lacks NumPy. The local W721 copy omits its unused NumPy import, and only its standard-library deck functions are used. No tracked helper changed. inputs.json gives hashes, normalized lengths (804,424 EN and 539,802 FI), deck stops and opening tree. All 1,036 reconstructed glyphs agree. The states are 1465118639, 278659395 and 1914101305. The nine c0 labels match, payloads start 66,5 and pairwise prefix lengths are 2,5,9,20 or 24, including all pairs in the 24 and 20 triples.
* generate.py and test.py use audit.py and the W773, W767 and posthoc helpers. Random seeds are strings beginning `780/` then slash-separated labels. Streams use ref or own / policy / language / activity percent, g8 / policy / language, n3, x4 / language / activity or G8 / k, and source / language or invariance. Cells are labelled policy_language_activity. generation.json covers every primary per-split bulk file, 1,027 glyph bytes per packet and separate seven-score rows with three edit lengths. No sampled key or plaintext is retained.
* joint.py runs Follow-up 1. precision.py compiles fast.cpp via the installed clang++ -std=c++17 -O3, using contiguous readers, mt19937_64 seeded by 64 bits from each labelled Python stream, and unbiased integer draws. estimate.py processes Follow-up 2. closure.py and subsets.py run the two exact checks. reduced.py uses -DRELAX for the 12-row generator. local.py and epochs.py test site changes. moving.py adds -DOVERLAP, conditional.py also -DCONDITION. geometry.py builds geometry.cpp for the detector replay. replay.py adds -DAUDITALL for all conditional hits. verify.py cross-checks decisions and compiles four variants to compare their bulk prefixes.
* Results and per-file hashes are under results/work/W780/, including generation.json, precision.json, reduced.json, moving.json, conditional.json and verify.json. All builds and bulk outputs stay under generated/work_W780/. Times below are elapsed seconds. All comparisons use unrounded scores. G8 is W773’s per-clock injection indexed by the previous glyph’s class (eight balanced classes), followed by stable deletion. N3 draws uniform labels without adjacent repeats, keeping the opening tree and the early equality masks through E1/W1 c49 and E4/E5 c31.

## Results

### Required experiment

All 64 P, 64 one and 16 five length choices have consistent **plaintext constraints**. W1 c33 is fixed by E1 c61 throughout. Under five the atlas also fixes E5 c34,36,37,41 from W4 c35,37,38,42. If any linked endpoint already agrees with its reference, the panel cannot fix that by changing its excerpt. Whole-packet redraws per 60,000 reference + 3,000 own were P 8,475 + 436, one 8,633 + 419, five 33,035 + 1,646. Maximum nine redraws, no caps. Raw edit-length draws are uniform where specified, accepted lengths need not be.

Generation took 258.747 seconds and test.py 58.857. Unchanged P matched W773.plaintext on 100 draws per language including lengths, redraw counts and RNG states. No within-body adjacent doubles. For the first 100 references per cell, audit.py rechecks links and key draws (316 illegal swaps redrawn), pushes each card to its destination then swaps, and updates the conjugate contiguous-reader deck. All 1,800 replays agree at every emission. A separate scorer using literal prefix sets, byte-string triple starts, first-occurrence kernels, equality strings and marked labels agrees on these 1,800, the eyes, 600 G8 and all 99 N3. The 16 header controls return identical eye scores and decisions. Eight actual synthetic deck substitutions also preserve every score.

The eyes give **4 timely returns, S2 53, S3 0, S4 62, S5s 18/18, S6 13 and M 13**. The first six agree with W773. M counts labels, which can reflect additional plaintext differences. target.json gives all inclusive tails and sorted reference elements 1, 250, 5000, 9750 and 10000. Score vectors store R, S2, S3, 9 S4, 18 S5s, S6, M.

Each row uses 10,000 references. M tail counts M ≥ 13 for one and M ≤ 13 for the others. S2 counts S2 ≤ 53. Both are before adding one. Each control triple gives own rejected / original G8 rejected / N3 accepted, denominators 500 / 500 / 99. R is powered rejection, S powered survival and ? failed power (UNKNOWN even if p is small). The last three columns omit S5s, still planting all copies. For seven tests ≤6 observations in the smaller tail suffice to reject, for six ≤7.

| Cell | M median | M tail | S2 | p7 | controls | 7 | p6 | controls | 6 |
|---|---:|---:|---:|---:|---|---|---:|---|---|
| P_EN_50 | 21 | 20 | 19 | 0.0280 | 2/345/1 | ? | 0.0240 | 2/345/1 | ? |
| P_EN_75 | 21 | 14 | 238 | 0.0210 | 0/263/18 | ? | 0.0180 | 0/265/14 | ? |
| P_EN_100 | 21 | 10 | 1264 | 0.0154 | 3/193/46 | ? | 0.0132 | 3/194/42 | ? |
| P_FI_50 | 21 | 12 | 26 | 0.0182 | 2/315/1 | ? | 0.0156 | 2/332/1 | ? |
| P_FI_75 | 21 | 5 | 300 | 0.0084 | 1/500/0 | R | 0.0072 | 1/225/23 | ? |
| P_FI_100 | 21 | 4 | 1465 | 0.0070 | 5/211/46 | ? | 0.0060 | 5/211/46 | ? |
| one_EN_50 | 2 | 0 | 15 | 0.0014 | 2/500/0 | R | 0.0012 | 2/500/0 | R |
| one_EN_75 | 2 | 1 | 251 | 0.0028 | 5/500/0 | R | 0.0024 | 5/500/0 | R |
| one_EN_100 | 3 | 5 | 1296 | 0.0084 | 0/500/0 | R | 0.0072 | 0/500/0 | R |
| one_FI_50 | 2 | 1 | 22 | 0.0028 | 1/500/0 | R | 0.0024 | 1/500/0 | R |
| one_FI_75 | 2 | 1 | 277 | 0.0028 | 0/500/0 | R | 0.0024 | 0/500/0 | R |
| one_FI_100 | 2 | 4 | 1406 | 0.0070 | 0/500/0 | R | 0.0060 | 0/500/0 | R |
| five_EN_50 | 15 | 1911 | 26 | 0.0378 | 3/447/1 | S | 0.0324 | 3/452/1 | S |
| five_EN_75 | 16 | 949 | 248 | 0.2716 | 3/391/23 | ? | 0.2988 | 3/393/18 | ? |
| five_EN_100 | 18 | 447 | 1233 | 0.3052 | 2/337/62 | ? | 0.2688 | 2/337/50 | ? |
| five_FI_50 | 15 | 1911 | 25 | 0.0364 | 2/466/0 | S | 0.0312 | 3/466/0 | S |
| five_FI_75 | 16 | 963 | 280 | 0.2422 | 1/402/18 | S | 0.3372 | 1/402/18 | S |
| five_FI_100 | 18 | 447 | 1436 | 0.2226 | 1/356/46 | ? | 0.2436 | 1/356/46 | ? |

**One** fails all six powered settings on M with or without S5s. No other policy is excluded by this rule. **P** usually produces far more distinct cards after parting. Only Finnish .75 has power in the seven-test rule and it rejects. No P setting is powered under six. **Five** has three powered survivors in both tests, English .50 and Finnish .50 and .75. More activity generally helps S2 but reduces the share making all four deadlines. For five these shares fall from 15.78–16.62% at .50 to 2.02–2.23% at 1. S6 partly reuses those returns. N3 can pass in 62/99 packets for the unpowered English five at full activity.

Changing G8 to the same plaintext policy as each row matters. In EN .50/.75/1 then FI .50/.75/1 order, matched G8 rejections out of 500 are 325/500/244 and 328/240/227 for one, 435/380/311 and 458/387/325 for five (seven scores). Thus the original one-policy power largely reflects different late plaintext structure. Requiring power against both controls would leave one unexcluded and only the two half-active five survivors powered. Full counts including the six-score sensitivity are in controls.json.

### Isolated edits

X4 on 2,000 W767 pairs for each k, language and mechanism (64,000 total), counting censored offsets as >40. Entries run k=1,2,3,4. These use a 20-letter burn and a 60-letter window, independent of the full packets.

| Law | EN and FI medians | EN count ≤4 | FI count ≤4 |
|---|---|---|---|
| .50 | 1,2,3,4 | 1941,1792,1643,1389 | 1946,1814,1608,1419 |
| .75 | 1,2,3,4 | 1909,1712,1480,1160 | 1913,1673,1420,1102 |
| 1 | 1,2,3,5 | 1885,1577,1293,969 | 1873,1605,1285,957 |
| G8 | 8,9,10,11 | 624,459,367,191 | 637,476,331,192 |

Only two deck samples censored (one per language at full activity, k=4). G8 censored 45–71 per row of 2,000. See x4.json.

### Follow-up 1 results

joint.py took 3.284 seconds. With all seven, empirical product ranks flag all six single-edit cells (.00080–.00440), three powered P cells (EN .50, FI .50/.75) and none of the six five cells (.0112–.0192, all powered here). Dropping S5s leaves only three powered one, one powered P and two powered five cells. The former four flag, the latter two do not. See joint.json. Combining several moderate deviations gives a less comfortable fit for five than the marginal minimum, still outside this follow-up's rejection region.

Among the 60,000 single-edit references, no packet had all four timely returns and M ≥ 13. For P, 18 met the returns and M ≤ 13 but none also had S2 ≤ 53. For five, one met all deadlines, S6 ≥ 13, M ≥ 13, S2 ≤ 53 and all strict copies. M ≤ 13 instead gave zero such five packets. The thresholds are taken from the eyes. Counting an intersection of favorable tails is not a calibrated test of that intersection.

### Why the card count matters

Let A and B be the two current decks as maps from slot to label. Their relative card map is F = B A⁻¹. Printing the same letter gives a pair x,F(x). Updating with the same letter composes both decks on the right by the same permutation, so F stays fixed. At a differing letter, with updates U and V, the new map is B V U⁻¹ A⁻¹. Relative to F this adds B V U⁻¹ B⁻¹, the conjugate of a product of at most two transpositions because the common S cancels up to conjugacy. Thus k differing positions can move at most 4k labels in total. The same bound applies to the union of supports visited along the way when the maps start at identity. For a required partial bijection each directed path with h edges costs at least h transpositions to close and each cycle costs its length minus one. Closing each path separately attains this bound. Equivalently, on undirected components the cost is the number of vertices minus the number of components.

Under **one**, c25–42 is all common plaintext. The known W766 partial map there consists of five one-edge paths and one two-edge path among moved cards. It needs at least seven transpositions and 13 labels. This forces k=4 with all four positions actually differing, at least seven active letter occurrences across the two edited blocks, and at least one overlap among their transpositions in common coordinates to allow the two-edge path. With exactly seven transpositions the partial paths must close minimally. With eight, parity forces cost eight. The bound on a single edit does not apply when later letters also differ.

### Follow-up 2 results

14.4 million new packets, excluding two timing pilots. The second implementation reads the same precomputed links, uses natural-order excerpt copies with earlier roots overriding edits, shuffles the complement directly into the contiguous readers, and explicitly gathers then swaps. The S2 comparisons collapse to 3,049 representative pairs because the first differing letter after a common prefix must read a different slot. Python replay checked 1,800 of these packets including every score. precision.py took 389.537 seconds and estimate.py 20.419 seconds. See precision.json and estimate.json. Counts below are per 750,000 references, in activity order .50 / .75 / 1.

| Policy | Language | M tail as above | Both whole masks | Both masks and M=13 | Add S5s=18 |
|---|---|---|---|---|---|
| P | EN | 1781 / 1206 / 798 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| P | FI | 946 / 662 / 434 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| one | EN | 4 / 36 / 220 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| one | FI | 2 / 37 / 202 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| five | EN | 142634 / 71035 / 33873 | 865 / 91 / 10 | 357 / 29 / 4 | 7 / 1 / 0 |
| five | FI | 142033 / 71558 / 33918 | 932 / 105 / 5 | 375 / 48 / 2 | 7 / 0 / 0 |

For one, the largest simultaneous upper confidence limit on Pr(M ≥ 13) is .0003763, below .01/14 = .0007143. At activity 1, conditioning on k=4 gives 220/187,874 EN and 202/187,490 FI, with simultaneous intervals [.000894,.001502] and [.000812,.001397]. Both are **above** the threshold. Thus M alone rejects the uniform-length prior but does not reject a fixed four-letter change at full activity. For P the FI .75 tail rose from 5/10,000 to 662/750,000, no longer below the cutoff. FI 1 remains below it. The original decision stands.

The larger seven-score reference rejects 162–234 of 50,000 own per cell. It rejects 100% of original G8 under one, but only 193–373 of 500 under P. All 18 cells have 819–992 strict-zero counts per 750,000. In the first comparison, only six such counts or fewer in 10,000 let S5s alone reject a zero. The apparent power of P FI .75 was sensitive to that small count. The larger P reference flags only 270/500 G8 there. A strict score of zero conflates failed isomorphism with genuine isomorphs having too few repeats.

Conditioning on 18 strict rows retained 12,829–16,825 references per cell. Conditional six-score p ranges are .00745–.02886 for P, .00071–.00733 for one and .02022–.33859 for five. Own rejections never exceed 8 of at least 858. Both P and five reject over 98% of conditioned one samples, but P rejects at most 99/872 of five and five at most 74/993 of P. Thus even a much larger reference does little to separate these latter two at the prescribed cutoff. Under five, measuring M=13 when exactly seven positions differ gives about 40–41% in each cell. The fact that both masks can match together owes much to planting the five edit blocks at their observed positions.

### Follow-up 3 results

**The atlas cannot be 18 simultaneous exact plaintext copies under these updates.** The obstruction is independent of the edit policy. The three forced unions E4 c57–99 / E5 c58–100, E4 c65–107 / W4 c68–110 and W4 c68–102 / E5 c66–100 all fail the kernel check. This happens for 64/64 P, 64/64 one and 16/16 five length choices. The source constraints are consistent as plaintext equalities. It is the simultaneous output requirement that fails. The seven statistics alone miss this implication because S5s scores each row separately.

closure.py (0.832 seconds) independently built all components by graph traversal and checked them against the cached roots, including the endpoint differences. Literal two-way maps and first-occurrence kernels agree. All 1,800 positive replays pass and 18 injected faults fail. On 1,546 distinct partial injections of five cards, the path formula and a connected-component rank calculation agree with the minimum over completions using breadth-first distances from identity. closure.json gives each failure and the same-clock costs. Costs can only be evaluated on runs with consistent kernels.

### Follow-up 4 results

subsets.py (10.903 seconds) checks all 262,144 subsets as a product of the 5-row and 13-row components on disjoint bodies. One route scans aligned intervals induced by graph components. The other propagates sets of subset indices through Boolean reachability and intersects them across conflicting glyph pairs rebuilt from the CSV. All counts agree, including under 16 invariance checks. All 1,800 generated controls pass both individual and joined windows.

A short certificate uses only [P09 and P10](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md). P09 ties E4 c68–101 to W4 c71–104. P10 ties E4 c82–107 to W4 c85–110. The overlap would give one uninterrupted common plaintext from E4 c68–107 to W4 c71–110. But E4 at c79 and c102 repeats **67**, and W4 at c82 and c105 reads **73 and 14**. The first pair demands 67→73 and the second 67→14 from the same bijection. This contradiction needs neither a frequency estimate nor a guess at a letter.

There are 10 minimal conflicting pairs, 27 minimal triples and 21 minimal quadruples. The pairs form three cliques, P09–10, P11–14 and P15–17. At most one row in each clique can be exact, so at least 1+3+2 = **six** supplied rows must be relaxed. Of 13,824 passing subsets exactly one has 12 rows, P01–09, P14, P17, P18. It passes the kernel check with all three edit policies and early lengths four. The extra three- and four-row conflicts matter for uniqueness. See subsets.json for all minimal sets and the actual two-column witnesses. Passing these conditions does not prove a realizable deck or source.

### Follow-up 5 results

After removing the six incompatible rows from plaintext generation, only four of **5,400,000** reference packets had all 18 isomorphs, even allowing all-distinct windows. None had all 18 strict rows. P and one and five respectively account for 3, 0 and 1 unthresholded hits. The strict score alone gives adjusted p = 14/300001 in every cell. That is a comparison at the selected coordinates, with the repeat cutoffs taken from the same eyes. It does not account for the original search over endpoints.

Own rejections are 2–7/1,000 per cell. All six one and the same three five cells have original G8 power and reject. No P cell meets the G8 bar. Requiring power against the new matched controls too would leave only EN and FI half-active five powered. Without S5s the original three powered five settings survive again. See reduced.json, including the individual isomorph counts and both sets of controls. reduced.py took 443.352 seconds, including 1,800 replays and 3,000 new G8 controls. The 12-link generator samples using just the retained links, but evaluates the original catalogue with explicit two-way maps.

### Follow-up 6 results

For two partial label maps form the bipartite graph of their edges, one color per map. Alternating paths with h edges cost floor(h/2) transpositions. Alternating cycles with 2h edges cost h−1. A doubled edge is a cycle costing zero. To see the lower bound, extending either matching one edge at a time never decreases this sum. Joining paths of lengths a,b gives floor((a+b+1)/2) ≥ floor(a/2)+floor(b/2), and closing an odd path leaves its cost unchanged. For attainment, first close odd paths, then pair even paths missing opposite sides (including unused vertices as needed). Each pair joins into one cycle at their summed cost. On complete matchings this gives precisely the permutation transposition distance.

local.py checked all 43,681 pairs of partial maps on four cards against exhaustive completion and full-arrangement swap distances. The stronger necessary checks admitted 600/600 supplied-key plants with 0–4 changed letters. The pairwise break sets and independent column-split enumeration agree at every lower cost and the minimum. Elapsed 20.295 seconds. See local.json.

| Aligned-site condition | Minimum | Patterns at minimum | Patterns at cost four |
|---|---:|---:|---:|
| Kernel only | 2 | 920 | 4,361,003 |
| Add one-swap action bounds | 3 | 16,510 | 1,548,900 |
| Kernel, keep 12 rows | 3 | 2 | 45 |
| Action bounds, keep 12 rows | 3 | 1 | 26 |

The unrestricted action check needs at least two breaks each for AB and AC and one for BC. These are pair counts, so the same site can help two pairs. With 12 retained, P09 forces the two neighboring breaks in AB at j=67 and 102. Both AC and BC must break at j=71 before the copies starting at 72. At cost three there is room for no further column, so the extra AC break must be at 67. These constraints determine the split pattern without identifying a letter. They apply to the stated aligned template and cost, with no insertions or deletions.

### Follow-up 7 results

For each body compare its deck to a common template deck updated by the chosen template letters. Its relative map changes only at a differing letter. This lets equal letter emissions link abstract card labels even if the body pair changes. epochs.py checked 600 supplied-key controls and compared component traversal with union-find, and path cost with forest rank. All 84 template assignments for the 1+26 patterns passed the extra constraints in 1.546 seconds. See epochs.json. The stronger check retained the local lower bound. It does not construct consistent keys.

### Follow-up 8 results

moving.py took 211.235 seconds. It used 5,400,000 fresh references, 54,000 own controls and 5,400 independent replays. The replays include Python dictionaries grown from every starting point vs the compiled sliding window. The eyes reproduce P09–17, with overlapping groups of 2, 4 and 3 giving H=6. All 1,000 G8 and 99 N3 yield H=0. The table pools equal-sized draws only for description. Decisions in moving.json use separate cells.

| Copy prior | All isomorphic / 1.8M | All strict / 1.8M | H ≥ 6 / 1.8M | All strict in the five-edit arm / 600k |
|---|---:|---:|---:|---:|
| 12 exact, otherwise free | 1 | 0 | 22,071 | 0 |
| Plus three-site template | 111,488 | 1,576 | 53,634 | 539 |
| Plus four-site mixture | 49,533 | 565 | 49,463 | 182 |

The powered cells in each arm and comparison are all six single-edit cells plus EN .50 and FI .50/.75 for five edits. All powered single-edit settings reject. In the five-edit settings, using S5s rejects the free remainder and four-site mixture, but admits the three-site template (adjusted p .01260, .01568, .01120). The six-score and movable-endpoint comparisons admit all three five-edit copy priors in the powered cells. The latter sees H ≥ 6 about 1.2%–3.1% of the time. This difference is important because S5s grades windows chosen by their repeat properties. A packet can also pass several separate S5s rows via one long compatible mapping when the eyes have conflicting mappings.

### Follow-up 9 results

conditional.py took 390.946 seconds. The slower 100,000-proposal filter pilot took .743 seconds, so the full fixed budgets ran. For each pair, the common prefix can be skipped by relabelling the two current decks back to identity together. The early rejection filter needs no absolute labels or cross-pair comparisons. It agreed with full encoding on 600,000 unfiltered cases. Every retained filtered packet then replayed from D and matched both masks and M. Separate Python checks covered 100 retained and 100 unfiltered per cell. See conditional.json.

| Activity, language | Both masks and M=13 / proposals | S2 median, free → selected | Selected S2 ≤ 53 | S2 two-sided p | S5s=18 | H ≥ 6 | Balanced |
|---|---:|---|---:|---:|---:|---:|---:|
| .50 EN | 1036 / 2M | 103 → 128 | 0 | .00193 | 1 | 28 | 20 |
| .50 FI | 943 / 2M | 100 → 124 | 0 | .00212 | 2 | 36 | 25 |
| .75 EN | 542 / 10M | 79 → 94 | 3 | .01473 | 1 | 12 | 11 |
| .75 FI | 555 / 10M | 77 → 92 | 3 | .01439 | 0 | 17 | 13 |
| 1 EN | 150 / 40M | 66 → 72 | 17 | .23841 | 0 | 3 | 3 |
| 1 FI | 177 / 40M | 64 → 69 | 12 | .14607 | 0 | 2 | 1 |

The complete early returns favor packets with **more** same-clock coincidences than the unfiltered draws. Full activity alleviates that tension, at a cost of matching the early masks and M in only 327/80 million proposals. Of 3,403 total retained packets, 35 had S2 ≤ 53, four met all strict thresholds and none did both. One had S2 ≤ 53 and H ≥ 6. The unequal proposal counts preclude treating these pooled counts as a common-prior rate. Conditional ranks are descriptive.

Of the separate three million unfiltered packets, 2,569 met all strict repeat thresholds. **Zero** of those had all ten incompatible row pairs. They obtain some of the rows by extending the same card mapping. This is a material gap in S5s as a summary. Requiring all ten conflicts at the exact published coordinates would itself select for the detector's endpoints.

### Follow-up 10 results

geometry.py took 392.096 seconds to replay the same draws. Its previous-occurrence scan agreed with the sliding detector on balanced counts, group totals and S2. A separate Python enumeration checked the eye and the first 20 balanced packets per unfiltered cell, plus up to 20 per conditional cell. See geometry.json.

| On the three fixed offsets | Eyes | Median range after selecting balanced groups | Median range for exactly 2,3,4 |
|---|---:|---:|---:|
| Total span length | 118 | 132 | 129–130 |
| Common intersection | 32 | 40 | 39 |
| Distinct repeated-position constraints | 18 | 23–24 | 23 |
| Conflicting column pairs | 10 | 11 | 9 |

The unfiltered draws contained 63,367 balanced cases and 28,273 with exactly the sorted multiplicities. Across the six cells, the four-statistic p ranges were .224–.280 and .315–.435, respectively, with 61/12,675 and 35/5,657 held-out rejections in total. The overlap length 32 is at the low edge of the balanced reference, but the count of ten conflicting pairs is ordinary **once similarly detected groups have been selected**. This explains why requiring the observed conflicts at the original 18 endpoints gives a very different impression. The 3,403 early-pattern hits contained 73 balanced cases, 38 with the exact sorted group sizes. Only one of these also reached S2 ≤ 53. Small conditional samples limit precision.

### Follow-up 11 results and verification

All 3,403 hits replayed byte-for-byte, with identical redraw counts. Each passed the source, supplied-key, physical update, score and interval checks (replay.json, 300.283 seconds). The one fully active EN sample combining both masks, M=13, balanced groups of sizes 2,3,4 and S2 ≤ 53 had scores **4, 49, 3, 552/9, 10/18, 13, 13**. In particular S3 and S5s miss the eyes. No sample is being offered as a recovered message.

verify.py independently reproduced the primary statuses from histograms (seven scores 7 reject / 3 survive / 8 UNKNOWN, six scores 6 / 3 / 9), checked the input and bulk receipts, and matched 4,000 records byte-for-byte across the final four analysis builds. verify.json lists the 210 data files and helper inputs, 949,153,905 bytes. A local ignore rule in generated/work_W780/ keeps that bulk out of staging. Only the note, scripts and compact JSON results are intended for the job script. No commit or push here.

## Limits

* The required score test leaves the five-edit explanation open. The stronger deterministic result rules out taking **all 18** atlas rows literally as exact plaintext copies under any common letter-dependent slot permutation with fixed readers. It does not show which rows really are copies. Even the unique maximum of 12 is an upper bound under necessary conditions.
* Activity, source and ascertainment matter. The tests reuse public equality masks and offsets. The early edits, three-site interruptions and repeat thresholds were motivated by these same eyes. Endpoint-free scans still condition on the three named offsets. The very low frequency of a selected conjunction is not a family-wide p-value. G8 power depends on which text it encodes. Failed power stays UNKNOWN.
* The scope is these books, equal-length edits, one common reset and the stated key prior. No unknown key was fitted. No literal output, readable text, solution, recovery gate or authorization for an Eye fit resulted.

## Next

1. Test the five-edit, interrupted-copy explanation with copy locations drawn **before** encryption and the full maximal-interval detector rerun over all body pairs and offsets on each plant. Score the best detected group and its conflict geometry by the same rule on every packet. This would measure the effect of selecting the offsets as well as the endpoints. Estimated cost 90–150 minutes with a compiled detector and two workers.

WORK_SUMMARY id=W780 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=59
