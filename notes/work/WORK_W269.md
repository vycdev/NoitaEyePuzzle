# W269 — Test whether one panel consistently fails to predict its peers (Codex worker, GPT-6.2 Sol, 2026-12-04T06:35:37Z–2026-12-04T07:11:08Z UTC)

## Result

The registered full-mask test ranked E2 last in canonical order and E4 last in row-local order.
It recovered 15 of 24 planted panels and falsely flagged 3 of 24 all-common packets, leaving the primary screen inconclusive.
A qualified comparison on identical successor cells ranked E4 last in both framings. Its paired tail was .240 and the stricter reference preserving both adjacency-equality patterns gave .220.
The mask makes three panels ungradeable at the original 20-pair threshold. A synthetic change confined to one row could still trigger a panel-level call.
The function of every panel remains unresolved.

## Test as fixed before running

Registered 2026-12-04T06:37:33Z before reading either derived Eye file or scoring any packet. Use only the two named derived files, the task and queue rules, the research brief, and the checked prior reports and scripts named below. Use the canonical body obtained by dropping raw trigram 0 and keep the natural nine-panel order. Use the atlas's 18 published rows and mask the union of both legs of every row and body cells [0,24). Project this same physical mask into both framings. Use consecutive physical positions in each framing only when both endpoints are unmasked. A masked position breaks the context and there is no crossing between panels. In the canonical framing continue across row-pair boundaries. For the row-local framing use W190's geometric-up left-to-right then geometric-down right-to-left traversal separately inside each native row pair, with no transition between row pairs. Remove the frame even when its location would have a different index in a traversal. Report [0,24)-only counts and residuals under the same traversal and scoring as a descriptive comparison.

For each framing and each held-out panel, train on the eligible directed pairs of the other eight. If the training pair count is n(a,b), its predecessor marginal is n(a,*), its successor marginal is n(*,b), and there are N pairs, score each held-out pair (a,b) by log((1+n(a,b))/(83+n(a,*))) minus log((1+n(*,b))/(83+N)). Use natural logs and average over each held-out panel's pairs. Both models predict the same training successor observations and score the same held-out observations. The alphabet is the 83 canonical numeric labels. Scores with no observations are undefined. The eighteen held-out cells form one nine-panel, two-framing selection menu. A packet has a candidate only if the strictly lowest residual among all defined panels in each framing is the same panel and it has at least 20 eligible pairs in both. Within 1e-12 of the lowest residual counts as a tie and prevents selecting. Keep both residuals and use their maximum as the joint statistic, with smaller more extreme. A packet without a candidate is assigned +infinity and cannot call.

For each packet draw 199 paired controls. Independently inside each panel, uniformly permute the multiset of unmasked labels, freeze masked positions at their packet values, and reject a panel permutation if it introduces any consecutive identical canonical body labels. This preserves the full histogram, the masked and unmasked histograms, the lengths, the mask, the protected labels and the observed canonical no-double rule. The row-local sequence is a second view of each same draw. Recompute the entire selector per packet. Treat exact and 1e-12 boundary ties inclusively. For a finite observed statistic use (1 + number of control statistics at most observed + 1e-12)/200. Use up to 4,096 attempts per panel draw. A cap leaves its packet's test UNKNOWN. Openings are a descriptive comparator only.

Use 24 calibration packets per arm with the exact native row sizes and masks. Draw a fresh common randomly named law on the 83 labels per packet, partitioned into cycles of length 41 and 42. A source start draws a uniform site over both cycles at each native row-pair start, resampling to forbid a canonical double at inter-row joins. Inside each row pair emit successive labels of the selected cycle with step +1 in canonical physical order. The wrong-process arm gives one panel step +5 in the same chart. Thus away from seams the row-local processes also differ (+/-2 versus +/-10). The all-common arm uses +1 and the same start law throughout. The alternative-source arm keeps +1 in all nine panels, but its designated panel starts every row pair in the first cycle. Elsewhere the source starts still sample both cycles. This changes source occupancy and exactly preserves the within-row transition law. These are strong, specified controls for a two-order transition signature. Allocate designated panels in shuffled passes through the panels meeting the exposure floor. Keep the labels and placement streams independent of Eye label order. Qualify against each synthetic packet's own 199 controls, with at least 18/24 correct calls in the wrong-process arm and at most 2/24 calls in each negative arm. Count wrong calls as misses in the positive arm and report them separately. Use NumPy PCG64 SeedSequence with base 20261203269 followed by integer stream, case and panel through the code. Draw ordering is arm, case, panel, then attempts in increasing index. Use one process and one numerical thread per command.

For an Eye lead require qualified synthetic arms, a shared eligible worst panel, an inclusive paired-reference p at most .05, and a joint score strictly lower than every finite selector score from each of the 24-packet negative arms at 1e-12 tolerance. Equivalently, both 24-packet negative-arm inclusive tails must be .04. No repeated outlier with qualified power closes this signature on the adequately exposed panels for the registered effect. A repeated candidate within its references closes only the calibrated outlier rule. Weak power, a failed negative arm or an unverified computation is UNCLEAR. Neither a score nor a call assigns panel function or plaintext meaning.

The prior ledger and map searches used I2210-3, I2206-4, W146, W190, W269, single-panel, panel-outlier, leave-one-out and transition-holdout terms. I2210-3 is deferred and CHECK_2210 identified no previous calibrated nine-way holdout. CHECK_2206 proposes an opening/interior prediction contrast. Step 273 previously removed each panel in turn to recount fingerprints and mapped copied passages. A71 predicted glyphs with parent-row cellular-automaton stencils. W146 tested glyph frequencies with the same 24-cell cut. W190 reconstructed the physical traversal for isomorph counting. W269 combines the W190 traversal and the atlas mask with common-transition held-out scoring and a paired nine-panel selector. [Check 2210](../check/CHECK_2210.md) · [Check 2206](../check/CHECK_2206.md) · [W146](WORK_W146.md) · [W190](WORK_W190.md) · [Passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

Independently parse the archived JSON physical rows, rederive triangle digits/indices and cross-check CSV, and reconstruct atlas masks using a separate range-based calculation and the exact atlas endpoint receipt. Tally held-out scores with dictionary counts and termwise sums on each packet/framing, cross-check both model log-likelihoods, selector and ranks, and verify exact histograms and joins on paired shuffles. Include small fixture checks for mask gaps, pair boundaries, missing observations, ties and all-nine selector behavior. No cipher or readability trial is in the menu.

## Follow-up 1 — Preserve physical-row composition and measure the gap to peers

Registered 2026-12-04T06:42:34Z after the primary arrays were sealed and before generating the new cases. The primary's same-worst selector found the planted panel in 23/24 packets, but only 15 passed the shuffled tail. Three all-common packets passed even though their raw predictive gains exceeded 1.4 nats. Test whether the physical-row composition and the distance from the remaining panels account for these errors.

Run a fresh 24/24/24 calibration with the same full exposures, laws, strict nine-panel repeated-worst condition and ≥20 threshold. Use fresh plant case numbers 1000–1023 and placement stream 11. Cross two joint statistics with two 199-draw paired references, a four-cell synthetic diagnostic menu. The scores are the original maximum of the two residuals and the maximum of the two residuals after subtracting the median residual of the other eight panels in the corresponding view. Retain the same raw-residual winner and all selection vetoes for both statistics. The references are the original unmasked-panel shuffles and uniform independent shuffles within each panel, native row pair and triangle orientation among unmasked positions. The latter reject whole-panel proposals with any canonical double, keep all protected cells fixed and preserve each unmasked physical stratum's exact histogram. Use seed stream 12 and suffix keys arm, case, panel and null type. Draw using stable row and orientation-group order, with up first and down second. Use 4,096 attempts per plate draw and record any caps as UNKNOWN. Inspect paired change in correctly recovered target counts and false calls. The gap with physical strata is the follow-up's specified comparator. Assess it at the original 18/24, 2/24 and 2/24 qualification limits. Report the other cells descriptively. No new Eye scoring or tuning, since the four settings share the raw-worst selector and the observed worst panels already disagree.

Audit every reference's exact stratum counts, fixed positions and canonical joins. Replay all four cells' final rank decisions, the first two full packets of each arm and edge cases that distinguish the maximum gap from the raw score. Explicitly tabulate wrong-process cases with no agreement separately from cases with agreement but a missed tail.

## Follow-up 2 — Make both framings predict the exact same physical cells

Registered 2026-12-04T06:44:21Z after the first follow-up's synthetic result and before running this comparison. The first follow-up's gap and row-orientation reference met the finite qualification limits. Test the counter-hypothesis that the two Eye ranks disagree because the framings score different successor cells or because canonical contexts include row joins.

Keep the primary mask. First remove transitions crossing native row-pair boundaries from canonical. Then in each panel keep only successors with an eligible incoming edge in both framings. Use all such successors, in increasing body-coordinate order, with each traversal's own predecessor. Train and withhold using these same successor cells in both framings. The two fitted unigram baselines must be identical for each panel and the conditional models can still differ. The ≥20 threshold and repeated-worst condition remain. Report edge identities, sample sizes and residuals under the primary, row-cut-only and common-successor framings. The row-cut-only comparison is a descriptive step in this decomposition with no significance tail.

Use the gap statistic and row/orientation-stratified 199-draw reference fixed in Follow-up 1. Run 24 fresh packets per original arm using case numbers 2000–2023, seed stream 20 for target places, and stream 21 for shuffle arms, keyed by arm, case and panel. Choose targets in shuffled passes through the panels that still meet the exposure threshold. Apply the same 18/24, ≤2/24 and ≤2/24 thresholds. Present each case's result. The successor-matched Eye ranks are descriptive if the calibration fails. If calibration passes, a lead requires the shared eligible worst panel, paired-reference inclusive p ≤ .025 allowing two Eye menus, and the gap more extreme than every comparable selector score in both common-transition arms. Apply 199 paired controls only on obtaining both qualification and a shared eligible worst panel. The original Eye result remains frozen. Independently build both sets of physical edges, join them by destination in each panel and recount the train and test successor histograms. Replay all Eye scores and all calibrated selector decisions.

## Follow-up 3 — Test weaker transition changes against a genuine common process

Registered 2026-12-04T06:46:14Z after the successor-matched Eye result and before drawing cases. The successor-matched comparison found a shared E4 rank whose score was ordinary under its references. Its 20/24 recovery used deterministic transitions with a different step on every edge of the planted panel. Test how far that calibration carries to stochastic and partial changes. Use only the corpus layout, the same masks and the same common-successor edges from Follow-up 2. Run no further Eye scores.

Draw five fresh 96-packet cohorts, balancing target position in shuffled passes through the six eligible panels. Use the same two ring sizes and independently permute all 83 labels for each new packet. At a row start choose a uniform site over both cycles, rejecting a join double. Inside each native row draw each canonical step independently as +1 with probability .75 or +2 otherwise. The target panel adds four to each step independently with probability q. Use q in {0,.25,.50,1}. A separate negative cohort uses q=0 and starts the target in the first cycle on every row. Thus the negative's transition kernel remains common. Retain the joint maximum peer gap and raw repeated-worst condition, with the original exposure floor. Grade the usual row/orientation fixed-histogram references and a second reference that has the true common transition law supplied. For each of its 199 references and each panel, keep the observed cycle membership of every native row. Draw fresh uniform origins in those cycles and independent common-kernel steps for every edge. Reject the entire panel if it repeats at a canonical join. This is an exact conditional no-decoy law on these generators. Under either negative generator each legal sequence of starts has the same start-probability factor, 1/83 × (1/82)^(rows−1) or 1/41 × (1/40)^(rows−1) before conditioning on cycle memberships. Conditional steps contribute their usual product weights. This reference keeps lengths, masks, canonical no doubles, common transitions and branch memberships. Its histogram and fixed cells can differ. The law and chart are supplied only in this synthetic diagnostic.

Use seed streams 30 (placement), 31 (chart), 32 (generation), 33 (row/orientation controls) and 34 (supplied-law controls), keyed by cohort, case and panel wherever applicable. Give each panel proposal at most 4,096 attempts and each cohort 15 wall minutes. Count 199 paired controls per packet per reference. Record both references' correctly recovered targets, false calls, all candidate selections, misses among agreed targets, by-panel counts, and 95% Wilson intervals. A reference qualifies at q=1 if it recovers at least 72/96 and calls at most 8/96 in each negative cohort. Report the lowest tested nonzero q clearing 72/96 under a qualified reference, keeping two reference types separate. The five-by-two cells are specified diagnostics with no new Eye threshold or candidate search. Fully replay all selector and tail counts. Validate the supplied-law support, starts and step generation on all observed cases and score the first two full packets of each cohort and each reference independently. Independently enumerate a finite weighted example to verify the conditional reference law.

## Follow-up 4 — Audit the coverage blind spots and challenge the panel-wide interpretation

Registered 2026-12-04T06:51:36Z after the matched Eye result and the first four stochastic cohorts, before drawing any coverage cases. Use the same fixed mask and exact same-successor edges. First certify a coverage ceiling from the number of unmasked cells in each native row pair. A row with k included positions can contribute at most max(k−1,0) directed consecutive pairs in any single traversal of that row without crossing a row boundary. Verify the bound and an ordering attaining it from the independently rebuilt geometry. Also tally the maximum matched row contribution and the number of pairs left after removing it.

Keep the full nine-way raw-rank selector, the peer-gap statistic and the 199 row/orientation-stratified shuffles. Grade each synthetic packet at both the original floor 20 and a diagnostic floor 13, the lowest fixed matched count across the nine panels. Recompute the entire selector and tail at both floors using the same paired reference draws. Changing the floor may change the tail even when the observed candidate is the same. Use no new Eye scores or calls at the lower floor.

Use fresh stochastic generators as in Follow-up 3. Run 24 planted cases per panel at each of q=.5 and q=1, with shuffled passes through all nine panels, for 216 per cohort. Run 72 fresh cases each under all-common and alternative-source common-transition laws, balanced across all nine source placements. Add 96 cases with q=1 in only the target's largest matched native row and q=0 on the target's other rows and on all peers. Break largest-row ties by first native order, and balance this cohort across the six panels with ≥20 matched pairs. Any call on this localized cohort shows the method can label a panel even when the change occupies a single row. Regard the ambiguity as frequent if at least 48/96 cases call the localized target. The low-floor diagnostic qualifies as a coverage extension only if all three previously ungraded panels recover at least 18/24 at q=1 and at most 6/72 false calls occur in each negative arm. Report each panel's correct calls, including any loss at floor 13 from admitting more null candidates, all wrong calls, and all no-agreement cases. Use independent seed namespaces 40 for placement, 41 for charts, 42 for generation and 43 for shuffles. Give each cohort 15 wall minutes and retain the original per-draw cap. Independently recount all selector decisions, check conditioned histograms and replay varied full positives and negatives from each cohort. The geometry result and the panel-wide ambiguity are scoped separately from lower-floor qualification.

## Follow-up 5 — Condition on adjacency equality in both traversals

Registered 2026-12-04T06:55:34Z before inspecting any row-local adjacency equalities or drawing these references. The no-double constraint in the original screen applies to canonical body order. Test whether the qualified common-successor result depends on allowing the row-local adjacency-equality pattern to vary under shuffling.

Use the same matched score, candidate rule, 20-pair floor and 199 whole-packet paired draws. Keep every masked label and every native row-by-orientation histogram fixed. In addition to canonical no doubles, keep the exact Boolean equality indicators along every full row-local path, including edges touching masked cells. Within a native row, first make the maximal equality runs from the observed row-local indicators. Lock any run touching a protected cell at that cell's value. Enumerate legal label assignments for the other repeated runs, excluding assignments over the remaining label counts. Weight each assignment by the exact multinomial number of ways to fill remaining singleton cells within each orientation. Draw an assignment with integer weights and fill singleton cells by uniform permutations of occurrences. Reject a row if it violates any required inequality in either geometry. Draw rows independently under these constraints and reject the whole panel if some canonical row join doubles. This samples the uniform legal fixed-histogram measure by exact conditional rejection. Cap planning at 1,000,000 recursion nodes per row and draws at 4,096 attempts per row or panel. A cap is UNKNOWN.

Repeat the matched test's deterministic 24/24/24 qualification using case numbers 3000–3023, placement stream 50 and sampler stream 51, keyed by arm, case and panel. Seed Python's integer RNG from two NumPy SeedSequence uint64 words concatenated in listed order. If the calibration passes, apply the stricter reference once to the same frozen matched Eye scores and all-nine selector. A tail above .05 confirms the two references give the same no-lead decision. A tail at most .025 establishes sensitivity to the extra conditioning, with the original matched result still in force. An intermediate tail is inconclusive about reference sensitivity. Require the original fixed matched decision before any Eye lead. Audit all equality indicators and histograms, compare the sampler's weighted representation against a complete permutation enumerator on short fixtures, and independently replay all Eye scores and ranks.

## What was run

Commands below use the repository root and the existing Python 3.12.15 with NumPy 2.5.4. The Python binary was `~/eyeloop/venv/bin/python -B` because the default system Python has no NumPy. Use `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` for each invocation. At most two heavy commands ran concurrently. All times in the table are individual command or cohort elapsed time, excluding queue and write-up.

| Invocation under `scripts/work/W269/` | Packets tested | Paired controls per packet | Elapsed |
|---|---:|---:|---:|
| `screen.py primary` | 1 Eye and 72 calibration | 199 | 20.02 s |
| `peer_gap.py` | 72 fresh calibration | 199 × 2 reference types | 40.06 s |
| `matched.py` | 1 Eye and 72 calibration | 199 | 22.19 s |
| `process_power.py 0 1 4` and `process_power.py 2 3` | 480 synthetic | 199 × 2 reference types | 54.40–59.27 s per cohort |
| `coverage.py 0 1 2 3 4` | 672 synthetic | 199, shared by both thresholds | 25.05–73.10 s per cohort |
| `dual_equality.py` | 1 Eye and 72 calibration | 199 | 50.07 s |

There were 1,440 synthetic packets and 397,005 paired reference draws across the six experiments, including shared draws counted once per reference type. All planted cohorts finished. The most attempts for any registered primary panel draw was 74, below the cap of 4,096. Reproduce the chronological baseline from case receipts and the seeds registered above. Each compact receipt records input-dependent settings or traces, runtime and SHA-256 and size for disposable arrays. The working arrays are reproducible under `generated/work_W269/`.

Audit invocations are `replay.py`, `replay_extensions.py peer_gap matched`, `replay_power.py common step_25 step_50 step_100 alternative_source`, `replay_coverage.py step_50 step_100 common alternative_source local_row`, `replay_coverage.py --critical step_100 common alternative_source local_row`, and `replay_equality.py`. The finite no-double permutation fixture first asserted four legal words. Exhaustive enumeration gave three, each with multiplicity two, and the fixture was corrected. The stochastic replay also exposed rounding differences when grouping identical unigram contributions by predecessor. The independent unigram tally now groups by successor marginal directly, which gives identical values on the identical physical target sets.

The [four input pins](../../results/work/W269/inputs.json) identify the two derived Eye files and the two atlas representations. The primary uses the printed atlas table and the derived CSV. Physical replay uses JSON pupils and the archived atlas coordinates and cross-checks the CSV. Only this note, W269 scripts and W269 results were left in the worktree.

## Results

### Registered Eye scores and opening comparison

The published 36 atlas legs mask 363 distinct cells and the opening masks another 216, leaving 448 body cells. The primary score uses 429 canonical and 400 row-local directed pairs. Each number after a slash is the mean transition-minus-unigram log score in natural-log units. Both fitted models withhold the entire named panel.

| Held-out panel | Masked / body cells | Canonical pairs / residual | Row-local pairs / residual | Opening residual, canonical / row-local |
|---|---:|---:|---:|---:|
| E1 | 49 / 98 | 47 / +.026013 | 45 / +.007637 | +.555467 / +.477494 |
| W1 | 79 / 102 | 20 / +.019654 | 17 / +.152369 | +.555467 / +.477494 |
| E2 | 84 / 117 | 30 / **−.076423** | 26 / +.012608 | +.555467 / +.477494 |
| W2 | 24 / 101 | 76 / +.069957 | 73 / +.060986 | +.167355 / +.135805 |
| E3 | 52 / 136 | 82 / +.105395 | 77 / +.106575 | +.210780 / +.150413 |
| W3 | 24 / 123 | 98 / +.045918 | 94 / +.065148 | +.627369 / +.638808 |
| E4 | 75 / 118 | 41 / −.015775 | 38 / **−.054641** | +.629814 / +.562154 |
| W4 | 100 / 119 | 16 / +.057246 | 14 / +.070896 | +.522300 / +.499689 |
| E5 | 92 / 113 | 19 / +.192953 | 16 / +.091041 | +.607817 / +.641964 |

The primary Eye packet had no joint candidate. Among its 199 references, 96 had one, with 84 selecting E4 and 12 selecting E2. Each opening-only score uses 23 canonical and 22 row-local pairs and W2 ranks last in both, with positive gains in both. The known shared openings yield higher gains than the masked interior in every panel and framing. Opening ranks were not tested for significance. No decryption outputs were produced. [Primary receipt](../../results/work/W269/primary.json)

The expected wrong-step panel ranked last in both views in 23/24 plants. Only 15/24 passed the tail, with eight correctly ranked plants missing the tail and one plant missing agreement. There were 3/24 all-common and 1/24 alternative-source false calls. The three all-common calls were W3 with positive joint scores between 1.4479 and 1.4654. The primary definition permits a positive minimum and the selector can be rare in its reference draws. That combination can generate a small tail even when the selected panel predicts better than its unigram. The W269 calibration failed both the power and the all-common limits. [Primary receipt](../../results/work/W269/primary.json)

### Follow-up 1 results

Each cell has 24 positives and 24 in each negative arm. The same target was correctly selected before tail grading in 23/24 fresh positives in every cell. Wrong-target positive calls were zero.

| Reference | Joint score | Correct positive calls | All-common calls | Alternative-source calls |
|---|---|---:|---:|---:|
| Panelwise | Raw | 11 | 1 | 3 |
| Panelwise | Peer gap | 23 | 2 | 3 |
| Row and orientation | Raw | 14 | 0 | 1 |
| Row and orientation | Peer gap | **23** | **0** | **2** |

The specified row-and-orientation peer-gap method met the finite qualification limits. Its 23 successful tail calls retained every selected planted target. In the corresponding raw-score cell nine of the 23 eligible selections missed the tail. [Peer-gap receipt](../../results/work/W269/peer_gap.json)

### Follow-up 2 results

Removing only the canonical row joins kept E2 last at −.039672 and E4 next at −.032445. Matching **successor cells**, with 394 per framing, changed the canonical minimum to E4. The E4 matched residuals were −.057999 and −.059144, with joint peer gap −.119169. E2 rose to +.014802 and +.012996. The successor marginals and both fitted unigram baselines agreed exactly across the two framings on the common target sets. This comparison still used each traversal's own predecessor labels.

The matched calibration recovered 20/24 targets, with four cases missing agreement and zero wrong calls. It called 1/24 all-common and 0/24 alternative-source packets. The qualified Eye test had 47 of 199 reference scores at least as extreme, yielding p = .240 after the full nine-way selector. Each negative arm had three of 24 at least as extreme, for an inclusive .160 in each. The matched result closes the registered excess-score prediction for these settings and these exposures. [Successor-matched receipt](../../results/work/W269/matched.json)

### Follow-up 3 results

Counts are correct-target calls in positive cohorts and any calls in negative cohorts. Each cell has 96 packets. The conditional supplied-law reference used the genuine shared transition law and the realized row-wise cycle memberships supplied by the generator.

| Synthetic law | Row-orientation reference | Supplied-law reference | Target ranked worst in both |
|---|---:|---:|---:|
| All common | 4 | 2 | — |
| Alternative source, common transition | 4 | 3 | — |
| Changed step on 25% of target edges in expectation | 51 | 50 | 55 |
| Changed step on 50% | 73 | 74 | 77 |
| Changed step on 100% | 87 | 87 | 88 |

Both references passed the strong-change qualification. A 50% change was the smallest tested dose clearing 72/96 under either reference. At that dose, the 95% Wilson intervals for observed correct calls were 66.6–83.5% and 67.7–84.4%. At 25% they were 43.2–62.8% and 42.2–61.8%. Tail failures account for four and three of the 77 correctly ranked targets at 50%. The remaining 19 cases had a different or unqualified selector. Under the row-orientation reference at 50%, per-panel recovery ranged from 10/16 to 14/16. E4 geometry recovered 13/16 at that dose. [Common](../../results/work/W269/power_common.json) · [Alternative source](../../results/work/W269/power_alternative_source.json) · [25%](../../results/work/W269/power_step_25.json) · [50%](../../results/work/W269/power_step_50.json) · [100%](../../results/work/W269/power_step_100.json)

### Follow-up 4 results

| Panel | Included cells after masks | Row-local upper bound under arbitrary within-row order | Actual matched pairs | Matched pairs after removing largest row |
|---|---:|---:|---:|---:|
| E1 | 49 | 45 | 45 | 20 |
| W1 | 23 | **19** | 15 | 1 |
| E2 | 33 | 28 | 25 | 12 |
| W2 | 77 | 73 | 73 | 48 |
| E3 | 84 | 78 | 76 | 51 |
| W3 | 99 | 94 | 94 | 69 |
| E4 | 43 | 39 | 38 | 13 |
| W4 | 19 | **15** | 13 | 6 |
| E5 | 21 | **17** | 15 | 6 |

The bounds sum max(k−1,0) per row over the included cells. Within each native row, placing all included cells together attains its bound. W1, W4 and E5 therefore cannot reach 20 eligible row-local pairs in **any** within-row traversal with this mask. E4's largest native row alone accounts for 25 of its 38 matched targets.

| Fresh cohort | Cases | Floor 20 calls | Floor 13 calls |
|---|---:|---:|---:|
| 50% change, correct target | 216 | 111 | 163 |
| 100% change, correct target | 216 | 128 | 187 |
| All common, any call | 72 | 4 | 3 |
| Alternative source with common transitions, any call | 72 | 7 | 4 |
| Change in only one row, correct target | 96 | 57 | 43 |

At floor 13 the fully changed panels W1, W4 and E5 recovered 22, 21 and 22 of 24. This met the specified three-panel extension and both negative limits in synthetic data. At 50% change floor 13 made one wrong-target call. Four formerly eligible panel locations had fewer correct calls under floor 13 in the 100%-change cohort, including W2's decrease from 19/24 to 17/24. The whole-panel score at floor 20 detected the target after a change in just its largest row in 57/96 cases, including 15/16 cases with E4 geometry. Across the localized plants the independent tally placed 2,208 changed edges among 10,624 target-panel in-row steps. This is characteristic of the pooled test under the constructed laws and leaves the physical extent of a possible Eye effect unresolved. [50%](../../results/work/W269/coverage_step_50.json) · [100%](../../results/work/W269/coverage_step_100.json) · [Common](../../results/work/W269/coverage_common.json) · [Alternative source](../../results/work/W269/coverage_alternative_source.json) · [One row](../../results/work/W269/coverage_local_row.json)

### Follow-up 5 results

The stricter same-position equality reference qualified with 23/24 correct calls, 0/24 all-common calls and 2/24 alternative-source calls. It retained E4 as the Eye candidate. Its gap was unchanged and 43 of 199 paired controls were at least as extreme, p = .220. The physical replay found four exact doubles in row-local order despite zero in canonical order, including three outside the first 24 body cells. The most panel and per-row attempts were six and twenty. Both qualified Eye references were ordinary at the fixed threshold. [Dual-equality receipt](../../results/work/W269/dual_equality.json)

### Independent replay

The physical replay rebuilt 3,108 eye cells, 1,036 framed trigrams and all 36 atlas legs. It reconciled every mask, edge list and opening tally. The independent predictor rebuilt 262,818 primary panel/framing scores and recovered all reference selectors and ranks. The largest score discrepancy across all stages was 9.77e-15 nats. [Primary replay](../../results/work/W269/replay.json) · [Peer-gap and matched replay](../../results/work/W269/extension_replay.json)

The stochastic replay independently rescored 192,000 packets, checked 95,520 supplied-law reference packets against their assigned cycle memberships and transition supports, and verified the exact conditional law on 672 tiny legal tapes. The lower-floor replay recomputed 268,800 selector decisions and independently rescored 68,400 packets. This included every strongly changed case at the three previously underexposed panel locations and every negative and single-row case. Its 43 native-row witnesses attained the geometric ceilings. [Exact supplied-law audit](../../results/work/W269/power_replay_step_50.json) · [Lower-floor audit](../../results/work/W269/coverage_replay_step_100.json) · [One-row audit](../../results/work/W269/coverage_replay_local_row.json)

The dual-equality replay independently scored all 14,600 packets and validated 14,294,568 row-local adjacency indicators. Its exhaustive check compared permitted fixed-histogram words and integer weights on 2,232 short input rows, including 72 with multiple feasible repeated-run assignments. It reproduced every Eye and synthetic rank. All 29 disposable arrays were verified against their recorded digests and removed. The 28 compact result files total 1,261,988 bytes. [Dual-equality audit](../../results/work/W269/equality_replay.json)

## Limits

The original signature remains UNCLEAR because both a positive and a negative calibration requirement failed. The qualified successor-matched test rules out an excess score at the specified thresholds for E4 under its paired references. The exposure proof leaves W1, W4 and E5 ungraded at the original floor. The floor-13 result establishes synthetic feasibility under a separate fixed threshold. It supplies no Eye grading at that threshold.

The rings create intentionally strong and interpretable local transitions. Changing their step has no demonstrated relation to the puzzle's cipher. First-order scores can miss smaller or differently directed effects. Calls on single-row changes and on genuine common-process controls illustrate the limits of interpreting any rank as a panel role. The Eye ciphertext was previously exposed in the repository. This is a fixed structural screen with matched controls and no plaintext or key-recovery claim.

The work ended before the nominal hour after the fixed selectors, both qualified Eye references, the exposure ceilings and the single-row counterexample were independently checked. The unresolved hypotheses require a separately qualified predictor, a different protected-region model or additional observations.

## Next

1. Freeze a different predictive model with adequate 13–19-pair power and a null that retains common transition dependence, then qualify all nine placements before opening a new Eye test. Estimated 60–90 minutes.
2. If a separate model yields a credible common candidate, qualify a criterion for detecting a panel-wide effect against single-row plants at the matched row exposures. Estimated 45–60 minutes.

WORK_SUMMARY id=W269 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=35
