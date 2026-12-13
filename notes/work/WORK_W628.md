# W628 — Find the exact register cost of keeping signs live (Codex worker, GPT-6, 2026-12-13T21:31:48Z–2026-12-13T22:29:49Z UTC)

## Result

A single allocation shared across all nine panels needs **46 slots for bodies and 45 for payloads**.
The busiest individual panel needs only 28 and 27. The extra cost is 18 slots in either frame and stays positive after deleting any one panel.
All 99 matched shuffles also require extra slots in both frames. This rules out the local-capacity scheme without identifying a cipher.
At local capacity four selectable allocation tables are necessary and sufficient. Separately, a minimum of 22 body ranks or 23 payload ranks must be allowed to move.
The two minima cannot be reached together. No plaintext or key was sought.

## Test as fixed before running

Use Batch 31 E, cross-check JSON triangles with scripts/corpus.py and W536 physical replay against CSV (W536 also reads the public atlas for unused masks). Natural panel order, ascending full-body ranks. Remove raw 0, then separately keep or drop body clock 0. Take first through last inclusive within each panel, singleton included, reset between panels. Costs count occupied slots across observed ranks only. No holes. Compare peak simultaneous demand D against a single permanent rank-to-slot function. Its exact minimum is the chromatic number of the union of panel overlap graphs, since each overlapping pair needs distinct slots and those inequalities suffice. Sweep each panel for its optimum (reuse any free slot at each start, at most D needed). Solve both frames in full and with each of nine panels dropped, recomputing D. Give a clique and explicit coloring, independently replay events and lower witnesses. Where clique falls short use separately checked infeasibility of one fewer slot (exact Boolean cover constraints or equivalent). Report intervals at cap, never infer from failed search.

Decision per frame fixed in advance. Any verified lower bound above D refutes fixed reuse at local capacity. A coloring at D proves compatibility. Otherwise unknown. These are deterministic feasibility claims. Following W628's specific control rule, use 99 N packets for D and maximum clique only, paired frames per draw, no significance calls or surrogate coloring. Shuffle payloads independently in natural order, uniform rejection of adjacent repeats including join to fixed 66, seed Python Random by big-endian SHA256(W628|N|i), i=0..98. Report empirical ranges and inclusive counts for four descriptors. No structural anomaly claim or fitted search.

Validate both optimizers on exhaustive tiny interval unions versus direct partitions and subsets and 24 planted slot allocations with forced lower witnesses, SHA256 as above with arm plant and i=0..23. Any failed validation suspends affected conclusions until corrected and replayed. Prior targeted ledger/map searches (register allocation, live intervals, lifetimes, interval graph, chromatic number, return arcs) found deck-cover coloring (840-proof) and side-bit repeated-event inventory, distinct incompatibility relations. W550 counts consecutive return pairs on masked runs and W548 studies introductions. Neither optimizes this shared allocation.

### Follow-up 1 — How many shared tables suffice?

The full and one-deletion cases all exceed local capacity. Before inspecting smaller subsets, fix the next question. Allow a panel to select one table at its start, without moving any rank during that panel. For every nonempty subset of panels separately in each frame, bound the table cost by a clique and explicit allocation, close remaining gaps by exact search and independent Boolean checks. Target all 511 costs and the entire tradeoff between number of tables (1..9) and smallest attainable common hardware capacity, particularly the fewest tables at D. Enumerate partitions and independently check the optimum by subset cover. If some optima cap, propagate bounds and credit only coincident endpoints. Additional deterministic constraints only, no more null comparisons.

### Follow-up 2 — How many signs must change slots between panels?

A table for every panel is a generous relaxation. Instead keep capacity at full-frame D and let only r designated ranks choose a different slot at each panel boundary. Each present rank still occupies a single slot throughout its closed lifetime. Minimize r in each full frame. Any such plan gives a fixed allocation in D+r by assigning the variable ranks private slots, so r ≥ 18. Seek tighter lower bounds by bounding the number of ranks coverable with D independent classes and upper bounds by constructing shared classes with legal panel completions. Accept only directly checkable lower bounds and explicit tables verified by event replay. A gap remains an interval. No statistical calls or changed primary rule.

### Follow-up 3 — Value of an extra slot

Both local-capacity flexibility bounds now meet (22 movable ranks for bodies, 23 for payloads). Before testing intermediate capacities, extend the same minimization to every integer capacity from D to the fixed cost in both frames. For capacity C a legal upper witness at r also gives one at C+1 and r−1 when r>0 by giving one movable rank a private slot. Lower bounds come from the clique cost minus C, or independently checked integer schedule weights. Report exact values only at equality. Validate the schedule inequality and the tradeoff independently on small examples by brute force. No further data views, nulls or probabilistic inference.

### Follow-up 4 — Can the two minimum relaxations coexist?

Four selectable tables suffice at D. Separately, 22 body or 23 payload ranks changing between panels suffice at D. Fix both D and that minimum number of movable ranks. Minimize the number of tables simultaneously, testing 4 through 9. An upper witness must use exactly the same slot number for every occurrence of each rank in a table, including across member panels. Independently check all tables and fixed labels. For a lower bound, exhaust partitions and reject each only by proved subset cost, checked inequality or exhaustive proof. If searches cap report the surviving range. This joins the two relaxations without changing any earlier rule.

## What was run

Read-only verification uses `python3 -B scripts/work/W628/verify.py`. The calculations use Python 3.9.6 standard library and Apple clang++ 21 for auxiliary optimization. `sh scripts/work/W628/regenerate.sh` gives the generation sequence, compiled with C++17 and -O3. Verification needs only Python and the compact certificates. Run from repository root with `python3 -B scripts/work/W628/<script>.py`. All script names below refer to that directory. Outputs below are in `results/work/W628/`. Script timings are elapsed seconds on this worker, including concurrent work where applicable. The final read-only replay took 104.82 s. A first combined run imported W536’s similarly named module. Renaming the local module to `panel_union.py` and putting W628 first in the import path fixed this. The shell recipe assembles the individual generation commands, which were run in stages. The recipe itself was syntax-checked, not timed end to end.

* `main.py` constructs intervals by first/last index. A second implementation starts a rank on first sight, decrements outstanding multiplicity, and frees the slot only **after** processing the last occurrence. The two agree on every edge and earliest peak. The same event code checks the emitted tables. An initial exploratory clique traversal used the wrong side of the ordering and returned cliques smaller than a single-panel peak. I corrected the candidate mask, discarded those provisional bounds and reran with independent checks throughout.
* `solve.py` took 2.32 s for the 20 cases in `allocations.json`. Bitset clique search prunes using a greedy coloring of the remaining vertices. A second recursion solves maximum independent set in the complement by including isolated vertices and leaves, then branching on a high-degree vertex. Colorings start with distinct clique slots, then greedy saturation and, if necessary, backtracking in order of fewest allowed slots, breaking ties by degree. Only one representative empty slot needs trying. The main 500,000-node cap never binds.
* `audit.py` took 24.94 s including validations, recorded in `checks.json`. For a lower bound beyond clique, name the slots by clique members, create a Boolean variable per remaining legal rank/slot, require at least one choice per rank and forbid overlapping ranks sharing any choice. Multiple selections can be reduced to one. For each of the four gaps unit propagation alone proves infeasibility and a separate clause scan checks the contradiction.
* `controls.py` took 12.27 s. `N.json` rows are draw order, columns body D, body clique, payload D, payload clique. Every draw passed histogram, adjacency, graph and independent maximum checks.

## Results

The two full graphs have 3,002 and 2,991 edges of 3,403. The payload maximum clique of 45 extends to the body clique by adding 66. Each pair in a clique conflicts somewhere, even though no panel has them all live at once. The saved groups in each allocation are slot lists of ascending-chart rank IDs. For a quick check, compare every clique pair for an overlap in at least one panel and every within-group pair for disjointness in every panel. This verifies both bounds without rerunning the optimization.

| Panel | Body peak @ first clock | Payload peak @ first body clock | Body without panel D / clique / slots | Payload without panel D / clique / slots |
|---|---:|---:|---:|---:|
| All retained | 28 @ W3 45 | 27 @ W3 45 | 28 / 46 / 46 | 27 / 45 / 45 |
| E1 | 18 @ 60 | 18 @ 60 | 28 / 43 / 44 | 27 / 42 / 43 |
| W1 | 18 @ 34 | 18 @ 34 | 28 / 46 / 46 | 27 / 45 / 45 |
| E2 | 21 @ 39 | 21 @ 39 | 28 / 44 / 44 | 27 / 43 / 43 |
| W2 | 18 @ 36 | 17 @ 36 | 28 / 44 / 44 | 27 / 43 / 43 |
| E3 | 26 @ 82 | 26 @ 82 | 28 / 41 / 41 | 27 / 40 / 40 |
| W3 | 28 @ 45 | 27 @ 45 | 26 / 40 / 41 | 26 / 39 / 40 |
| E4 | 24 @ 59 | 23 @ 59 | 28 / 43 / 43 | 27 / 42 / 42 |
| W4 | 24 @ 55 | 24 @ 55 | 28 / 44 / 44 | 27 / 43 / 43 |
| E5 | 24 @ 60 | 23 @ 60 | 28 / 45 / 45 | 27 / 44 / 44 |

Peak clocks above are always body clocks. Add 1 to payload indices in the JSON. Removing E3 or W3 saves five slots, the largest decrease. Removing W1 saves none. No one panel accounts for the excess.

Validation used all 7,260 unordered pairs with replacement from 120 nonempty words of lengths 1–4 over three symbols, including doubles. Also checked all 1,024 labeled simple graphs on five vertices encoded by singleton panels and one ABA panel per edge. Direct subset and partition enumeration matched every optimum, including 12 five-vertex graphs with a strict coloring gap. All 24 plants passed at capacities 3 through 26. Each uses three ranks per slot, nine panels and three successive waves per panel, each wave visiting one rank per slot twice in shuffled orders. The middle of a wave forces the planted capacity. These validate assignment cost, with no requirement to reproduce the planted slot names.

| Descriptor | Eye | N min / median / max | N ≤ Eye | N ≥ Eye |
|---|---:|---:|---:|---:|
| Body D | 28 | 25 / 29 / 35 | 34 | 84 |
| Body clique | 46 | 43 / 50 / 55 | 11 | 95 |
| Payload D | 27 | 25 / 29 / 34 | 20 | 90 |
| Payload clique | 45 | 43 / 49 / 55 | 5 | 97 |

All 99 controls in each frame also force an excess by clique alone. The fixed-capacity failure is therefore a restriction on storage models with little diagnostic value for identifying the cipher.

### Follow-up 1 results

All 1,022 subset costs are exact. Each JSON key is a decimal bit mask with bit 0 for E1 through bit 8 for E5. In `body_exact.json` and `payload_exact.json`, `costs` stores the rank groups, clique, exact lower bound and extra proof when needed. `front` stores minimum capacity, one partition as masks, and the number of optimal unlabeled partitions for each table count.

| Tables | Body slots | Payload slots | Optimal partitions body / payload |
|---:|---:|---:|---:|
| 1 | 46 | 45 | 1 / 1 |
| 2 | 33 | 32 | 8 / 6 |
| 3 | 29 | 28 | 3 / 2 |
| 4 | 28 | 27 | 64 / 58 |
| 5 | 28 | 27 | 450 / 441 |
| 6 | 28 | 27 | 512 / 510 |
| 7 | 28 | 27 | 183 / 183 |
| 8 | 28 | 27 | 24 / 24 |
| 9 | 28 | 27 | 1 / 1 |

An optimal four-table partition works for both frames. Group E1, W2, E3 together (25), W1, E4, E5 together (322), E2 and W4 together (132), and W3 alone (32). Extra ranks absent from a group can be assigned arbitrarily. Any scheme using one table per panel induces a partition by selected table. Conversely each partition can use the largest group cost as its capacity. `frontier.py` enumerates all 21,147 partitions, then checks each threshold and one below by growing unions of feasible subsets. Overlap in a cover is harmless because deleting panels never increases cost.

For 396 body and 389 payload cases, the saved cliques and allocations suffice. Another 115 and 120, respectively, use Boolean proofs. `sat.py` learns clauses, each rechecked by assuming its negation and scanning earlier clauses for forced literals to contradiction. The last lemma is the empty clause. Two payload masks use integer weights instead. For 388 and 390 a legal slot carries at most 1 unit and total rank weight is 26½ and 27⅑, respectively. `recheck.py` enumerates every independent subset of the positive support to verify those bounds. Payload 385 obtained a 25-slot witness from the fractional solver. No floating-point optimizer result is accepted without exact replay.

Generation order was `subsets.py`, `improve.py`, `sat.py`, `branch.py` with compiled `lp.cpp`, then `close.py`. The two frame sweeps of the first script took 37 and 36 s. The pilot plain backtracker and long Boolean run were interrupted in favor of bounded passes. A 5,000-node search, short randomized attempts (12 × 150 nodes per tested cost), and 500 learned clauses per SAT call left one body and four payload cases. Reordering clique anchors (body mask 417), 2,500 clauses (payload 417), and the independent-set relaxation above closed all five. Final assembly took 13.47 and 10.14 s. Independent replay of the saved proofs, events and frontiers took 18.37 and 16.71 s.

### Follow-ups 2 and 3 results

At local capacity, **61 body ranks or 60 payload ranks can stay fixed**. Thus 22 or 23, respectively, must be allowed to move. They need only change at panel boundaries. These minima concern distinct rank names, regardless of how many times a name moves.

| Slots C | Minimum movable ranks, bodies | Minimum movable ranks, payloads |
|---:|---:|---:|
| 27 | impossible even locally | 23 |
| 28 | 22 | 20 |
| 29 | 19 | 17 |
| 30 | 17 | 16 |
| 31 | 15 | 14 |
| 32 through 45 | 46 − C | 45 − C |
| 46 or more | 0 | 0 |

A concrete consequence is that the first extra slot saves three movable names in either frame. By 31 slots the simple private-slot argument is sharp.

**Lower proof.** Assign a nonnegative integer charge to selected rank lifetimes on individual panels. Give each rank a further nonnegative penalty p and choose a unit size B. A slot earns all lifetime charges placed in it plus B−p for each globally fixed rank in it. For each independent subset S of the global conflict graph (including empty), the slot must hold its fixed ranks on every panel where present. Delete all lifetimes conflicting with those ranks. Add the maximum compatible charge among the remaining nonfixed candidates, independently on each panel. Maximizing over S bounds any one slot by H. The slot computation may allow a rank fixed elsewhere to be treated as movable, which can only raise H.

Write T for the sum of all lifetime charges plus the sum of B−p over all 83 ranks. With r movable ranks, total earnings are T−Br plus the penalties on the movable ranks. Therefore r ≥ ceil((T−CH)/B). The following are the exact triples (T−CH, B, H) in order of increasing capacity through 31.

* Bodies at 28–31 give (44,2,19), (113,6,15), (117,7,12), (45,3,5).
* Payloads at 27–31 give (23,1,3), (20,1,3), (17,1,3), (31,2,3), (28,2,3).

`price.cpp` uses column generation to propose weights for this bound, scoring optional positions by weighted interval scheduling. `bound.py` checks integer proposals by enumerating independent subsets and recursively including/excluding the next optional rank. `check_curve.py` independently builds the fixed subsets from maximal independent sets, sorts and deduplicates them and rechecks every slot maximum by end-time dynamic programming. Its initial set-count assertion caught duplicate subset orders from different maximal sets. Canonicalizing these tuples restored agreement without changing any optimum. The verifier reduces proposal weights to small rational numbers before both exact checks. The `*_strong.json` files are for local capacity and `*_plusj.json` for j extra slots. Floating-point convergence is unnecessary for any claim.

**Upper proof.** The `*_flex.json` and `*_atj.json` files store fixed slots and exceptions by panel. `verify_flex.py` checks both start/end replay and simultaneous membership in the prefix and suffix including the current position. It verifies that every exceptional rank really uses different slots. The curve check constructs the larger plans by adding private slots one at a time. Every one of the 38 capacities through the respective fixed costs passes. `tiny_trade.py` compares direct independent panel allocations with fixed-subset partitions, and compares slot scores with exhaustive schedules on 780 unordered pairs of words of length 1–3 over three signs and a three-panel triangle. All 1,808 capacity cases agree. The small test initially stopped on a nine-panel length assertion, now parameterized by packet length.

Search started with randomized clique assignments and local changes, including swaps of two slot names on connected components preserving fixed equalities. These found upper bounds only. For the final plans, `tight.py` adds a unit charge to each live rank at every W3 peak (adds the same constant per slot, since every slot is busy). At equality every slot must attain H and every positive-penalty rank must be fixed. Only E3 and W3 have nonzero lifetime charges here. Enumerating possible fixed sets with their charged occupants leaves 2,532 and 3,795 choices for a slot. `cover.cpp` selects disjoint choices and completes all remaining ranks independently per panel. Body search found the certificate in 2,720,578 calls (13.47 s), payload in 4,082,401 (14.68 s), using the body groups for ordering. Intermediate capacities also permit slack and use the facts that a slot meets any clique at most once and a changing rank can take a private slot. `extended.cpp` tracks these budgets. Search failures throughout are uncredited. The lower proofs use no search-exhaustion claims.

### Follow-up 4 results

**The separate minima cannot be attained together.** At local capacity a four-table scheme must move more than the minimum number of ranks. This is a joint restriction, separate from the exact curves above.

At the minimum r, the integer weight bound is tight in both frames. All ranks with a positive penalty must be fixed. Add one charge to every rank at each of seven W3 peak clocks. This raises each slot ceiling by seven and preserves equality because each slot must be occupied at each peak. For each slot enumerate its fixed ranks and the charged E3 and W3 occupants that attain the ceiling. An independent enumerator builds the same sets by listing compatible charged subsets before combining them with fixed sets.

To test a group of panels on a common table, join all their conflict edges. Ranks assigned to a slot in any panel must now be compatible throughout the group. Every choice for a slot must still be one of the enumerated rows. Assign signed integer weights to fixed rank membership, charged E3/W3 occupancy and selected extra occurrences in the grouped tables. For a rank whose fixed status is optional, its fixed-membership weight must be nonpositive, so counting it once in the target gives a lower bound even if omitted. All required memberships and selected occurrences count exactly once. For every candidate row find the largest possible extra weight of an independent set in each grouped graph, respecting pinned assignments. If the total required weight exceeds D times the best single-slot weight, the proposed sharing is impossible. The same proof excludes any coarser partition still sharing each of those groups. It does not require the groups to have different tables.

`joint_lp.cpp` suggests weights by column generation. `joint_check.py` checks the inequalities using integer arithmetic, and filters all partitions both by their known subset costs and by the new incompatibilities. `local.cpp` searches for a layout by replacing slot groups and completing unassigned ranks separately on the induced graphs. Its failure to fit a layout earns no exclusion. The compact witnesses and weights are in `body_joint.json` and `payload_joint.json`. Both upper plans pass the original panel event replay and an explicit common-slot check on the grouped panels.

| Frame at minimum r | Four-table survivors | Five-table survivors | Six-table survivors | Smallest certified plan |
|---|---:|---:|---:|---|
| Bodies | 0 / 64 | 0 / 450 | 48 / 512 | 7 tables |
| Payloads | 0 / 58 | 2 / 441 | 75 / 510 | 7 tables |

Denominators are partitions that meet D when moves are unrestricted. Survivors have passed only necessary conditions. The 22 body and 21 payload inequalities were checked by two routes, recursive independent-set optimization and maximal independent sets of the positive support (`joint_dual.py`). The body witness shares E1 with W1 and W2 with W4. The payload witness shares E1 with W2 and W1 with E2. Each remaining panel gets its own table.

Single-group screens and combinations up to four groups used a 100,000-pivot ceiling per proposed inequality. Combination runs took about 51 s for bodies and 671 s for payloads. The two remaining payload partitions (masks 65/18/260/136/32 and 129/18/260/72/32) each capped at 350,000 pivots when all five groups were included, after 105 and 116 s. Both remain UNKNOWN. The seven-table layouts used 60,000 local proposals for bodies and 30,000 plus 90,000 for payloads. Each layout evaluation allowed 160 list-coloring nodes per group, with no exclusion credit for failure. Separate searches on promising six-table groups used up to 800,000 proposals per start.

The final six-table sweep (`all_six.py`) used 60,000 proposals per surviving partition with a seven-table layout as the starting point. All 48 body and 75 payload cases missed in that budget (7,380,000 proposals, 242.39 s in the native searches). This supplies no further lower bound. Independent recomputation of every grouped inequality by `joint_dual.py` matched the signed integer margins.

## Limits

The verdict NOTHING refers to the prediction of no cross-panel penalty. The fixed scheme fails at local capacity in both frames. This verdict covers exactly the closed first-to-last lifetime rule with one persistent slot per observed sign and no overlap allowed in a slot. It does not exclude recomputation, splitting lifetimes, resetting inside a panel, or using more storage. A working table proves capacity only. It gives no evidence that the game uses the table or even has a sign register. All nine panels were already public. The 99 controls give no corrected discovery claim, and the synthetic validations are graph checks only. No fitted key, plaintext trial, recovery gate, or reading was attempted.

The joint minimum remains bounded at **6–7 tables for bodies and 5–7 for payloads**. This uncertainty only concerns the extra requirement of attaining both local capacity and minimum movable rank count. The requested fixed optima and all deletion costs are closed.

## Next

* For the two surviving five-table payload partitions, branch on which ranks stay fixed, carrying the integer slot inequalities into each branch. Budget about 90 CPU minutes for a first proof attempt.
* For six tables, solve the remaining grouped assignment problems with a shared pool of exact slot choices and conflict clauses from failed completions. Budget 2–4 CPU hours for 123 partitions, with open cases retained individually.

WORK_SUMMARY id=W628 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
