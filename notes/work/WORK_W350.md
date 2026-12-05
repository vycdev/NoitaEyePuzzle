# W350 — Test pooling of independently assigned equal-shift columns (Codex worker, GPT-6.2 Sol, 2026-12-05 02:28:16–03:24:07 UTC)

## Result

Pooling supplied equal-shift phases improved unseen-glyph predictions by 0.231 nats per glyph in English and 0.264 in Finnish, across 16 fresh packets per edition.
Random pairings and ordinary Euler controls lost predictive accuracy on average. The gain survived exactly equal phase exposure and every six-panel training split.
With the pairing hidden, a training-only selector met the partial-recovery benchmark and recovered every pair in 4 of 16 English and 12 of 16 Finnish plants.
Reordering glyphs within phases left all scores identical. Flattening the glyph source with frequency-matched homophones removed the gain.
The result qualifies a synthetic predictor. The Eye Messages’ phase partition and plaintext remain unknown.

## Test as fixed before running

Fixed 2026-12-05T02:30:08Z. I2257-11 proposes comparing declared equal-shift pairs with shuffled pairs. F2257-19 supports pooling only under a shared substitution setting and comparable distributions. The targeted checks in `notes/IDEAS.md` and `data/research-map.json` found no completed instance of this held-out test. I2158-2 proposes a divisor/multiple adjacency comparison, and W276 detects 17- versus 34-phase charts with histogram contrasts. Here the equal-shift partition is given independently and the outcome is predictive log probability on separate panels. [Gather 2257](../gather/GATHER_2257.md) · [Check 2257](../check/CHECK_2257.md) · [W276](WORK_W276.md)

- Use only the local English and Finnish Gutenberg Kalevala editions, 5186 and 7000. Parse the 50 consecutive verse runes in each, dropping English rune title lines and the epilogue and ending the Finnish text at the Gutenberg end marker. Use the W276 convention in both editions. Lowercase, retain English a–z or Finnish a–z, ä, ö in that order, remove other characters and collapse consecutive identical letters after filtering. Use the final third (start at floor of two thirds of normalized rune length) of each rune. Keep accepted intervals disjoint throughout each language cohort. Use the W276 nine lengths 98, 102, 117, 101, 136, 123, 118, 119 and 113 in E1,W1,E2,W2,E3,W3,E4,W4,E5 order, with external leading 66 occupying the first cell of each. The 34-phase clock starts at phase 0 on the next cell and resets per panel. Trim the first 24 framed cells in every panel from both fitting and scoring. Source windows have no copied openings.
- Use 16 indexed packets per edition and W276's string-seeded `random.Random` convention under `W350|primary|<language>|<index>|<attempt>|<purpose>`, attempts 1–256. In each proposal shuffle the 34 phases uniformly and form consecutive pairs. Assign 17 distinct shifts by a uniform ordered draw without replacement from 0–82 and independently shuffle 0–82 once to name the glyphs. Sample nine distinct runes uniformly and assign them in panel order. As in W276, for a given rune and layout draw a uniform start conditional on that window being no-double. Enumerate the legal starts in each selected rune exactly, also enforcing disjointness and the leading-66 boundary. Draw one uniformly per body, or reject the layout if a body has no legal start. The finite packet budget counts chart/rune proposals. After the nine starts are drawn, require the encrypted cells themselves to contain all 83 glyphs. Keep the first qualifying packet per index with no replacement for a cap. A cap makes the cohort ineligible. Chart and rune distributions in the accepted cohort are conditional on these checks.
- Encrypt by rotating an ordered 83-glyph deck left by the shift for that phase and reading at the source rank. The leading 66 is external to this action. Create one control ciphertext per plant by drawing independently from the repository's uniform endpoint-fixed directed Euler law on each suffix beginning at framed cell 24, preserving cells 1–24, every full-panel directed bigram and both endpoints. Keep identity body draws and require at least one changed cell per packet. A failed sampler or identical packet makes the cohort ineligible. Use the same supplied pairing on the original and the twin. Generate 39 independent uniform perfect matchings by shuffling the 34 phases and pairing adjacent entries, with replacement and with accidental overlaps allowed. Match each random comparator across the two members of a twin pair. The source, numerical shifts, common glyph permutation, arm and language labels stay outside the scorer's input. Opaque tickets and randomized order hide the correspondence between twins. Supply glyph panels and grouping partitions only.
- Fit on the first six bodies (E1,W1,E2,W2,E3,W3) separately per packet and score every glyph after framed cell 24 in the last three (E4,W4,E5). The add-one predictive probability for glyph g in phase r is `(training count of g + 1)/(training exposure + 83)` using the grouping bin containing r. The 41 fixed predictors per arm use separate phases, the supplied pairing or one of 39 random pairings. Average log probability over held-out glyphs within packet, then weight packets equally within edition. Evaluate all random predictors equally. Report their full mean-gain distribution and exact inclusive sign-permutation tails over the 2^16 packetwise signs for supplied-minus-separate and, as a diagnostic, supplied-minus-39-random-average. The prespecified main tail uses supplied-minus-separate. Each edition qualifies separately.
- Qualify only if both complete audited editions have mean supplied-minus-separate gain ≥.02 nats per glyph, inclusive one-sided sign-permutation tail ≤.05, and the matched Euler mean supplied-minus-separate gain is strictly below .02. Use the full random-pairing menu to check the pairing-specific interpretation. Failed thresholds mean no qualification. Audit window and clock replays, physical deck rotation, permutation, eligibility, all Euler bigrams and every histogram and score by a separate implementation. Seal all unsigned per-ticket scores before opening the evaluator's key/arm manifest for grading. This experiment qualifies synthetic component prediction only.

The exact input allowlist is the named W350 queue section, repository instructions, loop brief, data conventions, targeted ledger and map lines, the W276 note and source helpers, the repository Euler sampler and the two public editions. Owned paths are this note and the W350 script, result and bulk directories. Source and code hashes will be retained in the receipts. No downloaded inputs are needed.

## Follow-up A — Test incorrect pairings against a tuned separate-column predictor

Fixed 2026-12-05T02:36:32Z after the primary audit. The primary add-one comparison can benefit from both shared distributions and the reduced relative influence of the uniform prior. Measure how much sharing helps against a separately tuned prior, and how much it tolerates when only some independently supplied links are correct.

- Use 16 fresh packets per edition with normalization, framing, chart, legal starts, full-palette conditioning, cap and first-six/last-three split as above. Reserve the middle third of each normalized rune, with bounds `floor(L/3)` and `floor(2L/3)`, and record region-relative windows. Use namespace `W350|dose` and the same matched prefix-24 Euler law. Use both six-body leave-one-panel-out training and untouched three-body scoring. Cross-validation leaves out one of the first six at a time and sums log scores over all six validation panels. Fit the selected rule again on all first-six cells after the prefix.
- Test six corruption doses, with 0, 4, 8, 12, 16 or 17 replaced true pairs per packet. Shuffle the 17 true pairs once as an order of exposure and corrupt its first k pairs. Perfect-match their 2k vertices uniformly by shuffling and pairing, rejecting any retained true pair in that subset. Allow 256 attempts per dose with a separate stream. Leave the other pairs unchanged. Give the same dose-specific matchings to the planted packet and twin, through opaque tickets.
- Compare two prespecified predictor families. The fixed predictor pools the two columns with add-one and compares to add-one separate phases. The adaptive predictor for phase r uses its own counts plus a weight w times its assigned partner's counts and a symmetric add-a prior. Select one `(a,w)` per packet and dose from `a ∈ {1/8,1/4,1/2,1,2,4,8}` and `w ∈ {0,1/4,1/2,3/4,1}` by the training-only score. Select the separate comparator over the same seven a values at `w=0`. Break equal scores toward lower w, then lower a. Retain all tuned arms, including `w=0`. Seal score rows and training selections before revealing the arms, key, time intervals or matched links. Replay the complete selection menu by recomputing literal fold histograms and validate all corruption counts, seed draws, physical charts and Euler preservation. Report training choices and held-out differences by dose without selecting a method on the held-out data.
- For each predictor family call tolerance through the longest prefix of the fixed dose order in which every dose meets all primary gain, sign-tail and Euler thresholds in both editions, comparing each family to its own separate-phase baseline. The first failing dose ends confirmatory tolerance for that family. Later doses are descriptive. A cap, missing ticket or failed independent replay leaves the comparison unqualified. The 210 adaptive dose rules per arm include seven duplicates with w=0 in each dose and all are evaluated in training only. This is a separate synthetic stress test and leaves the primary decision intact.

Audit correction at 2026-12-05T02:42:54Z. The independent replay reached grading, where a reporting-loop variable shadowed the grading function and raised `UnboundLocalError`. Preserve the initial audit source and its freeze hash, rename the reporting variable, and rerun the replay on the original sealed scorer output. The scoring and decision rules are the same.

## Follow-up B — Keep phase marginals while reordering the suffix

Fixed 2026-12-05T02:40:55Z. The primary Euler null can erase phase-specific counts. Test the sharp counterexample that reordering a suffix while preserving its phase histograms preserves every score, including the apparent benefit of a true pair. This bounds what the primary experiment can say about sequential structure.

- Start from each of the 32 sealed primary plants after reveal. Make two new controls with namespace `W350|phase-controls`. For the first, shuffle the scored glyphs separately within each phase of each body, preserving the first 24 framed cells and the last cell. Draw independently per body, rejecting adjacent doubles for at most 256 proposals. Keep the first legal proposal even if it is identical. Require at least 25% of the packet's mutable cells to move for a substantial-reordering witness. Report any cap or shortfall. For the second, use each `(phase,glyph)` as a distinct vertex in a lifted directed Euler graph on the suffix beginning at framed cell 24. Decode the sampled trail back to glyphs using its deterministic phase progression. Draw at most 32 trials per body, taking the first nonidentity trail if one appears and keeping the original if all draws are identity. The lifted twin must preserve the 24-cell prefix, endpoints, phase histogram, and the complete directed glyph and phase-glyph bigram tables. Record motion and both degrees of bigram preservation. Use the original packet's 41 predictors unchanged and seal the fresh scores before comparing them to the original receipts.
- Independently verify the full score alias for every completed control, with equal phase histograms and agreement to `1e-10` total log probability for all 41 predictors. Calculate exact distinct trail counts for each lifted suffix by the directed tree cofactor, the last-out-edge counting rule, and division by parallel-edge factorials. Rebuild the graph by literal cell pairs and check the count with explicit rooted-tree enumeration when the product of distinct outgoing choices over nonroot vertices is at most 100,000. Exhaust all length 2–8 tiny suffixes over two glyphs and two phases against literal trail enumeration. A lifted body with one trail gives an exact mobility ceiling. A larger count with no moved sample is a finite draw miss. This control is descriptive and cannot revoke or upgrade the primary qualification.

## Follow-up C — Withhold the phase partition and predict from training panels only

Fixed 2026-12-05T02:44:48Z before drawing any new windows. The primary supplied-component fit has no way to decide whether two columns share a shift. Test the narrowest transfer step on synthetic data by withholding even the partition and using six bodies to nominate links before seeing the three scoring bodies. Keep the 34-phase clock and its fixed reset available.

- Draw 16 fresh packets per edition from the first third of each normalized rune, with namespace `W350|infer` and the same 256-packet cap, exact chart law, conditioning, within-cohort source disjointness and prefix-24 Euler twins. Train and score on the primary split. Withhold the true groups, numerical shifts, permutation, language, arm and both twin identities. The selector receives only the first-six panels per opaque ticket. A separate scoring step receives its sealed partition and looks at the last three.
- Give each of the 561 unordered phase pairs an edge weight. At each of six internal leave-one-panel-out folds, accumulate the held-out log gain of pair pooling over separate add-one columns, using only the two local phase bins. Sum across internal folds, multiply by 1,000,000 and round to the nearest integer with ties to even. Use a descending-weight greedy perfect matching as a reference and an exact maximum-weight matching as the sole qualification selector. Break greedy ties by the increasing unordered pair. For exact matching start with that incumbent, try all partners of each selected branching vertex in descending edge-weight order and verify each pruning bound by either row maxima or a dual certificate from a directed assignment. Use a deterministic lowest available vertex if no tighter branch is available. Cap exact search at 4 CPU seconds or 20,000 search nodes per ticket, whichever first. Preserve a certified feasible incumbent at a cap, with the optimum UNKNOWN. Seal the 561 weights, exactness certificates and both selected partitions before opening any held-out panels. Seal held-out scores before revealing the assigned partition and twin labels. Score the supplied true partition after reveal as an audited benchmark.
- Qualification of the exact selector requires all 32 planted and 32 Euler tickets complete and independently certified, mean gain over separate ≥.02 and an inclusive packet sign-permutation tail ≤.05 in each language, Euler gains <.02 in both, and at least 12/16 plants with ≥12 of 17 true pairs in each language. Report exact matching recovery separately. A failure of attribution, prediction, null or completion leaves the inferred-pairing method unqualified without affecting the supplied-pairing result. Independently rebuild weights and decisions from literal panel histograms, check all branch bounds and matching witnesses, verify physical generation and all score rows again, and exhaust weighted toy menus including negative and tied weights. This synthetic follow-up confers no owner recovery-gate credit.

## Follow-up D — Test whether alphabet legality identifies the pairing

Fixed 2026-12-05T02:50:02Z. W276 F showed that folds can admit different plaintext under a relaxed alphabet. For W350, test whether an independently supplied glyph order and the full 17-shift/two-phase law determine the phase partition under that weaker source assumption. This separates statistical prediction in C from structural uniqueness under the W350 encoder.

- Use the already sealed 32 primary plants. Supply the evaluator's glyph order, preserve the 34-phase reset and full pairing law, and withhold the shifts and their association with phases from the search. Use two fixed masks, all encrypted cells and only cells after the first 24 framed positions. In each mask allow a source rank in the language's normalized alphabet at every retained cell and forbid source doubles at adjacent retained positions in a body. The leading 66 remains external. An assignment of 17 distinct shifts repeated exactly twice is a legal chart within this relaxed alphabet. The alternative need only replay the retained glyphs and match the declared source constraints. It need not be a passage from the corpus.
- Find an alternate partition by searching eligible triples `(phase, phase, shared shift)`, with each phase covered once, each shift used at most once, and no adjacent decoded repeat. Force at least one pair different from the planted partition by testing possible wrong-pair triples. Independently build literal decoded shift domains and adjacency checks, then search phase assignments with shift multiplicity at most two and final multiplicity two. Cap each implementation at 4 CPU seconds or 100,000 search nodes per packet and mask. Any legal alternate witness establishes ambiguity only in that mask and model. Report uniqueness only if both searches exhaust the wrong-pair menu without a witness. Any remaining case is UNKNOWN. Physically decode and re-encrypt every retained association under both the planted and alternative witness, including independently checking every source-rank and no-double constraint. Exhaust small alphabet/phase menus against brute force, including cases with distinct key names and the same partition. These are structural checks on synthetic fixtures, outside the primary grade and the owner gate.

## Follow-up E — Equalize exposure at every phase and rotate the held-out panels

Fixed 2026-12-05T02:53:31Z. The primary chart balances two phases per shift, while actual panel lengths give slightly different observation counts to different phases. Remove that exposure advantage exactly and test whether the original panel split was unusually favorable.

- Rescore the sealed primary plants and matched Euler twins over all 84 choices of three held-out panels, leaving six to train. Within each fold and phase retain exactly the minimum phase exposure on that side of the split, independent of glyphs. Select retained indices uniformly without replacement, separately for train and holdout, from a seed under `W350|balance` that is matched across each twin pair. Keep the primary prefix mask and the same supplied, separate and 39 random predictors. Independently rebuild the sampled cells and scores for all folds, seal outputs before grading, and give every fold equal weight within a packet. Use only 16 sign units per edition. Qualification of this robustness check requires the primary thresholds on packet means and a gain ≥.02 in at least 80 of 84 edition-level plant fold means in each edition. Report the full fold range and the original split separately.
- In the original unthinned split decompose the supplied pairing's held-out gain by whether the focal phase and its partner each previously contained the glyph. For each of the four bins report cell counts and aggregate log gain including the pooled denominator penalty. Compare the contribution from glyphs seen in the partner only against the mean over the 39 random pairings and against its Euler counterpart. Recompute the same contributions from grouped conditional histograms. Treat the decomposition as descriptive.

## Follow-up F — Transfer between editions at a matched chart and holdout

Fixed 2026-12-05T02:56:20Z. The primary comparison keeps training and test sources in one language. Test how much of the pooling gain transfers to a source with a different letter distribution when the matched clock and glyph order stay exactly the same.

- Draw 16 fresh paired-edition layouts under `W350|cross`, at most 256 proposals per index. For each uniformly proposed chart generate one English and one Finnish full-length packet of nine windows as above, with final-third legal starts and disjointness against all previously accepted W350 final-third intervals and within the new cohort. Use the same chart, pairing and common permutation in both editions. Form all four combinations of training edition for the first six and test edition for the last three. Accept the first layout for which all four combinations have the full encrypted palette and zero adjacent doubles including the external frame. Keep the matched early mask. Build endpoint-fixed prefix-24 Euler twins for the two base packets, then form the same four combinations of their panels. Use the same 39 random perfect matchings across all eight packet arms of a layout.
- Score the supplied, separate, and random pairings with the primary add-one rule. Holdouts are identical between the two training choices within each test edition. Seal all score rows before revealing the source split labels. Independently rebuild the chart, every source window and its availability, every hybrid and twin, all fit/test histograms and scores. The cross-edition robustness rule requires all 16 layouts audited, each cross direction to gain at least .02 nats per glyph with inclusive packet signs ≤.05, and each cross Euler gain <.02. Report the fraction of same-test-edition gain retained and the change in absolute predictive log probability against same-edition training. Compare the two homogeneous arms as matched references. This is a fixed four-arm menu, with no transfer claim for other books or for unknown Eye sources.

## Follow-up G — Flatten glyph marginals while retaining equal shifts

Fixed 2026-12-05T02:59:40Z. Equal shifts share a chart, while the predictive advantage also depends on the distribution entering that chart. Hold the true phase pairs fixed while varying how evenly the source uses its 83 ranks. Test a homophonic source as a stronger counterexample to assuming that the primary gain transfers across encoders.

- Draw 16 fresh packets per edition from final-third windows under `W350|homophones`, excluding every accepted primary and cross-edition interval and all earlier accepted G intervals. Use the same 256-proposal cap, framing, source normalization, chart, and legal-start sampling as the literal rank model. On each proposed literal packet also encode the same plaintext with two disjoint homophone banks spanning all 83 ranks. In the equal-slot bank allocate the quotient equally and assign remainder slots to the earliest letters. In the frequency-matched bank start with one rank per letter and give each remaining slot to the letter with largest `count²/(slots·(slots+1))`, using smaller letter rank for ties. Counts come from the middle thirds of the same normalized edition, disjoint from all G source windows. Use one independently shuffled order of the 83 ranks to lay out both banks. This allocation minimizes the sum of squared rank probabilities under the middle-third letter histogram.
- At each source cell use the homophones of its letter, shifted by the same phase schedule and named by the same common permutation as the literal arm. For each panel and bank draw uniformly from the finite glyph paths with no adjacent doubles and first glyph different from external 66, by counting legal continuations and uniformly drawing one index. Reject the proposal if any bank has no legal path or any of the three packet arms lacks full encrypted palette. Keep matched endpoint-fixed prefix-24 Euler twins and the same 39 random pairings for each of the three source arms, with independent Euler streams. Score and seal by the primary rule with the homophone maps and source arms withheld.
- A weakening result requires both complete audited editions, the literal anchor to pass the primary thresholds, the frequency-matched plant mean to fall below .02, and at least .02 less gain than the equal-slot arm with inclusive paired sign-permutation tail ≤.05. Report the primary gain test for the equal-slot arm and all Euler means. Independently recount legal paths by recursion, replay the sampled path ranks, derive physical charts again, and audit all hypothetical probabilities and held-out scores. Check the allocation against an exhaustive small-bank oracle, and trail counts/ranks against literal enumeration on tiny examples. This is a synthetic limit on the predictor under the two declared rank source laws.

## Follow-up H — Test whether training-only smoothing rescues pooling on flatter sources

Fixed 2026-12-05T03:06:04Z after G. On the disclosed G fixtures, test the specific alternative that add-one assigns too little mass to unseen glyphs when a homophonic source is close to uniform. Reuse A's training-only selection, add larger prior strengths, and benchmark against independently tuned separate columns. Keep the candidate menu and decision rule separate from G.

- Rescore the 192 G tickets with the supplied pairing and hidden source labels. Within the first six bodies choose one model by leave-one-body-out log probability. Use symmetric add-a with `a ∈ {1/8,1/4,1/2,1,2,4,8,16,32,64}` and partner weight `w ∈ {0,1/4,1/2,3/4,1}` for the paired model. Use the same a menu and fix `w=0` for the separate comparator. Ties prefer smaller w, then a. Train the selected rules on all six bodies and score the same untouched last three. Seal the 50 training values and selected predictive outputs per ticket before grading, then independently rebuild the full menu and both held-out likelihoods. The frequency-matched arm is the sole rescue test. Require mean gain ≥.02 and inclusive packet sign-permutation tail ≤.05 in both editions, with matched Euler gains below .02. Report the other two plant laws and all Euler arms descriptively.
- After sealing, compute a separate known-chart diagnostic for both homophonic plants by scoring glyph probabilities from the disclosed rank banks and add-one middle-third letter frequencies. This probability assigns each letter's mass equally to its homophones, then applies the supplied chart. Compare it to uniform `1/83` on the same held-out cells. It is an unconditional source-prior diagnostic, since the finite no-double and full-palette conditioning can change the true predictive probability. It neither enters the smoothing selector nor decides the rescue test.

## What was run

The primary generators and audits use Python 3.9.6 and the standard library, including the repository's Euler sampler. The original framing has 1,027 cells, 1,018 encrypted cells, 533 training glyphs and 278 held-out glyphs per packet after the prefix mask. The source parsers agreed on all 100 normalized runes. A preflight checked 5,120 bit-mask start ranks and an exact sign-tail example with ties. A separate range audit found 1,440 nonoverlapping normalized windows across the five fresh cohorts, covering 162,880 source ranks. [Corpus audit](../../results/work/W350/corpus_audit.json)

Scripts are under [`scripts/work/W350/`](../../scripts/work/W350/) and score seals, case summaries and input hashes are under [`results/work/W350/`](../../results/work/W350/). Durations below are measured wall seconds for the indicated stages. The initial A audit stopped at a reporting-variable error, then the repaired auditor reran the original sealed scores.

For numerical closeout, multiply the supplied-to-separate probabilities for each primary ticket as exact rational numbers. The sign tail counts flipped subsets whose rational product is at most one. Two eight-packet subset-product lists give that count with exact comparisons, including ties. This checks the primary tails directly without computing logarithms.

| Stage | Scripts in `scripts/work/W350/` | Completed workload | Generation / scoring / independent replay, seconds |
|---|---|---|---:|
| Primary | `design350.py`, `generate350.py`, `score350.py`, `replay350.py` | 32 plants, 32 twins, 67 proposals, 2,624 scores | 3.44 / 6.41 / 10.75 |
| A | `dose350.py`, `replay_dose350.py` | 32 fresh plants and twins, 65 proposals, 384 ticket-by-dose evaluations, 13,440 training scores | 1.76 / 13.35 / 88.72 |
| B | `phase_controls350.py`, `score350.py`, `replay_phase350.py` | 64 controls, 2,624 scores, exact counts for 288 lifted bodies | 1.84 / 6.52 / 42.13 |
| C | `infer350.py`, `matching350.py`, `replay_infer350.py` | 32 fresh plants and twins, 71 proposals, 35,904 weights, 64 optimality certificates | 1.65 / 8.92 selection + 0.97 scoring / 42.77 |
| D | `aliases350.py` | 64 packet masks, two searches each, 144 exhaustive tiny cases | — / — / 25.11 |
| E | `balance350.py`, `replay_balance350.py` | 5,376 balanced folds, 220,416 scores | — / 78.68 / 181.37 |
| F | `cross350.py`, `score350.py`, `replay_cross350.py` | 16 fresh matched layouts, 57 proposals, 128 tickets, 5,248 scores | 3.61 / 12.30 / 17.37 |
| G | `homophones350.py`, `score350.py`, `replay_homophones350.py` | 32 fresh matched layouts, 66 proposals, 192 tickets, 576 physical homophone paths | 4.45 / 18.09 / 22.44 |
| H | `smooth350.py` | 192 existing tickets, 9,600 training scores and 384 held-out scores | — / 21.53 / 40.87 |

## Results

### Primary comparison

All 32 plants and 32 Euler twins completed. The independent physical audit rebuilt the 34-phase rotation and global glyph permutation, replayed all 67 proposals, checked every accepted 83-glyph palette and framing boundary, and rebuilt 361,216 histogram entries. The maximum difference between score implementations was `2.28e-13` in total log probability. Each ordinary Euler twin changed between 740 and 776 of the 811 post-prefix cells while preserving every within-panel directed bigram and the first 24 framed positions. The exact-rational tail check agreed with all four supplied-minus-separate tails. [Primary audit](../../results/work/W350/primary_audit.json) · [Rational tail audit](../../results/work/W350/rational_tail_audit.json)

Each value is the mean log-probability gain over separate columns in nats per glyph. The random range is over all 39 matched pairing means.

| Edition and arm | Supplied pairing | Range across packets | Random mean | Random range | Inclusive sign tail vs separate |
|---|---:|---:|---:|---:|---:|
| English plant | +0.23082 | +0.19640 to +0.31393 | −0.06563 | −0.07840 to −0.05096 | 1 / 65,536 |
| Finnish plant | +0.26364 | +0.20440 to +0.30141 | −0.06905 | −0.08036 to −0.05853 | 1 / 65,536 |
| English Euler | −0.01100 | −0.04359 to +0.02910 | −0.01242 | −0.02247 to −0.00336 | 64,009 / 65,536 |
| Finnish Euler | −0.01674 | −0.06489 to +0.01469 | −0.01238 | −0.02044 to −0.00144 | 65,459 / 65,536 |

The supplied pairing beat all 39 random pairing means in both plant editions. The inclusive sign tail against the average of the random pairings was also 1 / 65,536 in each. Both editions passed the frozen result rule. The scored outputs were glyph probabilities and phase partitions.

### A — Corrupted assignments and separate-column tuning

Both predictor families passed through eight replaced pairs. At 12 replacements the fixed comparisons fell below 0.02 in both editions, and the adaptive comparison fell below it in Finnish. All matched Euler means stayed below 0.005. The train-only predictor assigned zero partner weight on all plants at dose 16 and on all Finnish plants at dose 17. [Dose audit](../../results/work/W350/dose_audit.json)

| Replaced pairs out of 17 | Fixed gain, EN / FI | Adaptive gain, EN / FI |
|---:|---:|---:|
| 0 | +0.235 / +0.257 | +0.315 / +0.340 |
| 4 | +0.157 / +0.180 | +0.177 / +0.194 |
| 8 | +0.090 / +0.102 | +0.093 / +0.096 |
| 12 | +0.018 / +0.018 | +0.026 / +0.019 |
| 16 | −0.056 / −0.062 | 0.000 / 0.000 |
| 17 | −0.073 / −0.076 | −0.002 / 0.000 |

### B — Exact phase-preserving score aliases

All 64 control tickets reproduced every primary score exactly. The phase-only changes moved a median 454.5 English and 450 Finnish cells out of 802 mutable cells. Each packet exceeded the 25% movement threshold. The lifted Euler controls preserved all directed bigrams and moved a median 331 and 346.5 cells. They reached 25% movement in 31 of 32 packets. The exact counts found multiple trails in 125/144 English and 134/144 Finnish bodies. Every movable body yielded a changed sample. Both counting routes agreed on all 288 bodies and 508 tiny sequences. Each panel keeps its phase histograms under these reorderings, so any six-panel train and three-panel test split keeps the same inputs to the predictor. [Phase-control audit](../../results/work/W350/phase_audit.json)

For labelled edges, the last outgoing edge of every nonterminal vertex selects a rooted tree. Fixing those edges leaves the other departures at each vertex freely orderable. Dividing the resulting labelled count by the product of parallel-edge factorials counts distinct vertex strings. The phase of each cell is fixed by its position, so distinct lifted vertex strings correspond to distinct glyph strings here.

### C — Training-only inference with the pairing hidden

The exact matching selector passed in both editions. It got at least 12 of 17 pairs right in 15/16 English and 16/16 Finnish packets. Greedy assignment reached that mark in 11/16 and 16/16. Every exact train objective had an independently checked upper-bound certificate. The small oracle exhausted 858 weighted matching menus, including eight that required branching. All exact searches finished within 320 nodes each. The highest measured total matching CPU time across a 16-ticket stratum was 1.81 seconds. [Hidden-pairing audit](../../results/work/W350/infer_audit.json)

A perfect matching gives a directed assignment by taking both orientations of each edge, with twice the weight. The directed dual therefore bounds every matching. Branch certificates cover every remaining partner choice when that bound leaves room above the incumbent. Checking the dual inequalities and branch coverage verifies exactness without rerunning the matching selector.

| Plant edition | Greedy gain | Exact gain | Supplied-pairing gain | Exact pairs, median | Whole partition correct | Exact selector on Euler twins |
|---|---:|---:|---:|---:|---:|---:|
| English | +0.19538 | +0.21368 | +0.23812 | 15 of 17 | 4/16 | −0.03014 |
| Finnish | +0.22468 | +0.23864 | +0.24593 | 17 of 17 | 12/16 | −0.02579 |

### D — Pairing ambiguity under alphabet-only legality

Even with the glyph order supplied, 4/32 full packets and 20/32 trimmed suffixes admitted a different pairing with exact physical replay. Both routes exhausted the remaining cases, certifying unique partitions in the declared alphabet model. The exact-cover witnesses use between two and nine different links and change between 103 and 991 retained source ranks. The small exhaustive oracle included 24 cases with different keys sharing the same partition. [Alias audit](../../results/work/W350/alias_audit.json)

With a supplied glyph order, inverting a glyph gives its observed rank r. A candidate shift s at the phase is allowed only if `(r-s) mod 83` lies in the alphabet for every retained cell. Two neighboring decoded ranks agree precisely when the observed rank difference equals the shift difference modulo 83. The exact-cover search uses those conditions to prune shared-shift triples. The independent search assigns shifts to phases and checks decoded adjacency directly.

| Edition | Different legal partition, full | Different legal partition, suffix | Exhausted full / suffix |
|---|---:|---:|---:|
| English | 2/16 | 13/16 | 14 / 3 |
| Finnish | 2/16 | 7/16 | 14 / 9 |

### E — Matched exposure and where pooling helps

Balanced folds gave every phase 12–13 training and 6–7 test observations, with equal counts across all 34 phases within each side of a fold. The gain was +0.21718 English and +0.24575 Finnish, with inclusive tails of 1 / 65,536 each. All 84 plant split means passed in each edition. The full split ranges were [0.19963, 0.23390] and [0.23026, 0.26625], and the Euler means were −0.01243 and −0.01306. [Balanced-exposure audit](../../results/work/W350/balance_audit.json)

Under the original split, these are the held-out counts and total log gain for the supplied pairing. The pooled denominator penalty is included.

| Prior observation | English cells | English total nats | Finnish cells | Finnish total nats |
|---|---:|---:|---:|---:|
| Neither phase | 866 | −125.70 | 687 | −101.02 |
| Partner phase only | 825 | +617.55 | 838 | +637.14 |
| Focal phase only | 892 | −129.26 | 820 | −118.07 |
| Both phases | 1,865 | +664.07 | 2,103 | +754.62 |

For glyphs observed only in a partner, the random pairing averages were 222 English and 189 Finnish cells with +162.92 and +146.06 total nats. The corresponding supplied-pairing Euler bins contributed +413.39 and +393.06 total nats, offset by losses in the other bins.

### F — Cross-edition transfer

Both cross-edition directions passed on the 16 matched layouts, with inclusive tails of 1 / 65,536. The comparison holds the three test panels fixed while swapping training editions. The two same-edition gains were +0.23662 for English and +0.26833 for Finnish. [Cross-edition audit](../../results/work/W350/cross_audit.json)

| Train → test | Supplied gain | Euler gain | Same-test gain retained | Cross minus same-edition absolute pooled score |
|---|---:|---:|---:|---:|
| English → Finnish | +0.20892 | −0.02067 | 77.86% | −0.19406 |
| Finnish → English | +0.19585 | −0.02101 | 82.77% | −0.10860 |

### G — Homophonic flattening

The equal-slot arm passed at smaller gains in both editions. The frequency-matched bank reduced the rank collision rate toward the uniform 83-rank value of 0.01205 and reversed the net gain. Paired drops were 0.05553 and 0.07924 nats per glyph with inclusive tails of 1 / 65,536 each. All six Euler means were negative, ranging from −0.03256 to −0.01540. The independent route replayed all 576 sampled homophone paths and 598 tiny path ranks, and verified 162 small allocation optima. [Homophone audit](../../results/work/W350/homophone_audit.json)

| Rank source | English collision rate | Finnish collision rate | English plant gain | Finnish plant gain |
|---|---:|---:|---:|---:|
| One rank per letter | 0.06717 | 0.07354 | +0.23016 | +0.25465 |
| Equal-slot homophones | 0.02035 | 0.02452 | +0.02591 | +0.06350 |
| Frequency-matched homophones | 0.01265 | 0.01366 | −0.02962 | −0.01574 |

### H — Smoothing rescue

Training-only smoothing brought the frequency-matched plant gains to −0.00100 in English and +0.00131 in Finnish. The sign tails were 0.91016 and 0.09485. Both missed the rescue rule. Frequency-matched Euler gains were −0.00030 and −0.00034. The known-chart source prior gained +0.03876 and +0.11762 over uniform on the same held-out glyphs, so useful marginal information remained available under that stronger prior. That prior uses the disclosed chart and codebook. [Smoothing audit](../../results/work/W350/smooth_audit.json)

| Rank source | Tuned English gain over separate | Tuned Finnish gain over separate |
|---|---:|---:|
| One rank per letter | +0.30980 | +0.32591 |
| Equal-slot homophones | +0.02914 | +0.06216 |
| Frequency-matched homophones | −0.00100 | +0.00131 |

### Regeneration and artifact check

The clean local regeneration rebuilt the primary experiment and all eight follow-ups. It reproduced 22 files byte for byte and verified the scientific content of 17 other receipts and certificates with elapsed-time fields omitted. The replay driver stopped twice on elapsed-time fields in seals or CPU summaries. It now checks those receipts with the timing fields omitted and resumed from the already verified stages. The rational tail audit also reproduced byte for byte. [Regeneration audit](../../results/work/W350/reproduction_audit.json)

Run `python3 -B scripts/work/W350/reproduce350.py w350_regeneration` to regenerate the scientific outputs under the ignored W350 bulk directory. The archive retains the exact pre-run notes and initial A auditor. The manifest pins the sources, scripts, receipts and bulk files. The 39 compact receipts total 1,856,079 bytes, with a largest file of 302,200 bytes. [Frozen snapshots](../../results/work/W350/frozen_protocols.json) · [Artifact manifest](../../results/work/W350/artifact_manifest.json)

## Limits

The primary score is a marginal glyph likelihood conditional on phase and the supplied grouping. Its synthetic evidence is conditional on two editions of the same poem, normalized letters, legal-window sampling, a common reset and a hidden naming permutation. The nonuniform rank source was central to the gain. The sign test uses packets as the units, including in the all-splits follow-up. Disjoint windows can share recurring phrases from the same poem.

The alias search assumes an independently supplied glyph order and a relaxed alphabet, with no requirement that alternate rank strings be fluent. An exact alias proves a chart is legal on the selected mask. The matching selector estimates a partition given a known 34-phase reset. Recovery of numerical shifts, glyph order, plaintext and the corresponding real-Eye model remains outside this synthetic qualification. The owner recovery gate has no result from W350.

## Next

- Test the hidden-pair selector on a second literary source per edition with equally exposed phases and the same no-head scoring rule. About 75 minutes.
- Challenge the 34-phase reset assumption on fresh synthetic packets with staggered panel starts, using the supplied group as a benchmark. About 90 minutes.

WORK_SUMMARY id=W350 verdict=TOOL readable=no gate=none eye_data=no minutes=56
