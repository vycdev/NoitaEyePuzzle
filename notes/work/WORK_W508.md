# W508 — Infer reading direction from information loss along native rows (Codex worker, GPT-6, 2026-12-12T06:13:23Z–2026-12-12T06:28:26Z UTC)

## Result

Reverse reading gave declining mean surprisal on both splits, but only two held panels favored it. The exact reversal p-value was .15625.
Masking left six qualifying held rows across three panels. E5 alone supplied most of the held difference.
The full test detected 7 of 24 initial-rarity plants. Even with rarity fixed in the measured frequency tables, it detected only 8 of 24.
The reading direction remains UNCLEAR. The test can detect a much stronger two-ended gradient, and there is no evidence here of a decipherment.

## Test as fixed before running

2026-12-12T06:14:03Z planning checkpoint. Owned paths are this note, scripts/work/W508/ and results/work/W508/. Input allowlist is Batch 24 E, A and LAYOUT plus the assigned brief, rules, conventions, queue, ledger, map, G2298 and W456. I2298-5 is listed unrun. Targeted ledger/map checks for reading direction, row surprisal and 1824 found no duplicate. Step 1824 moved copy components and W456 counted short returns at joins. This tests single-label frequency inside intact row pairs. All-panel openings, mask, lengths and joins are known. The unmeasured prediction is transfer of a declining profile after censoring. This split is internal, with shared frequency data. No margin, seam, fitted key or plaintext claim.

Reconstruct triangles physically, reconcile JSON, CSV and LAYOUT, remove external cell 0. Use the Batch 24 order, 83 ascending body ranks, body 0 = glyph 66. Exclude clocks <24 and union A, half-open. Divide the original full pair of width w into thirds by floor(3(i+.5)/w), zero-based i. Reflect by w−1−i including holes, verify twice. Require ≥3 survivors per third. Panels without rows have undefined scores and no vote (mask coordinates suggest this can happen). Never relax the three positives. Score bits −log2((count+1)/(N+83)) using all other panels' surviving cells, including incomplete rows. Average within third, equally over retained rows within panel, equally over available panels within split.

Choose largest training (1–5) mean first minus last among forward, reverse, even pairs forward/odd reverse, even reverse/odd forward, original pair index from zero, first tie wins. Require strictly descending mean thirds in both splits, ≥3 positive held panels (6–9) and one inclusive upper-tail plus-one p≤.05 for selected held mean difference (one primary contrast). In each of 1,999 draws independently reverse each retained usable sequence with probability .5 in its fixed usable slots, reselect, compare held contrasts unconditionally. Direction reflection moves coordinates, null reversal moves labels. Use 1e−12 bit tie tolerance.

Calibrate first. For each of 24 independent positives cycle true directions in menu order. Randomly designate 21 of 83 labels rare with background weight 1 versus 8, uniform within strata. In each retained row force a random ceil(half) of usable initial-third slots to uniform rare draws. Negative arm chooses a uniform third independently per row instead. Fill other surviving slots at background weights. Reject adjacent equalities within contiguous surviving runs by redrawing the current label. Same geometry, masks, scoring, selection and decision. Use SHA256 big-endian W508|arm|case for Python Random, cases from 0, separate reversal streams. Require ≥18/24 positive calls and ≤2/24 negative calls, report correct directions too. Failed calibration or insufficient support makes the inference UNCLEAR. A calibrated miss gives NOTHING. Replay physical positions, means and null independently and verify exact reversal tails if feasible.

### Follow-up A · exact support and legal joins, fixed 2026-12-12T06:15:37Z

Every retained row is intact. Rebuild directly from physical eye locations, check all 49 packets against independent third scoring and the 1,999 random decisions. Enumerate 2^14 reversals on Eyes, then separately condition on no consecutive doubles anywhere, fixing every unused cell at its observed value. Use the same selection, p threshold, monotonicity and sign gates on both exact references, requiring both for corroboration only. Count how many orientations could pass at all, conditional on observed rows. Check by panel-factorized convolution of independent train and held assignments. Diagnose leverage with held panel deletions (descriptive only, same selector), report per-row contrasts.

### Follow-up B · agreement in sign, fixed 2026-12-12T06:16:59Z

The inspected row contrasts favor reverse in 12 of 14 cases. This is post hoc. Test the maximum positive-row count over four directions, ties abstain, against (i) independent row flips, (ii) one shared flip per represented panel, (iii) independent uniform cyclic rotations of each retained row conditioned jointly within panel on no full-body doubles, (iv) independent uniform within-row permutations conditioned the same way. All preserve per-panel reference counts. Use exact (i,ii), 19,999 draws each (iii,iv), SHA arms rotate and permute with case index. Include the observed arrangement in each Monte Carlo distribution. Adjust for inspecting the primary held score and the pooled effect by taking minimum inclusive marginal tail over three statistics and re-ranking that minimum under each reference (also show Bonferroni). The other two statistics are the original selected held difference and maximum equal-panel pooled difference over the four directions. Require adjusted p≤.05 on the sign count under all four and same winning direction as primary to describe a robust exploratory pattern. No new primary claim. Replay flip sign tails using parity counts and panel contributions, and check random packets for legality and row counts. Report the role of near-zero differences descriptively.

### Follow-up C · separate rarity estimation from power, fixed 2026-12-12T06:18:28Z

The first plant makes rare labels more common in the reference sample and specifies no middle-to-final gradient. E1 also has only eight surviving occurrences in the bottom 21 other-panel labels (ties by rank), short of nine slots needed to rearrange its exact histogram. Use fresh flat synthetic panels with the actual geometry and masks. Draw all body positions after the head independently uniform over 83 ranks excluding the previous one, conditioning on full support and enough surviving bottom-21 occurrences per panel to fill ceil(half) of each retained first third. Use exactly the leave-panel-out frequencies, ties by rank. Move a uniform sample of these rare occurrences to a uniform half (rounded up) of first-third slots, permute remaining usable labels uniformly, reject whole panel permutations with any double. Compare random thirds at matched counts (same number forced per row) and unforced permutations. As a sensitivity check also force the same number of top-21 occurrences in the last third, conditioning supply on both strata for all arms. All masked positions fixed within packet. This preserves reference frequencies exactly.

Use 384 independent packets in 16 batches of 24, cycle directions by case. Record first-batch C separately and aggregate Wilson 95% call intervals. Same 1,999-draw primary rule on each arm. Diagnose each gate and sign, direction selection and effect sizes. Check true-direction held-only power by enumerating the 64 held flips with training and direction supplied. Independently replay the first of each arm per direction and verify all histograms and legal joins. Require original C thresholds per first batch and ≥75% positive and ≤2/24 negative rates overall for sensitivity on each law. This cannot revise the original verdict. Extend the original generative pair to 384 using the same streams to compare with the conditional controls, separating cases 0–23. No added Eye tests.

### Follow-up D · training-only estimates and continuous position, fixed 2026-12-12T06:19:52Z

The primary uses held histograms even when choosing direction. Remove that dependence. For every panel score using only panels 1–5, excluding self. Test (i) identical thirds and gates, (ii) a linear contrast using every retained slot, negative least-squares slope on original fractional centers multiplied by 2/3 (predicted first-to-last third center difference). For (ii) select by slope, require positive slopes on ≥3 held panels and the same descending thirds as (i) under the selected direction. Preserve equal-row and equal-panel weights. Test selected held scores by all row flips, Batch 24 N (999 shuffles of all surviving slots including nonqualifying rows, fixed censored cells and heads, reject doubles), and 1,999 independent per-panel rank permutations fixing 66 over full bodies (preserves shapes, breaks shared label identities, rebuild estimates). SHA arms N and rename. Holm over two metrics within each reference, require all three references and same direction as primary for corroboration only. Verify linear score by a pairwise difference identity and the exact tail by conditioning on each train winner. Reassess sensitivity with 24 fresh original positive and random-third packets with exact row flips for both metrics. For descriptive influence, drop each training panel from dictionaries one at a time without dropping its target rows. No winning subset selection.

### Follow-up E · direct diversity, fixed 2026-12-12T06:21:11Z

The queue's surprisal measures rarity under other panels. A third could instead have lower entropy because its labels concentrate on a subset, without any change in average background frequency. Estimate the probability of equal ranks for a uniformly chosen cell from each of two distinct panels in the same split and same third, first choosing rows uniformly within panel and averaging panel pairs equally. Use rising collision probability as the inverse diversity prediction. Compare final minus initial in four directions, choose on 1–5, evaluate on 6–9, require strictly rising thirds in both splits, ≥3 held panels with positive mean pair contrast, reverse selected, and held p≤.05 under both all row flips and 999 N shuffles (same N packets as D). One separate exploratory statistic, no revision. Check the collision kernel by direct pair enumeration and verify all flip tails with an additive identity.

Use 24 positives cycling directions and 24 negatives. Generate synthetic panels uniformly without adjacent doubles. For retained rows draw from nested random alphabets of size 83, 24 and 6 by reading third (one random permutation per packet). On negatives randomly permute those sizes per row. Use SHA arms diversity and diversity-random. Apply the full diversity shape and sign rule with exact flips (any direction, require true direction on positives), showing sensitivity for this reference alone. This is cross-panel agreement, an entropy proxy only for shared distributions. No claim about word or transition entropy.

### Follow-up F · include partial rows without moving coordinates, fixed 2026-12-12T06:22:12Z

W1 and W4 cannot contribute three surviving thirds. Every nonempty remainder in fact occupies one interval per native pair. Use all intervals of length ≥2. Estimate a linear decline with one intercept per row, fractional positions in the original width, training-only frequencies as D. Within each panel divide the summed negative position-surprisal covariance numerators by summed centered position sums of squares, multiply by 2/3. This downweights short fragments. Reverse sign on the appropriate parities, average panels equally and select one direction on the original five training panels. Require reverse, ≥3/4 positive held, and selected held contrast p≤.05 both under exact independent interval reversals conditional on legal joins and 999 N as in D. No monotonicity claim on missing thirds. Compute by panel products and split factorization, verify via an independent sign distribution and pair differences. Report positional support and separate retained versus added contributions. Calibrate exact legal flips on 24 smooth positives cycling directions and 24 panel-random directions. Generate uniform no-double complete bodies with label weights changing linearly along every row, from weight 1 to 12 on 21 shared common labels and 5 to 1 on the other 62 (SHA arms linear and linear-random). Use original full centers. Count exact-reference calls only, require positive direction recovery and C rates. Exploratory, no override of W508.

### Follow-up G · conditional sensitivity on the exact reversal set, fixed 2026-12-12T06:24:03Z

To quantify how much directional order the observed rows permit, keep their exact unordered orientations, including the middle third. Use two hypothetical independent orientation laws. (1) Each pair puts its more surprising end first with probability q regardless of size. (2) Odds for that orientation equal r raised to the absolute first-minus-last bit difference, so near ties carry little direction. Consider q=.5,.6,.7,.8,.9,.95,1 and r=1,2,4,8,16,64,256,4096,∞. These are models for flips, not generated ciphertexts. Enumerate probability of selecting the true direction, passing every exact gate with that direction, and passing the original Monte Carlo rule with it (integrate the inclusive 1,999-draw binomial threshold). Check the four true directions for equivalence. Give the first q and r reaching .75 correct full calls by solving on [.5,1] and log2 r in [0,1024] only if monotone, otherwise report grid. Verify by independent train/held factorization and compute the Wilson-free exact binomial upper limit on q from the maximum count over directions under law 1, by inverting the inclusive lower tail at .05. This is conditional sensitivity, no extra search for a discovery.

### Follow-up H · upper bounds on sensitivity, fixed 2026-12-12T06:25:31Z

For G's two orientation laws assume a uniform true direction among four, known strength and fixed unordered rows. Compute the best possible probability of both calling and choosing correctly at size .05 against independent fair flips. (i) Require training-only direction choice and held size ≤.05 for every training assignment. (ii) Allow pooled selection and testing. Grant both randomized ties and no shape gates. Under (i) choose the most likely direction in training and spend held rejection mass on its most probable held arrangements. Under (ii) sort by the largest joint probability over directions, spend null mass from the top. Verify with separate even/odd margins on law 1, check bounds against the exact conditional decisions, and report 75% thresholds and grid. The bounds concern orientation information alone, no new Eye test.

## What was run

Run from the repository root in this order. The scripts use standard-library Python only, one thread each. The shell's Python was python3, without NumPy. No installation was needed.

```sh
for step in screen replay agreement power transfer diversity partial conditional bounds
do
    python3 -B "scripts/work/W508/$step.py" || exit 1
done
```

Receipts in results/work/W508/ use the same stems with .json, except replay writes exact.json and screen also writes positive.json and random.json. Measured elapsed seconds in order were 1.36, 4.57, 38.18, 70.38, 16.58, 23.93, 44.69, 4.09 and 7.45. A numerical correction capped a binomial sum exceeding one by 1.3e−14 at one in conditional.py. The thresholds did not change. Seeds are big-endian integers from SHA-256 of W508|arm|case, cases from 0, with -flip appended to the packet arm for the primary reversal generator. The Eye arm is eye, case 0. No cipher outputs or candidate texts were generated.

## Results

### Primary and follow-up A

The two physical reconstructions agreed on all 1,036 triangles. One used corpus.triangles, the other sorted staggered half-column positions into consecutive triples and reversed outer digits on odd triangles. Removing raw 0 in each panel leaves 1,027 cells. Removing 216 opening cells and 363 unique atlas cells leaves 448 for frequency estimates. Just 14 of 43 pairs (323 cells) qualify. All 14 are intact, so reversing surviving labels exactly exchanges outer thirds. The second implementation classified cells by distance from each end, checked reflected means, computed log products of leave-panel-out counts and replayed all 49 packets, including every random tail count.

| Panel | Unmasked | Scored pair indices | Scored cells | Reverse first − last, bits |
|---|---:|---|---:|---:|
| E1 | 49 | 1, 3 | 47 | +.17255 |
| W1 | 23 | — | 0 | — |
| E2 | 33 | 4 | 14 | +.42586 |
| W2 | 77 | 1, 2, 3 | 76 | +.17496 |
| E3 | 84 | 1, 4 | 52 | +.30448 |
| W3 | 99 | 1–4 | 98 | +.22026 |
| E4 | 43 | 1 | 26 | −.12999 |
| W4 | 19 | — | 0 | — |
| E5 | 21 | 4 | 10 | +.75434 |

| Direction, even pair first | Train difference | Held difference | Descending train / held | Held positive |
|---|---:|---:|---|---:|
| Forward | −.26946 | −.28154 | no / no | 1 |
| Reverse | +.26946 | +.28154 | yes / yes | 2 |
| Forward then reverse | −.12898 | −.26250 | no / no | 1 |
| Reverse then forward | +.12898 | +.26250 | no / yes | 2 |

Reverse means in bits were **6.6170, 6.3844, 6.3475** on training panels and **6.4920, 6.4300, 6.2104** on held panels. Of 1,999 reruns 304 matched or exceeded the held difference (p=.1525). The four null selection counts in order were 522, 512, 475, 490. Each direction won 64 of 256 exact training orientations. Ten of 64 held orientations reached the observed value for each selected direction. Thus 2,560/16,384 reached it overall. All arrangements were legal at joins, so the second exact reference coincides with the first. Of 768 significant arrangements only 288 met every gate. The panel product replay agreed.

E5's first and last thirds have three cells each. Dropping E5 from the held average reduces the difference to .04513 bits. Dropping W3 or E4 instead gives .31218 or .48730. W4's longest usable fragment has nine cells, all in the middle and final thirds of pair 4. There was no fourth vote to offset E4.

### Follow-up B

Twelve of 14 row differences favor reverse, including two below .01 bit (E1 pair 1 and W2 pair 3). The four-direction maximum is 12. The other inspected statistics were .28154 held and .27464 pooled. Each entry below gives the raw and three-statistic minimum-p adjusted inclusive tails. Exact parity-count convolution agreed with both flip histograms.

| Reference | Positive rows | Selected held | Best pooled |
|---|---|---|---|
| 16,384 row flips | .02588 / .05078 | .15625 / .27734 | .04321 / .07446 |
| 128 shared panel flips | .07813 / .15625 | .18750 / .31250 | .04688 / .04688 |
| 19,999 legal rotations | .02385 / .06010 | .09925 / .16095 | .05315 / .10145 |
| 19,999 legal permutations | .02560 / .05925 | .11510 / .22990 | .04960 / .09100 |

The row-count result misses every adjusted threshold. The pooled result passes only for shared panel flips. Bonferroni-adjusted row-count tails span .07155–.23438. These comparisons were chosen after inspecting the primary and give no fresh confirmation.

### Follow-up C and primary calibration

The primary selector chose the intended direction in 22/24 positives. Just 7 passed all gates, below 18. Random thirds gave 1/24 calls. The table includes those cases. The conditional experiments used 384 shared background packets from 589 draws. Each row of the table counts full decisions, with a Wilson interval over packets. The held oracle column counts p≤.05 alone, supplying the intended direction and using the exact 64 flips.

| Law | First 24 | All 384 | 95% call rate | Correct selections | Held oracle |
|---|---:|---:|---|---:|---:|
| Original rare initial | 7 | 72 | 15.2–23.0% | 340 | 263 |
| Original random third | 1 | 5 | 0.6–3.0% | — | — |
| Fixed counts, rare initial | 8 | 91 | 19.7–28.2% | 380 | 361 |
| Fixed counts, random third | 0 | 1 | 0.05–1.46% | — | — |
| Fixed counts, unforced | 0 | 4 | 0.4–2.6% | — | — |
| Fixed counts, rare initial and common final | 24 | 383 | 98.5–100% | 384 | 384 |

The fixed-count initial plant produced 354 significant selected contrasts. Requiring three positive held panels left 336, descending training thirds left 159, and descending held thirds left 91. Placing rare labels first leaves no imposed ordering between middle and final. Neither initial-only law passed C in any of 16 batches. The two-ended law passed in every batch. Each arm's first four packets were replayed independently. All conditional rearrangements preserved every panel histogram, censored label and legal join.

### Follow-ups D–F

* **Training-only scores.** Reverse still won both metrics. Training thirds were 6.7126, 6.3733, 6.5305, so the last step rose. Held thirds were 6.5250, 6.5042, 6.2581. The held contrast was +.26692 for thirds (two positive panels) and −.00594 for the slope (one). Holm p-values for flips, N and renaming were .15625/.262/.141 and .5625/.513/.526 respectively. Removing E1 from training counts switched thirds to forward-then-reverse. Removing E3 switched both to reverse-then-forward. Each exact test called 2/24 positives and 0/24 random-third controls. Sensitivity failed.
* **Cross-panel diversity.** Reverse won. Collision percentages were .674, 1.407, 1.140 in training and .867, .130, 1.014 held. Neither profile rose consistently. Two held panels favored the effect. Exact p=.500 and N p=.430. The exact reference recovered 24/24 strong nested-alphabet plants and called 0/24 randomized orders. The kernel replayed every flip by direct third pairs. There is no support here for this shared concentration gradient.
* **Partial rows.** Twenty-nine intervals covered 437 cells in nine panels. Reverse on even pairs and forward on odd pairs won (+.12343 training, +.14744 held, 3/4 positive). All 2²⁹ assignments were legal. Factoring 131,072 training and 4,096 held arrangements gave 40,763,392/536,870,912=.07593, independently verified from boundary constraints. N gave .216. W4 contributed +.33847 while W3 gave −.09599. The smooth-gradient controls recovered 12/24 with 1/24 random-direction calls, below C sensitivity. The new direction does not corroborate the primary.

### Follow-ups G–H

Each law chooses between two orientations of the same observed row. For fixed directions, reversing a row exchanges the ends and keeps the middle fixed. Correcting a wrong row can only improve the true direction's standing against each competitor, strengthen the mean decline and increase the held difference or leave it unchanged. The script checked this on every edge of the orientation set for all gates and found identical success tables after reorienting to each true direction. For exact tail probability p the Monte Carlo decision probability is Pr[Binomial(1999,p)≤99]. Factorization over the two splits matched direct summation.

| q | True direction selected | Full exact success | Full Monte Carlo success | Optimal split | Optimal pooled |
|---:|---:|---:|---:|---:|---:|
| .50 | .250 | .004 | .004 | .013 | .013 |
| .70 | .549 | .074 | .070 | .150 | .214 |
| .80 | .717 | .213 | .203 | .343 | .516 |
| .90 | .875 | .503 | .491 | .637 | .873 |
| .95 | .943 | .725 | .716 | .813 | .977 |

For size .05 conditional on training, only 3.2 of 64 equally probable held states can be accepted, even allowing fractional acceptance. The best held rule accepts the highest-probability states under the training choice. Its power is identical for each choice by reflection, so the best training selector maximizes posterior mass. Pooling instead assigns each orientation to its most probable direction and takes the top .05 of states by that joint mass. Independent binomial sums over even and odd rows reproduced both bounds.

For 75% correct calls the exact and Monte Carlo procedures need q=.9550 and .9566, versus .9325 optimal with the split and .8626 pooled. The one-sided upper limit from 12/14 using the four-way maximum is q=.9740. Under odds weighted by bit difference the corresponding log₂ r thresholds are 20.05, 21.09, 19.16 and 8.93. These conditional numbers describe the cost of the split and the gates. They do not estimate how an author wrote the panels.

## Limits

A score measures shared label frequency. A declining mean can arise from changing rank composition without a physical reading convention. Censoring rules remove known alignments only. Residual dependencies may make independent row reversals optimistic. Other directions, weaker gradients and other representations remain unresolved. No visual margins, seam inference, fitted keys, recovery gate or plaintext tests were involved.

I stopped short of the hour after exhausting the orientation set, legal joins, common panel flips, partial intervals, training-only estimates, direct diversity, matched plants and conditional power bounds. More random reruns cannot supply a missing panel or a new independent row. Changing the scoring rule after these comparisons would need new evidence for validation.

## Next

No further test on the same rows is recommended. If independent native panels become available, reserve them for a fixed direction and profile test with panel-level replication (about 30 minutes once transcribed).

WORK_SUMMARY id=W508 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=15
