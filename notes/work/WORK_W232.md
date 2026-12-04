# W232 — Decide the 47-position fixed-hold projection (Codex worker, GPT-6.2 Sol, 2026-12-04T02:52:24Z–2026-12-04T03:27:47Z UTC)

<!-- Protocol recorded 2026-12-04T02:54:08Z before controls or fresh Eye measurements. -->

## Result

Five of the six 47-position allocations fail the quartet projection by exact certificate.
Only (10,16,21) admits a disjoint membership when each quartet can choose its own origins.
Both long cycles of the selected membership have five-label obstructions. Their exact simultaneous minima are 23 and 28 sites.
A 61-site witness for those memberships re-emits all 906 suffix glyphs. The support floor for the partition stays 47.
Simultaneous feasibility for other memberships at 47 and the Eye plaintext remain open.

## Test as fixed before running

Use W211's common-reset fixed hold, with nonheld cycle partition 2+2+2+2+2+35+37. In natural order E1,W1,E2,W2,E3,W3,E4,W4, drop raw index zero and the shared first body card 66 and reset each suffix clock to zero. Reconstruct the 906 label demands from JSON and from CSV using literal deck swaps and inverse-address tracking. Compare all 82 normalized label time sets with W211's `prepare.json`. Replay the two W173 length-specific 16-position floors from their exact receipts. Verify that every label has odd-tick demand. Each pair on a 2-cycle then demands distinct sites at the same clock residue modulo 2. For any one cycle, the number of labels demanding a common clock residue is a lower bound on occupied read sites, since those labels have distinct origins.

Exhaust the six ceilings (10,a,37−a) with a=16 through 21 in that order. The occupancy counts are 35 and 37 distinct members of the 82-label frame, disjoint across the two long cycles. Test singleton, pair, triple, quartet and same-clock residue capacity. For each tested subset, one may rotate all origins together, but each member must have a different origin and the union of its shifted clock residues must fit the ceiling. Each subset may choose different origins. Retain the W192 pair cliques and 96-seed capacity-three quartet blocks. Independently census all twelve length/ceiling cells by a second literal-shift construction and different search order. Each cell has 82 choose 4 quartets. The menu is deterministic and has no significance test.

Reuse the W192 length-37 ceiling-16 marginal proof for the sixth split. Require matching frame and ceiling and inspect every branch and premise for locality, then replay the full integer proof. Earlier W192 and W211 coupled certificates use different ceilings and are ineligible for reuse here. Targeted IDEAS and map search found I2145-2 on cycle competition, earlier fixed-hold support limits, W192's total-45 frontier, and W211's total-46 frontier. W211 proposes this exact next frontier and supplies its frame, lower bound and prior machinery.

For each other split, generate the complete W192 rows, try reduced row generation and positive integer proof extraction, then complete HiGHS MILP and single-worker CP-SAT for a candidate, then complete root Farkas extraction if time remains. Use 75 seconds for the initial reduced phase, up to 75 for HiGHS, and up to 90 for CP-SAT with seed 192, with a CPU deadline and reserves for replay. A solver Boolean or floating-point status alone has no proof credit. An exclusion needs a literal premises replay and exact integer contradiction on every branch. A survivor needs independent checks of occupancy, disjointness, residue counts and every member subset of arity two through four, plus singleton checks. A failed, incomplete or capped decision is UNKNOWN. Raise the support floor to 48 only if all six are excluded by checked exact certificates.

Before fresh Eye measurement, run the archived W173 tiny positive and negative, matching direct enumeration and rejecting a corrupt proof. Add a length-5/5 coupled fixture with seven labels demanding ticks {0,1} and three singletons at ticks 2, 3 and 4. At ceilings (4,4) both marginals must fit, the joint triple projection must fit, and the joint quartet projection must fail in exhaustive enumeration. At (5,4), replay both supplied placements and check the joint selector against exhaustive enumeration. In both fixtures compare bitset and literal subset decisions. Run W192's supplied-order physical and capacity-tight controls on fresh seed 23220261204, eight packets at length 7 and eight at length 8. Also qualify the independent census on its 7,280 tiny threshold comparisons.

Use at most 2,700 aggregate CPU seconds for qualification, six splits, census, replay and any further quartet-projection comparisons. Cap each split at 400 CPU seconds including separate replay, and reserve up to 300 additional aggregate CPU seconds for the conditional origin stage. Run at most two heavy processes and use single-threaded numerical solvers. Write only this note, W232 scripts, W232 receipts and ignored W232 bulk files.

### Follow-up 1 — Simultaneous origins

Fixed with the primary protocol. Take the first literal-verified membership in split order, using the first accepted solver candidate for that split. Hold those memberships fixed. For each long cycle, fix a largest-residue label at origin zero by rotation, with numeric-label ties. A support of size at most the ceiling extends to one of size exactly the ceiling. Enumerate supports of that size containing the anchor's tick set and seek a perfect matching of labels to distinct origins whose shifted residues lie in the same support. Qualify against independently enumerated injective origins on both tiny supplied placements and the capacity-tight length-7/8 controls. Independently replay any witness from the individual suffix events, using the base advance and swaps in physical coordinates. An exhaustive failure applies only to the selected membership. Replay an exclusion by a different exact traversal or a checked proof, and leave an unverified negative UNKNOWN. The joint physical witness needs both long cycles and five short cycles with two read positions each. No plaintext or key naming is sought.

The independent traversal was specified at 2026-12-04T03:00:02Z before origin search. Begin with the anchored support. Whenever the current matching fails, check a Hall-deficient label set from the failed augmenting search. Every completion must give at least one of those labels an origin outside its current neighborhood. Branch on the inclusion-minimal site additions required by such origins, within the ceiling. Deduplicate supports and cap this traversal at 250,000 states and 75 CPU seconds per cycle. The complete anchored enumeration gets up to 60 CPU seconds per cycle. Require agreement of two exact exhaustions for a negative. Charge qualification and compilation to the origin allowance.

### Follow-up 2 — Smallest local obstructions in the selected membership

Fixed at 2026-12-04T03:01:35Z after the first quartet witness replay and before the origin or five-label results. Keep that membership and its ceilings. On each cycle without a simultaneous origin witness, test the full lexicographic five-label menu with bitset placement, anchoring a largest-residue label at zero. Verify every positive from the returned origins and literal residues. Replay each proposed negative using W192's independent literal search anchored at the opposite end of the label list. A literal negative proves that the smallest conflicting subset in that cycle has size five, since the four-label test already passed. Full agreement with no negative means five-label constraints also pass for this membership. On a cap report exact verified coverage and any verified obstruction. If a cycle has a simultaneous witness, count all of its five-subsets as compatible by restriction of that witness. First compare each threshold outcome to complete origin permutations on eight fresh randomized residue schedules per length 7 and 8, using seed 2322026120405. Charge up to 160 aggregate CPU seconds to the quartet-stage allowance and keep the selected split below 400 CPU seconds across its split, audit and this follow-up.

### Follow-up 3 — How many sites the selected membership actually needs

Fixed at 2026-12-04T03:04:26Z after both exact origin failures and before testing any higher origins ceiling. Keep the first selected membership. For a failed long cycle, binary-search the smallest simultaneous support between its tested ceiling plus one and its length. Start from identity origins as the upper witness. Try the integer midpoint, then narrow the bounds with a literal positive or two exact negative traversals using Follow-up 1's engines. Give each engine at most 25 CPU seconds per midpoint and stop that cycle at the first unresolved probe. Both long-cycle widths must be exact before reporting an exact combined minimum for those memberships. Independently re-emit all suffix events in physical coordinates with the best supplied widths. Use the same origin-stage 300-second aggregate allowance after deducting the first check and its qualification, with at most 135 additional CPU seconds per cycle. This measures the gap for a fixed membership.

### Follow-up 4 — Which constraints cause the coupled exclusions

Fixed at 2026-12-04T03:04:26Z after the three new exact contradictions and before inspecting one-sided results. For every new independently verified exclusion, directly replay the W192 separate-cycle quartet witnesses at (35,16) and (37,17) and a same-scope W211 joint triple witness whose ceilings are componentwise within the new cell. Use the first such archived triple witness in W211 menu order. If there is no compatible verified triple witness, record that comparison as UNKNOWN. For each new cell, retain both cycles' singleton through triple, disjointness and clock rows, then keep the quartet and lifted quartet rows on just length 35 or just length 37. Reuse an exact root from the same W232 cell if it uses only the retained quartet rows. Otherwise use W211's one-sided procedure and its exhaustive tiny qualification with at most 105 CPU seconds per arm. Replay every retained subset or exact certificate and verify the first omitted-side conflict for any membership. A cap is UNKNOWN. Also rescale new root proofs with W211's checked integer occupancy bound, at the original ceilings. Use at most 1,000 aggregate CPU seconds within the 2,700-second quartet allowance, and keep each split below 400 CPU seconds including its primary and replay work.

At 2026-12-04T03:14:14Z the independent branch replay certified (10,20,17), leaving about 51 CPU seconds under its per-split cap. Replay W211's retained-37 witness at (10,19,17) directly at (10,20,17), since one increased ceiling preserves compatibility. Verify its first omitted-side conflict at the new ceiling. Assign the remaining time to the retained-35 arm. A positive replay uses only the witness, with fresh checks at the larger ceiling.

### Follow-up 5 — Exact branch-local separation for (10,20,17)

Fixed at 2026-12-04T03:06:48Z after the completed CP-SAT infeasibility status, which has no exact certificate. Regenerate the same full constraint menu, then solve its reduced relaxations with separation at every binary node. Retain all core and lifted rows and add up to 128 most violated rows per original group and arity at each iteration, with stable ties. Share added valid rows across siblings. Branch on the fractional membership variable with the greatest fractionality times active-row degree, numeric ties ascending and the zero child first. There are at most 2,000 nodes, one HiGHS thread and up to eight solver seconds per LP. Only a checked literal membership or a verified integer contradiction at every leaf can resolve the split. Qualify against full enumeration of the new length-5/5 tiny fixture at both ceiling pairs. Use up to 225 aggregate CPU seconds including replay, under the same 400-second cap for this split. Preserve the earlier UNKNOWN receipt and use a separate retry receipt.

### Follow-up 6 — Independently close the bounded width probes

Fixed at 2026-12-04T03:09:26Z after the Hall traversal capped at ceilings 21 and 25. For the same fixed memberships, replay those completed native exhaustions with a second implementation. Anchor the highest-residue label other than the original anchor, ties numeric ascending. Build origin masks by literal modular addition and branch over including or excluding each free site, excluding first. Exclusion removes all origins that use that site. An empty origin domain prunes the branch. When the remaining support is determined, solve injectivity by assigning the smallest remaining origin domain first. Try the unresolved midpoint from Follow-up 3 first, then continue its binary search. Accept a negative only when both the original enumeration and this independent inclusion/exclusion traversal exhaust. Replay positive origin tuples literally and re-emit the best combined witness in physical coordinates. Qualify the alternate traversal on the same 36 exhaustive tiny thresholds. Spend at most 105 CPU seconds per cycle and remain under the aggregate 300-second origin allowance. Preserve the earlier capped traversal receipts.

### Follow-up 7 — Necessary membership changes for another 47-position placement

Fixed at 2026-12-04T03:15:15Z after the selected membership's exact widths and before searching for conflict covers. Reconstruct only the two verified five-subset prefixes from Follow-up 2 and require identical conflict counts. Use the individual failing quintuplets and extend up to 384 seed quintuplets to larger blocks all of whose five-subsets fail. Use the first 192 seeds by descending total residue width, then 192 evenly spaced through the lexicographic conflict list. Try added labels in descending conflict frequency, ties numeric ascending. A block of size k requires omitting at least k−4 of its current occupants from any simultaneously feasible membership of the same length and ceiling. Seek disjoint blocks maximizing their total required omissions with single-thread HiGHS for up to 12 seconds per cycle. Report only lower bounds from disjoint blocks whose every five-subset independently fails by literal offsets. Qualify packing against exhaustive tiny subsets with known overlapping and disjoint blocks. Use at most 95 CPU seconds including replay, under both the 400-second cap for the selected split and the 2,700-second quartet allowance. This derives necessary changes for the same allocation without searching for another membership or testing another set of origins.

### Follow-up 8 — Complete the one-sided attribution with supplied members

Fixed at 2026-12-04T03:16:59Z after each one-sided comparison returned one witness and one cap. For each unresolved arm, try the W192 marginal followed by prior W232 one-sided witnesses at compatible retained-cycle ceilings, in split order, omitting duplicates. Supply those retained members and search only for a disjoint lower-arity complement with W211's fixed-complement solver. Qualify using its exact two-ceiling tiny control. Try at most three supplied memberships and at most 18 solver seconds per complement. Independently replay the lower-arity and retained quartet rows and check an omitted quartet conflict for every candidate. Treat failure as UNKNOWN for the arm. Give up to 100 CPU seconds per arm for splits 1 through 3, within both its original 400-second split allowance and Follow-up 4's 1,000-second allowance. Split 4 has under 15 CPU seconds remaining after certificate replay and one-sided comparison, so leave its capped arm unchanged.

### Follow-up 9 — Exact branching on the remaining attribution arms

Fixed at 2026-12-04T03:18:40Z after the supplied complements returned no witness. On the same three unresolved arms only, apply Follow-up 5's branch-local separation to the one-sided rows. First verify it against the two exact W173 one-sided toy counts. Open neither new ceilings nor another origins membership. Accept only a directly replayed one-sided witness with an omitted-side conflict or a fully replayed integer proof using only retained quartet rows. Cap each at 155 CPU seconds within the earlier attribution-stage and per-split allowances.

## What was run

Used the already installed `~/eyeloop/venv/bin/python -B` with Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1 and OR-Tools 9.15.6755. Set `TMPDIR` to `generated/work_W232` and `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS` and `VECLIB_MAXIMUM_THREADS` to 1. Compiled the offset, census and origin libraries with Apple clang 21.0.0 and `-O3 -std=c++17 -dynamiclib`. At most two CPU-heavy processes ran at once.

| Script and arguments | Work |
| --- | --- |
| [projection_47.py](../../scripts/work/W232/projection_47.py) `prepare` | Exact toy and supplied-order controls, independent clock reconstruction, and local floor replay |
| `projection_47.py split I` and `projection_47.py audit I`, I=0..5 | Six allocations in the frozen order, with fresh CSV replays |
| `projection_47.py census` | Separate twelve-cell quartet census after the six workers |
| [branch_projection.py](../../scripts/work/W232/branch_projection.py) and `branch_projection.py replay` | Exact continuation at (10,20,17) and independent proof replay |
| [simultaneous.py](../../scripts/work/W232/simultaneous.py) | Two exact origin checks on the selected membership |
| [five_obstructions.py](../../scripts/work/W232/five_obstructions.py) and [conflict_packing.py](../../scripts/work/W232/conflict_packing.py) | Five-label census and disjoint conflict blocks |
| [origin_width.py](../../scripts/work/W232/origin_width.py) and [origin_width_replay.py](../../scripts/work/W232/origin_width_replay.py) | Width intervals, independent closure, and physical witness replay |
| [constraint_comparison.py](../../scripts/work/W232/constraint_comparison.py) `marginals`, `I`, `complement I`, and `branch I` | Marginal and triple controls, retention of one cycle's quartets, and fixed-member and exact-branch retries |

During qualification the reduced relaxation for the new negative toy returned an intermediate candidate without a proof. The first preparation stopped before Eye measurement. The completed preparation used the full exact branch proof for that tiny comparison and kept the frozen ceilings and requirements. The failed preparation is charged 125 CPU seconds, including compilation.

Preparation and the independent census used 48.782 CPU seconds including compiler children. The six projection workers, binary retry and exact replays used 682.561 CPU seconds. Five-label work and conflict packing used 158.157 CPU seconds, and all attribution stages used 695.468. Total measured quartet-stage CPU was 1,584.967 seconds, or 1,709.967 after the conservative failed-preparation charge. The largest measured split allocation was 384.974 CPU seconds. The selected origin and width stages used a separate 65.807 CPU seconds including compiler children. The 32 compact receipts total 499,323 bytes, with a maximum of 367,915 bytes per file.

## Results

The three clock reconstructions agree with W211 on 82 normalized label time sets from suffixes of length 97, 101, 116, 100, 135, 122, 117 and 118. All 82 labels have an odd-tick demand. The two W173 length-specific proofs replay at ceiling 15, implying ceilings of at least 16 per long cycle. Together with the five two-position short cycles, this makes the six allocations exhaustive for support at most 47 by monotonicity. [Preparation receipt](../../results/work/W232/prepare.json)

The original tiny controls returned zero and 126 compatible memberships. The new length-5/5 control at (4,4) had 126 memberships per marginal and 210 disjoint triple-compatible memberships, with zero disjoint quartet-compatible memberships. Its exact proof had 20 leaves. At (5,4) the joint quartet count was 126 and both supplied placements replayed. The fresh length-7/8 controls replayed 760 physical ciphertext events. All 16 planted five-label sets used six sites and failed at five, while each of their 80 quartets fit at five. The independent census matched exhaustive offsets on 7,280 tiny thresholds. [Controls](../../results/work/W232/prepare.json)

Each long-cycle cell examined 1,749,060 quartets. The independently traversed 20,988,720 cases comprised 4,003,818 cases redundant by a triple, 1,441,188 strict quartet conflicts and 15,543,714 compatible quartets. All ten cells built by the primary numerical workers matched the independent census. In the last split, the exact marginal proof sufficed, and the census still covered both cells. [Independent census](../../results/work/W232/census.json)

| Ceilings (short, 35, 37) | Redundant by a triple, 35 / 37 | Strict quartet conflicts, 35 / 37 | Checked decision | Proof rows / terminal cuts |
| --- | ---: | ---: | --- | ---: |
| (10,16,21) | 893,989 / 12,266 | 170,049 / 22,361 | Quartet membership survives | — |
| (10,17,20) | 526,870 / 55,421 | 193,967 / 60,664 | Excluded, new branch proof | 626 / 6 |
| (10,18,19) | 235,708 / 165,729 | 159,015 / 117,891 | Excluded, new root proof | 112 / 1 |
| (10,19,18) | 75,447 / 354,859 | 87,591 / 192,995 | Excluded, new branch proof | 693 / 7 |
| (10,20,17) | 12,920 / 658,252 | 32,334 / 217,256 | Excluded, branch-local retry | 11,016 / 84 |
| (10,21,16) | 995 / 1,011,362 | 6,086 / 180,979 | Excluded, inherited length-37 marginal | 740 / 9 |

The selected (10,16,21) membership has 35 and 37 distinct, disjoint long-cycle labels. It passed all 15,576 pair and triple checks and 52,360 plus 66,045 quartet checks. The HiGHS worker returned a candidate with a time-limit status and independent replay accepted the candidate. At (10,20,17) the first pass ended UNKNOWN despite a CP-SAT infeasibility status. The retry took 401 LP calls and activated 9,523 rows across 167 binary nodes. A fresh replay checked all 84 terminal contradictions and rejected both a corrupted multiplier and a missing branch. The other exclusions also rejected a corrupt multiplier. The inherited proof used only the length-37 variables at ceiling 16 and their binary bounds. [Selected membership](../../results/work/W232/audit_0.json) · [Branch-local proof](../../results/work/W232/branch_4.json) · [Independent replay](../../results/work/W232/audit_branch_4.json) · [Inherited marginal replay](../../results/work/W232/audit_5.json)

### The selected membership

| Long cycle | Original ceiling | Anchored supports exhausted at original ceiling | First literal five-label conflict | Exact simultaneous minimum |
| --- | ---: | ---: | --- | ---: |
| 35 | 16 | 2,220,075 | 0, 2, 16, 47, 82 | 23 |
| 37 | 21 | 5,311,735 | 1, 3, 5, 11, 29 | 28 |

At the original ceilings no enumerated support gave all labels an admissible origin with the anchor occupying site zero. The separate Hall traversal exhausted after 2,167 and 566 support states. The origin engines agreed with complete origin permutations on 36 tiny thresholds. Both long cycles have conflicting subsets of size five and none of smaller size. All 324,632 five-subsets at length 35 were replayed, of which 3,524 failed. At length 37, 4,821 of the first 198,784 of 435,897 replayed subsets failed, with the remaining suffix of the menu capped. The five-label engine agreed with 1,232 exhaustive tiny threshold tests. [Origin check](../../results/work/W232/origins.json) · [Five-subset checks](../../results/work/W232/five.json)

The first width search produced intervals [17,26] and [22,29] while the literal search capped at the next tested negatives. The two independent exact traversals then both exhausted at ceilings 22 and 27, and supplied literal witnesses fit at 23 and 28. Replaying swaps and the base permutation in physical coordinates re-emitted all 906 suffix glyphs and used exactly 23, 28 and two sites in each of the five short cycles. This is the 61-site minimum for the selected memberships. [First width receipt](../../results/work/W232/origin_width.json) · [Exact width and physical witness](../../results/work/W232/origin_width_replay.json)

The conflict-block test found disjoint blocks of sizes 7, 6 and 5 on length 35 and one size-6 block on length 37. All 34 five-subsets of these blocks failed by literal replay. Another simultaneous placement at (10,16,21) must omit at least six of the original length-35 labels and at least two of the original length-37 labels from their respective cycles. This is a lower bound from verified blocks. [Conflict-block receipt](../../results/work/W232/conflict_packing.json)

### Why the other allocations fail

The two W192 marginals passed all 118,405 quartet checks again at (35,16) and (37,17). Every new excluded allocation has ceilings at least that large and both local memberships can therefore fit independently. A compatible archived W211 disjoint triple witness passed 15,576 checks at each of those four allocations. Each new exclusion consequently needs both the cross-cycle competition and some quartet information within these projections. The (10,18,19) root implies `71 (N35 + N37) ≤ 5109`, below the 5,112 required by 72 occupants. The remaining three new certificates use branching. [Marginals](../../results/work/W232/marginals.json) · [Root occupancy bound](../../results/work/W232/comparison_2.json)

| Ceilings | Keep the length-35 quartets | Keep the length-37 quartets |
| --- | --- | --- |
| (10,17,20) | Compatible | UNKNOWN |
| (10,18,19) | Compatible | UNKNOWN |
| (10,19,18) | UNKNOWN | Compatible |
| (10,20,17) | UNKNOWN | Compatible |

All four one-sided witnesses replayed and each had an explicit omitted-side quartet conflict. The fixed-member search found no complement on nine attempts. The three exact attribution retries stopped at LP infeasibility leaves without checked integer weights, after generating 203, 128 and 223 other terminal cuts. The other unresolved arm stayed UNKNOWN under its remaining per-split budget. [One-sided comparisons](../../results/work/W232/comparison_1.json) · [Retained-37 monotone witness](../../results/work/W232/comparison_4.json) · [Exact attribution retry example](../../results/work/W232/attribution_1.json)

## Limits

The floor of 47 concerns the specified common-reset fixed hold, cycle partition, shared nonheld read support and first-eight suffix clock. The quartet test allows independent placements for each local subset. Its sole surviving allocation has one verified membership, and the exact simultaneous failure and the 61-site minimum apply to that selected membership. Another membership could still permit a 47-site physical placement, subject to the verified omission bounds. The ninth suffix, markers, alternative partitions and readable text remain open. No plaintext output was selected or scored, and no planted recovery gate ran.

Work ended before the hour target after all six primary decisions, the independent census and the selected membership's exact widths were complete. The last bounded attribution attempts left four secondary arms unresolved. The next test that can decide physical support at 47 needs a search over other memberships in the surviving allocation.

## Next

- Search the sole surviving allocation with the checked five-label block cuts as necessary constraints, under a fresh fixed projection budget. Estimated 60–90 minutes.

WORK_SUMMARY id=W232 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=35
