# W680 — Does starting with D explain the missing adjacent links? (Codex worker, GPT-6, 2026-12-14 07:17:54–08:07:07 UTC)

## Result

Starting from D did not explain the 78 adjacent links outside West 2 under any of the four tested mechanisms.
Across 8,192 paired trials the medians from D were 117–120. Every central 95% range for D started at 92 or higher.
For both random-reader mechanisms, changing the starting order leaves the entire output distribution unchanged when averaged over banks.
Some individual banks lowered the count, but fixed shuffled decks did that too. Deliberately tying the movement to D could reproduce the deficit.
This leaves other move rules open and gives no plaintext.

## Test as fixed before running

W678 already reports 78. The new prediction concerns **paired simulations**. There is no fresh Eye test, chain scan, fit, decryption or gate. Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for 234899046, W678, adjacent links, gap-one deficit, initial deck, shared_1 and swap1_50 found no such paired comparison. [W678](WORK_W678.md) varied the maps scored on fixed messages. [W672](WORK_W672.md) tried specific literal programs. The October 25 hybrid tests (IDEAS rows shared_1 and swap1_50) compared other features. Here the two scoring decks stay fixed, including in the controls.

* Inputs from [batch 34](IDEA_QUEUE.md#batch-34-2026-12-14t071717z-ranking-job-by-worker-3), `data/derived/messages.json`, independent `data/derived/trigrams.csv`, natural order E1 W1 E2 W2 E3 W3 E4 W4 E5. Independently check all labels, c0 against D9 and D slots 74..82, start 234899046, steps 9 and 82, final 278659395. From identity, advance s by 16807 mod p=2147483647 before swaps i=82 down to 1. D uses floor((i s + floor(p/2))/p), F uses floor((i+1)s/p).
* Reuse `scripts/work/W678/{decks,w678_links}.py` for sample A. Strip c0. Exclude W2, remove **every** prefix equal to W2's at its length, count once per distinct remaining prefix of length at least two. For its last two symbols (a,b), count M[b]=a for each power +1,−1,+2,−2,+3,−3 of D and F, adding all hits even when maps coincide. Independently recount by ordered edge multiplicity and permutation cycles. Require 78 and agreement per power. No boundary links.
* Eight cells, 1,024 independent banks each. PCG64 seeded by [680, phase, mechanism index, language index, replicate], phase 0 primary, mechanisms GAK, position XGAK, shared_1, swap1_50 and languages EN, FI in that order, zero-based. Use fresh text and bank per replicate. From `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt` between Gutenberg markers, uppercase and collapse each run outside A–Z (also ÅÄÖ for FI) to one space, strip ends. Space last. Draw uniform contiguous windows with replacement at c1 lengths. In natural order copy the longest common opening from an earlier panel (first on a tie), redrawing the new window until the next letter differs from all siblings. Verify all 36 prefix lengths.
* For GAK and position XGAK use `scripts/work/W672/replay.py` ranks v at site r=v+1. GAK swaps 0 and r then gathers by [0] and one uniform permutation of 1..82. Position XGAK gathers by [r] and a uniform permutation of the complement independently per site. Emit the new top. For shared_1 follow `scripts/{related_text_models,anomaly_scan}_20261025.cjs`. Uniform ordered distinct readers R, S maps R uniformly injectively into its complement, fill the remaining permutation uniformly. For swap1_50 follow `scripts/near_class_hybrid_20261025.cjs`. Independently for each letter choose identity or a uniform transposition with equal probability, redrawing just the transposition until S(T_a(R)) omits its reader. Emit at the reader then gather by S or S composed with T_a. Same bank throughout a packet.
* For each packet reset before c1 of each panel, c0 external. Encrypt twice with D and with just D[:74] uniformly shuffled, same letters, tags and bank. Check no within-body doubles, forward/inverse agreement, prefix structure, independent recount in both arms. No output rejection. Report D, control and paired Δ=D−control central 95% empirical ranges (inverted CDF at .025 and .975), ordinary medians, signs including ties and means. Test #negative among nonzero Δ against Bin(n,.5), exact upper tail (all ties p=1), Holm across eight. Require adjusted p≤.01, median Δ<0, and 78 inside D's closed interval and strictly below control's in **both** languages for one mechanism. Otherwise no explanation under that prior.
* Sensitivity check, phase 1. Generate 1,024 paired no-double trees with the same shared prefixes. Assign each child uniformly without replacement excluding its parent. Couple via common random proposals. In the avoidance arm with probability 1/3 per edge also forbid every positive-weight link. Require negative median Δ, one-sided sign p≤.01/8, 78 in avoidance's central interval and below ordinary's. This deliberately biased control is outside the mechanism menu. Control failure would require investigation before interpretation.

Only W680 owns this file, `scripts/work/W680/`, `results/work/W680/` and ignored `generated/work_W680/`. The above data and source paths are the experimental allowlist. No edits to the ledger or prior work.

### Follow-up A — replay and symmetry

Fixed after the primary and before the additional checks. Reconstruct the 8,192 trials from the seeds with separate source and action code. Replay both arms through the earlier JavaScript encoders and decoders, checking against W672's own `moves` for the two top emitters. Score from scratch using a trie, recompute every pair digest, and verify all signs, quantiles and Holm decisions. A mismatch suspends interpretation until traced. The historical hybrid module imports `scripts/related_text_models_{words,isomorph}_20261025.cjs` as dependencies.

Investigate whether any effect is possible under the random priors. Derive the group of slot renamings which preserves each prior. Check the conjugated action identity on the first 32 pairs per cell, plus a small exhaustive control. Use **all** primary banks, no new Eye statistic. Compute the exact mean over all 74! matched controls for every identity-slot path. Also average the paired mean over the slot symmetries of each bank law (all slots for the random readers, at least the nonzero nonreaders for the fixed sites). Report the resulting means and Monte Carlo standard errors descriptively, without changing the primary rule. Check small finite cases by full enumeration. Complete conjugation symmetry would prove equality of the two score distributions for arbitrary fixed texts under that law. Partial symmetry alone gives no such conclusion.

### Follow-up B — hold each bank fixed across different texts

Fixed after A. Equality over fresh keys does not say how often one fixed key could systematically lower scores. For each of the eight cells draw 512 fresh banks. Within each, draw **1,024** new packets from the primary text law. Score three starting decks on each packet. Use D, one sham deck per bank (uniformly reorder D[:74] once), and a control with a fresh such reorder per packet. Identical action bank and words across all three. Use PCG64 [680,3,mechanism,language,bank] in order for bank, sham, windows in batches, controls. Validate against scalar encryption, inverse and prefix recount on at least one full packet per bank. Report only aggregates, no bank extraction or parameter search.

For each fixed start within a bank use the same interval and median requirements against the varying control, with sign p≤.01/8 as a fixed descriptive filter. This estimates the rate of passing a finite screen. It gives no proof for an individual bank. Test whether D passes more often than sham by a one-sided exact sign test on discordant bank pairs, Holm across eight. Require adjusted p≤.01 in both languages of a mechanism for a conditional excess. Include rates, paired discordances, between-bank spread of means, and simultaneous 95% upper bounds on pass probability (one-sided Clopper–Pearson with .05/16 for the 16 margins). No change to the primary verdict. This tests heterogeneity and supplies a second matched null.

### Follow-up C — a nonrandom link between the deal and the actions

Fixed before testing these settings. Random banks average over a relation the author could instead have fixed by continuing the same generator. Keep the four mechanisms, same framing and scores. Replace all bank randomness by the rounded stream from the batch seed, continuing just after D. Use W672's exact GAK and position XGAK. For the other two run the historical hybrid key construction from the start, feeding **every** bounded draw with R(n), including the shuffle of the (constant) classes. The first 82 draws already construct D. Keep the resulting actions unchanged in every arm. Reproduce the banks independently.

Use 8,192 new packets per language and mechanism (eight batches as in B, PCG64 [680,4,mechanism,language,batch], no bank or sham draw). Compare D both with the usual fresh uniform reorder of the 74 cards and with D9, the other obvious stopping point with the **same** deal. The latter is a deck intervention, leaving the action stream at draw 83. Require the primary sign, median and interval rule for both languages against both controls with Holm over all 16 comparisons. Confirm scores by scalar checks in every batch. This examines synthetic forward statistics only. Even a passing result would require independent justification of the bank schedule.

### Follow-up D — deliberate avoidance with an invertible bank

Fixed before evaluating this control. The original plant modifies tree transitions directly. Check whether a legal shared shuffle can cause a similar deficit **without** changing the output after encryption. This is a synthetic sensitivity calibration built with knowledge of W678's statistic. No fitting, no new hypothesis test on the Eyes.

Form a circular list of labels by writing D's cycles from their smallest member in decreasing length order. At four fixed strengths preserve a uniformly sampled subset of 0, 28, 55 or 83 list positions and uniformly permute the remainder. Take initial slots in this circular order via D inverse. Read n consecutive sites (n=27,30) from a uniformly random origin with uniformly permuted letter assignments. The common gather advances by 41 positions, a full 83-cycle. The two consecutive read sets are disjoint. With the original list, the small cycle cannot bridge the gap between the long-cycle portions, so the D powers should all be avoided. Verify this for every phase and letter pair. With zero preserved positions the bank is invariant to slot relabelling. The 28/55 intermediates measure the strength needed. No choice of a level after seeing the results.

Use 1,024 fresh packets per strength and language, PCG64 [680,5,strength index,language,replicate] with the primary source law. Reset and re-encrypt from D and its matched shuffle, keeping the movement fixed. Check all inverses, independently replay by the closed form at each clock and count by both previous methods. Use the same rule with Holm over these eight **positive-control** cells only. Expect the full plant to suppress links in both languages and the zero plant not to. Report which strengths, if any, also put 78 in range. A designed positive cannot earn SIGNAL. Check the predicted score scale independently of the simulations by averaging over random assignments, phase and the randomly retained subset.

### Follow-up E — uncertainty in simulated ranges

Fixed after inspecting the primary intervals and before computing their sampling bounds. For each of the 16 primary simulated margins derive a distribution-free **lower** confidence bound for its population 2.5th percentile using the largest order rank r with P(Bin(1024,.025)<r)≤.05/16. Compare the weakest such bound with the known benchmark. Verify the rank by integer binomial sums. This quantifies simulation uncertainty only, without resampling the Eyes or testing a new target statistic. Separately audit B's decision logic on constructed boundary arrays, and regrade all B, C and D decisions from receipts.

### Follow-up F — persistence and reachability of occasional fixed-bank passes

Fixed after B's shared_1 results. For **all** 512 shared_1 banks per language, reconstruct B, check the hashes via a separate clock calculation, and repeat on 1,024 new packets per bank, PCG64 [680,6,2,language,bank], same bank and same fixed sham, fresh varying controls. Use the same filter as B. Ask how often a fixed start passes twice, separately for D and sham. Report paired discordances and the aggregate number of persistent cases for which every initial card is reachable (each cycle must intersect the readers). Check the latter against a direct power walk and the exact prior probability on tiny exhaustive examples. No individual banks retained or tested on the Eyes. Test a D excess of persistent passes by exact one-sided sign test on discordant pairs, Holm over two languages, requiring both ≤.01. This diagnostic uses a mechanism selected from B.

### Follow-up G — can the score even tell the starts apart?

Fixed after the first C comparisons showed a much narrower Δ range for D9. Use only D, F, D9 and the scoring weights. Verify algebraically and on all 83×82 ordered distinct slot pairs that relabelling by D preserves all six D incidences from identity. Decompose the per-edge squared difference of the D and D9 scores into their D and F parts. Compare with the exact expectation under a uniform 74-card reorder, including the cross term. This is a scale diagnostic, with no assumption that edges are independent. For a global ambiguity check, try to distinguish every slot by iterative refinement of its weighted neighbors, initially naming just the nine dealt slots separately. If all slots separate then no alternative ordering fixing the deal gives identical total weight on **every possible pair**. Incompleteness leaves the existence of an alternative unknown. Also state any deterministic support restriction on the already published c1 under the fixed read sites. No decoding or new target test.

### Follow-up G2 — finish the ambiguity check

Refinement in G stopped at 81 classes. Enumerate all remaining within-class assignments and count exactly those preserving the weighted adjacency table, both in slot coordinates and via the original powered maps in label coordinates. Report the ambiguous slots and whether they preserve each of the 12 maps separately. This concerns universal equal-weight aliases only, without selecting a starting order from the Eyes.

### Follow-up H — integrate out the text for shared_1

Fixed after B and the EN repeatability check. Does the unusually broad spread of shared_1 bank means depend on language bigrams? Compute the expectation of the **difference** D minus a fresh reorder over *every* legal book window for each of B's 512 shared_1 banks per language, with branch redraw probabilities included. Use two diagnostic baselines at each edge, independent uniform letters and independent letters with the exact two positional marginals. Report SD of the conditional means and RMS error in predicting them by each baseline, separately in both languages. If the second baseline reduces RMS error below half the SD in both languages, describe single-letter frequencies and slot layout as sufficient to approximate the spread at this tolerance. Otherwise keep dependence important or unresolved. Exhaust a tiny source, check key-level results against sampled averages in aggregate, and report only aggregate diagnostics. No new decision on the Eyes.

### Follow-up I — full predictive intervals without drawing texts

Fixed after H. The shared_1 means spread about 5.5 links across banks, so averaging over 1,024 windows may leave some borderline interval decisions. Use probability-generating functions to sum **all** book-window choices for the continued-stream shared_1 bank at D and D9. Compare the resulting 2.5% and 97.5% quantiles to C and check whether 78 is inside any interval. As a stress test, in each language take the ten strongest *expected* reductions from B's 512 synthetic shared_1 banks separately for D and the fixed sham, ranked by H's integrated difference from the matched control (tie by original index). Report only aggregate ranges of lower endpoints and number of intervals covering the benchmark. This deliberately extreme subset measures sensitivity only. No key retention, target likelihood, Eye conditioning or text recovery. Verify against exhaustive enumeration on a tiny nine-branch source, unit mass and H's independent expected value. Cap at 10 minutes per language and mark unfinished cases UNKNOWN.

## What was run

From the repository root with the preinstalled eyeloop Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1 and Node 24.22.2. No installations. The system `python3` alone lacked NumPy. At most two CPU-heavy processes ran at once. The language jobs in B ran concurrently.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
mkdir -p results/work/W680 generated/work_W680
export TMPDIR="$PWD/generated/work_W680"
dir=scripts/work/W680
python "$dir/benchmark.py" sample
python "$dir/benchmark.py" pairs
python "$dir/verify.py"
python "$dir/symmetry.py"
python "$dir/conditional.py" EN
python "$dir/conditional.py" FI
python "$dir/conditional.py" finish
python "$dir/stream.py"
python "$dir/plant.py"
python "$dir/check.py"
python "$dir/persist.py"
python "$dir/edges.py"
python "$dir/means.py"
python "$dir/distribution.py" EN
python "$dir/distribution.py" FI
```

[Compact receipts](../../results/work/W680/) include source data hashes, both scores and a SHA-256 per primary pair over the nine texts, ordered readers, active alphabet's gather rows, control start and both wires. The two `.cjs` helpers are invoked from Python. All 23 result files together use 766,597 bytes. The largest uses 706,670 bytes. No bulk packet files. The c1 lengths were 98,102,117,101,136,123,118,119,113. Normalized books contained 785,942 and 521,476 characters. All c1 bodies were encrypted including W2. W2 contributes only to exclusion. No boundary or c0→c1 transition was tested.

The primary plus plant took 61.794 s, including 10.045 s for the tree plant. Full historical replay took 87.713 s and the symmetry calculation took 13.565 s. Durations use elapsed seconds inside scripts, UTC stamps use `date -u`.

## Results

### Sample A

The CSV digits recombined as 25a+5b+c match all 1,036 JSON values. Independent multiplicative and quotient/remainder implementations reach 1465118639 after nine draws and 278659395 after 82. Both D9 and D end with **50 80 36 76 63 34 27 77 33**. F differs at the first of those nine slots. The 36 c1 prefix lengths match the October table. With W2 visited first and excluded, the first included edge ends at c3, c25, c25, –, c6, c6, c10, c21, c21 respectively. This leaves **817** edges of 756 distinct ordered types.

| Fixed map | +1 | −1 | +2 | −2 | +3 | −3 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| D | 10 | 6 | 3 | 4 | 7 | 5 | 35 |
| F | 12 | 6 | 5 | 4 | 7 | 9 | 43 |

The W678 event builder on JSON, direct prefix sets and a multiplicity matrix against cycle offsets on CSV give **78**. The scorer retains multiple map hits on a single edge.

### Main comparison

Values are medians [central 95% of individual packets]. Δ uses paired subtraction. Signs are counts for negative / zero / positive. Each line contains 1,024 independent action banks.

| Bank | D | Matched shuffle | Δ | Mean Δ | Signs | Sign p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| GAK EN | 119 [94,146] | 118 [94,145] | 1 [−35,36] | +0.464 | 490/19/515 | .7939 | 1 |
| GAK FI | 119 [93,146] | 119 [92,147] | 0 [−35,38] | +0.089 | 508/17/499 | .4005 | 1 |
| Position XGAK EN | 118 [92,146] | 118 [94,146] | 0 [−36,37] | +0.044 | 503/26/495 | .4123 | 1 |
| Position XGAK FI | 119 [93,145] | 119 [93,147] | −1 [−36,37] | −0.495 | 527/20/477 | .0610 | .4878 |
| shared_1 EN | 118 [92,149] | 118 [91,150] | −1 [−39,42] | −0.582 | 526/19/479 | .0734 | .5136 |
| shared_1 FI | 118 [92,148] | 118 [90,147] | 1 [−41,37] | +0.328 | 483/21/520 | .8849 | 1 |
| swap1_50 EN | 120 [92,145] | 118 [93,146] | 2 [−35,36] | +1.095 | 455/27/542 | .9974 | 1 |
| swap1_50 FI | 117 [93,145] | 118 [93,146] | 0 [−36,36] | −0.378 | 511/23/490 | .2637 | 1 |

**Zero of eight cells passed.** Even before multiplicity correction, the smallest sign p was .0610. The value 78 is below every D interval and every control interval. Shuffling often changes the count substantially for a particular text and bank. The direction is inconsistent.

The deliberate tree plant gave 79 [59,103] versus 119 [94,145], paired median −39 [−56,−24], mean −39.475. All 1,024 differences were negative, exact p=2⁻¹⁰²⁴. The sensitivity rule passed.

### Follow-up A — replay and symmetry

All primary pairs reproduced exactly, covering **16,826,368** emitted labels. The verifier rebuilt the books by token splitting, supplied the actual W672 move builder with equivalent descending swap indices, and passed the resolved reader, permutation and swap choices through the historical JavaScript generators. It reproduced 231 rejected transpositions. The JavaScript encoders and decoders, a trie visited in reverse panel order after W2, and the pair digests all agreed. The check included all prefix lengths, no doubles, quantiles, sign tails (also summed as integers) and Holm decisions.

Two corrections were confined to checking code. The first independent replay wrongly demanded that E4 differ from W3 at the tenth letter. Only E3 shares nine with E4, W3 shares five. The first B startup assertion caught use of E1's copy depth zero instead of W2 exclusion depth two. The verifier was rerun from scratch and B now uses the checked cuts. Neither changed any primary draw, count or rule.

**Why two mechanisms cannot prefer D on average.** Write d for the deck as a slot-to-label map, r for readers and q for a gather row. Rename all slots by g. Replacing d by d∘g⁻¹, r by g(r), and each q by g∘q∘g⁻¹ preserves every emission by induction. With uniformly chosen readers the transformed bank has exactly the same probability. The disjoint images, remaining permutation, activity bits, transpositions and rejection rule all respect this renaming. Any starting deck can be obtained this way. Thus for shared_1 and swap1_50, even with text fixed, the **entire distribution** of the wire is independent of the starting order after averaging over banks. This does not imply equality within a pair.

No doubles and label symmetry make each edge uniform among 83×82 distinct ordered pairs. Of 996 power incidences, six are loops from F's fixed point. Hence the exact expected score for either order is 817×990/(83×82) = **118.840729**. The symmetry check reproduced identical ciphertext multisets for 48 small shared banks across all 24 starts. Conjugation also preserved all emissions on 256 full packets.

GAK and position XGAK fix the top and the short alphabet's sites, so the proof only permits free permutation of the remaining slots. To reduce simulation noise, tabulate the score weight on each pair of initial slots. Replace each pair touching a freely permutable set by its average over that set, excluding equal endpoints. Averaging over slots 0–73 first integrates exactly over matched controls. Then average the two tables over the bank's permitted renamings and sum their difference along the identity-deck path. All 576 paired permutations in a six-slot example agree with the formula. This gives the following descriptive averages across primary banks.

| Mechanism | EN mean Δ ± Monte Carlo SE | FI mean Δ ± Monte Carlo SE |
|---|---:|---:|
| GAK | +0.241 ± 0.151 | −0.025 ± 0.160 |
| Position XGAK | +0.054 ± 0.134 | +0.154 ± 0.160 |
| shared_1, swap1_50 | 0 exactly | 0 exactly |

### Follow-up B — one bank, many texts

There were 4,096 independent banks and 4,194,304 packets, each scored under three starts. The EN and FI jobs ran concurrently for 1,448.69 and 1,469.49 s respectively. The fast path used emitted initial-slot indices and reordered the labels. For shared_1 the site was computed directly as Sᵗ(r). One complete packet per bank was also checked in all three arms against physical encryption, inverse and prefix counts.

Entries are counts out of 512 in each arm. “Sign” means only that the fixed deck beat the per-packet shuffle at p≤.01/8. “Pass” requires all conditions, including 78 in range. Brackets give the middle 95% of bank-specific *mean* differences. The last column gives simultaneous one-sided 95% upper bounds on the chance of passing the finite screen, as percentages.

| Bank | Mean Δ spread for D | Sign D / sham | Pass D / sham | Upper % D / sham |
|---|---:|---:|---:|---:|
| GAK EN | [−2.70,3.23] | 38 / 37 | 0 / 0 | 1.12 / 1.12 |
| GAK FI | [−3.00,3.45] | 39 / 51 | 0 / 0 | 1.12 / 1.12 |
| Position XGAK EN | [−1.16,1.20] | 0 / 0 | 0 / 0 | 1.12 / 1.12 |
| Position XGAK FI | [−1.18,1.13] | 0 / 1 | 0 / 0 | 1.12 / 1.12 |
| shared_1 EN | [−11.63,11.77] | 175 / 167 | 3 / 2 | 2.25 / 1.91 |
| shared_1 FI | [−11.54,11.57] | 151 / 177 | 2 / 1 | 1.91 / 1.54 |
| swap1_50 EN | [−4.82,4.62] | 77 / 69 | 0 / 0 | 1.12 / 1.12 |
| swap1_50 FI | [−4.33,5.08] | 59 / 65 | 0 / 0 | 1.12 / 1.12 |

Each shared_1 comparison had two D-only and one sham-only pass (one joint EN pass, zero joint FI passes). Raw p=.5 each. The other six comparisons had zero discordances. All eight adjusted p=1. A fixed starting order can induce a small consistent change over many texts. Demanding the right magnitude matters, as does using a fixed sham. The pass criterion concerns predictive intervals for a fixed bank. It does not estimate the chance of observing a particular Eye statistic.

### Follow-up C — continuing the original shuffle stream

Across 65,536 new packets (67.45 s), D stayed well above 78. Means below use the same text and actions under each start. The sign tests here concern variation over **texts** under one fixed schedule.

| Bank | D median [95%] | Mean D − shuffled | Mean D − D9 |
|---|---:|---:|---:|
| GAK EN | 119 [93,147] | −0.09 | +0.04 |
| GAK FI | 117 [91,144] | −2.09 | −0.82 |
| Position XGAK EN | 119 [94,147] | +0.10 | −0.10 |
| Position XGAK FI | 119 [94,146] | +0.34 | +0.12 |
| shared_1 EN | 116 [92,143] | −2.27 | +0.95 |
| shared_1 FI | 119 [94,147] | +0.99 | −0.14 |
| swap1_50 EN | 118 [93,145] | −0.67 | +0.71 |
| swap1_50 FI | 118 [93,145] | −0.04 | +0.34 |

Three of 16 sign tests met the Holm cutoff. GAK FI had median changes −2 and −1 against shuffled and D9 respectively (adjusted 2.25×10⁻¹³ and 5.52×10⁻⁸). Shared_1 EN had median −2 against shuffled (9.96×10⁻¹⁶) but **+1** against D9. None passed the interval rule. The corresponding EN and FI top-emitter banks share their stream, with different alphabet lengths. The historical key generator and independent construction agree, including every row and the test containing all ordered letter pairs. [Stream receipt](../../results/work/W680/stream.json) gives all signs, ties, ranges, draw counts and bank hashes.

### Follow-up D — deliberate avoidance via deck movement

The bank uses all 83 sites. With the full order preserved, any consecutive pair of emissions is separated on the circular list by at least 41−29=12 steps in the shorter direction. Removing the small four-cycle leaves at least eight steps between any two long-cycle sites. Two short-cycle sites cannot be that far apart. All 135,207 phase/letter-pair tests exclude the six D incidences. F can still contribute. No post-encryption edits are needed.

| Preserved list positions | EN D median [95%] | FI D median [95%] | Median Δ EN / FI | Pass in both |
|---:|---:|---:|---:|---|
| 0 | 118 [88,150] | 118 [89,150] | −1 / −1 | No |
| 28 | 107 [77,142] | 106 [77,138] | −11 / −12 | Yes |
| 55 | 70 [44,100] | 72 [46,102] | −46 / −45 | Yes |
| 83 | 14 [5,23] | 16 [7,27] | −102 / −100 | No, too low |

All matched controls have lower endpoints ≥87. Adjusted sign p=.270 for both zero controls and ≤1.31×10⁻³² at all nonzero strengths. Fully ordered D counts were zero across every D power as predicted. This is a designed sensitivity result. The gap-one score can detect a coupling engineered around D, and can reject one that avoids too much.

For a separate calculation, condition each pair of list positions on both, one or neither being retained. Average the two endpoint weights over the remaining sample without replacement, then average the resulting matrix over phase and equal or distinct reader indices. Weight by the sampled texts' equal/unequal letter counts. The subset formula agrees with all 1,957 tiny choices. At 55 preserved positions this gives expected D means 71.93 EN and 72.88 FI versus observed 70.94 and 72.81. All eight results and per-power totals are in [plant.json](../../results/work/W680/plant.json). The 8,192-pair check took 94.14 s.

### Follow-up E — uncertainty in the simulations

The 13th order statistic bounds each population lower endpoint from below with simultaneous coverage at least 96.72% across 16 margins, allowing discreteness. The weakest bound is **85** (swap1_50 FI, D). This is a bound on a simulator quantile. No new probability is assigned to the Eyes. The 200 boundary arrays, eight conditional comparisons and all main, continued-stream and planted decisions passed independent checks in 2.063 s.

### Follow-up F — fresh windows under the same bank

The second calculation reconstructed all shared_1 score triples in B byte for byte via permutation cycles and reversed panel traversal, then drew 1,048,576 new packets (290.566 s including replay). D / sham pass counts were 2 / 3 EN and 1 / 0 FI on fresh text. Counts passing **both** rounds were 2 / 2 EN and 1 / 0 FI. The persistent D-only / sham-only counts were 1 / 1 and 1 / 0 respectively. Both adjusted p=1.

Reachability needs every cycle of S to meet a reader. Contract the n prescribed reader-to-nonreader arrows. Completing S now permutes 83−n objects uniformly, n of them marked. Insert the remaining unmarked objects one by one in the cycle representation. None may start a new cycle. The product of the insertion probabilities telescopes to n/(83−n), or 48.21% EN and 56.60% FI. Four small enumerations agree. Direct walks give 261/512 and 272/512 full-support banks. Among persistent cases, 1 / 2 EN and 1 / 0 FI for D / sham had full support. This only shows potential to emit every card across possible messages.

### Follow-ups G and G2 — what the score cannot distinguish

For any emitted initial slots a,b, the condition Dᵉ(D[b])=D[a] is exactly Dᵉ(b)=a. All six D components are therefore **unchanged from identity** on a fixed path through the slots. Identity does not respect the deal. D9 does, and changes only 15 slots from identity. On 6,806 ordered distinct pairs the sums of squared changes D versus D9 are 68 for the D part, 560 for F and 88 for twice the cross product, totaling 716. For a uniform reorder of the 74 slots the expected total is 2,907.02, checked on a five-slot subset by 120 permutations. This helps explain why D9 changes the score less, without assuming independent edges.

There are **exactly six** orders including D that keep the deal and preserve the pooled weight of *every* possible directed edge. Color each dealt slot separately and the rest alike. Any weight-preserving permutation fixing the deal must preserve a slot's color and multiset of neighbor colors and weights at each refinement. The class counts grew 10 → 46 → 81 and stopped. The only nonsingleton class is slots **5, 13, 68**, holding labels **13, 67, 5**. All six permutations pass both full-table and direct powered-map checks. Only identity on the slots preserves every component separately. Equality of a single total on a finite sample is a much weaker condition.

A separate framing limitation is immediate from the already published c1. D puts 66 at site 54. W672's two top emitters here read only sites 1–27 or 1–30 on reset, so they cannot literally emit the known c1 from D under this short rank convention. The simulation reproduces the prefix *tree* while letting the labels vary. No result here rules out other reader conventions.

### Follow-up H — the text distribution matters

For shared_1 the emitted site at clock t depends only on t and the current letter. For each panel, weight raw windows by the conditional frequency of their first uncopied letter. For the second sibling, integrate over the first sibling's distinct draw as well. Use the parent pair at the fork to compute the copied boundary edge. The resulting per-clock joint letter tables sum to 817 across clocks. Multiplying by the slot weight differences integrates over every admissible window and all matched reorders. A 469-tuple enumeration agrees to 1.5×10⁻¹⁵.

| Language | Integrated mean Δ | Between-bank SD | RMS error, independent marginals | RMS error, uniform |
|---|---:|---:|---:|---:|
| EN | −0.243 | 5.563 | 6.298 | 5.173 |
| FI | +0.121 | 5.488 | 3.717 | 4.778 |

The integrated means agree closely with B's sampled −0.262 and +0.112. The independent-marginal errors were 113% and 68% of the respective SDs. Both miss the 50% tolerance. Keeping only positional frequencies loses important adjacency information for predicting an individual bank's mean.

### Follow-up I — full distributions over the two books

For each raw window, accumulate its internal score at the correct clocks. Group windows by first free letter, score and the pair at the next fork. Add the copied boundary link when joining a child, excluding existing sibling letters and renormalizing each draw. Products of score polynomials combine the conditionally independent subtrees. In particular W2 contributes no score, but its window still governs E3 and W3. This integrates the finite text law using floating-point arithmetic.

| Continued shared_1 | Full median [95%] | Sampled in C |
|---|---:|---:|
| EN D | 116 [92,142] | 116 [92,143] |
| EN D9 | 115 [90,142] | 115 [90,141] |
| FI D | 119 [94,146] | 119 [94,147] |
| FI D9 | 119 [93,147] | 119 [93,146] |

Even among the ten most favorable expected reductions for each fixed start, the full intervals included 78 equally often for D and sham. EN had 3/10 each (lower endpoints 73–84 and 72–84). FI had 1/10 each (76–83 and 78–84). These are selected synthetic extremes. They show how occasional passes can persist with no preference for D.

All 44 distributions finished within budget. A tiny nine-panel enumeration of 41,472 weighted tuples agreed to 2.5×10⁻¹⁵ in each probability. The maximum difference from the independent expected scores was below 3.7×10⁻¹². H took 10.908 s, I took 154.350 s EN and 106.497 s FI. G including G2 took 0.138 s.

## Limits

* This is a Tier 1 test of a previously noticed deficit. The intervals refer to supplied synthetic generators and the chosen books. Windows can splice midword or put two spaces together at the copied boundaries. The opening lengths are fixed. Opening letters and later relationships may differ from the Eyes. No claim is made about other sources or the true generator.
* The statistic is conditional on the published decks and counts overlapping powers. Marginal equality under the random-reader priors does not rule out a special fixed bank. The synthetic coupling in follow-up D was chosen to force avoidance, so it supplies no evidence that the author used such a rule.
* The paired trials compared only supplied starts and actions. No Eye decryption or fitted key, no readable candidate to inspect, no gate credit, no new Eye significance test and no W2 chain scan. No caps remain. The puzzle is unsolved.
* Implementation notes beyond the two checker corrections above. A byte vector needed conversion to a list for the planted analytical average. The continued-stream result needed a native scalar for JSON. Both were rerun with unchanged seeds. A boundary-test adapter passed NumPy integers into an exact-integer sum and was corrected to pass ordinary integers as in the main experiment. The summary now also casts both sign counts to native integers. Regrading the pair files reproduced the original results exactly. Timings report successful runs. The primary evidence and thresholds were unchanged.

## Next

No further W680 run recommended. The paired test, fixed-bank controls, direct continuation schedule and fully integrated shared_1 distributions answer the question under the named laws. A wider search for hand-designed couplings could manufacture an effect by construction. A further test would need independent evidence tying a specific move to the undealt order.

WORK_SUMMARY id=W680 verdict=NOTHING readable=no gate=none eye_data=yes minutes=49
