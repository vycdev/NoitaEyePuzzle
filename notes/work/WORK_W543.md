# W543 — Measure false language calls on coherent rival verse (Codex worker, GPT-6, 2026-12-12T12:17:18Z–2026-12-12T13:33:17Z UTC)

## Result

The English and Finnish judges accepted 479/512 and 509/512 intact native packets. Both rejected every intact and shuffled foreign packet.
Neither judge can accept any legal intact rival packet, even after arbitrary within-body word permutations. The predicted tenfold excess fails.
Native word shuffles were much harder controls, especially in Finnish, where 492/512 passed.
This tests language scores on two Kalevala editions. It identifies no Eye plaintext and validates no general readability judge.

## Test as fixed before running

Synthetic only. I2249-10 (EASYNEG) in notes/IDEAS.md predicts *fewer* foreign calls. CHECK_2249 suggests comparing foreign prose and salads. W543 explicitly asks for *more* intact rival calls, so that is the sole primary direction. Targeted searches for wrong language, EASYNEG, coherent negatives, rival verse, salad and W517 in the ideas and research map found step 1042 (notes/SALAD_JUDGE_20261105.md, other books and word Markov controls) and earlier wrong-language recovery trials, no identical paired test. No selector, cipher, Eye inputs, gate or retrospective grading.

* K = data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt, W214 runo breaks, omit English titles and epilogue, NFC upper. Maximal alphabetic runs, fold ÅÄÖ to AAO and the four English È/É to E to keep all letters with zero out-of-alphabet terms. Join across cuts inside runos. Use W517 running.term and its imported tables_for, preserving EN26 and FI29 smoothing even after folding. Train separate add-one conditional tetragrams within runos I–XVI. Score by fsum of 1,000 within-body natural log terms divided by 1,000.
* Batch 26 RNG overrides the general queue seed. Python Random seeded by big-endian SHA256 of W543|arm|case, case zero-based. Arms cal-EN, cal-FI (256 each XVII–XXV), test-EN, test-FI (512 each XXVI–L). Draw a uniform runo then independent uniform inclusive legal letter starts at lengths 98,102,117,101,136,123,118,119,113. Overlap allowed. On each test packet draw all nine within-body letter shuffles then nine uniform within-body permutations of clipped word tokens before concatenation. Keep both partial edge tokens in the permutation when present. No rejection. Score both judges separately. Native calibration threshold is linear empirical p10 (average of ranks 26 and 27 of 256), call at or above.
* Require ≥80% held native sensitivity and ≥10 intact foreign calls per judge, intact count ≥10 times EACH corresponding shuffled foreign count, and all four one-sided exact paired upper binomial tails (intact-only successes among discordances under fair signs, empty gives 1) passing Holm .05 together. Zero denominator gives no finite ratio, 0/0 never earns credit. Failed sensitivity or audit gives UNCLEAR. A calibrated miss gives NOTHING. No inference of equal rates from zero counts.
* Resample 25 test runos with replacement as clusters 10,000 times (arm boot, replicate as case), shared indices across languages and arms, pool packets with multiplicity. Give linear 95% percentile intervals conditional on calibration for sensitivity, false rates and paired differences. Independently parse, recount and verify scores within 1e-10 and calls exactly. No human readability claims from threshold calls.

### Follow-up A — Is the absence of intact calls a sampling accident?

For each judge exhaust every intact foreign window of all nine lengths in each test runo. Add per-length maxima within runo, then maximize over runos. This is attainable because starts are independent. Compare to the fixed threshold. Also compute the global minimum intact native test packet and minimum legal native calibration packet to check separation even under calibration resampling. Use rolling sums and independent direct window summation, verify winning coordinates, certify strict inequalities with outward allowances for numerical error. No additional p-values. If the intact maximum fails, no choice of shuffled controls can rescue W543.

### Follow-up B — Does the same threshold accept disrupted native text?

The native twin counts were visible in the primary receipt. Treat these as exploratory. Test the counter-hypothesis on fresh draws with stronger disruption, preserving cut edge fragments in place and forbidding adjacent original word indices in original order among the permuted whole words. Use uniform rejection (cap 1,000 per body, failure UNKNOWN), 32 new packets per test runo and language. Uniform starts as before, RNG arm hard-LANG, case 32*(runo−26)+replicate. Compare native and foreign scores on intact, constrained word permutations, and letter permutations of the same interiors with fragments fixed. Draw all word shuffles before letter shuffles. Count calls and decompose score changes exactly into within-token vs crossing terms on the word arm. Report range across runos and fraction of terms invariant by construction. Diagnostic only, no new hypothesis tests or regrading.

### Follow-up C — Integrate over every possible packet of starts

A's calibration minimum need not exceed the rival maximum. Bound sensitivity at the observed cut under the actual uniform-runo/independent-start law and bound the chance that a *new* calibration sample could put a cut within intact rival reach. Use fixed-point log sums, round each body down on a 0.1 total-log grid and bracket by adding nine grid units plus roundoff to the packet. Multiply nine integer histogram polynomials without carry using packed integers, verify total mass, moments and modular polynomial identities, and check on small exhaustive examples. Average exact rational bounds equally across runos. For calibration count packets scoring at or below A's rival maximum (including numerical allowance). At least 26 of 256 such independent packets are necessary for the interpolated cut to admit even one rival. Use the binomial upper tail at the upper probability bound. Report as distribution calculations under these fixed books and draws, no significance test.

### Follow-up D — Can adversarial word order fool a foreign judge?

On each primary test packet, bound the best possible foreign score over *all* rearrangements of the clipped tokens within each body. Charge internal terms exactly. For each token take the best legal incoming contribution relaxed over possible predecessor suffixes in that body. Allow missing history at starts. Also enforce at most one start and distinct predecessor indices via maximum-weight assignment where needed. A strict upper bound below threshold certifies rejection, unresolved cases stay UNKNOWN unless witnessed directly. Validate bounds against exhaustive small permutations and independent scoring of the primary shuffled and intact realizations. No optimizer on Eye inputs, no statistical credit.

### Follow-up E — Bound rare letter-shuffle calls analytically

For each primary test packet, conditional on its body histograms, uniform letter shuffling is uniform over the product of distinct arrangements. Bound the number accepted using the sum of the judge's conditional probabilities, at most one per allowed vector of starting triples. Use the exact number of distinct first triples per body. Divide the resulting count bound by the exact multinomial product, cap at one and report the sum over the 512 trials per direction. Verify on exhaustive short examples and by an independent log-factorial calculation. Extend to the full packet law by averaging the uncapped multiplicative bounds separately over legal starts for each length and runo, then capping at one per runo. This last result may be loose. No new p-values or claims about nonuniform shuffles.

### Follow-up F — Tighten the letter bound without a rare-event simulation

The uncapped average in E was dominated by a few windows with extremely few distinct arrangements. Use min(1,z) ≤ z^p for p in {1,1/2,1/4,1/8,1/16}, then independence within runo. Take the smallest valid bound per runo. Compute roots by repeated upper integer square roots with a common denominator for each length. Check against E at p=1. These are simultaneous inequalities, no fitted threshold.

### Follow-up G — Word-order risk over the full sampling law

Extend D to every legal start using a cheaper relaxation first. Allow reuse of a predecessor and of the earlier tokens completing its history. Still require one first token per body. For each successor head, maximize its crossing score over the union of possible preceding contexts. Internal terms stay fixed. For efficiency precompute repeated context costs. Check the relaxation dominates the D bound on all primary packets, as well as intact scores for every start. Compute the upper chance of any word arrangement reaching threshold via C's integer convolution. If the upper probability is nonzero, try tightening the largest bounds via D's assignment, budgeting up to 100,000 windows per judge, ordered by largest upper average per term with deterministic runo, length index and start tie breaks. Keep loose bounds on all other windows. Any residual upper tail is unresolved, never evidence for a possible call.

### Follow-up H — Does the mismatch depend on the exact cutoff?

Diagnostic only, no selection for later use. On each already scored sample (primary and B separately), describe the entire empirical threshold range by two necessary conditions. First take the highest possible threshold retaining ≥80% native intact packets. Count native word permutations at or above it, giving a lower bound for all eligible thresholds. Second, over all thresholds retaining ≥80% native intact and ≥10 intact foreign packets, maximize the intact foreign count divided by the larger of the two foreign shuffle counts. Count a zero denominator with positive numerator as infinity. This tests whether any scalar threshold could even reach the requested tenfold margin on these paired samples, ignoring significance. Use a descending sweep with ties and an independent count at each distinct foreign intact score. No change to the primary cutoff, verdict or Holm family.

### Follow-up I — Limit short-word reuse in the full-population bound

G can repeatedly use a single one-letter predecessor with missing history. Check an independent tightening over all starts. Charge 3.25 natural log units per missing prediction, close to log 26, and refund exactly three charges per body. For each token take the best charged incoming score from a full-length predecessor (at least three letters) or the start. Only as many positive improvements via short predecessors as there are short tokens can occur, so add at most that many largest gains. Allow repeated starts at the charged price and all other predecessor reuse. Apply C's outward bounds. Compare to intact windows, sampled word permutations and exhaustive tiny controls. Neither this calculation nor G authorizes an assertion of existence from a positive upper bound.

### Follow-up J — Resolve any remaining upper tail by refining only maximizers

For each runo where I still permits reaching the cut, regenerate its bounds and check the same maximum. Apply D's matching relaxation to each current length maximizer, using I's missing-term charge and exact three-charge refund. Reinsert the tighter bound and repeat until the sum of the nine maxima is below the threshold with 10⁻¹⁰ slack, all maxima already use matching, or 2,000 body assignments per runo have been evaluated. Validate priced matching with exhaustive small cases, dual feasibility and the corresponding intact body. If all runos clear, every permutation of every set of legal starts fails. Otherwise give a residual upper bound and leave feasibility UNKNOWN. This step only certifies universal rejection when a strict upper bound suffices.

## What was run

Run from the root with Python 3.9.6, standard library only. Use `python3 -B scripts/work/W543/<file>` in the order below. Outputs are in `results/work/W543/`. No bulk plaintext, dependency installation or downloads. At most two single-threaded processes concurrently. Elapsed seconds per script, including checks, overlap where run concurrently.

| File | Receipt | Seconds |
|---|---|---:|
| screen.py | screen.json, packets.json | 19.82 |
| recount543.py | replay.json | 12.11 |
| extrema.py | extrema.json | 34.23 |
| hard.py | hard.json | 46.04 |
| integrate.py | integrate.json | 40.96 |
| word_bound.py | word_bound.json | 115.33 |
| letter_bound.py | letter_bound.json | 10.21 |
| roots.py | roots.json | 25.23 |
| whole_words.py EN | whole_EN.json | 1,013.40 |
| whole_words.py FI | whole_FI.json | 3,468.92 |
| audit.py | audit.json | 1.67 |
| frontier.py | frontier.json | 1.29 |
| short_words.py FI | short_FI.json | 1,195.40 |
| short_words.py EN | short_EN.json | 421.86 |
| refine.py EN | refine_EN.json | 2.03 |
| refine.py FI | refine_FI.json | 153.86 |
| verify_words.py | verify_words.json | 211.03 |

The local recount was renamed from replay.py after imports in A and B resolved to W372’s module of the same name. Both stopped before scoring, then ran completely with the unique module name. In G, repeated sorting took 387.3 seconds on the first EN runo. I interrupted both of my G processes, replaced sorting by padded base-27 lookup tables and restarted both scans from the beginning with the same bound. The first EN maximum agreed to the printed five decimals. The new implementation rechecks the first two starts at every runo and length against direct unpadded terms. W517 imports the W372 table builder. Only the score and table functions are used. Source and scorer hashes are in screen.json. The two score denominators add 26 or 29 to the count of each observed three-letter history, including only histories with an actual next letter. All unseen histories give the uniform probability. No quad triggered the alphabet penalty.

## Results

### Fixed comparison

Each row uses 512 packets for each source language. Brackets give percentile intervals from the paired runo bootstrap, in percent. All 25 test runos occurred in both languages.

| Judge | Cut | Native intact | Foreign intact | Foreign letters | Foreign words |
|---|---:|---:|---:|---:|---:|
| English | −2.109820 | 479 (93.55% [86.59,98.17]) | 0 | 0 | 0 |
| Finnish | −2.270391 | 509 (99.41% [98.42,100]) | 0 | 0 | 0 |

All four paired tables have 512 neither, 0 both and 0 discordant either way. All four raw and Holm p-values are 1. All foreign rates and intact-minus-shuffled differences have degenerate [0,0] bootstrap intervals because resampling observed runos cannot introduce a call. Those intervals convey no rare-event precision. The ≥10 condition fails and both ratios in each direction are undefined. The reverse prediction in the original idea also cannot be inferred from these counts.

| Judge on rival | Median intact | Median letters | Median words | Highest intact in sample |
|---|---:|---:|---:|---:|
| English on Finnish | −3.27249 | −3.40916 | −3.27166 | −3.10862 |
| Finnish on English | −3.38687 | −3.44997 | −3.38023 | −3.25395 |

The score distributions separate somewhat from letter shuffles well below cutoff. Independent line parsing, character-to-word IDs, random-bit draws, removal from the shuffle pool, string counts and log numerator minus log denominator reproduced all 7,168 scores within 6.67×10⁻¹⁵, all starts, both cutoffs and all decisions. An independent multiplicity-weighted runo resample with inclusive quantiles agreed on all interval endpoints within 1.2×10⁻¹⁶. Both calibration call counts were 230/256. There was no candidate selection or Eye reading.

### A and C — Full intact population

| Judge | Rival windows | Maximum rival packet | Gap below cut | Minimum native test | Minimum native calibration | Native sensitivity bounds |
|---|---:|---:|---:|---:|---:|---:|
| EN | 1,844,048 | −2.504491 | 0.394671 | −2.728505 | −2.621255 | 94.307–94.435% |
| FI | 2,251,235 | −2.762689 | 0.492297 | −2.758634 | −2.756552 | 99.257–99.282% |

Both rival maxima occur in XXVI. With zero-based starts in body order, the maximizing Finnish packet uses 12585,12584,12586,12585,12505,12583,12585,12585,12578 and the English packet uses 11515,11513,11507,11514,11503,11501,11506,11505,11511. Heavy reuse is legal. No single body trades off against another, so the sum of the nine maxima in a runo is attainable. Taking the best runo covers the entire sampling support. Thus **the intact rival call probability is zero at both frozen thresholds**, even if someone picks the starts deliberately.

Fixed-point prefix sums use Decimal natural logs of integer counts rounded separately at scale 10¹⁴. Allowing two units per term covers elementary log rounding and the two integer conversions. Direct summation over all windows via the separate model agrees to within 5.2×10⁻¹³ total log units per extremal body. Replaying all per-runo winning packets via W517 agrees to 10⁻¹⁰ in mean score. C pads each total by 5,000 fixed-point units. Each histogram coefficient fits in as many bytes as the product of legal start counts. Multiplication then counts independent combinations exactly with no carry between bins. Sixty small examples at three resolutions passed exhaustive checks. Sensitivity varies by runo, especially English XXXI (44.68–45.36% approximately). Overall rates use equal runo weights, unlike the realized packet counts.

The Finnish calibration minimum already exceeds the English rival maximum under the FI judge. Under EN, a single native calibration draw has probability at most 8.77×10⁻¹⁸ of scoring no higher than the Finnish maximum. The corresponding 256-draw binomial tail for at least 26 is below 9×10⁻⁴⁰⁹. This is a bound for draws with replacement on these exact books only.

### B — Native shuffles and what the score measures

The original native word controls triggered 109/512 English (21.29%, runo interval 13.48–29.98%) and 492/512 Finnish (96.09%, 92.76–98.43%). Both native letter counts were zero. The fresh controls kept clipped fragments at the ends and rejected any original forward index adjacency, including joins to fixed fragments. Repeated word spellings can still recreate surface pairs. At most 26 proposals were needed. All foreign arms and both native letter arms again had zero calls. The two implementations agreed within 6.67×10⁻¹⁵.

| Native judge | Fresh intact /800 (range per 32) | Fresh words /800 (range per 32) | Terms internal to tokens | Mean internal | Crossing intact → shuffled |
|---|---:|---:|---:|---:|---:|
| EN | 760 (18–32) | 256 (0–28) | 37.81% | −1.4771 | −2.2882 → −2.5523 |
| FI | 797 (29–32) | 788 (24–32) | 55.03% | −1.7975 | −2.4186 → −2.5386 |

Every internal tetragram survives as a multiset member. Only crossing terms contribute to the change in total. Finnish retains more terms and loses less per crossing. These are aggregate mechanical contributions, with no causal attribution to language independently of edition, verse, smoothing and calibration. The judges can reject a coherent foreign passage yet accept heavy disruption within their own language.

### D — Arbitrary word order on the sampled packets

Each order induces a matching from tokens plus a dummy start to tokens plus a dummy end. For incoming edges score only the first up to three letters of the successor with the best available predecessor history. A short predecessor can use earlier tokens, including a partial history at the start. Allow reuse of earlier tokens and disconnected cycles. Both relaxations can only raise the maximum. The code checks every assignment against feasible dual prices with equal value. All 128 six-token exhaustive comparisons (720 permutations each) obeyed the bound. All 128 were loose, illustrating why a positive upper bound alone cannot certify a call. All 1,024 primary packets satisfied it on both independently scored realizations. Even the largest upper bounds, −2.78246 EN and −2.66136 FI, miss their thresholds. This includes arrangements fixing partial fragments in place.

### E and F — Uniform letter shuffles

For a body with multiplicities m, there are M = n! / ∏ m! distinct arrangements. With a,b,c symbols occurring at least once, twice and three times respectively, the number of possible initial triples is T = a(a−1)(a−2)+3b(a−1)+c. Conditional on each triple, W517's continuation probabilities sum to at most one over the permitted strings. This remains true when the FI model assigns some probability to excluded letters. For threshold t each accepted packet has probability product ≥ exp(1000t). Hence its uniform shuffle call rate is at most min(1, exp(−1000t) ∏ T/M), allowing 10⁻¹⁰ downward slack on t. Rolling factorials agreed with the independent log computation within 10⁻⁹. Short multiset and probability tests covered 45 windows.

| Judge | Sum of upper bounds across 512 draws | Full-law direct upper | Full-law fractional upper |
|---|---:|---:|---:|
| EN | <1.41×10⁻⁵¹ | 0.16020 | <5.18×10⁻¹² |
| FI | <4.53×10⁻⁵⁶ | 0.04001 | <3.15×10⁻¹⁵ |

The sum bounds even one call conditional on sampled starts. For the full law, rare low-diversity windows inflate the product of means. Moving the fractional power inside the expectation before factoring gives a much sharper upper bound. Integer square roots round up, the common denominator and exponential use upward allowances, and p=1 reproduced the initial bounds. These are upper limits, not estimates of positive rates.

### H — Could a different scalar cutoff have made the tenfold gap possible?

| Judge and sample | Minimum native word calls at ≥80% sensitivity | Largest intact foreign / larger foreign shuffle count, requiring ≥10 intact foreign |
|---|---:|---:|
| EN primary | 28/512 | 10/5 = 2 |
| FI primary | 262/512 | 510/509 ≈ 1.002 |
| EN fresh B | 73/800 | 10/6 ≈ 1.667 |
| FI fresh B | 460/800 | 553/540 ≈ 1.024 |

These are separate extrema over thresholds. The count minimum occurs at the 410th or 640th highest native score. For the ratio it suffices to check the highest feasible threshold for each intact foreign count, since lowering the threshold can only add shuffled calls. Direct counts at these order statistics and the complete sweep of 2,560 or 4,000 score events per sample and judge agree. **No scalar cutoff achieved tenfold on these samples**, even without a significance requirement. No threshold from this diagnostic is adopted.

### G, I and J — Extending word-order checks across all starts

G evaluates every legal start, including both clipped tokens. For each token, keep its internal terms and take the highest crossing score over possible preceding histories of one to three letters. Subtract the smallest of these contributions to allow exactly one token at the start. This dominates every actual order, but it can repeatedly exploit a single short predecessor. G checked every intact window and dominated D on the primary sample. It then tightened 100,000 windows per direction by assignment.

I accounts for the fact that exactly three letters per body go unscored. Charging each 3.25 and refunding 9.75 leaves the true score unchanged. Bounding each token by the best charged start or long-predecessor contribution, then adding the largest positive gains for the available number of short predecessors, is conservative even if the same predecessor is reused. J restores distinct predecessor indices with those charges. Each refinement replaces a current maximum with an equal or smaller upper bound, leaving all other windows covered. The matching can contain disconnected cycles, so its score need never be attainable. All comparisons retain fixed-point padding.

| Judge | G initial probability upper | G after assignment | I upper | J maximum score upper | Margin below cutoff |
|---|---:|---:|---:|---:|---:|
| EN | 6.285×10⁻⁵ | 9.938×10⁻⁹ | 0 | −2.1361149 | 0.026295 |
| FI | 0.97606 | 0.95255 | 1.240×10⁻²⁴ | −2.2719723 | 0.001581 |

The probabilities bound a random packet admitting **any** within-body word permutation under the foreign judge. I alone cleared all 25 runos under EN, with the highest bound on XLII. Under FI only XXIX and XXXI required refinement. After 171 and 9 assignments respectively their upper scores were −2.27197234 and −2.27961685. No cap was reached. Thus the foreign word-shuffle probability is also exactly zero here. A positive residual from G records the looseness of that relaxation.

I and J each passed 128 additional six-token exhaustive controls. A second implementation checked 450 separately drawn bodies (one per length and runo in each direction), the most permissive runos, and every one of the 180 assignments in J. It used the independent parser and floating model, recursively generated histories and highest-gain alternating paths instead of Hungarian potentials. The first replay allowed only histories of whole preceding tokens. The relaxation also permits a two-letter history ending in a one-letter token after the last letter of a longer token. This extra history can only raise a maximum. An intermediate replay allowed extending that artificial fragment again. Matching the exact relaxation by including it only as a terminal history resolved both discrepancies. The bounds themselves were unchanged. Maximum absolute error was below 3.5×10⁻¹³ total log units per checked body.

## Limits

These certificates require the specified training split, normalization, two editions, nine lengths, a shared runo per packet, and fixed score and cutoffs. The letter result is a probability bound for uniform permutations, with arbitrary adversarial letter arrangements unresolved. No extrapolation to closer languages, other editions, different lengths, prose, cipher-search maxima or human judgments follows. Native word permutations can leave grammatical fragments, repeated lines or even accidental clauses. No text is called readable. No Eye data were used and no fitted recovery was attempted.

## Next

* Test a closer pair of languages with the same folded alphabet, matched verse genre and disjoint training and calibration sources (about 60–90 minutes once texts are available).
* Test native word-order discrimination on held prose with matched token-length distributions to separate the within-word contribution from verse repetition (about 45 minutes).

WORK_SUMMARY id=W543 verdict=NOTHING readable=no gate=none eye_data=no minutes=76
