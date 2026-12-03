# W189 — Measure how many glyph replacements can change the best chart (Codex worker, GPT-6.2 Sol, 2026-12-03T22:37:41Z–2026-12-03T23:04:36Z UTC)

## Result

The canonical chart alone scores 83 in the pooled, down-tip and up-tip inventories. All three inventories contain the same 83 types.
The closest rival loses two types with the center assignment free and three with it pinned. Four one-type substitutions can tie the unpinned rival, and none can tie a pinned rival.
For individual pupil edits on the pooled corpus, a tie first becomes possible at two edits with the center assignment free or three with it pinned. Preserving 83 distinct pooled types raises those minima to 10 and 11.
These are exact robustness bounds for the known alphabet under the declared chart and edit models. They give no new independent cipher evidence or plaintext.

## Test as fixed before running

Frozen at 2026-12-03T22:39:08Z, before opening either derived Eye input.

- Use only `data/derived/trigrams.csv` and `data/derived/messages.json` as Eye inputs. Include all messages in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5 and every trigram. Use the fixed canonical triangle geometry and canonical digit convention center/up/right/down/left = 0/1/2/3/4. The geometry replay will reuse W011's physical grouping and the row-pair helper from `scripts/corpus.py`, without running the corpus generator. Use tip names down-tip for repository `up` and up-tip for `down`. Require exact agreement on indexed trigrams, coordinates, type and value before grading. [Data conventions](../../data/README.md) · [W011](WORK_W011.md)
- The 720 charts apply a single shared direction permutation `p` and one shared slot order `s` to the canonical physical triples, as `(p[x[s[0]]], p[x[s[1]]], p[x[s[2]]])`. The 144 anchored charts have `p[0] = 0`. The canonical chart is identity. Score the number of distinct input triples that a chart sends into the target ranks `C = {0,…,82}`. Equal acceptance sets (physical triples mapping into `C`) are score aliases under every possible edit. Also report equal observed output sets separately, since those could separate after edits. Compute pooled, down-tip and up-tip scores and intersections of their chart and edit witnesses. Separately report the nearest chart loss, the minimum size-preserving input-type replacement to tie or beat, the first exact tie, and the minimum to strictly beat. An edit deletes one distinct type and inserts one previously absent type. A set of edits deletes and inserts equal numbers of distinct types from the original support and complement. Report all one-edit witnesses, every anchored counterexample, and an explicit lexicographically first minimum witness for each rival whose tie or win radius is two or three. Record all per-chart minima and one reconstructed witness per reachable criterion.
- To compute the minima, use each type's contribution `1{rival accepts} − 1{canonical accepts}`. Use exact counts of pairs of removed and inserted type subsets by total contribution. An independent base-5 slice bitset computes each acceptance set from the target's three full leading slices, one partial slice and one empty slice. Check set and bitset scores in the unedited data, all one-type changes and explicit minimum witnesses. For correction counts, independently pair the sorted least-contributing observed types with greatest-contributing absent types and verify minima from the extreme feasible score at each size for tie-or-win and strict win. Verify exact ties and combinatorial counts on an exhaustively enumerable toy inventory. For complete supports, also verify the exact tie radius from the difference sets and, for odd loss, a neutral endpoint. Report identities that coincide across shapes as intersections, without treating shapes as independent statistical replicates.
- Before reading the Eye inputs, require full-support controls under identity and under known chart `p=(0,2,3,4,1), s=(2,0,1)` with complete planted support. Include explicit one-type controls `303→313` (unanchored rival swapping 0/1 ties identity at 82) and `310→320` (anchored rival swapping 1/2 scores 81 against identity's 82). Both controls must preserve 83 distinct types. Use the second independent scoring route for all controls.
- Sample 199 uniform unordered 83-type inventories without replacement within strata of 0, 1, 2 or 3 center pupils, matching pooled Eye stratum counts, with `random.Random(1892157)`. For each draw, score the full 720 and the nested 144 and retain the maximum, maximizer count and margin over the next inequivalent chart. Use the inclusive `(1 + # null >= Eye)/200` rank for each menu's best score and margin. These conditional ranks describe support geometry. Since complete canonical range was already known and motivated the menu, a small rank against random inventories alone will not count as a new independent Eye lead.
- The anchored prediction holds if every inequivalent anchored chart loses at least three types and none ties or beats identity in the all-one-type changes. A replayed violation refutes that specific bound. Record unanchored results separately, including whether a one-type tie is possible. Any failed input or control check suspends grading until independently resolved. This is a finite structural test and cannot recover plaintext or identify a cipher. A deterministic robustness bound on the already known full support, with no new independent Eye evidence, receives NOTHING for a cipher lead.
- Prior work confirmed complete support and W011 recounted the orientation alphabets. Toboter's archived test counted types over common relabelings and independent orientation orders. I2157-3 gave theoretical slice reasoning and predicted losses two and three but had no executed distance census. Targeted ledger and research-map searches found no exact replacement-distance enumeration. This test grades rank support and the minimum adversarial edits, with a restricted shared-chart menu. [I2157-3 and F2157-36](../check/CHECK_2157.md) · [Prior slice argument](../gather/GATHER_2157.md#ideas) · [Ideas ledger](../IDEAS.md) · [Research map](../../data/research-map.json)


### Follow-up 1 — Individual transcription changes

Frozen at 2026-12-03T22:43:05Z before computing occurrence-level bounds. Keep the same 720/144 common charts and distinct-type scoring. For each chart, minimize the number of individual triangle occurrences changed for a tie or better and for a strict win. Compute pooled, each orientation separately, and a joint case that requires both resulting orientations to have the same 83-type support. Within pooled and each shape also allow cardinality to vary, to quantify new, previously unseen types that do not extinguish the original. For fixed support size, classify deleted types as canonical-exclusive or shared and added types as rival-exclusive or excluded by both. Lower-bound changes by all occurrences of removed types and the number of added types. Reconstruct the lower bound in each case by assigning new destinations. Independently validate the cost calculation by a subset cost dynamic program on the real counts and literal exhaustive destination assignments on small controls with both uniform and unequal multiplicities.

Then use Hamming distance in the three pupil positions as physical change cost. For each menu, scope and outcome, start from the exact triangle-occurrence optimum. Try to attain this bound with single-pupil changes and report exact minima only when a physical replay meets the bound. Otherwise give a lower/upper interval and retain UNKNOWN between bounds. Use fixed search caps of 10,000 support pairs per minimum and a one-million-state budget for pupil assignment, report capped arms, and use only already selected menus. Reconstruct the witnessing changes in memory on the original rows and re-extract full indexed trigrams, comparing changed coordinates, support and both chart scores. The decision is whether one individual pupil change can tie or beat identity, and whether requiring a complete 83-type support in each scored inventory raises the physical radius. These are deterministic adversarial certificates and make no empirical error-rate claim.


### Follow-up 2 — Finite small-error controls

Frozen at 2026-12-03T22:46:53Z before computing error probabilities. With the verified pooled 83-type support, enumerate the exact counts of altered inventories where identity shares the best score or is beaten, at radii one, two and three in each of two edit distributions. The first is uniform over distinct deletion and insertion subsets of size `k`, counting each changed inventory once. The second conditions on a bijection from deleted to inserted types whose paired types differ in exactly one pupil position, still counting each inventory once. Use score-change signatures for the first distribution and independent literal subset enumeration to tally signatures. For the second, enumerate Hamming-one matchings in each direction and check exact denominator and event counts agree. Prune only charts with base loss above `2k`. Use a planted full-support relabel and tiny exhaustive subset/matching controls. These rates are exact menu-wide frequencies under hypothetical edit distributions, not estimates of transcription reliability.

As a separate occurrence-error control, select `k` distinct individual pupil sites uniformly over all 3,108 pooled sites, then choose one of the four other pupils uniformly per site. For `k=1,2,3` count best-score ties and strict losses exactly. Prune charts only by certified arbitrary-triangle occurrence bounds, and track new favorable types and any favorable extinctions or reappearances possible within that budget. If candidates cannot lose a favorable original type within the radius, audit the occurrence counts by polynomial coefficients and inclusion–exclusion over their new type sets. Otherwise audit the relevant rare extinctions by exact assignment enumeration. A reported rate requires matching independent counts and denominator. Zero counts only rule out the stated finite error event. A small nonzero count means there are rare adversarial patterns under that distribution, with no cipher implication.


### Follow-up 3 — Close the physical edit intervals

Frozen at 2026-12-03T22:49:29Z before searching the gaps in Follow-up 1. Use each saved occurrence lower bound and physical upper witness as the initial interval. For each unresolved menu, scope and outcome, test budgets in ascending order. Drop charts whose exact arbitrary-occurrence lower bound already exceeds the budget. For fixed cardinality, enumerate every removed and inserted type set meeting the score and occurrence bounds. In the equal-orientations arm the sets are shared and the two physical assignment costs add. For variable cardinality, enumerate every set of canonical-exclusive types extinguished and every minimal required subset of new rival-exclusive types. Allow other neutral or helpful changes without requiring coverage of neutral retained types. Physical feasibility is an assignment over individual pupils with Hamming costs. One original occurrence of each required surviving type may be reserved by redirecting an incoming and outgoing edit and using the triangle inequality. Verify finite assignment costs by a second, rectangular bipartite matching implementation and small exhaustive destination controls, and replay every newly selected minimum through the original rows. Skip an interval when the original bound already closes it. Limit each unresolved arm to 200,000 support pairs and five million assignment transitions, retaining UNKNOWN between any remaining bounds. Close an interval only after exhausting smaller budgets and replaying its witness.


### Follow-up 4 — Keep visible center pupils fixed during edits

Frozen at 2026-12-03T22:51:55Z. The chart constraint `p[0] = 0` and the error constraint that center pupils remain centers are separate assumptions. Recompute type radii over all 720/144 charts under two paired-edit restrictions: preserve the number of centers in each replaced type, then preserve their exact slots. Compute the best increment across strata and independently use a count-by-gain bitset to recover the first tie and strict win. Replay all eligible one-type edits, and reconstruct minimum witnesses for each menu. Decide whether the unanchored one-type tie survives each restriction.

For literal occurrence errors, permit changes only between noncentral directions at each pupil site. Recompute pooled variable- and fixed-size radii and the joint equal-83 orientation radius for each menu. An 83-type constraint here is global to the inventory being scored; its individual zero-pattern strata may gain or lose distinct types. Use the existing exact support-profile enumeration with its unrestricted lower bounds, then solve the physical assignment independently within each zero pattern. Replay exact witnesses and assert all changed pupils stay noncentral. Use per-arm caps of 200,000 support pairs, five million assignment transitions and 24 pupil changes. Any unclosed radius stays UNKNOWN above its certified lower bound. Grade these as conditional robustness results, with no claim about how the sprites were transcribed.


### Follow-up 5 — Replay all radius-two and radius-three witnesses and check panel localization

Frozen at 2026-12-03T22:54:15Z. Explicitly rebuild every complete inventory counted by the primary minima at radii two or three. Enumerate concrete removed and inserted subsets and select them by literal score difference; re-encode every reconstructed witness under identity and the rival and record compact counts and deterministic witness digests. Require exact agreement with the primary counts for tie-or-win, exact tie and strict win.

As a clustered-error sensitivity check, tabulate chart margins for all 511 nonempty retained panel subsets, pooled and by orientation. Also compute exact arbitrary-triangle edit minima for pooled variable- and fixed-size supports when only a specified subset of panels can be edited. The remaining panels keep every type witnessed there. Test every nonempty editable subset, use the same common chart menu, and report the minimum number of editable panels that permits a tie or strict win, with its best move count. In variable-size inventories optional edits may extinguish neutral or rival-disfavored types, which cannot make its score difference worse. In fixed-size inventories only fully editable types may be removed, and every new type must be introduced by one of the removed occurrences. Independently validate the subset support margins from panel incidence masks and validate the edit minima on small destination enumeration controls and a second subset cost dynamic program on the selected panel sets. Replay minimum panel witnesses with edits physically confined to the stated panels. This quantifies robustness to clustered errors under the same chart criterion.


### Follow-up 6 — Condition the support null on digit-position marginals

Frozen at 2026-12-03T22:56:48Z before counting these null inventories. The original 199-draw null conditions only on center multiplicity. For a stronger conditional comparison use every equally weighted 83-type inventory consistent with the observed leading-digit marginals, and nest masks that additionally preserve counts by center multiplicity, the middle-digit marginals, and all three position marginals. Enumerate the free leading-slice cells once, score the two complete chart menus and report exact inclusive fractions for maximum fit and margin. Prune charts only if they cannot reach a guaranteed lower bound on both leading scores. Check score histograms by a second expression in grouped position masks, and count perfect scores independently by testing each chart's acceptance inventory against the marginal constraints. Report whether the full digit-position margins force a unique support, with an independent construction. These are descriptive conditional controls motivated by the already known alphabet and are not fresh Eye significance tests.


### Follow-up 7 — Count occurrences instead of distinct types as a sensitivity check

Frozen at 2026-12-03T22:58:30Z. Keep the primary distinct-type rule and compare it with a separate occurrence-weighted rule that counts each trigram fitting 0–82. With the same two chart menus, measure weighted margins and the minimum number of individual triangle changes and pupil changes that can tie or beat identity or strictly win. Use pooled and each tip inventory. For pupils test both unrestricted changes and changes preserving center positions, without constraining the resulting number of distinct types. With weighted scoring, editing one occurrence changes the difference by at most two. Enumerate legal Hamming-cost and score-gain options at each unchanged trigram. Use a minimum-cost dynamic program by gain and an independent maximum-gain dynamic program by cost. Replay the selected witnesses against the weighted tally on the physical rows and use complete small destination controls. Use the proven per-chart occurrence bound to prune, and leave the physical result UNKNOWN beyond 120 pupils if no witness fits. The point is to test how much near ties depend on counting previously unseen types once regardless of frequency.

## What was run

Each command is `python3 -B <script>` from the repository root. The runs used Python 3.9.6 and at most two CPU-heavy processes at once. The Eye input allowlist consisted of the two derived files. All 1,036 trigrams and their 3,108 pupil coordinates replayed through the original rows and matched the CSV. Runtime below is first successful wall time, rounded to the nearest second.

| Script | Scope and checks | Seconds |
| --- | --- | ---: |
| [chart_support.py](../../scripts/work/W189/chart_support.py) | 720 shared charts, 144 pinned, 4 planted or altered inventories, 1,000 tiny exhaustive cases, 199 matched null draws | 9 |
| [occurrence_radius.py](../../scripts/work/W189/occurrence_radius.py) | 719 rivals, 8,628 independently bounded chart/score/framing combinations, 144 radius controls and 1,053 exact assignment controls | 19 |
| [error_controls.py](../../scripts/work/W189/error_controls.py) | Two type-replacement laws and one literal-pupil law at radii 1–3, 120 tiny pairing checks, 15,625 relabelled Hamming cells | 93 |
| [pupil_exact.py](../../scripts/work/W189/pupil_exact.py) | 28 physical intervals, 267 support-pair probes to close the open bounds, 139 exhaustive assignment checks | 1 |
| [center_visible.py](../../scripts/work/W189/center_visible.py) | Two restricted type menus and 12 physical radii with center pupils protected | 4 |
| [panel_sensitivity.py](../../scripts/work/W189/panel_sensitivity.py) | 89,379 explicit radius-two or radius-three witness replays by criterion across 11 charts, two 511-panel-subset censuses, 252 small panel controls | 28 |
| [marginal_null.py](../../scripts/work/W189/marginal_null.py) | 1,081,575 leading-marginal inventories scored through two exhaustive routes | 73 |
| [weighted_sensitivity.py](../../scripts/work/W189/weighted_sensitivity.py) | Three occurrence inventories, both menus and three edit rules, plus 54 tiny controls | 5 |

A clean rerun reproduced all nine receipts byte for byte. The results total 1,976,414 bytes and the largest file is 815,487 bytes. The main receipt and compact per-chart distances include the inputs' SHA-256 digests, score histograms and replayable minimum witnesses. [Main summary](../../results/work/W189/summary.json) · [Per-chart distances](../../results/work/W189/chart_distances_0.json)

## Results

### Shared charts and type substitutions

| Chart menu | Charts and distinct acceptance sets | Best score | Closest rival score | Min type substitutions to tie | Min to strictly win |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 720 | 83 | 81 | 1 | 2 |
| Center pinned | 144 | 83 | 80 | 2 | 2 |

The down-tip stream has 520 occurrences and the up-tip stream has 516. Both independently reconstructed inventories equal `000–312` in base 5. Their intersection contains all 83 types, so the two shapes give identical chart and edit witnesses. There were no exact acceptance aliases or observed-output aliases, and no counterexample to the pinned three-type bound.

For the unpinned menu, the unique closest rival swaps center and up (`10234/012`). Its one-change ties are all four combinations of deleting `303` or `304` and inserting `313` or `314`, each at 82–82. With the center pinned, the unique nearest rival swaps up and right (`02134/012`). Moving `310→320` and `311→321` makes it win 82–81. The three pinned charts that can first tie at radius two are `01234/021`, `02134/012` and `02134/021`, given as pupil mapping and slot order. All 3,486 one-type inventories were regenerated and checked against the whole menu. The explicit minimum-witness audit counted inventory and criterion pairs, since a given inventory can count for both exact tie and tie-or-better. [Full witness counts and digests](../../results/work/W189/panel_sensitivity.json)

For a complete inventory and a rival with loss `d`, a replacement can improve the rival's relative score by at most two. The exact tie radius is `ceil(d/2)` and the strict win radius is `floor(d/2)+1`. The symmetric difference has `d` types on each side, supplying the two-point replacements. A one-point replacement using a shared retained type supplies the final point when `d` is odd. The set calculation, independent slice bitsets and explicit reconstructions all agreed.

### Individual pupil edits

Each pair is the exact minimum to tie or win, then the minimum to strictly win. Variable support allows previously unseen types to enter without extinguishing existing types. Fixed support requires 83 distinct types after editing. The last row requires the two orientations to finish with the same 83 types.

| Scored inventory | All charts | Center pinned |
| --- | ---: | ---: |
| Pooled, variable | 2 / 9 | 3 / 9 |
| Pooled, fixed | 10 / 16 | 11 / 17 |
| Down-tip, variable | 2 / 5 | 3 / 6 |
| Down-tip, fixed | 4 / 6 | 6 / 9 |
| Up-tip, variable | 2 / 5 | 3 / 5 |
| Up-tip, fixed | 4 / 6 | 4 / 6 |
| Both tips, same fixed support | 10 / 17 | 12 / 19 |

For pooled fixed support, changing an arbitrary entire trigram instead costs 8 / 15 occurrences with all charts and 10 / 15 with the center pinned. These lower counts arise because several pupils in the same trigram can change in one occurrence replacement. The 28 pupil minima all closed under the exhaustive support and assignment checks. All selected witnesses were replayed on the indexed rows. [Triangle-occurrence bounds and witnesses](../../results/work/W189/occurrence_radius.json) · [Exact pupil radii](../../results/work/W189/pupil_exact.json)

Requiring every replaced type to keep its number of centers rules out all four one-type ties. Requiring the centers to stay in their exact slots gives the same minimum, two distinct replacements for a tie or a win in either menu. For pupil edits that leave every center position intact, pooled variable radii stay **2 / 9** and **3 / 9**. The unrestricted-menu strict radius rises from 16 to 17 for pooled fixed support and from 17 to 19 when both orientations must have the same 83-type support. The pinned radii in those two rows stay **11 / 17** and **12 / 19**. [Center-protected witnesses](../../results/work/W189/center_visible.json)

### Matched nulls and small-error controls

The matched inventory strata contained 34, 37, 11 and 1 types with zero, one, two and three center pupils. On 199 draws the best score ranged from 61 to 68 in both menus. The inclusive best-score ranks were both 1/200. The margin ranks were 6/200 unpinned and 1/200 pinned. This is a match to the prior complete alphabet that defined the chart test.

The exact conditional null narrows the comparison substantially. Conditioning on the leading inventory counts `(25,25,25,8,0)` forces 75 types and leaves eight to choose from a 25-cell slice. Conditioning additionally on the middle counts fixes one full row and three cells in a second row. The trailing counts then force those three cells uniquely. Both exact enumerations and the independent construction agree.

| Null inventory conditions | Inventories | Perfect score, all / pinned | Margin at least as large, all / pinned |
| --- | ---: | ---: | ---: |
| Leading digit | 1,081,575 | 12 / 4 | 20,460 / 2,452 |
| Leading digit and center multiplicity | 6,720 | 4 / 4 | 276 / 4 |
| Leading and middle digits | 10 | 1 / 1 | 1 / 1 |
| Leading and middle digits and center multiplicity | 6 | 1 / 1 | 1 / 1 |
| All digit positions | 1 | 1 / 1 | 1 / 1 |

Under uniform one-type replacement, 4 of 3,486 inventories tie with the center assignment free. Restricting the paired endpoints to differ in one pupil leaves 2 ties among 166 eligible inventories. The pinned count is zero in both tests. At the physical-occurrence scale, 6,817 of 77,252,448 two-pupil edits tie in the unrestricted menu and zero tie in the pinned menu. At three pupils, 84,305,286 and 217,512 of 319,928,137,984 tie, respectively. Neither menu has a strict loss of the canonical chart in these physical controls. The exact two- and three-type denominators and tie and win counts are in the receipt. [Marginal-null census](../../results/work/W189/marginal_null.json) · [Small-error controls](../../results/work/W189/error_controls.json)

### Clustered edits and occurrence-weighted sensitivity

The canonical chart is unique for every nonempty pooled panel subset. Every subset of at least three panels retains the two-type margin over all charts. Every subset of at least five retains the three-type pinned margin. For each orientation separately, some small panel subsets tie. All leave-one-panel-out inventories retain the full respective margins.

One editable panel is enough for a pooled tie if the support size may change. A strict win requires at least three editable panels and 17 arbitrary occurrence changes on the best such panel triple. When the edited pool must retain 83 types, a tie requires at least five editable panels and a strict win requires at least six. The best six-panel witness needs 32 arbitrary occurrence changes in either menu. These are counts of preselected editable panels and changed trigram occurrences. [Panel subset census and witnesses](../../results/work/W189/panel_sensitivity.json)

Counting every occurrence instead of each distinct type keeps the same nearest rival in the pooled corpus and raises the unedited margins to 25 and 36 occurrences. The unrestricted pupil minima become **13 / 13** and **18 / 19**. Protecting all center positions raises the unpinned pair to **18 / 19**, equal to the pinned pair. This sensitivity check explains why isolated new types can affect the distinct-type score long before they substantially affect the occurrence-weighted score. [Occurrence-weighted check](../../results/work/W189/weighted_sensitivity.json)

The inspected outputs were chart supports, scores and physical edit witnesses. No plaintext candidates were generated.

## Limits

The chart menu keeps the canonical triangle geometry and a single common pupil permutation and slot order. The results constrain which charts score highest against ranks 0–82 under the stated corrections. The intended encoding and the provenance of any transcription errors remain unknown. The finite random-error laws are hypothetical, and complete canonical support was known before W189. The two orientations reproduce the same inventory and do not supply independent evidence. No fitted key, recovery-gate run or readable passage is in scope.

## Next

The declared common-chart menu, correction radii, and strongest marginal and physical controls were exhausted, so the screen closed before 60 minutes. A different triangle geometry or separate charts by orientation would be a different test.

WORK_SUMMARY id=W189 verdict=NOTHING readable=no gate=none eye_data=yes minutes=27
