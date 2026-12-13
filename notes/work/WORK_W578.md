# W578 — Measure word order from the letter joins alone (Codex worker, GPT-6, 2026-12-12T23:17:20Z–2026-12-13T00:07:42Z UTC)

## Result

Scoring only printed joins rejected 511/512 English shuffles but just 102/512 Finnish shuffles. Both judges improved on full scoring, yet the bilingual prediction fails.
At 80% sensitivity, even the best Finnish join cutoff on these draws allowed 119 shuffles. Fresh packets rule out meeting both targets with any global Finnish W517 join cutoff at 99.9% confidence under this draw law.
Ranking permutations of the same words or subtracting a shuffled training model worked on uniform shuffles. Both admitted most Finnish packets shuffled in two-word blocks.
Every primary test packet had a severe word permutation that beat its original under W517. This is a synthetic limit on judging order, with no Eye or readability claim.

## Test as fixed before running

Synthetic only. Targeted searches of notes/IDEAS.md and data/research-map.json for I2249-8, word joins, shuffles, join-only, straddling and salad found the segmentation proposal and notes/SALAD_JUDGE_20261105.md. W543 follow-up B already decomposes a constrained permutation's loss. Here the join mean itself gets an intact calibration cutoff, with uniform whole-word shuffles and no search over segmentation.

Use scripts/work/W543/screen.py K parser on data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt, NFC uppercase alphabetic runs folded ÅÄÖÈÉ → AAOEE, English titles and epilogue omitted. Train W517 running.term via tables_for on joined letters separately within runos 1–16, native add-one conditional tetragrams (26 EN, 29 FI). Python Random seeded by big-endian SHA256 of W578|arm|case, zero based, arms cal-EN, cal-FI (256 each, runos 17–25), test-EN, test-FI (512 each, 26–50). Pick one uniform runo per packet then nine independent uniform legal letter starts inclusive at lengths 98,102,117,101,136,123,118,119,113. Overlap allowed. In body order shuffle whole token indices uniformly with the same RNG. Leave only genuinely clipped fragments fixed. Separately reverse whole token order, also keeping those fragments fixed. No rejection.

For each packet use the mean of all 1,000 within-body log terms and separately the mean over terms spanning at least one token boundary (count each once, follow tokens through permutation). Call native at or above the language and score's intact calibration p10, midpoint of ranks 26 and 27. Require join-only intact ≥410/512 and shuffle rejection ≥461/512 per language, plus fewer shuffle calls than full in each language with one-sided exact paired McNemar upper tails for full-only among discordances (empty gives 1), Holm .05 over two. Reversal and calibration disruptions descriptive only. TOOL if all pass, NOTHING for verified miss, UNCLEAR for audit failure. No credit for readability, gate or Eye inference.

Resample 25 test runos with replacement 10,000 times (boot arm, replicate as case), pool by multiplicity using shared draws across languages and scores. Report linear percentile 95% intervals conditional on calibration for calls and paired differences. Independently parse, regenerate draws, subtract summed within-token terms from full totals, check scores within 1e-10, identical calls and paired counts.

### Follow-up A — Is the cutoff the problem?

After primary and independent replay, exhaust the distinct intact thresholds on the same held sample for both scores against each disruption. Maximize rejection subject to ≥410 intact calls, and maximize intact calls with ≤51 false calls. Verify by order statistics including ties. Report paired strict intact wins and the fraction of all intact × disrupted comparisons won (half ties), also within runo. No new selected cutoff, p-value or change to primary verdict. This distinguishes poor calibration from overlap on these draws.

### Follow-up B — Remove each packet's word-bag baseline

A shows strong paired ordering despite weak Finnish separation. Freeze one conditional version before computing it. For each primary body take the exact uniform permutation expectation of the sum of crossing log terms, with fragments fixed. Enumerate ordered contiguous token spans contributing at least one such term and weight by their probability, without enumerating whole orders. Subtract the summed expectation from the packet crossing sum, divide by the unchanged number of crossing terms. This uses only the candidate's tokens and fragment flags. Recalibrate intact p10 and check the same held rates and reversal control, with cluster intervals (boot-B). Require the same 410/461 targets for a descriptive success per language, no new inferential tests. Verify small exhaustive permutations, and independently check the expected score by a different enumeration on held bodies. This and later diagnostics cannot rescue the original prediction.

### Follow-up C — Does the Finnish cutoff obstruction persist on fresh packets?

A places the intact 20th and shuffled 90th percentiles on either side of −2.476. Fix that single split now. Draw 16,384 new Finnish test packets (arm proof-FI, same draw law), paired intact, uniform shuffle and reversal. Simultaneously bound the intact call rate above and both disruptive call rates below using one-sided Hoeffding margins sqrt(log(3/0.001)/(2·16384)), allowing dependence within packets. If the intact upper bound is below .80 and a disruptive lower bound exceeds .10, every tighter cutoff fails sensitivity and every looser one fails rejection under this sampling law at ≥99.9% simultaneous confidence. Otherwise unresolved for that disruption. Independent ID-based subtraction replay for all calls. Conditional on the fixed book, independent pseudorandom draws, no generalization across books.

### Follow-up D — Calibrate against the same bag of words by rank

B brought Finnish close but still missed. Freeze a different, distribution-free conditional test. Fresh 32 packets per held runo per language, replicate 32(r−26)+i, arm rank-LANG with runo fixed and starts as before. From that RNG generate one uniform word shuffle and then a permutation of consecutive nonoverlapping pairs of whole words in each body (final singleton if odd), then 199 independent uniform word permutations per packet. Clipped ends always fixed. Compare intact, uniform shuffle, reversal and pair shuffle against the same 199 reference scores. Use W517 native join sums in integer units (round each log term to nearest 10⁻⁹), call when 1 + number of reference scores ≥ candidate is ≤10 out of 200. This is one predetermined .05 upper-tail rule, with conservative ties. Uniform shuffle is exchangeable with the references conditional on the tokens. Reversal and pair shuffle have no such guarantee.

Require ≥640 of 800 intact and ≤80 of 800 uniform false calls per language for descriptive qualification of this alternative, also report both stress rates and runo intervals (boot-D). Independently re-create draws and replay scores via full sums minus token interiors. No adaptation to these results. This is a separate synthetic diagnostic using known boundaries, never a gate.

### Follow-up E — How much order survives a block-matched comparison?

D’s two-word control fooled the uniform rank test. Fix three block sizes (2, 3, 4 words) and one uniform baseline on another balanced 32 packets per runo and language. Starts as D, arm scale-LANG. In each body form nonoverlapping blocks from the first whole word, allowing a shorter last block, and permute all blocks. For width 1 through 4 in order draw 200 independent block permutations from the same advancing RNG. Treat draw 1 as disrupted and the next 199 as references. Compare intact and disrupted against the width-matched references using D's fixed score and .05 rule. Also compare every disruption to width-1 references. Block membership, even of the shorter block, is supplied to the matched judge. Report displacement by token spelling and the fraction of original directed adjacent index pairs broken among movable words. Require ≥640 intact and ≤80 matched false calls per width and language, descriptively. Report all four with runo intervals (boot-E), no winner selection. Independently reconstruct and replay the integer scores and ranks.

### Follow-up F — Can a severe disruption outrank its own original?

D's pair control leaves many real joins. Test the opposing extreme on all 512 primary test bags per language. Construct a witness only if in **each** body ≥80% of movable token slots change spelling and no ordered adjacent pair of movable spellings occurs in the original movable sequence. Keep clipped edges fixed. Use arm witness-LANG with primary test index, body order. Per body try up to 512 independent whole-word permutations, retaining the best legal integer join score (first tie). From that seed run up to four steepest strictly improving legal transpositions (index order, first tie). Missing seeds are UNKNOWN, never evidence of impossibility. Store permutation witnesses and verify constraints independently, with direct logs and integer scores. No p-values or claims about typical shuffles.

Count a dominance witness when the new packet strictly beats the intact in both integer and unrounded crossing sums. If ≥154 of 512, any monotone call rule using that sum at fixed bag and common reference randomness, retaining ≥410 intact, must admit at least 52 such severe disruptions by pigeonhole. This includes full, join-only, bag-centered and fixed-reference rank variants. The optimization is synthetic only. No human language classification.

### Follow-up G — Train on joins as well as scoring them

The fixed model pools internal and crossing terms during training. Check this confound with one fresh 256/512 split per language, arms traincal-LANG and traintest-LANG (same runo and start rules as primary). Three score columns, all using crossing terms only. (1) Replicate W517 pooled training. (2) Train W517 add-one conditionals only on true crossing tetragrams. (3) Subtract from (2) the log conditional trained only on shuffled crossing tetragrams. For the latter average counts from 32 independent uniform whole-word shuffles per training runo, then apply identical smoothing. Use arm trainnull-LANG, case 32(r−1)+i. No moving words across runos. No break symbols, order extension, new texts or folding change. The difference is a score, with no assumption that overlapping windows are independent likelihood factors.

For each column and language use its own intact calibration p10. Require ≥410/512 intact and ≤51/512 uniform calls as before, with reversal, pair shuffle (D order), runo intervals (boot-G) and independent recounts. All six cells descriptive, no selected winner, p-values or change to the primary. This tests whether learning a local contrast can replace per-packet permutation at the original threshold rule.

### Follow-up H — Resolve F's missing seeds

For any packet where F failed to find a legal seed in one or more bodies (11 English packets at the time of this decision), keep F unchanged and repeat just that packet with identical random draws. For a failed body use depth-first feasibility search memoized by remaining spelling multiplicities, last spelling and number of unchanged slots. Try more frequent words first, breaking ties lexically. Cap at 500,000 states per failed body, then UNKNOWN. Exhaustion without a solution excludes only the specified disruption of that body. Apply F's same four-step transposition improvement to the first solution and verify by F's independent checker. Report separately. No fresh validation or regrading.

### Follow-up I — Replicate the training contrast at G's unchanged cuts

G's third column cleared the uniform targets. Freeze exactly its training draws, smoothing and both G cuts. For each held runo per language draw 512 fresh packets, arm contrast-LANG and case 512(r−26)+i, fixed runo then starts, uniform, reversal and pair shuffle as in G. Across the two languages and four rates use simultaneous two-sided Hoeffding intervals with margin sqrt(log(16/.001)/(2·12800)). Require lower intact ≥.80 and upper uniform ≤.10 for both languages. Stress rates and per-runo extremes descriptive. This covers independent starts and permutations conditional on these books and the fitted training tables and thresholds. It does not cover new training sets or recalibration.

Separately test transfer of all F and H disruptions against this fixed contrast, count paired calls on their originals and disruptions and compare scores. No p-values for selected witnesses. Independently rebuild training tables, draws and calls. Do not select any other cutoff.

### Follow-up J — Hold every printed break fixed

An unrestricted word permutation usually moves the very positions used to score joins. On 32 new packets per held runo and language (mask-LANG, fixed runo and case index as D), shuffle whole words independently **within length** per body, increasing length then original index. This preserves the complete boundary mask. As a movement-matched control conjugate each resulting permutation by a uniform permutation of its moved indices (increasing index before shuffle). This moves exactly the same slots with the same cycle lengths but can put another length there. Draw all length permutations before all conjugators. Count changed spellings, moved indices and broken directed original index pairs separately. Then draw 199 more within-length packet permutations.

Report intact, length-preserving and conjugate native calls at the fixed primary join cut, fixed G contrast cut and D integer rank rule against the length-preserving references. The exchangeability guarantee applies only to within-length shuffles. Use the same descriptive ≥640 intact and ≤80 within-length calls out of 800, with runo intervals (boot-J) and independent replay. All three are reported without score selection. No inference of boundaries.

### Follow-up K — Is the contrast robust to drawing a new calibration set?

I conditions on G's realized cutoff. For the same fixed contrast model bound the probability that a new 256-draw lower-decile calibration gives ≥80% population sensitivity and ≥90% population uniform rejection simultaneously. Draw 32,768 independent calibration packets (stabilitycal-LANG, uniform runo 17–25), and 32,768 fresh paired intact and uniform packets (stabilitytest-LANG, uniform runo 26–50) per language. Use the same starts and clipping. For all six CDFs use simultaneous two-sided Dvoretzky–Kiefer–Wolfowitz bands of radius e = sqrt(log(12/.001)/(2·32768)), conditional on training. Use the empirical quantiles at .9+e for shuffle and .2−e for intact for an inner interval (lo,hi] of successful cuts. Use .9−e and .2+e for an outer interval, with ranks rounded up and ties handled by strict lower and inclusive upper cut endpoints. A cutoff in the inner interval suffices. Outside the outer interval it cannot pass.

Bound calibration probabilities with binomial counts at those endpoints using the calibration band. For sufficiency require order statistic 26 > lo and 27 ≤ hi, subtracting both failure probabilities. For necessity require 27 > lo and 26 ≤ hi, taking the smaller upper bound. Call the procedure robust if both lower bounds exceed .95, unstable if an upper bound is below .95, otherwise unresolved. Validate independently by score reconstruction, direct empirical tail counts, binomial recurrence and discrete tie examples. Only a fixed-book resampling statement. No other menus or change to W578 grading.

### Follow-up L — Are familiar word pairs necessary?

The fixed-mask test still allows pairs already seen in the training runos. Isolate two joins and remove that route. Exhaust unordered pairs of disjoint consecutive-word occurrences (A,B) and (C,D) within each test runo, |A|=|C|≥3 and |B|=|D|≥3, A≠C and B≠D. Contrast the sum of the three crossing log terms on each true join with the sum for (A,D) and (C,B), for W517 and G contrast. Use per-term rounding to 10⁻⁹ before summing for ties. Report all eligible switches, and separately require that none of the four directed word pairs occurred in training runos 1–16. No crossing term can touch a third word. Exact enumeration with equal weight per occurrence pair, plus equal weight per runo and common length strata across the two languages. A descriptive ordering preference requires half-tie win fraction >.5 and positive mean gain in both pooled and equal-runo views. Verify via an independent parser, second enumeration and model recount. Overlapping comparisons are dependent. No p-values or packet qualification from this diagnostic.

### Follow-up K2 — Tighten the unresolved Finnish calibration bound

K's simultaneous CDF bands straddle .95 for Finnish. Use the same criterion and high endpoint from K's inner interval. Replace only the low endpoint by order statistic ceil(.903·131072) among fresh Finnish uniform shuffle scores (arm tolerance-FI, independent uniform test runo, starts, then shuffle). For a true 90th percentile the chance of undershooting it is bounded by the Binomial(131072,.9) upper tail at this rank. Require that tail <.001. Together with K, use ≥99.8% joint confidence by union bound.

For each Finnish calibration runo compute crossing-log contrast minus this new endpoint per term, sum over every legal window and bound the probability that a random nine-body sum is ≤0 by carry-free integer histogram convolution as in W543. Round each body down on a .01 total-log grid, bracket with nine grid units and 10⁻⁷ total-log numerical slack. Validate all prefix increments via independently rebuilt counts, all masses and moments, modular evaluations, small exhaustive examples and fresh shuffle replay. Average runos equally. Plug the upper calibration probability into K's lower bound, retaining the high-end failure allowance from K. Require lower bound ≥.95 (strictly above .95 for K's robust label), otherwise keep unresolved. No further split search.

## What was run

From the repository root use system Python 3.9.6 with `python3 -B scripts/work/W578/NAME.py`. All receipts are in results/work/W578/. Timings are elapsed seconds measured inside the scripts, some overlapping. The primary receipt pins the two public books, dependencies and implementation. EN.json and FI.json rows contain runo, starts, crossing count, then full and crossing means for intact, shuffle and reversal. The independent script was renamed replay578.py after a W060 module name collision on importing the follow-up C driver, before its draws. The system interpreter was python3, with no NumPy installed. All computations used the standard library.

| Stage | Script names in execution order | Seconds respectively |
|---|---|---:|
| Fixed | joins, replay578 | 16.11, 10.01 |
| A | frontier | 1.22 |
| B | center, audit_center | 127.13, 57.24 |
| C | proof (includes replay) | 267.86 |
| D | rank578, audit_rank | 185.30, 322.85 |
| E | scale578, audit_scale | 355.78, 1032.23 |
| F | witness, audit_witness | 470.85, 6.72 |
| H | complete578, audit_witness with `--extra` | 7.26, 1.83 |
| G | train578, audit_train | 38.55, 23.27 |
| I | contrast578, audit_contrast | 103.22, 120.24 |
| J | mask578, audit_mask | 210.63, 362.21 |
| K | stability, audit_stability | 197.35, 322.46 |
| L | switch578, audit_switch | 35.90, 44.81 |
| K2 | tolerance, audit_tolerance | 174.07, 446.55 |
| Interval replay | audit_intervals | 11.00 |

The fixed receipt is primary.json, with paired entries named full_only and join_only. In primary.json the interval order is intact full/joins, shuffle full/joins, reverse full/joins, then full minus joins for each arm. The other bootstrap arrays use the corresponding table’s order, with judges outermost. Independent resampling by runo multiplicities reproduced all 98 intervals to within 3.34×10⁻¹⁶. Replays use scripts/work/W543/recount543.py for independent source parsing. K2 also uses W543/integrate.py. No bulk files were needed.

## Results

### Fixed comparison

Counts are native calls, so a call on a disruption is an error. Parentheses are runo-cluster 95% intervals in percent. All four cuts admitted 230/256 intact calibration packets. The calibration shuffle and reversal call counts were EN full 23/9, EN joins 1/0, FI full 208/203 and FI joins 171/169.

| Language and score | Cut | Intact /512 | Shuffle /512 | Reverse /512 |
|---|---:|---:|---:|---:|
| EN full | −2.097598 | 470 (85.3–96.4) | 140 (18.7–36.3) | 65 (7.6–18.2) |
| EN joins | −2.380011 | 451 (81.1–93.8) | 1 (0–0.6) | 0 (0–0) |
| FI full | −2.252148 | 504 (96.8–99.6) | 494 (93.1–98.9) | 498 (95.2–98.8) |
| FI joins | −2.579649 | 500 (95.5–99.4) | 410 (75.6–84.6) | 403 (72.1–85.0) |

EN shuffle full-only / join-only / both / neither = 139 / 0 / 1 / 372. FI = 87 / 3 / 407 / 15. Exact one-sided p = 1.435×10⁻⁴² and 9.821×10⁻²³, Holm-adjusted 2.870×10⁻⁴² and 9.821×10⁻²³. Absolute reductions in false calls were 27.1 percentage points (18.6–36.1) and 16.4 (12.5–20.0). Both improvements pass. Join-only intact sensitivity and rejection were 88.09% and 99.80% in EN, 97.66% and 19.92% in FI. Only EN meets both rate targets. The bootstrap cannot reveal unseen errors in an all-zero cell. McNemar uses independent packet draws conditional on these books and calibration, not independent samples of new literature.

The EN packets averaged 621.41 crossing terms (576–674) and FI 449.82 (386–513). Each token of length L contributes max(0,L−3) internal terms irrespective of placement. Both their sum and the number of crossing terms are permutation-invariant, so the two scores must give identical rankings **within a bag**. They need not rank different bags alike. The independent parser, random-bit draw replay, subtraction and Pascal recurrence in replay578.py verified all 9,216 scores within 7.55×10⁻¹⁵, all calls, discordances and exact tails.

### A — Finite threshold frontier

For each row, each disruption uses a separate optimistic cutoff. Each scan examined 512 distinct intact scores plus reject-all. Values separated by a slash are shuffle / reversal.

| Score | Minimum false at 410 intact | Maximum intact at ≤51 false | Paired wins /512 | All-pairs AUC | Same-runo AUC |
|---|---:|---:|---:|---:|---:|
| EN full | 43 / 13 | 423 / 465 | 512 / 512 | .934 / .964 | .976 / .991 |
| EN joins | 0 / 0 | 505 / 510 | 512 / 512 | .994 / .999 | .998 / 1.000 (rounded) |
| FI full | 303 / 293 | 160 / 156 | 502 / 503 | .682 / .682 | .737 / .740 |
| FI joins | 119 / 122 | 349 / 351 | 502 / 503 | .869 / .868 | .892 / .898 |

No paired ties. Within-runo AUC pools all same-runo packet comparisons, including the actual pairs. Calibration alone cannot account for the Finnish miss on this sample.

### B — Exact bag centering

Consider a crossing term touching k consecutive tokens, including both endpoints. At most two whole words can intervene. Among m permutable words, any specified ordered block of k occurs with probability (m−k+1)!/m!, by contracting the block. When one endpoint is a clipped fragment the other k−1 words must occupy specific positions, giving the same probability. Both fragments cannot be touched together in these bodies. Sum over indexed words even when spellings coincide. The combinatorial weights are exact and log arithmetic uses floating point. The expected number of terms matched the actual count on every body. The second implementation exposes random predecessors until three letters or a start sentinel are reached. It agreed within 5.69×10⁻¹⁴ total log units in all 13,824 bodies. Exhausting 24 small cases also agreed within 7.11×10⁻¹⁵.

| Language | Cut | Intact /512 | Shuffle /512 | Reverse /512 |
|---|---:|---:|---:|---:|
| EN | .185740 | 494 (92.4–99.0%) | 0 (0–0%) | 0 (0–0%) |
| FI | .028920 | 489 (93.6–97.3%) | 68 (10.8–15.9%) | 69 (9.0–18.2%) |

Adjusting for token composition removes most of the Finnish false calls, still 17 above the maximum permitted on the uniform shuffle.

### C — Fresh Finnish obstruction

At −2.476 there were 12,254 intact calls, 2,867 shuffled and 2,836 reversed out of 16,384 each. The simultaneous one-sided margin is 0.015632 rounded up. At that cut or higher, intact sensitivity is at most 76.36%. At that cut or lower, shuffle and reversal false rates are at least 15.93% and 15.74% respectively (bounds rounded outward). Hence **no global Finnish join-mean cutoff** reaches both population targets at 99.9% simultaneous confidence under the specified fixed-book sampling model. This uses a union bound over three tails at one fresh split. Replaying all 49,152 scores by subtraction gave maximum error 8.89×10⁻¹⁵ or less and identical decisions.

### D — Conditional rank

Because the uniform target and references are exchangeable under disruption, the target has probability at most 10/200 of being called, even with repeated words. Reference sets for intact, uniform, reversal and pair permutations are shared only within packet. This controls the uniform false rate by design. Intact sensitivity and the stress controls remain empirical.

| Language | Intact /800 | Uniform /800 | Reverse /800 | Pair shuffle /800 |
|---|---:|---:|---:|---:|
| EN | 800 (100–100%) | 38 (3.5–6.1%) | 1 (0–0.4%) | 793 (98.4–99.8%) |
| FI | 746 (90.2–95.9%) | 34 (3.0–5.5%) | 41 (3.4–7.3%) | 482 (52.9–67.4%) |

Both languages clear the descriptive uniform targets. Merely keeping consecutive pairs together defeats this rule on most packets. These controls supply a reason to specify the disruption law whenever using this test.

Independent replay regenerated every D packet, rebuilt add-one counts and checked 324,800 integer scores by packet digest after full-minus-internal subtraction. The calls agreed exactly.

### E — Block size matters

All counts out of 800. The matched columns use the true blocks, the last column always uses individual whole words as the permutation unit. Percentages in the movement columns exclude clipped fragments. Full cluster intervals for every column are in scale.json, in table order.

| Language | Width | Slots changed | Edges broken | Intact matched (95% interval) | False matched | False using singles |
|---|---:|---:|---:|---:|---:|---:|
| EN | 1 | 93.9% | 95.9% | 800 (100–100%) | 38 | 38 |
| EN | 2 | 91.8% | 45.0% | 800 (100–100%) | 40 | 797 |
| EN | 3 | 89.1% | 28.2% | 793 (98.5–99.6%) | 40 | 800 |
| EN | 4 | 87.0% | 19.8% | 785 (96.9–99.1%) | 39 | 800 |
| FI | 1 | 93.4% | 93.9% | 739 (89.0–95.5%) | 46 | 46 |
| FI | 2 | 90.0% | 42.6% | 621 (71.6–83.5%) | 48 | 484 |
| FI | 3 | 85.8% | 25.9% | 497 (55.5–68.9%) | 41 | 603 |
| FI | 4 | 81.9% | 17.4% | 410 (45.4–57.3%) | 45 | 653 |

An independent full-minus-internal scan verified score digests covering 1,281,600 trials, including each original once. All movement counts and ranks agreed.

Keeping four-word blocks intact changes over 80% of slots but breaks under 20% of original directed index pairs. With block membership supplied, EN clears the targets at all four widths. FI clears only singles. The FI pair point estimate misses by 19 calls and its interval spans 80%.

### F and H — Constructive limit under selection

F found legal higher-scoring disruptions on 501/512 EN and 512/512 FI. The other 11 EN packets each had one body without a seed after 512 proposals. H found a legal seed in every such body after 21–34 states and verified all 11 additional packet wins. No cap remains unresolved. Every witness changes ≥80% of movable spellings in **every body** and retains zero original directed spelling pairs among consecutive movable words. Across the two searches 106,041/112,968 EN and 71,371/76,148 FI movable slots changed. Independent verification checks each token permutation, both constraints, and score gains by full rescoring, with identical integer gains and mean errors below 2.73×10⁻¹⁵.

| Join mean gain | Minimum | Median | Maximum |
|---|---:|---:|---:|
| EN | .002029 | .160976 | .296609 |
| FI | .099191 | .250107 | .385371 |

For every one of these bags the chosen disruption scores above its own original. Thus any monotone W517 threshold at fixed bag, including a common-reference rank rule, accepting 410 originals **must accept at least 410 of these disruptions**. The optimization need not be optimal to prove this. These are selected counterexamples, not samples from the uniform null.

### G — Training contrast

Native calls out of 512, with runo intervals for all four columns in train.json. Independent recount via full training counts minus within-token counts, separately for both original and permuted runos, matched all calls and 13,824 scores to within 9.33×10⁻¹⁵.

| Language | Training | Cut | Intact | Uniform | Reverse | Pairs |
|---|---|---:|---:|---:|---:|---:|
| EN | Pooled | −2.399202 | 485 | 6 | 0 | 219 |
| EN | Crossings | −2.316385 | 483 | 3 | 0 | 194 |
| EN | Contrast | .043741 | 497 | 0 | 0 | 4 |
| FI | Pooled | −2.585151 | 506 | 415 | 408 | 486 |
| FI | Crossings | −2.536311 | 507 | 406 | 419 | 489 |
| FI | Contrast | −.049291 | 509 | 25 | 50 | 405 |

Only the difference of the two log scores clears both languages here. Simply restricting training to the scored positions leaves the Finnish problem largely intact.

### I — Fresh contrast replication

Counts out of 12,800 each. Parentheses are simultaneous 99.9% bounds in percent for the eight fixed-book rates, rounded outwards. All 102,400 calls replayed exactly. In particular the Finnish reversal interval straddles the 10% limit.

| Language | Intact | Uniform | Reverse | Pairs |
|---|---:|---:|---:|---:|
| EN | 12,294 (94.1–98.0) | 0 (0–2.0) | 0 (0–2.0) | 98 (0–2.8) |
| FI | 12,512 (95.8–99.7) | 687 (3.4–7.4) | 1,087 (6.5–10.5) | 9,581 (72.9–76.8) |

Both fixed cuts pass the fresh uniform targets. Across individual runos EN intact ranged from 412 to 512 of 512, FI from 437 to 512. FI uniform false calls ranged from 5 in XXVII to 81 in XLV. The average does not guarantee every runo passes.

On the F/H bags the contrast accepted 496 EN and 500 FI originals and **500 EN and 512 FI disruptions**. The disruptions even beat their originals under the contrast on 243 EN and 400 FI bags. All transfer scores replayed within 8.75×10⁻¹⁶. The shuffled training model improves uniform discrimination but does not protect against selection on the original W517 score.

### J — Same letter positions for every break

Counts out of 800. The last column changes word lengths while matching exactly which indices moved and the lengths of permutation cycles. Intervals are runo-cluster 95% percentiles. Additional intervals are in mask.json.

| Language | Judge | Intact | Same breaks, false calls | Conjugate, false calls |
|---|---|---:|---:|---:|
| EN | Primary joins | 714 | 84 (5.8–15.8%) | 16 |
| EN | G contrast | 768 | 0 (0–0%) | 0 |
| EN | Matched rank | 800 | 41 (3.6–6.8%) | 4 |
| FI | Primary joins | 780 | 706 (83.6–92.4%) | 704 |
| FI | G contrast | 781 | 289 (30.0–42.5%) | 251 |
| FI | Matched rank | 682 | 38 (3.3–6.4%) | 48 |

The within-length permutation moved 119,810/176,616 EN and 64,912/119,117 FI indices. It changed 103,373 and 62,181 spellings versus 116,069 and 64,242 under conjugation. Original index adjacencies broken were 147,491/169,416 and 85,144/111,917 versus 148,283 and 85,411. Conjugation can exchange repeated spellings differently, so the two controls do not isolate length alone. Only matched ranks reach the point targets in both languages here, with FI intact interval 78.5–91.0% spanning the sensitivity target.

Independent replay verified the cycle lengths and moved indices, 323,200 integer scores by digest, both floating scores within 4×10⁻¹⁵ and every call count.

### K — Calibration uncertainty

The six simultaneous CDF bands have radius .011972 rounded up. For a score X the call rate at t is 1−F(t−), so the lower cutoff endpoint is open and the upper closed. For each inner interval, failure is bounded by the probability of at least 26 calibration scores at or below its low endpoint plus that of at most 26 at or below its high endpoint. The outer bounds use the two necessary conditions separately. The independent pass regenerated 196,608 scores, checked empirical tail counts, recalculated binomial probabilities by recurrence and passed 252 discrete tie checks.

| Language | Sufficient interval, approximate | Necessary interval, approximate | Probability a fresh calibration passes |
|---|---|---|---:|
| EN | (−.122700, .072499] | (−.126267, .075364] | >.99999999999 to 1 |
| FI | (−.056246, −.007340] | (−.059671, −.003815] | .77964 to .99986 |

These probability bounds have joint confidence ≥99.9% given the training tables. K alone leaves FI unresolved.

### L — Two joins without a training word pair

Each entry gives W517 / G contrast. Wins include half of ties. Gain is the true minus switched sum divided by six log terms. The final column weights each of 82 shared ordered length combinations equally.

| Language and subset | Switches | Pooled wins | Pooled gain | Equal-runo wins | Equal-runo gain | Equal-length wins |
|---|---:|---:|---:|---:|---:|---:|
| EN all | 870,857 | .671/.694 | .187/.193 | .675/.697 | .191/.196 | .603/.619 |
| EN unseen | 238,705 | .542/.560 | .040/.050 | .544/.562 | .042/.050 | .525/.539 |
| FI all | 342,906 | .590/.611 | .088/.105 | .587/.614 | .089/.110 | .584/.596 |
| FI unseen | 247,976 | .537/.549 | .029/.033 | .535/.549 | .028/.034 | .537/.543 |

Both scores prefer true joins descriptively even without training word pairs. The advantage shrinks markedly, especially for EN. Individual words and smaller letter patterns may still be familiar. An independent incremental scan reproduced all integer counts and sums by runo and by length. These switches share words and cannot be treated as independent trials.

### K2 — Calibration under a new draw

The fresh shuffle score at rank 118,359/131,072 was −.057593793. The probability of placing this order statistic below the population 90th percentile is at most .000146 by bounding the binomial tail with a geometric series. The high endpoint stays −.007339928 from K.

To compare a packet mean to the low endpoint, subtract the endpoint from every crossing term. The sign of the sum gives the comparison even as the denominator varies. Prefix sums in units of 10⁻¹² give the nine window histograms for each runo. Integer polynomial multiplication counts all independent start tuples, with a base larger than the total number so no coefficient carries. A sum of rounded-down bins ≤−10 guarantees a negative sum. A nonpositive sum requires a rounded sum ≤0. Both statements allow the rounding of nine bodies plus numerical slack. Each product passed mass, first-moment and two modular checks. The exact counts for both bounds are in tolerance.json.

The resulting probability of a Finnish calibration packet at or below the low endpoint is between .0688806 and .0697737. The high-end failure allowance is below 3.68×10⁻²⁸. Therefore, with at least 99.8% joint confidence, **at least 96.41%** of new Finnish calibration draws and over 99.99% of English draws produce contrast cutoffs clearing both uniform-rate targets on these fixed books. K2 tightens only G's separate contrast result. The primary Finnish cutoff obstruction still holds.

Independent full-minus-internal replay reproduced the new order statistic within 5.76×10⁻¹⁶. Direct summation gave binomial tail .000136345, below the geometric bound. Recounting all prefix increments gave at most 5.00×10⁻¹³ error per term. Rolling windows and separate integer products reproduced both bracket counts and the total for all nine runos. The recomputed lower probability differed by less than 5×10⁻¹⁰.

## Limits

The fixed bilingual test failed despite both paired improvements. The conditional rank and training contrast results are separate synthetic findings. They assume printed boundaries, the exact normalization, these two editions and stated sampling laws. The same runos can contribute overlapping windows to independent packet draws. The cluster intervals describe variation among those runos, not among new books. Confidence statements for C, I and K/K2 each cover the specified family within that experiment. They are not a simultaneous guarantee across all diagnostics.

A native call measures the specified score threshold only. No output was selected for a reading claim. There was no boundary inference, Eye data access, fitted key recovery or gate run. All capped F cases are preserved and resolved separately in H. The fixed comparison, arbitrary-cutoff obstruction, matched disruptions, severe counterexamples and recalibration checks settle the stated question within K. Further repetitions on these same books cannot establish transfer to new authors, genres or hidden boundaries.

## Next

Test the frozen contrast and conditional ranks on independent English and Finnish prose with printed breaks, using both uniform and two-word-block controls and no retuning (about 60–90 minutes once texts are available).

WORK_SUMMARY id=W578 verdict=NOTHING readable=no gate=none eye_data=no minutes=50
