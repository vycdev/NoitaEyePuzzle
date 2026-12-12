# W520 — Measure ordered omissions beyond copied passages (Codex worker, GPT-6, 2026-12-12T08:11:33Z–2026-12-12T08:30:02Z UTC)

## Result

Two margins on four different panels met the token minimum. Each shared only one usable sign after translation, so order could not help either pair. Both upper tails were 1.
Even walking to every available boundary, only E3/E5 gained a second sign. That happened in about 63% of orders with the same signs.
The test caught strong planted copies but missed single deletions among five shared signs. The negative covers these fixed sign correspondences outside the atlas. It leaves more general abridgement open.

## Test as fixed before running

I2301-14 in notes/IDEAS.md proposes containment inside runs. Targeted searches for common subsequence, abridgement, ordered omission and gapped copies found no matching completed test in that ledger or data/research-map.json. W491's four-wall edge signal follows from prior exposures and overlaps. Here all A cells are forbidden in scoring. This is exploratory reuse of nine public panels.

Reconcile E per Batch 25 using corpus.py triangles, JSON and CSV and a separate row reconstruction. Exclude raw 0. Check A's 18 maps by zipping body slices. From each end walk outward 1..20 on each panel independently, stopping before a boundary, body [0,24), or the union of A. Deduplicate unordered physical span pairs by first ID then L/R. Keep outward order, filter each leg to its core alphabet, translate first to second without extending. Eligible if both filtered lengths ≥3. Sum longest common subsequence minus longest common contiguous substring **on filtered strings**. Show physical alignments and brute force short examples. Replication requires two positive sides using four distinct panels.

One statistic, two required inclusive upper tails with Holm .05 (smaller ≤.025 and larger ≤.05). Use 999 N packets shuffling each body's entire free pool uniformly with rejection of adjacent doubles at all joins, recomputing eligibility. Separately 999 independent order packets shuffle bound cells within each panel by identical membership in physical flank legs and identical bound/unbound flags across those legs, including ineligible legs. Each cell moves once, unbound everywhere stays fixed. No further rejection for this order-only comparison. Plus-one proportions. Python Random seeded by big-endian SHA256 of W520|arm|case, cases from zero, panels in E order and cells ascending. Arms N and order, prefix control arms by kind and case. SIGNAL requires both tails, replication, successful controls and replay. No eligible disjoint pair, calibration failure or audit discrepancy means UNCLEAR. Otherwise a miss is NOTHING. No plaintext test.

C uses actual fixed skeleton and independently N-randomized backgrounds. Choose a panel-disjoint set of sides maximizing total capacity (minimum of leg widths, map size and 14, minimum capacity 6), first lexicographic optimum. Plant distinct mapped labels sampled uniformly, shared in order except deleting indices 1 mod 4 on first leg and 3 mod 4 on second, packing outward. Reject seam doubles. Negative randomizes those same two lists independently before placement. Also test pure N negatives. Run full rule including both 999 draws for each, require ≥18/24 positive and ≤2/24 per negative. Controls measure sensitivity to strong injected omissions only.

### Follow-up 1 — Capacity and independent replay

The first calculation gave zero, with only one common token on each eligible side. Initial code omitted sides with physical width <3 from order strata. Restore all sides as fixed above before C and rerun. Both primary tails are necessarily 1 for any such partition at score zero. Check all 36 sides including empty and duplicate spans by independent nearest-block coordinates, core offsets, brute subsequence sets and substring sets, plus separate full dynamic programming on null packets. Enumerate all optimal physical chains for nonempty matches. Cross-check raw triangles by independently bucketing row cells. Check whether **any** order at the same margins could give replication, using common multiset intersections. Also count the potential shared tokens using entire free pools with fixed panel histograms as an upper bound. Distinguish sparse realized margins from structural impossibility. No new success rule.

### Follow-up 2 — Remove the distance cap

Use every uninterrupted free cell on each side up to the nearest opening, atlas cell or panel edge, keeping all other masks and thresholds. This includes every possible shorter outward prefix. If the multiset bound is ≤1 on each full side it proves a zero score for all radii, even asymmetric. Otherwise compute exact maximum gains over all prefix pairs, checking filtered and physical adjacency separately. Repeat both 999 tails for the full-width filtered score as sensitivity only (arms full|N and full|order). No promotion from any variant.

### Follow-up 3 — How much order evidence can these panels carry?

At full width only P08R gains. Compute the exact order tail on that side by enumerating placements of shared labels, treating private labels as indistinguishable spacers within each stratum. Independently count the same outcomes by fixing one leg's relative common order and testing inversion and adjacency events. Verify no other side could contribute. Report the first distances at which a two-link alignment appears and the physical gaps. No additional primary contrast.

For the capped test, quantify conditional opportunity across N packets. The free pool overlap bound leaves only P01L, P04R and P08R capable of a gain. Compute the exact probability under unrestricted uniform free permutations that ≥2 mapped tokens and ≥3 bound tokens per leg are available on two panel-disjoint pairs. Count allocations of shared/private/unbound categories to regions, jointly for E2 which supplies both early pairs. Then estimate under actual N with 50,000 new packets (arm opportunity), checking unrestricted counts on a parallel unrejected stream (arm unrestricted). Include panel-level seam restrictions. Report a power ceiling for a mechanism that only reorders bound cells after N sampling, not for mechanisms changing token inventories. Verify small allocations by enumeration. Descriptive only.

### Follow-up 4 — Calibration stress

Random-order detections reached the permitted limit of 2. Repeat that negative arm on 96 further cases 24..119, no change to the original C decision. Also test 24 fresh less dense positive and 24 matched random-order negatives with just P04R and P08R, template length 8 on each (four shared and two private tokens per leg), same packing and nulls, arms light and light_random. Report full-rule sensitivity using the same 18/24 and 2/24 benchmarks separately. These probes cannot rescue a primary failure.

### Follow-up 5 — Exact conditional sensitivity at the observed lengths

Can the order test itself recognize omissions with margins this short? Hold the observed bound locations, membership flags, and within-leg frequency profiles (including doubletons) for P04R and P08R. Each leg has one permutation stratum, and these are the only eligible pairs. Enumerate **all** possible overlaps of these two profiles up to renaming symbols, including matched or unmatched doubletons. Independently permute each multiset exhaustively. For each combination of overlap types convolve the two gain histograms. Ask how few shared occurrences per side allow a replicated maximum gain to reach exact order p ≤.05 (also ≤.025). For the one-sided excerpt hypothesis separately condition on the complete shorter list being a subsequence of the other, including equality at equal lengths. Count exact replicated passes among those placements. Check null distributions via independent DP. This diagnoses the order requirement in isolation, ignoring N and physical adjacency in the synthetic rearrangements. No inference of labels or alteration of actual inputs.

### Follow-up 6 — Can ordering alone ever clear the threshold in N-like margins?

For the same 50,000 N draws, restrict to draws with enough multiset overlap to replicate. Use the independent strata on P01L, P04R and P08R (verify no shared permutation group across scoring legs). Collapse private tokens to spacers. Enumerate all placements of common tokens in each membership stratum, retaining order and adjacent-link flags. Compute exact gain distributions and the minimum exact upper order tail attainable by any replicated arrangement, even allowing doubles. Check small cases against flat permutations. Count packets capable of exact tail ≤.05 and ≤.025. Also average the binomial probability of a plus-one p ≤.05 at that best arrangement for 999 draws. This optimistic ceiling ignores the separate N requirement. It concerns a hypothetical order-only intervention after N, with no change to margin membership. No Eye regrading.

### Follow-up 7 — Single deletion rather than alternating gaps

Primary C inserts alternating losses on both legs. Test the literal shorter-excerpt alternative at exactly the observed eligible bound positions. Preserve all other cells, both core maps and every bound mask. On each eligible pair sample six distinct common-palette labels uniformly for leg one. Delete zero-based index 2 (interior) or 1 (near edge) in the translated copy for leg two. At P08R append an unrelated seventh distinct label to fill the sixth bound slot. The negative takes the index-2 construction and independently shuffles both lists including the spacer. Resample on adjacent doubles. Arms middle, edge, scrambled, 24 independent cases each, same complete rule and separate C benchmarks. Independently compute order tails exactly by relative permutations and independently reconstruct the graded chains. This tests where omission within a five-token copy makes a difference. All arms change free-panel counts and need not preserve which passages a fresh atlas would find. A failure limits sensitivity to that variant, without changing primary calibration.

### Follow-up 8 — Resolution for a single deletion

Middle-deletion controls at five shared tokens all failed. For two independent eligible pairs with distinct labels, each with m common tokens, one internal deletion on each shorter leg and one unrelated terminal sign on the second short leg as in Follow-up 7, find the first m from 3..8 at which the best balanced gaps can reach exact order p ≤.05 and ≤.025. Enumerate relative common permutations and private insertions. Check against the m=5 independent DP table. Bound near-edge deletion (one common token before each gap) for every m=3..19 using inclusion-exclusion on contiguous forward adjacencies. Single-stratum order comparison only. No N or signal claim.

### Follow-up 9 — Is the lone longer alignment an artifact of allowing doubles in the order null?

For unlimited P08R only, compute the exact gain tail after additionally rejecting new adjacent doubles including fixed neighbours. Condition on other legs staying as observed, since no other side could gain and the P08R strata are physically isolated from other moving groups. Count completions of shared-label placements by dynamic programming over private multiplicities, checking every physical neighbour. Independently estimate the same probability with 19,999 accepted permutations per leg (arm seam), test the counter on tiny brute-force examples, and recover the unrestricted result with the rejection switched off. Diagnostic only.

## What was run

From the repository root, use `python3 -B scripts/work/W520/<file>.py` (system Python 3.9.6, standard library). Commands in dependency order below, with elapsed seconds measured separately. Some ran concurrently, at most two at once. Receipts in `results/work/W520/` use matching basenames except the controls argument writes controls.json and verify asserts against the receipts.

| Script or argument | Seconds | Work |
|---|---:|---|
| screen | 1.97 | Eye statistic and two 999-draw tails |
| screen controls | 146.64 | 72 full tests |
| replay | 15.53 | physical, core, alignment and primary null audit, full-width test |
| opportunity | 104.35 | exact allocation and order counts, two 50,000-packet streams |
| stress | 291.70 | 144 full tests |
| profiles | 146.81 | 3,283,200 multiset order pairs, 220 profile combinations |
| ceiling | 112.74 | conditional order distributions on the N stream |
| deletion | 137.10 | 72 full tests |
| resolution | 2.58 | adjacency counts for 3–8 shared tokens |
| verify capacity | 92.82 | independent order ceiling replay |
| seam | 9.39 | exact no-double conditioning and 19,999 accepted pairs |
| verify | 269.87 | full DP and control decision replay |

Control packets use `W520|kind|case` and their nulls use `W520|kind|case|N|draw` or the order counterpart. Each shuffle uses the preceding rejected order as its new starting permutation. Positions are visited in panel then index order for shuffling. Synthetic lists use sorted source symbols before sampling (translated palette for single deletions).

## Results

### Fixed screen and Follow-up 1

All 1,036 raw triangles agreed across JSON, CSV, corpus.py and a separate cell-to-base-five-place lookup. The 1,027 body values use exactly 0–82, so numeric labels equal ranks. The 216 opening and 363 atlas positions leave 448 free. All 18 forward maps and first-occurrence patterns agreed. Of 36 sides, 27 had an empty leg, including all 12 duplicate physical pairs under the empty-list convention. The nine remaining sides are below. Shared counts sum the minimum multiplicity per translated label. Pool uses all free positions on each panel, before restricting to margins.

| Side | Panels | Widths | Bound | Shared | Pool | LCS / substring |
|---|---|---|---|---:|---:|---|
| P01L | E1 E2 | 20,3 | 7,0 | 0 | 4 | 0/0 |
| P02R | W1 E2 | 16,3 | 6,1 | 0 | 1 | 0/0 |
| P03L | W1 E2 | 4,9 | 0,2 | 0 | 1 | 0/0 |
| P03R | W1 E2 | 3,3 | 1,1 | 0 | 1 | 0/0 |
| **P04R** | W1 E2 | 16,20 | 6,5 | 1 | 2 | 1/1 |
| P05R | W1 E2 | 3,20 | 1,5 | 1 | 1 | 1/1 |
| **P08R** | E3 E5 | 20,13 | 6,6 | 1 | 3 | 1/1 |
| P10R | E4 W4 | 11,9 | 3,2 | 0 | 0 | 0/0 |
| P18L | W4 E5 | 9,8 | 2,1 | 1 | 1 | 1/1 |

All optimal nonempty alignments follow. Coordinates are body clocks and arrows give actual label maps.

- P04R translated W1 [66,26,41,26,18,3] versus E2 [5,77,20,11,26]. W1 88 **or** 98 → E2 111, 62→26, first core offset 24. Both choices need the same E2 cell.
- P08R translated E3 [22,9,5,23,51,22] versus E5 [40,51,42,25,42,41]. E3 108 → E5 102, 79→51, offset 10.
- Ineligible P05R W1 58 → E2 111, 64→26, offset 22. P18L W4 29 → E5 28, 57→34, offset 20.

Thus the sum is **0**, with two panel-disjoint eligible pairs and zero positive pairs. N frequencies for gains 0/1/2 were 814/175/10. Order produced 999 zeros. Both inclusive p values and both Holm-adjusted values are 1. No threshold reduction or shortening could produce a second shared occurrence on any side. A permutation cannot change that bound.

The main calculation used increasing chains of matched indices and diagonal runs. Replay used core first offsets, independent interval endpoints, both subsequence power sets on actual margins, and full DP on both primary null streams. All 3,969 pairs of binary words of lengths 0–5 passed brute force. Replay confirmed all primary histograms. The initial early replay reached the controls file before its writer finished and was rerun after completion.

### Follow-ups 2, 3 and 9 — All uninterrupted margins

Only P08R reaches gain 1 at **any** pair of outward widths. The first match above continues to E3 116 or 121 → E5 108 (58→25, offset 1). The earliest widths are 27 and 9, with 7 or 12 intervening E3 cells against 5 on E5. Maximal widths are 46 and 13, with 17 and 6 bound. Filtered and physical adjacency give the same maximum. Thus replication fails across the entire prefix menu.

Full-width N had 636/318/43/2 scores of 0/1/2/3 (p=.364), order 362/637 of 0/1 (p=.638). Exact order gives 38,400/61,200 = 32/51. Among shared signs the first leg has A,B,B and the second A,B. A between both Bs admits either order, otherwise one of two. This gives 2/3 before subtracting contiguous matches in either direction, 2 × (2/17)(1/6). An initial formula check counted only one direction and failed. Including both agrees with enumeration.

Forbidding doubles leaves 4,831,222,596,480 and 336 distinct legal orders, with exact gain fraction .637674. The check found 12,885/19,999 gains (plus-one .6443). The multiplicity recursion also passed tiny enumeration. No other margin can replicate this gain.

### Follow-ups 3, 5 and 6 — Distinguishing missing overlap from weak order

Only P01L or P04R paired with P08R could ever replicate under the original free-panel inventories. For unrestricted uniform shuffles, exact multivariate hypergeometric allocation gives .033448 for enough bound and shared tokens. This integrates over E2's three P01L cells before sampling its disjoint P04R cells. The simulation found 1,696/50,000. With N rejection it was 1,790/50,000. P01L, P04R and P08R individually had 75, 11,697 and 7,505 opportunities under N.

Even giving each such packet its best order, only **93/50,000** could reach exact order p ≤.05 and 6/50,000 could reach .025. Averaging the binomial chance of ≤49 exceedances in 999 at the optimum gives 92.31 expected passes before the N test. These are sample-based optimistic limits for reordering N margins. Independent enumeration of placement masks and DP reproduced the entire distribution of minimum tails. Gain maxima can be summed here because the contributing legs share no permutation groups.

At the observed bound lengths and multiplicities, 10 and 22 possible shared-label profiles give 220 joint types. Of those, 103 can reach exact order .05 and 96 reach .025 with replication. They are not equiprobable. Two shared occurrences on each side never suffice (best p=.19259). At least five combined are needed for .05, six for .025. The actual count is two combined. Full containment of the shorter leg on both pairs gives 0 replicated passes in 216,000 joint placements because equal-length P08R containment is contiguous equality.

### Controls and Follow-ups 4, 7 and 8

| Arm | Positive gains on disjoint panels | Full detections |
|---|---:|---:|
| Alternating gaps, P04R/P08R/P10R templates 14/13/9 | 24/24 | 24/24 |
| Same construction, random order | 24/24 | 2/24 |
| N background | 1/24 | 0/24 |
| Additional random order | 96/96 | 2/96 |
| Two length-8 templates | 24/24 | 24/24 |
| Their random orders | 22/24 | 0/24 |
| Single middle deletion | 24/24 | 0/24 |
| Single near-edge deletion | 24/24 | 0/24 |
| Single-deletion lists scrambled | 21/24 | 0/24 |

Primary C passed. The dense random negative reached the allowed limit. All 24 dense random negatives had N p ≤.05, illustrating why the order test matters. The smaller alternating plants also passed. Both one-deletion variants **failed power**. Middle deletions scored 4 with N p=.001–.004 but exact order p=421/3240. Near-edge deletions scored 2 with order p=67127/77760.

For m distinct shared signs, a single private insertion splits an otherwise ordered run. Gain equals the shorter piece. Two balanced gaps score twice floor(m/2). At m=3,4,5,6,7,8 the exact order tails were .31250, .01567, .12994, .00540, .04367, .00145. Four is the first shared count to clear both thresholds. Independent full DP reproduced every histogram for m=3..8 and the audit confirmed all 288 control decisions. Adding a fifth shared sign leaves the gain unchanged while increasing chance matches.

For gaps after one shared sign, gain is 1 per pair. A random common permutation with no forward consecutive neighbours and at least one increasing pair already gains ≥1, regardless of inserted private signs. By gluing j of the m−1 ordered links and subtracting the reverse permutation, its probability is
`(sum_j (-1)^j choose(m-1,j)(m-j)! - 1)/m!`.
This is ≥1/3 for every m=3..19, so independent pairs give exact upper tail ≥1/9 at score 2. This bound assumes only these two scoring pairs, distinct common tokens and unrestricted single-stratum order.

## Limits

The fixed screen found no continuation through omissions under the registered maps. It cannot evaluate unbound signs, changed correspondences, copies separated by another atlas passage or material inside the openings. The atlas was held fixed throughout. No test of discovery bias, independent holdout, key fit, recovery gate or plaintext reading was made. Power on dense inserted examples cannot establish power on natural short omissions.

## Next

No further width or ordering search within W520 can produce replication. The full free intervals and every shorter prefix are covered, and the mapped labels themselves limit every pair except P08R to one match. A test allowing new correspondences or crossing copied cells would change the question.

WORK_SUMMARY id=W520 verdict=NOTHING readable=no gate=none eye_data=yes minutes=18
