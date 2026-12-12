# W528 — Compare panel breaks with interior dictionary resets (Codex worker, GPT-6, 2026-12-12 09:37:26–09:51:24 UTC)

## Result

Resetting the LZ78 dictionary at panel breaks cost 5 phrases on average, above the interior means of 4.24 and 4.08.
Only three of eight breaks beat the left-panel median. The prediction required six and two significant lower tails.
The screen caught all 24 clean recodings and flagged none of the 24 continuous controls.
No multi-label entry carried across any tested 32-by-32 cut. Genuine changes in phrase order can escape this test.

## Test as fixed before running

2026-12-12 09:38:12 UTC. I2301-18 is unrun in notes/IDEAS.md. IM7-H02 tested a phrase-trie rank encoder, research-map lzw-hidden-resets tested CLEAR labels and W507 tested compression profiles on synthetic verse. Here the only primary statistic is a difference of LZ78 phrase counts, with no price or rate fit.

Use Batch 25 E, cross-check corpus.triangles against JSON and independently rebuild CSV digits from physical coordinates. Remove raw 0 and body clocks 0 through 23. At eight consecutive joins E1 through E5 take last and first 32 cells. Score each by P(left)+P(right)−P(joined), each P starting empty and charging one for any unfinished nonempty phrase, using W507/sample.py trie and substring methods with round trip. Artificial joins imply no actual successor relation. Enumerate every interior cut from 32 through remaining length minus 32 inclusive. In each of 1,999 draws sample independently and uniformly one cut per left panel, then repeat with right panels. Compare sums (equivalently means) with inclusive plus-one lower tails. Repeat on independently uniform whole-panel permutations of 83 labels using the same cuts. Include all four tails in Holm .05. Only the original two tails and strictly lower than the exact left interior median at six or more breaks can support the prediction. Renamed results diagnose vocabulary, never promote a miss.

Use Python Random seeded by big-endian SHA256 of W528|arm|case (batch-specific override), zero-based cases, separate left, right, rename streams prefixed by dataset name with a dash. Draw in replicate then panel order. Eye case 0. C before Eye scoring, 24 independent cases each of positive recoded and negative continuous. Generate eight different uniform labels in order and random phase, repeat through the fixed lengths, continuing across panels before truncation (24 is three periods). Positive adds independent uniform permutations per panel. Use dataset arm directly for generation. Require ≥18 positive and ≤2 negative hits by the full rule. Failed calibration or replay gives UNCLEAR, calibrated miss NOTHING. No fitting or decoding.

### Follow-up A — Independent replay and exact reference laws

09:39:19 UTC. Rebuild E independently from CSV and rendered rows, reimplement parsing by integer transitions, reconstruct every control and Monte Carlo decision, and convolve all eligible cut histograms using integers. Verify by meet-in-the-middle counts. Report inclusive tails in both directions and the fraction satisfying the six-win condition under the left null. The opposite direction was noticed after scoring and is descriptive only.

### Follow-up B — Are these specific neighbors unusual?

Keep all endpoint windows intact. Enumerate all 9! directed paths and separately 7! paths fixing first and last. Also match the eight ends to the eight starts in all bijections excluding self-joins, allowing cycles. Check sums by subset DP. Compare against 9,999 independent whole-panel renamings (arm vocabulary case 0, replicate then panel), preserving within-panel repetition. Record both directions, label intersection counts and mean loss. Use Holm over 4 laws × 2 directions × 2 statistics for this exploratory table, no primary regrading. Require agreement across laws before interpreting any directional pattern.

### Follow-up C — Preserve panel counts and forbid doubles

Test whether marginal counts alone can explain the higher loss. Generate 999 independent Batch N datasets on the nine retained suffixes only, fixing the dropped prefix and rejecting doubles including the prefix seam (arm N, case per dataset, panels in order, shuffle a fresh copy each attempt). Compare observed total and observed total minus the expected sum under each interior law, for both phrase loss and shared distinct labels. Use inclusive plus-one upper tails and Holm across six contrasts, require all three loss contrasts for an exploratory excess. Replay all counts. Report the detection frequency of the original full test as a calibration diagnostic. No independent replication claim.

For N use N-left, N-right and N-rename as in the main screen. Compute expectation contrasts as exact scaled integers using the lcm of cut counts. Use the independent transition parser and a shortest-missing substring set. Validate the full detection path on the saved decisions.

### Follow-up D — What actually crosses a cut?

Audit every real and interior cut. Compare the joint parse with (i) forcing the left final charge and restarting at the root while retaining the dictionary, (ii) doing that while retaining only its one-letter entries, and (iii) carrying the unfinished state but evicting every completed multi-letter entry at the cut (retain its pending prefix path if needed). Count actual hits on left-built edges of depth ≥2 after the seam. Also count any shared adjacent pair entirely within each half, a necessary condition for a whole two-letter left phrase to be read again inside the right half. Check by two implementations, exhaustive binary strings up to length ten at every nontrivial cut and repeated motifs. Decompose totals and recompute the primary median comparison under (ii) as a mechanism diagnostic only. This is a deterministic audit, no new statistical claim.

### Follow-up E — All available contexts

For each retained panel and each adjacent pair, allow every nonempty left suffix up to the split and every nonempty right prefix. For interiors vary the split too. Count contexts in which the joint parser traverses any left-built edge of depth ≥2 after the seam, including a separate count requiring the entire phrase match to start on the right. Check by direct parse and interval counting by phrase creation and reuse times. This distinguishes limited window size from a missing opportunity anywhere. Count even unfinished matches. For common equal widths 1–37 compute both exact cut laws and strict median wins. Report how many widths would meet six wins and both tails after Holm over 37 × 2 sides × 2 directions. This is exploratory robustness only.

### Follow-up F — Power without a change of vocabulary

24 fresh cases per cell. Repeat the common 8-distinct motif with (i) continuous phase, (ii) independent phase per panel, (iii) independent permutation of the same eight per panel and (iv) independent injection into 83 per panel. For each, substitute each symbol with probability 0, .25, .50, .75 or 1 using uniform 83-label draws excluding the previous label, forcing a fresh draw on any would-be double within a panel. Generate all body cells before dropping 24. Arms F-mode-index, modes continuous, phase, same, new and indices 0 through 4 in increasing noise order. Draw base motif and starting phase, then per-panel motif/phase, then per-cell noise. Use the complete primary rule separately, same stream suffixes. Treat ≥18/24 in same or new against ≤2/24 in continuous and phase as useful sensitivity at that level. Independently enumerate all phase offsets for the noiseless 8-cycle using shared labels. Record support size and distinct bigrams to clarify calibration transfer. No inference to an unknown source law.

### Follow-up G — Sparse reuse certificates and null

09:44:53 UTC. The canonical-lzw-pair-exclusion node already records seven repeated adjacent pair types in full bodies. For LZ78 a phrase of length two must first have its initial singleton inserted. List candidate repeated pairs and their previous initial occurrences, replay actual insertion and reuse for every possible start and compute the union of qualifying contexts. Separate occurrences wholly on the right. On the same 999 N shuffles compare counts of interior contexts, joins, and the difference in proportions (join minus interior), respectively lower, upper and upper tails, Holm over three. Also count panels with events, and unparsed candidate counts descriptively. Require all three for an exploratory discrepancy. Verify by the two extent implementations on Eye and initial null packets. No universal exclusion.

### Follow-up H — Exact order-blind case and sparse bursts

Use 32-period streams with one repeated block of 4, 8, 16, 24 or 32 distinct labels per period and fill other sites with fresh uniform 83-label draws excluding adjacent fixed neighbors and previous symbols. Generate full lengths with a single random initial phase, continuous in body time. Per block length make 24 packets of each kind, block fixed globally (negative), shuffled independently per panel on the same labels, or recoded independently per panel from 83. Use arms H-mode-length (modes continuous, same, new), base block, phase, per-panel block then fills. Use full primary decisions, report ≥18/24 against ≤2/24 negatives and distinguish failure of negative calibration. Prove the 32 case for any two permutations of the same distinct set, and check exhaustively on small alphabets. Compare a direct order statistic, common within-half ordered adjacent pairs, for the 32 case to verify actual motif disruption. This companion is synthetic only.

### Follow-up I — Distinguish a deleted interval from a true reset

H's length-eight negative fired three times, failing its specified control. Keep that failure. In 512 fresh paired cases (H-continuous-8 cases 24–535) compare the registered gap of 24 at every join against genuinely contiguous retained panels from the same unbroken generated series, starting at body clock 24 of panel one and cutting to retained lengths. Both use the same test streams (I-pair, case as above). Also use H-new-8 on those fresh cases with the original framing and separate test streams (I-new). Report the paired mismatch table and exact two-sided sign tail under equal conditional direction probabilities, descriptive only. No replacement for C or retrospective qualification of H. Independently audit all original F and H decisions and E3's remaining pair by a second parse.

### Follow-up J — Exact conditional relabeling

Hold fixed which occurrences on both sides belong to the shared vocabulary at each canonical join. Permute the correspondence of just those shared names, keeping each half's repetition pattern. These are local changes at artificial cuts. The endpoint halves of each retained panel are disjoint. They need not arise from one global relabeling of a panel. Compute the exact loss distribution using symmetries of the left dictionary, verify by independent parsing and small brute force, and convolve the eight distributions. Report both inclusive tails with Holm over two. This isolates sensitivity to particular label matches once the shared positions are known. No new primary claim. If a join would exceed 2 million distinct representative mappings use rigorous bounds on its support or mark its law UNKNOWN.

## What was run

From the repository root with installed Python and NumPy, no downloads. All receipts are in `results/work/W528/`. The order below avoids any dependency race.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for step in screen replay neighbors margins carry extent power sparse burst gap audit conditional
do
  ~/eyeloop/venv/bin/python -B "scripts/work/W528/$step.py" || exit 1
done
```

The main seeds use recoded, continuous and eye. In F and H the mode and integer index or length are separated with hyphens. The suffixes -left, -right and -rename use independent streams. All controls use the same eight comparisons and four-tail step-down rule. The primary decision was fixed separately. Subsequent tables have their own indicated multiplicities and cannot promote an Eye signal. Timings in seconds are in each JSON. Screen took 2.00 for controls and .14 for Eye. Replay took 2.88, neighbors 30.59, margins 51.04, carry 1.41, extent 2.51, power 23.71, sparse 16.31, burst 17.50, gap 73.33 and conditional .86.

The initial neighbor check picked up W507's same-named replay module. Restoring the import path after loading W507 fixed it. A binary unit check caught the pruning verifier deleting root children when the pending state was empty. The corrected verifier preserves singletons. The first audit started before gap.json existed and was restarted. No decision rule changed.

## Results

### Fixed comparison and Follow-up A

The two physical readings agreed on all 1,036 trigrams. After dropping raw 0 and 24 body clocks the nine panels supply 811 labels. There are 244 eligible cuts. Columns below use the original left panel for cut counts and medians. Renaming does not change interior losses.

| Join | Cuts | Median | Loss | Renamed |
|---|---:|---:|---:|---:|
| E1 to W1 | 11 | 7 | 5 | 6 |
| W1 to E2 | 15 | 3 | 2 | 2 |
| E2 to W2 | 30 | 4 | 8 | 5 |
| W2 to E3 | 14 | 4 | 3 | 5 |
| E3 to W3 | 49 | 3 | 6 | 5 |
| W3 to E4 | 36 | 4 | 4 | 3 |
| E4 to W4 | 31 | 6 | 6 | 4 |
| W4 to E5 | 32 | 4 | 6 | 7 |

E5 supplies 26 cuts with median 5.5. The original sum was 40, the renamed sum 37. The original mean of 5 had 1,961 and 1,976 draws at or below it out of 1,999. Original lower tails were .981 and .9885, renamed .871 and .924. All adjusted values were 1. Strict wins were 3 and 4. **C passed** with 24/24 recoded and 0/24 continuous hits. Random phase and distinct-name choices leave the uninterrupted periodic control equivalent under relabeling, so these 24 negatives cover one pattern. The rendered-digit reconstruction and integer-transition parser reproduced all 49 packets, including the two Eye draw arrays.

| Reference | All cut combinations | Expected mean | Exact lower | Exact upper |
|---|---:|---:|---:|---:|
| Left | 121,267,238,400 | 4.24205 | .97509 | .04727 |
| Right | 286,631,654,400 | 4.08383 | .98892 | .02267 |

The exact left-null chance of six strict wins alone is .01218. The two upper tails point in the opposite direction from the prediction. They were examined after the fact. The two references share panels and are dependent.

### Follow-ups B, C and J — Endpoint controls

| Reference | Size | Mean loss sum | Upper tail for 40 | Mean shared-label sum | Upper tail for 75 |
|---|---:|---:|---:|---:|---:|
| All orders | 362,880 | 38.00 | .3223 | 70.00 | .1625 |
| Fixed E1 and E5 | 5,040 | 37.29 | .2522 | 71.43 | .2558 |
| No self-match | 16,687 | 37.44 | .2682 | 71.49 | .2598 |
| Independent panel names | 9,999 | 38.21 | .3623 | 69.54 | .1848 |

All 16 adjusted tails were 1. Subset recursion reproduced the enumerations. In 999 panel shuffles keeping counts and forbidding adjacent doubles, 9 passed the primary rule. The mean sum was 41.61. The observed excess over expected left/right sums was 6.06/7.33, compared with shuffle means 1.68/2.14. Upper tails for the raw sum and these two differences were .687/.184/.143. Shared-name analogues gave .453/.146/.117. Smallest Holm value .702. These results give no support to a reverse effect.

In J, mark each shared label in a left phrase of length at least two or its pending prefix. Among remaining shared labels, those with a singleton entry are interchangeable, as are those without one. Permuting either group preserves the complete trie and current node. Enumerate preimages of marked labels and the singleton group, weighting by both group factorials. Across eight joins 12,554 representatives sufficed. Inverse mapping on the left reproduced every count, and 6,561 ternary inputs agreed with brute force. Exact expected total 39.237, observed 40, lower/upper .8267/.4224, both adjusted .8448. The particular label correspondence is unexceptional even given shared positions.

### Follow-ups D, E and G — What the dictionary remembered

Across **all 252** original windows, the right side never traversed an old dictionary edge at depth two or greater. Removing those entries while retaining the pending path changed zero scores. Forcing a fresh root with the left dictionary retained changed one join (W4 to E5, 6 to 5) and 38 interiors. With that restart, keeping only singleton entries gave identical totals of 39 across joins and 989 across interiors, still three wins. Two joins and 67 interiors had a common adjacent pair, but occurrence alone does not ensure dictionary use. By contrast all 252 continuous motif windows used longer entries. Both pruning implementations agreed at 16,388 binary cuts.

At every equal half-width from 1 through 37, there were at most four strict wins. Minimum lower tails were .1120/.1059 at width 7, minimum upper tails .0114/.00887 at 26. All 148 Holm values were 1. Over every nonempty left and right length there were no old multi-label hits in 1,151,335 interior contexts. At panel breaks 2,886 of 66,590 contexts had such hits, all with a match wholly on the right. Counts by join were 658, 0, 0, 952, 210, 0, 0, 1,066. These are overlapping contexts, not independent observations. Direct, interval and pair-based counts agree.

Of six repeated pairs inside retained panels, five lack an earlier occurrence of their first label before the first pair. E3's ranks (58,56) occur at retained offsets 43 and 92. Of 40 starts allowing an earlier 58, only 20–39 insert that pair. All 40 consume the later 58 as the end of (4,58), so none reuse the pair. In N, 483/999 packets also had zero qualifying interiors. The interior, join and proportional difference tails were .484/.328/.295, all adjusted .885. No evidence that this absence or asymmetry is unusual.

### Follow-ups F, H and I — Sensitivity to the planted change

Detections out of 24 per cell. Same means independently reordering a common block, new means independently drawing its labels.

| F substitution rate | Continuous | Phase reset | Same | New |
|---|---:|---:|---:|---:|
| 0 | 0 | 0 | 24 | 24 |
| .25 | 0 | 1 | 19 | 24 |
| .50 | 0 | 0 | 7 | 24 |
| .75 | 0 | 1 | 1 | 9 |
| 1 | 0 | 1 | 0 | 0 |

Among all 64 clean phase pairs, eight gave loss 9 and 56 gave 10. Same-vocabulary changes met the sensitivity target through .25 noise and new vocabularies through .50. At .75 the new arm averaged 50.37 different labels and 86.78 distinct adjacent pairs per retained panel, versus 55.33 and 88.44 on E. This comparison illustrates the difference in repetition density. It does not estimate Eye power.

| H repeated sites per 32 | Continuous | Same | New |
|---|---:|---:|---:|
| 4 | 0 | 0 | 8 |
| 8 | 3 | 0 | 14 |
| 16 | 0 | 1 | 24 |
| 24 | 1 | 1 | 24 |
| 32 | 0 | 0 | 24 |

H at eight sites failed negative calibration and remains UNCLEAR. At 32 sites the same-label plants shared an average .953 adjacent pairs across joins versus 31 at interior cuts. Nevertheless, for any two permutations of the same w distinct names, the first half inserts w singletons. The second half consumes consecutive pairs because each initial already exists and no pair can recur within that half. It charges a final singleton if odd. Loss is therefore floor(w/2), regardless of order. All 46,233 permutations through eight names passed with the first half fixed by symmetry. At w=32 this gives a constant 16 even with complete reordering.

Fresh I cases gave 483 neither, 18 gap only, 11 contiguous only and zero both. Paired two-sided p=.26493. Only 336/512 recoded positives fired. The gap effect is unresolved. The 97.75-second audit reproduced all 480 F, 360 H and 1,536 I decisions from regenerated packets with independent parsing and step-down tests.

## Limits

The calibrated miss applies to cheaper LZ78 resets under this framing. Interior cuts overlap and do not give independent samples of a cipher. A continuous stream can lose phase when 24 clocks are discarded. The controls demonstrate sensitivity to very repetitive recodings and an exact failure mode for order changes. They cannot rule out genuine boundaries, another parser, a dictionary inside an encoder or an underlying common plaintext. No entropy estimate, key fit, text selection or gate attempt.

I stopped before the hour because the primary comparison, every feasible common width, every available prehistory and endpoint, all panel orders, exact conditional name matches and planted order counterexamples settle what this statistic can establish here. Larger resamples cannot remove the proven order ambiguity. Switching estimators or assuming a new plaintext model would change the question.

## Next

No further W528 run proposed.

WORK_SUMMARY id=W528 verdict=NOTHING readable=no gate=none eye_data=yes minutes=14
