# W657 — Look for sets of signs missing from the same spans (Codex worker, GPT-6, 2026-12-14 03:50:43–04:07:06 UTC)

## Result

Six pairs of free spans qualified. They shared fewer signs than the shuffle average, with a squared overlap score of 167 against an expected 301.4.
The upper-tail probability was .966 in the prescribed simulation and .9730 by exact counting. All 24 plants and two of 24 negatives triggered the test.
E3 accounted for most of the shortfall. Removing it left an ordinary score.
E2 and E5 each shared only one rank, ruling out a compulsory pair in every contributing panel. A single shared sign remains hard to detect.

## Test as fixed before running
Frozen 2026-12-14T03:51:42Z before scoring.

W520 used mapped order on passage flanks and W187 compared physical side splits. Targeted searches of notes/IDEAS.md and data/research-map.json for free spans, ordered omissions, absence intersection, inventory/panel overlap and shared distinct ranks found no identical comparison. All nine panels and the known copies are exposed. The unexamined prediction here is an upper tail for within-panel overlap between the remaining maximal runs.

Use Batch 32 E, A and M. Reuse W520 inputs/design for the JSON, corpus.py, CSV and atlas checks, independently rebuild physical triangles and interval complements. Drop only raw c0, retain body glyph 66, rank the 83 body values ascending. Fix body [0,24) and both legs of all 18 atlas pairs. For each panel uniformly shuffle its entire remaining multiset together, rejecting the panel on any adjacent double including fixed seams. No bridging. Short free runs still donate to the shuffle. Score all unordered pairs of different maximal free runs each length ≥5 in the same panel. Sum squared distinct intersection counts over pairs and panels. Also give 83 minus both distinct sizes plus intersection, raw panel terms and totals omitting each panel (diagnostics only). Check 83-bit masks against ordered rank pairs including diagonals counted across eligible runs, check tiny exhaustive multiset shuffles with ties.

One primary contrast, Holm .05 for menu one. Inclusive (1 + number ≥ score)/(1 + draws). Seed Python Random by big-endian SHA256(W657|arm|replicate), replicates from zero. For each of 24 positive and 24 independent negative M packets use 199 independent M references each, same fixed positions and margins. Positive only, propose 10,000 uniform unordered pairs of free positions pooled over eligible panels within panel, reject doubles and accept only strict score increases. Require ≥18 positive and ≤2 negative calls plus successful replay before inference. Use 999 M packets for eyes. Calibrated hit SIGNAL for structure alone, calibrated miss NOTHING, failed checks or poor calibration UNCLEAR. No fitted search, reading or recovery gate.

### Follow-up 1 — Exact null and conditional information
Fixed 2026-12-14T03:53:29Z.

Independently count all legal M arrangements for each contributing panel. Allocate ranks across free runs with multiplicities, count legal internal orders by inclusion-exclusion for equal neighbors and the actual seams, then convolve independent panels. Check tiny counts against enumeration and compare exact inclusive tail, moments and ties against simulation. This audits the same one contrast. Also condition on the observed distinct counts of both eligible runs per panel and ask how much overlap can still vary. Report the resulting support and descriptive tail, without promoting a new hit. Where only two runs cover the pool, inclusion-exclusion forces this overlap so a score can reflect marginal diversity alone. Distinguish fixing lengths from fixing distinct counts.

### Follow-up 2 — Independent count audit and power away from the ceiling
Fixed 2026-12-14T03:55:39Z.

All strict-gain plants reached 964. Check every exact overlap and diversity bin via a separate recursion. Deal the first span by remaining rank counts and initial multiplicity, treating seam ranks individually and ordinary ranks as exchangeable. Deal any short span while retaining which ranks appeared in the first. Count the last run by sequential legal choices, without glue or endpoint subtraction. Check exact equality to Follow-up 1 including probes on three runs. Verify the total by Cartesian product and the exact calibration of inclusive thresholds. For finite-simulation power use the binomial chance of ≤49 exceedances in 999 given each possible score, at the same upper rule. Tilt M by a factor r per shared distinct rank (not per square), r in {1, 1.25, 1.5, 2, 3, 4, 8, 16}, for all six panels, E3 alone and all except E3. Also give single-panel ceiling power when that panel alone is maximally shared, with others M. No new Eye test or tuned thresholds. These are sensitivity models for less extreme plants.

### Follow-up 3 — Does the boundary matter once local order is preserved?
Fixed 2026-12-14T03:57:33Z.

E3 has an unexpectedly small contribution relative to M. As a sensitivity check, condition on each panel’s ordered free pool up to cyclic shift and reversal. Put the transformed pool back into all its original holes, discarding illegal arrangements including seam doubles. Under M all legal members in the orbit are equiprobable (constant stabilizer). Enumerate these members and convolve panels exactly. Recount via a sliding frequency table versus direct sets on each legal cut, and check stabilizers. This retains short-range structure across the artificial concatenation as well as within each run. Report both inclusive tails of the original total, plus E3, and compare the actual overlap to its range across cuts. For a second spatial scale, divide each free run separately into consecutive full blocks of five from its start, leave remainders in place, uniformly permute the panel’s full blocks without reversal and reject any seam doubles. Use 9,999 independent legal packets (arm blocks), preserving all short runs, and check the same scores. No new discoveries from opposite tails, named panels or alternative nulls. The primary upper rule stands.

### Follow-up 4 — Could E3 mask sharing elsewhere?
Fixed 2026-12-14T03:58:35Z.

Check sensitivity on the identical six pairs using the exact M product law. Consider four upper scores jointly, counting the original once. (1) sum of squares, (2) sum of overlaps, the likelihood ordering under the common sharing tilt, (3) sum of overlaps standardized individually by exact M mean and SD (round weights 1/SD to nearest millionth before combining), (4) largest single-panel surprise measured by smallest exact inclusive marginal upper probability. For each of the 529,200 possible six-tuples (verify count), take the minimum inclusive marginal tail across scores, then its inclusive lower CDF under the full null for exact menu adjustment. Also give Holm. Check the first two separately by convolution. Compare exact .05 rejection probabilities separately and jointly for r=1,2,4,16 in the three models from Follow-up 2, using identical rejection regions. Replay the 24+24 existing synthetic packets under the four-score minimum with their 199 surrogates, and 999 for the actual packet, repeating selection every time. Only descriptive robustness and power, no second chance at a primary hit.
Arithmetic correction 2026-12-14T03:59:04Z before running: 14 × 6 × 27 × 10 × 3 × 4 = 272,160 tuples.

### Follow-up 5 — A small compulsory inventory
Fixed 2026-12-14T03:59:53Z.

Distinguish "at least k signs must recur" from a soft preference. In each active panel designate k distinct ranks from its free multiset with multiplicity ≥2. Require each designated rank to occur in both eligible runs. Determine which choices are feasible, how many choices the observed packet admits, and the exact law of overlap after drawing a uniform feasible subset and then uniform M conditional on that subset. Exploit exchangeability among equal-multiplicity ranks away from seams. Audit via a combinatorial identity: summing legal masses over k-subsets must multiply every h-overlap bin by choose(h,k). Verify the k=0 distribution, individual maxima and tiny labeled enumeration. For k=1,2 uniformly imposed across all active panels (the common feasible range), and every feasible k on E3 alone, give primary test exact power and probability of score ≤167. Use the same exact M threshold, no new positive claims. Compute the largest compatible common k and E3 k, separating deterministic support from probabilistic sensitivity. No alphabet names or keys are inferred.

### Follow-up 6 — Is weak power intrinsic to a small compulsory set?
Fixed 2026-12-14T04:01:03Z.

For the two all-panel k models in Follow-up 5, bound power for **any** size-.05 test, including ones using the complete packet. A fixed required subset gives the M likelihood times the indicator of its inclusion divided by its M inclusion probability. Average over all feasible subsets. The resulting ratio depends only on the observed shared counts per exchangeable class. Multiply independent ratios and use the most powerful randomized likelihood-ratio cutoff, allowing partial rejection at ties. Evaluate via splitting the Cartesian product in two and accumulating upper tails, with exact rational comparisons. Independently check the bound via .05 times the cutoff plus the M expectation of positive excess above it, and normalization via both M and forced distributions. Give the observed ratios descriptively. This is a power bound for specified synthetic alternatives only, with no reassignment of the W657 result.

### Follow-up 7 — Exhaust the length choices
Fixed 2026-12-14T04:02:18Z.

Evaluate the same within-panel square statistic for every distinct nonempty minimum-length rule, using all maximal free runs. Group identical pair sets. Enumerate the exact joint M law for the three panels with three runs by distributing the doubletons and counting legal orders. Check against independent sequential counts of legal strings. Combine with the already verified two-run laws. Compute marginal inclusive upper and lower tails and the exact chance of a tail at least as small anywhere in this two-direction length menu by propagating the survivor mass through nested cutoffs. Validate the first five cutoffs by Cartesian product and all cutoffs by resampling 9,999 M packets (arm lengths). This tests whether dropping short runs hides broader overlap or an opposite effect. Retrospective diagnostics only, no primary regrading. If nothing survives, stop varying spans. Subdividing the runs, moving the registered copies or linking different panels would change the question.

### Follow-up 8 — Independent verification of the full length menu
Fixed 2026-12-14T04:03:37Z.

Because the retrospective two-sided menu is close to .05, independently deal the three short panels position by position, tracking each repeated rank’s first run and its second use. Compare joint histograms to the allocation method. Evaluate the full menu again by splitting the product at length 11, integrating over the legal central interval of the subtotal for each suffix combination. Demand integer agreement on the full numerator and denominator. No extra cutoffs or inferential use.

## What was run

Run from the repository root with stock Python 3.9.6, standard library only. Each script writes its corresponding JSON under `results/work/W657/`. The scripts use one process at a time in this reproduction order.

```sh
for script in screen657 exact deal power spatial menu required bound lengths check_lengths
do
  python3 -B "scripts/work/W657/$script.py" || exit 1
done
```

| Script | Receipt | Wall seconds |
|---|---|---:|
| screen657 | screen | 84.69 |
| exact | exact | 15.72 |
| deal | audit | 18.13 |
| power | power | 2.67 |
| spatial | spatial | 5.60 |
| menu | menu | 24.06 |
| required | required | 4.38 |
| bound | bound | 4.45 |
| lengths | lengths | 17.63 |
| check_lengths | length_audit | 69.03 |

Times are measured inside each successful run. The initial interval sort mixed lists and tuples and stopped before the test. The independent dealer originally retained zero-weight states, detected by tiny enumeration before its full run. Both implementation issues were corrected without changing the rule. No sampling or enumeration caps.

The generator uses `positive`, `negative` and `swaps` with replicate i = 0…23. Reference replicate j uses arm `positive-i-ref`, `negative-i-ref` or `eyes-0-ref`, j starting at zero. The reference law is identical after planting because the swaps leave all margins and seams fixed. The two later simulation arms are `blocks` and `lengths`, replicates 0…9998.

## Results

### One primary comparison

The two carriers, reconstructed values, physical positions and independent gap boundaries agree. The atlas and first 24 cells per body fix 363 + 216 positions, leaving 448 of 1,027. Natural order below. Intervals are zero-based, end excluded. Stars mark runs shorter than five. Columns a,b are the two distinct counts, h is the number shared, and the absent column counts ranks missing from both spans out of 83. The last two columns drop that panel from the observed and all 999 simulated totals. These are influence diagnostics.

|Panel|Free intervals|a,b|h|Absent|h²|M mean h²|Drop total|Drop upper p|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|E1|24–52, 77–98|22,20|8|49|64|56.20|103|.990|
|W1|24–28*, 56–59*, 86–102|—|—|—|0|0|167|.966|
|E2|24–33, 61–64*, 96–117|9,18|1|57|1|4.64|166|.963|
|W2|24–101|—|—|—|0|0|167|.966|
|E3|24–62, 90–136|28,34|9|30|81|220.27|86|.434|
|W3|24–123|—|—|—|0|0|167|.966|
|E4|24–56, 107–118|27,11|4|49|16|15.29|151|.970|
|W4|24–33, 66–67*, 110–119|9,9|2|67|4|1.59|163|.970|
|E5|24–32, 100–113|8,11|1|65|1|3.40|166|.966|

W1, W2 and W3 each have one eligible run and no comparison. The other six have one pair each. Their h values sum to 25 and their squares sum to **167**. Each absence entry equals 83 − a − b + h, independently checked by set complement. For instance E3 shares ranks 1, 8, 22, 31, 35, 41, 56, 59 and 81. All rank lists are in `screen.json` under `detail`.

The primary simulation used 10,599 M packets including 48 control starts and their 9,552 references, with 177,342 panel attempts. The plant proposal list contains 6,474 within-panel pairs, including short-run cells in contributing panels. Across 240,000 attempts, 605 strict improvements were accepted (20–31 per plant). All 24 plants reached 964, the exact ceiling, each with p = 1/200. Negative cases 2 and 14 called at 8/200 and 9/200, exactly two calls. Every scored packet agreed under masks and ordered rank pairs. In the Eye comparison 965 of 999 draws were at least 167, including one tie. The inclusive p is **966/1000**, with simulated mean 297.22 and SD 77.18.

Tiny cases use two length-five holes with fixed neighbors 0,1,2. Legal score:count histograms were {1:1756, 9:10582, 25:6084} on 0011223344 and {0:3744, 1:20424, 4:41472, 9:36504} on 0011223456. The maximum ties alone give tails 6084/18422 and 36504/102144. Enumerating distinct strings avoids treating duplicate permutations as extra observations.

### Follow-ups 1 and 2 — Exact distribution and sensitivity

For each rank, allocate its copies to the free runs. Within a run a rank of multiplicity m supplies j blocks with signed coefficient (−1)^(m−j) times choose(m−1,j−1) for j from 1 to m. Interleave the blocks by multinomial counts. This inclusion-exclusion cancels every word with an equal adjacency. Subtract orders with a forbidden endpoint by fixing the offending copy, reducing its count and applying the same boundary restriction to the remainder. Restore the double subtraction for both ends. The relevant left and right seam labels are distinct. The independent dealer instead forbids each double at the time of drawing, grouping equivalent unused labels. Both agree on every one of 603 nonempty (h,a,b) bins across the six panels, both tiny histograms and their respective overlap counts. Nine additional three-run brute-force controls passed the dealer.

Independent panels give 958 possible totals from 0 to 964. M mean **301.375**, SD **77.744**, tie probability .001699, upper **.973001**. The first exact rejecting total is 439 (tail .049184 versus .050334 at 438). The exact null call probabilities for the 999- and 199-reference rules are .049423 and .049426. E3 accounts for 86.97% of the variance. Removing it leaves 86 against mean 81.11, exact upper .40634. Its own low h² pulls the original score down.

The null fixes span lengths. Conditioning also on distinct counts fixes h = a + b − pool diversity in E1, E3, E4 and E5 because the pair covers the entire free pool. Only ranks exclusive to a short excluded run can change the union elsewhere. At the observed diversities E2 permits h = 0,1,2 and W4 permits 1,2. Together these leave just totals 163,164,166,167,170. Conditional mean 167.10, tie probability .46744, upper .73495. The absence and presence overlaps cannot provide two independent tests.

For the sensitivity model, each M packet has weight proportional to r raised to the sum of h on affected panels. The finite reference probabilities integrate the binomial tail over the exact packet law.

|r|All six|E3 alone|Other five|
|---:|---:|---:|---:|
|1|.049|.049|.049|
|1.25|.165|.126|.070|
|1.5|.336|.231|.091|
|2|.666|.456|.136|
|3|.945|.767|.220|
|4|.992|.902|.291|
|8|1.000|.994|.468|
|16|1.000|1.000|.613|

Forcing one panel to its maximum while the others follow M gives 999-reference power .351, .076, approximately 1, .177, .052 and .056 in contributing panel order. Detection of every extreme plant says little about small local changes.

### Follow-ups 3 and 4 — Local order and imbalance

The dihedral control retained 96, 62, 156, 84, 33 and 42 transformations respectively. Each stabilizer was trivial. Across 108,101,081,088 legal combinations the total had mean 326.76, upper .92254 and lower .08183. E3 ranged from 8 to 22 shared ranks, with 22/156 legal cuts at or below nine. Local block shuffling gave total mean 313.89, upper .9766 and lower .0262. Its E3 lower tail was .0209. The low side depends on how much ordering survives. No low-side tail was the original prediction.

Across 272,160 possible overlap vectors the individual upper tails were .97300 for squares, .94041 for the sum, .77726 for the standardized sum and .75249 for maximum single-panel surprise. W4 had the smallest marginal panel tail (.27055). Holm gave 1 on all four. Joint minimum-tail adjustment gave .91290 exactly and .894 on replay (893/999 at least as extreme, 15 ties). The four-score replay detected 24/24 extreme plants and 0/24 negatives. All 49 reference histograms for the original score reproduced. For r=4 outside E3, exact power rose from .291 for squares to .915 for the standardized sum and .874 for the joint test. Thus increasing sensitivity elsewhere still yielded no excess.

### Follow-ups 5 and 6 — How small an inventory can hide?

|Panel|Free ranks with two or more copies|Shared|Compatible unordered pairs of compulsory ranks|
|---|---:|---:|---:|
|E1|13|8|28|
|E2|5|1|0|
|E3|26|9|36|
|E4|9|4|6|
|W4|2|2|1|
|E5|3|1|0|

Every subset of the repeatable ranks is feasible in some legal M arrangement, verified by positive counts including the full set. For the actual data any subset of the h shared ranks works. The largest common inventory size is **one** when the rank identities may differ by panel. E3 alone permits nine. This argument uses literal presence, without relabelling. The counts over designated subsets recover the M mass in each bin multiplied by choose(h,k). Two tiny labeled examples checked the exchangeability calculation.

For uniform feasible subsets chosen independently per panel followed by conditional M, the exact upper test has only .0891 power for k=1 and .1567 for k=2. The corresponding chances of totals ≤167 are .00966 and .00209. The latter is positive because an aggregate total loses the separate E2 and E5 constraints. Requiring nine ranks on E3 alone gives power .4392. It takes 14 there to exceed .8, already incompatible with the observed nine.

For any subset S, write B(S) for the event that it is shared. Its conditional likelihood ratio against M equals the indicator of B(S) divided by M(B(S)). Average these ratios over subsets, then multiply across panels. The ratio is constant within each class of observed split counts by multiplicity and seam identity. No other feature of a packet can improve discrimination for these specified laws. Rejecting in descending ratio order, randomizing the last tie to give size .05, yields the following upper bounds. The reverse sweep independently evaluated .05c + E under M of max(ratio − c, 0) at the cutoff c and agreed exactly.

|k|Best possible power|Ratio cutoff|Observed ratio|
|---:|---:|---:|---:|
|1|.272576|3.70082|.47655|
|2|.922850|3.98699|0|

Even the best possible test has low sensitivity to one compulsory sign under this particular distribution. A pair in every panel is contradicted directly by the observed counts. These statements do not cover a prespecified sign, a subset of panels chosen by an independent mechanism, or a common alphabet transported through an unknown map.

### Follow-ups 7 and 8 — Complete length sensitivity

Each row lists the largest threshold giving the same pair set. Five belongs to the row for eight. No threshold above 38 has a pair.

|Minimum|Pairs|Score|Exact upper|Exact lower|
|---:|---:|---:|---:|---:|
|38|1|81|.99357|.01887|
|21|2|145|.97591|.02740|
|11|3|161|.97095|.03258|
|9|5|166|.97059|.03132|
|8|6|167|.97300|.02870|
|4|7|168|.97367|.02773|
|3|11|170|.97425|.02683|
|1|13|170|.97453|.02657|

All eight upper tails exceed .97. The smallest of the 16 directional tails was the lower E3-only tail. The exact chance of a minimum this small or smaller was **.05036498**. The simulation found 533/9,999, plus-one .0534. A separate position-by-position count matched all three short-panel joint distributions. Splitting at length 11 gave 3,780 prefix combinations and 4,392 distinct suffix profiles. Integrating their central intervals matched the original survivor calculation exactly, including its integer numerator and denominator. This retrospective menu gives no independent validation for an opposite-direction effect.

## Limits

This is a calibrated miss for unusually high literal sharing under M on six within-panel pairs. The panel shuffles assume exchangeability outside the fixed masks subject to counts and no doubles. They need not approximate a particular cipher. The known copies and all nine panels were already exposed. The low E3 value, conditional calculations and sensitivity models were explored after the primary test. No plaintext or key trial was performed.

## Next

No further W657 run proposed. I stopped before an hour because the full M distribution, all nonempty length choices, the diversity constraint and all compulsory inventory sizes per panel have been counted. Further simulation would approximate known numbers. Moving the masks, breaking maximal spans into windows or transporting signs between panels would each require a different prediction.

WORK_SUMMARY id=W657 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16
