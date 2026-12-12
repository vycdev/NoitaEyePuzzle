# W493 — Separate copied labels from mask size in the pooled count excess (Codex worker, GPT-6, 2026-12-12 03:36:09–03:56:53 UTC)

## Result

The prescribed matched-mask test passed at p = .0375. Two larger samples with exact permutation moments put the same exploratory comparison just above .05, at .0585 and .0583.
Uniform matched locks accounted for 88% of the rise in the reference mean and 76% of the fall in standardized excess.
Three tighter label comparisons favored the atlas. Matching physical cell totals or moving covered runs gave no comparable evidence.
Only names appearing once or twice could vary. The simple controls passed, but the test missed strong planted alignments under the observed quotas.
The evidence is mixed on whether the particular copied names explain the departure. No cipher or plaintext was tested.

## Test as fixed before running

Registered after reading the published W427 outcomes, before computing the W493 comparison. I2304-7 concerns flatness and I2301-4 the limits of marginal tests. Targeted searches of notes/IDEAS.md and data/research-map.json for those IDs, pooled Pearson/alignment/count excess, grouped profiles, atlas-held and sham masks/spans found no matched-mask test. [W427](WORK_W427.md) already compared opening-only and atlas-held grouped profiles. Its pooled ranks near .025 and .284 motivate this exploratory test on the same nine exposed panels.

Use Batch 24 E and A. Reconcile JSON physical rows via corpus.triangles and independent digit extraction with CSV, drop only raw c0 and include body 66. Use ascending body ranks. Cross-check both legs of all 18 ATLAS.json pairs with W427 and equality signatures. Group E1/W1/E2, W2, E3, W3, E4/W4/E5. In each unit lock every name seen at body clocks [0,24), then additionally each other name seen in the atlas union anywhere in the unit. A sham replaces these additional locks with an independent uniform subset in each unit × total body count stratum of opening-free names, including the actual locks among candidates. Preserve the exact number locked in every stratum. Include absent names in the permutation pool. Draw with replacement across masks.

Independently permute remaining names within each unit (one shared bijection throughout each triple). Keep only pooled complete alphabets. Per mask and opening-only reference take first 499 accepted draws in at most 20,000 proposals. Score pooled Pearson X = 83 sum(count²)/N − N. Use z = (observed X − reference mean)/sample SD. Attenuation = opening z − mask z. One primary directional comparison, actual versus 399 shams, inclusive plus-one upper rank, α=.05, requiring positive attenuation and ≥100 distinct sham masks. A cap, undefined z, failed replay, insufficient diversity or failed C makes inference UNCLEAR. Otherwise a miss means no evidence for preferential attenuation. Report all strata, duplicates and zero variances. Verify scores using within-unit norms plus twice all cross-unit dot products. Enumerate six names with incomplete coverage possible, comparing permutations against independent direct assignments and exact mask ranks.

Before interpreting Eyes, apply C separately to 24 positive and 24 independent negative synthetic five-unit profiles. Choose six common names uniformly from 83. For each unit add 14 uniformly selected other high names. Set those 20 counts to 5, all others to 1. No opening locks in this profile-only control. Lock the common six in positives and six independently uniform among each unit’s 20 highs in negatives. Same test with 99 shams and 99 accepted draws per reference (require 100 distinct masks including actual here). Require ≥18 positive and ≤2 negative calls. Use NumPy PCG64 seeded by big-endian SHA-256 of W493|arm|case as in Batch 24. Generate profile, sham masks, opening reference, actual then sham references in order. No language trial or fitted key.

## What was run

### Follow-up 1 — Resolve noise in the nested comparison

The primary rank was 15/400. The last triple has every name, so every permutation covers the alphabet. Before computing analytic moments, fix a precision check of the same single prediction. For independent uniform permutations decompose the squared pooled norm into a constant, linear deviations from the per-unit expectation, and pairwise products of independent centered vectors. Use exact permutation covariance (finite population, evaluated in float64) to compute population z for opening, atlas and all original masks. Independently rebuild masks from CSV and atlas, calculate moments from raw pair products, check against the six-name complete subset law where applicable (unconditioned over all permutations for the formula), and compare opening and atlas with 100,000 fresh W427 shuffles each, requiring means within six SE and SD within 2%. Check original 401 masks for agreement to 1e-8 between analytic routes. Compare 199,999 fresh uniform matched masks by population z and repeat with 9,999 masks from a separate Python subset sampler, requiring the ranks to agree within six combined binomial SE. Use Batch 24 arms precision, audit, w427. Report 99% exact binomial intervals for mask sampling, flag sensitivity if .05 lies inside the larger bank’s interval or decisions differ. No new endpoint or replacement of the primary test.

### Follow-up 2 — Separate finite mask and inner shuffle noise

The population-z rank on the original masks is .0400 but the 199,999-mask estimate is .058495. Fix a crossed precision study before running. For 128 fresh independent replications draw 399 shams each and compute three ranks for the same masks. Use population z throughout, 499-draw sham z versus population actual z, and 499-draw z on both sides. Use a fresh shared 499-draw opening per replication for positivity. Quantify how often the nominal .05 decision changes from the first to third, how often each calls, and correlations and SD of ranks and paired differences. Independently estimate the first call probability by a Binomial(399,p) CDF at 19 using Follow-up 1’s hit fraction and interval. Assess consistency with the replication via 99% binomial intervals. Use arm crossed, cases 0–127, same subset law, shuffle only free vectors and add to precomputed locked counts. Verify optimized scoring against direct column totals, compare simulated and analytic mean for each mask, and check aggregate residual mean and second moment within six SE. This measures Monte Carlo stability on one fixed packet. No new Eye discovery test.

### Follow-up 3 — Which matched choices matter?

Only three units vary, each in two count strata. Before scoring conditional masks, fix nine diagnostic tests for excess attenuation. Hold all other locks at their actual values, randomize one unit or one stratum, and compare population z with the actual z in the same lower tail. Enumerate supports up to 200,000 masks, otherwise use 199,999 uniform shams (arm conditional with unit index). Include all ties within 1e-10. Adjust nine inclusive tails together by Holm at .05. No alternate promotion rule. Also decompose the actual minus uniform-sham expected Pearson mean exactly by unit and pair. Average locked/free expected counts within each exchangeable stratum, then use independence between units. Split each pair difference equally between the two orders of changing the units. Check against means from the precision bank within six SE, and check the analytic sham variance of the conditional mean by independent centered linear and pair terms. This explains the size of the reference shift without inferring the source of the copies.

### Follow-up 4 — Can matched locks arise from spans?

Before checking geometry, fix four secondary nulls with the same exact population-z attenuation statistic. (1) Subdivide each unit-count class by the exact vector of counts in its member panels. (2) Instead subdivide by the total occurrences in all other units’ 24-cell openings, to test the role of names already prominent at resets. (3) Apply both refinements. (4) In each panel independently translate the entire later atlas union rigidly within [24,length), without wrap, leaving blank panels unchanged. Keep only combinations reproducing every exact unit-count lock quota. Enumerate admissible shifts per unit, preserving multiplicity if shifts yield the same mask. Cross-check with direct sets. Uniformly sample shift tuples, not distinct masks. This matches the physical extent, gaps and overlaps, without requiring shifted spans to be isomorphic. For all four use exact enumeration through 200,000 outcomes or 199,999 draws (arms refined, cases 1–4), ties at 1e-10. Require ≥100 distinct masks in each bank and Holm .05 over four including degenerate arms as p=1 for decisions. Check 24 independent uniform pseudo-actual masks against 99 fresh references per eligible law for calibration (≤2 calls at .05, arm refined-null-i). These sensitivity checks cannot rescue a primary miss.

### Follow-up 5 — Replay tighter matches and relax gap size

Rigid translations gave only 80 distinct joint masks. Before scoring a more flexible span reference, retain each panel’s ordered maximal covered run lengths and require a gap of at least one unprotected cell between runs. Vary all starts uniformly over legal tuples after matching W493 unit quotas. Blank panels remain blank. Enumerate the exact multiplicity of each distinct mask and weight by the number of placements. Replay with an independent positional enumeration and exact population moments. Require ≥100 distinct masks, C null ≤2 of 24 at .05 with 99 references, and report the inclusive exact tail as a geometry diagnostic only. Also enumerate the 80 rigid masks with exact weights. Check the three significant label refinements via independent strata reconstructed from physical rows and W427 masks, using independent uniform Python subsets for 19,999 masks each in arms replay-1 through replay-3. Check agreement within six combined SE and repeat Holm over four. Verify a subset by rational raw products. Independent positive controls for these laws will distinguish algebraic sensitivity from actual power.

### Follow-up 6 — Can a comparable plant be detected under the observed quotas?

The simple C positives put all six common names in a stratum that can actually vary. Here every count ≥3 in an atlas-bearing unit is obligatorily protected. Before simulations, fix three profile-only stress tests, 24 independent cases per arm, preserving the observed within-unit count vectors, opening indicators, and span membership by unitwise renaming. These are artificial profile populations with random alignment, without a shared reset requirement across units.

* For high-count alignment, give the same six new names in each unit to its six most frequent opening-free labels (also require atlas protection where the atlas exists). Break ties and assign the six names in random order. Rename all others uniformly.
* For alignment in the changeable classes, do the same except on E3, where the five extra locked doubletons and one uniformly chosen extra locked singleton take the six names. These choices remain open to matched resampling in E3.
* For a negative, use independent uniform permutations throughout, with locks transported with the unit.

Use the same generated profiles for the primary and three tighter label laws and the flexible span law. For label laws use 99 fresh sham masks and analytic z. For geometry integrate exactly over all 360 masks with their placement multiplicities. Keep positive attenuation, .05 inclusive upper rank, and ≥100 distinct masks including actual. Report individual calls and failures of support. Require C separately per contrast for power (18/24 positives, ≤2/24 negatives). These are sensitivity limits for the specified plants. The negative tests whether fixed real positions among independently renamed profiles behave like the reference. Use arms high, variable and independent. Verify the plants and at least one profile per arm via raw products.

### Follow-up 7 — Match the number of covered cells in each panel

Uniform subsets of names need not be uniform subsets of occurrences. Fix one intermediate physical null between unrestricted matched labels and contiguous runs. Leave all cells for opening-known names and for nonvarying strata alone. Select uniformly the same number of covered cells per panel among opening-free count-one and count-two names combined, conditioning on the same per-unit numbers of distinct additional names in each of those two strata. No contiguity. Within each triple enumerate all matched name sets and weight each by its exact number of admissible cell selections. Count using products of nonempty occurrence polynomials and independently by counting the complementary misses (at most one per selected doubleton). Within E3, symmetry makes the resulting identity law uniform, to be checked by the combinatorial coefficient. Check also a tiny exhaustive cell oracle. Compare population z to 199,999 weighted shams (arm cells) and independent inverse-CDF/subset replay on 19,999 (arm cells-replay), requiring agreement within six combined SE and ≥100 distinct masks. Report availability and effective support. Require ≤2/24 null calls for independent pseudo-actual masks against 99 references (arm cells-null), and test 24 high and variable plants of Follow-up 6 with transported cell weights against 99 masks each. This is a sensitivity diagnostic with its own single .05 comparison. Power is qualified only for C-passing plants.

### Follow-up 8 — Hold the observed pooled excess exactly

The pooled departure itself prompted the question. Under W427 opening-fixed renaming, conditioning on the entire matrix of unit totals by name leaves independent uniform assignments within each unit-count class. W493 shams implement that conditional lock law. Test a weaker conditioning level to learn whether the overall drop is exceptional at the observed score even if unit alignments are allowed to vary. Keep every within-unit pattern, actual atlas positions, opening names, and the pooled sum of squares exactly. Generate two banks of 1,999 accepted profile permutations by rejection from W427’s opening group law (arms fixed-score and fixed-audit, cap 12 million proposals per bank). Sample by permuted indices and independently by sorting random keys (reject ties). Transport the real lock membership along with each permutation. Use population z and compare the actual opening-minus-atlas drop to this distribution. Also compare the atlas-minus-expected-matched-sham Pearson reference mean increment using the analytic stratum average. Holm .05 over these two diagnostic tails. No promotion on a diagnostic. Check acceptance rates and ranks within six combined SE and recount accepted scores via dots. Verify at least 24 transported panels per bank and raw moments on 24 packets. Check without simulation on a two-unit six-label example that the conditional lock orbits have equal multiplicity given unit totals. No use of latent words or selection of new spans.

### Follow-up 9 — Direct replay of the finite screen

For an exact audit of the actual 499-draw grades, reconstruct SHA streams, replay subset choices, and permute the indices of free names instead of counts, then relabel and recount individual panel histograms. Require identical masks, accepted sizes, exceedance counts, and z within 1e-10 for all 401 references. Grade the 399 comparisons again via integer signed squared z cross-products. Check all control ranks using the same independent assignment replay on the five synthetic rows. Audit stored decisions, score identities and result budgets. This is a deterministic check of the existing finite menu.

### Follow-up 10 — Sensitivity to preferential placement at fixed profiles

Follow-up 6 moved the count profiles as well as the locks and often lost positive attenuation. Freeze one last calibration that varies only the identities of locks, keeping the observed profile matrix and the W493 quotas fixed. No additional Eye contrast. In each nontrivial stratum assign each candidate a predictor equal to (unit count minus unit free mean after matching) times the sum of expected counts in the other units under uniform matched shams. This is the linear contribution to the conditional reference mean up to a common factor. Sample fixed-size subsets independently with probability proportional to exp(β × sum of predictors in the subset). Center within stratum. Choose β so the SD under the uniform mask law of the whole log weight is 0, 0.5, 1, 2 or 4. These are imposed strengths with no fitting. Verify the variance and weighted subset expectations by full stratum enumeration and independent polynomial recurrences. Report power versus this known degree of preferential inclusion.

Use 240 independent synthetic masks per strength (arm tilt, case index 0–4 for the five streams). Each has 99 fresh uniform shams and 99 shuffles per reference as in C. Also compute population-z ranks on the same masks and separate the positivity requirement. Repeat C counts for the first 24, and report 99% binomial intervals for 240. Require the first 24 to pass C for each qualified strength plus ≥75% calls overall and ≤2/24 null calls. Independently check the same z-based power ordering on 1,999 fresh masks per strength against the fixed population-z 5th percentile estimated in Follow-up 1, drawing by elementary symmetric polynomials (arms tilt-check, same case indices). This calibration concerns preferential locking conditional on the observed totals, with no inference about how copies arise.

### Reproduction

Run from the root with the pre-existing Python 3.12.15 environment NumPy 2.5.4 and SciPy 1.18.1. The shell had no `python` on PATH and system `python3` lacked NumPy, so I used W427’s existing interpreter. No installs. All scripts are in [scripts/work/W493](../../scripts/work/W493/). Run sequentially as below. The actual work overlapped at most two single-thread jobs.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p="$HOME/eyeloop/venv/bin/python"
"$p" -B scripts/work/W493/main.py controls
"$p" -B scripts/work/W493/tiny.py
"$p" -B scripts/work/W493/main.py eye
for stage in exact crossed localize refined geometry replay stress cells conditional tilt verify
do
    "$p" -B "scripts/work/W493/$stage.py"
done
```

All [compact receipts](../../results/work/W493/) are JSON. The primary file is `eye.json`, with opening, actual and 399 shams in order. Each mask is NumPy packbits, unit-major, big bit order with one pad bit, hex encoded. The synthetic rows are in `controls.json`. Other scripts write their own stem except verify, which asserts against the receipts. No bulk banks retained. Batch 24 hash seeds take precedence over the generic queue seed. The primary stream is eye case 0, the positive and negative controls are cases 0–23. Seeds, row-major iteration, panel groups and batch sizes are explicit in source.

Approximate run times in seconds, measured inside the scripts except for the tiny oracle which ran in the same shell call as the Eye screen. Primary controls 9.3, Eye 4.9, tiny plus Eye under 6, exact 11.3, crossed 261.6, localize 5.0, refined 23.7, geometry 9.4, replay 5.2, stress 11.2, cells 5.8, conditional 157.9, tilt 146.0, verify 11.1 on the initial receipts and 10.8 on all 13 files (156,674 bytes total, largest 70,577). The crossed study processed 25,612,672 shuffled packets. All follow-ups use population z except where finite draws are specified.

## Results

### Which choices survive matching?

Both carriers agreed on 1,036 triangles and all 3,108 digits. The 1,027 retained cells use numeric values 0–82, so body rank equals value. The opening covers 216 cells. The 18 pairs cover 363 further distinct cells, giving W427's 579. Each panel keeps its internal equality and nonadjacency structure. Unit lengths are 317, 101, 136, 123 and 350. The last triple alone contains every name. Consequently **no rejection for coverage is possible**, even on opening-only draws.

Each entry below gives additional locks / opening-free names. Columns are exact counts across the entire unit. Dashes mean no candidates. The last column gives the number of names left to permute.

| Unit | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Opening locks | Left |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E1/W1/E2 | 0/7 | 1/6 | 12/14 | 14/14 | 9/9 | 7/7 | 2/2 | 2/2 | 2/2 | 20 | 14 |
| W2 | 0/22 | 0/26 | 0/12 | 0/1 | 0/1 | – | – | – | – | 21 | 62 |
| E3 | 0/16 | 7/22 | 5/18 | 3/3 | 5/5 | – | – | – | – | 19 | 44 |
| W3 | 0/18 | 0/26 | 0/15 | 0/2 | 0/1 | – | – | – | – | 21 | 62 |
| E4/W4/E5 | – | 3/4 | 13/16 | 15/15 | 11/11 | 5/5 | 5/5 | 2/2 | – | 25 | 4 |

There are 546 × 1,461,220,992 × 2,240 = 1,787,131,722,055,680 possible masks. Only the six singleton and doubleton choices vary. In particular, the comparison cannot separate the effects of individual high-count names, however many masks are sampled.

### Frozen test and replay

The sum of unit squared norms is 4,539. The ten cross-unit products in lexicographic order are 447, 521, 530, 1,418, 160, 152, 460, 178, 631 and 549. Their doubled sum plus 4,539 gives 14,631 and X = 155.446933, unchanged across masks. The 200,099 proposals all passed. Every mask had positive variance, with 399 distinct shams and none equal to actual.

| Reference | Pearson mean | SD | Observed z | Draws ≥ X |
|---|---:|---:|---:|---:|
| First 24 | 132.397469 | 11.066526 | 2.082809 | 9/499 |
| Plus atlas | 151.548886 | 6.636021 | 0.587407 | 144/499 |
| Median sham by column | 149.182006 | 6.501531 | 0.955584 | 86/499 |

The real drop was 1.495402 versus a median sham drop of 1.127225. The sham z range was .454530–1.443050. **14/399** were at least as attenuated as actual, giving **15/400 = .0375**, a pass under the single frozen comparison. The table’s within-mask tails are descriptive. No raw text was generated or scored.

Control calls were **24/24 positives and 0/24 negatives**, with all positive ranks .01, negative ranks .11–.93 and 100 distinct masks per case including actual. All 479,952 proposals passed. The six-name example used (3,3,1,1,0,0) and (3,3,0,0,1,1), fixing indices 2 and 4 respectively and then one count-three name in each. The two enumeration methods agreed. Opening-only coverage was 6,048/14,400. Same-name and different-name locks gave 192 and 304 accepted of 576 each. Their conditional squared-norm means were 64 and 56, variances 24 and 944/19, and the same-name attenuation ranked 2/4 including ties. The separate index replay in Follow-up 9 reproduced every primary mask and all 48 synthetic grades with exact signed-square comparisons.

### Follow-ups 1–3 — Precision and attribution

For each unit, take expected counts m equal to fixed counts on locks and the free mean elsewhere. Its covariance C is the free sample variance times the projection that centers only the free coordinates. Let M sum the m vectors. The mean pooled squared norm is the sum of fixed row norms squared plus twice the ten pairwise products of expected rows. Its variance is

```
4 × [sum_i M' C_i M + sum_{i<j} trace(C_i C_j)].
```

Indeed row norms are constant. The remaining centered linear terms and products of independent centered rows are pairwise uncorrelated. The projection kills the unit's own mean. This gives population moments because coverage is certain. The independent raw-product calculation first missed the 1e-8 tolerance by cancellation (maximum variance error 1.60e-8). Replacing its intermediate subtractions with integer and rational arithmetic brought maximum errors to 5.46e-12 for mean and 6.92e-11 for variance without changing the tolerance or ranks. Both routes passed the unconditioned tiny oracle. The projection also passed the full-support variant. The W427 replay used 100,000 fresh permutations per reference.

| Reference | Population mean | SD | z | W427 independent simulation mean / SD |
|---|---:|---:|---:|---:|
| Opening | 132.566656 | 11.113827 | 2.058722 | 132.514610 / 11.193850 |
| Atlas | 151.601249 | 6.648697 | .578412 | 151.622102 / 6.645723 |

The exact-moment drop is 1.480310. The original 399 masks give 15 hits (.0400 inclusive). Fresh masks give **11,698/199,999** (.058495, 99% mask-sampling interval .05715–.05985) and **582/9,999** (.0583, .05234–.06450). Agreement is within .1 combined SE. The .05 decision changes when the outer sample grows. These intervals describe Monte Carlo uncertainty at fixed data.

The 128 crossed simulations gave 17 calls with population moments, 9 with only sham z simulated and 41 with all z simulated. Mean ranks were .06338, .06793, .06512 with SD .01253, .01330, .02772. Population and fully simulated decisions differed in 34/128. Their rank correlation was .411 and the paired difference SD was .02529. The other correlations were .834 and .410, with difference SD .00749 and .02535 for consecutive columns. The predicted finite-mask call rate .209 (.178–.243) agrees with 17/128 (99% interval .067–.228). Simulated standardized residual first and second moments were within .20 SE of 0 and 1. These repeated decisions are conditional on one packet.

Averaging the exact means over the matched strata gives **149.392994**, SD across masks 1.335541 (precision bank 149.388285 ± 1.333511 SD, mean within 1.58 SE). The sham mean rise accounts for 88.4% of the 19.035 Pearson-unit rise. Mean sham z .932514 accounts for 76.1% of the population-z drop. The remaining mean rise of 2.208255 splits as +1.104058 first triple, +1.302369 E3 and −.198172 last triple, sharing each interaction equally. This is a decomposition of a reference mean.

| Unit varied alone | Both counts | Only count 1 | Only count 2 |
|---|---:|---:|---:|
| First triple | 24/546 | 5/6 | 4/91 |
| E3 | 11,681/199,999 sampled | 97,799/170,544 | 492/8,568 |
| Last triple | 704/2,240 | 2/4 | 122/560 |

Entries count equally or more attenuated masks. Only E3 jointly uses simulation, p=.05841. The minimum Holm p across nine is .3956.

### Follow-ups 4, 5 and 7 — Sensitivity to the sham law

All comparisons below use the same observed z = .578412. Changing the population of possible locks changes its rank.

| Extra restriction | Distinct drawn or enumerated | Tail | Holm within four | Independent replay | Null calls /24 |
|---|---:|---:|---:|---:|---:|
| Member panel counts | 199,999 | .011955 | .035865 | .01055 | 2 |
| Other units’ opening occurrences | 199,804 | .002090 | .008360 | .00180 | 0 |
| Both | 179,452 | .017450 | .035865 | .01780 | 1 |
| Rigid translation | 80 | .333400 | Ineligible | .333370 exact | 0 |
| Ordered runs, variable gaps | 360 | .146330 exact | Separate diagnostic | Exact recount | 1 |
| Individual eligible cells | 199,999 | .092750 | Separate diagnostic | .09355 | 1 |

The first three laws have supports 1,122,217,721,856, 97,977,600 and 907,200. With both restrictions, only E3’s two strata and two small classes in the last triple can vary. The first triple has no freedom there. The 19,999-mask replays agree within 1.85 combined SE and give four-test adjusted p=.03165, .00720, .03560. These tighter conditions can move the lower tail considerably. They are exploratory and share the same exposed data. Power checks below matter for their interpretation.

The rigid placements passing exact quotas give 584 × 2 × 1,386 combinations across the active units, only 8 × 2 × 5 distinct name sets. The exact weighted tail is 539,676/1,618,848. Allowing positive variable gaps gives 194,345 × 2 × 4,572 combinations and 36 × 2 × 5 masks. Its exact tail is 260,042,112/1,777,090,680. Unequal multiplicities leave an inverse sum of squared probabilities of only 18.32 masks even in the flexible case. The real mask alone gets 4.11% of this mass. Each shifted reference retains overlap within an unbroken run, without demanding the 18 pair matches.

The individual-cell reference uses panel targets (6,9,4), (13), (2,11,11) for coverage of eligible positions in the three active units. Exact weighting leaves 533, 1,461,220,992 and 2,051 possible name sets. Effective support factors are 426.87, 1,461,220,992 and 1,221.86. Each E3 set has 80 cell realizations, from choosing which one of five doubles is covered twice and which occurrence is selected on the other four. The fresh banks gave 18,549/199,999 and 1,870/19,999 hits, .37 combined SE apart. Physical placement and uniform identity selection are different hypotheses.

### Follow-up 6 — Power depends on the kind of alignment

| Mask reference | Six common high names | E3 variable locks | Independent | Support shortages in the three arms |
|---|---:|---:|---:|---|
| Unit counts | 2 | 6 | 0 | 0,0,0 |
| Panel counts | 2 | 5 | 0 | 0,0,0 |
| Other openings | 0 | 6 | 1 | 0,0,0 |
| Both | 1 | 5 | 1 | 1,2,4 |
| Flexible spans | 0 | 0 | 1 | 0,0,0 |
| Individual cells (Follow-up 7) | 2 | 5 | 1 | 0,0,0 |

Each column of calls is out of 24. Insufficient distinct masks count as unqualified, never successful. **None** of the observed-quota stress positives meets C. Only 8 high and 6 variable cases show a positive absolute z drop. Variable E3 locks alone beat the unit-count rank threshold in 18, but retaining positive attenuation as required reduces this to 6. The smaller SD after locking can raise z even as the reference mean moves closer to the observed value. The original C demonstrates sensitivity on its specified profiles only.

### Follow-up 8 — Selection on the pooled score

Each opening-free label permutation has the same probability. Given the per-unit counts in named columns, permissible assignments factor into uniform bijections within each count class. For k locked among n such source labels, each target subset has k!(n−k)! assignments. This derives the uniform sham law conditional on the matrix. The tiny verification has 900 matrices, each with four equally likely pairs of locks and four assignments per pair.

Conditioning only on the pooled squared norm 14,631 retained 1,999 of 2,793,588 and 1,999 of 2,672,240 proposals. The mean z drops were .948 and .910. Observed attenuation ranked .2795 and .2580. The mean-increment tails were .0635 and .0665, Holm .127 and .133. The two samplers agreed within 1.54 combined SE. This comparison preserves opening identities and within-unit equality patterns while allowing new cross-unit names. Under it a large drop can accompany an already large pooled score.

### Follow-up 10 — Preferential lock power

The five strength settings together used 1,200 synthetic masks, 118,800 shams and 11,998,800 shuffles. The polynomial checks matched all six stratum enumerations. A variable-name collision on first parameterizing the sampler stopped the initial attempt before grading. The corrected run used 99 draws per reference throughout. The original 499-draw default was checked against the first crossed replicate.

| SD of log weight | First 24 calls | Finite calls /240 | 99% interval | Population z /240 | Polynomial sampler /1,999 |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 16 | .032–.119 | 16 | 106 |
| .5 | 2 | 26 | .063–.170 | 29 | 268 |
| 1 | 9 | 55 | .163–.306 | 67 | 554 |
| 2 | 11 | 129 | .452–.621 | 151 | 1,269 |
| 4 | 23 | 220 | .860–.956 | 233 | 1,952 |

Only the strongest preferential placement qualified. In this fixed-profile experiment the rank and positive-drop decisions coincided. The check bank used the fixed .561576 population-z cutoff. The mean linear contributions in uniform-mask SD units were 0, .525, 1.070, 2.015 and 3.089. This validates power for a deliberately strong placement bias at these counts. It supplies no estimate of real copy strength.

## Limits

The single frozen screen passed, but the result is **UNCLEAR** overall. The larger banks put the same population comparison on the other side of .05. Three refined comparisons look unusual, while the placement controls and fixed-score comparisons do not. Corrections apply within the stated diagnostic menus only. No follow-up is independent evidence from new messages. The 18 published matches were selected on this corpus. No sham procedure models their original discovery. Even the span controls do not establish which copied passages, if any, caused pooled alignment.

The test can distinguish only the locks still allowed to vary. It cannot remove a compulsory lock or separate its contribution from loss of freedom. The matched portion of the rise includes both mask size and the frequency quotas. No plaintext, cipher inference, fitted recovery, gate run or new validation of the atlas occurred.

## Next

No further rerankings of these nine messages are proposed. The six variable strata, panel and opening restrictions, placement laws, selection on the pooled score and sensitivity to lock preference have all been checked. More draws cannot restore variation in the high-count locks. This is why the work stopped before the hour. A separate study could test a generative alternative on fresh synthetic packets with a known copy process, rediscover the spans blind and measure power after discovery (estimated 75–90 minutes).

WORK_SUMMARY id=W493 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=21
