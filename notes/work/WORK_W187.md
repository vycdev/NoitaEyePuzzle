# W187 — Calibrate the East–West overlap against all side splits (Codex worker, GPT-6.2 Sol, 2026-12-03 22:27:59–22:51:53 UTC)

## Result

The published East–West overlap rose from 0.069 raw to 0.478 with pooled bins and to 0.544 and 0.567 with separate side bins. The rebuild matched every published number and the independent physical replay.
The best side-conditioned gain was 0.089. The physical split ranked 24th among 45 scorable assignments. The pooled binning jump was slightly smaller than the median jump under the same coverage rule.
Tie order changed the physical rank materially. The band holdout's apparent gain over global bins disappeared for the local variant when both charts used column-specific bins.
The source's odd bands 7 and 9 are unsupported, and only E3 reaches the actual next pair at top row 10. The missing neighboring comparison makes W187 UNCLEAR.

## Test as fixed before running

Frozen 2026-12-03T22:29:29Z, before reading or scoring the derived Eye inputs. F2251-20 and F2245-75 already identify the physical split's published ladder. I2251-2 is unrun in `notes/IDEAS.md`. The targeted identifiers and descriptions have no exact split test in `data/research-map.json`. `notes/ROWLAYOUT_20261126.md` established the physical weave for a seam test. W187 adds the full relabelling comparison, controls and independent replay.

- Inputs are only `data/derived/messages.json` and `data/derived/trigrams.csv` in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use the source weave and first-occurring B `(5,49,75,54)` or C `(62,13)` motif to trim through the motif, with B winning a start tie. North/south marks here mean physical upper/lower rows only. The source band identifier is the zero-based top physical row, so 8 means rows 8–9 and `row_pair=4` in the local CSV. Build each sequence by sorting the shared physical columns of the retained vertices in the band and encoding `5*top+bottom`. No padding or cross-panel transitions. [Pinned rule and helpers](https://github.com/CptButtocks/NoitaEyes/blob/1ebb59c/NoitaEyes.Tests/HypothesisTests.cs#L8193-L8259)
- Assign each split's five labelled panels to the East slot and four to the West slot. Score only the intersection of columns at which at least four assigned East and two assigned West sequences have a value. Include all existing band columns, including unscored tails, in frequency training. Rebuild side maps separately for every split. Pooled and side-conditioned global maps use the top 8 and next 8 of 25 possible values by descending counts and ascending numeric value. Pooled and side-conditioned per-column maps use top 2 and next 2 of observed values by the same ordering. Take the unweighted mean of column set Jaccards.
- Require the nine F2251-20 outputs at their published precision, the 15 published raw, pooled-global and pooled-column entries, and all three pooled-global bin memberships. Include pooled global (3,3), (4,4), (5,5) and pooled per-column top-two and mode as historical checks only. Follow source rounding for the display checks, including where it rounds column fractions before averaging. Top-two ties and zero-count fallback prefer high, mid, then low. Use unrounded fractions for ranking. [Published raw column scores](https://github.com/CptButtocks/NoitaEyes/blob/1ebb59c/experiments/body-column-jaccard.md) · [Pooled bins](https://github.com/CptButtocks/NoitaEyes/blob/1ebb59c/experiments/body-column-binned-distribution.md) · [Side-specific bins](https://github.com/CptButtocks/NoitaEyes/blob/1ebb59c/experiments/rowpair8-side-conditional-bins.md)
- Primary null enumerates all `C(9,5)=126` panel assignments. Per split take the larger of side-global minus pooled-global and side-column minus pooled-global. If tied, use side-global for the neighboring check. Compare the physical maximum to every null maximum with `>=`, counting ties. Empty score support is undefined, with the inclusive rank numerator counting evaluable scores only. Report `rank/126` with unsupported counts and `rank/evaluable` conditional on having support. The former incorporates the eligibility constraint, so it cannot by itself isolate a value effect. Also report raw and pooled-global scores and the pooled-minus-raw jump for all evaluable splits.
- The queue names adjacent bands 7 and 9. Try those literal source band labels and report missing support. Also evaluate the neighboring actual physical pairs with top rows 6 and 10 using the same fixed rule and the variant selected at 8. The required lead is inclusive rank at most 6 of 126, a positive gain on both requested neighbors with eligible columns, full historical regression and independent replay. Missing neighbor support or incomplete historical replication gives UNCLEAR even if a diagnostic is favorable. Sufficient support with a failed rank or sign rule gives NOTHING. No follow-up can revise this primary rule.
- Positive and pooled controls preserve both physical row lengths in every band, use the same available-column mask and assign arbitrary numeric chart names with tied counts. Use `random.Random(18701)` for the positive control and `random.Random(18702)` for the pooled control and replay both in both engines. In the positive, shuffle 25 numeric chart names once and use two disjoint 12-label charts with the same latent column values. Each even band repeats a random permutation of 12 latent values across its columns, shared by all panels. In the pooled control, shuffle the same 25 names and independently sample each available panel cell from the common weights `25,24,...,1`. For both controls change only matched physical coordinates and preserve the original mask. Positive calibration means visible band-8 rank at most 6 of 126 with positive gain. Pooled calibration expects no rank at most 6 with positive gain. Controls are fixture checks. An isolated pooled draw cannot measure false-positive rates.
- Independent replay will reconstruct physical column pairs via CSV trigram membership joined to regenerated coordinates from the numbered individual glyph cells, then compute Jaccard via integer bit masks and rank with exact rational arithmetic. Require equality on every split and band, eligible columns, both gains and rank, and verify all CSV digit and value registrations. No fitted key, decryption, owner gate, historical answer or private fixture is in scope.

### Follow-up — Geometry, fitting and tie order

Frozen 2026-12-03T22:33:27Z after the main rank was known and before running these variants. All use source band 8 and its original shared 15 columns, with training tails retained unless specified. The frozen W187 verdict stays governed by the test above.

1. Reprice the main maximum under two calibration changes, each reported separately. First keep the pinned 4/2 support but subtract pooled per-column from side per-column, leaving side-global minus pooled-global as before. Second keep the original two gains but allow any 5/4 assignment with at least one band donor per side on the fixed 15 columns. Report exact tail by the active East/West counts, including the 4/2 stratum, and independently count the combinatorial multiplicity due to band-absent panels. A rank of at most 5% of the relevant denominator is the nominal descriptive cutoff for each change. These changes expose dependence on baseline and availability without adding new bands to the primary menu.
2. Audit tie order with 512 uniform common bijections of 0–24, generated by `random.Random(18703)`. Refit all maps after each numbering change under pinned 4/2 support. Report gain signs, median and range of physical ranks, and how often the rank is at most 6/126. Prove what the side-column score depends on after the within-side bins are refit and verify that result over every observed 4/2 split-column. The physical/raw and local side scores must be invariant under all renamings. Pooled globals can move when a tie crosses a frequency cutoff. The renamings audit convention sensitivity and are not an independent panel null.
3. Cross-fit by withholding one band donor from each assigned side in turn. At pinned 4/2 support this gives eight folds per split. Train pooled and separate side maps on the other four active panels at all available columns and score the two withheld values in each of the 15 shared columns. Use the same rank rules for global and local, with the published low-bin fallback for unseen column values. Each scored Jaccard is zero or one because each side has one withheld value. Compare side-global to pooled-global and side-column to pooled-column under the same training fold and rank the larger gain inclusively over the 45 supported labels. Report outcomes and joint local-unseen coverage in addition to the gain. Run both fixed controls through the same cross-fit. A follow-up transfer lead requires a positive physical maximum gain, nominal tail at most .05 among supported splits, and a positive plant separating from the pooled fixture. If panel multiplicity makes that threshold unattainable, report the attainable rank grid and treat the cross-fit rank as descriptive. Independently count the eight folds and check every prediction and exact rank with the CSV reconstruction.

### Follow-up — Within-panel alignment controls and synthetic calibration

Frozen 2026-12-03T22:33:27Z before generating any follow-up draws. These tests use source band 8 with the pinned column support and two-variant maximum from the main test.

1. Under a positional null, change the 15 shared columns only. Keep unscored training tails and each panel's shared-column histogram fixed. Run 2,047 independent draws of uniform within-panel permutations (seed 18704) and 2,047 independent draws of within-panel circular rotations (seed 18705). The second null also preserves cyclic order. For the physical split, score the two variants anew, use the larger gain and count upper tails with `(1+count)/(2047+1)`. Holm-correct the two tests. A positional lead on this statistic needs corrected p ≤ .05 in both arms. Report pooled-global minus raw descriptively. A null difference would concern column alignment conditional on each panel's contents, independently of whether real East/West labels stand out. Replay the first and last 16 draws of each arm and the observed statistic by a fresh implementation with exact arithmetic, and record deterministic generator checks for all draws.
2. For band-8 power and false positives, use the exact six-panel availability and row lengths. Each generated column has a common latent class drawn uniformly from 12 classes. Each panel cell independently uses that class with probability `q`; otherwise draw from the common weighted 25-label background used by the fixed pooled plant. A common-chart arm encodes the class identically on both physical sides. A separate-chart arm encodes it with two disjoint 12-label charts. Randomly renumber the chart once per packet. Generate 256 paired packets at each `q` in `{0, 0.25, 0.5, 0.75, 1}` with seed 18706. Use the same latent draws, cell choices and background values for the two arms. Count positive gains at the historical rank floor ≤6/126 in each arm, and report conditional ranks and controls by dose. The practical criterion for a useful screen in this simulation is at least 75% hits at `q=1` separate-chart with at most 15% hits in each common-chart arm. This is a declared performance yardstick on a particular synthetic mechanism. Check the `q=0` arms for exact equality. Replay the first four packet pairs per dose with independent arithmetic and require exact gains and ranks.

### Follow-up — Exact rotation and what the local score measures

Frozen 2026-12-03T22:37:38Z after seeing the sampled controls. Compute the exact rotation upper tail for the same maximum gain. A common rotation of all six prefixes preserves the multiset of scored columns and every training histogram, so fix the E2 prefix rotation at zero and enumerate the `15^5` distinct relative rotations with equal multiplicity. Verify an independent exact count of the pooled score, both gains and the tail. Compare the sampled tail to the exact tail as a calibration check, retaining the previous Holm rule with the other positional arm. Also compute the exact distribution of the number of columns with at most two East values if four of six values are independently reassigned to East in each column. This preserves the pooled column multisets. Convolve the 15 per-column laws, including ties, and compare the side-local score's two-sided equal-tail probability at nominal .05 as a diagnostic of how East diversity contributes. Independently enumerate the same event across the 15 possible fixed active splits to account for panel-level dependence. For the holdout arm, count matches where both held-out labels were observed in their corresponding training maps, treating abstentions as zero contributions. Compare the side-local and pooled-local counts on the same 120 queries, then rank their difference over the supported split menu. Again require positive gain and nominal tail at most .05 for a transfer lead. A replay must account for matched but jointly unseen predictions separately from both-known matches.

### Follow-up — Exact average over chart ties

Frozen 2026-12-03T22:38:50Z after the 512-renaming sensitivity check. Under pinned band-8 coverage, take the expectation of the pooled-global and side-global column Jaccards under a uniform shared numeric priority order across the 25 marks. The same priority order breaks all ties within one draw, including across the two sides. Take the two expected gains over expected pooled-global, then rank their maximum over the same 45 labelled assignments. The side-column term is exactly invariant. This statistic is the maximum of the two expected gains, with a preselected transfer cutoff of inclusive rank at most 5% of the scorable denominator if attainable, and descriptive rank otherwise. Use exact permutation counts over the frequency tie groups that affect a column. Independently brute-force a deterministic set of at least 24 eligible small unions (up to seven marks), compare overlap-group and one-group controls, and compare the physical pooled-global mean to the existing common-renaming estimates. A cap of 4,000,000 memoized states for any one column or 600 elapsed seconds for the calculation gives UNKNOWN for this diagnostic. This is a new post-primary statistic, with no change to the published numeric tie order or W187 verdict.

### Follow-up — Correct for band selection and test transfer between bands

Frozen 2026-12-03T22:42:01Z. Enumerate every physical row pair below the first physical pair, as supported by the corpus dimensions. Exclude top row 0 in advance because the common opening occupies it. Keep the 4/2 coverage thresholds and evaluate all 126 labelled partitions. In one arm, train the original bins within each scored band. In a second arm, leave the scored physical band entirely out of training. Train pooled and side-specific frequencies on every other available band including training tails. For local maps pool training bands by the same column index. A column or value unseen at training time receives the low bin. Apply unchanged bins to the held-out band and use both side variants' gains over that band's pooled-global baseline. Evaluate two maxima across the full eligible band menu. For a targeted W187 lead the comparison uses the physical band-8 gain against each split's maximum across bands and variants, with a joint Holm .05 correction across the in-sample and held-out comparisons. Report per-band held-out gains, within-band ranks and the overall maximum ranks descriptively. Replay both full Eye menus from independent physical coordinates and CSV with exact fractions.

Transfer controls use the same physical band widths and masks. Generate 32 packet pairs with `random.Random(18708)`. Each packet chooses one common latent class for each column index across all bands and a common randomly numbered 25-label chart. For each present band cell independently use the latent class with probability .75 or draw the same weighted pooled background used above. Pair all noise and latent choices across a common-chart arm and a disjoint side-chart arm. Run the leave-band-out menu identically. A strong positive control is at least 16/32 separate-chart packets reaching rank ≤6 for physical band 8 against the entire held-out menu when gain is positive. Pooled calibration expects at most 4/32 in the common-chart arm at the same floor. Replay four packet pairs with independent arithmetic. This probes transfer under a shared column profile and reports whether the procedure can see that alternative at this geometry.

### Follow-up — Compare like-for-like held-out charts

Frozen 2026-12-03T22:47:10Z after the pooled-global benchmark gave a low nominal rank in the cross-band holdout. Use the same all-band holdout fits and coverage but subtract pooled-local from side-local and pooled-global from side-global. Compare the larger physical band-8 gain to the same maximum over both variants and all held-out bands for each assignment. Keep the 6/126 floor as a diagnostic and report the pooled-local-minus-pooled-global tail with its own maximum across bands. Keep the full Eye menu and the same 32 paired controls so the change in calibration is attributable to the comparison. Independently refit all Eye scores from the CSV and replay four pairs. Also compare the physical Jaccards by assigning unseen values dedicated disjoint categories in the two sides. With the union denominator retained, those values can never create a cross-side match. Separately report coverage of training-known marks. The latter is descriptive and is limited to the four band-8 charts already in the menu.

### Follow-up — Does the pooled column chart transfer at its own position?

Frozen 2026-12-03T22:48:34Z after observing that held-out pooled-local and side-local scores tied. Fix the physical E/W split and band-8 columns 0–14. Train pooled column charts only on top rows 2, 4 and 6. Restrict the training chart indices to their common prefix with all 27 contributing panels and bands at every index, so shifts preserve training sample size. Score the actual column charts against every joint circular shift of that prefix and 2,047 uniform permutations of its chart positions (seed 18709). Use the same score with low-bin fallback and with side-disjoint unseen categories. Compute inclusive exact shift tails and plus-one shuffled tails. A position-specific result requires both kinds of tail to pass Holm .05 over these four comparisons. Validate simple positive and pooled controls with seed 18710 and the same mask. For the positive draw two distinct leading labels at each training column with counts 12 and 12 plus three distinct distractors, then use one leader on each side in the held-out column. The pooled control repeats the first training column's chart and leaders at every position. Expect unique best physical shift for the positive, and a complete tie for the pooled fixture. Independently replay the exact shift menu and all shuffled-score totals with column histograms and exact sets from the CSV reconstruction. This tests the remaining positional explanation for the held-out gain, with physical side assignments fixed.

## What was run

Run these commands from the repository root with Python 3.9.6. Each uses the frozen settings above.

```sh
python3 -B scripts/work/W187/overlap.py
python3 -B scripts/work/W187/replay.py
python3 -B scripts/work/W187/followup.py
python3 -B scripts/work/W187/followup_replay.py
python3 -B scripts/work/W187/exact_alignment.py
python3 -B scripts/work/W187/tie_average.py
python3 -B scripts/work/W187/band_transfer.py
python3 -B scripts/work/W187/column_projection.py
```

The primary and geometry replay took 1.39 s and 7.23 s. The replay matched 3,108 individual eyes, 1,036 triangles and all 16,176 scored columns across the Eye, positive and pooled arms, including the exact split ranks. The geometry and transfer follow-ups took 23.67 s and 7.08 s for their replay. The exact rotation and tie-average programs took 15.52 s and 2.55 s. The band holdout and its matched-baseline rerun took 106.42 s and 107.02 s, including controls and independent replay. The final column-position check took 0.20 s. The only Eye inputs were the two derived corpus files. The primary command regenerates the two physical synthetic fixtures in the generated directory.

## Results

| Top physical row | Panels with columns | Physical columns | Scorable splits out of 126 | Physical maximum gain | Inclusive rank |
|---|---:|---:|---:|---:|---:|
| 6, the preceding real pair | 9 | 39 | 126 | +7/78 | 84 |
| 7 | 0 | 0 | 0 | — | — |
| 8 | 6 | 15 | 45 | +4/45 | 24 |
| 9 | 0 | 0 | 0 | — | — |
| 10, the following real pair | 1 | 0 | 0 | — | — |

Band 8 has panel lengths `0,0,21,0,39,30,22,24,15` in natural order. All 45 scorable labelled assignments use precisely 4 of the 6 donors on the East side and have the same 15 scored columns. Each of the 15 active assignments occurs three times because the fifth East label can go to any of three panels without band support. The exact rank is 24/126 across the total menu and 24/45 conditional on support. Six active donors impose a smallest possible conditional tail of 3/45 = 1/15. The physical raw overlap was the lowest of the 15 distinct donor assignments. At row 6 the same winning side-column variant gave a positive gain.

| Band-8 score | Physical E/W | Median of 45 scorable labels | Range across scorable labels |
|---|---:|---:|---:|
| Raw | 0.068889 | 0.094444 | 0.068889–0.151111 |
| Pooled global 8/8 | 0.477778 | 0.533333 | 0.444444–0.677778 |
| Side-global 8/8 | 0.544444 | 0.611111 | 0.500000–0.733333 |
| Side-column 2/2 | 0.566667 | 0.533333 | 0.500000–0.566667 |
| Pooled global minus raw | 0.408889 | 0.434444 | 0.365556–0.565556 |
| Larger side gain | 0.088889 | 0.088889 | −0.144444–0.211111 |

The historical display checks also matched pooled global 3/3, 4/4 and 5/5 at 0.533, 0.456 and 0.511, pooled-column 2/2 at 0.478, top-two at 0.555 and modal agreement at 4/15. The exact top-two average is 5/9. The source rounds its column scores before averaging that statistic. All three global 8/8 bin memberships and the three published per-column score lists matched.

The fixed separate-chart plant reached +1.000 at rank 3/126, or first among 15 distinct scorable masks. The pooled fixture reached −1/18 at rank 36/126. Both controls retained the same physical row lengths and used shuffled numeric chart names. Both had ties in the global counts. The pooled control also had ties in all 15 scored columns. [Primary receipts](../../results/work/W187/primary.json) · [Independent replay](../../results/work/W187/replay.json)

### Geometry, naming and positional controls

- Matching the side-column gain to its pooled-column baseline gives rank 21/45. Scoring the fixed 15 common columns with any nonempty donor split gives 94/126. In the latter calculation all 60 labels with three active donors on each side tie or exceed the physical gain. Side sample size affects the statistic materially.
- Across 512 common renumberings, the physical rank ranged from 3 to 45 among the same 45 labels. Seventy-two crossed the nominal rank ≤6 floor. Exact averaging over all tie priorities gives pooled global 0.515278, maximum gain 0.051389 and rank 15/45. The exact average used 450 column calculations, 24 independent brute-force checks and three finite tie controls. [Exact tie average](../../results/work/W187/tie_average.json)
- With 4/2 coverage, the side-local West set always contains only the high bin. East contains only high if it has at most two observed values, and high plus mid otherwise. The score therefore assigns 1 or 1/2 solely by East's within-column diversity. There were two such low-diversity Eye columns. Fixed-panel relabelling gave two-sided tail 2/15. Independent assignments within each column, preserving its pooled marks, gave 742/1875.
- The shuffled-column and shifted-column upper tails for the maximum gain were 525/2048 and 610/2048. Two exact implementations with different anchor panels exhausted the 759,375 relative rotations and returned 203,655 at or above the observed gain, giving exact p = 0.268188. Substituting it for the sampled rotation tail gives Holm-adjusted p = 0.512695 for both arms. [Exact positional receipt](../../results/work/W187/exact_alignment.json)

### Holdout and synthetic checks

In the 120 within-band held-out queries the Eyes gave 47 side-global matches versus 42 pooled. The side-local and pooled-local variants each had 86 matches. All 86 side-local matches were jointly unseen locally and assigned the fallback. Requiring both values to have appeared in their training maps yields 0 side-local matches and 7 pooled-local matches, a gain of −7/120 at rank 30/45. The fixed positive fixture gave a +19/30 global gain at rank 3/45 in the original holdout. The pooled fixture ranked 39/45.

| Fraction of latent-class cells | Common chart hit count out of 256 | Separate charts hit count out of 256 |
|---:|---:|---:|
| 0 | 38 | 38 |
| .25 | 21 | 69 |
| .50 | 20 | 237 |
| .75 | 28 | 255 |
| 1 | 0 | 256 |

The paired simulation met both calibration floors. Even without a side difference, the conditional hit rate was 38/256 for the fully pooled background at the historical 6/126 floor. The strong separate-chart arms show the test can detect that particular simulated effect. The independent replay matched all 5,400 held-out queries, both positional-draw digests, 64 of their position scores and 40 power packets. [Follow-up receipts](../../results/work/W187/followup.json) · [Follow-up replay](../../results/work/W187/followup_replay.json)

### Transfer between whole bands

| Comparison at band 8 | Physical gain | Inclusive rank after taking each split's maximum across bands |
|---|---:|---:|
| In-band fits, both side variants over pooled global | +4/45 | 120/126 |
| Hold out band 8, both side variants over pooled global | +4/15 | 2/126 |
| Hold out band 8, match each side variant to its pooled counterpart | +7/90 | 27/126 |
| Hold out band 8, pooled column versus pooled global | +4/15 | 12/126 |

The original held-out rank corresponds to Holm p = 4/126 across its two frozen band-menu tests. On the observed split the side-local and pooled-local held-out scores were exactly 11/15. The held-out side-global and pooled-global scores were 49/90 and 7/15. When unseen categories cannot match, pooled-local scored 11/30 on 68/90 training-known marks and side-local scored 247/900 on 50/90 training-known marks. With matched baselines the separate-chart controls passed 29/32 and the common-chart controls passed 1/32, compared with 28/32 and 1/32 under the original baseline. The pooled-local comparator accounts for the observed local gain. [Band menu, fits and controls](../../results/work/W187/band_transfer.json)

Against alternative pooled column positions, the unshifted score ranked 1/31 with low-bin fallback and 2/31 with disjoint categories for unseen marks. The Holm-adjusted shift tail was 2/31 for both scores, and the Holm-adjusted shuffled tails were 69/2048 and 15/512. The positive fixture was uniquely best at the correct shift and the pooled fixture tied at all 31 shifts. The declared two-null transfer criterion did not pass. [Pooled column projection](../../results/work/W187/column_projection.json)

## Limits

The source coverage is decisive for the neighboring check. Both odd labels lack physical pairs, and the following real band supplies only one panel. The work rules classify that incomplete replication across bands as UNCLEAR despite the ordinary primary rank and the complete published row-8 regression. The exact ranks condition on these nine panels and chosen geometry. They do not model an independently sampled panel population or exclude any cipher family. Synthetic power is conditional on the specified shared-profile plants. These are structural comparisons with no decryption or owner-gate run.

The work finished before an hour after testing every eligible body band, both types of holdout, the exact tie-order average, every relative rotation and the effect of matching the held-out baseline. The existing panels provide no way to supply the missing neighboring coverage, and more draws from the same nulls would leave that limit in place.

## Next

The missing comparison would require independent panels with comparable later bands. The fixed matched-chart replay would take a few minutes on such a corpus.

WORK_SUMMARY id=W187 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=24
