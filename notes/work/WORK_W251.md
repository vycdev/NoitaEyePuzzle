# W251 — Test five-label obstructions in the last fixed-hold allocation (Codex worker, GPT-6.2 Sol, 2026-12-04T04:54:16Z–2026-12-04T05:24:04Z UTC)

<!-- Primary protocol fixed 2026-12-04T04:56:23Z, before fresh controls or Eye input access. -->

## Result

The six W232 seed cuts exclude every disjoint 35/37 membership at the last 47-site split, (10,16,21).
The solver closed the projection before proposing a new membership. Two independent unit-propagation checkers replayed the contradiction.
The five inherited allocation proofs and both 16-site local bounds replayed, raising this partition's support floor to 48 on the first eight suffixes.
Two length-35 blocks suffice even in isolation, giving a 17-site lower bound for that cycle. Feasibility at 48 and the plaintext remain open.

## Test as fixed before running

I2145-2 in IDEAS.md identifies competition for the same label identities. W192 and W211 tested the 45- and 46-position fronts. W232 checked six 47-position splits by the coupled quartet projection and checked simultaneous placements and five-label incompatibility only for one selected membership. There is no archived separation of new memberships at the surviving split. W251 tests that branch only, with the W232 menus and framing and new, exact, counterexample-guided separation.

Use W232's five specified receipts as pinned references. Rebuild the first eight suffixes in E1,W1,E2,W2,E3,W3,E4,W4 order, dropping raw index 0 and the shared card 66 at raw index 1. Reset the clock of each suffix to zero. Read the derived CSV by indices and base-5 digits, and reconstruct from paired orientation rows in the derived JSON. Separately recover the normalized label at each tick by inverse addresses and by searching and swapping the literal rotating frame. Require 906 events and all 82 labels, each with a demand at an odd tick. The five 2-cycles therefore require ten read sites. At the sole surviving (10,16,21) split, the long cycles have length 35 and 37, exactly 35 and 37 distinct members, and no shared label. Keep W232's singleton, pair, triple, quartet, clock-residue, pair-clique and lifted quartet restrictions. Align the 82 normalized demands and strict triple/quartet/lift menu counts with W232.

Before selecting a new membership, replay the W232 selected membership and its known first five-label conflicts and reported width witnesses. Seed the membership formula with the four archived capacity-four blocks and the two archived first five-label conflicts, checked under the same budgets. A block of size at least five contributes \(\sum_{x\in B}x_g\le4\) only after every quintuplet of the block is certified. Check smaller known rows before the quintuplet sweep. Use one single-threaded incremental Glucose 4.1 solver on all projection rows, with signed group sizes and sequential counters for nontrivial cardinalities. Initialize preferred phases with W232's selected membership, and retain the same solver and phase policy as clauses are added. Compare both exact integer membership rows and an independently rebuilt projection for each accepted candidate. Each candidate gets a lexicographic quintuplet sweep, length 35 first and then length 37, using the existing W232 bitset placer. Add only its first incompatible quintuplet. Stop after 24 newly certified cuts or 1,800 aggregate CPU seconds, including qualification, compilation, candidate audits, proof work and replays for this stage. Count seed premises separately. CPU polling uses fixed propagation chunks and reserves time to save the last checked state. If proof-carrying SAT exhausts before the cap, audit the complete base premises and all proof additions by an independent Boolean unit-propagation checker. W232's binary LP branch method with exact weighted leaf contradictions is the fallback within the same ceiling. A solver UNSAT status alone cannot exclude this split.

For each cut, normalize one origin to zero by global rotation and save an exact origin cover. It partitions injective tuples by the first prefix whose union of shifted demand sites exceeds the ceiling, with the number of tuple completions at each depth. An independent implementation builds shifts with literal modular addition, uses a different origin order, and checks the negative and sweep order. For any cut, each remaining unassigned origin can only add to the read-site union. A successful replay must cover precisely all injective anchored tuples. A full five-label sweep requires independent agreement on every quintuplet before it can trigger simultaneous placement. The menu is deterministic and exact. There is no statistical claim.

Qualify on exhaustive coupled tiny schedules using cycle lengths 7 and 3. Use a five-member block with demand ticks {0,1}, two fillers and three competing labels, with exact placements and all subset and membership outcomes from exhaustive injective assignments. Include a clock-legal quartet-pass/five-fail fixture by translating one member's {0,1} tick pair if needed. Fix the fixture solely from exhaustive synthetic checks before the Eye run, choosing the first qualifying fixture in order of shifts 0 through 6, then one optional filler singleton from 0 through 6. Compare members at ceilings (5,3) and (6,3), and test independently generated schedules using W251|tiny|case. Check four separately seeded supplied admissible placements, including physical encrypt/re-emit from the first event, and a wrong-origin or missing-read-site mutation of each. Exercise a tiny exact closure proof and reject a corrupted origin certificate and a corrupted exclusion proof.

If a membership clears both five-label sweeps, hold it fixed and spend at most 600 further aggregate CPU seconds on simultaneous origins for that member only. Enumerate supports of the stated size containing an anchored largest-residue label, with perfect matching to injective origins. Replay a negative by the W232 Hall or alternate exact support traversal. Independently re-emit all suffix events using literal swaps followed by cycle advance for any full witness, including the five two-cycles. A full physical witness keeps 47 feasible. A certified exhaustion of the coupled projection raises this partition's support floor to 48 using W232's other checked allocations. A cut limit, a timeout, or even an exact obstruction confined to the last member leaves the overall split UNKNOWN. No plaintext or key recovery stage is in scope.

Preflight at 2026-12-04T05:04:00Z completed without Eye access. The first preparation found that W232's loader expects the offsets library to be compiled already. The next stopped because its Python quartet wrapper accepts periods of at least four. W251 compiles the library into its own scratch directory and uses a three-cycle control adapter with exhaustive pair and triple minima and no injective quartet. The frozen control lengths and the Eye formula stay the same. Reserve 30 CPU seconds for preflight compilation, these setup attempts and the separate passing controls run. Re-run the controls with the primary invocation.

### Follow-up 1 — A short-cycle bottleneck and a six-label gap

Fixed at 2026-12-04T05:04:26Z before running the follow-up. Construct six labels demanding ticks {0,1} and four singleton labels demanding tick 2, 0, 1 and 2, respectively. Test the coupled length-7/3 model at ceiling pairs (5,2), (6,2), (7,2), (6,3) and (7,3), exhaustively enumerating memberships and all anchored injective origins. The canonical first seven labels should pass all five-subsets at long ceiling 6 and require seven sites simultaneously. At short ceiling 2, two of the double-demand labels cannot share the short cycle, and at long ceiling 5 each projected long membership consequently needs a quintuplet cut. Require an actual quartet survivor at (5,2) and zero surviving memberships after exact incremental cuts, with a checked terminal proof. Compare counts and replay the proof independently against the exhaustive table. If the negative fixture fails its stated premises or if any exact implementation disagrees, record that qualification as failed. Charge up to 60 CPU seconds to the existing 1,800-second aggregate allowance. This control uses synthetic schedules only.

### Follow-up 2 — Replay the full floor and extract the proof's premises

Fixed at 2026-12-04T05:06:14Z after the seeded closure and before the independent checker or premise extraction. Rebuild the same origin premises and exact Boolean encoding. Verify the saved proof digest, strip deletion hints, and replay every addition with a second implementation of Boolean unit propagation. Save the verified additions as a compact standalone proof and identify the original clauses used by tracing the propagation reasons for the final empty clause. Group those original clauses by their source inequalities. Check rejection when a necessary clause or inference is removed on a tiny proof, then replay any extracted proof slice on the full regenerated base. Independently validate the five inherited allocations against W232's split_1, split_2, split_3, branch_4 and split_5 receipts and the two W173 one-side capacity floors using their integer multipliers and literal origin decisions. Do not solve another allocation. Give up to 240 aggregate CPU seconds within the 1,800-second allowance.

### Follow-up 3 — Which archived seed cuts are necessary

Fixed at 2026-12-04T05:06:14Z before any ablation results. Keep the entire inherited projection and start with the six certified seed cuts. In increasing block length, then increasing cycle length, then lexicographic label order, consider deleting each cut once. Leave previously deleted rows out. Accept a deletion only on checked exact closure, with freshly generated CNF and independent unit-propagation replay. For a surviving cut, require an independently replayed quartet member satisfying the other active seed cuts and violating the omitted one. Such a counterexample stays valid if later deletions weaken its premises. A capped deletion remains undecided. At most six decisions, 100 CPU seconds per arm, and 600 aggregate CPU seconds, including replays, within the original aggregate allowance. Report inclusion-minimality only when every retained cut has a counterexample for the final basis. Use no new five-label cuts or simultaneous origin searches in this ablation.

### Follow-up 4 — A weighted certificate with no Boolean auxiliaries

Fixed at 2026-12-04T05:11:19Z before running an alternate solver. Keep the same six original seed inequalities and inherited projection. Use the W232 binary LP separator with its original 2,000-node cap, eight seconds per LP, common active rows, and stable branching order. Floating-point work may propose a cut. Require an exact weighted integer contradiction at every leaf and replay all used geometric premises through the opposite implementation of modular placement. Try simplifying each accepted leaf by rounding down to the first successful scale in 1, 2, 4, …, 2^19, 1,000,000, allowing zero multipliers to drop. Recheck the reweighted leaf from scratch and preserve the original if no smaller scale succeeds. A root certificate would provide an arithmetic explanation without branching. A cap or a failed certificate leaves only this alternate route undecided, and neither changes the checked Boolean result. Allocate up to 450 aggregate CPU seconds of the same 1,800-second allowance. Stop on the first fully replayed proof.

### Follow-up 5 — Local obstruction or cross-cycle competition

Fixed at 2026-12-04T05:13:01Z after the seed ablation and before any marginal or one-sided solve. Use its two retained length-35 cuts, at the same ceilings. First test the length-35 marginal alone with every retained inequality and cardinality 35. A checked contradiction makes cross-cycle competition unnecessary for that closure. A marginal witness must pass every local subset through quartets and both blocks. If the marginal survives, keep exact sizes and disjointness and test the two projections retaining quartets and lifted quartets on just one long cycle, with all other rows in place. Independently validate each returned member at its retained arities and identify its first omitted quartet conflict. Require exact replay for any contradiction. A solver cap leaves the affected comparison undecided. Give each arm up to 85 CPU seconds inside a 300-second aggregate allowance. These are counterfactuals of the same allocation. Do not sweep new quintuplets, move to another split or seek a physical placement for deliberately weakened projections.

### Follow-up 6 — Where the local quartet constraints matter

Fixed at 2026-12-04T05:17:11Z after the isolated 35-cycle exclusion and before testing any weaker marginal. Keep the 35 labels, ceiling 16, lower arities, residue rows and the two proven blocks. In a three-arm comparison, retain no strict quartet rows, retain only the strict quartets touching at least one of the 13 block labels, and retain only strict quartets disjoint from all 13. Remove all lifted quartet rows in all three arms to avoid including an omitted quartet through a lift. Independently replay each witness against the retained predicates and check the first omitted literal quartet conflict. Replay any exclusion with both Boolean checkers and audited premises. A positive in the zero-quartet arm rules out an explanation from triples and the two blocks alone. A positive in either one-sided arm shows that side's rows alone are insufficient. Two positives show the local contradiction needs both categories in this decomposition. Treat any cap as undecided. Use up to 70 CPU seconds per arm and 240 in all, within the same 1,800-second allowance. These are diagnostic counterfactuals. No new quintuplet cuts, larger ceiling or longer framing is tested.

The first launch stopped at a module-name collision before loading inputs. Renaming the W251 module to `local_projection.py` at 2026-12-04T05:19:43Z resolved the import without changing the model or the three-arm menu.

## What was run

Used the installed Python 3.12.15 environment at `~/eyeloop/venv/bin/python`, with NumPy 2.5.4, SciPy 1.18.1 and Python-SAT 1.9.dev17. The installed Apple Clang 21 compiler built the literal placement and proof checkers in `generated/work_W251/`. Ran the scripts with the environment and arguments below. Glucose and HiGHS ran single-threaded, with at most two CPU-heavy processes for this item.

```sh
export TMPDIR="$PWD/generated/work_W251"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$TMPDIR"
~/eyeloop/venv/bin/python -B scripts/work/W251/run.py controls
~/eyeloop/venv/bin/python -B scripts/work/W251/run.py eye
~/eyeloop/venv/bin/python -B scripts/work/W251/tiny_gap.py
~/eyeloop/venv/bin/python -B scripts/work/W251/audit.py
~/eyeloop/venv/bin/python -B scripts/work/W251/ablate.py
~/eyeloop/venv/bin/python -B scripts/work/W251/weighted.py
~/eyeloop/venv/bin/python -B scripts/work/W251/local_projection.py
~/eyeloop/venv/bin/python -B scripts/work/W251/quartet_scope.py
~/eyeloop/venv/bin/python -B scripts/work/W251/verify.py
```

The primary invocation took 69.401 aggregate CPU seconds and 75.307 elapsed seconds, including its 14.997-second qualification. The separate preflight and its two setup retries are conservatively charged 30 CPU seconds. The coupled follow-up controls took 3.233 CPU seconds. The full standalone floor replay took 81.530 CPU seconds and 131.054 elapsed seconds. The six deletion arms used 70.244 CPU seconds before shared setup and 107.795 CPU seconds with it. The exact weighted route took 130.306 aggregate CPU seconds. The isolated marginal comparison used 61.362 aggregate CPU seconds including setup.

## Results

The JSON physical orientations, CSV digits, literal frame swaps and inverse-address clock agree for suffix lengths 97, 101, 116, 100, 135, 122, 117 and 118. Every one of the 82 labels has an odd-tick demand. On any two-cycle the two corresponding odd residues occupy different read sites, so the five short cycles require ten. The prior wider supplied placement independently re-emitted all 906 suffix events, using 26, 29 and five times two sites. The prior selected membership again passed all 15,576 pair and triple checks and 118,405 quartets before the five-label cuts were applied.

The inherited menu regenerated 177,120 triple tests and 3,498,120 quartet tests, giving 16,011 strict triple rows, 192,410 strict quartet rows and 95 lifted quartet rows. The primary verified 209,143 original inequalities and signed Boolean bounds, encoded as 252,932 clauses on 21,625 variables. Its 9,207 proof additions culminated in the empty clause, with 42,592 deletion hints ignored safely. It used zero new members, zero new five-label cuts and zero simultaneous origin searches. [Primary receipt](../../results/work/W251/primary.json) · [Compact proof](../../results/work/W251/closure.rup)

| Length | Ceiling | Archived labels | Exact five-label covers |
| --- | ---: | --- | ---: |
| 35 | 16 | 6, 16, 19, 35, 40, 69, 77 | 21 |
| 35 | 16 | 15, 23, 46, 47, 50, 74 | 6 |
| 35 | 16 | 2, 32, 58, 76, 82 | 1 |
| 35 | 16 | 0, 2, 16, 47, 82 | 1 |
| 37 | 21 | 1, 3, 13, 51, 71, 80 | 6 |
| 37 | 21 | 1, 3, 5, 11, 29 | 1 |

Each of the 36 covers accounts for all injective anchored origin tuples, 1,113,024 at length 35 and 1,413,720 at length 37. The standalone checker used watched literals separately from the MiniSat replay and rejected three malformed or incomplete controls. Its reason trace reduced the proof to 7,762 additions using 26,263 base clauses. The slice replayed against both the full and sliced bases. The other five splits replayed with 6, 1, 7, 84 and 9 exact integer terminal contradictions, respectively. The two independent marginal proofs exclude ceilings at most 15. Any total of at most 47 sites could therefore be padded to one of the six tested ceiling triples. All six are excluded. [Floor audit](../../results/work/W251/floor_audit.json)

### Controls and seed ablation

The main controls checked 3,584 truth assignments to the cardinality encoding, 1,200 coupled memberships at two ceilings across five tiny schedules, and four supplied admissible placements. Each supplied placement re-emitted its physical glyphs and rejected a missing-read-site mutation. The first toy contains a clock-legal quartet-pass/five-fail member. The sharper coupled control at (5,2) had six quartet members. Six cuts excluded all six, with an independently checked terminal proof. At (6,2), 38 members passed the five-label projection and 36 admitted global origins. The canonical member needed seven sites on its length-7 cycle, and its first conflicting subset had six labels. [Main controls](../../results/work/W251/controls.json) · [Coupled follow-up](../../results/work/W251/tiny_gap.json)

The deletion order removed both stand-alone conflicts, the length-35 size-five block and the length-37 size-six block. The two retained length-35 blocks are `{6,16,19,35,40,69,77}` and `{15,23,46,47,50,74}`, each with capacity four. For each of these, there is a replayed disjoint quartet member when that block alone is omitted from the final basis. This certifies inclusion-minimality for the retained pair. [Ablation receipt](../../results/work/W251/ablation.json)

The independent weighted solver closed all 61 terminal leaves in 121 binary nodes and 339 LP calls. All leaves still gave exact contradictions after integer rescaling at scales from 1 through 128. The proof uses the same six seeds and includes cross-cycle terms. [Weighted proof receipt](../../results/work/W251/weighted.json) · [Weighted certificate](../../results/work/W251/weighted_proof.json)

The isolated marginal excluded every 35-label selection at ceiling 16 with just the two retained five-label blocks and the length-35 projection. Both proof checkers accepted all 8,211 additions after replaying 186,140 local premises. The resulting 17-site local floor holds regardless of which labels the other cycles would take, under the same suffix clock. This local result made the conditional joint one-sided arms unnecessary. [Marginal receipt](../../results/work/W251/attribution.json) · [Marginal proof](../../results/work/W251/marginal_35.rup)

The three local quartet comparisons finished in 52.873 aggregate CPU seconds. Quartets touching at least one of the 13 block labels suffice for the exclusion even with the lifted quartet rows removed. The other two arms supplied exact weakened-projection witnesses. Their first omitted conflicts have exact covers of all 35,904 anchored origin tuples. [Quartet comparisons](../../results/work/W251/quartet_scope.json) · [Touching-quartet proof](../../results/work/W251/marginal_touching.rup)

| Retained strict length-35 quartets | Rows | Checked outcome |
| --- | ---: | --- |
| None | 0 | Member survives. First omitted conflict is 0, 6, 14, 30 |
| Touching a block label | 115,989 | Excluded, 5,894 replayed additions |
| Disjoint from all block labels | 54,060 | Member survives. First omitted conflict is 2, 14, 35, 45 |

After clearing the generated files, `verify.py` rebuilt the pinned DIMACS inputs and rechecked all seven compact Boolean proofs and all 61 weighted leaves from the delivered files. This took 95.477 aggregate CPU seconds. Total use including the preflight reserve was under 633 CPU seconds. The 17 compact result files total 2,146,892 bytes, with a maximum of 334,044 bytes. [Clean replay receipt](../../results/work/W251/artifact_replay.json)

## Limits

The floor of 48 applies to a common reset, hold 66, the partition 2+2+2+2+2+35+37, the shared read-site support, and the specified first-eight suffix clock. A simultaneous placement must satisfy every projection row, so the checked projection exclusion rules out a physical placement. The toy with a six-label failure shows why passing a local sweep would have been weaker than a simultaneous witness. Other partitions, different reset or hold laws, the ninth suffix and a plaintext decoder remain open. Work closed before the hour target after certifying the allocation, isolating the local cause, locating the sufficient quartet rows and checking the complete artifact set. The next feasibility question requires a new support allocation.

## Next

- Test the five 48-site allocations from (10,17,21) through (10,21,17). The independent 17-site floors on the two long cycles remove the other ceilings. Estimated 60–90 minutes as a separate item.

WORK_SUMMARY id=W251 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=30
