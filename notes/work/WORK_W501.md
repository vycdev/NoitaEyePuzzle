# W501 — Distinguish word codes from repetition signs by their spacing (Codex worker, GPT-6, 2026-12-12 05:00:30–2026-12-12 05:26:49 UTC)

## Result

The proposed spacing peak detected 1 of 24 English word-code packets and 0 of 24 Finnish packets. It needed 18 in each.
On the Eyes, the first rank could supply at most four training gaps under any allowed shuffle. The rule required six.
Applying the minimum only to the finished class gave four held gaps in the band out of ten, against 3.60 expected (descriptive p = .366).
Even with the true sign identities supplied, these word codes often occurred next to each other or far apart.
This test cannot tell whether the Eyes contain word codes, repetition signs or neither. There was no decoding or key fit.

## Test as fixed before running

I2298-3 is marked unrun. Targeted searches of IDEAS and the research map found the archival nomenclator review and doubling proposals, no identical test. W459 and W484 tested neighborhoods. Here one anonymous class transfers by spacing alone. No key fit. Use batch 24 E, A, K, N and C. Reconcile JSON physical rows, corpus triangles and CSV, discard raw 0, use ascending body ranks. Use W459 lengths and atlas geometry, retain maximal contiguous runs outside body [0,24) and the union of both legs of all 18 spans. No gap crosses a hole. Check E after calibration, report its one predeclared descriptive score even if calibration fails, with no inference then.

For a segment length n with k hits there are max(k−1,0) successive gaps. At distance d in 3..9, each of n−d endpoint pairs requires two hits and d−1 interior misses. Its probability is choose(n−d−1,k−2)/choose(n,k), zero if impossible. Sum counts minus expectations across segments and divide by total gaps. This reference ignores label restrictions, which N restores. On panels 1–4 greedily append the best remaining rank, six rounds (83+82+81+80+79+78=483 trials), requiring ≥6 pooled gaps for each candidate, ties ascending (within 1e−13). No feasible extension means no detection. Score only the final class on panels 5–9. Require ≥10 held gaps, positive excess and inclusive upper p≤.05 from 999 full refits under N. Ineligible scores are minus infinity. One contrast. Shuffle all free cells together per panel with independent uniform permutations rejected on any adjacent equality including edges, 100000 attempts per panel then unknown. Replay using class bitmaps and direct scans.

K uses W459 rune boundaries and word starts, removing EN titles and THE END, NFC uppercase alphabetic runs retaining accents. Rank complete words and internal nonoverlapping doubled consonants (W459 vowels and inner sites) separately by I–XVI counts, lexical ties, take six each. Draw 24 independent triples per language. W contracts all six words in XVII–L to distinct codes before truncation, no spaces. Sample nine uniform independent complete word starts with 136 words of room. D contracts each of the six doubles to its own code. To match W's total code rate exactly, draw D starts uniformly conditional on the same nine-panel total by suffix count DP over all allowed starts, reporting conditioning and reuse. R uses ordinary letters from W starts, overwriting uniformly sampled sites in each panel with its shuffled W code multiset. If D total impossible redraw triple, cap 128. Rates refer to semantic hits before aliasing, no requirement that all six occur. Randomly permute 83 ranks per triple, reserve six plus one common spare for consecutive identical special emissions. Divide 76 evenly round-robin among the edition's letters (random letter order), cycle per letter across panels as W459. Avoid a leading 66 collision by rotating rank assignment away from first emissions, no additional cell inside lengths. Check for no repeats. No full coverage requirement. Seeds are big-endian SHA256 of W501|arm|case, zero-based cases, EN/FI for triple generation, language+W/D/R for N, E for target. Require ≥18 W calls and ≤2 D and ≤2 R separately in each language before any Eye inference. Failed C or replay means UNCLEAR, calibrated miss gives no support in this scope.

### Follow-up 1 — can the search even start?

The literal six-gap floor gives no start on E or 999 N draws. Before further analysis, bound the gap count for every possible single seed using the free histogram in each training panel: k hits need at least one occupied segment when k>0. Tighten this by packing hits into longest segments first with alternating positions and fixed equal seams blocked. This relaxation ignores competition with other labels. Check actual positions and report the full bound distribution. Audit how often the first rank or the final class can be genuine on all plants. Independently reconstruct the plant sites from verse and check the rank assignments.

### Follow-up 2 — six gaps on the completed class

The queue can also be read as applying the minimum only to the six-label set. As a sensitivity check on the same plants, choose among positive-gap extensions maximizing the same fraction in rounds 1–5, and require six pooled gaps in round 6. Keep lowest-rank ties, same N draws and C. Record one descriptive E replay with the identical sensitivity rule, even if calibration fails. Neither analysis can override failed C. Use Holm for these two E comparisons if making any inference. No other E score.

### Follow-up 3 — supply the class and remove carrier artifacts

For the primary triples grant all true semantic sites including any spare. Count training ≥6, held ≥10, both, positive and significant held excess. Use an exact conditional distribution under independent uniform binary placements in each segment given hit counts. This reference tests spacing of indicators, ignoring the identity constraint on repeated emissions. Use an unrestricted oracle (ignore both support cuts) too. Compare masked, [24,end) and full panels, plus full nine panels together without learning or support cuts. Verify distribution against all binary strings through length 13. Record the full gap histogram through distance 12 plus overflow. These are synthetic diagnostics at nominal .05, not additional target tests.

### Follow-up 4 — exact opportunity, without D conditioning

The pooled supplied W fraction was below its reference even on full panels. Freeze a census of every admissible XVII–L start at each width in each edition for natural W and natural D separately. Use the same 136-word room rule with no matching rejection. Tabulate expected gaps, band count and placement reference per packet. Convolve the exact panel distributions of (gaps, band hits) across independent starts. Report the exact probability of passing both support cuts with the true class on A, post-24 and full frames, and the upper bound obtained by additionally requiring at least one held band hit. For W require also that a true singleton could seed the primary search, using a union bound across six signs on the joint training condition. Verify by a second scan of all start ranges via interval counting. Check small convolutions by brute force. No target test.

### Follow-up 5 — why a word-length interval might disappear

In the two continuous XVII–L streams, count consecutive W codes by distance 1, 2, 3–9 and ≥10, stratified by number of intervening words (0, 1, 2, ≥3). Tabulate dominant adjacent pairs. Compare band and adjacency rates to a uniform permutation of the exact source word multiset. Compute the expectation analytically from finite-population sampling of runs of intervening ordinary words. Confirm by 999 independent word-order shuffles per edition (seed arm language+order, replicate index). Evaluate two-sided inclusive deviations with doubled smaller tail and Holm over four diagnostics, reporting source effects only. Check runo boundaries separately by excluding cross-runo pairs. This distinguishes effects of contraction and word frequencies from effects of source order.

### Follow-up 6 — best possible discrimination with the true spacing summaries

A direction error could spoil even a well-powered one-sided test. Freeze a stronger comparison on the same finite source law. Supply identities, omit both gap cuts, and grant the ordered vector of (hit count, 3–9 gap count) in each free segment plus the exact source distributions. This determines all ingredients of the true-class statistic, but excludes hidden-label information and raw distances. How sensitive can *any* rule on this information be at false-call probability 2/24? Compare the optimal randomized likelihood-ratio rule to 18/24, separately against each rival. Use the held five panels, then all nine as an upper comparison, both with A and full panels.

For W vs R use natural independent W starts with no rejection. Give R identical segment hit counts and uniformly random binary placements within each segment. For W vs D remove rate information exactly. In each panel let the common distribution of the vector of segment hit counts be proportional to the pointwise minimum of the two empirical probability masses. Within each vector draw a natural start uniformly conditional on it for each arm. Report overlap before renormalizing. This symmetric common part avoids forcing one arm into a tail of the other. The samples are semantic events before coding, with no identity constraint. For each binary comparison combine independent panel likelihood ratios using a log grid and bound the attainable sensitivity from above and below, checking against exact tiny products. These limits apply to these observations and laws, not to all spacing tests.

### Follow-up 7 — is it the band or any spacing information?

The 3–9 sufficient statistics miss the sensitivity benchmark even with perfect information about both laws. Before running, replace the band count with (a) the count of adjacent class gaps, motivated by the order diagnostic, and (b) the entire ordered successive-gap tuple, retaining segment hit counts. Use the same likelihood envelope, masks, comparisons and rates as Follow-up 6. For (b), R has n minus the sum of those gaps possible translations in a segment with k>0. For (a) count placements by the number of hit runs. Check both by enumeration through length 13 and cross-check the previous likelihood bounds using a separate implementation. A high result on (b) can reflect memorization of exact source passages. As a check split XVII–L into XVII–XXXIII and XXXIV–L. For the two halves, independently tabulate the held A signatures using the 136-word room rule within each half. Measure how often full gap lists, adjacent counts and band signatures on one side occur on the other, both unconditionally and conditional on seeing ≥2 gaps in a panel. No model selection or target inference.

### Follow-up 8 — check the close Finnish full-spacing bound

The numerical full-gap-list FI vs R upper value on all nine complete panels is within .002 of .75. Certify the comparison independently with an integer upper bound for sensitivity at 1/12 false calls. Use the same natural W starts and condition R on the W counts in each full panel. Give a detector all nine counts and ordered successive gaps. Rebuild signatures by consuming complete words from each start. On the W support lower-bound Q/P (R over W) by an exactly rounded-down power of two on a fine grid. Convolve integer multiplicities by summed bin via packed polynomials. Use a rational upper bound on the fractional-knapsack optimum, verifying all rounding inequalities. Also test the actual five held A panels under the original R overwrite rule (condition only on total panel hits, not free counts) with all within-segment hit counts and gap lists, granting the full panel count. This checks sensitivity to conditioning. No generalization outside the specified observation and reference laws.

### Follow-up 9 — a positive control and an optimistic rearrangement bound

Freeze 24 fresh independent natural W packets per edition (no D matching rejection, same generator, seeds language+natural). With exact W ranks supplied, compute the best possible number of in-band gaps within each segment subject to the actual hit count. For k≥1 this is min(k−1, floor((n−k)/2)), since a band gap needs at least two intervening empty sites. Also maximize over all allocations of the same panel free hits across its free segments, using DP at every possible total gap count. Compute ceilings on packets satisfying both support cuts and positive score, then add the primary true-seed necessity. This relaxes all ordinary-label competition and is an optimistic bound only on true-class detection.

For a mechanical positive control independent of the text law put the true labels every sixth free site restarting at offset 0 in each segment, cycling through six differently permuted ranks in random order without adjacent equality. Give one rank every other hit in the long training W2 segment so a legal single seed exists. Use ordinary random labels from the other 77 elsewhere, suppress direct repeats, and produce a paired negative by uniform legal within-panel free shuffling. Use 24 independent pairs (arms forced, forcedP, forcedN for generation, positive N, negative N). Check the supplied-set score and both hidden-class selectors on 999 N replicates with full replay. Verify exact class overlap. A supplied-set detection in ≥18 and ≤2 negative calls validates the machinery for an extreme known-set effect only. No C credit.

### Follow-up 10 — separate greedy search loss from scoring loss

Only 2/24 extreme planted packets triggered the blind primary even though all 24 supplied-set tests worked. Freeze an exhaustive training diagnostic on these 24 positives only. Enumerate all choose(83,6) sets, with ≥6 training gaps, no singleton prerequisite. Count strict improvements on the planted objective and exact ties to numerical tolerance 1e−13. Compare to the maximum number of training gaps among sets whose every gap lies in 3–9, counting all ties and whether the true class uniquely wins this alternative. This is a finite ranking diagnostic on an engineered effect, no statistical or held-out claim. Check winners independently via rational scans, small alphabets exhaustively, and count subsets explicitly. Single process cap 1800 seconds, incomplete counts UNKNOWN. No additional E tests.

### Follow-up 11 — finite chance of passing the calibration count

An upper bound on sensitivity at a population false-call rate is not a bound on passing C by chance. For the held FI vs R comparison of Follow-up 8, check whether D admissibility removes any possible W totals. If none are removed, bound the chance that a fixed independent per-packet rule observing just those summaries gets ≥18 W and ≤2 R calls across 24 paired cases, at **any** operating threshold. Drop D from the success event. Reuse the integer likelihood relaxation with 1/1000-wide false-rate bins, take sensitivity at each upper edge and false rate at the lower edge. Use the most favorable coupling of two binary calls in each pair. Verify the small-count joint probability by enumeration. If D removes any total, report only the natural unconditional W comparison. No transfer to the arbitrary hidden-class estimator.

### Follow-up 10 replay

To audit the full rank counts beyond tiny alphabets and witness checks, independently enumerate the same six-sets as two sorted triples. Use segment bitmaps for the three-to-nine criterion (a preceding hit in the last nine, none in the last two), and the telescoping expectation. Compare all counts and optimum values. Replay cap 1500 seconds, report any incomplete replay.

### Follow-up 12 — isolate placement from the carrier

In the primary EN triples D could match only about half the W draws. Also R changes the ordinary text. Freeze a last synthetic check using 24 fresh W/D pairs per edition. Match per-panel **total** code count from the normalized common part of their count distributions, draw offsets independently conditional on that count. Compare W459 cycling with independent uniform legal ordinary-alias choices on those exact offsets. For each W carrier add a relocation twin. Within each free segment keep the ordinary rank sequence in order, shuffle just the special labels (including spare) and interleave uniformly, rejecting equality including fixed edges. Require exact fixed cells, all segment histograms and ordinary subsequences unchanged. Cap 100000 per segment, unknown on cap. Repeat both selectors with the usual 999 N full refits (same N seeds across selectors). Arms for starts language+common, encoding language+cycle or iid, twins append twin, N append W, D or T to encoding arm. Record case IDs, overlap, calls, true rank intersection and eligibility. Use C as a descriptive sensitivity benchmark only. No setting can reopen E.

## What was run

Reproduce from repository root with `bash scripts/work/W501/run.sh`. Scripts below are in `scripts/work/W501/`. Results are in `results/work/W501/`. Python 3.9.6 standard library, Apple clang 21.0.0, arm64, libc++, C++17 -O3. Native N uses the 32 SHA bytes in digest order as seed_seq words, mt19937_64 and std::shuffle, replicate first then panels in order, repeating individual panels until legal. Exact shuffle streams depend on the standard library. The installed python3 worked without third-party packages.

- `source.py` imports W459 geometry and lengths. It compares all 1,036 raw cells by two physical reconstructions and both carriers. The body chart is 0–82. Atlas and prefix masking leaves 49, 23, 33, 77 | 84, 99, 43, 19, 21 cells, 182 training and 266 held. There are nine training segments and ten held. Synthetic body lengths sum to 1,027, with an additional external 66 as in W459. E has 66 at body 0.
- `score.cpp` uses merged position lists, plus a separate bitmap refit of every observed and shuffled packet. The two expectation implementations use the endpoint sum and the difference of gap survival probabilities at 3 and 10. For k≥2 the latter count is (k−1)[C(n−2,k)−C(n−9,k)]/C(n,k). `check.py` recomputes observed fits with rational arithmetic. `audit.py` re-extracts words, rebuilds W and D from offsets, checks R replacements and verifies the carrier, supplied ranks and seed bounds. No shuffle hit its cap.
- `plants.txt`, `eye.txt`, `late*.txt`, `forced_*.txt` and `matched.txt` contain arm, case, six picks (−1 missing), training and held triples (gaps, band, expected band), nulls at least as high, eligible nulls, nulls without a start, panel attempts, worst attempts. Unscorable fits have placeholder zeros. `receipt.json` lists hashes and sizes for inputs and regenerated packet files, call indices and shuffle counts. `cases.json` and `matched.json` give draws and keys or reserved ranks.
- Main synthetic generation 2.6 s, 144 × 1,000 primary fits 21.9 s, same late-floor fits 29.3 s, E under one second for both combined. Main rational checks and source audit about 12 s. Oracle 0.4 s, census 49 s, order 154 s, power 39 s, detail 62 s, certificate 64 s, chance 40 s, forced generation and three score runs 35 s. Exhaustive ranking 166 s. Additional timings below. Timings are elapsed per job and overlap.
- Development corrections concerned a tiny order fixture with too few noncodes, the Python checker initially retaining the early floor then scoring incomplete five-sets, and slow unpacking of the integer convolution. The latter was interrupted after 124 s and rerun after hoisting a loop invariant. No observed test rule or draw changed. An initial compiler launcher cache write was denied. The final commands use the installed compiler directly with local temporary storage.

## Results

### Calibration and the Eye observation

K yielded 41,477 / 88,346 English and 20,107 / 48,082 Finnish training / application words. W uses THE, OF, AND, TO, IN, A or ON, EI, ITSE, SIITÄ, VÄINÄMÖINEN, VANHA. D uses LL TT MM SS RR PP or LL TT KK NN SS MM. The six codes share one emergency alias. It was used 17 times in English R, never in the other primary arms. The editions have 28 and 20 letter types.

| 24 per row | Started | ≥10 held gaps | Calls | Late floor complete | Late ≥10 held | Late calls |
|---|---:|---:|---:|---:|---:|---:|
| EN W | 7 | 7 | 1 | 23 | 16 | 1 |
| EN D | 7 | 7 | 0 | 24 | 17 | 0 |
| EN R | 8 | 8 | 2 | 24 | 13 | 0 |
| FI W | 0 | 0 | 0 | 23 | 13 | 1 |
| FI D | 1 | 1 | 0 | 24 | 20 | 0 |
| FI R | 0 | 0 | 0 | 24 | 13 | 3 |

Neither rule met C. No true dedicated rank could start in any primary packet. EN W case 0 picked 32,52,75,26,31,2, with one true rank, 18/24 held gaps versus 11.95 expected, p=.011. Neither late W call included any true rank. No six-set matched the truth. Eligible null counts ranged from 593/23,976 (FI W) to 13,000/23,976 (EN D) under the primary rule. The low sensitivity is partly mechanical.

**Follow-ups 1–2.** For a rank with k free occurrences in a panel, the number of gaps is at most max(k−1,0) even allowing arbitrary rearrangement there. Summing over the four training panels gives the upper-bound histogram for gaps 0,1,2,3,4 of 52,19,8,3,1 ranks. The seam-aware packing bound is identical. Rank 62 alone reaches four, with counts 0,2,0,4. Observed gap frequencies are 57,20,3,2,1. Hence no first rank is possible anywhere in N. The primary p=1 is a no-fit convention, not a measured absence of spacing.

With the late floor, ranks 9,0,4,12,24,80 gave training 5/7 against 2.875 and held 4/10 against 3.598 (excess fraction .04018). Ranks 4 and 24 had no training occurrences and entered by low-rank ties. The held distances in segment order were 16 | 12,12,8 | 2,7,37,9,34 | 5. There were 365 equal-or-higher refits among 999, 977 eligible. Even a two-comparison Holm adjustment would give .732 for this smaller p. No inferential credit follows failed C.

### Follow-ups 3–5 — source and exposure

The W/D/R totals matched exactly per triple, 35–54 EN and 3–15 FI. Natural EN W totals extend to 199 while D reaches only 55. The probability of a matchable W draw is .52761 EN and 1 FI. EN took 51 attempts for 24 triples. Exact D totals for accepted cases have unconditional probabilities from 1.36e−30 to 4.61e−12 EN and 2.64e−12 to 1.48e−5 FI. Of 216 sampled D offsets, 123 EN and 212 FI were distinct. The DP draws uniformly among tuples of starts at the required total by weighting each panel count by its number of starts times the remaining completion count. It cannot make those passages representative.

`oracle.py` counts uniform placements by distributing n−k blanks among k+1 slots. Requiring j chosen internal slots to have 2–8 blanks gives the jth binomial moment by inclusion-exclusion. Binomial inversion and independent segment convolution give the exact upper tail. All 16,382 binary strings of lengths 1–13 agree. With true W sites supplied, only 1 EN and 0 FI packets passed both support cuts. No W packet reached the nominal upper .05 tail even dropping both cuts, on A, post-24, full held or all nine full panels. On A the pooled held counts were EN 41/149 against 53.66 expected, FI 0/6 against 1.73. On all nine full panels EN had 237/965 against 301.51 and FI 0/74 against 12.67. See `oracle.json` for all arms.

`census.py` removes the D acceptance restriction. It covers 88,211 EN and 47,947 FI starts per width, checking every aggregate gap count by counting which start intervals include both endpoints. Independent panel convolution gives the following probabilities for the supplied class. The last column also requires a held band hit and unions the six possible training seeds, so it only bounds calls selecting the entire genuine W class.

| Source | Both cuts A | Both post-24 | Both full | Held A band / expected per packet | A true-set call upper |
|---|---:|---:|---:|---:|---:|
| EN W | .13632 | .96171 | .99746 | 2.475 / 3.238 | .002036 |
| FI W | 5.33e−11 | 1.73e−7 | 6.07e−6 | .0136 / .1215 | 2.34e−15 |
| EN D | 1.10e−15 | 2.97e−8 | 2.77e−6 | .0715 / .0921 | — |
| FI D | .01590 | .71810 | .93338 | 2.290 / 1.997 | — |

`order.py` shows why a word-length peak is unreliable. Consecutive coded words produce distance one. One intervening ordinary word produces its length plus one. Among 19,385 EN gaps, 2,459 were adjacent and 4,403 were in-band, including 3,882 with one intervening word, 504 with two and 17 with more. FI gave 290 adjacent and just 21 in-band among 1,933 (20, 1, 0). VANHA VÄINÄMÖINEN alone supplied 194 adjacent pairs. Neither edition had a distance-two gap. Excluding the 33 cross-runo gaps per edition removes only distances ≥10.

Shuffling whole words predicts 4,253.70 adjacent and 3,892.84 in-band EN, 77.75 and 61.34 FI. The analytic calculation samples the number of intervening words without replacement, then counts ordinary length subsets summing to 2–8. The 999-shuffle means agree within 1.50 Monte Carlo standard errors. All four two-sided p=.002, Holm .008. These are source-order differences. English gains band hits relative to scrambled **words** while falling short of the random **cell** reference used in W501.

### Follow-ups 6–8 and 11 — what perfect knowledge could buy

Let P be W, Q the comparator. A detector supplied with the true classes may choose any decision on the stated spacing summaries. To maximize its W call probability at Q call probability ≤1/12, take observations in order of increasing Q/P and randomize at the boundary. Exchanging any selected P mass for the same mass at a lower cost proves optimality. Ratios multiply across independent panels. Q-only states never help.

`power.py` bins log2(Q/P) in steps of 1/256 and bounds the cost of each combined bin by both endpoints, checking 50 tiny products by exact enumeration. `detail.py` and `envelope.cpp` independently recompute the band comparison, then evaluate adjacency and complete gap lists. They coarsen observations for a lower bound and split each observation across two adjacent ratio knots preserving both masses for an upper bound. Forgetting the knot recovers the original observation. The grid for that calculation is 1/128 bit. All 16 band intervals overlapped on replay. The R mass for j adjacent gaps uses k−j runs of hits, with positive run lengths and at least one blank between runs. Both the adjacency and list counts pass exhaustive length 1–13 checks.

Approximate upper sensitivities below, rounded to three decimals. The entries in each column are **band / adjacency / full ordered gaps** with counts retained. Each cell has its own optimal decision. R conditions on segment hit counts. D uses the common count-vector mass, ranging over panels from .180–.501 EN and .273–.540 FI on A, .123–.176 EN and .227–.283 FI on full panels.

| Rival | A held five | A all nine | Full held five | Full all nine |
|---|---|---|---|---|
| EN R | .221 / .427 / 1 | .281 / .570 / 1 | .322 / .589 / 1 | .442 / .757 / 1 |
| EN D | .130 / .208 / .491 | .142 / .269 / .589 | .173 / .433 / 1 | .194 / .575 / 1 |
| FI R | .160 / .220 / .270 | .196 / .299 / .366 | .171 / .385 / .576 | .214 / .528 / .748 |
| FI D | .259 / .518 / .608 | .350 / .672 / .755 | .304 / .877 / .998 | .446 / .967 / 1 |

The band summaries alone have low power even when their direction and weighting can be chosen optimally. Full lists sometimes identify a finite source. Pooling both directions of the half-book test, only 44,323/165,892 EN and 2,781/5,172 FI held panel windows with ≥2 gaps had their exact W signature represented in the other half. For band counts the corresponding figures were 165,134 and 5,003. Unconditional full-list recurrence was 72.38% and 98.70%, inflated by empty and short observations. These are counts of overlapping starts, without independence claims.

**Integer check.** `certificate.py` rebuilds FI from the verse. For a panel with m total true hits, a particular observed list with k>0 hits in a segment of length n has n−sum(gaps) translations, and an empty list with k=0 has one placement. Multiply across free segments and choose any remaining hits in the masked complement. Divide by C(panel length,m) and weight by the W frequency of m. This implements the original R overwrite distribution for the supplied semantic class, including the spare. The exact ratio to the W frequency of the observation is rounded down in log2 bins of width 1/2048 using integer powers. Exact polynomial products convolve the source-start counts. Each resulting lower cost is rounded down again to a multiple of 2⁻⁶⁴. Spending the budget at these discounted costs can only increase attainable sensitivity. `certificate.json` records the resulting rational bounds.

- All nine full FI panels, counts and ordered successive gaps, give sensitivity ≤.748146 at false rate ≤1/12. The small margin alone would say little about 24 realized cases.
- Held five A panels, even granting every panel's total m as well as within-segment hit counts and ordered gaps, give ≤.308760. This differs from .270 above because R now redistributes hits across holes and segments. All FI W totals 0–71 have D support, so matching did not filter these draws.

`chance.py` checks the **finite** 24-case implication. At population false rate ≤1/12, the binomial upper tail for ≥18 W calls is ≤.000011061. Even allowing any false rate, the probability of both ≥18 W and ≤2 R calls is ≤.006068. Within each .001 false-rate bin, use the lower edge for false calls and the upper edge's optimistic W rate. For fixed marginals p,q the most favorable per-pair overlap is max(0,p+q−1). Holding the other 23 outcomes fixed, increasing joint overlap shifts mass from discordant calls to both and neither. The change in success probability is zero except when the other cases have exactly 17 W and two R calls, where it is negative. Enumerating multinomial counts at minimal overlap therefore gives an upper bound, verified on small direct products. The largest bin bound was for [.293,.294]. Dropping the D constraint is optimistic. This certificate assumes independent pairs and the same fixed per-packet rule, with no features beyond the supplied observations. In particular it cannot bound an algorithm inspecting ordinary-letter patterns or absolute token positions.

### Follow-ups 9–10 — extreme controls and exhaustive replay

`forced.py` drew natural W packets with totals 41–71 EN and 2–9 FI. Even optimally moving true hits within their segments, only 6 EN and 0 FI packets could pass support and have positive held excess. Allowing movement across free segments of the same panel gave 14 and 0. Also requiring a possible genuine singleton seed reduced these to 0 and 0 within segments, at most 1 and 0 across segments. Maxima by segment were checked against the exact distribution through length 13.

In the regular six-cell control, all 25 training gaps and all 40 held gaps were in-band, with expectations 13.57 and 21.37. The supplied-set test called 24/24 positives and 0/24 negatives. Hidden selection called 2/24 and 0/24, or 1/24 and 1/24 with the late floor. Neither picked the true six together even once.

`exhaust.cpp` exhausts 377,447,148 sets per training packet by incremental local gap updates. There were 9,058,731,552 trials, 6,544,955,688 meeting the gap floor. The planted excess fraction .45715 was beaten by 109,051–554,740 sets per packet. Maximum scores ranged .61813–.68610. This explains why simply replacing greedy search with global maximization would still miss the class. By contrast the largest perfect-band support was 25 in every packet, uniquely identifying the plant in 23, with two sets tying in case 9. This only describes the engineered control. `verify_exhaust.py` checks the winners and all 924 six-subsets of ranks 0–11 per packet by direct rational scans.

### Follow-up 12 — closer controls

`matched.py` took 3.7 s to generate 288 packets, then 55.0 / 62.9 s for the two 999-refit menus and 18.8 s for rational checks. The common per-panel count mass was .123–.176 EN and .227–.283 FI. T is the within-segment interleaving twin. Worst twin rejection count including acceptance was 80 tries. Entries are counts out of 24, in W / D / T order.

| Carrier | Primary eligible | Primary calls | Late eligible | Late calls |
|---|---|---|---|---|
| EN cycle | 5 / 5 / 5 | 0 / 0 / 1 | 21 / 20 / 21 | 2 / 1 / 4 |
| EN independent | 13 / 16 / 14 | 0 / 2 / 0 | 17 / 13 / 16 | 1 / 2 / 3 |
| FI cycle | 0 / 1 / 0 | 0 / 0 / 0 | 15 / 18 / 16 | 0 / 0 / 0 |
| FI independent | 7 / 10 / 7 | 3 / 0 / 2 | 16 / 17 / 16 | 1 / 2 / 3 |

All three FI primary W calls selected zero true ranks. Across the four late W calls there was only one true rank in total. Neither selector ever picked all six. Changing ordinary aliases improved eligibility in the primary without making the spacing peak diagnostic.

### Replay checks

The independent `recount.cpp` pass took 304 s. It split each six-set into two sorted triples, testing the preceding nine and two sites by separate bit shifts. All 24 totals, admissible counts, improvement and tie counts, best objective values to 1e−13, perfect maxima and multiplicities agreed. Across all score files there were 1,010 observed tests including controls and reuses, each with 999 legal null refits. The worst panel took 238 attempts. Regenerated synthetic inputs and receipts were byte-identical.

## Limits

These are two particular verse editions, six frequent codes, one distance band and one panel split. Masking here conditions on a published atlas. The shuffled strings need not preserve its relationships outside fixed positions. The synthetic D signs stand for compressed internal pairs. Other doubling conventions, vocabularies, source genres, homophone laws and non-spacing cues remain open. No key, word mapping or readable text was sought. No owner recovery gate was run.

The complete search and the power bounds answer different questions. The former ranks all training classes in engineered examples. The latter bound decisions from supplied-class gap summaries under stated sampling laws. An anonymous selection can trigger on unrelated labels. None of the synthetic bounds exclude an Eye cipher. With the primary start proven impossible, the alternate rule uncalibrated, and the natural spacing predictions checked over the entire specified source, further draws cannot repair the stated test. A different observation or source hypothesis would require new work.

## Next

No further W501 runs recommended.

WORK_SUMMARY id=W501 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=26
