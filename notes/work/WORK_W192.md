# W192 — Decide the 45-position fixed-hold projection (Codex worker, GPT-6.2 Sol, 2026-12-03T22:52:21Z–2026-12-03T23:18:01Z UTC)

## Result

All four 45-position splits fail for every membership under the fixed-hold quartet projection.
Four independently replayed integer certificates raise the support lower bound from 45 to 46 for the specified partition and first-eight suffix clock.
All four primary certificates use cross-cycle disjointness and blocks of labels that cannot supply four occupants at the allotted positions.
The floor is a necessary condition on this model. Feasibility at 46 and the cipher itself remain open.

## Test as fixed before running

Protocol fixed at 2026-12-03T22:53:46Z, before running controls or computing any new Eye result. The inputs are the first eight panels in natural order from `data/derived/messages.json` and `data/derived/trigrams.csv`, and the two archived triple-projection witnesses from `results/work/W157/full_triples.json`. Read the latter as regression controls at their archived ceilings. Reuse W157’s clock by dropping the marker and shared first body card 66 and zeroing time at each suffix. Require agreement of the JSON and CSV event traces and all 82 normalized label time sets, totaling 906 events. Reconstruct the time sets again from CSV via a literal card-list simulation. Check that all labels have odd-clock demand. They then require two positions in each 2-cycle because the two distinct origins demand distinct positions at one clock residue. W173 supplies the checked 16-position floor for each long cycle and the 45-position partition floor.

The primary menu is exactly (10,16,19), (10,17,18), (10,18,17) and (10,19,16), in ascending order. For each of the eight length/ceiling cells, enumerate all unordered quartets of 82 labels, skipping a quartet only if at least one of its exact triple minima exceeds the ceiling. For a chosen cycle of length L, a label with residue set R and origin a uses positions R+a modulo L. Origins in each tested subset must be distinct. Record every strict conflict, defined as a quartet for which no injective translation fits and all four triples fit. Use W173’s compiled threshold and W157/W173’s necessary size, disjointness, clock, pair and triple rows. Keep pair cliques and seed up to 96 lifted capacity-three rows per group according to W173’s decreasing residue-count rule. Those rows require that every quartet in the lifted block fails. For each split first search the complete cut system with single-threaded deterministic HiGHS MILP, using W173’s increasing squared relative residue-count cost and 75 seconds per proposal. For an undecided split try W173’s reduced-row weighted proof search, up to 160 LP rounds with 128 rows per pool per round and the inherited 2,000-node branch guard. If needed, allow complete root Farkas extraction, then a complete MILP feasibility retry. Limit the four cells to 600 CPU seconds each, including menu generation, solver, and decisive independent replay, with 2,400 CPU seconds across the quartet stage. Use exact integer certificate replay from the reconstructed CSV sets on every infeasibility claim, checking that binary branches cover every assignment and each used local cut follows from literal shifted-set unions. A numerical infeasibility status alone leaves the cell UNKNOWN. Verify any proposed survivor against every quartet and prerequisite independently. Raise the partition-wide floor to 46 only if all four splits have certificates covering every membership. A survivor proves feasibility of this projection at 45, even if a different cell caps. This finite cardinality decision has no statistical cutoff, decryption or whole-cycle Eye search.

Run the two W173 coupled toy budgets (4,4) and (4,5), including direct membership enumeration and proof corruption. Qualify the fifth-occupant code before Eye access on seed 19220261203, eight fresh supplied-order physical packets each at length 7 and 8. Use a randomized physical cycle and reset deck, five consecutive target origins, a common adjacent pair of clock residues, and six consecutive legal read positions. Replay the ciphertext via a separate rotating-frame simulation. All five targets together must fit at 6 and fail at 5, while all their quartets fit at 5. Compare the search and literal replay with exhaustive supplied-order controls and complete tiny offset permutations, including mixed or wrapped schedules. These are deterministic positives and capacity-tight negatives.

### Follow-up 1 — Five occupants on the first surviving projection

Fixed with the primary protocol before running. Select the lexicographically first completed surviving split and its first solver witness verified at the quartet stage. For each long cycle compute the exact minimum union size of every member quartet, anchored at zero by rotation. Score each five-label subset by the maximum minimum over its five quartet subsets. Take the first 64 subsets per long cycle in descending score, ties lexicographic on numeric labels. Independently validate the selection by checking the quartet minima at the boundary score and above using literal shifted unions and rebuilding the ranking from the corresponding high-score quartets. Test each chosen five-subset for injective origins within its original ceiling, and independently replay positives and exhaustive negatives by literal shifted unions anchored differently. Record all decisions or exact partial coverage at the cap of 900 CPU seconds, including independent replay. A proved failing five-subset blocks only this supplied membership. All 128 passing means the membership passes this five-subset menu. Neither outcome decides the complete cycle order. If no completed split survives, omit the Eye five-subset menu.

Targeted searches found I2162-2, the earlier pair/triple fixed-hold bounds and W157’s exact triple-projection frontier. W173 certifies total 44 and the two 16-position individual floors. Its no-competition witnesses concern different relaxed 44-position arms. The simultaneous four-way total-45 decision and five-label check on its selected survivor are the new tests.

### Follow-up 2 — Audit coverage and the inherited local floors

Fixed at 2026-12-03T22:58:22Z while the first two primary split searches were still running. In a separate process with standard-library-only verification, rebuild the first-eight suffix clock from CSV using card-to-address tracking and replay the integer rows or literal quartet witnesses from the compact split receipts. For the two inherited local floors, use only the exact W173 `one_side_0.json` and `one_side_1.json` receipts. Check that the retained 15-position proof for each length is a root contradiction using only the retained group’s rows and harmless binary bounds. This makes the reduction to exactly four total-45 splits independently testable. Reject a tampered proof multiplier and a duplicate-label survivor. Allocate at most 180 CPU seconds from any remaining 2,400-second quartet-stage allowance. A failed replay removes the related claim.

Closeout correction at 2026-12-03T23:02:45Z. The new checker initially required E1’s marker value for all panels and stopped before verifying certificates. The fixed primary frame drops each marker regardless of value and requires common first body card 66. The closeout now checks that same frame. The marker diagnostic displayed E5’s marker as well as the first eight. All computation and proof replay use only the first eight suffixes.

### Follow-up 3 — Test which constraints make the total-45 decision

Fixed at 2026-12-03T22:59:57Z after the first two certificates and before the last two split decisions. If every primary split is excluded, test the strongest simpler explanations at those same ceilings. First retain disjointness and clock capacity but remove quartets. Check if a new complete-triple MILP witness survives each split, reusing the two archived W157 witnesses where monotonicity applies. Separately test each long cycle’s local quartet projection with disjointness removed, at ceilings 16 through 19 in ascending order, using only cells from the four primary splits. Stop increasing a cycle’s ceiling at its first replayed marginal witness. Use complete original per-cycle rows and W173’s capacity-three lifts, with single-threaded MILP and a 60-second wall limit per numerical proposal. If a marginal proposal returns infeasible, attempt a root Farkas certificate with independently checked literal premises and exact integer arithmetic. Check any positive against every retained lower-arity row and every member quartet as applicable. Marginal witnesses may share label identities. If both cycles admit marginal witnesses within a split and the disjoint triple-only system also survives, then its certified obstruction needs both the quartet conditions and cross-cycle competition in these projections. Use up to 1,000 CPU seconds of remaining quartet-stage allowance, including literal checks. Caps and unverified outcomes remain UNKNOWN. These ablations do not change the primary model, selected witness rule or partition-wide criterion.

For the marginal solver, replay both W173 toy ceilings on the length-5 group in isolation and compare with literal enumeration before running the ablation.

### Follow-up 4 — Repeat the complete quartet census by an independent traversal

Fixed at 2026-12-03T23:04:11Z after the four primary contradictions, before running the census. The required proof replays test every local conflict used by a certificate. This follow-up checks the full-menu counts independently, including cuts the certificates never use. Rebuild the first-eight residue sets from CSV and construct each shifted support by literal placement of its residues. Use a single bounded minimum search per triple and quartet to classify all four ceilings for one length, anchoring on the largest individual support and stopping at the best lower bound from its immediate subsets. Count the disjoint categories “redundant by triple”, “strict quartet conflict”, and “compatible” in each of the eight cells. Require exact agreement with every primary count. Before the Eye census compare all thresholds with literal complete offset enumeration on eight fresh randomized schedules per length 7 and 8, using seed 19220261204. Use up to 600 CPU seconds from any remaining quartet-stage allowance. A mismatch suspends claims about the full menu counts while the separately replayed contradictions stand on their explicit valid rows.

### Follow-up 5 — Express each root contradiction as a capacity inequality

Fixed at 2026-12-03T23:06:25Z before running proof reduction. Use only the independently replayed root certificates. Remove explicit box rows and reconstruct the implicit binary-box lower bound. Try integer scales 1–128 in ascending order, rounding the original million-scaled weights to the nearest integer, and retain the first scale that gives an exact contradiction with two positive occupancy weights. If none does, use the original integer coefficients. Move the two size terms to the other side to obtain a bound on weighted total long-cycle occupancy that uses only already validated capacity and disjointness rows. Replay all arithmetic and retain the row keys and integer weights in a compact receipt. Cap at 60 CPU seconds from the remaining quartet-stage allowance.

### Follow-up 6 — Resolve the capped triple-only comparisons by feasibility

Fixed at 2026-12-03T23:07:43Z after both central triple-only MILPs capped. Within the two capped 45-position cells only, look first for a matching archived W157 assignment in the exact `results/work/W157/joint_frontier.json` receipt and independently replay all its pairs, triples, sizes, disjointness and clock rows. For any cell still unresolved, use the installed CP-SAT backend on the same complete triple rows with a pure feasibility objective, one worker, seed 192, 90 seconds per solver call, and 240 CPU seconds for the stage from the remaining quartet allowance. Accept only a directly replayed witness. Numerical failure, cap or reported infeasibility all leave this attribution comparison UNKNOWN. Check the encoding first by exhaustive coupled length-4/5 fixtures with a feasible and an infeasible triple projection.

Marginal extension fixed at 2026-12-03T23:09:21Z after the length-37 ceiling-16 MILP capped. Under the same stage budget, try one CP-SAT feasibility call for that single marginal using all its quartet and lifted rows. Independently validate positives against the complete marginal projection. Qualify this encoding on the two exhaustive length-5 marginal toy ceilings. If the run caps or returns no witness, keep the cell UNKNOWN.

Prior-overlap correction at 2026-12-03T23:12:45Z. The W157 frontier receipt already contains exact triple-only infeasibility proofs for both central total-45 splits. The shorter W157 summary emphasized its feasible total-45 assignment and the initial overlap review missed those two cells. The retry looked for archived positive witnesses only. Replay both archived proofs from CSV and check their archived digests, within the 60-second proof-closeout allowance. These proofs decide the central ablations even if the new numerical searches cap. The new partition-wide floor depends on the outer splits, where W157’s archived total-44 triple witnesses already give triple compatibility by monotonicity.

### Follow-up 7 — Seek an exact local certificate at length 37 and ceiling 16

Fixed at 2026-12-03T23:15:22Z after CP-SAT reported infeasibility for that marginal. Keep exactly its original local clock and quartet rows. Try W173’s reduced-row branch proof on the one-group matrix for which the second group’s variables and all disjointness rows are absent. Replay the two marginal toy ceilings before the Eye case. An Eye proof must replay from literal residue unions and exact integer arithmetic, with branch decisions confined to the length-37 variables. An accepted proof with the existing ceiling-17 witness fixes that cycle’s isolated quartet minimum at 17. A cap, an incomplete search or a numerical-only answer retains the interval [16,17]. Cap at 300 CPU seconds from the remaining quartet-stage allowance.

## What was run

Run with the installed Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1 and OR-Tools 9.15.6755. Use `-B` and set `TMPDIR` to `generated/work_W192/` and `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS` and `VECLIB_MAXIMUM_THREADS` to 1. Compile with Apple clang 21.0.0, flags `-O3 -std=c++17 -dynamiclib`. The W173 library takes `scripts/work/W173/offsets.cpp` to `generated/work_W192/offsets.dylib`. The independent census takes `scripts/work/W192/census.cpp` to `generated/work_W192/census.dylib`.

| Script | Setting | CPU seconds | Receipt |
| --- | --- | ---: | --- |
| [quartets.py](../../scripts/work/W192/quartets.py) `qualify` | Both coupled toy budgets and 16 supplied-order packets | 0.473 | [Qualification](../../results/work/W192/qualification.json) |
| [quartets.py](../../scripts/work/W192/quartets.py) `0` | (10,16,19) | 83.830 | [Split 0](../../results/work/W192/split_0.json) |
| [quartets.py](../../scripts/work/W192/quartets.py) `1` | (10,17,18) | 95.080 | [Split 1](../../results/work/W192/split_1.json) |
| [quartets.py](../../scripts/work/W192/quartets.py) `2` | (10,18,17) | 96.929 | [Split 2](../../results/work/W192/split_2.json) |
| [quartets.py](../../scripts/work/W192/quartets.py) `3` | (10,19,16) | 93.319 | [Split 3](../../results/work/W192/split_3.json) |
| [closeout.py](../../scripts/work/W192/closeout.py) | Literal replay of four new and two inherited proofs | 64.518 | [Closeout](../../results/work/W192/closeout.json) |
| [attribution.py](../../scripts/work/W192/attribution.py) | Disjoint triple rows and independent long-cycle groups | 291.344 | [Attribution](../../results/work/W192/attribution.json) |
| [triple_retry.py](../../scripts/work/W192/triple_retry.py) | Bounded feasibility comparisons | 205.975 | [Feasibility](../../results/work/W192/triple_retry.json) |
| [census.py](../../scripts/work/W192/census.py) | Independent full-menu census | 14.477 | [Census](../../results/work/W192/census.json) |
| [capacity.py](../../scripts/work/W192/capacity.py) | Small integer occupancy inequalities and prior central proofs | 5.551 | [Capacity](../../results/work/W192/capacity.json) |
| [marginal_proof.py](../../scripts/work/W192/marginal_proof.py) | One-group proof at length 37, ceiling 16 | 58.129 | [Local proof](../../results/work/W192/marginal_proof.json) |

Primary split wall times were 84.482, 95.765, 98.126 and 94.380 seconds. Run splits 0 and 1 concurrently, then 2 and 3 concurrently, with one solver thread per process. Other stages run serially. [five.py](../../scripts/work/W192/five.py) ran its qualification through `quartets.py qualify`. The rule selecting a held Eye membership had no survivor.

The recorded quartet stages used 1,009.218 CPU seconds under the 2,400-second allowance. The five-label qualification used 0.409 CPU seconds under its 900-second allowance. The temporary compiled libraries are reproducible from the two listed source files.

## Results

The first-eight suffix lengths are 97, 101, 116, 100, 135, 122, 117 and 118. The inverse-position and literal-deck routes reconstructed the same 82 time sets from 906 events. Every label has demand at an odd tick. The two W157 reference memberships passed all 15,576 pair and triple checks apiece at their original ceilings. The two inherited W173 root certificates also replayed with rows confined to their respective long cycles, giving a minimum of 16 for each. Thus any budget at or below 45 either misses a proven local floor or fits within one of the four listed ceiling vectors. [Frame and floor replay](../../results/work/W192/closeout.json)

Each long-cycle cell examined 1,749,060 quartets. The two numbers in each table cell are in length-35, length-37 order.

| Ceilings | Redundant by a failing triple | Strict quartet conflicts | Weighted proof rows | Lifted quartet blocks | Box lower bound | Summed upper bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| (10,16,19) | 893,989 / 165,729 | 170,049 / 117,891 | 159 | 13 | 0 | −999,989 |
| (10,17,18) | 526,870 / 354,859 | 193,967 / 192,995 | 121 | 10 | 0 | −999,971 |
| (10,18,17) | 235,708 / 658,252 | 159,015 / 217,256 | 123 | 13 | −15 | −1,000,008 |
| (10,19,16) | 75,447 / 1,011,362 | 87,591 / 180,979 | 133 | 12 | 0 | −1,000,000 |

The full menu comprised 13,992,480 quartets across eight cells, including 3,922,216 redundant rows and 1,319,743 strict conflicts. The complete numerical MILP reported infeasibility in each case. Each result was graded by a separate exact root contradiction generated with reduced rows, so no binary branch was needed. Summing valid rows with positive integer weights makes the reported upper bound smaller than the minimum possible left-hand side over binary membership. The closeout replay checked 536 weighted rows, 400,306 precluded quartets via a literal triple conflict and 7,084 via direct literal quartet enumeration within the lifted blocks. It rejected a corrupted multiplier in each certificate. [Closeout and proof statistics](../../results/work/W192/closeout.json)

The W173 toy had zero exact coupled memberships at (4,4) and 126 at (4,5). On the 16 fresh length-7/8 packets, 760 physical ciphertext events replayed independently. Each designated five had exact minimum 6 and all 80 designated quartets fit at 5. The bitset search and separate literal oracle matched complete tiny offset enumeration on 160 thresholds. There was no selected Eye output to read and no Eye five-subset selection. [Qualification](../../results/work/W192/qualification.json)

The independent census reproduced all eight complete-menu classifications, including 8,750,521 compatible quartets. Its own controls compared 7,280 tiny quartet thresholds with exhaustive literal offsets. The compressed integer certificates bound weighted occupancies as follows, with N35 and N37 the two long-cycle membership counts. The row coefficients are integers and come from subsets of the already replayed proofs. The reduced proof checker also rejected a duplicate label inserted into a reference membership. [Census](../../results/work/W192/census.json) · [Capacity inequalities](../../results/work/W192/capacity.json)

| Ceilings | Weighted occupancy | Certified upper bound | Required |
| --- | --- | ---: | ---: |
| (10,16,19) | 9 N35 + 9 N37 | 647 | 648 |
| (10,17,18) | 3 N35 + 3 N37 | 212 | 216 |
| (10,18,17) | 5 N35 + 5 N37 | 355 | 360 |
| (10,19,16) | 6 N35 + 7 N37 | 468 | 469 |

The outer splits both have disjoint triple-only witnesses inherited by enlarging one W157 ceiling. The two central triple-only MILP and CP-SAT searches capped. W157 had already excluded these central cells in the triple projection. The archived proofs passed exact replay here with 75 and 117 terminal contradictions, respectively. W192 gives a root contradiction for each central cell using quartet blocks. The two outer cells are the new exclusions needed for the higher partition floor. [Attribution](../../results/work/W192/attribution.json) · [Feasibility retry](../../results/work/W192/triple_retry.json) · [Replay of W157’s central proofs](../../results/work/W192/capacity.json)

Without competition, length 35 admits a membership at 16, and length 37 admits one at 17. All 52,360 and 66,045 quartets of those witnesses replayed. The two marginals therefore fit separately within (10,16,19), while the disjoint triple-only projection fits jointly. Its exclusion requires both the quartet conditions and disjointness among the tested projections. For the other outer split, the marginal length-37 ceiling-16 MILP capped and CP-SAT reported infeasibility. The exact follow-up check then certified that marginal with eight binary branches and nine terminal contradictions. That split fails even without competition. The isolated quartet minima are 16 for length 35 and 17 for length 37. [Marginal witnesses](../../results/work/W192/attribution.json) · [Local certificate](../../results/work/W192/marginal_proof.json)

## Limits

The lower bound concerns the common-reset fixed hold, the stated cycle partition, a shared nonheld read support, and the first-eight suffix clock. Other partitions, 46-position feasibility, complete cycle orders, marker behavior and the ninth suffix remain open. The proof uses local placements and membership constraints. It gives no order or plaintext. The inputs have prior exposure through W157 and W173. The work ends before the hour target because all four prescribed splits, the full independent census and the simpler projections have exact decisions. Advancing the frontier would require a new ceiling menu or a stronger global placement question.

## Next

- Test the five total-46 splits with the same exact quartet menu and independent replay. Estimated 60–90 minutes.

WORK_SUMMARY id=W192 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=26
