# W146 — Measure sparse, diffuse and drifting glyph frequencies (Codex worker, GPT-6.2 Sol, 17:41:18–18:33:34 UTC)

## Result

Four fixed glyph-frequency tests used 811 suffix glyphs after protecting the first 24 body cells. None met the Holm and split rules.
The pooled Pearson dispersion and within-body drift were above their null medians on both sides. Their Holm p-values were .084 and .126.
The primary screen detected the planted two-label bumps, while the diffuse between-body and within-body effects at the registered dose had low power. Whether the Eyes change their emission inventory remains unresolved.
Synthetic copy and recurrence controls reproduced dispersion or drift flags under time-homogeneous inventories.
The screen produced no readable text or recovery result.

## Test as fixed before running

Registered 2026-12-03T17:43:22Z. The exact data inputs are `data/derived/trigrams.csv` and `data/derived/messages.json`, with the physical row convention in `scripts/corpus.py`. Read E1,W1,E2,W2,E3,W3,E4,W4,E5 in that order. Drop the leading frame, protect body indices [0,24), and score each suffix [24,n). The last protected glyph is the predecessor of the suffix. Use the fixed alphabet 0–82. Split odd and even body numbers in the listed order, giving five east and four west bodies. The split check is directional replication against the corresponding null medians, with no second-level split p-value. Keep all ten bins and the declared suffix geometry throughout.

Input adapter correction at 2026-12-03T17:47:32Z, before any Eye score or full-size plant run. I initially treated 66 as the frame. The first adapter asserted that value and stopped during parsing. The registered files place the common glyph 66 at the first body cell, after the varying frame trigrams. Drop exactly the first trigram as intended, matching W056 and the documented body lengths. The body origin, mask, nulls and success rule are unchanged.

The prior ledger and checker notes record per-panel frequency descriptions, prose-matched pooled Pearson or Simpson measures, and phase or return-rate screens. GLYPHEVEN1658 uses prose/deck peers. LATEFLAT1659 uses those peers and starts at position 31. PHASEPOS1293 uses clock residue and Fourier features. No located entry ran these four endpoints with the registered references. The input has been exposed in earlier analyses. [GLYPHEVEN1658](../GLYPHEVEN_20261123.md), [LATEFLAT1659](../LATEFLAT_20261123.md), [PHASEPOS1293](../PHASEPOS_20261111.md), [CHECK_2234](../check/CHECK_2234.md), [CHECK_2255](../check/CHECK_2255.md).

1. Pooled maximum over 83 glyphs of (count − N/83) / sqrt(N × (1/83) × (82/83)).
2. Pooled Pearson dispersion against N/83.
3. The maximum two-sample Pearson homogeneity statistic across all 36 body pairs, omitting columns with pooled pair count zero. Compute the two row expectations from that pair's pooled counts and lengths. Odd-only and even-only maxima use 10 and 6 pairs.
4. Sum the ten-bin Pearson homogeneity scores over nine bodies. In a suffix of length n, bin b takes indices [floor(bn/10), floor((b+1)n/10)), b=0..9. Each bin's expectations are its size times that body's suffix proportions. Omit glyph columns absent from the body. The split statistics sum 50 and 40 such bin contributions.

For endpoints 1 and 2, simulate exactly 999 independent packets from uniform IID emissions conditional on no doubles throughout each suffix and across its prefix join. For endpoint 3, simulate 999 packets from the same conditional IID model with a shared pooled suffix law fitted as (count + 1/2)/(N + 83/2). Refit that pooled law in every replicate and retain the sufficient counts and fits for the audit. The endpoint remains the maximum pair statistic, which estimates its own 36 pairwise pooled histograms. The packet fit sets the bootstrap proposal law. It does not enter the pair statistic itself. Both arms keep the prefixes fixed and enforce the repeat constraint separately for each body. For nonuniform categorical laws the exact conditional path law is proportional to the product of emission weights over legal paths. Sample it by suffix continuations and backward weights. For endpoint 4 draw 999 independent uniformly permuted suffix packets conditional on their exact bodywise glyph counts and no doubles, including the prefix join. Accept uniform permutations only if legal, with a cap of 256 proposals per requested accepted word across each body. A cap leaves its analysis UNKNOWN.

Use the same reference draws for the full and split statistics. Within each endpoint use the inclusive (1 + number at least as large)/1000 tail, with a relative 1e-10 score tolerance for arithmetic ties. Apply Holm over all four tails. A surviving endpoint requires Holm p ≤ .05 and both split values strictly above their own null medians. Negative interpretations require at least 52/64 successes at the matching synthetic alternative. Report individual endpoint power, uncertainty and the split filter's cost separately. A surviving endpoint is evidence against its stated null. Claims of changing composition must account for dependence and earlier selection.

Calibrate on 64 packets each under three alternatives with the same nine lengths, masked prefixes, and exact generation conditional on no doubles. Sparse: in all nine bodies use .94 uniform plus .06 uniform mass over two fresh distinct labels. Between bodies: independently shuffle the 83 labels per plant into two banks of 41 plus a neutral label. Put (1+d)/83 on one bank, (1−d)/83 on the other, and 1/83 on the neutral label, with d=.30×83/82. Reversing the banks makes the two proposal laws TV .30 apart. Allocate the two opposite laws randomly, with two A and three B odd bodies and two of each even. Within bodies: use these two opposing weights at the fixed floor(n/2) midpoint, with the same balance for which law comes first. The plant labels and bank assignment are drawn independently of Eye suffix labels. Reuse the fixed uniform bank and generate each plant's 999 fitted and 999 exact permutation references independently. Run the entire corrected four-endpoint rule on each plant.

Before interpreting the Eye scores, audit 100 seeded small-state fixtures with 2–4 labels and two suffixes of length 2–4. Compare dynamic path probabilities against enumeration. Condition pairs on their pooled suffix multiset and compare the resulting score distribution to uniform draws of occurrence-indexed suffix sets, uniform ordering inside each set, and rejection of boundary or internal doubles. Also compare fixed-count body permutations to enumerated legal words and check actual sampler calls. Validate separate CSV and physical-row parses, all counts, pair and bin calculations, reference ranks, Holm and split decisions. The independent physical audit will use exact rational scores for the observed packet, with bulk null scores and probabilities rebuilt by a separate parser and formulas.

Use NumPy PCG64 streams keyed by seed 14620261203, integer stage and case number. Named stage streams will be recorded in the code and receipt. Exact file inputs are the two derived ciphertext files and the named rules, checkers, prior ledger and map references. `scripts/corpus.py` documents the canonical layout but running its CLI would rewrite derived data, so use its read-only layout convention and existing `triangles` function.

## Follow-up 1 — Exact pooled-count references

Registered 2026-12-03T17:48:56Z, after the primary result and before drawing these controls. The fitted body-pair tail was large. Check whether it stays large when conditioning on the exact pooled histogram, which removes the estimated 83-label nuisance law. Under a shared IID proposal law conditioned on the no-double paths, all legal full packets with the same pooled counts have equal product weight. Uniformly permute the pooled suffix occurrences, partition at the nine fixed lengths and reject any proposal with a within-body or prefix-join double. Use the first 999 accepted packets, with at most 96,000,000 proposals and 900 elapsed seconds. Compare the same 36-pair maximum and two split medians. Use one global inclusive tail for the full-packet reference. Report a cap as UNKNOWN. Audit every accepted packet's counts, joins and scores from the physical-row geometry.

Also make 9,999 exact conditional draws for each of the 36 fixed pairs using its own combined multiset and fixed lengths, holding all prefixes fixed. The sampler draws a uniform set of indexed occurrences and orders both sides by permuting the combined occurrence list before splitting; the registered 100 small fixtures verify that law. Use Holm over the 36 inclusive local tails. This companion retains a valid familywise test even if the full-packet sampler caps. For the global reference a conflicting result requires an inclusive p ≤ .05 and both split scores above their medians. For the local reference it requires any Holm p ≤ .05. These are diagnostic tests of null choice and will not replace the four-endpoint primary result. No different suffix or bin boundaries. Use RNG stages 110 (full) and 111 (pair, pair index as case). Limit each per-pair reference to 512 proposals per accepted draw.

Contingency registered 2026-12-03T17:58:48Z while the direct rejection reference was still running. If that reference caps, retain the cap and use a separate parallel exchangeable Monte Carlo reference with the same global statistic. Choose two suffix positions uniformly and independently, swap them if the resulting fixed-prefix packet stays legal, and otherwise stay put. From the observed state take 8,192 transitions to a common hub. From that hub take 8,192 transitions independently along each of 999 branches. The uniform fixed-histogram measure is reversible for this symmetric kernel. Conditional on the hub under that null, the observed packet and the 999 branch endpoints are draws from the same kernel power. Rank the same maximum inclusively and apply the same split check. Audit symmetry on exact small states and verify joins and the pooled multiset at every saved endpoint. Report the movement of the references and treat low power or lack of mixing as a limit on negative interpretations. Use RNG stages 112 and 113.

## Follow-up 2 — Synthetic power and pooled contrasts

Registered 2026-12-03T17:50:48Z, after seeing the primary powers of 13/64 for TV-.30 between-body bank shifts and 2/64 for TV-.30 midpoint drift. Ask whether this low power comes from using the pair maximum and a ten-bin total. Use the same lengths, prefix predecessors, conditional no-double law and original endpoint calibrations. The Eyes contribute only geometry and protected predecessors. There are no additional Eye scores.

For between-body shifts, compare the maximum of the original 36 pair statistics with a two-sample Pearson comparison of pooled bodies across the 60 assignments formed by choosing two of five odd bodies and two of four even bodies for one bank. On each split maximize over its own 10 or 6 assignments. Resample from each packet's shared pooled fit and refit each simulated packet as in the main test. For within-body drift, compare the original ten-bin total, the sum of separate-body first/second-half Pearson statistics at the already planted midpoint, and a pooled first/second-half Pearson maximum that allows half order to reverse across bodies under the same 60 assignments and split menus. Drift references still condition on the exact histogram of each body. This synthetic comparison evaluates whether knowledge of a common two-bank structure and of the existing planted midpoint would help.

Use 384 fresh cases per cell at TV .15, .30, .45, .60, .75, .90. Three grids cover between-body shared banks, within-body shared banks with balanced orientation, and within-body independent bank pairs assigned independently by body. In the independent grid each body has the registered TV apart between halves, with no global bank pairing. Use 512 cases each under uniform and a stable shared bank (the first of the TV-.60 banks in all nine bodies), scoring both the between and within families. Use 999 structure-matched null draws per case and family, inclusive tails, Holm within each two- or three-method comparison, and both split medians as before. Report 95% Wilson intervals per endpoint and any-family null false-positive rates. Call a substitute method useful for its TV-.30 synthetic alternative only if at least 80% of cases survive, at least 20 percentage points more than its baseline under the same correction, and the 95% Wilson upper bound on the candidate's pass rate is at most .075 in both relevant null cells. The other doses describe power and limitations. They do not select tests for these Eyes. No discovery p-values are attached to the power cells. Use separate RNG stages starting at 200 with case-indexed streams. If a body shuffle caps, keep the cell failure visible and do not claim qualification there. Finish or stop after 30 wall minutes of this computation, retaining only completed cell results for comparison.

TV scale audit registered 2026-12-03T17:56:56Z. Analytically forward-propagate the backward-conditioned transition, and check it against exact enumerated small sequences. Report the resulting population composition TV for the fixed test's TV-.30 proposal alternatives. Across bodies hold bank names fixed and exhaust the three predecessor roles for each of the nine lengths under each law. Within bodies compare average population proportions over the two fixed halves and exhaust the three predecessor roles and two orientations. This distinguishes the registered proposal TV from the realized marginal scale without redefining any power grade.

## Follow-up 3 — Stable-inventory dependence and sparse-dose controls

Registered 2026-12-03T17:54:00Z, before generating these cohorts. Test whether a time-homogeneous, uniform output inventory can still trigger the four original endpoints through dependence. Use 192 synthetic packets per arm with the original geometry, predecessors and null/test pipeline. Each cross-body coupling arm uses three triples of panels by chronological index, (0,2,4), (1,3,5) and (6,7,8). Within a triple, share independent uniform innovations in two synthetic spans [4,30) and [44,70), for 18 pairwise alignments across the three triples. Each panel consumes each innovation at most once and generates its next canonical label by selecting the innovation's rank among the 82 labels other than its predecessor. Use a fresh chart for each panel, with a shared subset of 0, 21, 42 or 83 labels pinned uniformly per packet and the complement independently permuted. A chart maps the complete canonical alphabet bijectively and preserves the exact first-order no-double law of every individual panel. A paired all-independent innovation arm provides the same-law reference. These are synthetic locations and are never scored as Eye windows.

For within-body dependence with a stable inventory, compare four separate stationary second-order laws. Copy the glyph at lag two with probability q. Draw uniformly over the other 81 legal choices otherwise. Use q = 1/82, .05, .15 and .30. The initial pair is uniform over distinct ordered pairs before conditioning on the protected predecessor. The transition rule preserves that distribution and has uniform one-position marginals before this conditioning. Bodies are independent. Treat a design as a clear dependence confound at an endpoint only if the original corrected/split test passes in at least 20% of cases and the 95% Wilson lower bound exceeds .12, alongside the paired or degenerate independent control. This criterion does not test whether these mechanisms generated the Eyes. Check every synthetic packet for the fixed predecessor and no-double constraints. Check each dependence construction with an independent route and report pass rates, intervals and actual lag-two or aligned-equality exposure.

Use the same uniform reference to measure sparse sensitivity at redistributed mass .015, .030, .045, .060, .075 and .090 over a uniformly chosen support of 1, 2, 4 or 8 labels. Each support/mass combination has 8,192 new packets with the original geometry and matched no doubles. Use the original pooled statistics and require each endpoint's inclusive p ≤ .0125 with both splits above their original null medians. That threshold alone is sufficient for its four-test Holm requirement and avoids a new pair or drift test on these plants. Report the first tested dose per support whose point power reaches .80 for each statistic, along with Wilson intervals and neighboring cells. Independently audit the uniform pooled Pearson mean from the exact transition matrix, the relabelled sparse path sampler, and attainable max-count thresholds. No new Eye measurement or decisions. Use RNG stages 510–514 for cross-body designs, 520–523 for lag-two designs, 550–573 for sparse-dose plants and a documented separate reference stream where needed. Each dependence cohort uses the original seed-stage-1 uniform bank and its own per-case fitted and permutation references. Give this follow-up a 20-minute elapsed cap and report incomplete cells separately.

## What was run

Run from the repository root with the existing `~/eyeloop/venv/bin/python -B` (Python 3.12, NumPy 2.5.4, SciPy 1.18.1). All paths below are local to W146. The input adapter stopped on its initial frame assertion. The independent physical audit repeated after correcting JSON serialization of a NumPy integer. Both fixes preceded any use of the affected receipt.

| Script | Invocation and scope |
|---|---|
| `scripts/work/W146/audit.py` | `tiny` for 100 fixtures before the full run. `physical` for the independent row parse, observed scores, refits and reference ranks. |
| `scripts/work/W146/frequency.py` | `primary` for 999 packets in each of three reference arms. `sparse`, `between`, and `within` for 64 plants each with all four original endpoints and 999 controls per needed reference. |
| `scripts/work/W146/exact_pair.py` | `full` for the exact joint pooled-count reference and `local` for 9,999 exact allocations per pair. `exchangeable` runs the preregistered fallback. |
| `scripts/work/W146/power_grid.py` | Shards `0` and `1` for the synthetic pooling and midpoint contrasts. Shard 1 used the remaining time under the shared 30-minute cap. |
| `scripts/work/W146/tv_audit.py` | Exact small-state replay and forward marginal calculation for the TV-.30 proposal law. |
| `scripts/work/W146/dependence.py` | Shards `0` and `1` for dependent uniform-inventory controls. Shard 0 also runs the sparse threshold profiles and exact uniform-chain moments. |
| `scripts/work/W146/verify_receipts.py` | Recounts stored endpoint decisions and independently replays the TV-.30 assignment contrasts. |

Seed 14620261203 uses NumPy PCG64. The compact receipts record stage and case seeds, durations and cache digests. The disposable arrays are locally ignored under `generated/work_W146/`. The primary run took 1.04 seconds. Its three plant cohorts took 39.05, 39.47 and 38.98 seconds. Tiny and physical audits took 2.37 and 14.41 seconds. Exact pair allocations took 29.49 seconds. The command durations overlap where two independent runs were active.

## Results

### Primary Eye screen

The nine suffix lengths were 74, 78, 93, 77, 112, 99, 94, 95 and 89. The two chronological splits coincide with east and west, contributing 462 and 349 glyphs. In the table, `value / median` compares the named split against the median of the same statistic under its own reference.

| Endpoint | Full | Full null median | East value / median | West value / median | Upper hits / 999 | Inclusive p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Max standardized count | 2.649 | 2.649 | 2.317 / 2.744 | 2.843 / 2.843 | 576 | .577 | 1.000 |
| Pooled Pearson | 107.527 | 78.666 | 97.801 / 79.117 | 95.014 / 78.842 | 20 | .021 | .084 |
| Max body-pair Pearson | 81.097 | 87.145 | 81.097 / 82.258 | 70.823 / 78.644 | 898 | .899 | 1.000 |
| Ten-bin drift total | 4468.735 | 4391.006 | 2426.211 / 2412.362 | 2042.525 / 1976.998 | 41 | .042 | .126 |

All 83 labels occurred, with counts from 2 to 18 against a uniform expected count of 9.771. Label 64 had the highest count and contributed 6.93 of 107.53 Pearson units. Counts above expectation supplied 60.26 units overall, and deficits supplied 47.26. The strongest unadjusted pair score was E3/E5. Its own exact allocation p-value and those of the other 35 pairs are recorded in `results/work/W146/exact_pair_pools.json`.

### Primary controls and finite power

The table gives cases surviving both the corrected tail and split rules. All three cohorts completed without permutation caps.

| Planted law | Max count | Pooled Pearson | Body pairs | Ten-bin drift |
|---|---:|---:|---:|---:|
| Shared two-label bump, .06 redistributed | 62/64 | 63/64 | 1/64 | 2/64 |
| Between-body banks, nominal TV .30 | 0/64 | 1/64 | 13/64 | 2/64 |
| Fixed midpoint, nominal TV .30 | 0/64 | 1/64 | 1/64 | 2/64 |

The matching 95% Wilson intervals were 89.3–99.1% for the sparse max, 91.7–99.7% for sparse Pearson, 12.3–31.7% for between-body and 0.9–10.7% for midpoint drift. Before the split check, the matching endpoints passed in 64, 64, 14 and 2 cases. The conditioned population TV was .29335–.29367 between bodies and .29349–.29388 between halves. The forward calculation checked 64 finite marginal cells against exact enumeration at maximum error 1.11e-16.

The tiny audit checked 6,184 path probabilities, 1,952 legal two-body arrangements and 476 legal fixed-count body orderings. The three exact-law sampler rank checks used 25,600, 12,800 and 25,600 draws, with KS p-values .0436, .8958 and .2242 against the .001 numerical-audit threshold. Physical-row replay consumed every one of 3,108 eye cells, rebuilt 1,036 trigrams, and reproduced all 811 included labels. It independently rebuilt 11,988 reference scores and 82,917 refitted probability entries. Score disagreement was at most 1.82e-12, and all tails and split decisions matched.

### Exact pooled-count references

Of 23,474,176 full-packet permutations, 905 were legal by the 900-second cap. Direct reference status is UNKNOWN at 905/999. The registered parallel sampler completed 999 endpoints in 9.29 seconds using 8,192 transitions per branch. It gave 966 inclusive upper hits, p = .967, and split medians of 83.931 east and 80.037 west, both above the corresponding Eye scores. The full null median was 89.032. A separate physical replay verified every endpoint and the entire 684-transition tiny symmetry matrix. The median branch made 7,683 nontrivial moves, with all endpoints at least 787 of 811 cells away from the original packet. Those movement checks describe the run. The conditional rank argument follows from reversibility.

The 36 two-body allocations accepted 359,964 independent draws after 3,167,554 proposals. The smallest raw tail was .2371 for E1/W2. Every Holm p-value was 1. Independent expected-count tables agreed within 5.69e-14.

### Synthetic power of pooled contrasts

| Between-body regime | Cases | Max pair survives | Pooled assignment survives |
|---|---:|---:|---:|
| Uniform | 512 | 18 | 17 |
| One stable bank | 512 | 5 | 11 |
| Shared banks, TV .30 | 384 | 201 | 319 |
| Shared banks, TV .60 | 384 | 384 | 384 |

| Within-body regime | Cases | Ten-bin total survives | Separate midpoint sum survives | Pooled midpoint orientation survives |
|---|---:|---:|---:|---:|
| Uniform | 512 | 6 | 7 | 6 |
| One stable bank | 512 | 10 | 8 | 3 |
| Shared banks, TV .30 | 384 | 33 | 165 | 303 |
| Independent bank pairs, TV .30 | 384 | 25 | 122 | 49 |
| Shared banks, TV .90 | 384 | 381 | 384 | 384 |

The pooled between-body assignment contrast qualified at 83.1% (95% Wilson 79.0–86.5%), a 30.7-point paired improvement over the pair maximum. Its upper null bounds were 5.3% under uniform and 3.8% with one stable bank. The two between-body tests jointly passed in at least one endpoint in 33/512 and 13/512 null cases, respectively. All synthetic candidates were scored under their own family correction. At an individual cutoff of .0125 with split replication, the pooled assignment contrast and pair maximum passed in 298/384 and 111/384 of the target cases. These cutoffs differ from the original four-endpoint rule.

Shared midpoint orientation reached 78.9% (74.5–82.7%), short of the registered 80% point threshold. The separate midpoint sum was better when bank pairs varied by body, with 122/384, or 31.8% (27.3–36.6%). No new contrast was applied to the Eyes.

The 30-minute cap left two dose cells partial and eleven unstarted. The partial cohorts were 178/384 shared between-body TV-.90 plants and 257/384 independent midpoint TV-.60 plants. Their tentative results are retained in the receipts and excluded from the completed-cell power table. All TV-.30 comparisons and both null cells finished. The completed grid used 2,944 packets, plus 435 packets in the two partial cells.

### Sparse dose profiles

All 24 cells completed, totaling 196,608 packets. The first tested masses with at least 80% point power under the conservative .0125 and split rule were as follows.

| Elevated labels | Max count: mass (power) | Pooled Pearson: mass (power) |
|---:|---|---|
| 1 | .030 (80.9%) | .045 (96.7%) |
| 2 | .045 (81.5%) | .060 (97.2%) |
| 4 | .075 (88.8%) | .075 (94.3%) |
| 8 | No crossing through .090 (51.5% at .090) | .090 (83.6%) |

The max rule was equivalent to counts of at least 23 pooled, 13 east and 11 west. It gave the same decisions by direct integer comparison on every packet. An exhaustive relabelling audit matched 7,776 conditional path probabilities. The exact no-double chain predicts a pooled Pearson mean of 80.046. The frozen uniform reference mean was 79.452 with Monte Carlo SE .398. The moment formula matched all 243 legal toy packets exactly.

### Stable-inventory dependence controls

Each row has 192 packets. Exposure means average equal-label alignments in the synthetic coupled spans for the first five rows, and interior lag-two returns for the last four.

| Uniform-inventory design | Exposure | Max count | Pooled Pearson | Max body pair | Ten-bin drift |
|---|---:|---:|---:|---:|---:|
| Independent innovations | 1.18% | 2 | 1 | 3 | 3 |
| Shared innovations, 0 pinned labels | 1.18% | 0 | 0 | 3 | 6 |
| Shared innovations, 21 pinned labels | 26.36% | 29 | 58 | 5 | 4 |
| Shared innovations, 42 pinned labels | 50.48% | 48 | 144 | 8 | 10 |
| Shared innovations, 83 pinned labels | 98.72% | 86 | 192 | 8 | 8 |
| Stationary lag two, q = 1/82 | 1.18% | 0 | 3 | 4 | 2 |
| Stationary lag two, q = .05 | 5.03% | 4 | 5 | 25 | 168 |
| Stationary lag two, q = .15 | 14.90% | 15 | 89 | 147 | 192 |
| Stationary lag two, q = .30 | 29.93% | 88 | 188 | 192 | 192 |

Shared innovations with 21 pinned labels qualified as a dispersion confound at 58/192 (Wilson 24.2–37.0%), versus 1/192 (0.1–2.9%) on the independent control. Lag-two dependence at q = .05 qualified as a drift confound at 168/192 (82.1–91.5%), versus 2/192 (0.3–3.7%) at the independent-equivalent value q = 1/82. The chart and rank inversion replayed every coupled word. The exact toy stationarity check covered 3,688 transitions. All nine cohorts completed without permutation caps. The original Eye results could depend on source or recurrence structure of this kind. These controls supply no estimate of the actual strength of either dependence in the Eyes.

The sparse profile took 38.35 seconds. The dependence computations took 546.84 and 424.47 seconds on the two shards. The closeout replay checked 11,239 stored grid endpoint decisions, 6,912 dependence decisions and 119,880 independently rebuilt TV-.30 reference scores across 24 plant cases. All matched. The remaining useful comparisons would require a new reference design or a new Eye test.

## Limits

The primary negative is informative for the declared shared two-label bump. The original between-body and midpoint tests at the registered dose fell short of the power threshold. The larger synthetic comparison qualifies the pooled contrast for the balanced shared-bank alternative only. Other assignments, gradual changes and independent shifts remain open. The odd/even check coincides with side, and possible source copies can couple the splits.

The references condition on the protected openings and preserve the specified counts or shared weights. Their exactness is conditional on the corresponding order or emission law. Fixed prefixes can induce transient marginal effects even under a time-homogeneous Markov mechanism. Dependence controls show how this scope can affect the measurements. The two time-capped dose cells and the unstarted doses remain unresolved. All four registered Eye endpoints were reported and the follow-up scoring kept the same Eye geometry. Further Eye endpoints would require a separately fixed comparison.

## Next

1. Confirm the pooled assignment contrast on fresh synthetic packets under an exact pooled-count reference and a repeat-aware control. Keep the 60 assignments and the two split menus fixed. Estimated 60–90 minutes.
2. Calibrate a fixed-midpoint drift test against a null that also preserves short-lag recurrence. Measure power for the shared and independent bank alternatives before any Eye comparison. Estimated 60–75 minutes.

WORK_SUMMARY id=W146 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=52
