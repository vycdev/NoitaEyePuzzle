# W471 — Count maximal parameterized matches in the published density units (Codex worker, GPT-6, 2026-12-11T23:44:44Z–2026-12-12T00:09:42Z UTC)

## Result

At width 30 the 1,027 Eye body cells yield seven maximal renaming pairs covering 308 cells. Five run across bodies, all in the published E4/W4/E5 passages.
The specified shuffle test missed both before and after removing the strongest body pair (Holm .161 and .102).
The raw count is easily inflated by windows with no repeated glyphs. It rarely detected even four planted repeat-rich pairs.
Requiring repeats highlights previously recorded matches. This gives no new passage, plaintext or cipher identification.

## Test as fixed before running

Fixed 2026-12-11T23:45:24Z before reading E or running scores. W471 only. Targeted IDEAS and research-map searches for I2240-12, pdup, maximal p-matches, previous occurrence and CLEANROOM found [the proposal](../IDEAS.md) and [1242](../CLEANROOM_20261110.md) (57 pairs ≥25, 25 under another selection). [W346](WORK_W346.md) counts trie nodes. [W461](WORK_W461.md) assesses trimming of aligned cells. Here use whole maximal pairs, new units, cuts and deletion test. Compare only descriptively to [F2240-29](../gather/GATHER_2240.md).

Use E via W346 load_corpus, external raw index 0, natural order, zero-based half-open body clocks. Count distinct unordered starts including overlaps, within bodies and across bodies separately. Require a bijection on observed glyphs, all parameterized. Extend neither side by even one cell under any such map, respecting boundaries. Report full-body thresholds ≥30 and ≥150, opportunities, union of physical cells on either leg, counts divided by 1027, with neither, each and both W461 filters (width minus distinct ≥3, 4 × aligned literal count ≤ width). No trimming. For cross-body primary remove [0,LCP) on BOTH legs separately for each body pair, taking literal longest common prefix on that packet before matching, treating cuts as boundaries. Also report full maximal pairs surviving by simple rejection. No clipping across bodies. Compare independently by suffix-local previous distances and sliding diagonal maps. Check exact 30 renamings, boundary, overlap, 29 negatives and exhaustive small examples. Require exact replay.

N as in queue, 999 packets, random.Random seeded with big-endian SHA256 of W471|N|case (decimal case 0..998), shuffle suffix [24,end) in panel order from original on each attempt until no doubles including seam. Preserve the first 24, recompute LCP including chance continuations. Two upper-tail counts at ≥30 unscreened after pair cuts, total and total minus maximum contribution among 36 unordered body pairs, reselect maximum in every draw. Inclusive plus-one, Holm .05 over two, both required for SIGNAL, otherwise NOTHING for the prediction. Ties in maximum break in natural pair order. Other views descriptive only. Failed checks or incomplete simulation UNCLEAR. No fitting, gate or plaintext test.

### Follow-up 1 — why can a shuffle beat five?

Fixed 2026-12-11T23:47:34Z after primary counts 5 and 3, raw p .161 and .051. For the same N and 999 W346 Wilson Euler packets (arm Euler, cases 0..998, fix [0,24), per-body suffix endpoints and directed bigrams) verify seams, counts, movement, prefix and bigrams. Check all observed cross hits against A via W346. Score the same width-30 cuts, crossed with no screen, repeat alone, literal alone, both. Record cells, maxima, repeat distribution, number of contributing pairs, and share of N exceedances explained by zero-repeat matches alone. For each packet also collapse the five or other matches to counts with disjoint legs by exact maximum packing when small, or avoid packing via the simpler number of distinct contributing body pairs. Use the latter only for inference. Recompute the unscreened deletion and screen-specific deletion. Within-body hits count separately. For each law apply Holm jointly over 4 screens × (total, deletion, contributing pairs, within) × 2 laws = 32 comparisons. Treat as exploratory, no rescue of primary. To isolate novelty subtract all cross hits on the same pair and offset containing any registered whole core, in observations and draws. Report residuals descriptively. All matching replays required.

### Follow-up 2 — sensitivity to sparse versus distributed copies

Fixed 2026-12-11T23:48:22Z. Measure the actual primary conjunction on independent synthetic packets conditional on the same nine body histograms and 24-cell openings, so the exact same N reference applies. Use 256 per arm, W471 SHA seeds as above, cases 0..255. Arms control (fresh N), single (one copy pair), spread (four pairs on eight distinct bodies), triple (one copy shared by three bodies), distinct (spread with all singleton roles), weak (spread with one doubled role). Except where specified each 30-cell copy has five doubletons and 20 singletons. Shuffle panel order, take disjoint groups in order, shuffle roles rejecting adjacent doubles, pick suffix start uniformly per leg, assign distinct feasible glyphs uniformly without replacement, doubles first, shuffle the residual multiset, retry the assignment/fill until seams and adjacency pass (10000 attempts per leg). No condition on maximal extension, literal count or discovery. Require independently observed equality kernels, exact margins, no doubles and maximal full or cut hits enclosing planted sites (count losses from LCP separately). Report detections under the unaltered two-test Holm rule, also for repeat-only scores calibrated by the same N, descriptive only. No synthetic qualification for key recovery. This tests the sensitivity of the density statistic, not whether the Eyes were generated by those arms.

### Follow-up 3 — condition on the published passages

Fixed 2026-12-11T23:50:10Z. All five cross hits match A. Both self hits appear in [RM-self Stage 3](../REPEAT_MAP_20261029.md), with 24 and 23 linked positions. Its block null was uncertified and did not freeze all 18 passages. Here freeze [0,24) and the union of both legs of all A cores, then separately also the two published reset flanks including first mismatch cells per W346. For each mask use (a) uniform shuffle of all unprotected positions per body with full no-double rejection, (b) W346 Euler trails by free interval with endpoints fixed. Use 999 cases per arm, arm names core-N, core-Euler, flank-N, flank-Euler. Check atlas coordinates, intervals, support, margins and movement. For each observed within hit find the longest subinterval forced by literal protection on both legs and try single legal free-position swaps to break its ≥30 support on that diagonal. Count ≥30 repeat-screened within pairs and ≥30 repeat-screened residual cross hits outside registered alignments (same definition as follow-up 1). Replay all, Holm over eight upper tails. Degenerate results purely geometrical. This is a sensitivity analysis of prior matches with exposed coordinates. No new discovery claim.

### Follow-up 4 — width dependence and disjoint support

Fixed 2026-12-11T23:51:46Z. Cover I2240-12's stated 25–34 range plus W461 width 24. Match once at ≥24 by both implementations, filter maximal pairs, check ≥25 full count against 1242 and ≥30 against primary. In N and Euler replay each nested selection. Report full counts per 1027, within, cross after LCP and W461 repeat+literal subset. For raw pair-cut count and deleted count, take the less favorable inclusive upper rank at each width, then the best such width, recalculating all ranks and both selections symmetrically among Eye plus 999 nulls. Use Holm over the two laws plus the two disjoint tests below (four comparisons). Screened curves descriptive. At ≥30 finish exact maximum disjoint-leg packing of cross hits in every packet by clique search with a greedy coloring upper bound or equivalent exact recursion. Check against exhaustive small graphs. Compare disjoint count by upper tail, avoiding treating overlaps as independent. Do not select any of these in place of the fixed primary.

### Follow-up 5 — condition on opportunities for vacuous matching

Fixed 2026-12-11T23:52:38Z. A 30-window without a recurrence matches any other such window, independent of symbol identities. For each panel compute the full-body minimum repeats among all width-30 windows. Condition N on this minimum, capped at three (the W461 boundary), per panel. This leaves locations and all lag identities free. Rejection sample each panel independently, always retaining the fixed 24 and seam rule. Count attempts, require 999 packets with no more than 100000 raw permutations per panel per packet. Use arm min, same SHA convention. Primary analogues total and deleted evaluated under this different conditional law, Holm over two. Also tabulate the original N and plants' zero-repeat opportunities via a separate run calculation. For each cross-panel pair after cuts, count 30-seed pairs by products of per-leg distinct-window counts. Derive and verify the corresponding number of maximal zero-repeat hits directly from the neighboring repeat distances, without enumerating general matches. Report how many large raw totals disappear on rejecting these vacuous hits. All conclusions conditional, with no change to the original fixed decision.

### Follow-up 6 — compare counts to union coverage and remove the entire opening

Fixed 2026-12-11T23:53:59Z. Width selection gave adjusted .048 under Euler and .094 under N. Check stability with 9999 fresh simulations per law (arms tree and trail, same SHA convention). Hold [0,24), require the exact fork tree by rejecting whole N packets with any extra agreement at clock 24 among the first three. Euler already fixes those glyphs. In addition to pair cuts, score from 24 for all bodies (including genuine fresh maxima at the new boundary). This excludes accidental matches involving unrelated fixed prefix coordinates. In each geometry and law evaluate four endpoints: raw width-30 count, union cells at 30, width-selected count and width-selected union cells over 24..34. For every endpoint require persistence after deleting the worst body pair. For union delete the pair losing the largest number of unique cells, recomputing coverage from the other pairs. As in follow-up 4 take the worse rank across undeleted and deleted and for scans the best width thereafter. Report the worse rank directly for fixed tests (intersection-union), rerank selected scores for scans. Holm over all 16. Verify cut-from-24 maxima by direct suffix replay, union and deletion by direct sets versus bit operations and every rank by an empirical survival table. Report width-33 sensitivity descriptively. This tests the dependence on geometry, statistic and finite-simulation error, with the same exposed Eye input.

### Follow-up 7 — exact opportunity count

Fixed 2026-12-11T23:57:46Z. Independently validate the supply of all-distinct length-30 seeds under original N without Monte Carlo. Work wholly in [24,end) so positions are independent between panels, and keep the seam at 23. Use inclusion-exclusion on equal-letter bonds in the residual multiset with an ordered marked window inserted into one gap. Track selected species and ordered pairs of distinct selected species in the collapsed blocks. Check against exhaustive small words, including seam absent and present, and compare the resulting exact expectation for paired seeds to the 999 N draws in that geometry. Report seed expectations only, with no tail claim or conflation with maximal counts. If the enumeration disagrees, withhold this diagnostic.

### Follow-up 7 verification — simulation dispersion

Fixed 2026-12-12T00:07:46Z. The N sample mean of post-24 distinct seed pairs was 2.714 versus the combinatorial expectation 2.108. Report sample standard errors for N and for the first 10,000 unfiltered tree proposals (fixed length, including any subsequently rejected packets). Independently compute counts from sliding distinct suffix lengths and check N against the direct window sets. Use this only to assess simulation error.

### Follow-up 8 — check what coverage detects

Fixed 2026-12-12T00:02:08Z after the larger tree branch completed. Use the same 999 N reference and 1,536 controlled packets as follow-up 2. Compare raw and coverage calls at 30 under the same two-test Holm rule, without threshold selection. Count paired gains and losses and report coverage calls on no-copy, weak and all-distinct arms too. Check deleted coverage by two implementations in every packet. A high count on the all-distinct arm means sensitivity to diversity as well as repeated structure. Diagnostic only.

## What was run

Python 3.9.6 with bytecode disabled, single-threaded, one Python driver and one native matcher. From repository root, use the following in order. The first compilation emitted a denied xcrun cache-write diagnostic, but the binary built and all executed checks passed. The first structure run stopped before saving because the repeat histogram overwrote a similarly named list during aggregation. I separated the two fields and reran unchanged draws and tests. No scored failure was omitted.

```sh
mkdir -p generated/work_W471 results/work/W471
export TMPDIR="$PWD/generated/work_W471" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
clang++ -O3 -std=c++17 -fno-modules scripts/work/W471/maps.cpp -o generated/work_W471/maps
for driver in run structure power context widths vacuous coverage exact transfer dispersion
do
  python3 -B "scripts/work/W471/$driver.py" || exit 1
done
```

[Scripts](../../scripts/work/W471/) and [machine-readable results](../../results/work/W471/). Each driver writes its own JSON, except run writes primary.json. Times in seconds include independent replay. Primary 17.72, structure 33.32, power 46.22, context 59.99, widths 42.07, vacuous 94.20, coverage 722.07, exact 5.12, transfer 64.94. No bulk dataset. The native executable is a local build product only. The power generator uses arm-fill streams for residual whole bodies and the arm itself for placement. All Euler draws use W346's existing Wilson last-exit code. N uses uniform random permutations of positions, so equal multiplicities give the same number of permutations per visible sequence. Rejection conditions on the entire legal adjacency event for each panel.

[match.py](../../scripts/work/W471/match.py) buckets each seed by distances to previous equal symbols, zeroing distances reaching before that seed. It extends right, then tests the two predecessors by their first appearance in the match. The [native replay](../../scripts/work/W471/maps.cpp) instead sweeps every diagonal, storing the most recent use of either argument. On a conflict, the old window ends and the new left endpoint passes the latest offending use. Each advance emits one maximal pair if long enough. Both respect the relevant cut and allow overlap. Exact tuples agreed, including multiplicity. For the larger coverage run a third check intersected full maximal windows with each allowed diagonal, discarding shorter intervals with the same clipped start. Any subwindow maximal within a cut domain must be the intersection of at least one full maximal extension with that domain.

Checks included 3,844 ordered binary pairs of lengths 1–5 against exhaustive equality matrices, 100 width-30 renamings with both exact endpoints and forced conflicts at both flanks, 100 shortened negatives, a lag-one overlapping pair in 31 cells, three length-29 fragments yielding no joined match and a reachable synthetic width 150. W346 checked CSV indices, base-5 digits, physical JSON triangles via corpus.py and 1,036 values. Dropping the nine frame cells gave 83 symbols over lengths 98, 102, 117, 101, 136, 123, 118, 119, 113. Body clock 0 was 66 throughout.

## Results

### Census and primary decision

| ≥30 scope | Eligible start pairs | Maximal pairs | Pairs per symbol | Unique cells | Repeat only / literal only / both |
|---|---:|---:|---:|---:|---:|
| Within | 32,807 | 2 | .001947 | 127 | 2 / 2 / 2 |
| Across | 260,188 | 5 | .004869 | 181 | 5 / 5 / 5 |
| Full combined | 292,995 | 7 | .006816 | 308 | 7 / 7 / 7 |
| Across after pair cuts | 223,014 | 5 | .004869 | 181 | 5 / 5 / 5 |

Every screen keeps the identical cells in each row. Rejecting prefix-touching full hits also gives the same five pairs. **Width 150 is unreachable** in both scopes, with zero opportunities, pairs and covered cells. The longest body is 136. A rate of zero here is mechanical.

| First leg | Second leg | Width | Repeats | Prior record |
|---|---|---:|---:|---|
| W1 [32,65) | W1 [62,95) | 33 | 6 | RM-self |
| E2 [38,70) | E2 [73,105) | 32 | 6 | RM-self |
| E4 [56,89) | E5 [57,90) | 33 | 3 | P11 |
| E4 [67,101) | W4 [70,104) | 34 | 7 | P09 |
| E4 [67,97) | E5 [68,98) | 30 | 5 | P12 |
| W4 [33,66) | E5 [32,65) | 33 | 6 | P18 |
| W4 [67,100) | E5 [65,98) | 33 | 5 | P15 |

All seven have zero aligned literal equalities. W1 shares three physical cells between legs. E4/E5 and W4/E5 contribute two pairs each. Removing either leaves three. All five cross hits correspond exactly to published passages, and none remain outside A.

| Primary | Eye | N mean | Median | 95th | Max | ≥Eye / 999 | p | Holm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cross | 5 | 2.583 | 0 | 14 | 76 | 160 | .161 | .161 |
| Delete largest | 3 | .711 | 0 | 3 | 65 | 50 | .051 | .102 |

Neither clears the fixed test. In 57 draws one opening continued beyond 24. The exact-tree sensitivity below eliminates this variation. The primary miss concerns **unscreened maximal-pair density**.

[F2240-29](../gather/GATHER_2240.md) reports 537,928 / 1,931,508 = .278502 at 30 and 6,620 / 1,931,508 = .003427 at 150. At 30 the code ratio is 40.86 times the full Eye ratio. The superficially similar 246 / 1027 = .2395 uses trimmed aligned ties. One maximal match can contribute many ties, and multiple matches can cover the same cells. The C program used a mixed static and parameter alphabet. Different lengths, boundary counts, alphabet sizes and available start pairs preclude interpreting its ratio as an Eye expectation.

### Follow-up 1 results

N moved a median 793 of 811 free cells, Euler 737. Across all N packets 2,278 / 2,580 cross matches had no repeated symbol, 280 had one repeat and 22 had two. Euler gave 809, 185, 17 and one with three. Literal filtering alone removed none of these. In 150 of the 160 N exceedances, zero-repeat hits alone reached five. Raw Euler total and deleted p were .070 and .021. With the repeat screen alone or both screens, each of the four statistics in both laws gave p=.001, Holm .032 across 32. The raw three-pair breadth gave p=.057 and .024, both adjusted above .05. All screened results concern already documented structure.

### Follow-up 2 results

All 4,096 planted pair sites had enclosing maximal witnesses before and after cuts, at most 24 assignment attempts per leg. Calls out of 256 for each independent arm using the fixed N reference follow.

| Injected pattern | Raw conjunction | Repeat-screened conjunction |
|---|---:|---:|
| None | 5 | 0 |
| Single pair, five repeats | 5 | 0 |
| Four pairs, five repeats each | 2 | 256 |
| Three legs sharing five repeats | 2 | 256 |
| Four pairs, no repeats | 256 | 0 |
| Four pairs, one repeat | 142 | 0 |

Finding a copy and detecting a high count are different tasks. The deletion requirement removes an isolated hit. Four all-distinct copies also match unrelated all-distinct stretches and each other, producing a mean 397.29 raw matches. The four repeat-rich pairs produced only 5.82 on average. These artificial arms are diagnostics of the statistic, with no claimed source realism.

### Follow-up 3 results

Core protection fixes 24 and 23 consecutive aligned positions of the W1 and E2 self hits. Single swaps at clocks (24,58) on W1 and (24,61) on E2 respectively remove all ≥30 hits on the corresponding diagonal while preserving cores, margins and adjacency. Against core-N the within count gave p=.027 (Holm .216), against core-Euler .174 (Holm 1). Median cells moved were 434 and 274. With flanks both observed hits are entirely fixed and all 999 draws per law have two screened self matches and zero residual screened cross matches. Median cells moved were 293 and 178. The residual cross count of zero gave p=1 in all arms. W4 did not move in core-Euler. Full-flank Euler also fixed W1, E2 and E5. These conditions can force the target by design.

### Follow-up 4 results

| Minimum | Full | Per symbol | Within | Cut cross | After deletion | Cut both screens |
|---|---:|---:|---:|---:|---:|---:|
| 24 | 99 | .09640 | 21 | 74 | 61 | 18 |
| 25 | 57 | .05550 | 16 | 39 | 34 | 18 |
| 26 | 43 | .04187 | 12 | 30 | 25 | 15 |
| 27 | 24 | .02337 | 3 | 20 | 15 | 14 |
| 28 | 19 | .01850 | 3 | 15 | 11 | 13 |
| 29 | 7 | .00682 | 2 | 5 | 3 | 5 |
| 30 | 7 | .00682 | 2 | 5 | 3 | 5 |
| 31 | 6 | .00584 | 2 | 4 | 2 | 4 |
| 32 | 6 | .00584 | 2 | 4 | 2 | 4 |
| 33 | 5 | .00487 | 1 | 4 | 2 | 4 |
| 34 | 1 | .00097 | 0 | 1 | 0 | 1 |

The full ≥25 count agrees with 1242. Best width 33 in both laws, with scan p=.047 N and .012 Euler, adjusted .094 and .048. At 30 at most two cross pairs can have mutually disjoint legs. Exact independent-set recursion on intersecting spans agreed with exhaustive packing for all lists of ≤15 hits and completed the larger lists too. Packing p=.054 and .020, adjusted .094 and .060. The marginal Euler scan result motivated the larger check below.

### Follow-up 5 results

For every pair of ends, the longest common all-distinct length is the smaller length of the two distinct suffixes, limited by cuts. A shorter interval could extend left. A candidate is maximal only when neither neighboring pair can extend it, checking whether each neighbor is absent or at the same role index. This separate enumeration reproduced all zero-repeat hits. In N, 237 packets had at least one distinct seed pair, mean 3.982 seeds across all packets and 2.280 maximal zero-repeat hits. Removing those hits left just 1 of 160 exceedances at five. The all-distinct arm averaged 937.02 seed pairs and 392.94 maximal zero-repeat matches.

The capped minima in panel order were 3,3,2,3,1,1,1,2,2. Conditional sampling needed 87,284 proposals, maximum 134 per accepted panel. No conditional draw reached five total or three deleted (maxima 2 and 1, means .095 and .002, both p=.001, adjusted .002). This changes the question by matching each panel's most diverse window up to the cap. The extra condition was chosen after diagnosing the raw null.


### Follow-up 6 results

The exact-tree shuffle accepted 9,999 of 10,443 proposals. The Euler arm used 9,999 direct draws. The table shows Holm-adjusted values across 16, retaining the less favorable tail before and after the strongest deletion and repeating width selection for scans.

| Law and boundary | Count at 30 | Coverage at 30 | Count scan | Coverage scan |
|---|---:|---:|---:|---:|
| Exact tree, pair cuts | .1980 | .1078 | .1264 | .0091 |
| Exact tree, start 24 | .1980 | .0423 | .1212 | .0045 |
| Euler, pair cuts | .1905 | .0400 | .0696 | .0084 |
| Euler, start 24 | .1212 | .0096 | .0187 | .0032 |

With pair cuts the larger width-30 count tails were .1484/.0538 under the tree and .0635/.0182 under Euler. The two geometries preserve the same observed count and cell coverage at width 30. After the worst pair deletion 120 of 181 cells remain. At width 33 the four surviving pairs still cover **all 181**, with 112 after deletion. P12's two legs are entirely covered by the union of other legs. At 33 none of the 9,999 draws in either arm or geometry reached the respective coverage counts, before or after deletion. For comparison, the width-33 count tails using pair cuts were .0147/.0016 and .0040/.0003. The pair-cut Euler count scan did not retain the smaller run's marginal result under this larger test family. The coverage scans identify the reach of the known passages under the chosen shuffles. Those scans were proposed after seeing the primary data.

### Follow-up 7 results

For a fixed set of 30 selected labels remove one occurrence of each. In the remainder collapse equal-label bonds by inclusion-exclusion. For a residual multiplicity c split into b blocks, use signed coefficient (−1)^(c−b) times binomial(c−1,b−1), dividing by b! when interleaving blocks. Insert the marked 30 distinct symbols as a unit into a gap. Forbid a first or last role equal to its outside neighbor and add back the intersection only for two distinct roles. Handle gap zero against the fixed seam, and all later gaps with initial block unequal to the seam. The dynamic program sums the number of selected external blocks and ordered pairs of such blocks with different labels. Dividing by unmarked legal permutations gives expected seeds per panel. Sum products over independent panels. [Exact calculation](../../scripts/work/W471/exact.py) passed 1,844 small marked cases with denominators independently enumerated.

For windows starting at or after 24, expected distinct seed pairs per packet were **2.10786**. The first 999 N draws averaged 2.714 (estimated standard error .308, maximum 116), the first 10,000 unfiltered tree proposals 2.1041 (standard error .0854, maximum 204). Only 169/999 and 1,567/10,000 respectively had any. The dispersion check ran in 37.90 seconds after fixing an import before it took any draws. This expectation counts fixed-width seeds before extending to maximality. It differs from the earlier pair-cut quantity because fixed prefix material is entirely excluded.

### Follow-up 8 results

| Arm, 256 each | Count calls | Coverage calls | Gained / lost |
|---|---:|---:|---:|
| Control | 5 | 5 | 2 / 2 |
| Single | 5 | 16 | 11 / 0 |
| Spread | 2 | 256 | 254 / 0 |
| Triple | 2 | 78 | 76 / 0 |
| Distinct | 256 | 256 | 0 / 0 |
| Weak | 142 | 256 | 114 / 0 |

At equal empirical control call counts, union coverage detects distributed sites much better. It also detects every all-distinct and one-repeat packet. The sensitivity gain by itself cannot establish repeated source material.

## Limits

The fixed count test completed with verified detection controls but had little statistical power for several repeat-rich alternatives. NOTHING refers only to the stated excess-count prediction. It excludes no copy process or cipher. Follow-up corrections are local to their declared menus, and the same known Eye material informed their design. Fresh shuffles cannot make these new observations of the Eyes. No decoding, key search, readability selection or gate occurred.

The work stopped before an hour because both requested widths, every count and coverage screen, independent replay, the original width band, stronger opening and atlas controls, planting sensitivity and exact seed calibration are resolved. All seven hits have prior coordinates. Further threshold or shuffle searches on them would reuse the same evidence, and explaining their source would require a separate model.

## Next

No further W471 density run recommended.

WORK_SUMMARY id=W471 verdict=NOTHING readable=no gate=none eye_data=yes minutes=25
