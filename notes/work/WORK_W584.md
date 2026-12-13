# W584 — Check for repeated rises and falls in trigram order (Codex worker, GPT-6, 2026-12-13 00:40:50–00:53:23 UTC)

## Result
The printed ranks reversed direction in 258 of 407 eligible triples (63.39%). Both shuffled sequences and common random rank orders averaged about 66.6%.
The upper-tail probabilities were .940 and .944. Longer zigzags and reversals spanning large jumps also failed to stand out.
The primary screen caught all 24 full-strength plants and flagged one of 24 matched negatives. Weak preferences can still escape it.
This is a negative result for excess alternation in the stated order and unmasked regions. It supplies no decipherment or evidence of deliberate avoidance.

## Test as fixed before running

Batch 28 E, N and A apply. Use scripts/corpus.py load and triangles on data/derived/messages.json and independently reconstruct from rendered digits and check data/derived/trigrams.csv. Drop raw zero in each panel. Use ascending numeric body values in E1,W1,E2,W2,E3,W3,E4,W4,E5. Mask [0,24) and the union of both legs of all 18 pairs in results/eye_passage_context_atlas_20261029/ATLAS.json. Never bridge gaps. One statistic pools consecutive free triples with all three labels distinct. Count middle maxima or minima divided by eligible triples. Also tabulate within versus across native row pairs per ROWLAYOUT_20261126 and by body, descriptively only. Replay via lexicographic raw base-five digits and changes of sign. Check reversal with mask/rows carried along and strictly monotone recodings.

N shuffles all free positions jointly per body by uniform permutation with whole-body rejection for any adjacent equality. Second null holds each sequence exactly fixed and permutes rank assignments once in common across bodies, fixing the slot of 66. For each packet require BOTH inclusive plus-one upper tails to survive Holm .05 over two comparisons (smaller ≤.025, larger ≤.05). Use integer ratios. First run 24 independent N negatives and 24 independent N draws edited on every maximal free segment by alternating low/high from its sorted multiset, low first, reverting that segment on any illegal join or double. Use 199 of each null per packet. Require ≥18 positive and ≤2 negative hits, else UNCLEAR. Only then score E with 999 of each null. Both pass gives SIGNAL, otherwise NOTHING. SHA256 big-endian W584|arm|replicate seeds Python Random, zero-based draws in panel order, arms neg, pos for base packets and {neg0…neg23,pos0…pos23,eye}-{N,R} for nulls.

Prior overlap checked in notes/IDEAS.md and data/research-map.json for zigzag, extrema, direction changes and ascent/descent. I2237-20 and CHECK_2237 retain a hard zigzag. SEPVALUE (EYE_FACTS 163) counted collisions. Signed-difference coding and block routes use different statistics. Here the prediction is excess partial alternation in a specified order, without assuming the makers used it.

### Follow-up 1 — exact rank-order moments and independent replay

The pooled fraction fell below both null means. To check the calibration without treating overlapping triples as independent, compute the exact first two moments of the R numerator by summing joint probabilities over all ordered pairs of eligible triples. For each distinct coincidence pattern enumerate all relative orders of the union, with hypergeometric weights for the number below fixed 66 when present. Verify against complete permutations on a small alphabet. Use an independent reader of CSV, Atlas and row layout, verify all control and Eye tallies and both tails by regenerating random draws and testing middle-between instead of extrema. No new claim or tail selection.

### Follow-up 2 — sustained alternation

Short islands of strict alternation could coexist with a low overall rate. One additional test counts all intact alternating windows of length at least five, summed over lengths to the end of each free segment. Every constituent triple must have three distinct labels. A run of r consecutive eligible turns contributes r(r−1)/2 for r≥2. Use the same N and common-order null, calibration sample sizes, edits and prerequisites, new arms prefixed long-, and repeat the entire length sum in every draw. Verify by direct extension of alternating inequalities. Report longest window and length counts descriptively. Preserve the original decision. For any additional signal require both follow-up tails to pass Holm over all four tails including the original two. For 199-surrogate calibration apply conservative .05/4 to both sustained tails. A failed calibration leaves this secondary check unresolved.

Correction before any sustained Eye score or completed control. The first negative's direct-extension assertion caught an off-by-one in the formula above. A run of r eligible turns spans r+2 cells. Counting all windows of length ≥5 as specified requires (r−1)(r−2)/2 for r≥3, zero otherwise. Use that identity and retain direct extension as the check.

### Follow-up 3 — conditional bound on a soft preference

Both screens miss, but that does not quantify which weak biases are plausible. Specify a family on the support of N with weight q^T, T the count of eligible turns, q>0 a common multiplicative weight per extra turn. Condition further on the exact eligible triple locations and on local inventories. From each maximal free segment's left edge take seven movable cells (truncate the last block), then two fixed guard cells and repeat. Keep every guard, masked value, and block multiset fixed. No scored triple touches two blocks. Compute exact counting polynomials by recursion over distinct legal arrangements, requiring the same eligibility at each affected triple and checking both joins. Multiply polynomials and independently check with literal permutation enumeration on E, including multiplicity corrections. Verify convolution on a tiny multiblock example and check the q=1 mean/variance by addition.

Run fresh 24 negatives and 24 default plants, arms local-neg and local-pos, with exact q=1 upper tails (full conditional enumeration supersedes sampling here). Require ≥18/24 positives and ≤2/24 negatives at .01 before E. A supplementary check only, no route to SIGNAL. On E report the exact q=1 upper tail, model-conditional one-sided 95% upper confidence bound for q by inverting inclusive lower tails, and power at q=1.1,1.25,1.5,2 for the .01 conditional test. These are pointwise model diagnostics, no independent discovery or lower-tail claim. A trend that depends on a chosen row, switches sign, or uses a different comparison order need not follow this model.

### Follow-up 4 — operational sensitivity to a weak preference

The mandated full-segment plant can be much stronger than the phenomenon being sought. Measure sensitivity of the actual dual-null statistic and the sustained-window statistic to soft plants. This is synthetic only. At each q in {1, 1.1, 1.25, 1.5, 2} draw 128 independent N packets. Within each, use Follow-up 3's seven-cell blocks, fixed guards and eligibility pattern. Independently redraw each block from its exact conditional q law by uniform permutation with rejection for legality and acceptance q^(T_block − eligible_block). The outer inventory and guard distribution therefore stays at N, even at q>1. Verify acceptance weights by exhaustive tiny enumeration and score against separate implementations. Use SHA arms power-{10,11,12.5,15,20} for base draws and suffix -edit for edits, suffix -caseINDEX-N or -caseINDEX-R for 199 fresh controls of each type per packet (same controls for both statistics). Use original Holm rule for primary and conservative .0125 for both sustained tails as in calibration. Report proportions, Wilson intervals and mean eligible turn fractions. These characterize detection limits only. No new Eye measurement or decision.

### Follow-up 5 — dependence on the conditioning choice

The local upper bound fell just below 1. This was an exploratory model added after seeing the pooled fraction. Check how much that bound depends on the arbitrary position of the guards. Repeat the conditional calculation at all nine rotations of the seven-movable/two-fixed pattern, restarting at every free segment, truncating both ends. Include phase zero, never select the smallest bound. Report the full range of pointwise 95% upper endpoints and the range after Bonferroni over nine (lower-tail level .05/9). Verify the phase-zero histogram exactly and verify all phase means and endpoint inversions by independently expanding local permutations and summing their tilted distributions. This is a sensitivity analysis only. Do not treat any apparent deficit as a discovery.

### Follow-up 6 — reversals spanning large rank differences

W381 already rejected strict zigzags even with a freely chosen common chart and row restarts. One remaining possibility in W584's printed order is that large jumps alternate despite the low unweighted turn count. One fixed statistic averages the number of cuts crossed twice per eligible triple. For each cut between consecutive printed ranks, score one when both outer values are on the opposite side from the middle. Sum over all 82 cuts and divide by eligible triples, with no selected threshold. This equals zero on a monotone triple and the smaller jump magnitude on a turn. Independently replay by bit masks representing individual cut crossings. Same masks, frames, nulls, sizes, seed scheme (prefix cuts-), plants and prerequisites as primary. Calibration conservatively requires both tails ≤.05/6. Require both Eye upper tails to survive Holm over all six primary, sustained and cut tails before claiming anything additional. This tests rank distance, so arbitrary monotone recoding must be ranked again before use.

## What was run

Run from the repository root with Python 3.9.6, standard library only. Each command writes its namesake JSON in results/work/W584/. The primary script also saves the 999 numerator/denominator pairs in draw order as N.json and R.json. Timings are elapsed seconds measured inside each successful script, excluding imports. Some scripts ran concurrently.

```sh
python3 -B scripts/work/W584/screen.py
python3 -B scripts/work/W584/verify.py
python3 -B scripts/work/W584/long.py
python3 -B scripts/work/W584/conditional.py
python3 -B scripts/work/W584/power.py
python3 -B scripts/work/W584/guards.py
python3 -B scripts/work/W584/cuts.py
python3 -B scripts/work/W584/replay_extra.py
```

The primary screen took 35.58 s, its independent replay 31.45 s, the sustained test 26.50 s, the local calculation 86.26 s, the guard rotations 54.90 s and the cut test 29.84 s. The 640 soft packets and 254,720 surrogates took 317.66 s. The additional replay took 100.97 s. It reused the secondary draw generators and reproduced all control and Eye tails for both follow-ups, rescoring 42,204 surrogates via ordered digits and explicit cut sets.

## Results

All 1,036 triangles matched the two derived carriers and physical extraction, including nine excluded frame cells. Of 1,027 body cells, 216 opening cells and 363 atlas cells were masked. The remaining 448 cells in 19 uninterrupted pieces yield 411 triples, four with equal endpoints. A crossing means the three triangles span two physical row pairs, using the original 34 seams. No opening, copy, seam or body was chosen for significance.

| Body | Within a row pair | Across a seam | Combined |
|---|---:|---:|---:|
| E1 | 24/43 | 1/2 | 25/45 |
| W1 | 10/16 | 1/1 | 11/17 |
| E2 | 13/24 | 2/3 | 15/27 |
| W2 | 51/70 | 3/5 | 54/75 |
| E3 | 47/72 | 6/7 | 53/79 |
| W3 | 55/88 | 4/6 | 59/94 |
| E4 | 20/36 | 2/3 | 22/39 |
| W4 | 9/13 | 0/1 | 9/14 |
| E5 | 9/14 | 1/3 | 10/17 |
| **Total** | **238/376** | **20/31** | **258/407** |

The pooled turn rate was 63.39%. N averaged 66.66% (central 95% of draws 62.84–71.01%) and R averaged 66.60% (62.41–70.52%). Respectively 939 and 943 of 999 draws were at least as high as E. Neither raw upper tail approached .05. All 24 primary plants passed with both p=.005, against one hit in 24 negatives. Of 456 attempted segment sorts, 381 were accepted and 75 reverted. Planted rates ranged from 82.68% to 92.05%. Reversal and both increasing and decreasing cubic recodings preserved the full count table.

**Follow-up 1.** The independent CSV reader regenerated 48×398 + 1,998 = 21,102 surrogate packets, reproduced both tails for every case and matched every saved Eye count pair. Six exhaustive six-name checks passed. Of 407 scored triples, 16 contain fixed rank 66. For a union with k other names and 66 present, each relative order of those k names has probability 1/k!, with b below 66 weighted by C(66,b) C(16,k−b) / C(82,k). Without 66 the relative order is uniform. Summing over the triple pairs gives exact R count mean 600715/2214 and variance 146498456269/1936209420. On the rate scale the mean is .666648 and SD .021372, close to the simulated SD .021460.

**Follow-up 2.** The sustained test flagged 20/24 plants and 1/24 negatives. There were 192 windows, compared with N mean 242.14 (p=.816) and R mean 244.70 (p=.817). For lengths 5 through 15 the counts were 74, 42, 24, 15, 12, 9, 6, 4, 3, 2, 1. There was no longer intact run. These are nested windows, not independent observations.

**Follow-up 3.** All 24 plants and zero negatives passed. The 59 blocks gave a conditional mean of 274.28 turns and SD 8.19 under q=1. The inclusive upper tail at 258 was .97964. Local permutation counts matched the recursion and the tiny joint histogram had 2, 4 and 2 outcomes at 5, 6 and 7 turns. For the conditional .01 test the first rejecting count was 294. At q=1, 1.1, 1.25, 1.5 and 2 its exact rejection probabilities given these inventories were .00922, .05697, .29267, .82035 and .99926. These characterize a separate conditional test.

**Follow-up 4.** Detection counts per 128 fresh packets and pointwise 95% Wilson intervals follow. The two statistics used the same null draws within each packet. Each power.json case records turns, denominator, sustained count, N primary and sustained plus-one numerators, R counterparts, and the two decision bits.

| q | Mean turn rate | Primary hits, 95% interval | Sustained hits, 95% interval |
|---:|---:|---:|---:|
| 1 | 66.72% | 5 (1.7%–8.8%) | 2 (0.4%–5.5%) |
| 1.1 | 67.88% | 13 (6.0%–16.6%) | 4 (1.2%–7.8%) |
| 1.25 | 70.53% | 61 (39.2%–56.3%) | 12 (5.4%–15.7%) |
| 1.5 | 73.47% | 114 (82.5%–93.4%) | 40 (23.9%–39.7%) |
| 2 | 77.44% | 128 (97.1%–100.0%) | 111 (79.8%–91.5%) |

**Follow-up 5.** The phase-zero upper endpoint was .966509. Across all nine phases, the pointwise endpoints ranged from .966509 to 1.070201. Eight exceeded 1. With simultaneous protection over the nine phases they ranged from 1.077759 to 1.192996. The guard choice matters. The fraction in the primary screen was below average but inside both central 95% ranges. These exploratory limits depend on the q model and do not adjust for choosing that model after seeing the primary score.

**Follow-up 6.** The cut test flagged 24/24 plants and 0/24 negatives. E had 5,013 double crossings over 407 triples, averaging 12.317, versus 13.665 for N (p=.927) and 14.017 for R (p=.964). All six unadjusted upper tails were at least .816. Every Holm-adjusted value is 1.

## Limits

Only 31 eligible triples cross seams. The row split is descriptive. Masking prevents opening and copy repetitions from driving the result and leaves behavior inside the masked regions unresolved. The pooled test could miss a preference confined to a few positions. The comparisons use one printed order, with no inference that the makers intended a numerical ranking. A null based on the anonymous equality structure and a shuffle preserving within-body counts answer different questions. Their tails are dependent. No fitted key, plaintext candidate, readability judgment or recovery gate was involved.

## Next

No further W584 run recommended. The three tests cover reversal frequency, persistence and size, with order and sequence controls, exact moment checks and a soft-bias sensitivity analysis. Searching for another chart, mask or favorable location would change the prediction. This is why work stopped before the hour.

WORK_SUMMARY id=W584 verdict=NOTHING readable=no gate=none eye_data=yes minutes=13
