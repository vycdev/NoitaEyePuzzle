# W512 — Price edited copies under the printed gear (Codex worker, GPT-6, 2026-12-12 06:50:26–07:10:57 UTC)

## Result

The printed gear fails the two-substitution prediction on three of 18 full pairs. P03 and P18 require four changed inputs each, and P09 requires three.
These are exact minima even when each passage gets its own best starting tooth and each leg gets its own anonymous output residues.
Independent panel resets still cannot accommodate all the pairs. Changing the order of the input letters can work locally, including a single moved letter per passage under one common reset.
This rules out a specific substitution budget. It does not identify a key, a plaintext or the actual mechanism.

## Test as fixed before running

I2231-9 motivates the gear. Searches for the idea ID, Kryha, printed/stepping gear, gear cipher and 17-tooth/increment in notes/IDEAS.md and data/research-map.json found no full edit census. W499 geometry tested zero edits on selected 24/26 patterns. Here use W499 screen.atlas and offsets (W060 cross-check) on **full** A pairs. Reconcile physical triangles, JSON and CSV per batch 25, remove raw index zero only, rank body values in ascending order, retain 66 at clock zero. No keyed recovery or chart completion.

For each of 18 atlas pairs with starts a,b, test p=0..16 on leg one, q=(p+b−a) mod 17 on leg two. At local i offset U or V starts at zero and advances after emission by cyclic 7 6 7 5 6 7 6 8 6 10 5 6 5 7 6 5 9 mod 83. Any constant displacement is absorbed in that leg's independent residues. For each corresponding class c of the identical first-occurrence patterns, assign Xc,Yc separately injectively. Charge one if Xc−U differs from Yc−V. At most the modal frequency of V−U per class can be retained. Try modes first and backtrack over differences and free residues to minimize total cost, using the modal bound. Save both sides of the certificate at each phase, take least cost then first phase. Separate equal teeth. Refute the universal two-edit prediction iff any certified minimum exceeds two. Otherwise report local compatibility only. This is a deterministic constraint check with no significance claim.

Exhaust all equality partitions of seven positions on seven sites at all 289 ordered printed phase pairs. Cross-check by independent finite injection enumeration with symmetry reduction. Plant 0,1,3 substitutions on isomorphic outputs at width 34 on 83 sites for each ordered phase pair (SHA-256 W512|plant|case as big-endian Random seed). Require no overcharge at planted phase or after phase minimization. Replay every Eye phase witness on rotating lists, recount lower bounds independently, reject damaged certificates. Any unresolved bound or failed check leaves affected result UNKNOWN.

### Follow-up 1 — visible edits and mandatory locations

The first plants use fresh singleton outputs at edited positions. Those edits can disappear into the two local charts. Before further controls, require visible errors. For every p≠q make width-34 examples with 1, 3 and 4 disjoint nonadjacent pairs conflicting in travel and all remaining labels singletons. Greedily take lexicographically first free conflicting pairs. Force one error per pair in a physical plant. Require exactly the planted price at those teeth, at most that after phase selection. Also use a label at all even positions with distinct odd fillers. Check by counting equal wheel separations at those visits that ≥3 edits survive even after optimizing over distinct teeth, or report failure of this stress control.

For each A pair count all minimum position masks across best phases and list mandatory and possible edits (intersection, union). Use individual choices of maximum-size equal-difference groups. Verify each mask with a witness and compare against direct enumeration of deletions for the three rejecting pairs. Report smallest subsets of repeat visits that by themselves rule out ≤2 at all 17 starts on those pairs, searching increasing cardinality then lexicographic order. A singleton within a subset contributes no constraint. This tests whether removing peripheral positions changes the contradiction while keeping clocks fixed.

### Follow-up 2 — reset sensitivity

Before running, score all 17×17 ordered teeth per full pair, isolating the 17 equal choices. Test if any minimum still exceeds two under unrestricted distinct teeth. Next tabulate the original pair-local costs when the **phase origin** is common, p=(a+h) mod 17, h=0..16. Finally allow one phase origin per involved panel and count assignments meeting a two-edit budget per edge with (i) equal teeth allowed, (ii) distinct teeth required on each edge. Report counts by connected component, smallest common per-edge budget and minimum number of equal-tooth edges needed at budget two when feasible. Independently count via elimination or a different traversal. These are necessary tests using independent local charts throughout. No shared residues or key fit.

### Follow-up 3 — smallest reset conflicts

Find all inclusion-minimal unsatisfiable edge subsets for the two-edit rule in each component and both reset variants. Enumerate permitted-edge bit masks over all panel origins, check minimal forbidden sets against submasks and independent direct joins. Report maximum simultaneous support and indispensable ties among feasible assignments. Focus on the smallest conflicting passages.

### Follow-up 4 — substitutions versus insertions and deletions

Keep actual displacement and uninterrupted physical stepping, now charge unit Levenshtein distance between the two equal-length input windows. A strict improvement on a primary minimum ≤4 can use at most one deletion per leg, plus at most one substitution. Enumerate all such potentially improving alignments for P03, P09 and P18. Test the two-edit indel escape at **all** ordered teeth for those three, including equal starts as controls. For the other pairs a strict improvement would have cost below two and cannot use gaps. Only for primary refutations, also count whether the indel escape is available with both omitted positions internal (neither endpoint). No inference of actual edits.

For aligned indices i,j require Y[s[j]]−X[s[i]]=V[j]−U[i]. Propagate modular potentials on a bipartite graph, rejecting inconsistent cycles and duplicate residues on either leg within a connected component. Pack components by free translations with exhaustive backtracking if needed. Independently cross-check by merging translated groups, verify surviving assignments by wheel replay and direct distance, exhaust seven-site short instances against all charts. A price above two still rules out the broader local claim, otherwise only compatibility. Report capped cells as UNKNOWN. For reset sensitivity, separately count panel assignments admitting distance ≤2 using *all* pairs if needed to decide whether the reset conflicts persist. Retain the same two reset variants. Do not combine charts.

### Follow-up 5 — how local is a two-edit escape?

The first two gap rows allowed every reset combination. An insertion and deletion can shift nearly the whole passage. Before a separate census, minimize |i−j| (number of matched positions shifted by one) over one omission on each leg or ordinary ≤2 substitutions (width penalty zero). Keep the 17 actual phases, including joint common origin, and the two panel-reset variants. Give the least worst shift for each, plus the same results requiring both omissions internal. Show which direction works and distinguish a resynchronization in the shifted section (equal teeth there). Enumerate increasing distances in both directions. Use independent potential fusion for negatives and wheel certificates for positives, verify against the first gap run. This measures the cost of a stricter alignment condition without changing the original rejection.

### Follow-up 6 — local reordering instead of gaps

One adjacent transposition can be priced as one operation. For all 18 pairs and 17 actual phases, add up to two adjacent transpositions, or one adjacent transposition and one substitution anywhere. This covers either order, since the free position can be transported through the swap. Compare the minimum per pair at threshold two with the substitution-only and gap arms separately. Require a feasible cost ≤2 for every pair for local survival. If any still fails, allow a single arbitrary transposition (not a block move) plus at most one substitution on the failing pairs. Cross-check all decision cells by two graph methods and physical replay. Exhaust tiny short transposition patterns against the seven-site injection oracle. These tests are alternatives to moving a long stretch, with no change of the clocks.

### Follow-up 7 — one local four-leg template

P06, P07, P08, P14 and P17 share the identical 28-position pattern. At E3[62], E4[71], W4[74], E5[72] this gives four copies, including the E4–W4 comparison inside P09. Test that local passage jointly, with one independent residue assignment for each of the four legs and no external linkage. For each of 17 common clock origins ask whether all six input pairs can simultaneously be within two substitutions. Also price distance to a single anonymous template, minimizing the maximum over legs, then total changes, and separately minimizing total changes. This distinguishes a common template with edits on several branches from pairwise copies. Each repeated class occurs twice. Enumerate the possible template differences at those three revisit pairs, requiring a change on every leg whose travel disagrees. Use an arbitrary free translation per class to witness the lower bounds if possible, otherwise report them as bounds only. Verify by physical playback and exhaustive deletion checks on the six repeat visits. No named inputs.

### Follow-up 8 — two arbitrary swaps and moving a single letter

P03 still fails one arbitrary exchange plus one substitution. Complete the two-operation exchange menu on the original three rejections. At each actual phase, two arbitrary exchanges of input positions are either disjoint, a three-cycle, or cancel. A support of size 3 or 4 must cover all conflicts between repeat visits outside it. Enumerate such supports and all relevant permutations. Compare that pruning with a separate unpruned symbolic test and verify surviving charts. Report whether any pair still costs above two when arbitrary exchanges and substitutions are allowed.

For the gapped rescue also require the two omitted input letters to be equal (a single moved letter), both gaps internal. Minimize separation per rejecting pair over actual phases. Use the same exact graph and independent merge checks, compare with the unrestricted internal gap minima. If no such move exists the indel arm requires a changed letter. Keep moves separate from the exchange menu.

### Follow-up 9 — a clock change caused by the substitution itself

Finally test a narrow timing escape at the registered displacements. Keep all matched positions fixed. Only after a true substitution may a leg consume zero or two teeth instead of one, then resume normal stepping. Enumerate at most two substitutions. At each allow ordinary advance on both legs or a one-tooth slip on exactly one leg. Also separate the four fixed variants where every substitution triggers the same specified slip. For each of 306 cells report feasibility and minimum through two for each policy, first legal substitution positions and phase choices. Require exact mismatch at each paid site. Verify by a second physical simulation and direct condition on retained and deleted differences. Exhaust reduced clocks and compare against an independent enumeration. Report whether any single policy and whether the flexible variant preserves every pair locally or under one common phase. This is a separate timing hypothesis, without extra fitted wheel increments.

### Follow-up 10 — can a common reset use moves alone?

For all three primary rejections the first minimum internal gap witness can move a letter without changing it, at every actual phase. Finish the common-origin check for **all** 18 full pairs. Permit either exact agreement or one internal single-letter move per pair. Compare with allowing up to two ordinary substitutions instead of the move on any pair. Minimize worst moved distance, then number of moves, over h=0..16. Record all 306 local minima. Replay an optimal move by physically removing and reinserting a rank and by reversing the action. Compare the lower search with symbolic fusion on all interior moves, and with the established gap lower bounds. No shared charts across pairs. This finishes the distinction between changing the copied letters and changing only their order.

## What was run

Run from the repository root with `python3 -B scripts/work/W512/<file>.py`, using the stems below in order. Standard library only, assertions on. The receipts are in [results/work/W512](../../results/work/W512/). Seconds are elapsed per completed run, with up to two overlapping. The random case string is `p-q-e` in decimal with hyphens, loops p, q, then edits 0,1,3. Other runs are exhaustive or deterministic.

| Script or argument | Seconds | Coverage |
|---|---:|---|
| price | 0.16 | 18 × 17 phase cells |
| wheelcheck audit plants tiny | 0.15 + 15.10 + 39.70 | Independent replay, 867 plants, 253,453 tiny cells |
| locations | 0.50 + 8.65 | 249 phase/mask witnesses, 816 forced plants, 272 stress cells |
| resets, conflicts | 4.63 + 1.24 | 5,202 phase cells, 4,913 and 83,521 panel settings |
| gaps | 340.39 + 3.32 | 1,088,029 alignment tests plus component counts |
| shift, recheck | 6.86 + 132.36 | 14,875 alignments × 289 phases, 1,850,928 independent merge tests |
| swaps | 222.02 | 1,095,376 graph tests |
| quartet | 1.36 | 17 origins × four legs |
| moves | 68.29 | 352,745 permutations × 17 phases, 29,898 move tests |
| timing | 72.78 | 3,095,581 edit schedules |
| common | 12.78 | 12,408 internal moves × 17 phases |
| verify | 1.83 | Standalone CSV replay of saved certificates |

The standalone verifier checked all 306 primary witnesses, 3,837 saved gap witnesses, 786 timing records and the saved move, exchange and four-leg certificates. The 17 unstaged JSON files total 1,197,214 bytes, largest 781,044. The staged budget check had no staged files to inspect.

During setup a helper name collided with W499's check module, which read public simulation summaries and stopped at a missing generated W499 file before writing. Renamed the local helper to wheelcheck. Sorted the expected positions in the forced plant check after an order-only assertion failure. Neither correction changed the test or scores.

## Results

### Exact prices at the registered displacements

The two starts are body clocks. The best teeth refer to the first leg. Masks count distinct minimum sets of positions disabled, collapsing phase ties. The last two columns relax the displacement and count **ordered distinct** teeth, giving the best cost and number of ≤2 cells out of 272. [All residues and disabled positions](../../results/work/W512/prices.json) are in first-appearance order for each leg, with local positions zero-based.

| Pair | Starts | Length | b−a | Minimum | Best teeth | Masks | Free min | Free ≤2 |
|---|---|---:|---:|---:|---|---:|---:|---:|
|P01|E1[52] / E2[64]|25|12|2|1,4,11|12|0|116|
|P02|W1[61] / E2[36]|25|−25|1|9|2|1|44|
|P03|W1[28] / E2[33]|28|5|**4**|0,3,8,10,11|48|1|6|
|P04|W1[59] / E2[69]|27|10|1|8|2|1|44|
|P05|W1[31] / E2[71]|25|40|2|2,3,16|12|1|44|
|P06|E3[62] / E4[71]|28|9|0|3|1|0|74|
|P07|E3[62] / W4[74]|28|12|1|12|2|0|74|
|P08|E3[62] / E5[72]|28|10|0|14|1|0|74|
|P09|E4[67] / W4[70]|34|3|**3**|0|8|2|4|
|P10|E4[81] / W4[84]|26|3|1|7,14|3|0|128|
|P11|E4[56] / E5[57]|33|1|2|5,6,11,14,15|8|1|118|
|P12|E4[67] / E5[68]|30|1|2|9|4|1|16|
|P13|E4[70] / E5[71]|28|1|0|12|1|0|74|
|P14|E4[71] / E5[72]|28|1|0|13|1|0|74|
|P15|W4[67] / E5[65]|33|−2|1|4|2|1|16|
|P16|W4[73] / E5[71]|28|−2|0|10|1|0|74|
|P17|W4[74] / E5[72]|28|−2|0|11|1|0|74|
|P18|W4[33] / E5[32]|33|−1|**4**|0,1,2,3,9,10,12,16|112|2|8|

Six minima are zero, five are one and four are two. Just 72 of 306 fixed-displacement cells cost at most two. **Same phase** never occurs at these signed gaps. When forced separately it costs zero on all 306 controls, as both offsets coincide.

### Why these are exact

For one class c, each visit demands the same residue difference Yc−Xc. Keeping a most frequent difference d saves the most visits. After k classes, choose X outside the k used left residues and the k used right residues shifted by −d. At most 2k sites are forbidden. Here k≤29, so every combination of modes extends. Backtracking never needs a worse difference on these pairs. The argument also covers adding a common constant to every increment and multiplying the sequence by any nonzero residue mod 83. The constant cancels at matched clocks and scaling preserves equalities. This invariance is for the substitution test.

For a short manual check, two equal labels at i,j can both stay only if the sums of teeth from i through j−1 agree modulo 83 on both legs. Apply this to each pair of visits.

- **P03.** Visits 2 and 19 always agree in travel, and the third visit 15 joins them only at p=10. The other potentially costly pairs (1,9), (11,18), (12,21), (13,16) are free only at 11,3,8,0 respectively. At most one of five charges disappears. The remaining repeat (5,22) is always free.
- **P09.** The five two-visit classes (0,18), (1,27), (2,30), (5,9), (16,29) have free-tooth sets {1,2,8,11,12}, {1,2,10,13}, {0,4,13,16}, {0}, {10}. At most two are free at once. The triple (22,26,32) is wholly free at 0, where two pairs are free, attaining three edits.
- **P18.** The six pairs (2,6), (5,16), (7,32), (19,29), (20,27), (22,30) have free sets {3,12,13}, {10,15}, {0,6,16}, {0,3,7,9,10}, {1,2,9,12,16}, {1,2,8}. No tooth occurs more than twice.

The first optimal deletion masks are {9,15,18,21}, {18,27,29} and {6,16,27,30} respectively. No position is mandatory across all optimum masks in any pair. [Minimum refuting subsets](../../results/work/W512/masks.json) need only 8, 10 and 8 visits, with 9, 5 and 1 such subsets. For example, P18 needs only (2,6), (5,16), (7,32), (22,30), whose four free sets are disjoint. Clocks stay fixed when ignoring other visits.

### Controls

Reconstruction by W499 row slicing agreed with both derived files. The audit used corpus.triangles and direct retained subsets, replaying 8,755 aligned positions and rejecting 612 corrupted receipts. The independent seven-site oracle enumerated 130,921 injection pairs up to class ordering. All difference multisets through six classes are attainable. At seven, exactly the zero-sum multisets work. All 877 partitions × 289 starts matched, including 234 cases requiring a real one-edit injection penalty beyond the modal bound.

All 867 original plants fitted with zero edits because the edited singleton residues were free. On the stronger plants all 816 gave exactly the intended 1, 3 or 4 at the planted teeth. Only 34/272 in each arm retained the full cost after choosing the best start. The alternating-repeat control needed 10–14 edits across distinct teeth. Thus the price is a lower bound on actual changes, never an estimator of their number.

### Follow-ups 2–3 — resets

A common origin fits at most 7 of 18 pairs at cost ≤2. Its best possible worst cost is five. With independent panel origins, only seven panels occur and the graph splits into two components. [Counts](../../results/work/W512/resets.json) and [minimal conflicts](../../results/work/W512/conflicts.json) were checked by separate traversals.

| Panels | Origin tuples | All pass | All pass, unequal teeth required | Least worst cost, either / unequal |
|---|---:|---:|---:|---:|
| E1 W1 E2 | 4,913 | 0 | 0 | 3 / 3 |
| E3 E4 W4 E5 | 83,521 | 18 | 0 | 2 / 3 |

Even allowing equal teeth, P02+P03+P04 and P02+P03+P05 are each minimal contradictions. At most four of those five first-component edges fit. All 18 passing settings in the second component require equal teeth on P18, six only there. For distinct teeth the minimal conflicts are P02+P03, P02+P04+P05, P15+P18 and P09+P12+P18. At most 12 of the 13 second-component edges can then fit.

### Follow-ups 4–5 and 10 — changing the alignment

All three prices drop to exactly two under unit Levenshtein edits. One edit cannot suffice for equal-length strings unless it is a substitution. All 17 actual phases on each reject admit two internal gaps. Across all ordered phase pairs, 289, 259 and 289 admit them when endpoints are allowed. A component potential fixes relative residues, so a bad cycle or within-leg collision rules out a match. All 95,721 positive graph tests packed without backtracking. The other 789,308 cycle and 203,000 collision failures agreed with reverse group fusion. All 69,360 short seven-site gap tests agreed with explicit input projections.

| Pair | Gap alignments at actual phases | Both internal | Least shifted length | Example p, omit left, omit right |
|---|---:|---:|---:|---|
| P03 | 829 | 788 | 4 | 10,9,13 |
| P09 | 803 | 654 | 11 | 0,16,27 |
| P18 | 952 | 852 | 13 | 1,6,19 |

These examples shift the left input at i+1 against the right at i. The teeth there differ by b−a−1, respectively 4, 2 and −2, so no resynchronization is needed. The opposite direction also occurs, for example P03 at p=11 with omissions 15 and 11. The minima survive requiring internal gaps. The symbolic check represented each relative potential as a sum of a function of p and one of q and compared all 289 settings together. Direct fusion reproduced every minimum and 16 threshold joins.

With substitutions or gaps at cost ≤2, all 4,913 first-component settings and 66,453 second-component settings work locally (3,536 and 41,832 with unequal teeth required). Minimum worst shift lengths are 3 and 0, or 3 and 12 with unequal teeth. Those minima hold with internal gaps too. Under a common origin, 13 of 17 settings work and the least worst shift is 17 at h=14.

Even requiring the omitted symbols to be identical preserves each reject's internal minimum at every actual phase. [Moving only one letter](../../results/work/W512/common.json) works for 12 common origins, with 295 move witnesses, six exact matches and five impossible phase cells. At h=14 all 18 pairs can use one move apiece. The longest is 17 on P09. Allowing substitutions as an alternative reduces that to 17 moves across the 18 pairs with the same longest distance. These are pair-local constructions.

### Follow-ups 6 and 8 — exchanges

No original rejection admits two adjacent exchanges or one adjacent exchange plus one substitution. One arbitrary exchange plus a substitution rescues only P09 (p=0, exchange 0 and 27, skip 16). All 151,725 short exchange tests agreed with seven-site enumeration. Two arbitrary exchanges rescue each separately. The permitted teeth are P03 {10}, P09 {0,10}, P18 {3,9,12}, with 4, 94 and 20 successful permutations. Just 1,300 of 5,996,665 permutation/phase cells survived the unchanged-position filter. An unpruned check agreed. P03 requires origin 16 and P18 requires 4,10 or 13, ruling out a common origin even with the exchange options.

### Follow-up 7 — four legs

The six pairwise lower bounds are attained simultaneously by aligning the four inputs at every class's first appearance. On the three revisit pairs (1,5), (12,25), (18,22), the four travel distances determine the remaining mismatches. Every origin has a worst pair cost of three. A common template is different. Its minimum worst branch cost is two at 14 origins and three at 4,7,14. The least total is four, attained with branch costs 1,1,2,0 at h=1 in E3,E4,W4,E5 order. Independent deletion enumeration and physical replay agree.

### Follow-up 9 — holds and double advances

The four fixed rules (hold left, double left, hold right, double right) support 16,13,13,16 pairs with separate starts. None admits P03 or P09. With flexible slip direction, P09 has two successful starts and P18 all 17, but P03 still has none. At best 16 pairs fit one common origin. The exact paid-site tests accepted 48,851 schedules. All 741,285 tiny decisions agreed with injection bitsets.

## Limits

Only registered full spans, this printed step law and the stated edit operations were priced. W499's reference to a historical experiment does not establish that its lost settings used these increments. Overlaps make the rows dependent. Neither a positive local witness nor the common clock tests enforce a single alphabet across passages. A minimum at or below the threshold is weak evidence because anonymous residues can hide genuine edits. There was no statistical discovery test, fitted key, language output or gate. The source of the Eye patterns remains unknown.

## Next

No further W512 run proposed. Both bounds are closed on every requested cell, including the reduced controls. The alignment, reset, timing and order alternatives above distinguish the local escapes. Linking alphabets across passages or changing the gear would ask a different question.

WORK_SUMMARY id=W512 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
