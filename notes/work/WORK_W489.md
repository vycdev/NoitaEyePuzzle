# W489 — Calibrate the 41-token entropy estimate on independent verse (Codex worker, GPT-6, 2026-12-12 03:03:18–03:18:45 UTC)

## Result
At 1,027 retained tokens the median deck-only length fell from 312.6 to 199.6 in English and from 200.3 to 153.7 in Finnish. Both median shifts exceed 10%. Neither central 90% interval spans a factor of two.
Miller–Madow still left the median 28.1% and 15.5% low. Sparse counts across 1,681 possible word pairs explain much of the discrepancy.
The finite-population calculator and synthetic controls quantify this error. Even the best constant bit adjustment cannot bring 90% of these windows within 10% of their reference lengths.
These are filtered Kalevala measurements. They give no evidence for a word cipher on the Eyes and leave the unfiltered word-cap result closed.

## Test as fixed before running

I2249-7 in notes/IDEAS.md and CHECK_2249 suggests a 0.2–0.8 bit deficit. Targeted searches of the ledger and research map found the step 786/789 filtered comparison and warning about finite-book estimation, no split-verse calibration. WORD_CAP_REDTEAM_20261101 calls marginal entropy H0 and **conditional** entropy H1. Use that convention, with a parallel marginal analysis since the requested binomial calculation applies directly to one-word counts.

* Pin PG5186 and PG7000 under data/reference_texts to step 789 BOOK metadata. Reproduce historical normalized SHA256, total, retention, IC, H0 and H1 (within 1e-10) on Gutenberg body including nonverse. NFC uppercase, maximal A–Z (FI also ÄÖÅ) runs, casefold for ranking. For K use W363 runes I–L excluding headings, EN titles and separately labelled epilogue, retaining raw codepoint and unfiltered verse word offsets. Rank by descending count, ties by earliest token. Freeze 41 on I–XXV alone (primary), separately use the exact historical whole-book 41 (sensitivity). Drop others and concatenate XXVI–L in order including rune seams. Save offsets, mass lost and first-through-last original spans. No Eye data, answer, key fitting or unfiltered cap retest.
* For EN then FI, split then historical, n=110,300,1027 in order, Python Random(20261203489) single stream. First 1000 uniform valid starts with replacement then 1000 independent sequences of n uniform held retained indices with replacement. Estimate H0 and H1=H(pair)−H(predecessor), all n−1 overlapping edges. Miller–Madow adds (observed types−1)/(2 n ln 2) to H0, (observed edges−observed predecessor types)/(2 (n−1) ln 2) to H1. No clipping. Reference full held empirical H0 and H1 for verse, H0 for both under iid. Also report iid relative to held H1 to expose order loss. Errors signed estimate minus reference, in bits per retained token.
* Map each estimate and reference by L=413.899300670/(log2(41)−H). Flag denominator ≤0 as undefined, count separately, give finite quantiles (linear interpolation). At n=1027 call each cell material if |median L / reference L − 1| ≥ .10 or p95/p05 ≥ 2. Primary claim concerns split contiguous plug-in H1 separately per language. Report both, no pooled selection or significance claim. Short windows and other cells diagnose sensitivity. 2 editions × 2 vocabularies × 3 sizes × 2 draws × 2 orders × 2 estimators = 96 cells. Control or replay failure leaves affected result unclear.
* Independently replay counts via occupancy histograms, compare iid means with exact binomial expectation for H0 and an overlapping-pair calculation for H1 (check within six Monte Carlo standard errors). Check tiny enumeration, first-tie, boundary and undefined cases. Public evidence only. The deck-only arithmetic differs from step 789's multi-field prices.

Boundary clarification before draws. Remove the nonverse BOOK II line before XXV from K only. Use W363 for a separate boundary check, adapting its Unicode alphabet to the step 789 pins.

### Follow-up A — All starts and a fixed-count order control (fixed before running)

The contiguous curves and iid biases differ. The primary draws reuse starts, especially in FI. Enumerate every valid 1027 start for each of the four held streams, without wrapping. Apply the same materiality criterion to the full finite population of starts. Compute the exact expectation of plug-in H1 under uniform permutations **of each window's own histogram**, and also the full held histogram. Validate by tiny exhaustive permutations and one independent seeded shuffle per start (mean within 6 standard errors of paired residuals). No tail test or choice of best start. In bits decompose the mean deficit into four signed terms

    full H1 − mean window H1
    = (full H1 − shuffled full H1)
    + (shuffled full H1 − iid expected window H1)
    + (iid expected window H1 − mean shuffled local H1)
    + mean(shuffled local H1 − window H1).

This separates the full-stream order effect, iid length penalty relative to the finite shuffled reference, changed histogram sampling and local order. Report raw terms without interpreting them as independent causes. Compare all-start results to starts at multiples of 1027 as a nonoverlap check. For a second implementation check every rolling window against occupancy formulas using prefix counts or direct arrays. No replacement of primary draws.

### Follow-up B — Finite reference and length calibration on known sources (fixed before running)

A 4,209-token FI reference may have substantial conditional estimation bias of its own. Use split vocabularies and I–XXV training sequences only to define two synthetic stationary first-order sources per language. Close the training sequence cyclically solely to equalize row and column margins. Use observed counts and the alternative of adding 0.5 to each ordered pair. Sample from the exact stationary marginal, then row transitions. This brackets zero versus positive mass on unseen edges, without assuming these laws generated K. For 1000 independent trajectories per source, take nested prefixes of 110, 300, 1027, 2054, 4108, 8216, 16432, 32864 and the actual held retained length. Compare both estimators with known H0 and conditional rate. Report first grid point ≥1027 from which the original median and spread materiality flags stay off through 32864, or none. Exclude the extra held point from grid selection. Also report fraction within ±10% of known L, counting undefined as misses. Validate stationary identity, independent direct path recounts and aggregate true transition log loss against entropy within six trajectory SE. Secondary sensitivity only, no chosen law or extrapolation to a true verse rate.

### Follow-up C — Preserve the held pairs, then preserve passages (fixed before running)

A shuffling control erases real dependence. Instead condition on the **observed** held pair and predecessor histograms. For all four projections at each of the three lengths calculate the exact expected H1 and corrected H1 of a simple random sample of n−1 distinct directed edge positions, with no attempt to make them a path. Separately compute the same for H0 with n tokens. Marginal occupancies are hypergeometric. Compare the resulting bias with the all-start contiguous mean, giving the residual from contiguous sampling. Validate with 1000 uniform subsets per cell and tiny enumeration. No independence of adjacent real edges is assumed. The finite-population means in bits are additive, the price ratios are not.

At 1027 also draw 1000 uniform placements of nine disjoint contiguous pieces of sizes 98,102,117,101,136,123,118,119,113 per projection in that order. Pool counts, omitting joins. Compare with (i) one random 1027-token window cut at the same boundaries and (ii) samples of 1018 distinct held edges. Apply original materiality thresholds to each. Check the pooled estimator independently by row-weighted entropy and audit all piece gaps. This tests whether changing passage locality or losing eight edges can account for the original effect. Geometry only, no Eye content or assumptions about shared openings.

### Follow-up D — Disjoint reference and rune boundaries (fixed before running)

For every 1027 start, remove those tokens and every incident edge from the held reference. Do not bridge the gap. In both the sample and complement omit all rune seam edges. Use each complement's plug-in reference for plug-in and MM sample estimates. Report the distribution of **paired** L ratios, median shift and factor rule as before. Contrast against omitting just seam edges with a fixed full reference. Also count retained transitions actually adjacent in the original verse within a rune, as a check on what the phrase “adjacent token” means. Validate complements and seam handling by independently reconstructing disjoint pieces at 51 evenly spaced starts per projection, including endpoints, and auditing token and edge conservation everywhere. No claim of independent replicates.

### Follow-up E — Does a first-half calibration transfer? (fixed before running)

For each edition train the top 41 and a separate additive **mean bit error** for each estimator on all 1027 windows of runes I–XXV against that half's empirical reference. Subtract it from each corresponding estimate on XXVI–L. Use the same rule with the other 49 cyclic placements of a 25-rune training half and its next 25 held runes, refitting all training quantities each time. Keep runes in cyclic sequence, including the single artificial L/I join when interior. Never wrap individual windows within a half. These are highly overlapping sensitivity checks, no new independent validation. Evaluate full populations, no calibration chosen by performance. For each estimator and language call the adjustment portable within K only if in **all 50** placements both original materiality flags stay off, all estimates are finite, and at least 90% of estimates are within ±10% of the held reference length. Report the first placement separately and number passing. This is diagnostic after seeing the primary outcome. Independently validate the training mean with interval-weighted occupancy contributions from occurrence positions and cross-check primary held results against A.

### Follow-up F — Hindsight limit for any additive correction (fixed before running)

For each of the four held projections and each 1027 estimator use all starts, comparing with the fixed held reference. Upper-bound coverage of ±10% of L over **all real constants** added to an estimate in bits. Transform each window's tolerance into a closed interval of offsets and find maximum depth, inclusive of ties. Independently replay as the maximum count in a sliding interval of entropy values with the corresponding fixed width. Check witness offsets directly in the nonlinear price formula and brute-force tiny ties and boundaries. If maximum coverage is under 90%, a more precise constant cannot satisfy E's per-window requirement on that population. This is an oracle bound, no usable offset chosen on validation data.
Also invert this bound using the shortest span covering ceil(0.90 × starts) estimates to find the smallest possible symmetric price tolerance for 90% coverage.

## What was run

Run from the repository root with the preinstalled environment. The system Python on PATH lacked NumPy. The successful run used Python 3.12.15, NumPy 2.5.4 and SciPy 1.18.1, with no installation.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for name in calibrate replay order known pairs disjoint transfer bound verify
do
  ~/eyeloop/venv/bin/python -B "scripts/work/W489/$name.py" || exit 1
done
```

The first eight successful scripts took approximately 15.6, 17.5, 17.7, 48.1, 43.3, 23.5, 61.1 and 3.8 seconds wall respectively, some overlapping. Verification took under a second. Follow-ups A, B and C use NumPy default_rng with primary seed plus 1, 2 and 3 respectively in the listed language/vocabulary order. B omits historical vocabularies and uses unsmoothed then smoothed. C draws word then edge subsets in increasing n, then bars, cut start and edge subset per packet. D–F are deterministic.

All compact files live in `results/work/W489/`. The four TSVs link every retained token to its vocabulary index, zero-based full verse token index, one-based rune and half-open original Unicode codepoint offsets including CRLF. Each vocabulary is in `calibration.json`. In `generated/work_W489/`, each sampled window TSV records retained start, original word and character bounds, first and last rune. Each idx file stores 1000 × n little-endian uint16 held indices. Each est file stores 2000 × 4 little-endian float64 values, contiguous then iid, columns H0, H0 MM, H1, H1 MM. The 36 bulk files have size and SHA256 pins in `bulk_manifest.json`.

Implementation checks caught the English contents-page epilogue in the independent parser and a collision between the W363 and W489 replay module names in the follow-ups. Restricted the end marker to after rune L and restored the import path after loading W363. Replaced slow hypergeometric probability evaluation in A with normalized log binomial coefficients. All affected calculations ran from the beginning with unchanged rules.

## Results

### Representation and mass

Whole Gutenberg bodies reproduce both step 789 normalized hashes and both 41-token summaries. EN retains 56,205/142,918 with H0/H1 4.433914/4.096497 and IC .090673116. FI retains 8,971/68,501 with 5.132672/3.580519 and IC .034882174. The two vocabularies share 38 entries in EN and 37 in FI. “Historical” below changes only the vocabulary used on the same held verse.

|Held projection|Kept / words|Lost|H0|H1|H1 reference L|Original words p05 / median / p95 at 1027|Median raw characters|
|---|---:|---:|---:|---:|---:|---:|---:|
|EN split|22,072 / 56,075|60.64%|4.40319|4.03341|312.58|2,495 / 2,605.5 / 2,726|15,422|
|EN historical|22,125 / 56,075|60.54%|4.41013|4.03923|313.96|2,503 / 2,580 / 2,711.1|15,342|
|FI split|4,209 / 31,560|86.66%|5.07821|3.29138|200.32|5,984 / 7,874 / 9,451.1|70,889|
|FI historical|4,447 / 31,560|85.91%|5.13632|3.33306|204.45|5,830.85 / 7,508.5 / 8,704.15|67,363|

### Draws and nonlinear price

Each entry gives mean signed H1 error in bits, plug-in / Miller–Madow. The iid column uses its own true conditional entropy, the held marginal. 12,000 contiguous and 12,000 iid sequences yield 96,000 estimates.

|Projection|n|Contiguous|iid|
|---|---:|---:|---:|
|EN split|110|−2.055 / −1.743|−2.309 / −1.949|
||300|−1.414 / −1.112|−1.551 / −1.184|
||1027|−.756 / −.523|−.794 / −.510|
|EN historical|110|−2.065 / −1.753|−2.321 / −1.957|
||300|−1.424 / −1.121|−1.560 / −1.192|
||1027|−.754 / −.519|−.795 / −.507|
|FI split|110|−1.886 / −1.598|−3.224 / −2.777|
||300|−1.271 / −.973|−2.159 / −1.644|
||1027|−.615 / −.373|−1.026 / −.600|
|FI historical|110|−1.957 / −1.672|−3.330 / −2.883|
||300|−1.335 / −1.040|−2.244 / −1.721|
||1027|−.644 / −.399|−1.073 / −.631|

|1027 contiguous H1|Plug-in L p05 / median / p95|Shift|Factor|MM L p05 / median / p95|Shift|Factor|
|---|---:|---:|---:|---:|---:|---:|
|EN split|177.4 / 199.6 / 223.3|−36.13%|1.259|193.0 / 224.7 / 262.4|−28.11%|1.360|
|EN historical|178.4 / 200.1 / 223.7|−36.27%|1.254|193.8 / 225.5 / 262.5|−28.19%|1.355|
|FI split|138.9 / 153.7 / 177.1|−23.25%|1.275|149.6 / 169.2 / 199.8|−15.54%|1.335|
|FI historical|137.2 / 153.9 / 179.2|−24.72%|1.306|147.9 / 170.0 / 202.1|−16.87%|1.367|

The predicted 0.2–0.8 bit deficit fits both **conditional** plug-in means at 1027. In contrast the split **marginal** plug-in means are only .121 and .143 bits low. Even these cut median L by 11.30% and 32.69%, because FI's marginal denominator is just .2793 bits. Marginal MM shifts are −9.04% and −27.92%. Split iid H0 errors are −.0302 and −.0284, down to −.0021 and −.0004 with MM. Split iid H1 plug-in median prices shift −45.43% and −78.59% against iid truth. Comparing those iid estimates directly with verse H1 instead gives −.425 and **+.761** bits of mean error. Randomization removes much more conditional structure in FI.

Only two nonpositive denominators occurred, both FI historical iid H0 MM at n=110. Every 1027 estimate was finite. All quantiles, signed errors, references, iid-versus-verse rows, length ratios and undefined counts are in `calibration.json`. Flags at lengths other than 1027 are descriptive only. No plaintext outputs were produced.

### Independent replay

`replay.json` uses occupancy counts f(k) to compute log2 n − Σ f(k) k log2(k) / n. Independent source parsing, all ranked vocabularies, offsets, span reconstructions, sampled indices and price decisions agree. Maximum entropy difference across draws was 2.67 × 10⁻¹⁵ bits or less. Repricing used log2(83!) independently.

For each iid probability p the exact marginal expectation sums −(k/n) log2(k/n) against Binomial(n,p), and MM uses 1−(1−p)^n for expected presence. Predecessors use n−1. A binomial over overlapping pairs would be wrong. For a fixed ordered pair with token probabilities a,b and equality indicator s, the probability generating function for its count satisfies F₀=F₁=1 and

    Fₘ = [1 + sa(z−1)] Fₘ₋₁ − a(s−b)(z−1) Fₘ₋₂.

This follows from tracking whether the last token was the first member of the pair. Evaluating at n roots of unity and inverting gives all coefficients through degree n−1 without aliasing. Exact finite sums evaluated in floating point agree with exhaustive binary and ternary strings at lengths 2–8 within 1.33 × 10⁻¹⁴ bits. Maximum iid sample deviation was 3.084 SE across 48 comparisons. For split EN/FI at 1027, expected plug-in H0 is 4.37462/5.04975 and expected plug-in H1 is 3.60912/4.05085.

### Follow-up A results — Order

All 21,046 / 21,099 / 3,183 / 3,421 valid starts in table order reproduce plug-in H1 shifts of −36.14%, −36.30%, −23.05%, −24.80%. Taking only 21 / 21 / 4 / 4 disjoint starts gives −36.21%, −36.49%, −22.15%, −21.75%. For split EN/FI the four signed terms in the frozen decomposition are

|Language|Full order|Length|Local counts|Local order|Sum, bits|
|---|---:|---:|---:|---:|---:|
|EN|−.3133|.7376|.0212|.3074|.7529|
|FI|−1.4889|.7294|.0304|1.3373|.6082|

For a random ordering of n items with A copies of one type and B of another, the unequal-type transition count has Hypergeom(n,A,B) law. Its expected binomial coefficient of order k is C(A,k) C(B,k) / C(n,k), by joining k disjoint labelled pairs. For equal types the law is Hypergeom(n,A−1,A) for A positive, by counting runs of the A copies occupying gaps among other tokens. The predecessor histogram loses one random final token. These marginal laws suffice by linearity. In `order.json` all 161 tiny histograms agree with enumeration within 6 × 10⁻¹⁶ bits. All-start rolling and direct occupancy estimates agree within 9 × 10⁻¹⁴. The four shuffled means are within 1.93 SE.

### Follow-up B results — Known rates

`known.json` covers 4,000 synthetic trajectories and 36,000 prefixes. Each row gives the true conditional entropy, the 1027 median L shifts, and the first tested length after which both materiality conditions stayed off for that estimator. These lengths measure how much source text was needed to **estimate** L under these laws. They are separate from L itself.

|Training chain|H1|Plug-in / MM shift|Plug-in / MM stable from|Plug-in / MM shift at held length|
|---|---:|---:|---:|---:|
|EN counts|4.1081|−35.94% / −25.48%|8216 / 4108|−3.77% / −.63%|
|EN +.5|4.1820|−38.75% / −28.14%|16432 / 4108|−4.61% / −1.01%|
|FI counts|3.5294|−24.12% / −14.79%|4108 / 2054|−8.29% / −2.34%|
|FI +.5|4.0728|−39.83% / −29.16%|16432 / 4108|−18.33% / −8.49%|

All four mean log losses were within 1.78 SE of known H1 and all direct recounts passed. Zero of 4000 plug-in prices at 1027 were within 10% of known L. MM achieved 48 of 1000 on unsmoothed FI and zero elsewhere. The FI held reference can itself be appreciably biased under plausible synthetic laws. This comparison does not estimate its true bias in verse.

### Follow-ups C and D results — Sampling and seams

In `pairs.json`, with 1026 distinct edges drawn from split EN/FI, exact expected plug-in H1 errors are −.6517/−.4702 bits. Contiguity contributes an additional −.1012/−.1381 relative to those means. For MM the two contributions are −.3876/−.2000 and −.1321/−.1664. Marginal H0 has a different pattern. Only −.0273/−.0216 bits come from finite token subsampling and −.0902/−.1230 more from locality. All subset controls agreed within 1.82 SE, tiny enumeration and pooled row entropy within 4 × 10⁻¹⁵ bits.

|1027 median H1 L shifts, plug-in / MM|EN split|FI split|
|---|---:|---:|
|One passage cut into nine|−36.14% / −28.12%|−23.13% / −15.38%|
|Nine dispersed pieces|−34.89% / −25.89%|−20.40% / −11.53%|
|1018 scattered edges|−33.15% / −22.79%|−18.60% / −8.87%|
|Omit rune joins, full reference|−36.11% / −28.07%|−23.04% / −15.30%|
|Omit rune joins, disjoint reference|−35.96% / −27.88%|−20.73% / −12.79%|

Losing eight edges changes little. Dispersing the pieces reduces the effect without eliminating it. Only 6,009/22,047 EN and 1,811/4,184 FI within-rune retained edges were consecutive original words. Removing rune joins and each window from its reference also leaves both historical plug-in shifts material (−36.12%, −22.69%). All 204 audited complements and matching windows in `disjoint.json` agree within 3 × 10⁻¹⁵ bits.

### Follow-ups E and F results — Can a constant repair the price?

Training on the first half adds .8109 EN or .6209 FI bits to plug-in H1. On the second half this leaves median L shifts of +4.86% and +.10%, but only 59.62% and 51.27% of windows within 10%. Across 50 cyclic splits per language, adjusted H1 passes the stricter portability check on 0 EN and 4 FI placements, MM on 0 and 5, and marginal variants on none. The independent interval method counts how many starts each occurrence contributes to each occupancy. Its training means agree within 9 × 10⁻¹⁴ bits (`transfer.json`).

In fact no constant can meet that coverage target here. For reference gap d = log2(41) − Href, acceptable adjusted entropy is in [log2(41) − d/.9, log2(41) − d/1.1]. Subtract each estimate to get its interval of acceptable corrections. Maximum overlap gives the best possible coverage. Equivalently, if w is the shortest entropy span containing 90% of estimates, the minimum symmetric relative price tolerance is w/(d + √(d²+w²)). Both algorithms and direct price witnesses agree (`bound.json`).

|Projection|Best coverage at ±10%, H1 / MM|Smallest tolerance for 90%, H1 / MM|
|---|---:|---:|
|EN split|68.27% / 61.59%|16.61% / 19.82%|
|EN historical|70.51% / 64.15%|15.80% / 18.77%|
|FI split|70.28% / 69.43%|15.02% / 16.25%|
|FI historical|66.50% / 60.86%|16.61% / 17.61%|

## Limits

These are descriptive finite-population results for two translations of the same epic. Overlapping windows, rotated halves and vocabulary variants are dependent. The central 90% ranges describe draws, not confidence intervals. The held source is finite, and adjacent retained words skip most of the text. A stationary first-order chain is only a control. Neither H1 nor the deck-only numerator establishes a cipher's entropy rate, recoverable key bits, uniqueness or recovery feasibility. No Eye inputs, fitted keys, plaintext selections or gate cases were used. No change to step 789's unfiltered census or mathematical cap.

The primary calibration, independent replay and all 36 bulk hashes reproduced byte for byte. The 13 compact files total 1,825,986 bytes, largest 572,165. The staged budget check saw no staged files as requested, so `verify.py` checked the actual outputs directly.

## Next

No further sampling within this menu. Every eligible start at all three lengths was evaluated, the iid means and finite-subset biases were calculated from their count laws, and all constant corrections at 1027 were bounded. This exhausted the useful comparisons early. A claim of generality would require independently selected books outside K or a different estimator, beyond W489.

WORK_SUMMARY id=W489 verdict=TOOL readable=no gate=none eye_data=no minutes=15
