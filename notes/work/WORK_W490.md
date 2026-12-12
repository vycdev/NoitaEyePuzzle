# W490 — Price false readings when a search selects its best candidate (Codex worker, GPT-6, 2026-12-12T03:04:43Z–2026-12-12T04:02:54Z UTC)

## Result

The five-gram judge picked the genuine passage only 8 times in 128 size-100 menus and called all 128 all-decoy twins. It fails the selector rule.
The separate published v5 rates imply just 2.1–4.8% genuine among passes at one genuine candidate per hundred. They do not determine the winner.
A stricter cutoff that passed about 3% of individual decoys triggered on 94.6–97.3% of independent searches. Shared prefixes changed that risk sharply.
The corrected cutoff bounds and a separate rounded-score analysis rule out simple repairs under the pooled model. Source-aware controls have information the judge lacks.
These are synthetic source-selection results. No Eye data, stopped holdouts or recovery gate were used.

## Test as fixed before running

2026-12-12T03:05:21Z. [I2249-13](../IDEAS.md), [its check](../check/CHECK_2249.md), the targeted research-map search and [1042](../SALAD_JUDGE_20261105.md) point to single-candidate rates. W326 checks input dependence and W363 language identification under renaming. Here we test winner selection and abstention jointly. No Eye data, stopped holdouts, historical answers, historical regrading or gate.

1. Extract the printed 1,027-cell P and S2/S3 accept counts in each v5 section only. Compute positive predictive value (PPV) for one P per 2, 10, 100 or 1,000 candidates with all others of the indicated class. Use exact counts, check by direct population accounting, locate the 50% and 10% crossings. This is a hypothetical rate transfer from a selected pilot, with no ranking assumption.
2. Separate local experiment. Use W363's pinned K verse sections only (PG5186 EN, PG7000 FI), NFC, lowercase a–z plus äöå in FI, replace other runs with single spaces and strip. Keep runes separate. Fit each language on I–XX using ln[(count(abcde)+0.1)/(count(abcd with successor)+0.1 alphabet_size)]. Average over all 1,023 complete five-grams per 1,027 cells. Draw 100 distinct natural word starts uniformly without replacement from eligible XXI–XXX positions, allowing overlaps, clipping ends. Freeze the linearly interpolated tenth percentile (zero-based index 9.9) and tables before test generation.
3. Seed namespace W490:primary. Independently by language and word order draw 32 distinct eligible starts from XXXI–L the same way. Pool the same 20 runes for empirical word bigrams or trigrams without crossing boundaries. Start or restart with a random word occurrence, use its actual successor to seed trigrams when available, then uniformly sample successor occurrences with multiplicity. Restart on dead ends. Join with spaces and clip like P. Keep even long verbatim draws as generator negatives and audit exact source hits.
4. For each menu generate 100 independent decoys and replace one uniformly chosen slot among the first ten by P in the mixed twin. Uniformly permute the first ten and remaining ninety separately (equivalently exchangeable draw order). Both nested sizes contain P in mixed menus. Hide the position within each size from the judge by separately shuffling each presented list. Blind process receives only language, opaque ticket and strings, scores each list independently and selects the maximum strictly above floor, breaking exact ties by seeded random choice. Commit predictions by digest before reconstructing evaluation labels. Independently replay through counted n-grams, including calibration, ranks and decisions. No claim of adversarial isolation.
5. Per cell report individual P and decoy pass rates, mixed correct/wrong/abstain, all-decoy calls, and selection uplift in false calls over single decoy rate. Bootstrap entire paired menus 10,000 times per cell with replacement for pointwise percentile 95% intervals, keeping nested sizes together. Four primary cells (two languages × two orders), size 10 descriptive. Qualify only at ≥24/32 correct and ≤1/32 all-decoy calls in **every** size-100 cell. Otherwise reject this selector in scope. Replay discrepancies unresolved mean UNCLEAR. No decryptions or human readability labels.

### Follow-up 1 — Could a different floor ever be enough?

Fixed 2026-12-12T03:08:48Z after replay. Every primary null menu fired. Even with the floor removed, first ranks in 100 were only 1, 2, 3 and 2. Test the stronger counterproposal that either tail of the score can isolate the authentic material because decoys concentrate near the centre. Keep the two models and two empirical word laws. Enumerate **all** eligible natural starts in XXXI–L. Draw 200,000 fresh independent decoys per cell under W490:tails. Use a sliding natural score with direct checks and a second implementation on every 1,000th decoy (generation and n-gram scoring). Report score distributions, individual acceptance, predicted menu calls and rank wins for sizes 10, 100, 1,000 assuming independent draws. For a finite-bank check sample decoys without replacement analytically as well as with replacement. These are distribution calculations, separate from the primary.

Give simultaneous 95% upper bounds on natural coverage attainable by **any** one- or two-tail cutoff at population all-decoy call probability ≤1/32, separately for 3 widths × 4 cells. For each of 24 tails let q = 1−(31/32)^(1/m). Find the largest k with Pr[Bin(200000,q)<k] ≤ .05/24. With that confidence the kth extreme sampled score lies inside or at the population q-tail boundary on the non-extreme side. Thus a strict cutoff meeting the budget can accept at most all natural scores at least that extreme (include ties and 1e−10 rounding margin). Give each side the entire error budget in the two-tail bound. If k=0 use coverage 1. A sum below .75 rules out even that optimistic threshold repair under these laws. Replay the binomial inequality by a separate recurrence. These bounds concern the score and independent decoy menus only. [W089](WORK_W089.md) already decomposed exact word-bigram ties. Here the control is empirical sampling and the estimand is menu-level tail risk.

#### Follow-up 1 correction fixed 2026-12-12T03:27:23Z

While writing the proof after the first computation I caught a reversed inequality. The original small k tends to put the kth highest **above** the population quantile, so the first proportions (0.38–3.88% at 100) cannot be used as upper bounds. The [superseded numbers](../../results/work/W490/tails_superseded.json) are retained for audit only. Use the same frozen banks, same 24 comparisons and same decision criterion, changing k to the **smallest** positive integer such that Pr[Bin(200000,q) ≥ k] ≤ .05/24. This correction was made after seeing the original results, so the new calculation is a follow-up. For every cell verify by summing the upper tail from an exact integer-combination mass as well as by lower-tail complement. Also check coverage monotonicity against the original. No recalibration or repeated sampling.

### Follow-up 2 — Calibrate for a search, then change its dependence

Fixed 2026-12-12T03:12:27Z before the large tail banks finished and before any new menus. The primary false-call baseline is saturated. Ask what searching costs when a single decoy passes only about once in 32, and whether pricing independent draws survives correlated proposals. Keep the score, K split and width. This is a new synthetic stress test of cutoffs, with no change to the primary verdict.

Use seed namespace W490:dependence. For each of the four cells generate 512 calibration and 1,024 separate evaluation menus per law, 100 decoy slots each. These sample counts give 16 calibration exceedances and about 32 evaluation exceedances at the target. Draw one independent eligible natural start with replacement per menu index, common across laws. Evaluate all-decoy menus and replace slot zero by P for a mixed twin, with random tie priority independent of the texts. Tally both identity and exact text matches. Use three laws.

- **Pool** uses the primary independent pooled word chain.
- **Branch** continues 100 times independently from a single pooled chain prefix, frozen after the first complete word taking it to at least 770 cells. Keep the active context and restart state. Every marginal still has the pooled law. P is independent of that prefix.
- **Rune** draws all 100 independently conditional on the one rune supplying P, learning empirical word transitions only there. This changes both marginal and dependence. Keep exact source hits and repeat scores. To isolate dependence, independently permute menu rows within each column on evaluation nulls for all three laws, preserving the individual scores exactly. Check the expected regrouped call fraction by multiplying the column non-call proportions. Use 1,000 regroupings per comparison via random subsets of the right sizes.

Compare three strict high cutoffs. The single-candidate and independent-menu rules use the fresh 200,000 pooled scores for the cell, with kth largest k=floor((200000+1)q), q respectively 1/32 and 1−(31/32)^(1/100). The third uses the 16th highest of 512 matched calibration null maxima, fixed before evaluation. Exchangeable ranks give marginal call probability at most 16/513 for a fresh matched null averaged over calibration draws. Report actual conditional rates. Also carry the original floor as a reference. Score without labels and seal before evaluation. Replay sampled lists by independent generation and count scoring, all decisions from score order and threshold counts, and verify column randomization expectations. For all 12 law/cell combinations report individual, all-null and mixed results, including mixed success at the primary floor. Do not select a best policy.

Call amplification substantial if the single-candidate cutoff triggers on over half the pooled null menus in all four cells. Call a change in dependence material at ≥10 percentage points between observed and expected regrouped all-decoy calls, as a descriptive effect. Flag failures to transfer when the independent-menu cutoff exceeds twice its targeted 1/32 on another law, reporting simultaneous binomial tests against 1/32 with Bonferroni over all 12 independent-menu cutoff rates. Keep the earlier ≥75% correct and ≤1/32 null targets as descriptive benchmarks. No cutoff gets retrospective primary credit.

### Follow-up 3 — How much can the pilot alone identify?

Fixed 2026-12-12T03:18:23Z. The local scores give actual ranks, but none are available from the printed v5 rates. For each of the four printed pairs and m = 2, 10, 100, 1,000, bound the chance of a correct top call with exactly one P and m−1 decoys and the false-call probability on m decoys. Use independent passes first, then arbitrary dependence with the same marginals. Allow either ordering of passes and construct endpoints. Include a random ordering of independent passes as an explicit middle case, verified by summing binomial counts. Check the original .75 and 1/32 benchmarks as hypothetical population probabilities. If opposite rankings with identical rates give different conclusions about mixed selections, report non-identification. No new pilot scoring.

### Follow-up 4 — What if the judge knows the source?

Fixed 2026-12-12T03:43:36Z after the FI 3 calibration receipt showed 545 exact source hits among 51,200 Rune decoys. Keep this one copy-prone cell. Compare Pool and Rune, both at 100. Give an oracle every eligible natural start, the exact generator and (Rune only) the common rune in both mixed and all-decoy conditions. Position of P is uniform. Compute the probability d(x) of each distinct eligible natural string x under the generator by summing hidden restart paths, including clipped words. Cross-check against a second recurrence and a tiny finite chain. Compare predicted source-hit counts with the fresh evaluation generator receipts, conditional on the actual rune draws.

Report all-decoy calls of a literal lookup, then the best possible correct-slot probability with no penalty for wrong calls and with null call probability ≤1/32. Under the null each slot has law d. The mixed probability of correct selection of a particular slot has likelihood ratio p(x)/(100 d(x)), where p is the natural mass. Choose the largest ratio, allocating the null budget to menus in descending maximum-ratio order, randomizing at the boundary. In Rune average over rune weights proportional to eligible starts before allocating the shared budget. Independently validate the selection integral by synthetic draws from the collapsed probability masses and exhaustive toy menus. If the oracle reaches .75, exact source overlap alone does not force the local failure. Otherwise even that extra information cannot meet both requirements under this model. This is a theoretical comparison after the observed copies, never an eligible selector or an Eye trial.

### Follow-up 5 — Could a menu-wide decision rescue the same score?

Fixed 2026-12-12T03:50:20Z. The corrected bound covers tails. A search could also examine gaps, ties or an interior band. Test all rules returning at most one slot from all 100 pooled scores when **only** the language, order and binned scores are available. Truncate down to 3, 4 and 5 decimal places in mean nats. These resolutions lose respectively about 1, 0.1 and 0.01 nat in total. Assume a uniformly placed P, the primary uniform-start prior, independent pooled decoys, and null call probability ≤1/32. This is post-primary theory on the same banks.

For each of 12 cells compute exact natural bin probabilities p and simultaneous lower limits L on decoy bin mass d from the existing 200,000 draws. Allocate .05 over all natural-occupied bins in all 12 cells by Bonferroni. At count c>0 use the lower mean μ≤c solving exp(−c log(c/μ)+c−μ) = allocated error, divided by 200,000 (binomial upper-tail Chernoff bound). At zero use zero. For any λ≥0, correct probability is at most λ/(32 × 100) + Σ max(p−λL,0). Minimize via ratio sorting, replay by the fractional knapsack dual and verify the binning independently. A simultaneous upper bound below .75 rules out every such policy at that resolution under this law, including a policy using all score gaps. A higher bound is inconclusive. Keep zero-count bins, and make no full-precision or other-feature claim.

### Follow-up 6 — Validate the source calculation on complete fresh menus

Fixed 2026-12-12T03:54:54Z after the oracle and precision calculations. Check the oracle without collapsing non-source passages into one event. Use FI 3 Pool and Rune, 8,192 new paired menus each, W490:verify, 100 full independent decoy walks conditional on the specified source, natural sampled with replacement. Use the independent offset generator and the exact Follow-up 4 supports. Score uniformly shuffled lists, with a seeded priority for ties. Compare unweighted lookup, highest likelihood ratio and the frozen budgeted likelihood ratio. Assign independent uniforms for partial acceptance at the stored boundary. Seal decisions before recovering the planted slot from a separate seed. Verify the three analytic predictions per law (lookup null calls, unrestricted and budgeted correct slots), plus budgeted null calls, with absolute tolerance .02 in all eight comparisons. Report mixed wrong and no-call counts, exact-text matches and source collisions. This tests the privileged calculation only. It cannot change qualification of the original judge.

## What was run

From the repository root with stock Python 3.9.6, standard library only. The PATH interpreter was `python3`. Reproduce the primary in this order.

```sh
set -eo pipefail
s=scripts/work/W490
g=generated/work_W490
mkdir -p "$g" results/work/W490
printf '*\n' > "$g/.gitignore"
python3 -B "$s/design.py" freeze
python3 -B "$s/design.py" send | python3 -B "$s/judge.py" "$g/table.json" > "$g/blind.jsonl"
python3 -B "$s/design.py" seal
python3 -B "$s/replay.py"
```

[Freeze](../../results/work/W490/freeze.json) includes calibration scores, starts, model and code digests. The sender streams 512 lists with 28,160 candidate presentations through a pipe. The judge has no corpus import, generator or label file. The sender generates no answer file. The evaluator checks the [prediction seal](../../results/work/W490/seal.json) before regenerating labels. The shared seed and source are reproducible, so this is procedural blinding. Freeze took 1.77 s, send and score 36.22 s, replay and bootstrap 39.24 s. The primary replay parses verse line by line, regenerates transitions via source offsets and string keys, uses separate context counters and log differences, and checks every score and winner including the presentation shuffle. Maximum discrepancy 4.45 × 10⁻¹⁶ nats per prediction or less, no decision mismatch.

Continue with the same shell variables. Seeds are named in the protocol, composed with Python Random by the scripts. Binary score arrays use native little-endian doubles here. [Audit and bulk manifest](../../results/work/W490/audit.json) records byte counts and SHA-256 digests. The legacy command reproduces the withdrawn figures solely for the correction check.

```sh
python3 -B "$s/tails.py" generate EN2 FI2 &
pid=$!
python3 -B "$s/tails.py" generate EN3 FI3
wait "$pid"
python3 -B "$s/tails.py" legacy
python3 -B "$s/tails.py" analyze
python3 -B "$s/envelope.py"
python3 -B "$s/dependence.py" EN2 FI2 &
pid=$!
python3 -B "$s/dependence.py" EN3 FI3
wait "$pid"
python3 -B "$s/audit_dependence.py" EN2 FI2
python3 -B "$s/audit_dependence.py" EN3 FI3
python3 -B "$s/oracle.py"
python3 -B "$s/bins.py"
python3 -B "$s/verify.py" generate Pool &
pid=$!
python3 -B "$s/verify.py" generate Rune
wait "$pid"
python3 -B "$s/verify.py" grade Pool
python3 -B "$s/verify.py" grade Rune
python3 -B "$s/check.py"
```

- The two 400,000-draw jobs took 1,006 and 1,002 s in parallel. Every thousandth walk and score were independently reproduced, including RNG state. Tail analysis took about 10 s originally and 7 s corrected. Pilot envelopes took 4.2 s. Initial module-name collisions with W363 and a mixed-key JSON sort error were fixed without changing samples. The later inequality correction is detailed above.
- The dependence study generated 1,843,200 decoys and 12,288 mixed evaluations. The two jobs took 1,302 and 1,595 s in parallel, plus 70 s per audit. Only the score function saw strings for judging. The evaluation arrays store shuffled scores and equality groups. Each cell has separate calibration and evaluation digests checked before label reconstruction. Grade and replay time includes the column regroupings.
- The Finnish oracle and its simulations took 24.2 s. The score-resolution bounds took 13.4 s. The full-string check generated 1,638,400 further decoys. Its timing is given with Follow-up 6. Check and generation stages overlap only where independent, with at most two heavy processes.

## Results

### Pilot precision

Let p and f be the P and decoy pass probabilities. With prevalence 1/m, the fraction genuine among passes is p/[p+(m−1)f]. Equivalently, replicate the printed 32 P trials once and the 32 decoy trials m−1 times. Both calculations agree exactly. [Pilot results](../../results/work/W490/pilot.json) use the printed v5 numerators, avoiding rounded percentages.

|Pilot|P, decoy passes per 32|1/2|1/10|1/100|1/1000|Prevalence for 50% PPV|For 10% PPV|
|---|---|---:|---:|---:|---:|---:|---:|
|A27 S2|30, 14|68.18%|19.23%|2.119%|0.214%|31.82%|4.93%|
|A27 S3|30, 13|69.77%|20.41%|2.278%|0.230%|30.23%|4.59%|
|A30 S2|10, 2|83.33%|35.71%|4.808%|0.498%|16.67%|2.17%|
|A30 S3|10, 2|83.33%|35.71%|4.808%|0.498%|16.67%|2.17%|

I2249-13's proposed crossings are too early. At equal prevalence all four estimates exceed 50%, and at 1 in 10 all exceed 10%. At 1 in 100 the accepted stream is over 95% wrong under every plug-in law. The pilot says nothing about which of several passes would rank highest. Step 1042 stopped without adopting v5. Its S2/S3 source mixture and backoff also differ from this local experiment.

### Blind paired menus

Frozen floors were −1.522664295 EN and −2.015244169 FI. Individual decoy passes below count each all-decoy slot once per size. Each selection column is out of 32. The brackets give pointwise 95% whole-menu bootstrap intervals for percent correct. No list abstained.

|Language and word order|Size|P passes|Individual decoy passes|Correct [percent interval]|Wrong|All-decoy calls|
|---|---:|---:|---:|---:|---:|---:|
|EN 2|10|28|317/320|4 [3.1, 25.0]|28|32|
|EN 2|100|28|3173/3200|1 [0, 9.4]|31|32|
|EN 3|10|28|316/320|7 [9.4, 37.5]|25|32|
|EN 3|100|28|3150/3200|2 [0, 15.6]|30|32|
|FI 2|10|32|320/320|5 [3.1, 28.1]|27|32|
|FI 2|100|32|3199/3200|3 [0, 21.9]|29|32|
|FI 3|10|32|316/320|11 [18.8, 50.0]|21|32|
|FI 3|100|32|3187/3200|2 [0, 15.6]|30|32|

Of 120 natural passages that passed alone, 112 lost to a decoy at size 100. None of the eight rejected natural passages ranked first, so lowering the floor could not have recovered them. At size 100, selection added only 0.84, 1.56, 0.03 and 0.41 percentage points respectively to all-decoy calls over a single decoy. The single-candidate false call rate was already near one. Resampling 32 successes always gives 32, so the degenerate bootstrap interval for null calls cannot establish population certainty.

The [menu audit](../../results/work/W490/menus.json) has natural offsets, all scores and chosen slots in generator order (zero-based). All 128 sets had 100 distinct decoys and none was a verbatim source window. Restarts after initialization totaled 20, 125, 180 and 267, respectively. [Full intervals](../../results/work/W490/primary.json) include rank, abstention and the paired lift. There is no Eye result or selected decryption to read. A generator label measures provenance, with no assumption that every generated phrase is nonsense.

### Follow-up 1 results

[Population and finite-bank calculations](../../results/work/W490/tails.json) cover 37,754 EN and 20,968 FI natural starts. Original-floor natural acceptance was 89.76% and 98.86%. Each row below has 200,000 new pooled decoys. Win percentages integrate over every start using the empirical decoy distribution. The last three columns instead give simultaneous upper bounds on natural **coverage**, even admitting either tail under the 1/32 null constraint.

|Cell|Single decoy pass|Win, 10|Win, 100|Win, 1000|Bound, 10|Bound, 100|Bound, 1000|
|---|---:|---:|---:|---:|---:|---:|---:|
|EN 2|99.113%|20.36%|7.31%|2.88%|12.00%|5.55%|2.559%|
|EN 3|98.156%|17.45%|5.12%|1.69%|7.93%|2.51%|0.785%|
|FI 2|99.971%|21.00%|8.16%|2.34%|9.09%|2.91%|1.317%|
|FI 3|99.557%|16.70%|4.32%|0.78%|3.14%|0.70%|0.120%|

For a passing natural score with g strictly lower decoys among B, win probability is (g/B)^(m−1) with replacement, or C(g,m−1)/C(B,m−1) without. The two averages differed by under 0.004 percentage points. Sliding sums agree with sampled counted scores within 2.2 × 10⁻¹⁴. At most 20 natural-decoy pairs per cell fell within 10⁻¹⁰. Even reversing all those comparisons can shift average wins by at most 999 × 20 / (20,968 × 200,000), under 0.0005 percentage points. Null silence was already below 10⁻¹⁷ at 10 in the plug-in calculation. Across all four banks only FI 3 generated verbatim source hits, 11/200,000. They remain in the distribution.

The corrected k values are 708, 88 and 16 for 10, 100 and 1,000. For the corrected bound, consider every high-score acceptance ray whose population decoy probability is ≤q. These rays nest and scores have finite support, so their union on the support still has probability ≤q. The probability that at least k sampled scores lie in that union is bounded by the binomial upper tail. Otherwise **every** legal cutoff accepts fewer than k sampled scores, hence it must reject the kth highest (or tie and reject it). Every accepted natural score must therefore be at least that high. Reverse scores for the lower ray. Add the two bounds and allow the rounding margin. This covers data-dependent cutoffs within the declared form and needs no continuity assumption. It does not bound arbitrary functions of scores or text.

### Follow-up 2 results

Each count below is out of 1,024 independent evaluation menus per row. “Single” sets a cutoff to admit about one pooled decoy in 32. “Independent” budgets 1/32 for a whole independent pooled menu. “Matched” calibrates on maxima from the same type of menu. The regrouped column is expected null calls as a percentage after independently permuting each column under Single. The last three columns pair **all-decoy calls / correct mixed selections**. Mixed exact-text wins and correct slot counts agreed everywhere.

|Cell|Law|Original correct|Single individual pass|Regrouped|Single|Independent|Matched|
|---|---|---:|---:|---:|---:|---:|---:|
|EN 2|Pool|70|3.23%|96.26%|996 / 70|29 / 19|29 / 19|
|EN 3|Pool|57|3.04%|95.46%|969 / 57|29 / 9|32 / 9|
|FI 2|Pool|76|3.09%|95.69%|979 / 74|22 / 13|28 / 15|
|FI 3|Pool|51|3.09%|95.68%|987 / 51|28 / 4|30 / 4|
|EN 2|Branch|266|3.22%|96.21%|244 / 117|12 / 19|35 / 34|
|EN 3|Branch|242|2.89%|94.66%|223 / 92|2 / 9|19 / 30|
|FI 2|Branch|257|3.02%|95.34%|231 / 122|4 / 13|20 / 28|
|FI 3|Branch|322|3.44%|96.99%|155 / 94|6 / 4|54 / 35|
|EN 2|Rune|45|10.63%|≈100%|687 / 33|265 / 12|17 / 2|
|EN 3|Rune|25|9.68%|≈100%|740 / 19|238 / 8|35 / 5|
|FI 2|Rune|25|12.74%|≈100%|627 / 9|295 / 3|38 / 0|
|FI 3|Rune|11|8.87%|99.99%|621 / 5|183 / 0|24 / 0|

Independent proposals amplify a roughly 3% individual pass rate to 94.6–97.3% per search, clearing the prespecified 50% mark throughout. With shared prefixes, 15.1–23.8% of menus fired. Regrouping the same scores raises expected calls by over 70 percentage points in each Branch cell. The corresponding change exceeds 10 points for all four Rune cells too. Pool stays within one point. Shared prefixes can yield actual duplicates, especially FI 3 (30,904 excess repeats among 102,400 Branch slots). A raw proposal count alone cannot price this search.

The pooled Independent cutoff transfers poorly to Rune. All four Rune call counts exceed 64, with one-sided binomial p ≤ 2.45 × 10⁻⁷⁹ after multiplying by 12, conditional on the frozen cutoffs. The other eight corrected p-values are 1. Matched calibration reduces Rune calls to 17–38, but leaves at most five correct selections. The original floor calls on 1,024/1,024 nulls in ten rows and 1,023/1,024 in the two Branch trigram rows. Even the best observed correct count across these diagnostics was only 322/1,024.

All rates, mixed errors, abstentions, regrouping intervals and conditional tests are recorded in [EN 2](../../results/work/W490/EN2_risk.json), [EN 3](../../results/work/W490/EN3_risk.json), [FI 2](../../results/work/W490/FI2_risk.json) and [FI 3](../../results/work/W490/FI3_risk.json). Independent source-offset replay covered 4,227 strings per cell with maximum error below 5 × 10⁻¹⁶. A separate raw-score tally reproduced all 48 policy outcomes. No single matched calibration is guaranteed to attain its marginal target.

### Follow-up 3 results

[Exact rate envelopes](../../results/work/W490/envelope.json) use a menu of m with one P and n = m−1 decoys. If pass events are independent, correct selection ranges from p(1−f)^n to p. A passing P can rank below every other pass, or above them all, with no change in marginal pass rates. Mixed call probability is 1−(1−p)(1−f)^n. Dividing by this gives precision among mixed calls. Uniform random ordering gives correct probability p[1−(1−f)^m]/(mf), checked by exact averaging of 1/(1+J) over the binomial number J of decoy passes.

At 100, the A27 S2 and S3 correctness ranges start below 10⁻²² and extend to 93.75%. Random ordering gives 2.143% and 2.308%. A30 gives 0.0525%–31.25% and random ordering 4.992% for either class. Thus the printed rates allow both a good and a bad English mixed ranking. They cannot establish 75% Finnish success at the same operating point.

Even allowing arbitrary dependence, correctness lies between max(0,p−nf) and p. The all-decoy call probability lies between f and min(1,mf), compared with 1−(1−f)^m under independence. To attain minimum correctness, cover as much of the passing P event as possible by consecutive decoy intervals of length f on a probability circle, starting at P's left endpoint, and rank P last. The same covering construction maximizes null calls. Identical decoy events minimize null calls. The code checks the coverage construction on 32 equiprobable atoms. Even perfectly correlated passes already exceed 1/32 in all four pilot point estimates. None of these logical bounds treats 32 trials as exact knowledge of future pass rates.

### Follow-up 4 results

[Source oracle](../../results/work/W490/oracle.json). All 20,968 Finnish test windows are distinct. A forward recurrence tracks fresh starts, unfinished initial pairs and live chains. A second calculation works backward from the final clipped word. Sampled relative differences are below 1.2 × 10⁻¹⁵. Both agree with direct enumeration on 89 distinct tiny outputs. Enumerating all 64 three-slot menus on a four-symbol toy law checks the maximum-ratio distribution, including ties.

Under the null, a menu's best ratio equals r if it contains no higher ratio and at least one r. Subtract the probability all 100 fall strictly below r from the probability all fall at or below r. Multiplying each such mass by r gives its contribution to correct picks. Spending the available null probability on the highest ratios first is optimal because any transfer from a higher to a lower ratio can only reduce correct calls.

|FI 3 law|Expected copies in 102,400 decoys given sampled runes|Observed|Null call with literal lookup|Best correct without cutoff|Best correct at ≤1/32 null|
|---|---:|---:|---:|---:|---:|
|Pool|6.39 ± 2.53|6|0.622%|99.994%|99.994%|
|Rune|1,132.04 ± 33.05|1,129|39.067%|94.095%|85.893%|

The ± values are conditional standard deviations. The initial evaluation receipt counts hits anywhere in the test book, while the Rune prediction counts hits in the known rune. Follow-up 6 uses only the exact stipulated support. A second simulation of 100,000 menus per law from the collapsed probability masses agrees within 0.21 percentage points. For Rune the optimal boundary is a ratio of 1.23286214, taking about 80.25% of boundary cases. Pool can afford every lookup hit.

A verbatim quote can therefore be a generated decoy. With the exact source and generator supplied, downweighting passages the generator frequently reproduces can still meet the population targets. This comparison measures information in a known-source experiment. It supplies neither an identification rule for an unknown book nor an adopted readability test.

### Follow-up 5 results

For a fixed bin b, average the probability of choosing a particular slot given that it contains b over slot positions and all other independently sampled decoys. Call the result a(b). It is between zero and one even for a randomized rule that reads every score. With P equally likely at any position, success is Σ p(b)a(b). For an all-decoy menu the call probability is 100 Σ d(b)a(b), because selected slots are mutually exclusive. Thus Σ L(b)a(b) ≤ 1/3200. Multiplying this constraint by λ and bounding remaining terms by their positive parts gives the stated upper bound.

[Computed bounds](../../results/work/W490/bins.json), percentages rounded upward, simultaneous 95% within this analysis across 107,320 bin limits.

|Cell|3 decimals|4 decimals|5 decimals|
|---|---:|---:|---:|
|EN 2|9.50|18.22|41.07|
|EN 3|5.96|13.41|38.87|
|FI 2|7.47|18.11|54.51|
|FI 3|2.72|10.37|53.49|

Greedy allocation of the 1/3200 budget by p/L gives the same relaxed optimum as the dual expression within 3 × 10⁻¹⁴. Direct sums and sliding sums give identical natural bins. Floating-point bin indices match integer division of exact float ratios. The larger upper bounds at fine resolution include sampling uncertainty. At five decimals, 12.2–18.6% of natural mass lies in bins with no sampled decoy and enters the bound for free. This does not show that the extra precision actually helps. Score gaps and nonmonotone policies at these resolutions cannot meet the population targets on the pooled law under these limits. Unrounded scores and other features remain open.

### Follow-up 6 results

Independent generation took 358 s Pool and 333 s Rune in parallel. Both shuffled score selections were sealed before grading (1.3 and 6.1 s). Each row has 8,192 new mixed menus and their all-decoy twins. Unweighted lookup chooses uniformly among exact hits. Correct counts identify the actual planted slot. Equal text counts include another slot reproducing P.

|Law|Rule|Null calls|Correct|Wrong|Abstain|Equal text|
|---|---|---:|---:|---:|---:|---:|
|Pool|Lookup|53|8170|22|0|8170|
|Pool|Rank|53|8192|0|0|8192|
|Pool|Budgeted|53|8192|0|0|8192|
|Rune|Lookup|3273|5978|2214|0|5980|
|Rune|Rank|3273|7713|479|0|7715|
|Rune|Budgeted|245|7045|75|1072|7046|

[Pool](../../results/work/W490/Pool_verify.json) generated 54 source hits and no exact P collisions. [Rune](../../results/work/W490/Rune_verify.json) generated 9,541 in-rune hits and 11 mixed menus with a second copy of P. All eight predictions agree within 0.89 percentage points, inside the fixed two-point tolerance. On Rune, checking that the passage exists would commit to a reading on 39.95% of null menus. Ranking and budgeting by generator probabilities reduced this to 2.99% while recovering 86.00% of planted positions. This confirms the known-source calculation. Reading the exact test book and knowing the generator are central to that comparison.

## Limits

The requested frozen five-gram selector failed both criteria in every primary cell. The verdict grades that selector. The source oracle is an explanatory control with privileged information. Its success cannot authorize use of the local judge or certify unrelated decoders.

The experiment prices synthetic selections from two particular books and word processes. A wrong-key search may produce a different number, dependence pattern and distribution of candidates. Natural starts can overlap, and calibration and evaluation come from different sections of the same book. Bootstrap intervals describe menu sampling within these fixed sources. Pilot PPVs omit pilot estimation and configuration-selection uncertainty. The two 95% follow-up families each have their own correction. No pooled 95% guarantee across the whole note is implied. The primary and follow-up numerical checks are complete. The [final audit](../../results/work/W490/audit.json) also verified the corrected tail probabilities with 50-digit arithmetic and the stored bulk digests. Nothing here determines Eye plaintext or the rate of genuine proposals in an actual search.

## Next

- If a specific decoder becomes the target, run the frozen selector on 1,024 whole synthetic wrong-key searches, retaining within-search dependence. Cost is 1,024 decoder budgets plus about five minutes of scoring for 100 candidates each.
- For a source with several plausible editions, hide the generating edition and estimate the resulting loss against the known-source ceiling. About 30–60 minutes for two available public editions.

WORK_SUMMARY id=W490 verdict=NOTHING readable=no gate=none eye_data=no minutes=58
