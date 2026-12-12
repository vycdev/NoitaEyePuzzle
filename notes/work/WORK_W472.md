# W472 — Separate a preference for varied signs from double-letter encoding (Codex worker, GPT-6, 2026-12-11T23:58:47Z–2026-12-12T00:49:21Z UTC)

## Result

The fresh controls separated the declining preference from ordinary draws and dedicated double-letter signs in both languages.
The Eyes scored −8.05 against cutoffs of 79.08 and 20.06 (one-sided p=.660). Lag 2 had fewer returns than expected, but lag 4 had more than twice the expectation.
Removing copied paths left a score near zero. The first and second groups of panels pointed in opposite directions in both views.
A larger replication exceeded the Finnish false-positive limit, and changing the sign pools weakened detection. The miss gives no support for this preference and cannot identify the doubling convention.

## Test as fixed before running

Fixed 2026-12-11T23:59:49Z. I2329-1 in GATHER_2329 suggests that avoiding repeats beyond adjacent doubles leaves a declining deficit. IDEAS I2237-9, I2244-5, I2295-4 and the lag 2 deficit bootstrap, the research-map short-return windows and step 1248 overlap in gap counts. W456 tests joins and W459 rare-sign neighbors. I found no calibration of this weighted deficit against both rivals. This is a new contrast on previously studied panels.

Use W459 plants.source and draw unchanged for K, word starts in XVII–L, top four internal consonant pairs from I–XVI, matched 83-rank pools and exact packet-wide cyclic draw inventories. Keep its joint eligibility including unused O for matching. Use A for ordinary and variety, D for dedicated. Shuffle each letter's inventory online drawing with probability proportional to remaining count, zero for adjacent, times 3,6,9,12,15 over 20 for most recent distances 2 through 6 in variety only, otherwise one. Reset memory per panel, include W459's external synthetic 66 as preceding sign, keep inventory across panels. Restart the entire draw on dead end up to 256 times, replace entire triple on failure, cap 4096 source attempts per triple. Log rejections. Seed Python Random by big-endian SHA256 of W472|arm|case with phase and language in arm and zero-based case. Use separate streams for sources, arms and nulls.

Count consecutive occurrences of the same sign at lags 2–6 with both clocks ≥24. Score S = sum over lags of (7−lag) times (N mean count minus observed). One contrast. N shuffles each unfixed panel multiset uniformly with rejection of any adjacent equal signs including seams, independently across panels and trials, 100000 tries per panel draw. Fix only the lead (external in W459, clock 0 for E). Use 99 N per plant. In each language take the larger nearest-rank 95th percentile (31st of 32) of ordinary and dedicated training scores. Strict exceedance is a hit. Freeze both thresholds before 32 fresh triples per language. Require ≥24 hits for variety and ≤3 in each rival separately in each language. Failure leaves mechanism UNCLEAR, no E interpretation. Score blind to source and arm by a common function on labels alone, no claim of file isolation.

Cross-check E via corpus.triangles and CSV, discard raw c0, clock 0 = 66, natural order. Only on calibration pass test E with 999 N, require S above both thresholds, inclusive lower tail on weighted returns (1 + ties or lower)/1000 ≤ .05 and S positive separately in first four and last five panels. No fitted key. Independently replay by occurrence lists. Report descriptive sensitivity deleting any path touching either side of any ATLAS span in original coordinates, same shuffles, recalibrated cutoffs for plants. No rescue by sensitivity. No plaintext test.

### Follow-up 1 — independent audit, fixed 2026-12-12T00:01:10Z

Re-read K via W459 audit.read and rebuild A/D strings with regex substitutions. Replay source acceptance and inventories, replicate weighted draws from expanded tickets and every rejection shuffle via explicit Fisher–Yates. Verify hashes, scores, ranks, halves and thresholds independently, including direct original-coordinate mask tests. Tabulate lag components, restart counts and hits satisfying both halves as well as both thresholds and nominal N significance. Treat discrepancies as unresolved until diagnosed. No change to eligibility.

### Follow-up 2 — specificity, fixed 2026-12-12T00:02:36Z

Challenge the trained cutoffs without refitting. On 256 fresh W459 draws per language compare A,D,V to a dedicated-plus-variety rule (DV), a lag-2-only penalty .15 (L2), a lag-2-only hard ban (H2), flat .45 penalty across 2–6 (F), and original cyclic A and D. All stochastic rules use the primary inventories, adjacency, 256 restarts per arm, joint replacement and 99 N. Report hits, nominal rank and joint calls, mean components and counts of nonmonotone profiles. Also compare the suffix-preserving N fixing clocks 0–23 (99 new shuffles) and a second definition counting every matching pair, descriptively only. Use both current thresholds for joint calls. Require V ≥192/256 and A,D each ≤24/256 separately for replication at each language's own primary bar. Any other rule hitting ≥192/256 in both languages shows that this score alone would not identify the declining preference in that menu. No new E selection. Preserve original failures. Distinct from testing full encoders, where a cyclic bank is already inconsistent with other evidence.

### Follow-up 3 — source and allocation decomposition, fixed 2026-12-12T00:04:09Z

Ordinary English training packets frequently pass N. Explain the effect at fixed letters, without selecting mechanisms on E. On all primary A and D validation packets and the same letter tapes under V, split S into four additive contributions. Start with the exact unconditional packet inventory permutation expectation G (no adjacency restriction). Replace that with independent permutation inside each letter, H. For each endpoint pair count its probability of matching with no interior copy using the intervening number of positions in that letter. Split G−H into (a) the change in same-letter pair opportunities relative to globally permuted source letters at a common pooled within-letter collision rate, (b) the change to letter-specific rates and the correction for interior copies. Split the rest into N−G and H−observed. Compute the exact all-pairs counterpart to check the split. Report per-lag and weighted means, matched V minus A, and verify expectation formulas by exhaustive tiny multisets and independent unrestricted draws. Repeat the source-only part with the A source assigned pools proportional to frequency (one each, repeatedly give next rank to maximal count/(size+1), alphabetical ties, cyclic counts), to separate alphabetic allocation effects. This is diagnostic only.

### Follow-up 4 — transfer and copying, fixed 2026-12-12T00:06:00Z

Only if eligible, audit the original E decision against a suffix-only N fixing the first 24, and against a null freezing the entire atlas union in addition to those 24. Permute remaining cells independently within each panel, reject any adjacent repeats including seams. For the latter reference score only wholly free paths. Also repeat primary N with more draws. Use 19999 packets for each of the three references. Report the original S and rank, both possible 4/5 splits, alternating east/west, each leave-one-out S, all-pairs counts and the lag 3–6 weighted component excluding lag 2. Require S and the 3–6 component positive and significant across all three references with Holm six, and both split conventions and east/west positive, for descriptive corroboration. No upgrade from a failed primary. Replay the counts by occurrence lists. Keep thresholds tied to primary N, other nulls are sensitivity analyses only.

### Follow-up 5 — exact conditional power beyond lag 2, fixed 2026-12-12T00:07:51Z

The main score misses and lag 2 looks unlike lag 4. Test how much information remains **at the observed lag-2 count**, with no assumed pools. This exploratory control uses a different, explicit variety law. In each suffix, alternate six mutable cells and six fixed cells at each of 12 common offsets (partial blocks allowed). Fix all other positions including atlas cells in a second view, where only intact paths count. Condition separately on each mutable block's multiset, no adjacent repeats including seams, and the pooled number of first returns at lag 2. Compare uniform words U and a finite Gibbs law R assigning each word the product over scored first returns of .15, .30, .45, .60, .75 for lags 2 through 6. The lag-2 factor cancels. No fitted key, no assumption R equals the online W459 variety arm. Every scored path touches at most one mutable block, so enumerate its permutations, then convolve exact integer counts by lag-2 count and remaining weighted returns (4,3,2,1). At observed lag 2, compute inclusive lower tail under U (deficit), upper under R (excess), and R power of the largest nonrandomized lower-tail U test of size ≤.05. Also report the reverse power. Apply Holm over 48 tails (12 starts × two masks × two directions). Require corrected rejection in both views in the same direction with corresponding nominal power ≥.75 for a robust discrepancy within this conditional model only. Verify against direct exhaustive tiny words, and audit the observed counts by another route. No upgrade of primary verdict.

### Follow-up 6 — remove six-cell conditioning, fixed 2026-12-12T00:10:23Z

Four full block offsets reject R, none masked, with low masked power. Remove the arbitrary block conditioning while preserving each panel's suffix histogram, lag-2 count, openings, no adjacency and, in the masked view, every atlas site. For both views test U and R of Follow-up 5 on unrestricted free positions within each suffix, T unchanged. Use an exchangeable Monte Carlo rank. Take 8192 reversible within-panel Metropolis swap proposals from E to a hub and 9999 independent 8192-step continuations from that hub. Including E, these endpoints are exchangeable under the stated law by detailed balance, even if mixing is poor. Repeat with independent hub and 32768 steps. Use lower T under U, upper under R, Holm eight. Require both lengths and both views corrected ≤.05 in a direction to call that conditional law discrepant. No assumption of fresh evidence. Check against independent direct rejection from shuffled panels under U, audit endpoint counts by occurrence lists, check proposal ratios against whole-word weights on tiny examples, and report immobility and score spread. Recompute Follow-up 5's exact tails independently by polynomial multiplication. This conditional analysis concerns the specified product law only and cannot rescue primary.

### Follow-up 7 — matched panel inventories and flatter pools, fixed 2026-12-12T00:12:47Z

W459 allocates roughly equal numbers of signs per letter, which can produce very unequal sign counts. Also the main draw permits a different per-panel histogram across A and V. Challenge both choices on identical source tapes. Generate a fresh 128 training and 256 validation W459 draws per language. Cross original and frequency-proportional allocations with packet-wide and per-panel inventories for A/D/V. In proportional allocation reserve four singleton signs for D's dedicated pairs, give each ordinary letter one sign (two if it occurs doubled in a panel), then maximize count/(size+1) repeatedly, alphabetical ties. Randomly permute the ranks and require the base cycle legal at all seams. Per-panel inventories are precisely the continuous cyclic counts in each panel, restart a stuck panel only. For A and V they are identical. In all four settings use the primary N, 99 draws. Compare frozen primary thresholds and the two-language joint rule, and independently retrain each condition on its 128 (122nd of 128, larger rival). Use 192/256 and ≤24/256 again. Also record S without lag 2 and its own calibrated hits to test the incremental evidence, and measured pooled sign collision rates versus E. Report all four cells, no selection or re-test of E. Mere greater resemblance in one marginal never establishes a source law.

### Follow-up 8 — can product weights stand in for the online rule? Fixed 2026-12-12T00:14:18Z

Apply the same per-panel conditional R upper-tail test to the original 32 validation packets per arm/language in both views. Use 8192 steps, 999 siblings and the exact same T. Use its nominal .05 as a classification rule, with no claims about separate packet significance. To serve as a detector of missing online variety, require ≤3/32 V rejections and ≥24/32 each A,D in **each** language. Separately test U lower tails by the same design for evidence beyond the lag-2 count, reversing the hit criteria (≥24 V, ≤3 A,D). Verify all original packet hashes and endpoint scores. No invocation of E and no inference about the online model from a proxy which fails transfer.

### Follow-up 9 — direct conditional replay and penalty strength, fixed 2026-12-12T00:15:06Z

The hub test appears to reject R. Verify the direction without local moves, finite-chain assumptions or a score approximation. Independently sample each panel from uniform free permutations by rejection of adjacency and lag-2 changes, then accept with probability equal to its product of lag 3–6 factors. The product separates by panel, so nine accepted draws form one exact conditional draw. Use 19999 packets for each view and each strength s = 0, .25, .50, .75, 1, replacing each factor f by 1−s(1−f). Use exact integer Bernoulli draws for each first return. Cap at 1000000 tries per panel draw. Compare upper T tails, Holm ten. Require corrected rejection of s=1 in both views to replicate, report each strength separately without interpolating. Check agreement of U and R means against both hubs to within 1.5 T units. Report nominal upper power against uniform based on the empirical R quantile. These are exploratory conditional sensitivity checks only.

### Follow-up 10 — exact opportunity bound, fixed 2026-12-12T00:15:53Z

In the proportional per-panel cell, no V packet in either language passes the joint rule. On all 256 fresh A/V per-panel inventories in both allocations and languages, compute the minimum attainable weighted first-return total over **all** legal within-letter permutations at fixed panel counts. Disjoint sign pools imply additive costs and adjacency checks by letter (include the 66 seam). Dynamic program over the remaining inventory and recent use per alias modulo alias symmetry. Verify vs brute enumeration on tiny words and reconstruct feasible optimizers. Compare maximum S and joint calls against the same 99 N draws as each actual V packet (common random baseline fixed for all assignments). Larger S in each half also weakly improves the N rank, so the joint bound is attainable. Report separately the ceiling at zero returns, the actual optimum, and realized V with fixed and condition-specific thresholds. Do not fit E.

### Follow-up 11 — information retained by the score, fixed 2026-12-12T00:18:19Z

An optimal assignment need not be likely. For the same per-panel A/V cases, compute the finite distributions of the weighted return total under ordinary and variety draws, conditioning on successful completion. Use a probability recursion over unused counts and previous occurrences, include all prefix and seam effects, and normalize after dropping stuck branches. Different letters and panels factor because the inventories and signs are disjoint between letters. Convolve probability polynomials for the observed cost and compare the best possible equal-prior decision based on the total with a stronger supplied-source likelihood test using all signs. With the source and inventory given, compute the affinity B = sum sqrt(P_A P_V) of the full laws by the same recursion and bracket their equal-prior optimal error by (1−sqrt(1−B²))/2 and B/2. Compare to the exact total-based error (half the sum of smaller masses), record full likelihood calls on the paired actual draws and conditional expected total means. Average over all 256 tapes per cell, never pool distinct sources as extra observations of a single packet. Use tiny exhaustive path probabilities, empirical mean checks and likelihood/affinity inequalities. Label an information loss certified in a cell only if its mean total-based error exceeds the mean full-law upper bound. This stronger supplied-information comparison has no E counterpart.

### Follow-up 12 — can the five-lag shape restore specificity? Fixed 2026-12-12T00:21:50Z

S confuses a gradient with cycling and flat suppression. On fresh W459 tapes test whether the actual five-lag **shape** separates them across disjoint runos. Use the same nine arms as Follow-up 2, nominal allocations, full paths only. Fit on 256 packets per arm from XVII–XXIV, set thresholds on 128 from XXV–XXXIII, validate on 256 from XXXIV–L. No text shared across these three phases. Keep 99 N, original source/matching caps and SHA streams. Use W459 words(split) to locate cuts. Within a phase word windows may overlap. Train one independent Poisson working model per arm/language with rates (1+sum observed)/(1+sum N means) by lag, multiplying the packet's N means by the rates. Score both variety versions by the best of V,DV log likelihoods minus the best of the other seven. This is a fixed synthetic classifier, with no Poisson p-value claim. Compare with S and with the same classifier restricted to just A,D as rivals. Use each classifier's own larger 122nd/128 rival score across its training rivals, test strictly above. Also report S with only A,D calibrating, and with all seven. Require ≥192/256 in V and DV and ≤24/256 in each declared rival in each language, separately by classifier. No tuning or application to E. Re-evaluate the decisions by direct Poisson deviance and independent ordering of calibration scores.

### Follow-up 13 — tighter information bound, fixed 2026-12-12T00:23:05Z

The affinity upper bound for proportional English pools exceeds the error of the total-only classifier. Tighten this without changing the prior result. For each per-panel A/V pair, round the log ratio log(pV/pA) of each individual draw to the nearest 1/8 nat before summing (include unscored positions). Compute the successful-word mass distributions of this integer sum under both laws by recurrence and convolution. Half the overlap gives the attainable error of an explicit statistic and an upper bound on best supplied-source error. Also compute a version omitting all choices through clock 23 to isolate prefix information. Keep the same 256 tapes and require the bound with prefix omitted below the total-based error as well before claiming a loss inside the scored suffix. Roundoff in probabilities is numerical. Verify against independent brute paths on small inventories and verify normalization. No target access.

### Follow-up 14 — audit of compiled controls, fixed 2026-12-12T00:25:38Z

Reproduce the compiled synthetic score inputs using saved seeds and independently reconstructed weighted choices, draws and lag counts. On every Follow-up 2 case verify shuffles and alternative views. On all inventory and shape cases verify calibration inputs, bar decisions and observed lag counts. Independent rank calculations must match exactly. Check that native compilation, Python imports and stored artifacts remain confined to the item.

### Follow-up 15 — online choice at the observed sign counts, fixed 2026-12-12T00:38:03Z

The product proxy rejects genuine Finnish online plants. Test the other limiting case directly, with **every free sign available** and exactly the E panel histograms, no hidden letter assignment. Freeze first 24 alone and first 24 plus atlas, use the same intact path masks as Follow-up 4. In chronological order draw remaining free inventory in that panel with the W472 online weights interpolated as in Follow-up 9 at s = 0, .25, .50, .75, 1. Include all actual prior signs (including fixed ones) in last-six memory. Forbid matches to the preceding sign and any immediately following fixed sign. Restart a stuck panel, cap 100000 tries. Generate 19999 packets per view and strength. Replay the 19999 matched N packets from Follow-up 4. Report rejection of high weighted returns in E under online arms, Holm ten. Require corrected rejection in both views before treating any one strength as discrepant in this freely chosen-sign model. Separately report power of the original strict joint score rule with each fixed baseline, N significance and both halves, using the masked thresholds in that view. Require ≥75% s=1 and ≤9.375% s=0 for sensitivity. This control fixes histograms and fits no key. Verify sampler weights by independent expanded tickets on the first 32 packets per cell and verify all counts by occurrence lists. No change to the primary verdict.

### Follow-up 16 — carrier and counting conventions, fixed 2026-12-12T00:40:16Z

Complete the sensitivity check with independent calibration for all endpoint equalities (even with an intervening return), and for a fixed 24-cell prefix rather than lead-only N, in a 2×2 table. Use the same 128 W459 triples as primary, no fresh validation claim. Common 99 shuffles per packet within each framing, 999 for E. Preserve the exact primary random streams for lead-only and use separate SHA arms ending in P24 for prefix-fixed. Replay every original full score and rank, freeze each view's own training thresholds before checking that view's validation packets, same criteria as primary. Report validation, and E for passing cells only. No selection, retesting credit or rescue. This final check closes the ambiguity between return counts and equality counts and matches the prefix sensitivity to its own synthetic controls.

## What was run

Reproduce at the repository root with installed Python 3.9.6 (standard library) and clang++ C++17 on Darwin arm64. Use one job at a time for this recipe. The study overlapped at most two single-thread workers. The compiler launcher initially reported a blocked external xcrun cache write. It returned success. The final build script invokes installed command-line tools directly when available, rebuilt cleanly and loaded all six libraries. Temporary build products were removed from generated/work_W472/. No downloaded inputs.

```sh
mkdir -p generated/work_W472 results/work/W472
sh scripts/work/W472/build.sh
for f in main verify challenge source transfer exact poly hub inventory proxy direct ceiling information shape rounded recheck free conventions
do
  python3 -B "scripts/work/W472/$f.py" || exit 1
done
```

All scripts above live under scripts/work/W472/. The main command imports W459 plants.py and scripts/corpus.py. The independent verification also imports W459 audit.py. Inputs were the two verse texts pg5186 and pg7000 in data/reference_texts/, data/derived/{messages.json,trigrams.csv} and results/eye_passage_context_atlas_20261029/ATLAS.json. W459 chose ll/tt/mm/ss in English and ll/tt/kk/nn in Finnish. It uses 79 base ranks allocated round-robin up to common demand, with four more attached to distinct matched hosts in A and reserved for the dedicated pairs in D. These are fresh word-start draws from the same editions, so passages can recur. A synthetic row has one external 66 followed by lengths 98,102,117,101,136,123,118,119,113. E has those same lengths **including** clock 0, after dropping c0. The comparison respects the inherited one-position difference. All paths stay within panels E1,W1,E2,W2,E3,W3,E4,W4,E5.

Results in results/work/W472/ are JSON. Main uses arm strings train or test + EN or FI + source, A, D, V, NA, ND, NV. E uses eyeN case 0. Native streams use 64 bits from a fresh SHA-seeded Python Random for each named case. fast.cpp uses MT19937-64, direct.cpp uses a separate 32-bit generator and modulo rejection. Primary receipts store S and halves multiplied by the number of shuffles, null totals (not means), and inclusive rank numerators. The primary run took 362.8 s, independent replay 521.8 s. The primary source code checked both E carriers before calibration and ran the statistic only after both passes.

## Results

### Frozen test and replay

| Language and view | 95th A | 95th D | Fresh A / D / V above larger | Fresh A / D / V meeting full decision |
|---|---:|---:|---:|---:|
| EN | 79.08 | 73.54 | 0 / 1 / 32 | 0 / 1 / 32 |
| FI | 20.06 | 18.37 | 2 / 3 / 32 | 0 / 0 / 28 |
| EN masked | 46.39 | 40.44 | 3 / 2 / 31 | 3 / 2 / 31 |
| FI masked | 14.38 | 26.61 | 2 / 1 / 32 | 0 / 1 / 23 |

Denominators are 32 per arm. Full decision requires **both** language cutoffs for the view, nominal shuffle significance and both halves positive. The calibration criterion uses the preceding column. All thresholds were stored before validation. All 128 triples completed with 54 A, 15 D and 58 V dead-end restarts and no exhausted restart budgets. Largest number of shuffle tries for any panel was 283. Both scorers agreed on 384 plants, 38,016 plant nulls, E and 999 E nulls. The second pipeline reused W459 draw for candidate acceptance, recomputed source strings using independent parsing and pair marking, and reproduced all expansions, draws, panel hashes, counts and ranks. No manual classification, decryption or key estimation.

| View | First returns at distances 2,3,4,5,6 | N means | S | First four / last five | p |
|---|---|---|---:|---:|---:|
| E | 4,9,21,9,11 | 9.58,9.45,9.24,8.92,8.69 | −8.05 | −13.12 / +5.07 | .660 |
| E masked | 4,4,6,5,7 | 5.05,4.85,4.50,4.26,4.00 | −0.33 | +1.01 / −1.33 | .546 |

In the main test, lag 2 contributes +27.89 but lag 4 contributes −35.27. Fifteen of 21 lag-4 paths touch the atlas. The weighted total was 148 against N's 139.95. All three primary requirements fail. This is a miss for a **deficit**, with no implication that dedicated signs were used.

### Follow-ups 2–3 · what separates the controls?

challenge.py (109.4 s) used 512 fresh tapes × nine arms × two sets of 99 nulls. Cells are counts out of 256.

| Arm | EN own / N / joint | FI own / N / joint | EN / FI own with prefix fixed | EN / FI own all pairs |
|---|---:|---:|---:|---:|
| Ordinary A | 20 / 138 / 20 | 34 / 5 / 0 | 16 / 42 | 26 / 34 |
| Dedicated D | 9 / 122 / 9 | 27 / 1 / 0 | 11 / 27 | 13 / 31 |
| Variety V | 255 / 255 / 255 | 256 / 255 / 192 | 254 / 256 | 255 / 256 |
| Dedicated + variety | 256 / 256 / 256 | 256 / 253 / 182 | 256 / 256 | 256 / 256 |
| Lag 2 only | 112 / 242 / 112 | 192 / 123 / 3 | 106 / 199 | 130 / 198 |
| Hard lag 2 | 140 / 252 / 140 | 238 / 179 / 15 | 139 / 244 | 155 / 241 |
| Flat .45 | 243 / 256 / 243 | 256 / 241 / 97 | 242 / 256 | 244 / 255 |
| Cyclic A | 256 / 256 / 256 | 256 / 256 / 256 | 256 / 256 | 256 / 256 |
| Cyclic D | 256 / 256 / 256 | 256 / 256 / 256 | 256 / 256 | 256 / 256 |

Own means clearing the language cutoff alone. N counts nominal p ≤ .05 alone. EN replicates, FI exceeds the 24 false-positive allowance for both rivals. No arm exhausted its restart budget. The V mean deficits were 12.9,9.1,6.0,4.1,0.7 EN and 10.2,6.6,5.9,−0.1,−1.6 FI. Individual profiles rose at least once in 175 EN and 201 FI variety packets. A positive weighted sum does not enforce a descending sequence. Cyclic and flat alternatives show the sum is nonspecific. Per-arm profiles, departures and ranks are in specificEN/FI.json.

source.py (59.4 s) used 567 exhaustive checks and 8,192 independent permutation pairs per language. For n slots, alias counts x and k intervening slots in the relevant inventory, a first return has probability sum of x(x−1) C(n−x,k) divided by n(n−1) C(n−2,k). For G the slots are all packet positions. For H, different-letter endpoints give zero and only occurrences of the same letter count as intervening slots. Using k=0 gives the all-pairs check. Simulated weighted means differed from the formulas by at most 0.28 returns in weighted units (≤1.24 simulation standard errors).

| Mean weighted contribution | EN A | EN D | EN V | FI A | FI D | FI V |
|---|---:|---:|---:|---:|---:|---:|
| N−G | 10.41 | 10.29 | 4.84 | 17.43 | 17.88 | 10.27 |
| Same-letter opportunities | 41.26 | 38.47 | 41.26 | −18.31 | −27.23 | −18.31 |
| Collision rates and intervening copies | −6.77 | −6.92 | −6.77 | 1.25 | 1.49 | 1.25 |
| H−observed | −4.45 | −3.19 | 82.55 | −1.90 | −4.05 | 102.16 |

The two middle rows sum to G−H. At each lag the opportunity term multiplies expected minus actual equal-letter pairs by the pooled probability of an alias match conditional on equal letters. The sign of this contribution reverses with language. Under proportional A allocation G−H still averaged +29.55 EN and −13.78 FI. The within-tape V−A score gain averaged +81.43 and +96.90 respectively. N−G includes the difference between panel and packet conditioning as well as adjacency.

### Follow-up 4 · transfer

transfer.py and fast.cpp took 7.9 s. Counts by start and occurrence-list counts agree in all 59,997 new shuffles. The table shows raw inclusive lower-tail ranks on returns. Positive S indicates avoidance. All six Holm-adjusted p-values were 1.

| What stays fixed | Shuffled cells | S | p | S without lag 2 | p without lag 2 | East / west S |
|---|---:|---:|---:|---:|---:|---:|
| Lead | 1,018 | −8.51 | .674 | −36.47 | .987 | +5.86 / −14.37 |
| First 24 | 811 | −15.67 | .788 | −40.96 | .994 | +3.37 / −19.05 |
| First 24 + atlas | 448 | −5.05 | .663 | −8.68 | .810 | +8.38 / −13.44 |

Neither split convention ever gave two positive halves. Dropping W3 alone turned the lead-only score positive (+1.15), and no omission approached the two cutoffs. All-pairs counting adds one E match at lag 6 in both views. See transfer.json for every split and omission.

### Follow-ups 5, 6 and 9 · lag 2 held fixed

Here T counts the remaining first returns with weights 4,3,2,1. E gives 128 in full and 51 masked. More T means **less** avoidance. These are exploratory checks chosen after the primary observation.

* exact.py (12.2 s) and poly.py (14.7 s) agreed on all 48 exact conditional tails, maximum difference zero at stored precision. Direct products on 120 tiny examples also agreed. No U deficit passed (minimum p=.250 full, .353 masked). For R the excess passed Holm at offsets 0,2,3,4 in full and none masked. Nominal power for rejecting R under U ranged .697–.769 full and .376–.517 masked. The paired robustness requirement failed.
* hub.py with hub.cpp (317.4 s) checked 29,580 tiny legal swaps and rechecked all endpoint costs. A proposal picks a panel proportional to free size and two independent free sites there. Illegal swaps and lag-2 changes stay put. Valid swaps are symmetric before acceptance, using the exact ratio of changed return factors capped at one. Thus under the hypothesized stationary law the original conditional on the hub has the same transition law as its siblings. This justifies ranking even without a mixing claim. At least 6,484 moves changed labels per short continuation, 26,165 per long one. On average 2.2–3.1% of mutable sites retained their E value. T standard deviations were 15.4–15.5 full U, 10.3–10.4 full R, 10.5–10.7 masked U and 7.1–7.2 masked R.

| View | U lower p, short / long | R upper p, short / long | R Holm, short / long |
|---|---:|---:|---:|
| Full | .9915 / .9915 | .0001 / .0001 | .0008 / .0008 |
| Masked | .8034 / .7880 | .0002 / .0003 | .0012 / .0015 |

* direct.py and direct.cpp (130.5 s) sampled 199,990 whole packets without the hub (max 3,301 panel attempts). Endpoint mean differences versus hubs were at most 0.50 T units. The table uses **upper** tails throughout, including U. Power estimates use uniform draws at a nominal .05 empirical cutoff.

| Strength | Mean T full / masked | Raw p full / masked | Holm p full / masked | Power full / masked |
|---:|---:|---:|---:|---:|
| 0 | 89.09 / 43.12 | .0093 / .23695 | .0372 / .23695 | .047 / .050 |
| .25 | 78.21 / 37.97 | .0009 / .10705 | .0054 / .2141 | .189 / .124 |
| .50 | 67.06 / 32.44 | .0001 / .0334 | .0008 / .1002 | .452 / .295 |
| .75 | 55.08 / 26.77 | .00005 / .00575 | .0005 / .02875 | .810 / .545 |
| 1 | 42.97 / 20.90 | .00005 / .0005 | .0005 / .0035 | .975 / .815 |

Holding each panel's count of lag-2 returns fixed, the whole-suffix R model predicts too few later short returns even outside the atlas. The excess over **uniform** is sensitive to masking. R assumes that the probability of a finished sequence gets multiplied by the factors. Online choices also divide by a changing sum of available weights at every draw. They can favor different sequences.

### Follow-ups 7 and 10 · limits from sign supply

inventory.py with inventory.cpp (111.9 s) generated 9,216 packets, no replacement caps. Each recalibrated cutoff uses one language and one condition. All counts below use 256 held tapes per cell. Each triple is A / D / V. The final column drops lag 2 and recalibrates that component.

| Language, pool, inventory | Frozen own | Frozen joint | Recalibrated | Recalibrated 3–6 |
|---|---:|---:|---:|---:|
| EN original packet | 18/8/254 | 18/8/254 | 16/7/254 | 8/7/234 |
| EN original panel | 0/3/185 | 0/3/185 | 10/6/235 | 7/14/181 |
| EN proportional packet | 1/3/136 | 1/3/136 | 13/12/228 | 12/13/173 |
| EN proportional panel | 0/0/0 | 0/0/0 | 10/8/102 | 13/14/98 |
| FI original packet | 29/25/256 | 0/0/215 | 8/7/256 | 13/9/238 |
| FI original panel | 29/21/254 | 0/0/21 | 9/4/242 | 10/9/156 |
| FI proportional packet | 29/26/256 | 0/0/44 | 17/11/256 | 14/6/207 |
| FI proportional panel | 32/23/198 | 0/0/0 | 13/10/157 | 22/22/126 |

The probability two different payload positions drawn across the packet have equal signs is .01283 on E. A/V means were .01880 EN and .01589 FI originally, .01162 and .01137 with proportional pools. Neither choice reproduces the full data. Recalibration succeeded in both languages in three of four cells. Dropping lag 2 left just the original packet-wide cell passing in both.

ceiling.py (59.5 s) matched 600 tiny exhaustive problems and reconstructed all 1,024 legal optima. It minimizes within each parent separately because distinct parents never share a sign. After each identical choice of remaining count and distance, swapping names is immaterial. Keeping the 99 N outcomes fixed makes the optimum a finite ceiling for that baseline.

| Panel inventories | Mean V cost / minimum | V joint | Best legal joint | Hypothetical zero-cost joint |
|---|---:|---:|---:|---:|
| EN original | 79.01 / 0.49 | 185 | 256 | 256 |
| EN proportional | 39.98 / 11.43 | 0 | 42 | 215 |
| FI original | 78.71 / 0.05 | 21 | 256 | 256 |
| FI proportional | 54.18 / 9.69 | 0 | 90 | 232 |

Every optimum beats the recalibrated cutoff in its own condition. Some proportional inventories cannot meet the frozen joint rule even at zero cost. Others have unavoidable returns, so their best ordering falls short despite adequate nominal headroom.

### Follow-up 12 · held runos and the shape of the deficit

shape.py took 197.1 s on 11,520 packets. The three partitions are disjoint **within this experiment**. Earlier studies used both books. Each cell below is the number of hits in 256 new packets. Two rivals means ordinary and dedicated. Seven adds the last five rows.

| Generator | EN S, two / seven | FI S, two / seven | EN shape, two / seven | FI shape, two / seven |
|---|---:|---:|---:|---:|
| A | 13 / 0 | 5 / 0 | 14 / 2 | 9 / 0 |
| D | 10 / 0 | 5 / 0 | 10 / 0 | 7 / 0 |
| V | 253 / 0 | 256 / 0 | 255 / 189 | 256 / 183 |
| DV | 256 / 0 | 256 / 0 | 256 / 181 | 256 / 184 |
| Soft lag 2 | 91 / 0 | 109 / 0 | 157 / 9 | 189 / 3 |
| Hard lag 2 | 124 / 0 | 171 / 0 | 205 / 2 | 241 / 0 |
| Flat | 242 / 0 | 247 / 0 | 233 / 13 | 240 / 14 |
| Cyclic A | 256 / 1 | 256 / 41 | 256 / 0 | 256 / 0 |
| Cyclic D | 256 / 1 | 256 / 20 | 256 / 0 | 256 / 0 |

Both two-rival classifiers passed within their declared comparison. Against seven rivals the shape classifier kept false positives low but missed its 192 requirement in all four positive cells. The high cyclic scores made S alone ineffective in this broader comparison. Computing Poisson deviance instead of the log likelihood and counting how many calibration scores each held score beats reproduced every decision. No such classifier was applied to E.

### Follow-up 8 · proxy calibration

proxy.py took 1,315.6 s for 192 validation packets × two views × two laws × 999 continuations, each of 8,192 proposals. All input hashes and costs matched. Every continuation moved at least 5,468 times.

| Count out of 32 | Reject U for avoidance, A / D / V | Reject R for excess returns, A / D / V |
|---|---:|---:|
| EN | 3 / 6 / 32 | 32 / 31 / 2 |
| FI | 0 / 1 / 30 | 32 / 32 / 11 |
| EN masked | 4 / 5 / 29 | 27 / 26 / 2 |
| FI masked | 1 / 0 / 23 | 30 / 29 / 6 |

Neither proxy transfers in both languages in either view. Crucially, R rejects **11 genuine Finnish V plants** in full. Its discrepancy on E cannot be read as a test against the online writer in general.

### Follow-ups 11 and 13 · what the weighted total loses

information.py took 358.0 s and rounded.py with convolve.cpp took 439.9 s. With the source and per-panel inventories supplied, let a branch have transition probabilities p under A and q under V. Each recursion propagates mass p, q and sqrt(pq) respectively. It assigns zero completion mass to a stuck path. Normalize each letter by its successful mass (or geometric mean for affinity) and multiply across independent letters and panels. The error bounds follow from 1−B ≤ total variation ≤ sqrt(1−B²), by pointwise minimum versus geometric mean and Cauchy–Schwarz. The rounded statistic also uses a probability recurrence. It can be evaluated from the supplied source and the finished ordering without knowing which arm made it. Its suffix version omits prefix log terms but still uses the inventory and recent history at each choice.

| Language, per-panel pools | Best total error | Full error bounds from affinity | Attainable rounded error, all / suffix | Actual full likelihood A false / V hit |
|---|---:|---:|---:|---:|
| EN original | .03520 | .00054–.02225 | .00642 / .01463 | 2 / 255 |
| EN proportional | .13818 | .02361–.15043 | .06132 / .08944 | 30 / 240 |
| FI original | .02234 | .00017–.01239 | .00332 / .00847 | 1 / 256 |
| FI proportional | .07997 | .00534–.07147 | .02459 / .04323 | 6 / 251 |

The affinity bound alone certifies loss in three cells. Rounding each draw's log ratio produces a tighter attainable bound in all four, even omitting prefix terms. These are means of equal-prior errors conditional on 256 different known sources per cell. They give no ciphertext-only classifier. Maximum probability error was below 3e−15 in 300 tiny cost and 320 rounded path comparisons. Largest normalization deviation after convolution was below 6e−15. Across the eight expected cost means the largest observed discrepancy was 1.68 weighted units (2.56 conditional standard errors on FI proportional V). No empirical reweighting.

### Follow-up 15 · online control with the observed panel histograms

free.py and free.cpp (70.7 s) produced 19,999 packets for each view and strength, 199,990 overall. Each panel needed at most three attempts. Independent tickets matched all choices through 32 packets per cell. First-return totals from position lists agreed throughout. These controls eliminate the restriction to signs of one letter while preserving free panel counts. At strength zero the online adjacency restriction can still give different probabilities to legal words.

| Strength | Mean weighted returns full / masked | Holm upper p for E full / masked | Joint hits full / masked |
|---:|---:|---:|---:|
| 0 | 135.63 / 68.21 | .62835 / .62835 | 0 / 1 |
| .25 | 116.90 / 59.60 | .28675 / .62835 | 6 / 2 |
| .50 | 97.65 / 50.43 | .02485 / .28675 | 43 / 57 |
| .75 | 77.57 / 40.70 | .00090 / .03780 | 1,019 / 350 |
| 1 | 56.28 / 30.34 | .00050 / .00090 | 8,523 / 2,312 |

The Eyes have too many short returns for the two strongest unrestricted preferences under these assumptions. Conversely, the original joint criterion detects only 42.6% and 11.6% of the strongest plants against the corresponding fixed baselines. Both miss 75%. The nominal N test alone detected 19,976 and 17,986. The extra cross-language threshold removes most of those detections.

### Follow-up 14 · replay

recheck.py and recheck.cpp took 429.9 s. The replay reused the W459 source and allocation functions and streams, sampled from expanded inventories by individual tickets, reproduced rejection permutations and counted equalities with explicit predecessor links. In all 25,344 challenge, inventory and held-runo packets, stored statistics and decisions matched. It regenerated 912,384 specificity shuffles, 912,384 inventory shuffles and 1,140,480 held-runo shuffles. There were no unresolved caps.

### Follow-up 16 · counting and opening conventions

conventions.py took 493.1 s, with 76,032 shuffled controls and 1,998 shuffled E packets across two framings. All original full first-return scores, ranks and smaller half scores on the plants matched. All four versions passed the specified calibration. None showed a deficit on E.

| N fixed, count | Cutoffs EN / FI | Validation EN A/D/V | Validation FI A/D/V | E score | p |
|---|---:|---:|---:|---:|---:|
| Lead, first | 79.08 / 20.06 | 0/1/32 | 2/3/32 | −8.05 | .660 |
| Lead, all | 82.64 / 20.74 | 0/0/32 | 2/3/32 | −8.00 | .653 |
| First 24, first | 77.30 / 28.94 | 1/0/32 | 2/1/32 | −15.55 | .784 |
| First 24, all | 79.70 / 29.16 | 0/0/32 | 1/1/32 | −15.76 | .786 |

## Limits

The verdict concerns the single prespecified weighted deficit. In the 32-packet validation it worked against the two named rivals, yet the Eyes missed even the direction. The larger Finnish check failed its specificity target. An unknown source, pool allocation, or strength of preference could change detection substantially. Neither a double-letter convention nor a general preference for variety is settled.

The atlas is a fixed union of registered spans. Removing those paths cannot guarantee independence among the remaining panels. The sensitivity tests reuse E, with correction within each declared follow-up menu. Their results describe conditional models and are exploratory across follow-ups. No readability selection, actual key search, planted recovery gate or cipher-family exclusion occurred.

## Next

No further W472 run recommended. Both ways of counting and fixing the opening give the same miss, and stronger controls expose limits of transfer. More shuffles cannot resolve the unknown sign pools. A different source of evidence about letter identity would change the question.

WORK_SUMMARY id=W472 verdict=NOTHING readable=no gate=none eye_data=yes minutes=51
