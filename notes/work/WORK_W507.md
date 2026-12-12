# W507 — Test whether short samples separate entropy rate from exponent (Codex worker, GPT-6, 2026-12-12T05:47:07Z–2026-12-12T06:03:52Z UTC)

## Result

Short LZ78 samples admitted rates at least one bit apart in all 1,999 resamples in both English and Finnish. Shuffles did too.
Even the same two rates, 1.25 and 3, passed together in more than 98% of resamples in each language.
With a planted rate of 3 and exponent .07, fixing the rate at zero concentrated the fitted exponent between .02 and .05 in both languages.
Use the profile to flag ambiguity. The extrapolated rate also reversed known source orderings, so it is unreliable as a stand-alone score here.
This synthetic test estimates no Eye entropy and yields no plaintext.

## Test as fixed before running

Protocol started 2026-12-12 05:47:45 UTC. Synthetic only. I2252-17 and F2252-79 in GATHER_2252 motivate profiling the intercept. Targeted searches of notes/IDEAS.md and data/research-map.json for LZ78, the idea ID and entropy rate/exponent found encoder work (IM7-H02, LZ78 + SUB/ADD/DIFF), no matching profile test. W489 calibrates a different, word-based estimator. No Eye carriers, fitted keys or decryption.

* Read W363 pinned PG5186/7000 verse XVII–L, NFC uppercase A–Z plus ÅÄÖ for FI, letters only, remove BOOK II as in W489. Use W424 registration lengths/order and all 36 depths. Random(20261203507), EN then FI, 48 packets each. In panel order draw uniformly among all full window starts wholly inside one rune, rejecting overlap within packet and wrong fork letters after W482 longest prior prefix copy (earliest donor). Across packets reuse allowed. After each packet independently permute each panel's new suffix letters, re-copy inherited cells from shuffled donors and reject wrong forks (restart packet shuffle). This preserves the tree and innovation histograms. Cap 100000 attempts for each window or shuffle. Record offsets, audit lengths, depths and nonoverlap.
* Reset LZ78 at each body and each cut 16,24,32,48,64,80,96. Price a new phrase at pre-insertion dictionary size D including empty, ceil(log2 D)+5 bits. An unfinished known phrase uses its pointer plus five bits once at current D, no empty trailer. Verify entire streams by direct dictionary and trie, reconstruct input. Check tiny exhaustions, exact on-grid curves including boundaries and flat.
* Average bits per letter equally over nine bodies then packets. At each of 101 h=0(.05)5 select b=.01(.01)1 by least squares on the first five odd-packet means (1-based), fitting a=max(0, dot(x,y−h)/dot(x,x)) for x=n^−b. Use smallest b then smallest h for ties within 1e−12 squared error (h first across rows). Score each profiled prediction against the two even-packet means by RMSE. Report h=0, training and held winners, boundaries and full profiles. The held minimum is an oracle comparison, no second validation.
* PCG64(20261203507), EN then FI, 1999 resamples of 24 consecutive odd/even pairs with replacement, same indices for shuffle. Repeat full menu per draw. Success if maximum minus minimum h within .05 bits/letter RMSE of held best is ≥1 in ≥1800 draws **in each verse language**. Also report shuffled rates and h=0 participation. Failure misses this operational criterion only. Broken checks or caps leave affected results unclear. No significance inference from bootstrap frequencies.

### Follow-up A — Independent replay and stronger ambiguity checks

Fixed 2026-12-12 05:49:44 UTC. Rebuild both sources by independent raw regex, replay offsets and tree shuffle, count phrases by greedy substring set, and recompute all primary decisions by normalized projection with direct squared residuals. Require agreement on primary counts, fitted rows and boundaries. Recheck with the harder requirement that one **fixed** pair of rates a bit or more apart works in ≥90% of draws. Report the prespecified 0 and 1.25, 1.25 and 3, and descriptive best pair over all eligible pairs. Also count success when both rates must be within .05 of best on training RMSE as well. Check disconnected profiles and the effect of replacing grid b by continuous minimization on [.01,1] with grid h retained. Keep all comparisons separate from the primary rule.

### Follow-up B — Remove sampling noise entirely

Fixed 2026-12-12 05:49:44 UTC. Use independent uniform iid letters with alphabet sizes 1,2,4,8,16,32 and exact rates log2(q), no tree or body dependence. Compute population mean LZ78 costs by summing probabilities that m completed phrases consume fewer than n letters. Obtain length distributions recursively from first-symbol occupancy in a digital search tree. Verify by exhaustive short strings and independent Monte Carlo at all seven cuts, requiring errors within six Monte Carlo SEs or 1e−10 for constants. Report the same h profile on exact-expectation curves, whether truth survives the .05 band, and the error of the training-selected h. A broad band with no sampling noise isolates a limitation of the design. Rejection of truth demonstrates model error under that source. No claim of a correctly specified power law. Test discrimination on noiseless on-grid power curves separately.

Follow-up B settings before execution. Use exact integer string counts for the recurrence. Exhaust every length through the largest with q^n ≤65536 (cap 12). Monte Carlo 32768 independent 96-letter strings per q in ascending order, PCG64(20261203508), all cuts. For discrimination use h in {0,1.25,3,5}, b in {.01,.07,.2,.5,1}, choose a to give a value of 7 at 16. Require training fit to recover the generating h,b. Report ambiguity even when exact recovery passes.

### Follow-up C — Disjoint verse and every available held length

Fixed before fresh draws. English then Finnish, Random(20261203509) for source and separate Random(20261203510) for nulls. Use odd runes XVII–XLIX for odd packets, even XVIII–L for even packets. Make 48 packets per language as above but reject all source overlap across packets too. Evaluate projected verse, independent innovation shuffles, and the same raw source windows without projection. Preserve identical train/test assignments. Bootstrap 1999 pairs with PCG64(20261203509). Test three designs per arm. First reproduce the primary seven cuts. Second fit every length 16–64 and score 65–98 equally. Third extend held lengths through 136 using all eligible bodies at each length equally weighted within packet. Keep .05 and ≥90% in both languages per design. Report whether 1.25 and 3 pass together. For the third design also test a stronger uniform rule requiring each accepted h to have absolute error within .05 of the individually best profile at **every** held length. Report the two-rate span and distinguish this from RMSE. Summarize even-packet error without averaging first and compare source orders using paired resampling of held means. No post-selection significance tests. Check every prefix charge by completed-phrase endpoints. Scope is transfer to separate runes, with raw windows conditional on passing the projected fork rule.

### Follow-up D — A population counterexample at the full body cap

For the uniform sources of B compare iid draws to a stationary lag-136 process that copies the expired letter with probability 15/16 and refreshes uniformly otherwise. Give the rate and prove or refute equality of the entire short-window laws including projected packets built from independent source draws. Require an entropy gap ≥1 at some q, strict positivity and exact verification by exhaustive transition sums on q in {2,4}, lags 1–4. Check the first longer joint as a negative control. This concerns model-free identification, distinct from a parametric profile threshold.

### Follow-up E — How far does the ambiguity travel?

Use every nonoverlapping 3072-letter block from the start of each XVII–L rune, discarding remainders. No copied prefixes. Average blocks within rune equally. Pair adjacent odd/even runes and use 1999 pair resamples of the 17 pairs. PCG64(20261203511), EN then FI, ascending rune then block, per block draw one full permutation and one iid uniform 16-letter vector (uint8), then draw bootstrap indices after each language. Within each of three arms (verse, permutation, iid), scale the original seven cuts by 1,2,4,8,16,32. Compare (i) training only at the five original cuts and extending the two held cuts, (ii) refitting on the five scaled cuts, (iii) training on all distinct five-cut grids up through the current scale, discarding training lengths ≥ first held cut. Use original RMSE rule separately at each horizon. Report absolute errors as well as spreads, h=0 regret, and whether the known iid rate 4 remains accepted in ≥90% of draws. Compare the full-sample short h=1.25,3 predictions to held means at all scales. Check every block by direct dictionary pricing, and all point profiles by explicit residuals. This reuses the books, including C's verses. It is a longer-length diagnostic, not new independent evidence.

### Follow-up F — Could a different set of short cuts rescue identification?

For each primary h=0 point fit f(n)=a n^(−b), approximate it on the **whole continuous interval** [16,136] by a curve g with h fixed at 1.25 or 3. Use a freely chosen positive amplitude and exponent in [.01,1]. Seek the least possible maximum absolute difference. Compute equal-endpoint errors for fixed exponent and solve the alternating three-extrema condition. Verify by a dense grid, derivative root and independent feasibility inequalities. If sup error ≤.05, any choice or weighting of lengths inside the interval sees that much or less RMSE separation between these two ideal curves. Also check the original b grid, and find the last upper endpoint for which the continuous construction works, to within one letter, cap 100000. This is a geometric test on the fitted curves. It does not replace scoring profiled candidates on actual synthetic held data.

### Follow-up G — Separate the effects of phrase pricing and letter frequencies

Use a second distribution calculation allowing nonuniform iid sources. Use the XVII–L unigram frequencies in each language, plus uniform q=1,2,4,8,16,32 as recurrence checks. At the same seven cuts compare the mandated charge with three diagnostic accounting variants (replace ceil log2 by real log2, charge only pointer on an unfinished phrase, or both). These are sensitivities, with no decoder claims. For each law and price report h=0, training h,b and held band, the gap at the nearest grid value to known iid entropy, and whether the one-bit span survives. Compare to the same four prices on the original verse/shuffle bootstraps. Require population baseline agreement to 1e−10 on B, independently enumerate short biased binary strings and verify actual prices against explicit phrase streams. Repeat the ≥90% rule per price. Do not select among them.

### Follow-up H — Does fixing h buy spurious precision under a correct mean model?

Inject **exact** power-law means into the primary verse packet errors. Center odd and even columns separately in the 24 paired seven-coordinate vectors. For each language set h to 0,1.25,3, b to .07,.20,.50 and f(16)=6. Use the same 1999 pair resamples of residual means as primary. Compare training grid fits with h free, h=0, and h fixed to truth. Report central 95% spans, RMSE and median bias of b, free h within .25, held ambiguity, and empirical coverage of the h band at truth. Flag misleading concentration when the h=0 b span is strictly narrower than free, excludes the true b and h=0 remains acceptable in ≥90% of draws. This is a diagnostic on a specified additive noise law. Do not equate these spreads with confidence sets.

As a best-case countercheck, treat the empirical paired covariance as known Gaussian noise. For each mean with h>0 find the closest h=0 curve in Mahalanobis distance over all seven coordinates (and over five training alone) on the same b grid with nonnegative continuous a. For this simple pair with equal prior compute optimal classification accuracy at 24 pairs and minimum pairs for 90%. Verify projection by whitening, compare analytic accuracy with 32768 simulated fair-prior classifications per case using PCG64(20261203512), EN then FI, h then b ascending, five then seven coordinates. Require within six binomial SEs or one count. This deliberately gives the classifier both candidate means and the covariance. No test-set selection for the main fit.

### Follow-up I — Can fitted h at least rank simple known-rate sources?

Fix a practical counter-hypothesis. Even broad acceptable bands might leave the training-selected h useful for ranking. Use 24 independent synthetic cohorts of 48 packets per arm, and two first-order source families over 16 symbols. Each transition copies the previous symbol (or advances by one mod 16 in family two) with probability p, else refreshes uniformly. Solve p for conditional entropy 1.25 or 3, with uniform initial symbol. Include one common iid 4-bit arm. Use PCG64(20261203513) in cohort order, copy low/high, advance low/high, iid. Generate independent full bodies in packet/panel order, new initial then a vector of uniform [0,1) and a vector of uniform increments for each attempt, W482 projection by overwriting longest shared prefix, reject incorrect fork as primary. Use the same accepted source windows before projection as a raw sensitivity (conditioned on fork eligibility). Compare h by training winner in each cohort against the single 64-letter training mean as simple reference. For each family and each of the three true-ordered pairs require ≥18/24 correct strict orders and ≤2/24 reversed for useful ordering, ties count neither. Require both families and all pairs for transfer. Tally truth coverage, ambiguity and h=0 acceptance under the same .05 rule on the 24 whole-cohort point profiles, no resampling. Replay every prefix price and every fit and verify transition matrices, stationary marginals, and rates. These rates belong to the unconditioned generators, not the projected sequences.

### Follow-up J — Isolate a fork artifact in the ranking test

The copy-source ordering changed sharply before and after projection. Use 24 fresh cohorts with I's same sizes, rate pairs, menu and order criterion. Couple copy and advance by adding the clock mod 16 to each symbol. This preserves the entropy rate and every fork. For each packet draw each rate in ascending order, PCG64(20261203514) in I's proposal order. Keep an unconditioned first draw, a projection using independent continuation of the raw window as in I, and a continuous tree where each branch resumes from its inherited final letter using the transition innovations at that clock. Take the first acceptable proposal separately for each tree from the same stream. First panel always uses the same source. Include both clock transforms for the iid arm. Audit all depths, step laws by subtraction, paired LZ78 stream counts by a second parse, and all profile decisions independently. Report all three constructions separately. Require all order contrasts to pass on unconditioned packets for evidence of a purely projection-driven problem. Otherwise report which failures persist without forks. This is the last ranking diagnostic.

## What was run

From the repository root with existing Python 3.12.15 and NumPy 2.5.4, no downloads or installs. The queue's 1,999 bootstrap default replaced a draft 10,000 before generating any packets (05:48:20 UTC). The first artificial-curve check stopped on an integer negative power before empirical fitting. Writing the test endpoint as 1.0 fixed the dtype. No scientific setting changed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for name in sample profile replay strong population dense lag horizon geometry accounting noise crosscheck rank paired
do
  ~/eyeloop/venv/bin/python -B "scripts/work/W507/$name.py" || exit 1
done
```

All receipts are in [results/work/W507](../../results/work/W507/). EN/FI.json hold input hashes, rune lengths, offsets, attempts, packet digests and [bits, phrase count, partial flag] per cut. EN/FI_verse and _shuffle hold all point profiles. Summary and follow-up files hold estimates, controls and boundary counts. Quantiles use linear interpolation at 2.5%, 50%, 97.5%. Script runtimes in seconds, measured separately and rounded, were sample 1.77, profile 1.55, replay 4.09, strong 8.04, population 17.66, dense 12.93, lag under one, horizon 44.67, geometry 2.95, accounting 11.37, noise 6.70, crosscheck 55.71, rank 29.32 and paired 55.98.

## Results

### Short-length profiles

All **1,999 of 1,999** draws passed in each of the four arms. The fitted rate is the horizontal asymptote of a compression-cost model. Only the diagnostic sources have known entropy rates.

| Source | h=0 exponent / held RMSE | Training winner h / b / held RMSE | Held minimum h / b / RMSE | Point h band | Median span [central 95%] | h=0 accepted |
|---|---|---|---|---|---|---|
| EN | .07 / .01068 | .15 / .07 / .02094 | .60 / .08 / .00101 | 0–4.30 | 4.60 [4.15,5] | 1,904 |
| FI | .06 / .01533 | .60 / .07 / .00168 | 1.20 / .08 / .00024 | 0–4.85 | 4.85 [4.30,5] | 1,950 |
| EN shuffle | .05 / .02555 | 3.30 / .12 / .01111 | 3.20 / .12 / .00240 | 0–5 | 5 [4.80,5] | 1,968 |
| FI shuffle | .05 / .02881 | .45 / .05 / .00908 | .55 / .05 / .00697 | 0–5 | 5 [4.90,5] | 1,983 |

At 80 and 96 letters the even-packet means were 5.57124 and 5.49942 EN, 5.41400 and 5.35301 FI. The 1.25 and 3 fits had held RMSE .00744 and .02487 EN, .00367 and .01361 FI. The central 95% spread of b at fixed zero was .05–.08 EN and .05–.07 FI. Free training fits spread to .06–.33 and .05–.32, respectively. Their h spreads reached 0–4.6025 and 0–4.55. A narrow b spread depends on the assumed intercept.

The four full-data training and held winners are interior. Counts at h=0/5 for training then held winners were EN 179/12 and 160/4, FI 223/8 and 80/2, EN shuffle 77/341 and 52/14, FI shuffle 113/228 and 84/49. None of those winners hit b=.01 or 1 or a=0. The best held h can change even when errors barely move.

**Checks.** The two sources supplied 394,471 and 317,354 letters. Maximum offset attempts were 3 and 4, maximum shuffle attempts 8 in either language. All 12,096 primary streams matched and decoded, including 5,636 unfinished phrases. All 8,191 binary inputs through length 12 passed. The direct price sum also equals five times the number of charges m plus the sum of max(0,m−2^j) for j≥0. Independent raw boundaries, offset sampling, W424 edge reconstruction, cuts and normalized least squares reproduced the decisions. The 32 exact curves recovered the generating grid parameters. A constant 3 selected h=3, a=0 and the smallest tied b. No readable output was sought or selected.

### Follow-up A — Strength of the criterion

The same **1.25 and 3** pair passed in 1,978 EN and 1,977 FI draws. Zero and 1.25 passed in 1,903 and 1,948. Among 3,321 eligible pairs the descriptive best was 1.10/2.50 EN (1,986) and 2.15/3.15 FI (1,997). Requiring both training and held proximity still gave 1,999 successes in each language. The band sometimes had holes. Requiring 21 consecutive grid points gave 1,998 and 1,999. At .01 instead of .05 the original span test gave 1,693 and 1,834, missing the joint requirement. The tolerance matters.

A continuous b search used the derivative of the normalized power vector's dot product with y−h. We observed no reversal from negative to positive on the grid, bisected the sampled sign change 32 times or used the boundary, and checked loss against the grid. Both arms still gave 1,999 successes and the fixed 1.25/3 pair gave 1,990 and 1,992. This is a numerical sensitivity check.

### Follow-ups B and G — Known-rate population checks

Let F(m,s) count strings of length s ending exactly at their m-th insertion. Separate the first letters into buckets. If k phrases start with a given letter, their initials use k cells. The first inserts that letter and the other k−1 suffixes parse in an independent empty-root trie. Thus the single-bucket count at s is F(k−1,s−k) for k>0. Empty uses (0,0). Merge two buckets by convolution in s and interleave i and m−i phrases in binom(m,i) orders. Each interleaving is uniquely parsed. For uniform q, charge phrase m+1 with probability sum over s<n of F(m,s)/q^s. This includes a final partial charge. B uses integer counts. G accumulates probabilities one letter at a time with factor p_letter^k. It reproduced B within 1e−10 and exhaustively matched biased binary costs through ten letters.

| q | True h | Training h / b | Held best h | Span | Excess held RMSE at truth |
|---|---|---|---|---|---|
| 1 | 0 | .70 / .76 | .70 | .90 | .05500 |
| 2 | 1 | .10 / .17 | .15 | 2.05 | .00798 |
| 4 | 2 | 2.75 / .30 | 2.50 | 3.45 | .00259 |
| 8 | 3 | 3.95 / .32 | 4.30 | 4.65 | .02869 |
| 16 | 4 | .65 / .06 | .80 | 5 | .00806 |
| 32 | 5 | 1 / .03 | 0 | 5 | .03171 |

All nonconstant sources showed ambiguity without sampling noise. Even the constant source missed its true rate under standard pricing. The q=32 minimum RMSE was .09828, so relative proximity can mask poor absolute fits. Exhaustive checks reached lengths 12,12,8,5,4,3. Across 196,608 Monte Carlo strings the largest nonconstant discrepancy was 1.84 SE or less, with constant error below 5e−16. On 20 exact power controls all training winners were correct, but the .05 criterion admitted a one-bit span for 15/20, including every .01 and .07 case and none at b=1.

With iid verse marginals the known entropies were 4.144 and 3.950. Training selected .90 and .25 with standard pricing, and all four prices admitted both endpoints. On actual synthetic verse and shuffles all 16 language/order/price combinations passed 1,999 times. Removing both rounding and the terminal letter charge shifted the verse h optima to .70 and .10. These prices affect estimates but neither convention alone explains the ambiguity.

### Follow-up C — Disjoint replication

All 18 combinations of language, construction and length menu gave 1,999 successes, also when the loss used individual packet errors. The fixed 1.25/3 pair passed 1,729/1,981 times EN/FI on the original cuts, 1,914/1,997 on the dense common lengths and 1,906/1,998 through 136. The EN fixed pair thus missed on the fresh seven-cut split. For EN the held winner moved from h=5 at the common dense lengths to .05 through 136. For FI the dense training winner was h=0. Only one body contributes at 136.

Requiring proximity at **every** held length through 136 gave 1,637/1,984 on projected verse, 1,458/1,977 on raw windows and 1,998/1,409 on shuffles. None passed jointly. Average shuffle cost minus projected cost over 65–136 was .134 [.107,.159] EN and .169 [.132,.203] FI. Direct costs thus retained order information despite the wide h profiles.

### Follow-up D — Equal finite laws can have different rates

Start with 136 iid uniform symbols. At each step append the oldest symbol with probability 15/16, else a uniform refresh, then discard the oldest. Under the uniform window law the discarded symbol is independent of the retained 135, so the appended symbol is also independent and uniform relative to those 135. This proves stationarity. Every next symbol has probability at least 1/(16q), and 136 steps can reach every state. The conditional distribution given the full past has one mass p=(15q+1)/(16q) and q−1 masses 1/(16q). The rate is −p log₂ p + (1−p) log₂(16q).

For q=16 this gives .55076 versus 4 iid, yet every independent body through 136 has exactly the same law. Applying the same copy, rejection and shuffle rules to independent proposed windows preserves equality in distribution. This does not assume distant windows cut from a single dependent realization are independent. At 137 the endpoint match probability is 241/256 versus 1/16. All 1,420 tiny transitions verified the uniform marginal and first longer discrepancy. This counterexample is independent of LZ78.

### Follow-up E — Longer verse blocks

The 114 EN and 86 FI blocks gave the following counts above the one-bit span threshold out of 1,999. Columns scale the held lengths 80 and 96 together.

| Training | ×1 | ×2 | ×4 | ×8 | ×16 | ×32 |
|---|---:|---:|---:|---:|---:|---:|
| EN short |1999|1996|1944|1855|1468|1330|
| FI short |1921|1407|1530|1497|1339|1174|
| EN scaled or pooled |1999|1999|1999|1999|1999|1999|
| FI scaled |1921|1319|1991|1999|1999|1999|
| FI pooled |1921|1135|1891|1985|1998|1999|

At 2,560 and 3,072 letters, the short training winners missed by .162 EN and .321 FI RMSE. The short h=0 excesses over best were .223 and .156. The short 1.25/3 pair survived together only 22 and 90 times. Refitting on scaled cuts reduced winner errors to .010 and .003 while giving 1,999 ambiguities in both. The FI scaled winner hit h=0. On iid-16 controls with short training, truth survived only 740 and 672 times at ×32. A narrower extrapolated band can exclude the known truth. No monotone or universal cutoff follows.

### Follow-up F — Why moving the short cuts has limited leverage

Write t=ln(n/16) and compare A exp(−bt) to h+C exp(−dt). For a proposed d choose C to equalize endpoint residuals. The only possible interior extremum is at ln(dC/(bA))/(d−b). Balance it against the endpoints. All solutions here had alternating errors −E,+E,−E. Improving all three would require two crossings between positive exponentials with the same h, impossible because their ratio after subtracting h is monotone or constant. We also verified feasibility at E±1e−9 from pairwise inequalities on log amplitude, and checked 10,001 log-spaced positions. On the b grid, balance upper and lower residuals separately for each d.

| Source | Alternative h | Continuous maximum error at optimum | Grid optimum error | Last upper length within .05, continuous |
|---|---:|---:|---:|---:|
| EN |1.25|.00223|.00447|≥100,000|
| FI |1.25|.00166|.01282|≥100,000|
| EN |3|.00871|.01760|2,056|
| FI |3|.00664|.00806|3,966|

The first two columns of errors concern [16,136]. For example, 7.58505 n^(−.07) and 3+4.86822 n^(−.145108) track closely over this whole interval. The alternative is refitted for each upper endpoint. Beyond the 100,000 cap the crossing is UNKNOWN. These are bounds between ideal curves, independent of how observed costs depart from either.

### Follow-up H — Falsely precise exponents

With true h=3, b=.07, fixing h=0 produced a central 95% b range .02–.05 and median .03 in **both** languages. Zero passed the held band 1,956/1,976 times EN/FI. Free b spread to .02–.30 and .03–.31. Fixing the correct rate gave .04–.09 in both. The free rate was within .25 of truth in just 20 and 26 draws, hitting h=5 in 577 and 643. Fixed-zero b RMSE was .0368/.0366 versus free .1192/.1232 and correctly fixed .0135/.0134. A biased estimate can have smaller squared error than the unstable free fit. Only these two cases and FI h=1.25, b=.20 triggered the full misleading-concentration rule among 18 cases. At h=0, b=.50 ambiguity fell to 54 and 10 draws.

For the closest zero competitor on all seven cuts, the known-covariance Gaussian classifier has accuracy Φ(√m D/2) for m pairs and single-pair Mahalanobis distance D. At h=3, b=.07 this gave 67.4%/67.6% at 24 pairs and required 195/189 pairs for 90%. At h=3, b=.50 it needed four pairs in each. All 24 oracle simulations passed. The numbers are conditional on that covariance and these simple alternatives.

### Follow-ups I and J — Ordering known source rates

The two nonzero copy or advance probabilities were .830925 and .453842. In I, among 24 cohorts per generator, fitted h correctly ordered 1.25 versus 3 only 8 times on the copy tree and 19 on the advance tree. For 3 versus 4 it was correct 7 and 18 times, with 17 and 5 reversals. In the conditioned raw copy arm all 24 fits at true rate 3 reached a b boundary and 18 hit h=5. Full counts and all boundary checks are in rank.json.

J shows the failure even without fork conditioning. Entries give correct/reversed orders out of 24. Adding t mod 16 to each symbol adds one to every increment and preserves each same-clock equality. This bijection preserves entropy rates.

| Source / construction | 1.25 vs 3 | 1.25 vs 4 | 3 vs 4 |
|---|---:|---:|---:|
| Copy unconditioned |20/4|4/20|1/22|
| Copy projected |14/10|12/11|7/16|
| Copy continuous |15/9|8/15|6/16|
| Advance unconditioned |17/4|22/1|17/5|
| Advance projected |16/3|23/0|20/4|
| Advance continuous |15/4|20/1|19/5|

Training mean cost at 64 gave 24/0 in every within-family comparison in I and J. It still depends strongly on the transition law. At the same rate 1.25, median unconditioned costs were 3.793 copy and 5.342 advance. This is no universal ranking certificate. Independent endpoint accounting and unit-vector fits passed. Crosscheck also reproduced C, E and H including all reported ambiguity counts.

## Limits

This tests the declared pricing, finite tolerance and sources. A fitted h is an extrapolation. The bands compare prediction errors and give no confidence level for the true entropy. Book reuse, spelling filters, fork projection, paired resampling and the shared prefixes constrain transfer. CHECK_2252 correctly treats the published nonconvergence as motivation only. No replication of the publication, Eye inference, decryption or owner-gate credit is claimed.

The screen ends early because the fixed experiment, disjoint transfer, known-law controls, alternative prices, all available short cuts, longer horizons, model geometry and ordering counterexamples cover the decision in W507. More resamples cannot remove the equal-law example. A new estimator or a new source prior would change the question.

## Next

No further W507 screen proposed. Retain the profiler and known-rate controls as a check before relying on any short-sample extrapolation.

WORK_SUMMARY id=W507 verdict=TOOL readable=no gate=none eye_data=no minutes=17
