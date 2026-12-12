# W524 — Distinguish first-row enrichment from the obligatory head (Codex worker, GPT-6, 2026-12-12 08:46:29–09:09:50 UTC)

## Result
The apparent 3.89-fold excess of 66 in first row pairs falls to 1.01-fold when the nine required heads are removed.
All three remaining early 66s are copies of clock 11 in the same opening. Only one survives the trie collapse, in training.
The held panels put all four retained 66s in later pairs. Sign 64 did go the other way, but the joint test gave p = .7995.
The screen detects forced examples and has limited power for probabilistic preferences. This is no support for the proposed pair of effects. It cannot separate a physical-row effect from an early-clock effect.

## Test as fixed before running

Batch 25 E, native layout and A, in queue order. Rebuild triangles with scripts/corpus.py, check CSV and JSON and independently assign pairs by cumulative physical eye counts divided by three. Raw counts exclude external c0. Also count without body clock 0. For inference remove clock 0 everywhere, retain each distinct body prefix ending at clocks 1 through 23 only in its earliest panel and remove both legs of all 18 A pairs. Freeze these indices before randomization. Pair 0 versus all later pairs, pooled separately on panels 1–5 and 6–9. Use Jeffreys binary rates (hits + 1/2)/(exposure + 1). Select minimum training first/later ratio among the 82 other signs with ≥4 retained training hits, lowest ascending rank on ties. Require training ratio >1 for value 66 and <1 for the selection, held ratio ≥3 for 66 and <1 for selection. One statistic, smaller held natural log of 66 ratio and negative log of selected ratio. Include all null scores even if direction checks fail. Require inclusive plus-one upper p ≤.05 against 1,999 independent within-panel uniform retained multiset permutations rejecting doubles including fixed neighbors. Reselect every time. Undefined exposures or empty menu give no detection. Report margins and attainable extremes by panel.

C uses 24 independent random packets per arm from that same conditional law. For positives choose a shared nuisance sign with ≥4 train and ≥1 held hits maximizing the smaller train/held total then combined count then lowest rank. In each panel move as many 66s forward and nuisance signs back as possible by legal improving first/later swaps, preferring joint improvements then 66, random ties until stuck. Negative arms are unmodified and 66-only (swap 66 forward), also 24 each. Keep all packets including weak insertions. Full decision rule on each, require ≥18 positive and ≤2 detections per negative arm, else UNCLEAR for statistical inference. Use SHA-256 big-endian W524|arm|case seeds, cases from 0, natural panel order. Independent replay of score and layout. Prior I2301-6 marked unrun. Targeted IDEAS and research-map checks found no identical test. Physical seam/fork alignment and G07 seam resets concern boundaries, not this distribution. Existing W520 carrier checks adapted, replacing its full prefix mask. All panels previously public.

### Follow-up 1 fixed before replay

Audit all 1,999 primary permutations independently via direct Fisher–Yates, whole-body neighbor tests, rational scores, row coordinates and longest common prefixes. For C check original draws and every inserted swap, reconstruct every decision from stored tail counts and compare to an independent reference distribution of 19,999 reselections (W524|reference|0). Report sensitivity only, never replace the frozen p. Certify per-sign exposure ceilings by explicit legal swaps. To separate obligatory head, copied opening and A effects, tabulate nested masks and additionally drop all clocks below 24 with A fixed. On that strict mask report exact exposure and rate bounds, no alternative discovery test.

### Follow-up 2 fixed before calculation

Test the strongest counter-hypothesis, that the depletion contributes little beyond enrichment alone. For each of the 42 training-eligible signs bound the smallest inclusive held first-count tail possible under the conditional null given training and even given arbitrary feasible held placements of 66. Prove a lower bound by counting reversible legal first-to-later swaps, then validate the bound against tiny exhaustive cases. If all minima exceed .05, no one-sided held depletion test based on this count alone can reject at .05 under that conditioning, even with no multiplicity penalty. Otherwise report only certified signs. This diagnostic cannot rescue the primary rule. Also test 24 fresh depletion-only packets using the same fixed nuisance 60 and otherwise the same generator and decision (W524|back|case). Threshold ≤2 detections as for other negatives.

### Follow-up 3 fixed before calculation

How large an effect can the full test see? Use the separate 19,999 reference distribution to tabulate rejection cutoffs by held sign multiplicity and held 66 first count. Validate power at the first qualifying 66 count (one train, two held) and maximal 60 depletion. On 24 W524|edge|case fresh packets swap to those exact counts, where feasible, with the original 1,999-null decision. Use 24 paired weaker insertions leaving one held 60 first (same initial packets, separate W524|weak|case random ties and nulls) to locate any exact rate obstruction. Count failed insertions as misses. Threshold 18/24 for a sensitive test in each stratum, no change to C. Independently validate the conditional bound via an exact count of the zero-atom for 64 and 60, and ideally all eligible signs, averaging over permitted 66 placements. Check tiny cases exhaustively. Measure the held probability of reaching two 66 hits without depletion. No additional Eye discovery tests.

### Follow-up 4 fixed before calculation

The primary shuffle can change the earliest representative of a shared edge while later copies are fixed. As a sensitivity check preserve all shared prefixes and their first differing signs exactly, fixing through the longest fork per panel (up to clock 23 inclusive), retaining A and the original score mask. Draw 19,999 conditional packets (W524|fork|0), reselect, tabulate the original score tail and count first 66s under this tighter null. Verify fork lengths directly and replay the probability of zero held 66s by the exact counter. Also test whether the most striking remaining descriptive observation, no internal 64 anywhere in first pairs, is common after selecting from the menu. Tabulate the fraction of primary reference packets and tighter packets with some eligible sign absent from all first pairs and at least 12 total retained copies (64’s count). Diagnostic only, selected after inspection, no promotion or regrading. Independently estimate the per-sign zero probabilities for all eligible signs in the primary reference, with a simultaneous Hoeffding tolerance sqrt(log(2*43/.001)/(2*19999)).

### Follow-up 5 fixed before calculation

Strong C swaps force realized counts. Estimate sensitivity to stochastic positional preferences on the same margins using a conditional exponential tilt. For sign 60 and 66 use weights 3^(first66 − first60) per panel relative to the primary legal shuffle. This gives a threefold odds multiplier per favorable move, distinct from a guaranteed threefold observed ratio. Compare exact null (1,1), head preference alone (3,1), depletion alone (1,1/3), both (3,1/3) and stronger (9,1/9). Draw 50,000 independent complete packets per law by exact per-panel rejection with seed W524|tilt-a-b|0 where a,b are the two integer strengths. Reselect throughout. Tabulate training selection of 60, directional/size pass, reference decision and expected detection averaging the binomial tail over fresh 1,999-null recalibrations at the independent reference probabilities. Estimate the sensitivity to reference Monte Carlo error via simultaneous DKW 99% bands. For the (3,1) law check held hit count frequencies against the exact tilted panel polynomials. Descriptive power only, no C or Eye reclassification. If the reference decision has <75% detection for (3,1/3), report the limited generalization from forced insertions explicitly.

### Follow-up 6 fixed before joint counting

Obtain an exact power calculation for the planted pair. Enumerate joint retained first counts of 66 and 60 under the legal multiset law per panel, convolve in train and held sets, and weight by the same five odds settings. Check the marginal zero counts against the first counter and predictions against sampled packets. Report exact probabilities of (i) enough 66s (≥1 train, ≥2 held), (ii) that event plus zero 60s in all first pairs and (iii) enough 66s and zero 60s held. These bracket the event that the reference rule detects **and** names planted 60, since no training 60 in first pairs guarantees selection by its unique largest total. Use exact enumeration only, no Eye reranking. Include smaller finite brute force controls.

### Follow-up 7 fixed before calculation

Determine which sign margins give any realistic chance of detection. For each eligible held multiplicity 2, 3, 4, 5 or 7, derive the most favorable score ceiling assuming no first occurrences and all 66s first. Compute its inclusive null tail by conditioning on each training selection, counting the held law exactly via joint DP, then averaging over 100,000 fresh independent training shuffles (W524|capacity|0). For each threshold give simultaneous 99% Hoeffding intervals scaled by the range of the conditional probabilities (five contrasts). Bound the chance a new 1,999-draw test passes even at that ceiling. Classify a margin as practically inaccessible if the upper bound is <.01, accessible at the score level if the lower bound is >.99, otherwise unresolved. Multiplicities 0 and 1 already cannot deplete. Check the original reference tails and validate the joint laws by comparison with the independently counted marginals. This diagnoses the prescribed rule without introducing a second Eye rejection criterion.

## What was run

Run from the root with Python 3.9.6, standard library only. Reproduce in this order (at most one process in this command).

```sh
for script in screen replay exposure switch power exact fork tilt joint capacity verify
do
  python3 -B "scripts/work/W524/$script.py" || exit 1
done
```

Receipts use the corresponding names in `results/work/W524/`, except that screen writes counts, eyes, both, negative, head and back, and switch writes bounds. The counts receipt includes all per-panel first/later histograms, masks and menu. No text was generated or judged. The nine public inputs were used only for structural counts and controls. No fitted key work.

- Python Random with big-endian SHA-256 as frozen above. Each stream uses panel order 1–9, rejection by panel, no redraw of accepted panels. The Eye stream is eyes|0 after the W524 prefix. Control stream names match the receipts, with 0–23 case numbers. Each case draws the parent first, then swap tie choices, then nulls. The parent and swaps leave panel histograms fixed, so the null can start from the original retained multiset. No joins across panels. Score comparisons use the minimum of the two positive fold changes before logging, a monotone transformation.
- Primary plus 72 controls took 243 s, depletion-only extension 78 s, near-threshold controls 153 s. In all 145 × 1,999 = 289,855 randomizations for individual decisions. Replay plus reference about 45 s. Exact marginal and joint counts about 15 and 27 s. Fork and reference check about 97 s. These are elapsed script times and overlap. Two implementation checks were corrected during replay. Reciprocal rounding differed by a final bit, so exact rational replay checks floats to relative 1e−15 and integer frequencies and tails exactly. A fork assertion initially checked beyond the frozen clock-23 cap. The corrected comparison truncates both lengths to 24 and reruns the same seeds. Neither changed any primary statistic or rule.

## Results

All 1,036 physical triangles reconcile, including the nine external markers. Each first pair has 78 physical eyes and 26 trigrams, hence body clocks [0,25). Removing the head leaves [1,25). From longest common prefixes with earlier panels, the first available clocks are 1,24,24,2,5,5,9,20,20. A removes 363 distinct cells, all later. The retained first/later exposures are 24/48, 1/22, 1/32, 23/76, 20/83, 20/98, 16/42, 5/18, 5/20. All are positive.

### Counts and primary decision

Each cell gives hits/exposure. The first four rows below progressively isolate the head, copied opening and A. Raw fold changes in the result are unsmoothed for transparency. The decision uses the frozen smoothing.

| Mask | 66 first | 66 later | 64 first | 64 later |
|---|---:|---:|---:|---:|
| Body | 12/225 | 11/802 | 0/225 | 18/802 |
| Without clock 0 | 3/216 | 11/802 | 0/216 | 18/802 |
| Also collapse opening | 1/115 | 11/802 | 0/115 | 18/802 |
| Also mask A | 1/115 | 6/439 | 0/115 | 12/439 |
| Training | 1/69 | 2/261 | 0/69 | 9/261 |
| Held | 0/46 | 4/178 | 0/46 | 3/178 |

The only within-first-pair repeats of 66 occur at E1, W1 and E2 clock 11. Held 66s survive at W3:109, E4:112, W4:32 and E5:104. Training chose value 64 (rank 64) among 42 eligible signs. Its first/later ratio is 0.19699 in training and 0.54407 held. For 66 those ratios are 2.24571 and 0.42317. The smaller held log contrast is −0.85999. There were 1,598/1,999 scores at least that large, giving 1,599/2,000. Only one primary contrast after reselection. Replaying all 1,999 selection/score pairs as a histogram agreed. A fresh reference gave 16,097/19,999 at least as large (plus-one .8049).

### Follow-up 1 and C

For 66 the attainable first counts are 0–3 training and 0–4 held. One and two respectively suffice for the directional/size requirements. The held ratios at 0–4 are .423, 1.632, 3.809, 8.887 and 34.277. For 64 the corresponding first-count extrema are 0–8 and 0–3. One training panel, E2, has two 64s and only one free first position. For 60 the extrema are 0–9 and 0–5. The exposure receipt gives individual legal swap witnesses attaining each marginal bound. The upper bound counts available sites after excluding fixed equal neighbors and enforcing nonadjacency by taking the earliest remaining site repeatedly along each path. The lower bound applies that argument to later sites.

Fixing the whole opening [0,24) leaves only clock 24 per first pair. All nine are different from 66 and 64. Under the strict mask, 66 first-count extrema are 0–2 and 0–4 (ratios 8.73–218.33 and 3.98–322.20). For 64 they are 0–5 and 0–3 (2.30–53.37 and 5.11–250.60). The half-count alone would give apparent threefold 66 enrichment even at zero hits. Depletion becomes impossible for **every** sign. Totals are at most 9 training and 5 held, so even the minimum possible ratios are ≥262/(6×19) and ≥179/(5×11). This is a smoothing and exposure obstruction.

| Intervention | Detections / 24 | Interpretation |
|---|---:|---|
| Both, maximal | 24 | All 3 and 4 retained 66s first, no 60 first, selected 60 each time |
| None | 0 | Shuffled parent |
| Only move 66 forward | 1 | No targeted depletion |
| Only move 60 back (Follow-up 2) | 2 | No targeted enrichment |
| Minimal qualifying 66, absent 60 (Follow-up 3) | 24 | All 24 insertions feasible |
| Same with one held 60 first | 0 | All 24 feasible, held 60 ratio 1.2695 fails direction |

The 96 main and one-effect control decisions all agree with the separate reference. Single-effect swaps can incidentally move other signs. Counts at the negative limit do not certify a population error rate. Sign 60 has the largest training total (10) with five held. Its forced absence makes selection easy. The paired threshold arms use neutral partners other than 60 and 66. Both selected 60 throughout. The corresponding held 66 ratio was 3.809 and with zero 60s its ratio was .346. The strong calibration meets C. A preference that does not force these counts can be harder to detect.

### Follow-ups 2–3, how informative is absence?

Even if the held locations of 66 were supplied, a zero first count for the selected sign would not suffice on its own. Here is a finite bound. In one panel let H and L count free first and later sites before conditioning, r count retained 66s, t count the sign v, B count later free sites next to a fixed v, and M sum the two largest free multiplicities other than v and 66. In any legal arrangement with k first v's, each such v has at least

```
d(k) = L − r − (t−k) − 2t − B − M
```

later swap partners. Exclude all 66s, later v's, neighbors of v's and partners equal to either neighbor at the first site. These exclusions may overlap. Each reverse arrangement has at most (H−k+1)(t−k+1) reverse swaps. Thus legal arrangement counts satisfy N(k)/N(k−1) ≤ (H−k+1)(t−k+1)/(k d(k)) when d(k)>0, interpreted by cross multiplication. Start with 1 and sum cumulative products through min(H,t), then invert to bound the zero probability below. Use the trivial bound zero if any denominator fails. Multiply across independent panels. This also applies after arbitrary feasible fixing of 66 since the exclusions already pay for every 66.

All 42 signs have lower bounds ≥3/28 (minimum at 1). For 64 it is 11/28, for 60 it is 1085/6486. Thus even a one-sign held lower-tail test at .05 is impossible using only this first count. This does not preclude a joint contrast. The switching check passed 36 tiny enumerations (13 nontrivial bounds).

An independent exact count tracks remaining multiplicities, the previous sign and seam identities, withholding the tested sign until the first pair ends. It counts distinct words by multiplying each anonymous transition by the number of eligible signs in its multiplicity class. It agrees with 189 brute-force comparisons. Integrating over 66 locations, the least probable held absence is .218376 (sign 11), with .481209 for 64 and .267426 for 60. One retained 66 per held panel gives a product of four Bernoulli generating polynomials. Probabilities of 0 through 4 first hits are .376658, .418983, .171606, .030723, .002031. Reaching at least two alone has probability .204359. The reference reproduces all 43 zero probabilities within .01023 (simultaneous tolerance .01686).

### Follow-up 4, opening-preserving null

Fixing forks through clock 23 leaves 1,1,1,19,15,19,4,4,4 movable first sites. The held zero-66 probability is .521660 exactly to six decimals, versus 10,420/19,999 sampled. The joint score tail is 17,327/19,999 (plus-one .8664). Among six eligible signs with at least twelve retained copies, at least one never appears first in 5,754/19,999 original and 9,299/19,999 fork-fixed shuffles. Those descriptive frequencies account for the six choices but the twelve-copy cutoff is retrospective.

### Follow-up 7, score ceilings

Given training selection, the two held counts suffice. For each sign v the most favorable reciprocal ratio is 47(2t+1)/179 with t held copies. All 66s first would give 34.28, exceeding this ceiling. I counted full held (66,v) laws conditional on each selection. Panel labels with equal multiplicity and no fixed seam identity are interchangeable. All 26 panel classes gave the same totals and marginal zero counts as the independent recursion. I averaged the conditional tails over 100,000 fresh training selections. The five simultaneous 99% radii use each conditional range times sqrt(log(1000)/200000). This took 200 s.

| Held copies | Signs | Best reciprocal | Estimated upper-tail probability ± radius | Reference hits / 19,999 | Probability fresh test passes at best score |
|---:|---:|---:|---:|---:|---:|
| 0–1 | 11 | ≤.788 | Direction impossible | — | 0 |
| 2 | 7 | 1.313 | .25521 ± .00252 | 5,099 | <10⁻¹²⁹ |
| 3 | 11 | 1.838 | .07139 ± .00069 | 1,340 | .000025–.000065 |
| 4 | 6 | 2.363 | .01961 ± .00056 | 388 | >.99999 |
| 5 | 6 | 2.888 | .01167 ± .00043 | 242 | >.99999 |
| 7 | 1 | 3.939 | .000153 ± .000045 | 4 | >.99999 |

The last column evaluates P(Binomial(1999,p) ≤ 99) at the interval endpoints, given the best score and passing training directions. Decimal recomputation removed rounding near one (<10⁻¹³ change). Only 13 of 42 signs have accessible score ceilings. These are favorable bounds, not detection probabilities averaged over placements. At two held first 66s the maximum for seven copies instead caps at 3.809, still passing the reference (20 hits). With one first copy of the depleted sign, only seven total copies can satisfy direction, and that case gives 5,206 reference hits. Thus the reference decision under the required 66 conditions reduces to zero first hits for a selected sign with ≥4 held copies. Even the best score for 64, with three held copies, would usually fail.

### Follow-ups 5–6, stochastic power

For odds strengths a,b use weight a^x / b^y for x first 66s and y first 60s. Accept each legal shuffled panel with probability a^(x−total66) / b^y. A forward counter tracks anonymous multiplicities, individual signs until their final constraint, and the previous sign. It accumulates the two-count polynomial packed in base 2^bitlength(n!), so coefficients cannot carry. It passed 27 exhaustive small polynomials and reproduced the held totals and both target zero counts from the backward recursion. Weighting panel polynomials and multiplying within each split gives the exact columns below.

| a,b | Exact enough 66 | Exact bounds for naming and detecting 60 | Selected 60 | Reference detects any | Estimated with fresh nulls | Reference uncertainty band |
|---|---:|---:|---:|---:|---:|---:|
| 1,1 | .10149 | .00379–.02875 | .13054 | .01020 | .01022 | .0102–.0136 |
| 3,1 | .48874 | .01862–.14017 | .13044 | .04564 | .04572 | .0456–.0621 |
| 1,3 | .10586 | .03126–.06659 | .46662 | .03570 | .03571 | .0356–.0378 |
| 3,3 | .49915 | .14856–.31550 | .46902 | .16334 | .16339 | .1633–.1733 |
| 9,9 | .89290 | .58892–.76420 | .77152 | .60436 | .60440 | .6043–.6121 |

Enough means ≥1 first 66 in training and ≥2 held. For the reference rule, also having no first 60 anywhere suffices to name and detect it. No first 60 held is necessary for that named detection. These give the bounds. Other columns use 50,000 packets per row (764 s for 250,000). The fresh-null estimate averages binomial pass probabilities at empirical reference tails, with the 99% DKW radius .01151 applied to those tails for the band. The band concerns the reference only. Additional simulation standard errors for proportions are at most .00224. Across 45 panel/law checks the largest absolute deviation in rejection-sampling tries was 2.59 negative-binomial standard deviations. All simulated held 66 count frequencies were within .00362 of exact predictions. Detection under the paired threefold preference is far below 75%. This limits what the forced C success establishes.

## Limits

The fixed prediction fails in the observed direction for held 66. The required calibration passed, so this is a negative screen. It does not exclude weak effects, another sign pair, or an encoder. Conditional shuffling preserves counts, omissions and no doubles, without modeling language or every ciphertext dependency. The earliest-panel convention gives very unequal opening exposure. The held split is a prescribed comparison on previously published data.

## Next

No further test on these nine panels within W524. Every first pair is exactly the same clock interval, so a first-pair indicator and an early-clock indicator are identical on every observation. More randomizations cannot distinguish those explanations, add any retained 66s or change the failed direction. The exact support checks, independent replay, tighter null and power tests exhaust the useful questions for this fixed item before the hour.

WORK_SUMMARY id=W524 verdict=NOTHING readable=no gate=none eye_data=yes minutes=23
