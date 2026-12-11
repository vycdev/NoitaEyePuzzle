# W460 — Test whether the nine bodies overlap in the printed order (Codex worker, GPT-6, 2026-12-11 21:54:20–22:16:01 UTC)

## Result

None of the 72 directed pairs had an exact suffix-to-head overlap with four forecasts. Both inclusive tails were 1.
Only E2→W2 and E3→W3 matched at the printed seams, and every cell within those spans was distinct.
The longest-match rule found both planted alignments in 24/24 packets but recovered both exact boundaries in only 15/24. Seven ragged controls retained both joins.
The control rule therefore gives UNCLEAR. The specified rich overlaps are absent, while sparse or nonoverlapping continuity remains open.

## Test as fixed before running

I2274-18 in GATHER_2274 proposes slices of one scroll. W247 tested borders within one panel. Targeted IDEAS and research-map searches for suffix/prefix, tail/head, overlapping slices, catch-lines and I2274-18 also found a word-code adjacency rule, a palette statistic and the catch-line idea, no equivalent cross-panel test. Experimental inputs are `data/derived/trigrams.csv`, `data/derived/messages.json` and `results/eye_passage_context_atlas_20261029/ATLAS.json`. CSV index 0 is framing. Drop it once, use zero-based half-open body indices. Check JSON row geometry independently. Natural path E1 W1 E2 W2 E3 W3 E4 W4 E5, no wrap.

For each of 72 directed pairs and 46 arms, compare the last L=12..34 cells to L cells beginning at 0 or 2. Require a partial bijection through floor(L/2), then exact injective extension throughout with at least four positions in the second part predicted from the frozen first map. Count occurrences, no credit for new bindings within the second part. Record exact matches even below threshold. Mask any intersection on either panel with any registered leg on that panel. Within clean and touched strata separately choose longest qualifying per pair, tie to 0. Only clean counts. Independently test equality and inequality of all position pairs and reconstruct physical endpoints.

Compare adjacent count over all 362880 path permutations (cache the full menu by directed pair) and against 399 independent packets at printed order. Uniform Euler trails within each body with first and last fixed, directed edge multiplicities preserved, Python Random(46001), Wilson last exits rooted at final label and shuffled remaining departures. Masks fixed by coordinates. Inclusive upper fractions, exact for permutations and add observed to Euler numerator and denominator. Require two or more adjacent joins covering at least three panels, both tails ≤.05, independent agreement and ≥18/24 positive recoveries. A qualified miss is NOTHING for this prediction. Failed verification or controls are UNCLEAR.

Random(46002), 24 independent nine-panel no-double 83-label sequences of W247 lengths with common [66,5] head. Cycle two successive seams starting at panel indices 0..4, inject clean widths sampled uniformly among eligible 12..34 and alternate offsets 0,2. Force four distinct second-half positions to repeat different first-half labels (keep first two cells fixed, reject doubles), copy back through independent random permutations avoiding boundary doubles. Success requires recovering both exact arms as selected in printed order. Odd-numbered controls shuffle panel order uniformly conditioned on breaking both directed adjacencies, even controls append one non-double random cell to both donor tails (ragged end). Count any two clean adjacent selections as false packet, require ≤2/24. No fitted key, language test or recovery gate.

### Follow-up 1 — distinguish alignment from boundary recovery

The first controls exposed aliases. Keep their strict scores. Register an alignment by the target coordinate opposite the donor's last cell, s+L−1. For a fresh 96 packets (46003), same plant design, demand both selected clean alignments correct in at least 90, tabulate exact widths separately. For each packet test three controls. Break both adjacencies by conditional shuffle, independently shuffle both planted tails preserving their multisets and no doubles, or append one random non-double to each donor as before. Require ≤4/96 two-join packets each for broken-order and shuffled-tail controls. Appending retains the original internal copy, so quantify how often each selected edge is exactly its one-step extension (s+L increases by one), with no qualification credit. Replay the original 24 using the same seeds to classify all aliases. This is diagnostic only and cannot change the primary verdict.

### Follow-up 2 — exhaustive edge displacement

Allow arbitrary end matter on the left panel, arbitrary head matter on the right, and all widths ≥8 (the minimum possible with four forecasts under no doubles can actually be smaller for odd widths, so also include 7). Still require four frozen forecasts and exact bijection. For each distinct ordered pair minimize donor trailing cells + recipient leading cells over *all* equal-length substrings. Take second-smallest clean cost across the eight seams (missing = infinity), so a success needs two distinct joins. Require cost ≤26 (a head of 24 plus two trailing cells), inclusive lower tails ≤.025 each over 9! orders and 399 new Euler packets (46004), and recovery at cost no worse than planted on ≥90/96 new two-join plants (46005, previous generator, randomly append 0..8 non-double cells per donor with eligibility rechecked). Separately report unrestricted atlas contact. A diagnostic allowing any split after ≥1 cell for the same four forecasts tests sensitivity to the half cut, with no significance claim. Independently enumerate Eye exact intervals by direct map extension and validate winners as equality matrices with physical coordinates. This is exploratory, cannot rescue the original screen.

### Follow-up 3 — condition on shared openings and allow damaged copies

The displacement null moved known openings. Hold each first 24, all atlas cells and both endpoints fixed. Within each remaining run independently reorder by uniform histogram shuffle conditioned on no doubles including joins (46006, 399 packets, 10000 attempts/run, cap UNKNOWN). Recompute full half-cut displacement. Additionally check whether *any* four-forecast interval can lie outside both 24-cell openings and the atlas. This is a confound check only.

Return to the original endpoints and allow 0–2 total internal skipped cells on the two sides. After skips, require 12..34 paired cells and the original frozen half test, no leading/trailing gaps (those are trims). Include single-sided gaps of either sign and two opposite gaps at the same seam (a substitution). Keep the whole consumed span for masking. Count directed clean pairs allowing any such path, compare adjacent count over all permutations and the same 399 conditioned packets. Require ≥2 adjacent, both inclusive upper tails ≤.025 and ≥90/96 exact implanted paths detected before dedup (46007). Use original generator with two non-double insertions per seam, alternating (2,0),(1,1),(0,2), choosing clean consumed spans by rejection. Preserve the opening pair. Check Eyes independently by deleting positions and comparing previous-occurrence signatures, reconstruct successful physical endpoints. No changes to the primary verdict.

Also derive a deterministic upper bound for arbitrary aligned erasures (no shifts, retain the original split). Each kept forecast needs an equal *ordered pair* of labels in the first half. Bound simultaneous forecasts by counting second-half positions whose aligned pair appeared anywhere in the first, even permitting incompatible mappings. Report maxima with/without masking and replay by literal position pairs. No statistical promotion from this bound.

### Follow-up 4 — power without forced repeats

A check of the two marginal forecast counts showed only E3→W3 can reach four simultaneously at any clean width, even before checking the maps. Tabulate the bottleneck by seam. Quantify detection under an explicit scroll model. For each of six seams with clean geometry, independently pick one of its clean arms uniformly, copy a no-double 83-state uniform Markov segment through a random bijection. Compute exact per-arm probability of four forecasts by tracking first-half distinct count, then second-half hits and whether the last draw is in the first set. Combine over random subsets of two and all six seams for probability of at least two true nominated arms passing, assuming independent source segments. Repeat conditional on fixed Eye recipient heads, replacing the probabilities by their observed hit indicators. Verify the Markov calculation with 20000 synthetic packets of six independent seams (46008), direct pair replay of the copied strings, tolerance .015 absolute. No claim about a real source law.

For sparse copies, an exploratory alternative uses every exact match including all-distinct ones. Under independent uniform no-double words the likelihood ratio for a copy through uniform relabelling is zero on disagreement and 83·82^(L−1)/(83)_d for a match with d classes. Average within each clean directed pair over eligible arms including zeros. Average the products over all unordered choices of two eligible path edges (zero if fewer than two), the two-copy mixture score. Test the complete menu by inclusive upper tails over 9! permutations and 399 fresh opening/atlas-conditioned shuffles (46009). Require both tails ≤.01 and at least two exact seams to flag for future validation only. Use exact rational weights on the Eye permutation support to avoid tie drift. No gate or change of primary verdict.

### Follow-up 5 — exact compatibility without any forecast threshold

Low power motivates a finite feasibility certificate. Keep widths 12–34, starts 0,2 and permit even entirely distinct spans. Use the complete directed exact graph, both masked and inclusive. Count joined seams and longest consecutive run for the printed path and the full joint distribution over all orders, with separate results requiring ≥1 forecast. Compare edge counts via a second implementation using inclusion of directed path fragments (factorial moments, independent of enumerating permutations). Give an explicit conflicting pair of indices per failing arm and check every passing arm against physical triads. Also remove the upper width limit through the shorter available end, and check the same necessary conditions for independently chosen offsets 0 through 24 (possible tag lengths) and all widths ≥12. For these larger menus only ask the deterministic question of whether an all-eight-seam chain or how long a partial chain is possible. Simultaneous disjoint use of prefix and suffix on intermediate panels is required, so keep the minimum consumed prefix end per suffix width and propagate it forward. No order inference or new significance test. This is a feasibility bound, no search for a decryption.

### Follow-up 6 — best possible discrimination under a specified copy law

Condition on the six eligible recipient heads exactly as observed and each donor's last label. Only model the disjoint ends used at those seams. Null donor tails are independent uniform no-double chains run backwards from that label. Alternative uniformly chooses two distinct seams, then one clean arm uniformly per chosen seam. Force the corresponding exact equality patterns by uniform injections conditioned on the last label, continuing each donor backwards by the null law. This does not impose empirical histograms, adjacency counts or a language prior. The mixture ratio in Follow-up 4 is exact for this model. Compute the null and copy probabilities of the observed inclusive upper tail, the four-forecast event on ≥2 seams and the maximum power at size .05 for any test of these endpoints under this model (bracket within .01 if exact computation is impractical). Use a trie of reverse equality signatures, aggregate probability by deepest satisfied prefix, then combine independent seam outcomes. Check total mass, mean likelihood ratio one and validate event probabilities with ≥10000 independent synthetic samples of each law (46010, tolerance .02). This conditional benchmark measures sensitivity and cannot change the Eye verdict.

### Follow-up 7 — exact terminal histogram control

The uniform-chain sensitivity gap merits a structure-matched check. On each eligible donor take the last B cells, where B is its longest clean width. Fix the final label, the exact B-cell multiset, the preceding neighbor and everything outside. Null is uniform among no-double arrangements compatible with that neighbor. Compute exact counts by grouping interchangeable labels by remaining multiplicity, respecting both boundaries. Count forced equality patterns by injectively assigning observed target classes to available labels, including the fixed final label, then counting free completions. Zero-mass patterns cannot be planted in this model. Use two uniformly chosen feasible seams and uniform feasible arms within each, sampling the conditional null given each forced pattern. Compare observed mixture upper tail, power at .05 and two-rich-seam rates as in Follow-up 6. If fewer than two feasible seams, report that obstruction. Validate the combinatorics against exhaustive small multisets and the exact packet rates against 10000 samples/law (46011, .02 tolerance) using rejection for the null and a conditional counting sampler for plants. Descriptive sensitivity analysis, no new decision threshold on Eyes.

### Follow-up 8 — can fixed heads accept any Euler donor?

The matched histogram has zero two-rich support. Test a separate conditional obstruction. For each of the 188 eligible printed arms, hold the target head fixed and permit any endpoint-preserving Euler rearrangement of its donor (even its opening can move). If the target has ≥4 forecasts, search backwards from the last label along unused donor edges, requiring a bijection with the target at every step. A complete suffix is feasible iff the residual edges admit a trail from the original start to the new suffix start. Certify via independent forward Euler completion and pair replay. Repeat with the donor first 24 also pinned where a witness exists. Stop at first witness per arm or 2000000 search nodes per arm per condition, reporting caps as UNKNOWN. For the reverse-role check, where only the donor tail is pinned, search the target forward instead with starts 0,2 and fixed endpoints. Keep panels independent, no null p-value from this support check. Validate on small complete Euler enumerations and supplied original trails. A negative in either direction cannot exclude a null moving both sides.

### Follow-up 9 — joint Euler support

The one-sided result leaves both ends moving. For each of six eligible printed seams search simultaneously backwards along unused arcs on both panels. Donor starts at the fixed last label, recipient starts at any present label. Enforce equality and inequality online. At each clean width test the four original-direction forecasts and possible target starts 0,2, then require Euler completions on both sides (two earlier target arcs for offset 2). Stop at first witness or 500 million paired states per seam, recording a cap as UNKNOWN. Two disjoint witnesses certify joint null support by combining the panels unchanged elsewhere. Two touching witnesses alone need not combine. If at most one seam possible including unknowns, two-join support is impossible. Replay returned trails in Python with all transition counts and exact position comparisons. Compare the search against complete small trail products and positive two-join cases. No probability inference from search order or node count.

## What was run

Run from the repository root with Python 3.9.6 and the standard library. Use `python3 -B scripts/work/W460/<file>.py` for each row below. Receipts under `results/work/W460/` use the same basename except for screen. Timings are elapsed seconds per script, with at most two heavy processes. The controls are structural simulations with known construction, with no cipher recovery, blinding or plaintext claim.

| File | Work | Seconds |
|---|---|---:|
| screen | primary.json, endpoints.json, controls.json | 52.93 |
| alignment | planted aliases | 14.20 |
| displace | unrestricted starts and ends | 11.88 |
| damage | skips, erasures and conditioned packets | 921.33 |
| power | unforced repeats and sparse likelihood | 40.58 |
| compatibility | full endpoint graph and conflicts.json | 9.48 |
| envelope | exact conditional power | 34.85 |
| histogram | count-preserving conditional power | 38.95 |
| support | one-sided Euler search | 3.48 |
| joint | paired Euler search | 44.13 |
| audit | independent certificate checks, console only | 0.85 |

Before joint.py, compile the small C++17 enumerator with Apple clang 21. The initial compiler version query via the system launcher reported denied cache writes outside the workspace. Direct toolchain invocation succeeded.

```sh
mkdir -p generated/work_W460
TMPDIR="$PWD/generated/work_W460" /Library/Developer/CommandLineTools/usr/bin/clang++ -O3 -std=c++17 -fno-modules -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk scripts/work/W460/joint.cpp -o generated/work_W460/joint
```

## Results

### Original screen

The 3,312 arms split into 1,452 clean and 1,860 atlas-touching. Of 368 printed arms, 188 were clean. E4 and W4 have no clean outgoing widths. All 1,027 body values reconstructed from the rows agreed with CSV. The pairwise check replayed all arms on the Eyes and 399 Euler packets. Wilson sampling draws a directed last-exit tree toward each terminal label. The remaining exits are uniformly ordered, counting parallel arcs as distinct. Every legal labelled trail corresponds to one such tree and exit ordering, and each value trail has the same parallel-edge multiplicity. The draws moved 926–991 positions (mean 969.83).

| Stratum | Exact arms | All distinct | One forecast | Four or more | Exact printed arms |
|---|---:|---:|---:|---:|---:|
| Clean | 62 | 60 | 2 | 0 | 18 |
| Atlas contact | 18 | 18 | 0 | 0 | 0 |

Neither stratum selected a join. Both single forecasts are the same E2 suffix [99,117) against [2,20) of E1 or W1. E2 body positions 100 and 109 carry 25, and recipient positions 3 and 12 carry 62. Neither edge follows printed order. All 18 touched exact arms come from E4→W2 or E4→W3. The only exact printed joins before thresholding are E2→W2 (6 arms) and E3→W3 (12). Every cell is distinct within each matching span, so no future repeat was predicted.

All 362,880 orders and all 399 Euler packets scored zero. Inclusive tails are 1 and 1. Across the Euler packets the clean exact arms comprise 35,779 with zero forecasts and 308 with one. Touched counts are 13,302 and 179 respectively. The flat null gives no evidence that the printed order stands out.

Rows in primary.json use zero-based panel IDs, width, start and hits, grouped clean then touched. In controls.json the field `selected` is the inventory of clean exact arms before filtering. The actual winners are in alignment.json. endpoints.json stores the three physical (row,column) pairs per endpoint, indexed by body position. conflicts.json gives [donor,recipient,width,start,a,b] with a,b local positions disagreeing on equality for each of the 3,232 failed arms. audit.py checked these and all 80 exact arms from the JSON triangle coordinates independently.

### Follow-up 1 — why the controls failed

The strict recovery requirement failed at 15/24. All 48 nominated joins passed and both alignments were selected in 24/24 packets. In nine packets one longer start-0 arm absorbed two more cells while keeping the same alignment as the start-2 plant. Broken-order controls scored 0/12. Ragged ends retained both joins in 7/12, failing the combined limit of 2/24. A new endpoint can extend the map when it and its counterpart are fresh labels.

Fresh controls recovered both alignments in 96/96 and both widths in 68/96. Broken order and multiset-shuffled tails each gave 0/96 two-join packets. Appending one cell retained both in 38/96, one in 47 and neither in 11. All retained alignments advanced exactly one step. The alignment diagnostic passes, but strict boundary recovery remains unqualified.

### Follow-ups 2–3 — displacement, confounding and damage

Searching all substrings found 12 clean directed half-cut matches. Every one joins two of E1,W1,E2 at position zero, length 22 or 23. None lies beyond the shared openings. There were 290 touched matches, nearest cost 52. Two independent enumerations agreed, one filtering diagonals by four repeated previous-occurrence distances and one indexing first-occurrence signatures. The independent audit also checked every clean location. Allowing any split gives 26 clean and 686 touched matches, with the same six clean directions. That diagnostic included all widths capable of four hits, even below seven.

The printed half-cut costs were 75 and 79, far beyond 26. The second cost was 79 in 10,080 orders, 94 in 20,160 and infinite in 332,640. The lower tail is .02778. All 399 Euler packets lacked even one clean edge (lower tail .0025). All 96 displaced plants met the cost bound. Allowing any split reduced the printed second cost only to 78. Moving the openings explains the apparent Euler separation. All 399 opening-preserving packets scored exactly 79 (inclusive tail 1).

Allowing up to two internal skips yielded 3,719,376 paths across the 72 directed pairs. This sums 144 times the product of the two internal deletion choices over each width and allocation of skips. Direct previous-occurrence signatures and pruned first-occurrence signatures agreed. No path passed even including atlas contact. Both implanted paths were recovered on all 96 packets. All 362,880 orders and all 399 conditioned shuffles scored zero, both tails 1.

Aligned erasures cannot create four forecasts at the original split. Even ignoring bijection conflicts, at most **one** second-half position repeats an entire aligned label pair in the first half, in any arm. Only 14 clean and 65 touched arms attain one, including 6 and 8 printed arms respectively.

### Follow-ups 4–5 — sparse copies and finite exclusions

| Printed edge | Clean arms | Head has ≥4 | Both have ≥4 | Maximum of smaller hit count | Uniform copy pass probability |
|---|---:|---:|---:|---:|---:|
| E1→W1 | 20 | 0 | 0 | 1 | .00814 |
| W1→E2 | 10 | 0 | 0 | 2 | .00139 |
| E2→W2 | 20 | 0 | 0 | 1 | .00814 |
| W2→E3 | 46 | 23 | 0 | 3 | .10899 |
| E3→W3 | 46 | 20 | 8 | 4 | .10899 |
| W3→E4 | 46 | 0 | 0 | 1 | .10899 |

For independent uniform no-double copies, the probability of getting two nominated hits is .002767 with two random seams and .037670 with all six. With fixed observed recipient blocks the corresponding figures are .014493 and .217391. The uniform six-copy simulation produced 773/20,000 packets with ≥2, within tolerance. The single-arm probability rises from .000223 at length 12 to .398933 at 34.

The sparse mixture score .041624 has inclusive order tail 88,320/362,880 = .24339 and opening-conditioned shuffle tail 50/400 = .125. It fails the exploratory flag. Even allowing all-distinct copies and atlas contact, no order can realize more than three original seams or more than two consecutive seams. With one forecast, any order has at most one seam because both possible edges leave E2. Counting path fragments with k edges as (9−k)! orders and inverting the binomial moments verified the permutation counts.

Extending to every available width ≥12 at offsets 0,2 adds no printed edge. Across 158,602 directed comparisons with offsets 0 through 24, printed compatibility reaches five seams inclusive or four clean, longest run three either way. No printed seam predicts even one repeat in that menu. Thus an eight-boundary overlapping scroll fails even at the weakest exact equality rule tested.

### Follow-ups 6–7 — sensitivity depends on the source model

For fixed heads, the reverse signature of a longer suffix implies all its shorter suffix signatures. Subtracting the masses of immediate descendants in this tree gives disjoint outcomes, each with a known sum of arm likelihood ratios. The integer calculation multiplies the independent seam masses, tracking the sum of pair products. It enumerates the low end through at least likelihood ratio 20 and obtains the higher tail from total mass and mean ratio one. To maximize power at size .05, reject the highest ratios first, randomizing the boundary tie. This is optimal only for the two specified simple laws using the modelled endpoints.

| Quantity | Uniform no doubles | Fixed terminal multiset |
|---|---:|---:|
| Eligible arms per seam | 20,10,20,46,46,46 | 7,7,14,4,22,35 |
| Observed ratio | .041624 | .214078 |
| Inclusive null upper tail | .151155 | .110800 |
| Inclusive two-copy upper tail | .997322 | .989088 |
| Two-rich probability under null | 1.38×10⁻¹⁶ | 0 |
| Two-rich probability under two copies | .015982 | 0 |
| Best power at .05 | .979775 | .956412 |
| Simulated rejection counts, null then copies, each /10,000 | 475, 9799 | 513, 9571 |

Both sets of simulated event frequencies agreed within .02. The terminal-count calculation passed 1,271 exhaustive small checks. It holds the final label and preceding neighbor fixed, assigns repeat classes to distinct labels and counts legal remaining paths by multiplicity, distinguishing boundary labels. These conditional experiments show why forcing rich repeats in plants can overstate sensitivity. Their high optimal power depends on the assumed copy and placement distributions. Neither upper tail suggests a printed overlap.

### Follow-ups 8–9 — why zero Monte Carlo hits do not prove impossibility

With fixed recipient heads, only 43 eligible arms have enough repeats. No rearranged Euler donor fits any. With fixed donor tails, eight arms qualify for search and no Euler recipient fits. The 51 searches exhausted 1,167,882 nodes without caps. No donor witness called for the additional pinned test. The one-sided search passed 360 small checks.

Allowing both sides to move produced these endpoint-preserving Euler witnesses, all at start 2. They are synthetic rearrangements of the observed transitions.

| Seam | Width | Paired states |
|---|---:|---:|
| E1→W1 | 20 | 370,577,282 |
| W1→E2 | 16 | 314,810,287 |
| E2→W2 | UNKNOWN | 500,000,000 |
| W2→E3 | UNKNOWN | 500,000,000 |
| E3→W3 | 34 | 37,085,441 |
| W3→E4 | 33 | 36,800,763 |

Either of the first two witnesses combines with either of the last two. All four combinations score two after full rescanning. The audit verified endpoints, transition multiplicities, atlas masks and equality partitions. On 160 small exhaustive trail products the joint search agreed on 95 positives and 65 negatives. All 24 supplied planted subpaths passed. Thus the original Euler null permits two joins, although none appeared in 399 draws.

## Limits

UNCLEAR follows the frozen control rule. There is a definite absence of the specified repeat-rich overlaps in these transcriptions. Weak copies need not contain four forecasts, unique boundary placement fails even for deliberately rich plants, and the atlas mask removes two printed seams entirely. The clean and touched results are separated by the union of registered coordinates, including partial contact. No test establishes whether consecutive passages continue without overlap, or whether the cipher preserves a single bijection across a copied span. The two capped joint searches are UNKNOWN. No text was selected for reading.

## Next

No further W460 run proposed. All printed endpoints were decided, including sparse matches, the larger tag menu, arbitrary edge displacement and bounded internal damage. The control failure is explained by an alignment alias, and explicit witnesses settle whether the Euler null can attain two joins. Resolving the two remaining individual Euler caps would not change that answer. Another source or cipher assumption would change the question.

WORK_SUMMARY id=W460 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=22
