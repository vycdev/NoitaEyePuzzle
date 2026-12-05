# W332 — Decide affine completion of the two surviving passage menus (Codex worker, GPT-6.2 Sol, 2026-12-05T00:32:22Z–2026-12-05T01:11:22Z UTC)

## Result

Neither archived passage menu extends to affine permutations in one common coordinate chart over F83.
Independent replays checked all 551,368 loop-allowed slope tuples per menu.
Within those tuples A–E collapses all 75 used labels to one coordinate, and W1→E2 can distinguish at most 55 of its 61 used labels.
The exclusion applies to the registered passage arrows under the passage-match assumptions. The task produced no plaintext.

## Test as fixed before running

Protocol recorded at 2026-12-05T00:33:53Z, before running a completion or control. Use the complete forward partial injections in `results/passage_map_group_structure_20261029/MAPS.json`. Preserve W254's ascending A–E IDs (2, 8, 11, 14, 17) and W1→E2 IDs (1, 2, 3, 4), directions and every arrow. Use `results/affine_certificates_and_bombe_20261029/A_AFFINE.json` to check the archived menu statuses and independently replay its all-18 witness. Use W254's report and its multiplier and transport code to distinguish the prior necessary checks from this exact decision. The targeted overlap search found I2239-6, the October 29 bounded word census and capped affine pilot, and W254's unbounded word and stronger necessary checks. Those leave common affine completion of these exact menus open. No raw glyphs, message bodies, cribs, language model or decryption enter this task. The maps are conditional source evidence.

For each used label x put a coordinate X(x) in F83. Normalize the lowest two used labels to 0 and 1. Require one nonzero slope a and one intercept b per generator so that every arrow x→y satisfies X(y)=aX(x)+b, with distinct X values. Any unused labels can fill the unused field values. Reuse W254's pair loops including reversal, and impose the reversal exponent 41 relative to a primitive element of F83. Reduce the exponents mod 2 and mod 41 and enumerate the full Cartesian product of the two affine solution spaces by CRT in deterministic lexicographic slope order. Keep explicit checked closed paths for the independent pruning relations. For the tiny fields enumerate the nonzero slope tuples directly.

At fixed slopes eliminate every intercept by subtracting the first arrow from the other arrows of that generator. Add the two anchors and row-reduce over the field. Reject an inconsistent system or a pair with identically equal coordinate forms. For the remaining forms require every pairwise difference to be nonzero, including when several differences together rule out every value of one parameter. Use finite branching over free coordinate values, with unary restrictions and a deterministic variable choice. Every unvisited value at a completed split must be justified by a checked distinctness violation. Record any remaining exact branch proof and keep capped work UNKNOWN. A verified full witness suffices for feasibility. Exclusion requires every slope combination covered by verified loops or a verified fixed-slope contradiction. Cap each live menu at 1,650 aggregate CPU seconds across computation and checking.

Independent checks start from the original arrows. Replay pruning paths without W254's graph state and independently enumerate the covered slope space. For fixed slopes, independently transport along a spanning forest of the original single-arrow graph with explicit generator intercepts and component root values, then impose all residual arrows and the two anchors. Verify claimed inconsistency or the specified forced collision using those equations. For a finite all-different proof check every split over the field and verify each pruned partial assignment forces a collision. For a witness check the full naming is a bijection, check every registered arrow and its inverse, reconstruct each full permutation by direct field evaluation, and check its inverse at every point.

Qualification precedes the live solve. Exhaust every ordered pair of partial injections of support at most two on F5, every pair on F7 with source sets {0,1} and {1,2}, and every F7 injection with source set {0,1,2,3}. Compare with literal enumeration of all gauge-normalized full bijections, deriving or trying the legal rows directly. Test 16 genuine F83 affine plants with the two live support profiles, eight each, and eight matched-size contradictory controls with no two-fixed/one-moved word, four each, constructed from a separate fixed label plus an isolated forbidden cycle and affine background. Also check standalone fixed-label plus 3-cycle, legal fixed-label plus 2-cycle and legal fixed-label plus 41-cycle. Use seed 20261205332. Verify each positive's construction and independently verify each reported decision. No tolerance for a wrong finite call. This is a deterministic two-menu test, with known positives and adversarial negatives and no p-value.

Implementation settings recorded at 2026-12-05T00:41:22Z. Use 180 native CPU seconds per exhaustive tiny batch, 30 native CPU seconds per F83 control and 900 native CPU seconds for each live solve, with the remaining live CPU allowance reserved for input preparation, independent checking and closeout. The constructive controls include translations, reflections with a supplied transposition in their supports, and primitive and nonprimitive higher-order slopes. Matched contradictory controls alternate 3- and 5-cycles. Keep the separately checked raw tuple dispositions in lexicographic numerical slope order. If a checked witness ends a menu early, the preceding branch counts describe its search prefix.

### Follow-up 1 — Check finite distinctness with all 83 labels in play

Rule recorded at 2026-12-05T00:44:36Z, after the initial controls and before this test. The tiny exhaustive batches exercise the finite branch proof. Check the same proof at full field size on three-path cases where each free path may be individually placeable but their positions can conflict globally. Use consecutive path label sets with sizes (42,41), (27,27,29), (39,23,21) and (47,18,18). Supply translation slopes of one. The first path has step one and anchors 0 and 1. Each other path has a step from {1,2,3,4,5,6,7,8,11,13,17,19}, fixed by one arrow on the first path. Enumerate the Cartesian step menu. Use literal circular shifts of each arithmetic progression and check disjoint occupancy to count all placements independently. Require agreement with the fixed-slope solver on every case, an original-arrow replay of every witness, and a checked branch proof for every exclusion. Record separately cases where no single label pair is already forced equal, each path can be placed individually, and no joint placement exists. Use 180 native CPU seconds for the batch. The control checks the finite distinctness step with supplied slopes.

### Follow-up 2 — Decide remaining slope tuples by packing coordinate sets

Rule recorded at 2026-12-05T00:49:35Z, before running this engine. If a live menu remains undecided, use only its remaining share of the 1,650 aggregate CPU seconds. Keep the same slopes, arrow constraints and anchors. Reduce the forest chart in the exact linear quotient. Partition its free variables by co-occurrence in a coordinate form. For each variable group enumerate the possible distinct placements as field occupancy sets, avoiding all constant coordinates. Solve the remaining disjoint-set problem across groups, using full field coverage when all 83 labels are used. Search in baseline slope order from the first unfinished slope, retaining completed branches for later replay. Per first-pass slope allow up to two CPU seconds and 100,000 assignments per group, with capped branches remaining open. Recheck a proposed naming by a complete independent permutation replay. For a packing exclusion, first prove each coordinate expression from the raw arrow equations using explicit intercepts, then independently enumerate placements and check disjointness. A menu exclusion still requires every legal tuple covered. Qualify against all Follow-up 1 cases and their independent placement counts before applying the engine to an unresolved menu. The main test's decisions and cap remain separately recorded.

### Follow-up 3 — Explain any linear exclusion in terms of actual label pairs

Rule recorded at 2026-12-05T00:54:58Z, after the W1→E2 native linear census and before auditing its collision pairs. Proceed only on a menu with a complete verified I/C ledger and use its remaining allowance. If the two gauged labels cannot be set to 0 and 1, their difference must vanish in every solution of the original homogeneous arrow equations. If the anchored system is consistent and records a forced equality, that equality also holds in the homogeneous system. Any homogeneous solution with nonzero anchor difference can be gauged, and any homogeneous solution with zero anchor difference can be added to one with normalized anchors. Group the ledger by its claimed collision pair and derive one representative homogeneous modular row identity per pair directly from the raw arrows and explicit intercepts. Replay each coefficient term against the original maps.

Also ask if a single pair could account for every slope. Start with all pairs of used labels. From the verified ledger visit the 256 highest-dimension consistent entries, the earliest representative of each collision pair, and 256 evenly spaced entries, with deterministic tie order and no repeats. At each visited slope check the exact homogeneous quotient. For every newly distinguishable pair, record an explicit homogeneous chart that distinguishes it and satisfies all arrows. Replay each such chart on the original arrows. Empty intersection certifies that a disjunction over pairs is needed for linear forced-pair proofs. A nonempty remainder from the sample stays open as a universal-pair question.

### Follow-up 4 — Reduce the forced-pair disjunction

Rule recorded at 2026-12-05T01:00:00Z, after the W1→E2 audit and before running this coverage test. For a fully verified I/C ledger fix the gauged pair as the first disjunct, covering the inconsistent entries. For every still-uncovered tuple compute all homogeneous forced pairs. Choose the pair covering the most uncovered tuples, with lexicographic ties, and repeat until covered. Record the selected pairs and check each newly assigned collision with the separately compiled raw-arrow replay. A cap produces no reduced proof. Use up to 240 aggregate CPU seconds per menu, including checking, or its remaining W332 allowance if less. If exactly two pairs suffice and Follow-up 3 excludes a single universal pair, two is exact. Any larger greedy cover is an upper bound.

### Follow-up 5 — Bound the size of the W1→E2 disjunction

Rule recorded at 2026-12-05T01:02:27Z, after the checked greedy cover. For the consistent W1→E2 tuples, visit the distinct sets of forced pairs in increasing cardinality and slope-index order. Keep a tuple exactly when its set is disjoint from all previously kept sets. Each retained tuple requires a separate member of any forced-pair disjunction. Independently build a basis of homogeneous charts directly from every selected tuple's raw arrow equations, and replay every basis chart against the arrows. Calculate which pairs were never separated in that basis. Require these independently checked sets to be disjoint before counting the lower bound. For the upper bound try deleting redundant pairs in forward and reverse order from the checked greedy cover and replay every newly assigned tuple. Continue to count the fixed (0,1) disjunct in the upper bound. Use at most 180 additional aggregate CPU seconds within W1→E2's original allowance. Report a gap as open.

### Follow-up 6 — Check whether all coordinates collapse in A–E

Rule recorded at 2026-12-05T01:03:57Z, after the A–E audit found constant coordinates in its sampled relaxed charts. Use all already certified loop-allowed tuples for both unchanged menus. In the intercept-eliminated system fix only the lowest used label to zero, and record its dimension at each tuple. A zero dimension forces every used coordinate equal in the unnormalized system, since a global shift always sets this one label to zero. Independently check the same dimension by the original-arrow forest with no anchors, subtracting its translation dimension. Require exact agreement at every tuple before reporting complete histograms. When a nonconstant chart exists, select the first tuple allowing it and replay one explicit nonconstant homogeneous chart against every registered arrow. First compare both routes with literal normalized coordinate enumeration on 128 seeded F5/F7 cases. Spend at most 180 additional aggregate CPU seconds per live menu and stay within the original cumulative allowances.

### Follow-up 7 — Count the most coordinates a relaxed W1→E2 chart can distinguish

Rule recorded at 2026-12-05T01:09:05Z, after both independent rank censuses. A–E has only constant charts. The W1→E2 charts, after subtracting the first coordinate, have dimension at most one. A nonzero scalar multiple preserves the coordinate partition of a one-dimensional chart. Compute the maximum distinct coordinates for every dimension-one tuple from the coefficient column of the direct system. Independently count the equivalence classes of coordinate forms in the original-arrow forest. Select the lexicographically first tuple attaining the maximum and replay its nonconstant chart against every arrow. Before the live census, check both methods against literal chart enumeration on 24 connected paths or closed cycles per field on F5 and F7, with varying lengths, label orders and slopes. Use at most 120 additional CPU seconds within W1→E2's original budget.

## What was run

Both first executions reached the ledger write, where the uncompressed per-slope JSON exceeded the one-file limit. They saved no decisions. The retries use the same solver, slope order and obligations with compressed JSON ledgers. The initial executions are charged conservative upper bounds of 490 CPU seconds for W1→E2 and 950 for A–E, based on their enclosing UTC wall intervals. At 2026-12-05T00:58:40Z, the remaining A–E allowance was apportioned to up to 240 native CPU seconds for the retry and the balance for checking or the packing follow-up. The separately compiled original-arrow forest for that retry changes the spanning-tree and pivot order and checks the same fixed-slope contradictions. It uses the Python proof replay for any finite split.

Run from the repository root with Python 3.9.6 and Apple Clang 21. The original qualification used `controls.py` through the main runner. The commands below reproduce the retained runs. The previous-CPU options account for the original unsuccessful saves in the recorded allowances. The rank-only extension was compiled and qualified after the main decisions.

```sh
mkdir -p generated/work_W332 results/work/W332
TMPDIR="$PWD/generated/work_W332" c++ -std=c++17 -O3 -Wall -Wextra -Wpedantic scripts/work/W332/completion.cpp -o generated/work_W332/completion
TMPDIR="$PWD/generated/work_W332" c++ -std=c++17 -O3 -Wall -Wextra -Wpedantic scripts/work/W332/forest_replay.cpp -o generated/work_W332/forest_replay
python3 -B scripts/work/W332/run332.py controls
python3 -B scripts/work/W332/path_controls.py
python3 -B scripts/work/W332/fast_forest.py
python3 -B scripts/work/W332/run332.py W1-E2 --previous-cpu-upper 490
python3 -B scripts/work/W332/run332.py A-E --previous-cpu-upper 950 --native-cap 240 --compiled-replay
python3 -B scripts/work/W332/collision_audit.py W1-E2
python3 -B scripts/work/W332/collision_audit.py A-E
python3 -B scripts/work/W332/pair_cover.py W1-E2
python3 -B scripts/work/W332/cover_bounds.py
python3 -B scripts/work/W332/rank_audit.py controls
python3 -B scripts/work/W332/rank_audit.py A-E
python3 -B scripts/work/W332/rank_audit.py W1-E2
python3 -B scripts/work/W332/distinct_profile.py
```

W1→E2 took 47.69 native and 332.63 Python CPU seconds in the retained decision. A–E took 42.97 native, 21.49 compiled-checker and 14.85 Python CPU seconds. With the conservative retry charges, the cumulative decision bounds were 870.32 and 1,029.31 CPU seconds respectively. The full-field packing method was qualified in the 444-case path batch. The live decisions resolved at the linear stage so no live packing attempt was required.

## Results

The exhaustive tiny qualification covered 51,076 F5 pairs, 1,764 F7 pairs and 840 single F7 maps. Literal gauge-normalized bijections gave 53,548 feasible cases and 132 exclusions, in full agreement. The oracle also checked 125,137 rejected fixed-slope calls. Independent branch replay checked all 8,664 finite distinctness proofs in that ledger. All 16 genuine F83 plants and the standalone 2- and 41-cycle controls produced independently replayed permutations. Every one of the eight support-matched adversaries and the standalone 3-cycle was excluded. The all-length triple check found zero two-fixed/one-moved words in these nine adverse controls. The separate compiled-forest qualification used 5,324 tiny cases and rejected a deliberately false collision claim. [Main qualification](../../results/work/W332/controls.json), [compiled replay qualification](../../results/work/W332/forest_replay_controls.json).

For the 444 translation-path cases, literal placements, finite branch replay and coordinate-set packing agreed. Five were feasible. In 435 cases an individual path had no legal placement. In four cases each path had a legal placement, but none worked jointly. For example, the (27,27,29) case with steps (2,1) leaves four placements for the second path and 28 for the third. All pairs of placements overlap. [Full-field path controls](../../results/work/W332/path_controls.json).

The primitive element was 2 in F83. For each menu the replayed pair-loop equations leave 8 parity vectors and 68,921 vectors mod 41. The independent graph on unordered pairs gave the same slope tuple sets. The historical all-18 word replay fixed 17 labels and moved 54→82 and 73→14.

| Menu | Registered arrows | Used labels | Nonzero slope tuples before loops | Loop-allowed tuples | Inconsistent with anchors | Forced collisions with consistent anchors | Verified result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A–E | 128 | 75 | 3,707,398,432 | 551,368 | 551,368 | 0 | Excluded |
| W1→E2 | 83 | 61 | 45,212,176 | 551,368 | 544,818 | 6,550 | Excluded |

Every loop-allowed tuple had its contradiction checked from the original arrows. The remaining nonzero tuples are covered by replayed loop equations. Both live tests stopped before nonlinear distinctness search. [A–E certificate](../../results/work/W332/A-E.json) and [ledger](../../results/work/W332/A-E_ledger.json), [W1→E2 certificate](../../results/work/W332/W1-E2.json) and [ledger](../../results/work/W332/W1-E2_ledger.json).

The W1→E2 ledger named 354 different collision pairs, with one independently replayed raw-arrow identity per pair. Two explicit noninjective charts at slopes (1,1,68,68) and (1,2,32,64) distinguish all 1,830 used-label pairs between them. Each chart obeys every W1→E2 arrow. Thus no one pair is forced equal at every allowed tuple. The greedy reduction gave 228 pairs including the anchor pair. Reverse deletion reduced the checked upper bound to 226. For a lower bound, 61 loop-allowed tuples have pairwise disjoint sets of forced pairs, independently checked using raw-arrow chart bases. Any fixed list of forced pairs covering that menu therefore needs at least 61 pairs. [Collision audit](../../results/work/W332/W1-E2_collision_audit.json), [greedy cover](../../results/work/W332/W1-E2_pair_cover.json), [cover bounds](../../results/work/W332/W1-E2_cover_bounds.json) and [lower-bound charts](../../results/work/W332/W1-E2_lower_bound_ledger.json).

All A–E branches were explained by the same forced pair (0,1). The representative raw-arrow identity uses 25 terms. [A–E collision audit](../../results/work/W332/A-E_collision_audit.json).

The two rank implementations agreed on every tuple after literal qualification on 128 seeded F5/F7 cases. A–E had only constant charts across the loop-allowed tuples, so all 75 used labels coincide in its linear relaxation. W1→E2 had 544,728 constant-only tuples and 6,640 with one nonconstant direction after arbitrary global translation is removed. Of those 6,640 tuples, 90 still force the two gauge labels together, accounting for the difference between the rank census and the 6,550 consistent anchored systems. [Rank controls](../../results/work/W332/rank_controls.json), [A–E rank census](../../results/work/W332/A-E_rank_audit.json), [W1→E2 rank census](../../results/work/W332/W1-E2_rank_audit.json).

Both distinctness implementations agreed with literal chart enumeration on the 48 small-field paths and cycles, then agreed on all 6,640 nonconstant W1→E2 tuples. The maximum is 55 distinct field coordinates among the 61 used labels. Exactly one loop-allowed tuple attains this maximum, with slopes (27,70,9,51). Its relaxed chart and intercepts (11,8,1,0) replay every W1→E2 arrow. This quantifies the failure of injectivity even at the best tuple. [Distinct-coordinate census and witness](../../results/work/W332/W1-E2_distinct_profile.json).

The final cumulative CPU upper bounds, including the conservative charges for the initial attempts, were 1,135.78 seconds for A–E and 993.09 for W1→E2. All 19 receipts parsed and decoded, totaling 370,756 bytes. The largest is 158,954 bytes. The two local executables were removed after verification.

## Limits

The test concerns a shared affine embedding of two specific sets of saved arrows. The conclusion depends on the registered passages legitimately supplying those arrows and on using one common F83 chart per menu. A passage can have a different source relation or a non-affine transport. These are deterministic incompatibilities and assign no statistical weight to the passage-match premise. The scope was the archived maps and certificates, and there was no selected plaintext to read. The exact minimum W1→E2 disjunction remains open within the reported bounds.

## Next

The work ended after 39 minutes because the full finite slope menu, both affine decisions and the precise distinctness ceilings were settled. Additional work on the fixed menus would refine certificate size. An exact set cover over the W1→E2 forced-pair table could narrow the proof-size interval at an estimated 30 minutes.

WORK_SUMMARY id=W332 verdict=NOTHING readable=no gate=none eye_data=yes minutes=39
