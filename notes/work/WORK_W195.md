# W195 — Check for three rotated copies of one glyph bank (Codex worker, GPT-6.2 Sol, 2026-12-03 22:56:42–23:38:08 UTC)

## Result

The three-bank rotation selected on E1–W3 lost 5.398 nats to separate-bank histograms on E4/W4/E5, with a loss on each panel.
The primary whole-selector tail was .9975 and its sensitivity was 3/24 and 0/24 at the registered Zipf exponents.
A stronger control that preserved each bank's chart across panels also gave no Eye lead. The two intact banks had positive gain in one holdout panel.
Fresh simulations showed a mismatch to several stationary Zipf profiles. Plants with the same rank order and different concentrations could still pass undetected, so the shared-order hypothesis remains unresolved.
The item did not produce text or a recovery result.

## Test as fixed before running

Registered 2026-12-03T22:58:00Z before opening the two Eye files or running a trial. I2147-4 in [GATHER_2147](../gather/GATHER_2147.md#ideas) proposes shared 28-rank frequency profiles. Targeted searches of the idea ledger and research map found the gathered proposal and no completed test of these numeric cyclic alignments. [W146](WORK_W146.md) provides the body convention, repeat-free sampling code and frequency controls. Its pooled dispersion and panel heterogeneity tests did not compare training-selected bank rotations on held-out panels. The panels have been used in prior research. The prediction here is the held-out gain of the specified alignment selector.

Use the canonical numeric labels from `data/derived/trigrams.csv`, cross-checked against the saved rows and values in `data/derived/messages.json`. Read E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop the leading frame trigram and retain zero-based body cells [24, end), with the preceding body glyph used only to protect the join in the plants. Banks are [0,28), [28,56) and [56,83). Each panel's bank tape and 83 within-bank counts are sufficient for the Eye screen. Train on the first six panels and hold out the last three. Score counts only.

Anchor bank 1 at source ranks 0–27. In bank 2 at offset `s2`, physical glyph 28 starts at source rank `s2` and subsequent glyphs advance modulo 28. In bank 3 at offset `s3`, start the complete 28-rank cycle at `s3`, remove source rank `omit`, and zip the 27 remaining ranks to physical glyphs 56–82 in order. Enumerate `(s2,s3,omit)` in ascending tuple order, with all coordinates in 0–27. The 21,952 tuples give 21,168 distinct maps because starts `omit` and `(omit+1)%28` give the same shortened sequence. The selector keeps the first maximum. Retain every winning coordinate value, including exact mapping aliases, and report when offsets or omission are ambiguous. Treat score differences within 1e-10 natural-log units as floating ties and check near-maxima by exact likelihood products in the independent replay.

For each setting pool the aligned training counts into one 28-rank histogram and add one at every rank. Condition the resulting law on the ranks each bank contains. Maximize the joint conditional training log likelihood with that fixed add-one estimator. Score the three held-out panels in natural-log units against separate add-one histograms estimated on the same six training panels for each bank. Report their gains and their sum. The sensitivity arm fixes both offsets at zero and retunes only the omitted rank on training. It uses the same held-out denominator. Report the aligned-minus-unaligned difference descriptively.

Make 399 controls per packet. Independently permute rank identities within each physical bank separately for each panel, with the bank tape fixed. The same relabeling can be applied to the protected predecessor to preserve the no-double join. The suffix equality pattern, each panel's count multiset within each bank, and the complete bank tape are invariant. Rerun the whole 21,952-tuple selector and re-estimate the bank-specific baseline for every control. The menu-adjusted inclusive upper tail is (1 + controls whose selected held-out gain is within 1e-10 nat of or above observed) / 400. A call requires this tail at most .05, a pooled gain greater than 1e-10 nat, and gains greater than 1e-10 nat in at least two of E4/W4/E5. This is the single primary Eye decision.

Calibrate on 48 protected-source plants, 24 at each Zipf exponent .5 and 1, plus 48 independent-bank plants, 24 at each exponent. Every case keeps the Eye panel lengths, bank tapes and preceding body glyphs. A shared case randomly orders the 28 weights proportional to rank^-exponent, draws the two offsets and omitted anchored rank independently uniformly, then conditions the weights on the ranks available in each bank. In independent-bank cases each bank instead draws its own stable, independently shuffled Zipf profile of that bank's size. Sample exact categorical paths conditional on no adjacent equal glyphs within panels and at the protected join, equivalent to drawing then rejecting illegal paths. Use the same fit, holdout and 399 controls for every case. The selector sees counts without answers. Qualifying calibration requires at least 18/24 calls at each exponent and at most 2/48 independent-bank calls. Report the weakest powered source contrast by exponent and total variation from uniform, and separately count exact omissions and exact alignment maps, unique or tied. Omission identification qualifies at an exponent only with at least 18/24 cases both called and uniquely correct on the omission. A statistically qualifying Eye result with failed calibration is UNCLEAR. A negative result with failed calibration cannot exclude the corresponding alternative.

Use NumPy PCG64 with seed namespace `19520261203`, stages 1 (Eye controls), 2 (shared source), 3 (independent source) and 4 (plant controls, unique case indices 0–95). Use aggregated bank count arrays for the full null menu. Replay every bank-3 map with an independent complete-ring list, reconstruct the physical Eye count table independently, then re-enumerate the Eye maximum and null maxima at zero-based indices 0, 17, 53, 97, 131, 173, 211, 263, 317 and 398 by literal count tables. Check the predictive gains and inclusive tail independently. Limit the screen and follow-ups to a combined 2,400 CPU seconds across at most two heavy processes. Incomplete searches are UNKNOWN.

### Follow-up 1 — Preserve each bank's chart across panels

Registered 2026-12-03T23:02:27Z after the negative Eye gain and before these controls. The primary panelwise null removes stable rank effects as well as cyclic alignment. Test the sharper independent-chart null using 399 independent rank permutations in each bank, with each permutation applied globally to all nine panels of that bank. Every within-bank cross-panel count association and glyph equality survives. Repeat the same selector, baselines, statistic, tail and split rule. Use stage 5 for the Eye controls and stage 6 for the 96 original calibration packets replayed from stages 2–3. The pairing measures the effect of replacing the null on the same draws. For a secondary Eye lead require tail at most .025, both gain conditions and the same calibration thresholds evaluated at .025. Report the .05 screen rates for direct comparison to the primary calibration. Run the literal physical audit of all predictive scores and the same ten preselected chart-null maxima. Also report the held-out gains with the planted alignment supplied for the shared cases, using the original estimator and denominator, to distinguish selection failure from weak prediction even at the true map. Pair the cases by their fixed seeds and independently verify the supplied-map gains with literal tables. Follow-up cap is 300 CPU seconds within the combined cap.

### Follow-up 2 — Correct the missing rank's exposure and measure dose response

Registered 2026-12-03T23:04:38Z before these fresh plants. The primary estimator adds the same pseudocount to a rank observed in only two banks as to ranks observed in all three. Test whether explicitly accounting for the difference improves detection and identifies the omitted rank. For each of the same 21,952 settings let `h` be the aligned training count of the omitted rank and `n12` and `n3` be the training sizes in banks 1–2 and bank 3. Use a uniform Dirichlet prior on the 28 source probabilities. Write the omitted mass as `t` and the other 27 probabilities as `(1-t)q`. Before observing data, `t` has the Beta(1,27) law independent of the uniform Dirichlet vector `q`. The two posterior count factors are Beta(`h+1,n12-h+27`) and Dirichlet(`c[r]+1` for the non-omitted ranks). Select the first maximum of the integrated training likelihood, then score held-out panels using the posterior mean in each bank and the original add-one bank-specific denominator. The likelihood works conditional on bank availability and treats the repeat guard through simulated paths and the chart null, as in the original screen.

Use the same Eye bank geometry for fresh synthetic cases only. For each of the Zipf exponents .25, .5, .75, 1, 1.25 and 1.5, generate 48 shared rotated cases. Generate 48 stable independent-bank cases at each of .5, 1 and 1.5. Generate 48 more at exponent 1 with one common weight multiset and one omitted rank, but independent arbitrary glyph-to-rank permutations of those banks. This last cohort keeps common frequencies and tests specificity to cyclic order. Use seed stages 7 (rotated), 8 (independent), 9 (arbitrary shared), 10 (global chart controls), and sequential case numbers 0–479. Run both selectors on the same raw packet and 399 controls, including each selector's own training fit, with the .05 tail, positive pooled gain and two positive panels rule. At an exponent call a selector powered if at least 36/48 rotated cases pass and it gives at most 2/48 false calls in each of the four negative cohorts. Claim omitted-rank identification only at 36/48 joint calls and uniquely correct omissions. Report the paired direction of any changes and every completed dose. Check the marginal likelihood against exact factorial products and the held-out probabilities against separate normalized bank tables. Audit the selected map, held-out gains and chart-tail decisions on preselected cases 0, 48, 96, 144, 192, 240, 288, 336, 384 and 432. Use a 1,250 CPU-second cap including the dose grid and its audit, within the combined cap.

### Follow-up 3 — Omitted-rank accuracy with two candidate maps supplied

Registered 2026-12-03T23:09:18Z before these oracle calculations. Measure whether even an estimator given the source weights, the first two charts and all but one third-bank assignment has enough evidence to identify the omission. Pair adjacent source ranks as (0,1), (2,3) through (26,27). For each pair, start with any cyclic chart missing the lower rank. Replacing the occurrence of the upper rank by the lower rank produces a legal chart missing the upper rank, and the substitution is reversible. The oracle tells the estimator this pair of possibilities. The two charts differ at one physical glyph. Under fixed bank tapes and conditioning on no doubles, the likelihood ratio consequently depends only on how often that glyph occurs. Only third-bank runs affect its count distribution. The conditional law factors across such runs, with the original protected predecessor used when a panel begins in bank 3 and the predecessor is also in bank 3.

For each exponent .25, .5, .75, 1, 1.25 and 1.5 draw 512 source orders and independent uniformly chosen adjacent pairs from stage 11. Given a pair, draw its joint chart orientation with probability proportional to the sum of its two raw-offset multiplicities. For each chart use multiplicity two if its first rank is the successor of its omission and one otherwise. These weights reproduce the original 28-offset prior and give the conditional prior odds within each pair. Calculate the exact count distributions by a last-glyph and count recurrence, normalized separately in each admissible run and convolved across the packet. For one, two, four and eight independent packets with the same unknown chart, convolve the corresponding distributions and compute the optimal probability of choosing the true omission by summing the larger prior-weighted probability over each count. This gives an upper bound on average omitted-rank accuracy for any method under the declared plant law, including a method that sees the entire guarded path. A simultaneous one-sided 95% Hoeffding upper bound below .75 at a given dose and exposure qualifies a low-information conclusion. Report all means and bounds. An upper bound at or above .75 leaves that conclusion unresolved. Audit the chart-pair bijections and multiplicities exhaustively, the count recurrence by tiny path enumeration, and the first case per exponent by independent roots-of-unity evaluation of the counting polynomial. This follow-up uses Eye bank tapes and protection geometry only. Cap it at 300 CPU seconds within the combined cap.

**Follow-up 3b, exact prior average.** Registered 2026-12-03T23:14:45Z after discovering that none of the 177 third-bank runs uses a protected predecessor from that bank. The count law then depends only on the two alternative weights and the multiset of the remaining 26 weights. Eliminate sampling uncertainty by enumerating all 378 pairs of Zipf weights at every dose. For each pair average the oracle accuracies with priors 1/2, 1/3 and 2/3 using masses 50/56, 3/56 and 3/56 from the raw chart multiplicities. Apply the same four packet exposures. An exhaustive prior mean below .75 certifies the same low-information conclusion to numerical tolerance of 1e-10. Verify the 27-state chart prior, independently aggregate all means through the weighted total variation identity, and replay the counting polynomial at roots of unity for the first, middle and last weight pairs. Allow 30 additional CPU seconds within the combined cap.

### Follow-up 4 — Test the two intact banks alone

Registered 2026-12-03T23:11:54Z before the nested Eye score. Check whether the third bank or its missing-rank search hides evidence for a shared rotation between the two 28-glyph banks. Keep the same panels, body trim, histogram estimator, baseline and positive-gain rules. Count only labels 0–55 and select the lexicographically first training maximum of the 28 offsets between these banks. Compare to the fixed zero offset descriptively. Use 399 independent complete-chart nulls with seed stage 13 for the Eyes. Reuse Follow-up 2's synthetic packets and their stage-10 chart permutations on just the first two banks, to compare 28-offset and full-menu power on the same cases. Retain all training ties. For a secondary Eye lead require tail at most .05/3, the same replication rule, at least 36/48 calls at both .5 and 1 and at most 2/48 false calls in each of Follow-up 2's negative cohorts at that cutoff. Report the .05 rates as well for direct comparison. Replay the Eye and all its null selectors by scalar count tables and verify the full rank. Independently replay the synthetic cutoffs and preselected cases 0, 48, 96, 144, 192, 240, 288, 336, 384 and 432. Use a 100 CPU-second cap including replay within the combined cap.

### Follow-up 5 — Keep the frequency order while varying its shape

Registered 2026-12-03T23:16:05Z before these synthetic cases. The histogram model pools probabilities. A disk could preserve frequency order even if the strength of the Zipf profile varies between banks or panels. Keep one source order and legal fixed maps in every shared case. Over 48 paired draws per condition, let the train and holdout exponents (bank order) be (1,1,1) and (1,1,1), (1,1,1) and (.5,.5,.5), (1,1,1) and (1.5,1.5,1.5), (.5,1,1.5) and (.5,1,1.5), or (.5,1,1.5) and (1.5,1,.5). The ranks have the same ordering in all panels and banks. For two matched controls use independent arbitrary charts with a common rank-weight inventory and one missing rank, with the stationary and last exponent schedules. Use common random numbers within shared conditions (stage 14) and within matched controls (stage 16), and the same 399 global-chart draws by case number (stage 15). Use the original count estimator, menus and .05 rule. Power requires at least 36/48 calls with at most 2/48 calls in each of the two decoy arms, and a material power loss is at least 12 fewer calls than in the paired stationary condition. Report paired gains and detection differences. Independently regenerate the cases and recheck all gains and the first case's whole reference in each condition. This follow-up uses only the fixed bank tapes and protection geometry, and has a 500 CPU-second cap including replay within the combined cap.

### Follow-up 6 — Check the negative gain against fresh rotated sources

Registered 2026-12-03T23:20:37Z after the negative Eye gain and before these fresh draws. The original upper-tail null tests for evidence in favor of alignment. It does not test whether a specific planted source prior would produce a held-out gain as poor as the observed one. Retain the already observed −5.397811196151887 nat gain and original 21,952-setting selector. For each of the six declared exponents .25, .5, .75, 1, 1.25 and 1.5 generate 1,023 fresh shared rotated packets with stage 17, case index 1,023 times the exponent's zero-based index plus the within-cohort index. Use the same bank tapes and guarded generator. Compute the inclusive lower tail (1 + simulated gains no more than 1e-10 nat above observed)/1,024 and Bonferroni-adjust the six tails. A complete cohort at adjusted tail at most .05 supplies evidence of mismatch to that specified planted prior. It gives no general family exclusion and does not change the original upper-tail decision. Independently regenerate and select all simulated lower-tail hits, the four points nearest the threshold and a sample every 64 cases within each cohort. Verify the adjusted tails from the complete score arrays. Use a 220 CPU-second cap including replay within the combined cap.

### Follow-up 7 — Test whether ranks alone survive concentration changes

Registered 2026-12-03T23:29:32Z after the stress results and before these fresh draws. Convert each bank's pooled training counts to centered within-bank midranks and divide by their Euclidean norm, using a zero vector for a flat count table. For each of the same 21,952 settings, add the three pairwise cross-products over shared ranks of aligned banks, with no contribution from an unavailable rank. Keep the first training maximum, retaining ties. For each held-out bank in each panel, predict its rank order using the mean aligned training rank among the other banks where present. Center and normalize that prediction within the bank, compare it to its centered normalized held-out midranks by dot product, and sum the three bank dot products to score a panel. A call requires positive total score, at least two positive panels and a .05 adjusted inclusive tail under 399 global-chart permutations with a complete refit. This synthetic follow-up uses no Eye rank counts.

Use the stationary, weaker-holdout and unequal-stable-bank schedules from Follow-up 5, plus one corresponding independently scrambled chart control for each. Draw 24 new cases per schedule using paired streams at stages 18 (shared), 19 (scrambled) and 20 (controls). Count power for each positive cohort at 18/24, with specificity required at at most 1/24 in each negative cohort. Report omissions and map identification separately. Replay all selected held-out scores, the first case's training maximum and all of the first case's null maxima and scores in each cohort using direct rank alignment. Use a 265 CPU-second cap including audit within the combined cap.

**Follow-up 7b, protect the boundary identities in the null.** Registered 2026-12-03T23:34:17Z after the rank-only decoys gave 2, 1 and 2 calls. There are three joins where the protected predecessor could equal a first-suffix glyph because both are in the same bank. Repeat the rank-only null on the same 144 packets, drawing at stage 21. Fix the protected glyphs 1 and 11 in bank 1 and 49 in bank 2 in every global relabeling, and permute the remaining glyphs independently within each bank. This subgroup respects the fixed physical predecessor identities even when a protected join affects the conditional path law. Keep the same thresholds and report paired changes in decisions. Audit all selected scores and the first stationary positive case and first case of each of the three negative schedules against the direct selector on their complete null menus. Use a 142 CPU-second cap including replay within the combined cap.

## What was run

Run from the repository root using the existing `~/eyeloop/venv/bin/python -B` (Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1), with `OPENBLAS_NUM_THREADS=1`. All script paths below are under `scripts/work/W195/`. The CSV adapter and guarded sampler reuse W146. The independent physical audit reconstructs base-5 values from paired rows and verifies the CSV. These routes leave the derived files intact. At most two compute processes ran concurrently.

| Script | Invocation |
|---|---|
| `screen.py` | `eye`, `calibrate --cpu-cap 1900`, `chart-eye`, `chart-calibrate --cpu-cap 300` |
| `audit.py` | `synthetic`, `eye`, `chart-eye` |
| `plant_audit.py` | `primary`, `dose` |
| `dose.py` | `--cpu-cap 1125` |
| `omission_oracle.py` | `--cpu-cap 300`, then `--exact --cpu-cap 30` |
| `intact_pair.py` | `run --cpu-cap 70`, then `audit` |
| `order_stress.py` | `run --cpu-cap 405`, then `audit` |
| `prior_check.py` | `run --cpu-cap 160`, `resume --cpu-cap 37`, then `audit` |
| `rank_order.py` | `run --cpu-cap 199`, `audit --cpu-cap 64`, `pinned-run --cpu-cap 110`, `pinned-audit --cpu-cap 32` |

The initial omission-oracle audit compared the trimmed coefficient vector to a padded FFT vector and stopped on the shape mismatch. Zero-padding the impossible trailing counts let the same calculation complete. The cap, model, prior, and decision rule stayed as registered.

At 2026-12-03T23:26:37Z, the lower-tail job had completed the first three cohorts and 704/1,023 at exponent 1 within its first process slice. The continuation uses the unrun seeds and the same conditional inverse CDF in batches of cases, reusing every completed score. Before the continuation it compares the batch implementation to the scalar sampler on 30 fixed seed/contrast pairs.

| Screen | Full training selections or oracle comparisons | CPU seconds before independent replay |
|---|---:|---:|
| Primary selector, all panels and plants | 38,800 | 97.6 |
| Global-chart selector, all panels and plants | 38,800 | 98.0 |
| Paired dose grid | 384,000 | 975.1 |
| Oracle draws and exact weight pairs | 3,072 + 2,268 | 26.5 |
| Intact pair | 192,400 | 20.6 |
| Shape stress | 134,400 | 348.7 |
| Lower-tail prior comparison | 6,138 | 173.0 |
| Rank-only screen | 57,600 | 103.2 |
| Rank-only screen with protected chart labels | 57,600 | 103.6 |

The 22 compact receipts record 2,366.9 CPU seconds including the independent replays. They total 1,925,637 bytes, with a largest file of 538,941 bytes. The cap was respected.

## Results

### Eye holdout and independent replay

The scored lengths were 74, 78, 93, 77, 112, 99, 94, 95 and 89. The six training panels supplied 533 glyphs and the three holdouts supplied 278. The nine panels supplied 279, 262 and 270 glyphs in the three banks, respectively. All predictive gains below compare against bank-specific add-one scores and are in natural-log units.

| Fit | Training winner | Training log likelihood | E4 | W4 | E5 | Total |
|---|---|---:|---:|---:|---:|---:|
| Three-bank rotation | (0,5,27) | −1742.938340 | −3.1102 | −0.6352 | −1.6524 | −5.3978 |
| Three-bank zero-offset sensitivity | (0,0,7) | −1750.186750 | −2.9735 | −1.1226 | +1.7700 | −2.3261 |
| Intact pair | offset 2 | −1196.456801 | −0.6222 | +2.3180 | −1.0553 | +0.6405 |
| Intact pair at zero offset | offset 0 | — | −1.6281 | −0.3204 | −1.2721 | −3.2206 |

Each fitted Eye maximum and the zero-offset omission were unique. The three-bank winner gained 7.2484 nats on training relative to the zero-offset fit and lost a further 3.0717 nats on holdout. The intact pair improved the pooled prediction, with one positive holdout. Neither screen met the replication and tail rules.

| Eye reference | Inclusive hits / 399 | Adjusted tail | Null minimum | Null median | Null 95th percentile | Null maximum |
|---|---:|---:|---:|---:|---:|---:|
| Panelwise rank permutations | 398 | .9975 | −8.101 | +3.741 | +10.863 | +16.194 |
| Global chart permutations | 352 | .8825 | −10.720 | −1.126 | +4.719 | +7.918 |
| Intact pair with global charts | 131 | .3300 | −8.2917 | −0.3456 | +4.5727 | +7.5730 |

The physical replay checked 3,108 eye cells and 1,036 trigrams. The omission audit rebuilt all 21,952 legal menu entries and confirmed 21,168 distinct maps. A synthetic audit compared 175,616 train scores across both estimators with maximum error 1.36e-12. For each of the two three-bank Eye references, the literal route checked 241,472 training scores for the Eye plus ten null maxima, all 1,203 panel gains and the inclusive tail. The largest gain error was 6.13e-14 nats. The exact product comparisons confirmed a tied omission in panelwise null 131 and global-chart null 211. The intact-pair scalar replay checked all 399 null maxima and the .3300 tail.

### Original calibration and global-chart control

Counts are out of 24 per cohort. The paired chart comparison keeps training selections and held-out gains identical and changes the reference distribution. The .025 column uses the preregistered secondary threshold.

| Synthetic law | Zipf exponent | Panelwise calls at .05 | Global-chart calls at .05 | Global-chart calls at .025 | Unique correct omission | Unique correct map |
|---|---:|---:|---:|---:|---:|---:|
| Shared rotated | .5 | 3 | 18 | 15 | 2 | 2 |
| Shared rotated | 1 | 0 | 23 | 23 | 8 | 8 |
| Independent banks | .5 | 0 | 1 | 1 | — | — |
| Independent banks | 1 | 0 | 0 | 0 | — | — |

Neither exponent met the primary sensitivity threshold. The global-chart reference met the sensitivity and specificity rates at .05 for both exponents in these paired draws. At .025 it met the exponent-1 and false-call thresholds, with only 15/24 at .5. The weakest .05 contrast in this cohort had exponent .5 and proposal TV .1890 from uniform in each intact bank. The third-bank proposal TV at that exponent ranges from .1560 to .1958 over all omissions. The full primary rule called zero cases with a uniquely correct omission. At .05 the chart control had 2/24 and 8/24 joint calls and uniquely correct omissions.

Among the .5 and 1 shared cases, four and one respectively had tied omissions. Two exponent-1 cases had tied offsets. One independent-bank case at exponent 1 also had an omission tie.

Median held-out gains for fitted maps were +7.146 and +8.568 nats at exponents .5 and 1, respectively. With the true map supplied the medians rose to +9.813 and +10.145 nats. The corresponding independent-bank medians were −7.129 and −26.645 nats. For the shared cases the panelwise null produced much larger upper tails than the global-chart null despite identical fits. Relabeling every panel separately destroys persistent glyph-frequency differences within the banks and changes the reference for the pooling advantage.

The independent plant route regenerated all 96 packets and checked their call logic and 48 supplied-map gains. It also recomputed both complete reference ranks for eight preselected cases directly from the count tables. The largest replayed gain error was 8.53e-14 nats.

### Detection and omission recovery on fresh dose cohorts

Counts are out of 48 in each row. Omission calls count cases with both a qualifying detection and uniquely correct omitted rank. Map recovery counts all cases with a uniquely correct map, including cases with two equivalent raw offsets.

| Zipf exponent | Intact-bank proposal TV | Original calls | Posterior calls | Omission calls, original / posterior | Correct map, original / posterior |
|---:|---:|---:|---:|---:|---:|
| .25 | .0884 | 7 | 8 | 1 / 1 | 2 / 2 |
| .50 | .1890 | 35 | 35 | 7 / 9 | 9 / 10 |
| .75 | .2986 | 46 | 47 | 16 / 16 | 16 / 16 |
| 1.00 | .4102 | 42 | 45 | 16 / 18 | 21 / 21 |
| 1.25 | .5157 | 42 | 45 | 14 / 19 | 17 / 21 |
| 1.50 | .6081 | 42 | 45 | 15 / 21 | 20 / 23 |

Both selectors gave 2, 0, 0 and 1 false calls in the four decoy cohorts in the same order as in the intact-pair results below. Both qualified for detection at .75, 1, 1.25 and 1.5. The weakest independently confirmed powered contrast was therefore .75, with a 12.17-fold most-to-least weight ratio in the intact banks and proposal TV .2415–.3094 in the third bank. Both selectors were one call short of the power threshold at .5. Compared to the original selector, the corrected rule gained 15 shared-case calls and lost four. Joint omission recovery peaked at 16/48 for the original selector and 21/48 for the corrected selector, below the 36/48 threshold. Neither training-likelihood rule identifies the missing rank at the required rate.

The independent dose replay regenerated all 480 packets. Its separate bank-to-rank gathers and probability tables reproduced the full ranks for each selector on ten fixed cases and all 2,880 observed held-out panel gains. The largest gain difference was 2.85e-13 nats.

### Omission information under supplied charts

There were 177 third-bank runs containing 270 glyphs, with zero third-bank protected joins. The finite adjacent-pair oracle reproduced all 378 chart pairings and checked 1,968 legal tiny paths. The 3,072 sampled source orders used exact count probabilities. Their simultaneous .95 upper bounds passed the low-information rule at .25 for one and two packets. For example, the one-packet mean and upper bound were .6404 and .6792 at .25, and .7370 and .7758 at .5.

The enumeration over all 378 distinct weight pairs at each exponent removes that sampling uncertainty. Entries are average accuracies of the stronger oracle and hence upper bounds for omission identification under the stated plant prior.

| Zipf exponent | 1 packet | 2 packets | 4 packets | 8 packets |
|---:|---:|---:|---:|---:|
| .25 | .6411 | .6822 | .7285 | .7764 |
| .50 | .7258 | .7718 | .8166 | .8576 |
| .75 | .7715 | .8147 | .8546 | .8898 |
| 1.00 | .7954 | .8356 | .8722 | .9039 |
| 1.25 | .8064 | .8446 | .8791 | .9090 |
| 1.50 | .8095 | .8461 | .8794 | .9085 |

With one packet at .5, even the estimator told the source weights, the first two charts and both candidate third charts averages at most 72.58% accuracy. At .25 the mean remains below 75% through four packets. Values above .75 leave that threshold unresolved for the original task. Independent Fourier coefficient extraction checked 72 pairs of candidate count distributions in the enumeration, with maximum accuracy error 3.14e-13. The alternate weighted total variation aggregation agreed within 1.23e-15.

### Intact-pair calibration

The 28-offset screen detected 8, 26, 40, 39, 40 and 42 of 48 shared cases at the six increasing exponents at .05. At .05/3 these were 1, 17, 33, 38, 40 and 42. The four negative cohorts, in order of independent .5, 1, 1.5 and arbitrary shared weights at exponent 1, gave 1, 0, 0 and 1 calls at .05 and 0, 0, 0 and 1 at .05/3. The .5 cohort fell short at both thresholds. The synthetic and Eye results therefore offer no support for a masked two-bank effect. The scalar replay matched the whole reference for ten prespecified plant cases and checked cutoffs for all 480.

### Detection with order fixed and weights varied

| Schedule | Calls / 48 | Median holdout gain | Paired median gain change | Calls lost / gained vs stationary |
|---|---:|---:|---:|---:|
| Stationary shared | 40 | +8.222 | 0 | 0 / 0 |
| Weaker holdout | 2 | −0.441 | −8.656 | 38 / 0 |
| Stronger holdout | 46 | +14.262 | +5.336 | 0 / 6 |
| Unequal stable banks | 2 | −10.916 | −18.169 | 38 / 0 |
| Crossed bank concentrations | 48 | +58.699 | +50.909 | 0 / 8 |
| Stationary arbitrary charts | 0 | −27.388 | — | — |
| Crossed arbitrary charts | 2 | +12.892 | — | — |

Weaker holdout concentrations and unequal stable bank concentrations each lost 38 calls even though the source-rank order stayed fixed. The strong gain in the crossed schedule is partly a baseline effect. The separate bank laws learn the training concentrations in the opposite order from the holdout, making pooling comparatively favorable. The two matched controls gave 0/48 and 2/48 calls.

The independent replay regenerated all 336 stress cases and recomputed seven complete 399-packet references. The maximum difference in held-out gains was 1.04e-13 nats.

### Fit of the observed gain under stationary rotated priors

The original selector was applied to 6,138 fresh simulated packets. Every dose completed after the batched continuation.

| Zipf exponent | Median simulated gain | Lower hits / 1,023 | Inclusive tail | Six-dose adjusted tail |
|---:|---:|---:|---:|---:|
| .25 | +1.949 | 53 | .052734 | .316406 |
| .50 | +7.560 | 28 | .028320 | .169922 |
| .75 | +8.316 | 3 | .003906 | .023438 |
| 1.00 | +8.205 | 2 | .002930 | .017578 |
| 1.25 | +8.229 | 6 | .006836 | .041016 |
| 1.50 | +8.859 | 7 | .007812 | .046875 |

The observed −5.398-nat gain is unusually low under the four tested point priors from .75 through 1.5. The checks at .25 and .5 did not meet the six-dose criterion. These are lower-tail comparisons under the specified plant generator, conditional on its random source order, key prior and observed bank tapes. The shared-order variants from Follow-up 5 can yield gains in the Eye range.

The independent lower-tail replay regenerated and reselected 205 cases, covering all 99 lower-tail hits and the fixed proximity and periodic checks. It reproduced every comparison and adjusted tail, with a maximum gain difference of 1.11e-13 nats.

### Rank-only synthetic calibration

The rank-only selector called 24/24 stationary rotated cases, 23/24 with weaker holdout concentrations and 24/24 with unequal stable banks. Uniquely correct omissions and maps numbered 4/24, 4/24 and 3/24, respectively, and each was called. The corresponding scrambled-chart cohorts gave 2/24, 1/24 and 2/24 calls. The sensitivity thresholds passed and two of three specificity thresholds failed. The direct rank replay regenerated all 144 packets, recomputed six complete null menus and matched held-out scores within 8.89e-16.

Fixing the three protected glyphs recovered the one missed weaker-holdout case. All three rotated cohorts gave 24/24 calls. The same five decoy cases still called, in the same 2/24, 1/24 and 2/24 pattern. The pinned control therefore still falls short of the specificity rule. No rank-only Eye statistic was run.

The pinned replay independently identified the three protected labels, checked all 144 selections and verified the four preregistered complete null menus. Held-out scores agreed within 8.89e-16.

## Limits

This tests the three named numeric banks, anchored forward rotations, one missing source rank, the fixed body trim and the fixed split. The calibration applies to the matched bank tapes and guarded Zipf path laws. For the chart references, the null is exchangeability of within-bank glyph identities under the declared chart relabelings. A full relabeling preserves the join equality relation when the predecessor is relabeled along with the panel. With predecessor identities conditioned on, the pinned subgroup preserves the unchanged physical guard as well. In the scrambled-chart generator the uniform chart priors are invariant under that subgroup.

The three-bank test measures a common probability profile through an add-one fit and can miss identical rank order across banks with different probability profiles. The Eye result leaves weaker profiles, different rank orders between panels, other bank boundaries, other source laws, and related-message dependence unresolved. The omission bound is for the prior that draws the source order and raw offsets uniformly. Its eight-packet exposure uses independent repeat samples with the same chart, so it supplies no accuracy claim for arbitrary additional text.

The actual Eye output was a table of counts, offsets and predictive gains. There was no candidate plaintext to read. The fitted unknown-key recovery gate was neither attempted nor invoked.

## Next

1. Confirm rank-only specificity using larger fresh scrambled-chart cohorts with the three protected labels fixed. Include a shared-order alternative with independent monotone bank masses. Estimated 60–80 minutes.

The fixed menus, protected-chart comparison and adjacent-pair omission calculation completed. The remaining CPU allowance cannot support a larger specificity calibration with all selectors refitted and independently replayed.

WORK_SUMMARY id=W195 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=41
