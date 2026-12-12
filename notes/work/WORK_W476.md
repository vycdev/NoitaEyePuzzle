# W476 — Test whether frame digits predict distant panel statistics (Codex worker, GPT-6, 2026-12-12 00:42:29–01:03:03 UTC)

## Result

No external frame digit grouped panels with closer glyph distributions in both later windows.
The strongest early contrast reversed sign. Exact upper tails were .835 unrestricted and .825 within East and West.
None of 24 planted 3:1 biases passed both tests. Unequal sample sizes and their assignment to frame groups greatly reduced detection.
The screen is underpowered. It provides no positive evidence for a selector and cannot exclude one.

## Test as fixed before running

Use Batch 23 E and A. Check both derived carriers via corpus.load and W452's physical row replay, use W452's atlas_mask and independently check span containment. Keep raw c0 and its three physical digits in triangular order separate from the first body glyph 66. Prior knowledge includes all nine openings, atlas spans, the 83-label inventory and the suggestion c0 is distinct. This is a retrospective screen. Targeted searches for c0 selectors, mode, grouping, frame digits and histograms in notes/IDEAS.md and data/research-map.json found I2305-5 and the I2274-17 context but no such two-window test. SYNTHESIS_opening C24 rules out varying selection by constant 66. W452 tested a body fork with clock-aligned hits. Here test whether external digit equality predicts later marginal distributions.

Use all pairs of panels with nonempty samples in both [24,60) and [60,end) outside the union A, without smoothing. Each panel histogram is relative frequencies on the common ascending body chart. Use base-two Jensen–Shannon **distance** (square root), equal pair weights. For each of three digit partitions and whole c0 require ≥2 within and ≥2 between pairs. Take mean between minus mean within in each window, minimum over windows, maximum over eligible partitions (empty maximum −infinity). Recompute eligibility and selection on every joint frame permutation, preserving all ties. Compare upper inclusive ranks (tolerance 1e-12) under 9! and separately 5!4! side-preserving assignments, keeping cross-side pairs. Require positive maximum and both p≤.05 for the same omnibus test (intersection requirement). Check exact null ranks for superuniformity and invariance to frame reordering within each orbit. Assess plausibility of exchangeability separately. Independently replay both using precomputed pair distances and direct assignments. No eligible grouping means unidentifiable.

For 24 synthetic packets cycle the eligible digit columns in physical order. Per value independently sample a fixed random 41 of 83 favored ranks shared across panels and windows. Draw each body from clock 24 onward with per-rank weights 3 vs 1 excluding the previous rank, preserving the real prefix, lengths and mask. Draw in sorted digit-value order then natural panel and clock order. Use Python Random with integer SHA256 of W476|plant|case (zero-based, Batch 23 convention). Count detections by the full omnibus rule, also report selected digit. Require ≥18/24, exact null calibration and replay for a conclusive test. A miss with passing controls is NOTHING, failed controls UNCLEAR, a pass with controls SIGNAL only for this association. No plaintext or key test.

### Follow-up 1 — fixed before replay and enlarged controls

The registered maximum was negative. To separate operational power from a mismatch between random frame assignments and fixed lengths, keep all three physical digits and the identical mask. Add two restricted exact references for the same maximum, conditioning on side and W452's first split jointly (72 assignments), or permuting the four E/W number pairs as blocks with E5 fixed (24). Tabulate attainable tails and exact null rejection fractions including ties. These are sensitivity checks, with no rescue of primary significance. Evaluate the same menu on distances predicted by sample size alone under independent uniform ranks (exact expected squared JS via binomial marginal sums, then square root), reporting sign and correlation with observed distances as diagnostics.

For replication use fresh 256 cases per digit at 3:1, plus 256 packets with one common 3:1 subset and 256 uniform, all fixed designs with no adjacent repeats. Add 128 cases per digit with disjoint windows using independent preferred subsets for each digit value in each window at 3:1, and 128 each at 9:1 stable, to distinguish persistence and strength. Random seeds as above, arm stable3, common, uniform, switch3, stable9 respectively, case 3*j+d on digit arms and j on nulls. For switch3 sample both subset tables before panel draws. Report detection, digit localization, individual tails and Wilson 95% intervals. No regrading. Treat >10% null hits as a warning on the fixed design. Compare all results to 75% power.

### Follow-up 2 — fixed before running

Test a persistent histogram shift with a sample-size correction. For each panel pair use the dot product of early and late frequency differences, an estimate of squared distance for stationary distributions with independent windows. It can be negative. Compare mean between minus within on this single cross-window measure and separately use the original minimum of two contrasts on root JS minus its sample-size baseline above. Repeat both exact menus on Eye and every Follow-up 1 packet. Positive and both tails ≤.025 for a secondary lead (Bonferroni two methods), ≥75% detections in each stable3 digit and ≤10% null rates required, with independent Eye replay. Otherwise diagnostic only. This does not replace W476's qualification rule. The cross product specifically tests persistence of the same shift, which a switch control need not exhibit.

### Follow-up 3 — fixed before likelihood calculations

Low stable3 detection raises a sharper question. Even with the correct digit supplied, can a size-.05 test reliably distinguish *shared* preference sets from equally biased panels with independent preferences? This alternative null keeps the overdispersion within each panel, unlike uniform or globally biased packets. Treat body 23 as fixed, then use only the unmasked post-23 cells. Test the exact 41-favored 3:1 no-double law, integrating all subsets by polynomial coefficients, without selecting a rank set or fitting a key. Pool both windows for this power ceiling, allowing an oracle to exploit the full retained sequence. For masked gaps replace the first unmasked transition by its stationary probability and bound the error uniformly by Markov contraction. Verify against small exhaustive subset and gap sums and independent full-size log-domain calculations.

Use 4096 fresh plants per digit (arm ceiling, k=3*j+d) to bound power against independent panels. For likelihood ratio L of shared to independent, every size-.05 test has power ≤ .05t + E_shared[max(0,1−t/L)] for each t in {0.25,0.5,1,2,3,4,6,8,10,12}. Use simultaneous one-sided Hoeffding bounds at 99% over all 30 comparisons, inflating L for the gap approximation. A bound below .75 identifies a limitation of that observation design versus this null, independent of the JS choice. No assertion about tests against easier nulls. Repeat on 1024 independent-panel nulls (arm independent, k=j with subset per panel then panel draws), checking reciprocal likelihood consistency via bounded overlap integrals and reporting fixed threshold hit rates descriptively.

As a diagnostic compare the integrated log likelihood ratio as a fourth score on all 3 frame partitions, both exact permutation references, Eye, stable3, common, uniform and the first 256 independent cases. Use maximum and inclusive ties as before. No new SIGNAL or qualification from this pooled alternative. Calibrate with the original 75% and 10% benchmarks. Check that the independent and common controls address different nulls. Stop if both the primary and these design-specific checks resolve the power question or leave no distinct test of the stated prediction.

### Follow-up 4 — fixed before sample-size study

Distinguish assay failure from insufficient data for a fixed-frame effect. Use synthetic data only. (i) For the supplied-digit model comparison, validate L>4 on 2048 fresh packets per true digit and 4096 independent nulls (arms confirm, independent2 with case indices as for ceiling, independent). The threshold was selected using the earlier simulation, not these draws. Require one-sided binomial tests of size <.05 and power >.75, Bonferroni .01/6. Verify through a second binomial recurrence. (ii) Estimate how much data the original JS assay needs. Take 256 fresh coupled sequences per digit, using the original stable 3:1 choices, fix preference sets across 16 independent repeats of all nine tails with the same prefixes, lengths and masks (arm depth, 3*j+d, repeat then panel order). Pool retained counts in each window at 1,2,4,8,16 repeats. Run the exact original selection including both tails at every depth. Compare to 256 matched sequences under independent per-panel preference sets (arm depthnull, k=j). Record first depth with ≥192/256 detections for each digit and ≤25 null hits, plus Wilson intervals. Also score equal-sized windows at the same total retained budget per window (floor of total/9 per panel, discard remainder). Use independent synthetic tails started from clock 23 with the two balanced windows contiguous, same subset law, arms balance and balancenull. Keep these separate from actual-input results. Compare the limiting 3:1 population distributions and probability of tied limiting optima, checking the combinatorial case of perfectly separated groups. These depth checks ask about new independent material, never duplicate observations on Eyes.

(iii) Validate the role of the assignment reference by exact null calibration on the original Eye distances conditional on the panel-specific lengths: restricted permutations preserving both counts exactly. If this gives only identity, report the degeneracy. No exploratory assignment tail here can earn SIGNAL.

### Follow-up 5 — fixed before maximally separated injections

The primary independent subset draws can overlap. Test the most favorable *average* separation of distinct digit values at the same 3:1 per-rank odds. With m distinct values, rank incidence counts sum to 41m. Convexity of choose(count,2) minimizes summed intersections when the counts differ by at most one. Among these tables spread pairwise intersections as evenly as possible. Randomize the value names and rank names per packet. Generate 256 per digit with original lengths and masks and 256 matched nulls per digit by uniformly permuting complete frame rows before generation. Nulls retain ties, designed separation and group sizes. Use SHA arms separated and separatednull, k=3*j+d. Randomize rank names, then value names, then frame rows on nulls, then draw the tails as before. Use the original JS test, both references, plus a diagnostic of how often the planted partition wins. Check raw null rejection and Wilson intervals as before. Require ≥192/256 per digit and ≤25 null hits for adequate sensitivity here only. This brackets the overlap choice without changing the registered outcome. No new Eye comparison.

### Follow-up 6 — fixed before reallocating exposure

The fixed and balanced simulations changed sample size and assignment at once. Separate them by keeping every actual exposure vector intact (length, mask, fixed prefix) and assigning these nine vectors to the fixed frames in random order. For each of 512 paired cases per digit (k=3*j+d) draw one stable3 set per digit value, then panel streams from clock 24 through the longest body, cutting and masking each stream to its assigned exposure. Use three layouts, identity, side-preserving and unrestricted. Draw the side mapping by shuffling even then odd indices, and shuffle all nine for the unrestricted mapping. Use the same stream of proposal indices per frame for all layouts, rejecting previous ranks using each assigned prefix. Use arm allocation. Run 512 corresponding independent-panel nulls (allocationnull, k=j). Record raw JS joint detections, Wilson intervals and paired changes, with the same full and side references, no significance credit. Also enumerate the length-only distance expectation over the two orbits to locate the fixed design. This last control separates a poor pairing of frame groups with sample sizes from lack of sample budget. End after this decomposition and independent checks. All original and follow-up rules stay fixed.

## What was run

Scripts live in `scripts/work/W476/`, compact JSON in `results/work/W476/`. Python 3.9.6 standard library and local Apple Clang, one thread per process, at most two at once. Run from repository root. No package install. The compiler launcher warned about a denied external cache write on the first build. Direct compiler paths below keep build files local.

```sh
export PYTHONDONTWRITEBYTECODE=1
mkdir -p generated/work_W476 results/work/W476
export TMPDIR="$PWD/generated/work_W476"
for name in engine likelihood
do
  /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O3 -dynamiclib -fno-modules scripts/work/W476/$name.cpp -o generated/work_W476/$name.dylib
done
for name in inputs test_frame replay_frame follow check_follow likelihood check_lr confirm exact_lr depth check_depth separation allocation check_controls
do
  python3 scripts/work/W476/$name.py || exit 1
done
```

Elapsed seconds per script, with concurrent runs overlapping. The primary took 279.5 s and direct replay 8.3 s. Caching repeated pair masks cut a verification run to 31.4 s with every non-time field identical. Follow-ups 1–2 took 24.5 s plus 6.5 s replay. Likelihood calculations took 40.3 s, checks 13.8 s, confirmation 21.9 s and integer replay 209.1 s. The depth study took 87.4 s plus 195.9 s replay. Separation and allocation took 10.7 and 37.3 s, with another 99.6 s for the combined control replay.

All random streams use the SHA-256 digest of `W476|arm|case` as a big-endian integer. Indices in scripts start at zero. Digit numbers below start at one. Exact permutation tests include the identity and permute the frame row as a unit. The faster C++ scorer precomputes the 2,205 distinct within-pair masks but counts every assignment with its multiplicity. There were 1,962 distinct observed omnibus scores in the unrestricted orbit. An initial assertion conflated these quantities and was corrected before the enlarged simulations. An early replay launch had to wait for the primary file.

## Results

### Frame and retained cells

All 1,036 raw trigrams agree by position, physical orientation, digits and numeric value across the two carriers and the reconstruction from rows. Each first triangle uses upper columns 0 and 1 followed by lower column 0. Removing its value leaves 1,027 cells. Body clock 0 is 66 (231 in base five) in every panel. The A mask leaves 201 early and 247 late observations.

| Panel | c0 | digits | body length | early | late |
|---|---:|:---:|---:|---:|---:|
| E1 | 50 | 200 | 98 | 28 | 21 |
| W1 | 80 | 310 | 102 | 7 | 16 |
| E2 | 36 | 121 | 117 | 9 | 24 |
| W2 | 76 | 301 | 101 | 36 | 41 |
| E3 | 63 | 223 | 136 | 36 | 48 |
| W3 | 34 | 114 | 123 | 36 | 63 |
| E4 | 27 | 102 | 118 | 32 | 11 |
| W4 | 77 | 302 | 119 | 9 | 10 |
| E5 | 33 | 113 | 113 | 8 | 13 |

### Registered contrast

| Selector | Within / between pairs | Early | Late | Minimum |
|---|---:|---:|---:|---:|
| Digit 1 | 10 / 26 | +.029007 | −.009367 | −.009367 |
| Digit 2 | 10 / 26 | +.011648 | −.030109 | −.030109 |
| Digit 3 | 4 / 32 | −.049085 | −.018011 | −.049085 |
| Whole c0 | 0 / 36 | ineligible | | |
| Body 66 (audit only) | 36 / 0 | invariant | | |

All three eligible partitions miss positive transfer. The omnibus maximum is −.009367. Inclusive upper counts for the full selection follow. The final column is how many assignments would flag using just the indicated reference and positivity under a uniform draw from its own orbit.

| Frame assignments | At least observed | p | Smallest possible tail count on these data | Single-reference flags |
|---|---:|---:|---:|---:|
| Unrestricted | 303097 / 362880 | .83525 | 576 | 17910 |
| Within side | 2375 / 2880 | .82465 | 12 | 142 |
| Within side and fork | 62 / 72 | .86111 | 2 | 2 |
| E/W blocks | 19 / 24 | .79167 | 1 | 1 |

Under uniform assignment, ranking each score by the entire mass at or above it makes the fraction at p≤a at most a. A fixed within-side relabeling preserved both assignment counters. The replay reconstructed CSV histograms, summed the two KL terms directly, then mapped panels to original frame pairs in the opposite direction. Maximum distance error 2.23×10⁻¹⁵, maximum contrast error 1.00×10⁻¹⁵ or less. All 50 primary tail counts agree exactly across the Eye packet and 24 controls. The compiled scorer agrees on the controls as well.

**0/24 detections** against 18 required. The true digit won the maximum in 8/8, 7/8 and 4/8 respectively. One case cleared the unrestricted reference alone. Choosing the right column from three and detecting an association among thousands of assignments are quite different tasks. No decryption, candidate text or recovery run occurred.

### Follow-ups 1–2. Sample size and alternative contrasts

Each panel supplies only 7–36 early and 10–63 late draws on an 83-rank chart. Sparse histograms often miss the same ranks even under identical population frequencies. For samples n and m, take independent X and Y with binomial parameters (n,1/83), (m,1/83). The baseline is the square root of 83 times the expected one-rank contribution to JS divergence from X/n and Y/m. This gives RMS distance under independent uniform draws, a diagnostic approximation for the no-double process. The correlations of these 36 predictions with actual distances are .669 early and .791 late. No independence of pairs is assumed.

Length alone gives digit minima −.01167, −.01691 and −.02251, with upper counts 354914/362880 and 2797/2880. Conditioning on both sample counts exactly leaves just one assignment. Frame values could be assigned by panel number or share opening dependencies. Exact ranks have a uniform-assignment interpretation, and the data provide no guarantee of such assignment. In particular, stability under side restriction cannot remove all sample-size effects.

| Diagnostic | Eye maximum | Digit | Unrestricted count / 362880 | Side count / 2880 |
|---|---:|---:|---:|---:|
| Cross-window dot product | .005711 | 3 | 104742 | 629 |
| JS minus length baseline | .002299 | 1 | 177089 | 1502 |

Neither meets .025. Independent entropy and direct frequency replays agreed on all four assignment counts for each score. Each entry below gives joint detections by planted digit 1/2/3, or a single count on nulls.

| Law | Cases per digit or null | JS | Cross-window | Centered JS |
|---|---:|---:|---:|---:|
| 3:1 stable | 256 | 4 / 12 / 9 | 4 / 12 / 32 | 12 / 34 / 45 |
| 3:1 changing at 60 | 128 | 6 / 10 / 4 | 0 / 5 / 3 | 12 / 17 / 22 |
| 9:1 stable | 128 | 64 / 100 / 49 | 56 / 57 / 65 | 81 / 95 / 89 |
| Uniform | 256 | 0 | 1 | 8 |
| Common subset | 256 | 0 | 8 | 2 |

For stable 3:1 JS, unrestricted hits were 5/14/11, side hits 5/16/11. All 25 joint hits chose the injected column. Wilson 95% intervals for joint detection rates are 0.6–3.9%, 2.7–8.0% and 1.9–6.5%. Individual flags, localization and intervals for every cell are in `follow.json`. Changing subsets removes the persistent direction tested by the dot product. The two diagnostic methods also miss the power target.

### Follow-ups 3–4. How much could a test with the correct digit supplied recover?

The following calculation is specific to the **synthetic** sharing law. The comparator gives each panel an independent random subset of the same size, with the same bias, lengths and no-double constraint. A known digit groups panels as 4+3+2, 4+3+2 or 2+2+2+2+1. The last grouping offers only four same-value pairs.

For any fixed subset, write w as 3 on favored ranks and 1 elsewhere, with sum 165. A transition from i to a different j has probability wⱼ/(165−wᵢ). By detailed balance the stationary mass is wᵢ(165−wᵢ)/26814. Across a masked gap the next observation is at least 26 steps away. Two transition rows have total variation distance at most 3/162 (the larger excluded mass as a fraction of the available mass). Thus replacing the gap transition by stationarity costs at most (3/162)^26 in absolute probability per gap. Divide by the minimum stationary mass 164/26814 and combine at most 18 gaps in numerator and denominator. Even allowing product terms, the LR relative error is below 10⁻⁴⁰. The controls retain the original mask as fixed, with no conditioning on how the atlas arose.

Each observation contributes a factor 3 to its rank's favored/unfavored ratio, each contiguous departure a factor 164/162 to its source, and a stationary restart another 162/164 to its arriving rank. Multiply these factors by rank across all panels of a proposed group. For the resulting 83 ratios rᵢ, take the coefficient of z⁴¹ in ∏(1+rᵢ z) divided by choose(83,41). Common terms cancel when dividing the product of group coefficients by the product of individual-panel coefficients. This gives L without estimating any subset.

For any test function φ in [0,1] with independent-panel expectation at most .05, E_shared[φ] = t E_independent[φ] + E_shared[φ(1−t/L)] ≤ .05t + E_shared[(1−t/L)₊]. Add √(log(3000)/8192) = .031263 rounded up to bound the latter mean simultaneously over 30 comparisons with 99% confidence under independent simulation draws.

| Digit | Best grid upper bound (clip at 1) | Fresh L>4 hits / 2048 | Independent hits / 4096 |
|---|---:|---:|---:|
| 1 | .99706 | 1850 | 64 |
| 2 | 1 | 1856 | 63 |
| 3 | .67016 | 1289 | 187 |

At t=4 for digit 3, integer polynomial replay on all 4096 fresh bound cases gives mean upper contribution .438892688 and power bound .670155122. This limits even a test supplied with the third digit under these two specified distributions. It does not impose a deterministic cap on a run of 24 controls. The overlap identity E_shared[min(1,1/L)] = E_independent[min(1,L)] gave paired estimates .084/.084, .075/.086 and .319/.315. Tiny exact tests include 6,174 gap checks. Log-domain full-size replay differed by less than 2×10⁻¹³ and reproduced both Eye ranks. The integer replay also regenerated all 10,240 threshold packets and matched every reported hit count. Both size and power conditions pass for digits 1 and 2 (all four one-sided p below 10⁻³⁰), neither for digit 3. This supplied-digit comparison has no automatic protection against other nulls or selecting a digit after observation.

Pooling the two windows for a diagnostic permutation test gives Eye log ratios −.6543, −2.9737 and +.2345, ranks 125134/362880 and 904/2880. Stable3 hits 168/191/118 per 256, uniform/common/independent hits 20/3/18 per 256. The uniform and independent rates exceed nominal .05 at this fixed layout. None of these diagnostics qualifies the registered screen.

### Follow-up 4. Replication depth

Each entry is a count out of 256. The balanced version uses 22 early and 27 late cells per panel (198 and 243 total). Repeats use fresh independent tails with fixed preference sets. The population column uses the limiting stationary masses directly, without sampling noise.

| Design | 1× | 2× | 4× | 8× | 16× | Population |
|---|---:|---:|---:|---:|---:|---:|
| Actual exposure, digit 1 | 3 | 3 | 20 | 138 | 255 | 256 |
| Actual exposure, digit 2 | 12 | 21 | 67 | 223 | 256 | 256 |
| Actual exposure, digit 3 | 9 | 3 | 14 | 126 | 256 | 256 |
| Actual exposure, independent | 0 | 0 | 0 | 0 | 0 | 14 |
| Balanced, digit 1 | 83 | 207 | 254 | 256 | 256 | 256 |
| Balanced, digit 2 | 67 | 198 | 255 | 256 | 256 | 256 |
| Balanced, digit 3 | 81 | 196 | 254 | 256 | 256 | 256 |
| Balanced, independent | 8 | 11 | 11 | 7 | 11 | 14 |

First observed 75% crossings on this grid are 16×, 8×, 16× versus 2× throughout. The balanced 2× Wilson intervals are 75.6–85.2%, 71.8–82.0%, 71.2–81.6%, so crossings are estimates. No sampled population maximum tied across columns. With zero within and unit between distances, the full menu gives inclusive counts 576/576/384 unrestricted and 72/16/12 within side. The first two share the same size pattern and each contributes 4!3!2! perfect assignments. The third contributes 4!·2⁴. Exact tail granularity therefore allows strong effects. An independent implementation regenerated all 10,240 finite-depth packets and checked joint detections using direct KL sums and unions of inverse-assignment bitsets.

### Follow-ups 5–6. Overlap and assignment

The three-value design gives pair intersections 13,13,14. The five-value design gives nine intersections of 16 and one of 17. They minimize the sum of intersections across distinct values at the fixed 41-rank size. This optimizes average subset separation, without optimizing over observed panels. True digits won 235/237/147 times per 256, but joint detections were only 8/32/12. Each of the three randomized-frame controls gave 0/256. Even deliberately well-separated subsets fail to make this a sensitive test here.

Retaining the nine original exposure profiles but changing their allocation produced the following joint hits per 512, with paired gains and losses relative to fixed assignment in parentheses.

| Source | Fixed | Reassigned within side | Reassigned freely |
|---|---:|---:|---:|
| Digit 1 | 4 | 54 (+52, −2) | 56 (+54, −2) |
| Digit 2 | 23 | 93 (+85, −15) | 81 (+74, −16) |
| Digit 3 | 10 | 88 (+85, −7) | 98 (+97, −9) |
| Independent | 0 | 17 (+17, 0) | 22 (+22, 0) |

The fixed assignment is unfavorable in addition to the loss from sparse samples. All three unrestricted reallocation rates still fall below 20%. The paired control moves mask geometry and prefix along with size, so it cannot apportion their individual effects. The bitset replay checked the joint JS decisions in aggregate for every arm of Follow-ups 1, 5 and 6 (9,728 packets). Compact files include Wilson intervals and individual-reference flags, in unrestricted, side, fork-with-side and block order where available.

## Limits

UNCLEAR follows from the failed control threshold. The negative observed maximum describes this histogram comparison on these two masked windows. It cannot rule out a writing mode, an effect confined to the masked spans, a digit-dependent transition rule preserving marginals, or a whole-frame mechanism with no replicated values. The simulation upper bound concerns only the specified sharing and independent-panel laws. Synthetic repeats, balanced layouts and the supplied-digit calculations do not supply any new Eye data.

## Next

No further test of this registered prediction on the same nine panels is recommended. Both assignment spaces are exhausted, the effect fails transfer, and fresh simulations isolated poor sensitivity even under favorable separation. More permutations or more synthetic replicas cannot add independent samples to the actual panels. A different prediction or new panel material would change the question.

WORK_SUMMARY id=W476 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=21
