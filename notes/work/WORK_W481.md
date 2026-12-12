# W481 — Find out whether edge padding uses a separate inventory (Codex worker, GPT-6, 2026-12-12 01:24:50–01:48:06 UTC)

## Result

Neither native row tails nor repeated-passage tails were rarer than their heads. Removing the tails increased average distance from the other panels in both families.
The joint test found only 2/24 and 0/24 half-tail plants, so it cannot reliably detect this kind of padding.
No glyph occurs exclusively at the eligible edges, even pooling both families and ignoring openings. This rules out a fixed alphabet reserved solely for those positions.
An exploratory excess at row **starts** depends on how openings contribute to rarity. It does not establish padding or recover text.

## Test as fixed before running

Batch 23 E and A. Cross-check the two derived carriers against corpus.triangles, drop raw index zero, keep 66 at clock zero. Use all nine in queue order. For native row pairs and both sides of the 18 atlas rows separately, keep whole [a,b) with a≥24 and b−a≥8. Deduplicate intervals and give each physical cell one vote per role per family. Head a, tail b−1, middle floor((a+b)/2)−1 and floor((a+b)/2) (left choice for odd). No clipping. Pooled means per role of −ln((other count+1)/(other length+83)), using the eight other complete bodies. Report both differences from middle. Primary rarity = tail minus head. Measure each complete panel's TV (half L1 on empirical proportions) against its pooled eight, before and after dropping each set of endpoints separately, renormalizing the focal panel alone. Primary TV = mean over nine of TV after head removal minus TV after tail removal (empty sets contribute zero).

Use 1,999 shifts, independent uniform per panel on [24,n), shared by all masks including overlaps. Inclusive upper plus-one tails, Holm .05 over four primary contrasts. Require both positive and corrected in one family, tail rarer than middle and actual positive mean tail reduction. Other summaries descriptive. SHA256 integer seeds W481|arm|case per batch, Python Random, shifts in panel order per draw. No decryption. Conditional on registered windows, no assumption of fresh discovery.

For each family 24 paired packets. Uniformly permute each post-opening multiset rejecting adjacent repeats including the join. On this background replace ceil(half) of distinct family tails sampled uniformly without replacement with signs drawn uniformly among the nine least frequent in the corresponding other eight (ties ascending value), excluding old value and neighbours. Paired negative uses same number per panel at uniform post-opening locations with same replacement law. Fixed-length insertion by substitution keeps masks registered. Process sites in sorted order. Recompute everything including other-panel counts, both families and Holm per packet. Require ≥18/24 planted family calls and ≤2/24 random calls (either family), plus reverse-index replay. Failed calibration means UNCLEAR for that family. Otherwise a qualifying Eye result is SIGNAL, miss is no support in scope. No fitted key or gate.

Prior overlap checked by targeted searches in notes/IDEAS.md and data/research-map.json. ROWLAYOUT_20261126 (1824) tests seam alignment, W467 concerns internal pairs. Neither tests this combined directional prediction. GATHER_2335 F2335-3/7/9 motivates locations including both edges and mid-word use. Tail dominance and rarity are additional hypotheses from I2335-2.

### Follow-up 1 — direct inventory bound (fixed before counting)

A globally reserved sign for padding cannot occur outside permissible sites. Test exact feasibility without likelihoods or a fitted key. Permissible sites = tails alone, or either edge, in rows, atlas or their union. Use complete bodies, and separately relax to counting only [24,n). For each of these 12 definitions tabulate labels with all occurrences inside the mask. Determine the minimum number of outside occurrences any collection of labels must have to account for ≥ceil(half) of distinct tail cells (over both kinds of tails in the union). This gives full freedom to select labels and permits both-edge pool members to occur anywhere on heads. Zero cost means compatible, positive cost rules out even that most favorable strict half-tail assignment. No statistical claim. Replay by independent reversed indexing and dual optimization. Validate on a reserved-label plant and brute-force tiny instances.

### Follow-up 2 — why stripping can hurt (fixed before diagnostics)

For the original packets and Eyes compute the exact expected TV increase for deleting each role's number of cells uniformly without replacement from each suffix (hypergeometric per sign), and the all-phase circular average. Compare observed TV to both baselines. Independently recompute the uniform expectation on Eyes via subset inclusion counts by label. Check whether removal of half-tail plants usually beats equal-size random deletion even when it fails to improve absolute TV. Report counts only. Also test the strongest same-law dose (all tails) with 24 new paired packets per family, identical screen and thresholds, arms full-row and full-atlas. Report raw joint corrected component power even before direction checks. No change to primary rule or Eye test.

### Follow-up 3 — rare signs with the equality pattern held fixed (fixed before scoring)

A circular shift can compare a selected copy window to an arbitrary section. Condition instead on each panel's whole equality pattern, its exact histogram and its first 24 labels in order. Within each panel independently, permute identities of non-opening labels of equal multiplicity. This preserves opening constraints, adjacent inequality, every within-panel repeat and isomorphism of every atlas pair. It need not preserve cross-panel literal agreements. Other-eight counts and hence their nine lowest ranks (ties ascending sign) are fixed. Count bottom-nine hits on distinct tails, heads, and either edge for each family (six upper tails, Holm .05). Heads and both edges address the historical alternative after seeing the primary contrasts. Use exact inclusive permutation distributions via sampling without replacement inside each class, convolved across classes and panels. No inference from immovable hits. Check exact law independently via a reverse-coordinate recurrence and compare to 19,999 explicit reassignments (absolute tolerance .02). Report movable sites, null means and attainable p floors.

Calibrate this secondary screen separately on 96 fresh paired packets per family, half tails versus random locations, as above (arms cond-row/cond-atlas), requiring ≥72 planted-family tail calls and ≤8 any false calls. Also use 96 paired conditional controls per family, first uniformly assigning names to the actual equality classes as above, then maximizing rare tail hits within each class by exchanging names with non-tail labels (break ties uniformly), keeping the original assignment for its negative. This tests the ceiling given the actual geometry and exposure, same thresholds. Treat this whole follow-up as diagnostic, no rescue of primary or fresh SIGNAL.

### Follow-up 4 — challenge the unexpected row-head count (fixed before breakdown)

Check for a dependence on numeric tie-breaking, synchronized openings or a single clock. Report each head, by panel and clock, with outside count and tie range. Count the same bottom nine, also fractionally weight the entire cutoff tie to give exactly nine total rank units, then repeat both rankings using just other-panel suffixes. These four definitions exhaust this check. For each, compare all 26 phases of the head mask (offset 0…25 on the post-opening circle in each body, preserving head count) using one common menu of 104 statistics. Standardize each using its exact mean and SD across independent panel shifts. Use 99,999 independent shift vectors, max over all 104 standardized scores per draw, inclusive plus-one. Require adjusted p≤.05 for the head under all four definitions to call robust. Independently convolve panel contributions for the fixed phase-zero tails and check the simulated marginal against the exact value within .01. Also report deletion of each clock or panel descriptively for influence, no favorable subset selection. This is post hoc and only about the head association, never the main tail claim.

### Follow-up 5 — exact synchronized column control (fixed before running)

The same clock can have literal agreements across panels. Keep whole columns together within each physical row-pair index and compare the true head to every common offset up to the shortest retained interval at that clock. Enumerate the Cartesian product over heads 25,51,77,103, offsets independent across these four clocks, one offset shared by every panel with that interval. No wrapping, no truncation of the observed head sample. This conditions on common clock effects but assumes exchangeability of the identity of the distinguished column within each group. Include bottom ranks k=1…20 (fractional ties), plus continuous add-one log rarity, under three other-panel references. Use whole bodies, suffixes alone, and a third reference that downweights shared openings by counting each distinct (clock, glyph) in the eight opening prefixes once plus suffix counts. This last variant collapses literal prefix duplication without deleting all opening information. Correct the 63 upper tails by enumerating the minimum exact marginal p over the menu for every offset tuple. Require adjusted p≤.05 at fractional k=9 in all references to call robust. Independently replay the three k=9 ranks via convolution. Check uniform pseudo-head false rate exactly, and power from 96 half-head versus random pairs under the original whole-panel bottom-nine planting rule (arm sync, ≥72 k=9 whole detections, ≤8 any false calls). This assesses evidence for the exploratory head effect only.

### Follow-up 6 — physical orientation and independent enumeration (fixed before running)

A native head is always an upward triangle. Repeat the synchronized test restricting all comparison columns to upward triangles, holding the same 63-member menu and all three k=9 requirements. Rebuild frequencies and coordinates separately from CSV, verify orientations directly, enumerate tuples as explicit scores and rank them by sorting, and use that implementation to replay all unrestricted marginal and adjusted counts as well. Include a second control using within-row even offsets chosen independently per interval, keeping every interval's upward-position multiset fixed. Use 9,999 randomizations (arm up) plus identity, min-p across all 63 tests including ties. Require the same k=9 evidence under both controls. No extra cutoffs or change to the original score. Report any sensitivity as such.

### Follow-up 7 — several signs at an edge (fixed before running)

F2335-9 allows several numbers. Relax the one-cell inventory bound to depths 1…7 from either end of each eligible interval (clip to the interval and merge overlaps). Count only post-opening occurrences, giving the padding hypothesis its most favorable scope. Test rows, atlas and their union. At each depth find exactly which labels are confined to these zones, how many original tails and heads they cover, and the minimum outside cost for half of the original tails or half of the heads. For each family and role give the first depth (extend through maximum interval length if needed) permitting half coverage without leakage. Replay independently via each label's maximum nearest-edge distance. A sign outside every interval has infinite required depth. This is a feasibility bound, not a significance search. No assertion that a whole short interval can actually be padding.

### Follow-up 8 — structural and reserved-alphabet power (fixed before running)

Two stress tests distinguish literal exclusivity from a bias toward low counts. Reuse all 96 paired conditional ceiling controls per family from follow-up 3, preserving each panel's equality structure, openings and all marginal counts. Run the unchanged primary detector on both members of each pair (independent phase arm ceiling-shift-<family>-<tag>, case index). Require ≥72 detections and ≤8 any false calls at this favorable geometry-specific maximum. These are secondary simulations and may have fewer than half of tails assignable. Separately reserve nine glyphs completely, selected as the nine least frequent entire-body labels absent from all opening prefixes (ascending tie break). Replace their suffix occurrences in the shuffled backgrounds with uniform ordinary labels avoiding adjacent repeats. Insert reserved signs at ceil(half) tails, or the same number per panel at random positions. Use 24 paired packets per family, original 18/2 criteria, arms reserved-row/reserved-atlas. Count coverage by exclusive signs directly as a positive control (require all plants and ≤2 negatives covering at least the planted number of tails with no outside occurrences). This checks a different generative law, not another Eye decision.

### Follow-up 9 — a shared but nonexclusive edge inventory (fixed before running)

A small shared pool could be used for padding and for ordinary text. It predicts reuse of the same edge signs across panels. For each of rows and atlas, and heads, tails and either edge separately, count equal-label cell pairs across different panels only. Count every pair of physical cells once per statistic, no within-panel matches. This equals half the sum of each site's same-label count at equivalent sites in the other eight. Use the same joint circular-shift design with 1,999 shifts per packet and Holm over six inclusive upper tails. Independently replay the Eyes by explicit edge-pair comparisons from reverse coordinates. Check the null means against exact sums of suffix histogram products weighted by numbers of endpoint pairs. Also compare to 1,999 draws from follow-up 3's fixed-equality, fixed-count assignment null. A robust excess needs both adjustments ≤.05 for the same statistic. Secondary only.

Use 24 new pairs per family per pool size (3,9), drawing a common pool of the least frequent complete-body signs, ascending ties. On shuffled no-double backgrounds replace ceil(half) of distinct tails or matched random positions per panel with independent uniform pool members, excluding immediate neighbors (allow same old sign). Require ≥18/24 corrected planted-tail calls and ≤2/24 any random calls for each pool size and family under the circular null. For the equality null report conditional Eye sensitivity only, since fixing repeated labels can condition away the planted reuse. No further Eye menus after this check.

## What was run

From the repository root, run `python3 -B scripts/work/W481/NAME.py` in the order below. System Python 3.9.6, standard library only. The available python3 lacked NumPy. All result files are in `results/work/W481/`. Times are elapsed seconds including scoring and checks, excluding final file serialization. Some runs overlapped.

| NAME | Work | Seconds |
|---|---|---:|
| screen | E via scripts/corpus.py, data/derived/messages.json and trigrams.csv, A via results/eye_passage_context_atlas_20261029/ATLAS.json, 97 packets | 26.88 |
| replay | archived results/rowlayout_1824_20261126/LAYOUT.json and base-5 CSV, all 97 | 28.87 |
| inventory | 12 exact bounds and 256 tiny controls | 0.81 |
| bias | 97 diagnostics and 96 full-dose packets | 52.49 |
| conditional | six exact distributions, simulation and 768 control packets | 23.24 |
| heads | 104 statistics on 100,000 assignments including observed | 10.15 |
| sync | 141,960 tuples per packet on Eyes and 192 controls | 863.55 |
| orientation | two parity checks and unrestricted replay | 26.68 |
| zones | all depths through max width, both directions | 0.66 |
| stress | 96 reserved and 384 repeat-preserving packets | 146.39 |
| reuse | six cross-panel counts and 192 controls | 49.78 |
| audit | independent checks on 768 additional control packets | 231.36 |

The ten unstaged JSON receipts total 473,445 bytes with a maximum of 127,910 bytes, checked directly because the staged budget check had no staged files. The scripts write NAME.json except replay and audit, which check the other receipts. SHA-256 digests are converted big-endian to Python Random seeds. Case numbers start at zero per arm. Main arms are eye, main-row, main-atlas. Draw shuffled suffixes in panel order, sample natural-order distinct tails, sample matched positions in panel order, draw replacement values in sorted site order, then generate shifts for the first packet before drawing the second packet's replacements and shifts. The full-dose and reserved arms use the corresponding family suffix. The conditional arms use cond or ceiling plus family and paired assignments without shifts, conditional-mc for the simulation, tiny for exhaustive toy comparisons, head-max for phase scans. The synchronized calibration samples heads in place of tails. RNG loops in each named script define the exact stream.

## Results

### Primary test

Both carriers and physical triangles agree on 1,036 raw cells and 1,027 body cells. There are 33 eligible row pairs and 29 distinct eligible atlas intervals from 36 legs. W2 and W3 have no atlas intervals. The score columns in screen.json stat are T−H rarity, TV(H removed)−TV(T removed), T−M, H−M, TV reductions T and H, rarities H/T/M, TV before and after H/T. The panels arrays store the three rarity sums then the three TVs.

| Family | H/T/M votes | H | T | M | T−M | H−M |
|---|---|---:|---:|---:|---:|---:|
| Rows | 33/33/66 | 4.60084 | 4.48436 | 4.46015 | +.02421 | +.14068 |
| Atlas | 28/24/47 | 4.50512 | 4.46330 | 4.34721 | +.11609 | +.15790 |

| Family and contrast | Observed | Central 95% of shifts | Inclusive count / 2,000 | p | Holm |
|---|---:|---:|---:|---:|---:|
| Rows T−H | −.116479 | [−.18409, .17513] | 1814 | .907 | 1 |
| Rows TV advantage | −.000754 | [−.00716, .00683] | 1173 | .5865 | 1 |
| Atlas T−H | −.041817 | [−.21694, .20935] | 1317 | .6585 | 1 |
| Atlas TV advantage | +.003021 | [−.00518, .00658] | 408 | .204 | .816 |

| Panel | Original TV | Rows drop H | Rows drop T | Atlas drop H | Atlas drop T |
|---|---:|---:|---:|---:|---:|
| E1 | .351354 | .355674 | .345510 | .349417 | .349417 |
| W1 | .346698 | .356189 | .359432 | .347270 | .353784 |
| E2 | .325153 | .331683 | .330468 | .318956 | .331193 |
| W2 | .326989 | .329726 | .335611 | .326989 | .326989 |
| E3 | .352537 | .356341 | .350449 | .353760 | .351066 |
| W3 | .309420 | .307652 | .315842 | .309420 | .309420 |
| E4 | .331142 | .329715 | .339616 | .354167 | .343598 |
| W4 | .290564 | .301264 | .290021 | .308302 | .290564 |
| E5 | .335654 | .334100 | .342180 | .343126 | .328187 |
| Mean | .329946 | .333594 | .334348 | .334601 | .331580 |

The reverse calculation uses j′=n−1−j, shifts in the opposite direction and TV as one minus histogram overlap. It regenerated identical data and used the same seeded control and shift generator. All 97 packets agreed within 1e−12 on observed summaries and exactly on inclusive hit counts, Holm adjustments and decisions. No plaintext outputs were generated.

### Follow-ups 1 and 7 — can the signs be reserved?

Every label at an eligible endpoint also occurs outside the combined one-cell edge mask after clock 23. For a label with t tail occurrences and c outside uses, add (t,c) once or skip it. The minimum cumulative cost at coverage ≥k gives a lower bound for any proposed reserved subset, even allowing every use on an eligible site to count as padding. The dual program maximizes attainable coverage per cost. Both agree through full coverage, as do exhaustive subsets of 256 eight-label toy problems. An added synthetic reserved label at all tails costs zero as required.

| Family | Tails | Required | Whole bodies, tails only | Whole, either | Suffix, tails only | Suffix, either |
|---|---:|---:|---:|---:|---:|---:|
| Rows | 33 | 17 | 124 | 118 | 105 | 99 |
| Atlas | 24 | 12 | 111 | 108 | 84 | 81 |
| Union | 56 | 28 | 165 | 154 | 126 | 114 |

Entries after Required are minimum outside uses. At depth seven the row and atlas zones cover 458 and 246 of 811 post-opening cells. Only glyph 28 in rows and glyph 27 in atlas are confined to those respective zones. They cover two and one heads respectively and **zero tails**. The union covers 596 cells and admits seven confined labels covering seven heads and six tails. Half-tail coverage still costs 43/53/33 outside uses for rows/atlas/union. First zero-cost depths for half of heads/tails are 13/12 for rows, unattainable for atlas and 12/12 for the union. Those widths consume most of a row pair. Independent maximum-distance checks agree at every depth.

### Follow-up 2 — sensitivity of the TV requirement

| Dose and family | Corrected rarity | Corrected TV | Both corrected | Full call | Any random call |
|---|---:|---:|---:|---:|---:|
| Half rows | 21 | 3 | 3 | 2 | 0 |
| Half atlas | 22 | 2 | 2 | 0 | 0 |
| All rows | 24 | 6 | 6 | 5 | 0 |
| All atlas | 24 | 5 | 5 | 4 | 0 |

All denominators are 24. Even dropping the additional absolute-improvement and middle checks leaves joint detection well below 18. Random deletion shortens sparse empirical distributions. For suffix size N, label multiplicity u and k deletions, average each label's renormalized absolute difference over R removed copies with mass C(u,R)C(N−u,k−R)/C(N,k). Counting the placements of u copies instead and using histogram overlap agrees within 1e−14.

| Tail deletion, mean change in TV | Observed | Random subset expectation | All circular phases |
|---|---:|---:|---:|
| Eyes rows | +.004402 | +.005357 | +.005400 |
| Eyes atlas | +.001634 | +.003631 | +.003630 |
| Half plants rows | +.002123 | +.005312 | +.005328 |
| Half plants atlas | +.001405 | +.003518 | +.003496 |

In each family 22/24 half plants beat the uniform baseline and 22/24 beat the circular baseline, but only 6/24 rows and 2/24 atlas plants actually reduced TV. The atlas also removes fewer tails than heads. Repeating the masks inside every shift accounts for this difference in the p-value.

### Follow-up 3 — conditional rare-hit test

Within each freely permutable class of m names with r low ranks, every r-subset is equally likely. The weight of a name is its number of occurrences on the mask. Counting subsets by sum of weights and convolving the counts gives the inclusive tails below. Reverse enumeration groups names by equal weights and counts ways by binomial coefficients. All six full distributions agree exactly after normalization. In conditional.json, movable counts sites in classes where the class score can change. Floor is the probability of the largest attainable count.

| Sites | Hits | Movable | Expected | p | Holm | Floor |
|---|---:|---:|---:|---:|---:|---:|
| Row tails | 2 | 17 | 2.520 | .75253 | 1 | 2.44e−15 |
| Row heads | 11 | 16 | 3.747 | .0000340 | .000204 | 4.35e−14 |
| Row either | 13 | 33 | 6.268 | .001859 | .009296 | 5.88e−24 |
| Atlas tails | 1 | 12 | 2.528 | .94881 | 1 | 9.42e−10 |
| Atlas heads | 3 | 13 | 2.671 | .52555 | 1 | 6.26e−11 |
| Atlas either | 4 | 25 | 5.199 | .82499 | 1 | 7.93e−16 |

The simulation agrees within the declared .02 absolute tolerance. Its estimate .00025 for row heads is too imprecise to estimate that small tail reliably, so the exact replays matter. The conditional test found 73/96 row and 81/96 atlas half plants with 0 and 2 random-location calls. Maximizing rare placements under the observed equality constraints gives 16 and 12 attainable hits. It found 96/96 for both with 3/96 false calls each. This secondary detector has sensitivity under its own assumptions. Its row result is concentrated at the opposite end from the prediction.

### Follow-ups 4–6 — how sensitive is the head excess?

The 11 hits at clocks 25, 51, 77 and 103 split 4/1/3/3. Dropping one panel leaves 8–11 hits versus 2.71–3.02 expected. heads.json records all 33 coordinates and glyphs, frequency tie ranges and deletion summaries per reference. The whole-body bottom nine include signs absent from many openings. Omitting openings moves several out of that group, including glyphs 82 and 76 at clock 25 in E1 and E2. Their other-eight counts stay at six but their rank intervals change from 6–9 and 6–10 to 13–21 and 17–24.

| Reference and tie rule | Head score | Shift mean | Fixed-phase exact p | Max over 104 p |
|---|---:|---:|---:|---:|
| Whole, ascending | 11 | 3.210 | .000138 | .00656 |
| Whole, fractional | 10.217 | 3.464 | .000336 | .03230 |
| Suffix, ascending | 7 | 3.390 | .046711 | .92346 |
| Suffix, fractional | 6.927 | 3.533 | .030141 | .86581 |

Every simulated fixed-phase tail is within .002 of the corresponding independently convolved probability. The synchronized comparisons use 26 × 26 × 21 × 10 possible offset tuples and the upward subset has 13 × 13 × 11 × 5 tuples. For the log statistic, ordering by the product of smoothed counts gives exact ranks because denominators are invariant. The independent enumeration uses separate CSV grouping and sorts all tuple scores directly. All 63 raw and all 63 minimum-p adjusted counts agree. The unrestricted uniform pseudo-head rejection rate is 7,097/141,960. The synchronized whole-reference k=9 test detected 93/96 half-head plants. Any of the 63 scores triggered on 8/96 paired negatives, exactly the allowed ceiling. This calibration passes for the secondary head check only.

| Control | Whole k=9 | Collapsed k=9 | Suffix k=9 | Whole log | Collapsed log | Suffix log |
|---|---:|---:|---:|---:|---:|---:|
| Synchronized | .00413 | .01377 | .07830 | .05359 | .08679 | .06272 |
| Synchronized up | .02044 | .05013 | .23045 | .12361 | .14750 | .09812 |
| Independent up | .01010 | .03360 | .37020 | .11940 | .15220 | .12640 |

Entries are adjusted within each 63-member menu. The minimum unrestricted adjusted p comes from suffix k=20 (160/141,960), also the minimum for synchronized up (80/9,295). Independent up instead favors whole k=11 (50/10,000). These are correlated diagnostics selected after the primary result. None of the three controls passes the specified all-reference k=9 requirement. Counting the most infrequent signs and averaging log rarity give different answers.

### Follow-up 8 — stress tests

| Control | n | Rarity | TV | Joint | Full call | Any negative call | Exact exclusive positives / negatives |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reserved row | 24 | 24 | 4 | 4 | 2 | 0 | 24 / 0 |
| Reserved atlas | 24 | 24 | 2 | 2 | 1 | 0 | 24 / 0 |
| Conditional maximum row | 96 | 95 | 10 | 10 | 7 | 0 | 0 / 0 |
| Conditional maximum atlas | 96 | 61 | 1 | 1 | 1 | 0 | 0 / 0 |

The audit separately verified the focal scores, adjusted tails, focal decisions and exclusive counts on all 480 stress packets, as well as both families on all 96 full-dose packets. The exact test recovered every genuinely exclusive half-tail plant. Even that setting gives low power for the original joint statistic. Conditional controls keep the observed panel histograms so a rare sign at one location may remain common elsewhere.

### Follow-up 9 — cross-panel reuse

For suffixes i,j with edge counts a,b, the shift expectation is ab times the dot product of their empirical suffix frequencies. Within-body repetitions do not enter the match count. Explicit cross-panel cell comparisons reproduced every Eye shift score. The audit verified all 192 control packets by subtracting within-panel sums of squared counts from pooled sums of squares and halving. Seeds are reuse, reuse-fixed and reuse-{row,atlas}-{3,9}.

| Sites | Observed | Exact shift mean | Simulated shift mean | Upper p | Fixed-equality mean | Upper p |
|---|---:|---:|---:|---:|---:|---:|
| Row tails | 3 | 6.097 | 6.129 | .961 | 6.380 | .985 |
| Row heads | 4 | 6.097 | 6.165 | .8795 | 4.748 | .721 |
| Row either | 19 | 24.389 | 24.501 | .892 | 24.354 | .9295 |
| Atlas tails | 0 | 2.931 | 2.905 | 1 | 1.320 | 1 |
| Atlas heads | 0 | 4.098 | 4.098 | 1 | 2.543 | 1 |
| Atlas either | 6 | 14.020 | 14.037 | 1 | 8.429 | .911 |

Every adjusted p is 1. With three shared signs, the recurrence test detects 24/24 plants in both families, with 1 row and 0 atlas false calls. With nine it detects only 16/24 rows and 7/24 atlas, with 0 and 1 false calls. There is no excess under the narrow well-detected law. The wider pool remains poorly tested.

## Limits

The initial claim stays **UNCLEAR** because both calibrations missed their sensitivity requirement. The deterministic bound concerns a global fixed inventory used exclusively in the specified zones. It says nothing about glyphs with ordinary uses elsewhere, per-panel alphabets, nonliteral output transformations or real boundaries missed by the geometry. Fixed masks do not reproduce discovery of atlas spans. Shuffling changes their internal structure, while the separate conditional test preserves isomorphism but changes cross-panel literal agreements. All secondary p-values are local to the stated menus on reused data. No recovery, fitted key, planted recovery gate or readable text was attempted.

## Next

No further Eye scan on these masks is warranted. The primary prediction, its sensitivity, strict and relaxed inventories, and the strongest opposite-edge effect have all been tested. Further choices of rank or edge width on these same panels would reuse the anomaly. If independently sourced panels become available, preselect a single head score and one opening treatment before inspecting them (about 30 minutes plus data verification).

WORK_SUMMARY id=W481 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=23
