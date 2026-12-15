# W808 — Do nearby returns to the same shuffle count repeat a card? (Codex worker, GPT-6, 2026-12-15 01:52:23–02:46:09 UTC)

## Result

- The best of four direction rules gave 15 repeated glyphs on 950 short returns in the Eyes. The same-lag baseline was 13.16.
- Neither shuffle test found an excess. The largest lower-tail rank across the 16 two-exchange practice distributions was 8/5,000 (0.16%).
- Every distribution passed the control requirements. A second sampling method confirmed the result.
- The result challenges those practice models. Deliberately suppressing nearby letter repetitions erased the effect, so the deck rule alone does not guarantee it.
- This was a structural test. Nothing was decoded.

## Test as fixed before running

The primary test was fixed before scoring. Each follow-up was written before its own run. All nine panels, their openings, the deal and earlier misses are public. This is a Tier 1 structural screen, with no text selection, key fitting or recovery gate. Targeted searches of notes/IDEAS.md and data/research-map.json for signed counts and walks, balanced intervals, same height, shuffle direction, inverse shuffles and short returns found earlier short-gap and reader studies but no duplicate. [W796](WORK_W796.md) Follow-up 2 compared even and odd lags. Follow-ups 7 and 9 averaged projected coincidences over unknown moves and many clock gaps, with only 347/500 fixed controls rejected jointly at two exchanges in Follow-up 9. [W773F](WORK_W773F.md) tested other statistics with a direction independent of the printed card. Here the sign is visible and only short differences of signed counts matter.

* Follow batches 46 and 54. Reconstruct the nine panels in natural order from data/derived/trigrams.csv against messages.json, replay results/work/W671/deck.json and check both decks, the external c0 deal, 66,5 and the prefix tree. W796 core via W777 model uses only those data, the two public Kalevala texts and results/eye_passage_context_atlas_20261029/ATLAS.json (validation only in N, copy links in Follow-up 8). Work paths are this note, scripts/work/W808, results/work/W808 and ignored generated/work_W808.
* Sign of glyph g is +1 for even initial slot or slot <41 in D9 or D, −1 otherwise. Four splits. Complementing a split negates all heights and leaves every return unchanged. D at 82 and 83 draws is the same deck. At raw c use the sum over c1 through c−1, reset per panel. For d in 2,4,6,8,10,12 take every pair (c,c+d) in a single panel with c≥51. Pool counts separately by lag over panels. N counts pairs, H equal heights, G equal cards and J both. Use the exact maximum over splits of Σ(J−HG/N). Retain first returns and returns with an earlier internal return separately, using the same lag baseline G/N for both. They partition the score and have no vote in the decision.
* Use the 16 W796 Follow-up 9 laws at k=2, crossing W773 N English/Finnish texts, independent probability .5/1 of marking each letter, c1/c3, D9/D. Reset each panel. Use a uniform feasible permutation S and uniform ordered reader bank R disjoint from S(R). Emit at r, gather by S or its inverse, then apply T_r. Each marked reader gets two fixed uniformly paired disjoint exchanges, redrawn until neither neighbor of r goes into R under T_r. Condition c1 on 66 then 5. At c3 preserve that pair, discarding keys with a 5 on any first read. Cycle the two splits and both orientations within each law. Use separate labelled streams from 808 and allow common draws across laws.
* At c1 we can force the opening exactly by slot renaming. With the prescribed sign of 66 fixed for the first move, the two emitted slots before renaming are distinct. Their ordered pair is uniform by conjugation symmetry of the entire key law. Map them to the two target slots by a uniform completing bijection, transporting S, R and T. This samples precisely the conditional law because the first two reads need only the prescribed first sign. Verify against the W796 class construction and physical motion. For the c3 seam use rejection directly. For fixed controls use an unchanging direction alternating forward/backward by accepted packet, with the same opening conditions. No new encoder.
* Controls first. Take 4,999 fresh accepted generating-split scores per law. For 500 fresh own and 500 fresh fixed controls **per law** score the four-split maximum, as for the Eyes. Inclusive lower p=(1+# references ≤ maximum)/5,000. Power requires ≤10 own and ≥450 fixed rejections per law at p≤.01. The generating split is bounded above by the maximum so the lower comparison is conservative. Require all 16 for a joint challenge to this union of laws. Check by direct balanced intervals, independent counts and physical location replay for at least 100 packets per law.
* On each of eight common body renamings and eight random heads, then on the Eyes, compare the maximum with 1,999 fresh common permutations of slots 0…73 in both decks (keep tails), and separately 1,999 fresh common bijections of all 83 glyphs at c1 onward (keep c0). Recompute all signs and the maximum. Inclusive upper p=(1+# maxima ≥ observed)/2,000. With power, both upper tails ≤.01 give a structural candidate. NOTHING requires power, all 16 lower tails ≤.01 and no such excess. Otherwise UNCLEAR. Controls do not add target trials. No pooling tails or switching statistics. Follow-ups cannot change this decision.

### Follow-up 1 — independent conditioning and more exchanges

Fixed after the primary ranks. Replicate k=2 by W796's **rejection** method, and ask how far the identical test reaches for k=3,4,6,8 exchanges. These five comparisons are separate sensitivity checks. Draw fresh W773 N texts, S, R and marks, sharing them across k and frames but drawing the legal matchings separately. Use the original even-positive representative for signed draws, and the same representative class checks for constant-direction controls. At c1 accept even then odd for D9, even then even for D. At c3 reject slot 5 or 68 respectively as a first read. Use a uniform class-preserving map to realize the opening at the intended split. Swap S and its inverse when transporting an even-positive simulation to a majority-negative rule. For fixed controls keep the chosen physical direction. Recheck transported samples. As before take 4,999 accepted generating scores, 500 own maxima, 500 constant-direction maxima (alternate signs). Allow 23,000/2,800/2,800 proposals per language, unfinished rows UNKNOWN. Use the same power thresholds and report nominal lower ranks, plus a conservative cutoff 10/5,000 (.01/5) for any separate challenge across k. No new split or target selection.

### Follow-up 2 — what survives the exchanges?

Fixed after the primary ranks, before decomposition. On all primary reference draws, track the first card of each balanced interval. Count same-letter endpoints, cards untouched by exchanges, touched cards that come back to the same reader and equal glyphs at different readers. With no touch, balanced motion must return that card to its own reader, hence J iff the two letters agree. Check this by tracing the trajectory and by a second mask of exchange endpoints carried back by inverse permutations. Partition J and its excess by these categories. Separately tabulate first/intermediate return contributions on all four Eye splits and on the generating split by law. These are descriptive accounts of the fixed result only.

As a check on the small number of observed repeats, take the bottom decile of reference packets by total G within each law (499 packets, resolving ties by generation order). Report the median generating score there, fraction at or below the Eye maximum, G range and number of all reference packets with G≤45. This is a stress test chosen after seeing the count, not a conditional p-value. Report the two components of the signed effect as within-lag excesses for balanced pairs with a matching reader versus all other balanced pairs, each subtracting its own pair count times G/N.

### Follow-up 3 — a different visible direction rule

Fixed before scoring the larger menu. A parity or midpoint rule could look different under arithmetic renumbering. Following W796 Follow-up 3, allow all (a x+b) mod 83 <41 on the initial slot x, with either orientation. Reflection (a,b)↦(−a,40−b) duplicates the minority set, so keep a=1…41 and b=0…82. Check uniqueness, inclusion of the primary splits up to sign, and both implementations of the score. W796 used supplied moves and early projected collisions. Here keep W808's same six lags and c≥51, unknown feasible shuffle and k=2, with one maximum over 6,806 cells. No search outside this menu.

Use fresh streams for the visible rule and slot transport on the primary independent key/text draws. For each of EN/FI × .5/1 × c1/c3, draw a uniform cell and orientation per packet. At c1 condition by slot transport as before, at c3 keep 66,5 and reject the 5 seam in the selected deck. Compare **full maxima to full maxima**, using 4,999 accepted references, 500 own and 500 alternating fixed controls per mixture. Report conservative generating-split ranks too. Use the same power cutoffs of 10 and 450, inclusive lower threshold .01 in every mixture. This examines a uniform mixture, not every generating cell separately. Repeat both 1,999-draw randomization arms with new seeds and use the same upper threshold in both for an exploratory excess. Include the 16 original batch controls, 199 draws per arm on each (stop an arm on its second inclusive crossing, proving a miss). Controls before target. Report ranks separately from the primary. Two CPU slots maximum, 28 elapsed minutes for this follow-up's scans. If capped leave unfinished comparisons UNKNOWN. Require scalar agreement on every winning cell and generating split, plus independent full enumeration on the Eyes and at least one control per mixture.

### Follow-up 4 — keep exactly 45 repeat pairs

Fixed after learning that only 12 of 79,984 primary reference scores had G≤45. Can the test still distinguish the direction choice once both models have **exactly** the same number of repeat pairs as the Eyes? This deliberately changes the source and conditions on an observed summary. It cannot count as confirmation under W773 N. Keep W773 N through c50, the same initial reader/deck rules and two exchanges. From c51 forward in each panel, if the proposed original letter is among already written letters at lags 2,4,…,12 starting at or after 51, replace it with probability 3/4 by a uniform absent letter (absent from those positions). Use a new independent coin whenever eligible. No change otherwise. The edited texts need not read naturally. Use all 16 original laws and the primary four-split score.

For each law reject packets unless ΣG=45. Cycle the generating rule by accepted packet, retaining the requested rule until a draw succeeds. Use 4,999 accepted generating scores, 500 own maxima and 500 alternating fixed maxima on fresh streams. As a sensitivity check compare full maxima with full maxima too. Before conditioning, keep the first 4,999/500/500 legal packets per stream as a descriptive control (their rule mix need not be uniform). Check that the conditioning count agrees by two methods and physically replay at least the first 100 accepted per law and stream. Use the same .01 thresholds and power rule for each comparison. Report both, with no change to the primary verdict. Cap proposals per language at 220,000 / 30,000 / 60,000, in blocks of 2,000. Unfinished comparisons UNKNOWN. Stop each stream once all cells fill. This test preserves only total G, not its six-part allocation.

### Follow-up 5 — would the two upper tests detect the right direction?

Fixed after the larger scan. The specified calibration concerns lower ranks. Separately measure sensitivity of the primary **upper** rule on the 500 own and 500 fixed packets in each law, using W808's original four splits, both randomizations with fresh streams for every packet, and the identical .01 threshold. A twentieth inclusive crossing in 1,999 is a certified miss and allows stopping the arm. Keep both arms for every packet. Count joint detections, the frequency the true generating split attains the maximum (including ties), and overlap between a positive upper result and a lower rejection. Report bounds on partial ranks only. No new Eye comparison. For a useful positive screen require at least 450/500 joint own detections and at most 10/500 joint fixed detections within a law. This is diagnostic only. Check each observed packet against the original counts and cross-check at least the first draw of each arm against scalar counting. Cap 20 elapsed minutes per language.

### Follow-up 6 — check the narrow power margin on the wider menu

Fixed after 453 and 454 fixed controls out of 500 passed the two closest margins in Follow-up 3. Use **fresh** N English, all letters marked, both frames, k=2, uniform rule and orientation over the same 6,806 cells. Repeat the larger maximum test with 49,999 references, 5,000 own and 5,000 alternating fixed cases per frame. Use 52,000/5,400/5,400 proposals, no more. Record both generating and maximum lower ranks. Require at most 100 own and at least 4,500 fixed rejections per frame with the full maximum. Give a sensitivity range for fixed rejections using ranks 440 and 560 as well as the actual .01 cutoff at rank 500. These two extra cutoffs illustrate sampling variation in a reference quantile and have no vote. No new target draw. Cap 22 elapsed minutes. This checks only the two selected mixtures and cannot regrade the primary or Follow-up 3.

### Follow-up 7 — separate the repeat count from changing the source

Fixed after Follow-up 4 lost power. Does the same thing happen when rare original N packets happen to have G=45 without deliberate repeat suppression? Focus on the four fully active English laws, the smallest original medians and the most low-G samples. No edits beyond W773 N. Sample fresh conditional packets by direct rejection. Keep exactly G=45, and a separately declared band 42–48 for sensitivity if exact sampling is scarce. Take the first 999 accepted generating-split references and the next 500 own maxima per law, plus 500 separate fixed maxima. Use even-positive at the generating deck, equivalent in the generating score to the other three orientations by symmetry. Alternate the constant direction by proposal in the separate fixed stream. Use full-maximum reference ranks too as a secondary check. Report the first 999 in each stratum only if available, keep all validation shortfalls UNKNOWN. Use .01, ≤10 own and ≥450 fixed as before, and .005 for any separate claim across the two overlapping strata. This is diagnostic within the chosen source. No further Eye statistic.

Use a compiled sampler. Replay the W773 N source against recorded Python choices, check subset ranks and counts against W777 and verify physical and direct counts on accepted packets. Cap at 8 million signed and 100,000 fixed proposals and 24 elapsed minutes for sampling. Two signed lanes of up to 4 million each may overlap when slots permit. Combine by alternating proposal index, stopping at a common completed prefix for two lanes. For a single lane use its own prefix. No counting incomplete draws. No change to the primary.

### Follow-up 8 — shifted copies as a source control

Fixed before any version P sampling. W773's other source makes all 18 atlas alignments exact plaintext copies. Those links reach beyond c50 and can reduce the independent evidence in our windows. Repeat the original k=2, four-split, 16-law comparison with W773 P as the sole change to the model. Use fresh streams and the original lower-tail and power cutoffs. The upper randomizations are source independent and stay exactly as observed. Verify all planted links and 36 starting lengths in every proposed text and use the same physical replay on every accepted packet. Test 4,999 generating scores and 500 own and 500 fixed maxima per law, allowing 5,450 / 600 / 600 proposals. Missing values UNKNOWN. This checks a source assumption only. Passing would say nothing about whether the alignments really are plaintext copies.

### Follow-up 9 — can a longer observation window resolve the loss of power?

Fixed after the k=3 power miss in Follow-up 1. The early part of a panel supplies more pairs. A longer balanced walk offers more chances to exchange the card. Test these together with one prespecified extension. Begin at c25, the first clock after the longest shared opening, and take every even lag through 24. Keep the same unweighted within-lag excess and four-split maximum. Separately report the contributions of pairs beginning at c25–50, the original c51+ pairs through lag 12, and c51+ at the six new lags. The earlier bin refers to the left endpoint even if the interval ends later. This decomposition has no vote.

Use the same accepted draws as Follow-up 1 for a paired comparison across k=2,3,4,6,8. Require exact replay of all original six-lag counts. Independently count the expanded intervals, including winner checks. Use 4,999 generating scores, 500 own and 500 fixed maxima per law. Apply the same power cutoffs and a .01/5 lower cutoff across k. Use fresh upper arms of 1,999 draws each with the maximum recomputed, also for the 16 batch controls. Require both ≤.01 for a notable excess in this extension. A difference from Follow-up 1 would describe sensitivity of the test to observation windows. It cannot change W808's verdict.

### Follow-up 10 — fresh check of the wider window

Fixed after the larger window passed at three and four exchanges on the paired data. Replicate those two results once on fresh W773 N cases, with the primary forced-opening sampler instead of class rejection. Per law and k use 19,999 generating scores, 2,000 own and 2,000 alternating fixed maxima. Allow 21,000/2,200/2,200 proposals, incomplete rows UNKNOWN. Use the same .01 control rate with proportional thresholds (≤40 own, ≥1,800 fixed). Both upper arms must remain ordinary. Require rank ≤100/20,000 (.01/2) for the all-lag c25 test in every law for a separate challenge at that k. Use a separate scalar calculation from the CSV for the observed scores, physical deck replay on the first 100 per stream, and independent interval counting.

To distinguish the effects of earlier starts and longer intervals, also give power ranges and worst ranks for the other three combinations of c25/c51 and maximum even lag 12/24 on the same fresh draws. These three comparisons are descriptive and cannot rescue a miss. Keep common text and reader draws across k. No new choices after this check.

## What was run

From the repository root with Python 3.9.6 on PATH as `python3`, the standard library, Clang C++17 and assertions enabled. Commands below reproduce the runs. All new code lives in [scripts/work/W808](../../scripts/work/W808/). No downloads, installs, plaintext selection, private fixtures or historical answers. No changes to prior scripts. An import path set by W773 selected a different `controls.py`. The first batch invocation stopped when that module tried to open the argument `batch` as a file, before any batch or Eye score. Restoring the import path after loading the helpers fixed it.

```sh
w=scripts/work/W808
sh "$w/build.sh" practice nulls extended trace affine matched upper margin natural wide fresh
python3 -B "$w/shared.py"
for l in EN FI; do python3 -B "$w/draw.py" "$l"; done
python3 -B "$w/controls.py"
python3 -B "$w/target.py" batch
python3 -B "$w/target.py" eyes
python3 -B "$w/audit.py"
for l in EN FI; do
  python3 -B "$w/extended_draw.py" "$l"
  python3 -B "$w/extended.py" "$l"
done
python3 -B "$w/trace.py"
python3 -B "$w/components.py"
for l in EN FI; do python3 -B "$w/affine.py" "$l"; done
python3 -B "$w/affine.py" eyes
for l in EN FI; do
  python3 -B "$w/matched.py" "$l"
  python3 -B "$w/upper.py" "$l"
done
python3 -B "$w/margin.py"
python3 -B "$w/natural.py" test
python3 -B "$w/natural.py" fixed 90
python3 -B "$w/natural.py" A 1345
python3 -B "$w/natural.py" B 1190
python3 -B "$w/natural.py" assess A B
for l in EN FI; do
  python3 -B "$w/copies.py" "$l"
  python3 -B "$w/wide.py" "$l"
done
python3 -B "$w/wide.py" eyes
for l in EN FI; do python3 -B "$w/fresh.py" "$l"; done
for l in EN FI; do python3 -B "$w/regress.py" "$l"; done
python3 -B "$w/verify.py"
```

[Input checks](../../results/work/W808/checks.json) cover 1,036 glyphs, 82 swaps, the three stop states 1465118639, 278659395 and 1914101305, the nine c0 labels and all 36 opening lengths including 24 and 20 in the triples. W777's bank counter passed 5,913 permutations through seven slots with 116,303 allowed subsets. Python Random uses slash-joined strings beginning with 808, followed by stream, phase, language and/or index as in the scripts. A 64-bit draw seeds each substream. C++ permutations use W796's rejection-corrected Fisher–Yates with MT19937-64. W796's class method, interval comparison in returns.cpp and independent.py's generator replay guided the new checks. The code calls W796's core, spread simulator and independent replay helpers directly. W773 N draws passages from the whole EN27/FI30 Kalevala texts with shared starts and local fork edits, without atlas copy links.

Primary times in elapsed seconds, adding commands across any overlap within the two CPU slots, were 50.15 for 13,300 shared draws, 19.63 for physical simulation and scoring, 6.08 for batch controls, 1.41 for Eyes and 49.97 for independent verification. No infeasible S redraws. There were 19,468 rejected two-pair choices and 1,186 discarded c3 seam cases counted by law. References, own and fixed samples used separate streams. Distinct laws can share source packets, so their counts cannot be combined as independent evidence. The first follow-up used 332.16 seconds for draws and 83.625 for scoring, the second 9.20 for traces, the third 56.86 for practice and 5.17 for all randomization comparisons.

## Results

### The six short gaps

The best split was even slots in D. **15** of its 950 returns repeated the glyph. The lag-by-lag baseline predicts **13.157**. Of the 2,134 remaining pairs, 30 repeated. The best split has only three repeats on first returns, all at lag four. Its modest excess comes from walks that already returned at least once. Columns below split the same score additively. A first return has no proper nonempty balanced initial segment.

| Split | First J/H | Earlier return J/H | First excess | Other excess | Total |
|---|---:|---:|---:|---:|---:|
| D9 even | 5/445 | 9/666 | 0.738 | −2.305 | −1.568 |
| D9 low | 1/425 | 9/567 | −3.344 | −0.830 | −4.174 |
| D even | 3/418 | 12/532 | −0.997 | 2.841 | **1.843** |
| D low | 6/439 | 8/711 | 2.013 | −4.231 | −2.217 |

| Lag | N | G | H for D even | J | First H | First J |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 559 | 2 | 267 | 0 | 267 | 0 |
| 4 | 541 | 15 | 184 | 6 | 62 | 3 |
| 6 | 523 | 9 | 148 | 4 | 40 | 0 |
| 8 | 505 | 6 | 129 | 1 | 19 | 0 |
| 10 | 487 | 7 | 114 | 3 | 16 | 0 |
| 12 | 469 | 6 | 108 | 1 | 14 | 0 |

All [24 lag rows](../../results/work/W808/lags.tsv) use the available right endpoints through each panel's end. N totals 3,084. The exact common score denominator is 18,243,322,852,036,555. Decimal figures are rounded after ranking.

### Primary calibration and randomizations

[Practice results](../../results/work/W808/controls.tsv) show the generating-split median and 50th sorted score (strict lower cutoff), followed by the Eye maximum's inclusive rank and the rejection counts out of 500 each. A row challenges its law only with rank ≤50, own ≤10 and fixed ≥450.

| Law | Median | Cutoff | Rank /5,000 | Own | Fixed |
|---|---:|---:|---:|---:|---:|
| EN-50-c1-D9 | 29.691 | 10.616 | 2 | 2 | 497 |
| EN-50-c1-D | 29.738 | 10.145 | 2 | 3 | 499 |
| EN-50-c3-D9 | 29.614 | 10.969 | 3 | 4 | 496 |
| EN-50-c3-D | 29.565 | 10.673 | 2 | 4 | 497 |
| EN-100-c1-D9 | 25.015 | 7.550 | 2 | 0 | 477 |
| EN-100-c1-D | 25.022 | 7.834 | 3 | 1 | 486 |
| EN-100-c3-D9 | 25.063 | 8.647 | **8** | 5 | 491 |
| EN-100-c3-D | 24.925 | 8.539 | 5 | 4 | 493 |
| FI-50-c1-D9 | 34.992 | 15.858 | 1 | 4 | 500 |
| FI-50-c1-D | 34.752 | 16.660 | 1 | 3 | 500 |
| FI-50-c3-D9 | 34.536 | 15.853 | 1 | 6 | 500 |
| FI-50-c3-D | 34.409 | 15.545 | 1 | 8 | 500 |
| FI-100-c1-D9 | 29.668 | 12.814 | 1 | 5 | 500 |
| FI-100-c1-D | 29.577 | 12.237 | 2 | 4 | 500 |
| FI-100-c3-D9 | 29.559 | 12.296 | 2 | 5 | 500 |
| FI-100-c3-D | 29.428 | 11.661 | 2 | 6 | 499 |

All 16 pass. The largest lower p was **.0016**. Each law uses one generating split because the conditional generating score has the same distribution for parity and midpoint on that deck. For D9, 66 lies in the class of size 42 and 5 in the class of size 41 for either partition. In D both lie in the larger class. Permuting within the two classes transports the move, readers and exchanges, and reversing all signs is equivalent to inverting S. These transformations preserve the sampling law. With the generating split always among the four scored on the Eyes, a lower-tail comparison to it can only lose power. Rejecting the union requires rejection of every component. No independence across components is needed.

[Eye results](../../results/work/W808/eyes.json) against [null maxima](../../results/work/W808/nulls.json) gave upper ranks **1,419/2,000 = .7095** with shared head permutations and **1,432/2,000 = .716** with common glyph renamings. Their median maxima were 3.110 and 3.155. No excess. Of the [16 batch controls](../../results/work/W808/batch.json), 15 gave NOTHING. Head 2 gave UNCLEAR with worst lower rank 59 and upper ranks 56 and 51. None gave a structural candidate.

The gather simulation and physical card-location replay agreed for all 95,984 accepted primary packets. Every interval count was checked by walking backward from its right endpoint. A balanced proper suffix exists exactly when a balanced walk has returned earlier. The [independent audit](../../results/work/W808/audit.json) rebuilt the decks by modular powers, labels from CSV, and null permutations by scalar MT19937-64. Bit masks of positive steps and binary addition gave identical N,H,G,J and first-return counts in **1,631,592** lag rows from all 67,983 observed and randomized menus. Exact rational arithmetic confirmed the ranks and control decisions.

### Follow-up 1 — sensitivity to further exchanges

The independent sampling method reproduced the worst two-exchange rank of 8. Only k=2 met both the corrected cutoff and the power requirement in every law. At k=3 the four fully active English settings lost power despite small nominal lower ranks. The same issue prevents a general claim for k=4. All 479,920 accepted cases completed. The first 100 per law, k and stream passed the transported physical check. [English table](../../results/work/W808/extendedEN.tsv) and [Finnish table](../../results/work/W808/extendedFI.tsv).

| Exchanges | Worst lower rank /5,000 | Most own rejected | Fewest fixed rejected | Powered laws /16 |
|---|---:|---:|---:|---:|
| 2 | 8 | 9 | 478 | 16 |
| 3 | 20 | 9 | 391 | 12 |
| 4 | 32 | 9 | 230 | 12 |
| 6 | 126 | 11 | 29 | 3 |
| 8 | 328 | 7 | 0 | 0 |

### Follow-up 2 — why the practice score is high

[Card traces](../../results/work/W808/mechanism.tsv) on the 79,984 reference packets agreed with the inverse masks. A balanced interval undoes the common movement in the absence of exchanges. If no exchange touches the starting card, it is back at its original reader and repeats precisely when the same letter is read. Depending on law, an average **51.83–71.58** joint matches per packet followed this path. Only 0.44–1.05 came from a touched card returning to that reader, and 1.44–2.76 from cards going to different readers. First returns contributed 5.56–9.28 excess matches and walks with earlier returns 19.43–25.71. With the same lag baseline, [untouched same-letter pairs](../../results/work/W808/components.tsv) contributed +50.17 to +68.83 per packet before offsets from the other categories. The [Eye decomposition](../../results/work/W808/parts.tsv) lacks this second contribution at that scale.

There is an important source difference. The Eyes have **45** equal-glyph pairs. The practice means were 86.45–106.67. In the 499 lowest-G packets per law the median score was still 21.16–30.55, and no score was as low as the Eye maximum. But just 12 reference packets across all laws had G≤45. A decile comparison cannot resolve whether preserving the repeat count itself would change the conclusion.

### Follow-up 3 — arithmetic renumbering

All 6,806 sign partitions were distinct and included the original four. The [wider scan](../../results/work/W808/affine.json) gave a unique maximum 12.89664 for D9, (a,b)=(33,49) up to reflection and sign. The two upper ranks were 478/2,000 and 473/2,000. All 32 batch arms reached two crossings, enough for a miss. For the eight source mixtures the full-maximum lower ranks were 1–10/5,000. The more conservative comparisons against just the generating split gave 20–242/5,000, so the distinction matters.

[Calibration](../../results/work/W808/affine_controls.tsv) gave 2–6 own rejections and 453–494 fixed rejections per 500. The generating split shared or attained the highest score on 3,287–3,851 of 4,999 draws per mixture. The empirical power criterion passed narrowly for fully active English (453 and 454). The larger menu tests a mixture. It cannot give 6,806 separate exclusions. Bit counts checked against scalar sliding windows on every winning and generating cell, with complete second enumerations for all 17 observed packets and the first case per mixture per stream.

### Follow-up 4 — the source can erase the effect

All matched samples filled after **154,000 English and 158,000 Finnish proposals** (716.95 and 731.63 seconds, overlapping). The suppression rule replaced on average 122.7 English and 133.4 Finnish letters of the 577 eligible. Before selecting on G, the signed practice means were 44.78–49.02 repeat pairs. The fixed-direction means were 41.50–42.85.

| Reference | G requirement | Eye rank range /5,000 | Own rejected /500 | Fixed rejected /500 |
|---|---|---:|---:|---:|
| Generating split | None | 4,035–4,188 | 0 | 0 |
| Four-split maximum | None | 1,481–1,651 | 2–7 | 0–4 |
| Generating split | Exactly 45 | 3,898–4,252 | 0 | 0 |
| Four-split maximum | Exactly 45 | 1,459–1,695 | 1–9 | 0–9 |

[English](../../results/work/W808/matchedEN.tsv) and [Finnish](../../results/work/W808/matchedFI.tsv) show **no power** even before conditioning. This is a counterexample to treating the primary result as a property of the deck alone. Selecting rare unedited N packets and suppressing repeats by construction answer different questions.

### Follow-up 5 — positive detection

The two upper arms together detected **7,820/8,000** signed practice packets, ranging from 478 to 499 per 500. The generating split reached the maximum on 7,987. Both upper tests also fired on 74/8,000 constant-direction packets, 1–10 per 500. Every law met the positive check. Nine signed and 49 constant-direction cases passed both upper tests while also falling in their law's lower tail. A high score relative to a packet's own relabellings can be low relative to the language model. The two questions should stay separate.

[English](../../results/work/W808/positiveEN.tsv) and [Finnish](../../results/work/W808/positiveFI.tsv) used 33,367,395 randomization draws in 51.62 seconds. Stopped arms have at least 20 inclusive crossings, giving p≥21/2,000. The tests compare the maximum of the same four splits on every draw.

### Follow-up 6 — fresh power check

[Full-activity English](../../results/work/W808/margin.tsv) took 343.17 seconds including fresh draws. Both wider-menu power margins reproduced. At c1 and c3 respectively, 55 and 46 own and 4,575 and 4,559 fixed maxima out of 5,000 fell below the 500th reference maximum. Moving the order statistic to 440 or 560 gave 4,549–4,602 and 4,526–4,593 fixed rejections. Eye lower ranks against maxima were 113 and 103 per 50,000. Against generating cells they were 2,456 and 2,426. This sensitivity to comparing like maxima is why the exploratory result describes a mixture. It does not strengthen the fixed four-split verdict.

### Follow-up 7 — rare repeats with the original text generator

The compiled sampler replayed all 400 W773 N packets from the Python random choices and matched 1,200 W777 bank unrankings, including the first and last subset in each draw. The two signed streams each completed four million proposals in 661.44 and 660.67 seconds, overlapping. The fixed stream took 4.95 seconds for 19,000 proposals. Only 737, 726, 703 and 710 signed cases had exactly 45 repeat pairs in the four laws, in table order. That is fewer than 999, so **the exact conditional comparison remains UNKNOWN**. The predeclared band gave 6,078–6,368 signed packets per law.

| English, all marked | G=42–48 rank /1,000 | Own /500 | Fixed /500 |
|---|---:|---:|---:|
| c1 D9 | 2 | 5 | 426 |
| c1 D | 2 | 0 | 426 |
| c3 D9 | 1 | 1 | 429 |
| c3 D | 1 | 1 | 442 |

[Full results](../../results/work/W808/natural.tsv) give maximum-to-maximum ranks of 1 in all four but only 426–444 fixed rejections. Neither comparison meets the required power. The low ranks in the band suggest that **how** a packet ends up with few repeats matters. Both the exact count and the wider band leave a conditional challenge unresolved.

### Follow-up 8 — shifted copies

The [English](../../results/work/W808/copiesEN.tsv) and [Finnish](../../results/work/W808/copiesFI.tsv) W773 P cases all met the original thresholds. Worst lower rank 7/5,000, own rejections 2–8, fixed rejections 481–500. Checking and scoring took 72.59 seconds including generation. All 13,300 proposed text sets met every copy link and required opening length. This source substitution preserves the miss, unlike suppressing short repeats within panels.

### Follow-up 9 — paired wider window

The best split was again D even. The 8,328 pairs gave **3.330** excess, comprising −1.241 from c25–50 starts, +2.406 from c51+ starts at lags through 12 and +2.166 from c51+ starts at the longer lags. The baseline G/N now includes earlier starts, so the short-lag component differs from the primary score. [Upper ranks](../../results/work/W808/wide.json) were 1,265 and 1,239 per 2,000. No excess in the 16 batch controls either.

| Exchanges | Worst lower rank /5,000 | Most own rejected | Fewest fixed rejected | Powered laws /16 |
|---|---:|---:|---:|---:|
| 2 | 2 | 8 | 500 | 16 |
| 3 | 5 | 10 | 495 | 16 |
| 4 | 8 | 8 | 460 | 16 |
| 6 | 73 | 10 | 110 | 8 |
| 8 | 267 | 7 | 5 | 4 |

The [paired comparisons](../../results/work/W808/wide.tsv) met the five-way threshold for k=2,3,4. The gain for three and four exchanges needed a fresh check because the window choice followed the earlier power miss. The original counts agreed byte for byte for all 479,920 paired cases. Prefix heights and sliding minority counts agreed throughout. Practice took 151.01 seconds and the remaining comparisons 18.04 seconds.

### Follow-up 10 — wider-window replication and attribution

Fresh [English](../../results/work/W808/freshEN.tsv) and [Finnish](../../results/work/W808/freshFI.tsv) draws reproduced the c25 through lag 24 result in all 16 laws for both k=3 and k=4. Each row gives the worst rank, full ranges of validation rejections across laws, and how many laws met both power requirements. Only the bold rows were confirmatory within this follow-up. All windows use even lags.

| k | First c | Last lag | Eye max | Worst rank /20,000 | Own /2,000 | Fixed /2,000 | Powered /16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | 51 | 12 | 1.843 | 56 | 10–26 | 1,635–2,000 | 12 |
| 3 | 51 | 24 | 4.005 | 47 | 10–25 | 1,900–2,000 | 16 |
| 3 | 25 | 12 | −0.724 | 10 | 11–30 | 1,946–2,000 | 16 |
| **3** | **25** | **24** | **3.330** | **11** | **17–26** | **1,992–2,000** | **16** |
| 4 | 51 | 12 | 1.843 | 109 | 9–31 | 1,069–1,996 | 11 |
| 4 | 51 | 24 | 4.005 | 124 | 11–31 | 1,417–1,999 | 12 |
| 4 | 25 | 12 | −0.724 | 17 | 13–27 | 1,675–2,000 | 12 |
| **4** | **25** | **24** | **3.330** | **26** | **12–26** | **1,881–2,000** | **16** |

At three exchanges either change alone sufficed for the control threshold in this sample. At four exchanges only combining both did. Compared with 12/16 in the first four-exchange check, the original window passed in 11/16 here. Finite control counts matter. The wider test challenges the three- and four-exchange practice distributions. Neither randomization showed an excess in the Eyes.

These 767,968 accepted comparisons took 223.78 seconds for English and 227.27 for Finnish, overlapping. A missing import in the receipt writer stopped the first two runs after 153.14 and 157.57 seconds at the end of reference generation. Both restarted from the same seeds. SHA-256 checks confirmed identical reference files. Direct interval sums from the CSV reproduced the observed scores, including the primary and paired windows.

### Reproducibility checks

The larger-menu encoder was moved to a shared header after a duplicate entry point stopped the first margin build. Two other builds needed a const qualifier and a name that did not collide with a library template. All three stopped at compilation. No decision or stream changed. The final compilation succeeded for all 11 programs. [English and null replay](../../results/work/W808/replayEN.json) and [Finnish replay](../../results/work/W808/replayFI.json) took 78.49 and 69.63 seconds in parallel. They reproduced **35 files byte for byte**, covering all primary practice counts, primary batch and Eye null menus, Follow-up 1 counts and Follow-up 3 practice scores. The larger-menu upper ranks matched as well.

The [final audit and bulk manifest](../../results/work/W808/verified.json) took 14.68 seconds. It checked the follow-up ranks and controls, and recorded sizes and SHA-256 values for 89 generated data files. Run the recipe with assertions enabled. To reproduce the two overlapping rare-event streams within the wall cap, launch A and B alongside each other after the fixed stream. Their seeds and proposal counts are independent of launch order. Exact integer scores in the compact files can exceed the exact range of a floating-point JSON reader. Use Python integers. The 56 compact results total 394,787 bytes, largest 144,539. The build keeps its local ignore file inside generated/work_W808. Nothing was staged, committed or pushed.

## Limits

* The result applies to signs determined by the glyph's **initial** slot and the stated source, shuffle, reader and exchange distributions. The primary evidence is the low score relative to each practice law combined with passing controls. The data show no special positive association under the two randomizations. Individual legal keys and different sources remain open.
* Pair overlaps, repeated passages, shared symbols and reuse of practice draws mean the units for calibration are entire nine-panel packets. The observations are exposed. These exploratory follow-ups test sensitivity on the same nine panels. They provide no held-out Eye replication or probability that a particular cipher is true.
* Few repeats can result from different mechanisms. Deliberate suppression changed the source substantially. The exact low-count comparison on original N did not fill, and the band lacked power. Six and eight exchanges also lack a joint powered result. No decoding, readability judgement of candidate plaintext, fitted recovery or gate run was involved.

## Next

The four-split decision, source controls, wider sign menu and wider window now have independent checks. More variants on these same panels would add selection without fresh Eye evidence. The one unresolved comparison worth a separate budget is the rare original-source condition.

* For fully active English, predeclare a fresh conditional sample size from the observed acceptance rates and use the compiled sampler to collect enough packets with exactly 45 repeat pairs. A fresh 24 million proposals should yield roughly 2,100 per law. Estimate 40–50 minutes on two CPU slots, including checks. The fixed-direction power requirement still applies.

WORK_SUMMARY id=W808 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
