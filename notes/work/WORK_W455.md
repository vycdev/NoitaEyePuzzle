# W455 — Locate and classify the differences in the registered copies (Codex worker, GPT-6, 2026-12-11 21:22:23–21:42:47 UTC)

## Result
Only one of 246 distinct repaired pairs agrees literally. The last quarter differs at 73/73 positions and the earlier part at 172/173, consistent with shuffling within windows.
The learned change 13→49 missed its only eligible trial, 13→60. Both adjusted p-values are 1.
No directed change occurs even three times on the repaired panel. Most repeated changes come from a single alignment.
This closes the stated literal screen. Power is poor for weaker effects, and systematic renaming can hide edits.

## Test as fixed before running

Fixed 2026-12-11 21:23:27 UTC. Tier 1 on published data only. I2281-5, -11 and -13 in notes/IDEAS.md are marked unrun. Targeted ledger/map checks found FIXSIZE 2041's clock census, WINDOWIMPLY 2013's geometry and solver work, and no prior odd/even directed forecast with these controls. W390 measured seams. Reuse 2041's census and W086's pupil replay. No unexamined message is claimed.

Use 2013 STAGE0 layout in order (1–18), cross-check 2041 STAGE0. The printed 246 are repaired distinct edges (281 occurrences). Also use the original 18 in results/windowlegal_2011_20261128/EYE_LAYOUT.json referenced by 2013, cross-check original_audit widths and 365 distinct edges. Primary inference on repaired deduplicated data. Other views are diagnostics and cannot rescue a miss. Natural body order, skip initial glyph, zero-based body starts, left to right as printed. Read trigrams.csv and independently rebuild from messages.json rows. Assert each span is locally bijective. Compare raw numbers only. Count per-window differences, distinct ordered changes, top three share among differences, leading pair count and conditional coverage among all its source exposures including identities. Numeric ascending ties everywhere.

1. Last quarter starts at floor(3 width / 4). Assign each edge to its earliest window for deduplication, retaining its original quarter. Sum last-quarter mismatches. Shuffle binary differences uniformly within each window (among owned slots for dedup), holding totals fixed. Also show both rates. Occurrence arm treats all rows separately.
2. Select most common odd-window nonidentity pair on each view. Purge every even edge touching any training site on either side before deduplication. Count exact hits, identities and other destinations of that source. Statistic is correct forecasts. Require three mutually endpoint-disjoint hits representing at least two even window IDs with distinct edges. For transfer, condition on training and fixed sources. Permute held-out target names within quartiles of pooled nine-body frequencies (sort by count then label, bin floor(4 rank/83), zero-based), one permutation per destination panel shared by all its windows and repeated sites. This tests transfer across panels while keeping within-panel recurrences intact. Also show a single shared held-out permutation as a stricter dependence diagnostic. A single common permutation applied to both train and test would largely preserve the learned correspondence by construction.

Use 999 draws per arm with deterministic Python Random seeds from 455000, inclusive plus-one upper tails and Bonferroni ×2. Require adjusted p ≤ .05, positive contrast, and the transfer support rule where applicable. Otherwise no detection. Report degeneracy and attainable power separately. Before interpreting, check end-only edits, a planted fixed change across panels and independent edits on this geometry, plus exact conditional tails and replay from physical rows. No fitted recovery, plaintext test or cipher-family exclusion.

### Follow-up 1 — power and physical replay

The single agreement and 14 surviving test edges make power a central issue. Rebuild all observations via W086. Compute exact hypergeometric sums and enumerate the target preimage distributions by panel. Bound transfer for every possible source, regardless of training ties. Enumerate the best achievable end tail conditional on the number of literal identities as they increase from 0 to 10, allowing optimal placement. Check the original and repaired data separately.

On repaired geometry use 128 synthetic sets per condition. Randomize all physical sites once per set and share site values everywhere. Use 0 and 1 as the forced pair, background 2–82. Force five disjoint training edges and three disjoint test edges across three panels, then test a harder version with hits confined to one panel. For position, enforce equality across all early edges by connected components, then randomize components. Compare with iid labels and with independent copy edits at probability .25 (one root per connected component, other sites independently changed to another label). Report empirical rates at the fixed rule. These are engineering checks on geometry, with no promise of local bijectivity. Evaluate the exact tails as a cross-check on simulation.

### Follow-up 2 — distinguish registration from recurrence

After seeing the low support, test whether multiple weak correspondences recur together even though one cannot pass. Deduplicate first. A chart here means a panel pair and signed offset. Partition equal directed nonidentity edge pairs into same-window, other same-chart, different-chart sharing a site, and different-chart with four sites. For a transfer statistic count distinct changes supported on two different charts and four physical sites. Also count those on four different panels. For I2281-11 measure the largest number of disjoint sites supporting a universal replacement (no other destination including identity, across at least two charts). Give a deterministic bound covering all possible training partitions. For position, condition on local equality patterns and measure last minus early raw mismatch rate. Report total literal identities and top-three concentration for context.

Use 9,999 draws each of (A) independent within-pooled-quartile name permutations by panel, applied consistently in both roles and (B) permutations among labels with exactly the same panel suffix count. In both arms preserve the first 24 body cells, reject adjacent doubles at the join and preserve every span's equality pattern, including overlapping sites. Also preserve the 24-cell fork (reject an extension). These models need not preserve which windows were originally selected. Use both geometries, same draws, upper plus-one tails, ×8 across two geometries and four statistics (two recurrence counts, universal support, position). Require both references for descriptive robustness. Exploratory only, no upgrade to the two primary claims. Record separately the distinction between tripled pairs and actual new correspondences.

### Follow-up 3 — reachability with the actual repeat patterns

The first controls change equality patterns. Ask how much support could be obtained under bijective renaming within panel suffixes, even with arbitrary names. Enumerate triples of eligible held edges from at least two windows, first filtering for six distinct sites. A panel must send one old source name to x, one old destination name to y, with x≠y, and these old names must differ when both occur on that panel. Enumerate every compatible subset of additional odd-panel name constraints and bound simultaneous training support. Further restrict possible images to their pooled quartiles or exact panel suffix counts. These are optimistic necessary conditions ignoring fork/join and numeric ties. Test feasible strongest witnesses on 128 random legal completions of the forced suffix maps per feasible family (lexicographically first maximum train support, then smallest pair, retry to preserve opening and no doubles, skip impossible assignments). Report detection under the frozen rule, with ties and incompatible forecasts. No selection on the resulting p-values. This probes power only.

For a matched end-edit control, take the earliest owned slot of each panel-pair/offset/source-name class if all slots of that class are early. Greedily force as many such classes to agree as possible using distinct unused names per panel in a common pooled quartile (smallest available, order by window then position). Avoid constraints at the join and the first suffix position's image. Fill remaining suffix names at random within quartile, same join and fork checks, 128 draws. Compare with 128 unforced draws. The late-edit alternative here deliberately leaves some early labels unchanged against otherwise independently renamed copies. Verify all span patterns and physical consistency. No new Eye test.

Follow-up 2 implementation check. The first universal-support computation required every selected chart to differ. For the stated “at least two” definition allow repeats in the other slots of larger subsets. Recheck the same seeds and report any changes. The observed universal count is zero even before this clarification since every recurrent change has another destination.

### Follow-up 4 — numeric ties and independent certificates

The strongest feasible repaired free plant used 0→1 and won only tied maxima. To measure this advantage without picking favourable names, take each of the six disjoint triple choices permitting two training hits under free panel relabelling. Generate 256 random completions per choice with forced training support two, then apply one uniform common permutation of all 83 labels to the entire synthetic body set including openings. This preserves all equality, fork lengths and no-double relations, but randomizes numeric priority (the literal first name may change). Compare realized selection, expected selection under uniform name order and frozen pass rates. Exact selection probability conditional on the top pairs is zero for a submaximum, otherwise 1/(number of tied source names × number of tied destinations for the forced source). Check the original and repaired triple bounds by enumerating compatible training edges individually and in combinations on physical rows. Independently recount chart and leading-change summaries. No change to the Eye test.

### Follow-up 5 — which terminal differences are even observable under renaming?

The raw endpoint has only one matching cell to distribute. Measure the censoring caused by registering spans with locally identical equality patterns. No deciphering or key search. For each window, compare classes appearing before and after the cut. For a strict unchanged early copy under an unspecified bijection, every late occurrence of an early class is forced. A late-only class is undetermined. Bound the number of late positions compatible with edits, checking overlap by pooling early constraints across each repaired alignment. Count one physical edge once, and also mark it early if ever early (a conservative definition for simultaneous end edits). Audit which original pooled alignments already contradict any common renaming and whether terminal-only edits can account for those contradictions. A single such contradiction between early positions falsifies this last explanation on that alignment.

As a finite control, take every right-side physical site of every late edge and every other label 0–82 preserving no adjacent repeat within its body, one site at a time. Compare early-only sites, late-only sites and both. Count how many retain every registered window's local bijection, including any overlapping use on the other side. Also restrict to replacements in the old label's pooled quartile. Cross-check direct equality-pattern replay against an independent single-change rule (old symbol must be unique and new symbol absent on every affected leg). This is a deterministic sensitivity analysis on fixed spans, with no transfer of null or gate credit. No estimated natural edit probabilities.

### Follow-up 6 — matched location of the pooled conflicts

2013 recorded first clashes at three offsets. Follow-up 5 found ten in all, two early. OVERLAP1251 tested a different per-letter-update condition. Here impose only one partial bijection per fixed panel pair and offset. A clash links two edges that agree on exactly one side. Compute the longest simultaneous unchanged prefix fraction (use floor at every length), the fewest whole edge exceptions needed, and the number still necessary outside any permitted terminal region. Cross-check all pairs from physical rows against direct mapping conflicts. This measures contradictions to a common relabelling, separately from literal mismatches.

For the original geometry only (repairs already enforced consistency), compare the number of early–early clashes, lower tail conditional on exactly ten clashes. Null 1 draws uniform panel names from 83 subject to every single window retaining its actual equality partition. Null 2 additionally conditions on the observed number of different names across covered sites in each panel. Use a separate label per forced class subject to within-window inequalities, retaining all physical overlaps. Reduce to maximal intervals per panel. Classes linked by within-leg equalities have contiguous sets of interval memberships. In left endpoint order all earlier live neighbours form a clique, so the count of available names is deterministic. For null 2 weight old versus new names by exact counts of completions to the desired distinct count. Only the three panels in multi-window alignments can affect conflicts. Use 199,999 simulations per reference. Also show the lower tail conditional on exact counts by each of the three alignments. Bonferroni ×4 across both references and conditioning choices, require at least 999 qualified and adjusted ≤ .05 in both references for robust descriptive evidence. No primary upgrade. The labels outside registered legs, original search for windows, absence of adjacent doubles outside these spans and full-panel counts are not modelled. Test the sampler on tiny exhaustive examples. No fitting.

### Follow-up 7 — exact check for the sparse conditional reference

The uniform sampler had only 901 draws with exactly the observed clash counts per chart. Keep that outcome and the simulation qualification rule. Independently count the joint distribution of the three clash counts and the early clash count, with both reference laws from Follow-up 6. Use equality matchings between expired classes and later classes, weighting by the number of permissible label assignments. Use inclusion–exclusion over available names for the distinct-count constraint. Require integer mass and agreement of total mass with the independent completion DP and of clash expectations with direct counting before reporting an exact tail. Use the same four contrasts and adjustment, without simulation count cutoffs for exact counts. No extra Eye endpoints.

### Follow-up 8 — direction and cut sensitivity

Panel order need not be copy order. Give a deterministic upper envelope for both layouts. Collapse direction, so the support of any directed change under any choice of donor at any edge is bounded by the count of its unordered label pair. Check whether a training witness and three disjoint test hits could even exist under any partition, and under the fixed purged odd/even partition. Separately enumerate all orders of the seven represented panels for the fixed train/test split, rerun numeric selection in each induced direction, and count feasible hits and wrong answers. Keep quarter ownership and exclusions fixed. No search for significance over orders. Finally take every possible contiguous suffix fraction using the same rounding convention, and bound the smallest pointwise exact end tail regardless of the choice of cut. These are sensitivity bounds only.

## What was run

From the repository root with system Python 3.9.6, standard library only. Run in this order. Each script writes its own JSON under `results/work/W455/`. The certificate also writes `edges.csv` with both geometries, the two body coordinates, raw labels, quarter, first ownership and split membership for all 796 occurrences. The audit pins all five inputs. All scripts are under `scripts/work/W455/`.

```sh
for job in screen replay plants recurrence reach certificate ties censor clashes exact sensitivity audit
do
  python3 -B "scripts/work/W455/$job.py" || exit 1
done
```

| Script group | Seeds or enumeration | Recorded seconds |
|---|---|---:|
| screen, replay | 455000 + 100 for original + 10 for occurrence + 0/1/2 for position/panel/shared | 0.22 |
| plants | 455500 + condition, nulls from 456000 | 78.71 |
| recurrence | 458000, 458001 | 35.72 |
| reach, certificate, ties | 460000–471270 as in reach.py, 471000, nulls from 480000 | 45.40 |
| censor | every legal substitution | 0.91 |
| clashes, exact | 455 for toy draws, 490000, 490001 and integer counts | 114.58 |
| sensitivity, audit | exhaustive orders and cuts, physical checks | 3.66 |

Times sum final runs, about 279 seconds, excluding development. The replay initially compared unique training size with occurrence size. Corrected that assertion and reran all four views. In Follow-up 2 the correction allowing multiple hits from one chart changed the null distributions of universal support above one, with no change to whether any support existed, the observed zero or its p=1. No primary rule changed.

## Results

### Literal labels

The CSV and independent physical-row reconstruction agree on all 1,036 triangles. Removing one panel marker per message leaves 1,027 body labels. Both layouts contain exactly one agreement, **30→30 at E1[63] and E2[75]**, offset 7 in repaired window 1 and 11 in the original. Add one to body coordinates for raw CSV indices. The remaining 17 windows in each view have no literal agreement at any position.

| View | Early differences | Late differences | Inclusive p | Exact p | Different ordered changes | Top three / all differences | Leading change / source exposures |
|---|---:|---:|---:|---:|---:|---:|---|
| Repaired distinct | 172/173 | 73/73 | .713 | 12/17 | 210 | 6/245 (2.45%) | 5→6, 2/3 |
| Repaired occurrences | 202/203 | 78/78 | .733 | 12/17 | 210 | 12/280 (4.29%) | 21→73, 4/9 |
| Original distinct | 254/255 | 110/110 | .715 | 18/25 | 298 | 9/364 (2.47%) | 19→49, 3/10 |
| Original occurrences | 379/380 | 135/135 | .728 | 18/25 | 298 | 22/514 (4.28%) | 60→25, 8/11 |

All adjusted tails are 1. In the primary view, 712/999 shuffles tie the observed late count. Its exact probability is the chance that the single agreement lands in the first 12 of 17 slots. The 35 co-leaders each occur twice. The other 175 changes occur once. Source 5 also goes to 22. In the original untrimmed rows the apparent eight instances of 60→25 come from just two edges, each counted four times.

Per-window counts before deduplication follow. Each cell gives early and late mismatches in order. All denominators equal the numerator except the first early cell of each layout, which has one extra comparison. The JSON gives every denominator, including empty ownership after deduplication, and each window's top three, exposure and multiplicity counts.

| Window | Repaired | Original | Window | Repaired | Original |
|---:|---:|---:|---:|---:|---:|
| 1 | 11, 5 | 17, 7 | 10 | 13, 5 | 25, 9 |
| 2 | 15, 5 | 21, 7 | 11 | 1, 1 | 22, 8 |
| 3 | 12, 5 | 18, 7 | 12 | 11, 4 | 21, 7 |
| 4 | 14, 5 | 20, 7 | 13 | 1, 1 | 21, 7 |
| 5 | 12, 5 | 18, 7 | 14 | 8, 3 | 19, 7 |
| 6 | 3, 2 | 21, 7 | 15 | 18, 7 | 24, 9 |
| 7 | 15, 5 | 21, 7 | 16 | 15, 6 | 24, 9 |
| 8 | 15, 5 | 21, 7 | 17 | 14, 5 | 21, 7 |
| 9 | 9, 4 | 24, 9 | 18 | 15, 5 | 21, 7 |

### Odd-to-even forecasts

| View | Train edges | Learned change / source exposures | Test edges after purge | Correct | Incompatible | Unchanged |
|---|---:|---|---:|---:|---|---:|
| Repaired distinct | 130 | 13→49, 2/3 | 14 | 0 | 1 to 60 | 0 |
| Repaired occurrences | 132 | 13→49, 2/3 | 14 | 0 | 1 to 60 | 0 |
| Original distinct | 207 | 67→21, 3/6 | 11 | 0 | 1 to 14 | 0 |
| Original occurrences | 255 | 60→25, 6/7 | 13 | 0 | No source exposure | 0 |

All panel and shared null tails are 1, including the zero-exposure diagnostic. The panel simulation samples the preimage of the predicted target under a uniform quartile permutation, sufficient for its hit count. In the primary view, 51/999 draws give one hit, the rest zero. Exact probabilities are 1/20 and 19/20. Both training hits are from window 5. The test miss is E4[100]→W4[103], window 14. Of 15 tied training leaders, only one other source gets a trial, 47→41 against 47→45.

The 130 distinct odd edges occupy 229 physical sites. Of 135 distinct even edges, only 14 on 24 sites remain in windows 2, 10, 12, 14 and 16 (3, 2, 1, 6, 2). No source has more than two disjoint trials, even with arbitrary destinations. The original maximum is one. Across the entire panel, even before splitting, the largest directed multiplicity is two repaired or three original. Learning the pair once and getting three independent hits requires at least four.

### Independent recurrence and power

* **Across alignments** (Follow-up 2). Among the 35 repeated changes, 27 repeat within one window, four more only within a common offset on the same panels. Four recur on disjoint sites across alignments. They are 42→20, 57→5, 67→21 and 73→22, respectively accounting for 2/4, 2/6, 2/7 and 2/3 source trials. Only the first three involve four panels. No source always makes the same cross-alignment change. The original has seven such recurring changes, five on four panels. The extra 26→54 recurrence shares its target site and does not qualify.
* **Matched references.** For the four repaired recurrences, the quartile and exact suffix-histogram references have means 2.74 and 2.69, raw p=.2933 and .2796. For three on four panels the tails are .3032 and .2875. Last-minus-early difference rates give .3925 and .4245. Across all eight statistics in each reference adjusted p=1 throughout. These panel permutations preserve both roles of every physical site. The primary transfer permutation holds source observations fixed and only permutes target names.
* **Geometry controls** (Follow-up 1). In 128 sets each, end edits pass 128/128 for position and the three-panel change passes 128/128 for transfer. Three hits within one destination panel pass 0/128 despite sufficient disjoint sites. The exact chance there is 1/21. A shared single map also detects 0/128 three-panel plants. Independent labels give 0/128 detections on either endpoint. Independent .25 edits give 4/128 position and 0/128 transfer detections. Exact conditional decisions give the same counts. Optimizing over allocations of matching slots within the fixed windows would need at least six literal agreements for repaired distinct position p≤.025, nine original. This optimistic bound ignores shared-site feasibility.
* **Preserving local patterns** (Follow-ups 3–4). Of 297 disjoint eligible test triples, 255 contradict the requirement of one preimage per name per panel. Of 42 remaining, at most zero, one or two training hits are possible for 30, six and six triples respectively. None survive the pooled-quartile constraint. Sixteen survive the suffix-count constraint, all with zero possible training hits. All 144 original triples contradict the preimage rule. Two independent enumerations agree. Forcing 32 early agreements while retaining all span patterns gives 128/128 position detections against 0/128 unforced. The best free 0→1 plant passes 107/128, all tied. With names randomized across the six strongest triples the plant is maximal 1,264/1,536 times but wins and passes only 85/1,536 (5.53%, expected 96.49 selections). Every case has three actual disjoint test hits for the planted change. Numeric priority makes the easy control misleading.
* **Direction and cuts** (Follow-up 8). All 5,040 panel orders yield zero hits on each purged distinct split. No unordered pair even occurs on both sides of the repaired split. In the original, only {21,40} has four disjoint edges across the full layout. Windows 2, 11, 12 and 13 each use two of them. Training on any such window leaves at most two. Window 9 alone contributes one but also has three twice-occurring competitors, so the single cannot win. This covers any whole-window split with consistent orientation per panel pair. For the sole literal agreement, scanning all 139 repaired or 187 original prefix fractions gives minimum pointwise tails 8/17 and 12/25. No terminal cut can rescue this statistic.

### What survives relabelling

**Visibility of terminal changes** (Follow-up 5). All 36 spans are locally bijective by construction. Of 78 repaired late occurrences, 15 repeat a class seen earlier in that window. In the original the count is 38/135. For each of the 12 repaired alignments, treating any early use as early leaves 65 late edges. Eighteen are determined by early correspondences. The other 47 involve 46 unseen classes. Under separate bijections per alignment, zero changes or changes at all 47 are compatible with unchanged early classes. Unseen images may be left in place or cycled, using an unused name for a lone class. This statement concerns observable equality patterns only.

The finite sensitivity check below changes one target site and retests every affected window on both sides. Counts give surviving assignments over legal alternatives. An edit preserves a leg's equality pattern exactly when its old label occurs only once there and the new one is absent. Direct replay agrees in all 26,800 trials.

| Right-side use | Repaired | Repaired same quartile | Original | Original same quartile |
|---|---:|---:|---:|---:|
| Only early | 4,418/6,880 | 1,062/1,651 | 4,465/10,000 | 1,040/2,391 |
| Only late | 1,041/2,080 | 261/498 | 1,460/2,880 | 342/690 |
| Both | 1,185/2,160 | 264/510 | 916/2,800 | 209/670 |

**When overlapping spans disagree** (Follow-ups 6–7). For the original spans, exactly three pooled alignments have incompatible pairs. The threshold is the first fraction f where retaining floor(f × width) cells per window creates a contradiction. The minimum exception count counts distinct aligned edges, allowing either endpoint of each clash to be set aside. Each row is an independent alignment.

| Alignment and signed offset | Clashes | Early–early | First conflict | Min exceptions overall | Min early exceptions |
|---|---:|---:|---:|---:|---:|
| E4→W4 +3 | 2 | 0 | 21/26 | 2 | 0 |
| E4→E5 +1 | 6 | 2 | 19/28 | 5 | 2 |
| W4→E5 −2 | 2 | 0 | 27/28 | 2 | 0 |

For E4→E5 the early clashes involve left body positions (57,90) and (66,89). Thus a single common renaming for this alignment with exceptions confined to each window's last quarter fails. This concerns the strict pooled model. The repaired spans already removed the conflicts. Only E4→E5 can have early clashes at all given the preserved local equality patterns, with 33 potential comparisons versus zero in the other two. Eight of ten clashes involving at least one late edge therefore needs a matched reference.

| Reference | Conditioning | Qualified / 199,999 | Simulated lower p | Exact lower p |
|---|---|---:|---:|---:|
| Uniform | 10 total | 9,282 | .8072 | .8134 |
| Uniform | 2,6,2 by alignment | 901 | .8592 | .8662 |
| Distinct names fixed | 10 total | 25,046 | .7713 | .7758 |
| Distinct names fixed | 2,6,2 by alignment | 2,126 | .8547 | .8593 |

The 901-draw diagnostic missed the simulation minimum. All exact adjusted tails are 1. The sampler uses 43, 63 and 56 forced classes on E4, W4 and E5 with 38, 52 and 46 observed names. Six tiny exhaustive counts agree. For the independent exact calculation, each group of earlier overlapping classes has distinct names, as does each later group. Their shared names form a partial matching. Count these matchings with their score contributions, giving each unmatched later class the number of available choices other than eligible earlier names. Summing over the shared panel assignments retains dependence across all three alignments. Inclusion–exclusion counts assignments using exactly the observed number of names. Integer masses agree with the completion recursion, and all four expectations per reference agree with direct one-comparison probabilities. The audit checks row symmetries used for compression. Exact fractions are in `exact.json`.

The 13 result files total 173,088 bytes, largest 40,912. Checked directly because nothing is staged.

## Limits

The scoped negative is about literal directed replacements and terminal mismatch concentration on these fixed registrations. With one identity and no viable three-hit forecast the primary tests have little power against weaker effects. The panel order, split, quarter convention, target permutation and count strata are explicit choices. No inference about natural edit rates, independence of overlapping copies, a language, a common source or an unknown cipher follows. No plaintext was produced or read. No recovery gate was run.

I stopped before the hour because the literal test is bounded for every common cut and every panel order, the multiplicity proof covers alternative whole-window splits, and the weaker pooled conflict comparison has exact conditional counts. More draws cannot change those bounds. More positions or a different cipher model would change the question.

## Next

No further test on the same spans. If independently registered copies become available, check source exposure and feasible disjoint triples before a fresh split (about 20 minutes for the geometry check).

WORK_SUMMARY id=W455 verdict=NOTHING readable=no gate=none eye_data=yes minutes=20
