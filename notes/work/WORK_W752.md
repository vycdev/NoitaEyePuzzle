# W752 — Can two small tables control the deal’s swap sequence? (Codex worker, GPT-6, 2026-12-14 14:47:28–15:50:35 UTC)

## Result

Two small tables cannot reproduce the panels at the start where W745 found a working pair rule.<br>
There, every individual cycle can balance by itself, but a set of 22 pair constraints cannot balance together.<br>
Across all 95,382 shared starts, independent checks ruled out **91,540**, including 40,113 new exclusions.<br>
**3,842 starts remain unresolved** after the search limits. No additive solution or plaintext was found, and the family remains open.

## Test as fixed before running

Tier 1 Boolean screen. All nine panels have been seen. The unexamined prediction is joint feasibility of additive counts on **some** common physical path. Earlier W700 shared arbitrary histories, W724 excluded a current-reader function, and [W745](WORK_W745.md) used 679 independent ordered pairs in one solution. Testing that solution alone cannot settle existence. Targeted searches of notes/IDEAS.md and data/research-map.json for W700, W724, W745, two readers, previous reader, reader costs, charged skips, swap tape, deal swaps and alternating cycles found no such decision. IDEAS 397d uses eight-swap actions. No language objective, inferred names, retained costs, reader sequences or text. No fitted recovery, gate, statistical discovery test or held-out claim.

* Reuse scripts/work/W745/prepare745.py with local paths. Check the 1,036 labels of data/derived/messages.json against data/derived/trigrams.csv in natural order, full D from results/work/W671/deck.json against the seed 234899046 shuffle (s ← 16807s mod 2147483647, j nearest i·s/2147483647, i descending 82 through 1), D[74..82], 66,5 and the 24/20 splits. Reproduce W700 histories and W724 pair eliminations. Require agreement with results/work/W745/{rebuild,split}.json for cells, totals, phase and order hashes. Independently recheck 51,427 rejections with the physical checker before credit.
* Common reset at D on each panel. Leave c1 or c3 external. Either preload the last external card at zero or leave D unchanged, then warm from the forward or reverse tape boundary by 0..367687 ticks. Carry the cursor and charge every tick, including self-swaps and skipped zero swaps. Use the same 37-slot bank 1+((lo−1+i·step) mod 82), i=0..36, lo=1..82, step=1..40. Thus 26,240 settings before phase. Read b, hold by swapping with zero, then spend (U[a]+V[b]) mod 83 ticks in 0..82 with a the previous physical reader, initially zero. Final advances unconstrained. There are 38+37 values with one common shift freedom.
* From 95,382 shared starts test the 43,955 left by the pair filter. Move block 24 phase 338790 first, then shortest contiguous intervals first, ties by block and low endpoint. Give all intervals a propagation pass before concentrating any remaining budget on hard branches, with the same priority order in successive passes. Stop on first verified existence. Limit to 200,000 cumulative binary splits per interval and 1,800 CPU seconds per implementation including the shared rebuild. Discard incomplete proof trees. Caps, unchecked decisions and discrepancies give UNKNOWN.
* Use W745's joint trie of preceding reader and unrolled arrival time. For a visit union alternative supports before narrowing, intersect global counts only for a forced pair. Propagate domains of potential differences between U and −V vertices by reverse and modular path sums, feeding new edge restrictions back to the trie. Test a selected supported path for zero alternating sums via graph potentials including repeated pairs. Split on inconsistent cycle edges or times, keeping both branches, even if a pair can go unused. A negative requires a full cover checked independently with physical time masks and independent modular propagation or exhaustive branches. A positive requires potentials on **all** used edges and two physical re-encodings from scratch in memory. Report only anonymous aggregate counts and public setting. Complete checked rejection gives NOTHING in this menu. A compatible rule or unresolved search gives UNCLEAR about attribution.
* Before new Eye decisions exhaust the four-card W745 two-panel four-visit grid with two readers, costs mod 4, both directions, nine phases. Compare individual phases and maximal contiguous history intervals with physical enumeration, check negative covers, truncate branching proofs as corruption controls. Plant 16 nine-panel packets (EN and FI Kalevala as in W745, seed 752, 116 visits each, both frames, preloads and directions) with wraps, zero and full counts. Check supplied paths survive and replay, and solve nine-event prefixes without costs. Test the reverse distinction on eight physical pair-compatible packets. Force three corners of a rectangle to zero by requiring a slot that leaves the bank immediately for a whole turn. Require another coordinate outside the bank at the fourth corner and entering on the next tick. Confirm the pair solution physically and require both additive checks to reject. No cost tables or texts written.

### Follow-up 1 — split the common timeline

Fixed after 546 intervals closed at the root and seven more closed in a 32-split cycle-edge pass. Keep the original question, budgets and proof standard. On the remaining 509 intervals, try splitting an arrival time at a gap or midpoint before resorting to the cycle edge. Score the two halves by how much they would remove from nearby time ranges, allowing arbitrary charges for this estimate. Use only actual joint propagation for pruning. The independent physical checker must apply the time thresholds directly to the corresponding prefix bits. Require fresh agreement with the exhaustive tiny grid and supplied full plants, including unsupplied prefixes and truncated cover tests. Count all attempted splits including abandoned trees. Compare the number of intervals closed with 32 time-first splits to the prior 32-split cap on these same intervals. Continue with larger passes in the original order while budget permits. No inference from exhaustion of a split budget.

The unrestricted time-first development version matched the full tiny grid but the first unsupplied nine-event prefix did not return a witness before the assertion (status not logged, 20,000 cuts or 8 CPU seconds, no credit). No Eye test of that version. Before retrying, limit time-first splitting to the first eight levels, then revert to the checked cycle method. Report any cap explicitly. Require all 16 short successes before using this version.

The eight-level version passed ten prefixes in order then capped on prefix packet index 10 at 20,000 splits. Before Eye use, add one restart after 512 splits reverting to cycle-only with the remaining budget. Drop the whole partial proof on restart. At a 32-split cap the restart cannot occur. Controls keep their original 20,000 budget, including the abandoned splits.

### Follow-up 2 — deeper time splits and reuse of physical checks

Fixed during the 32-split time-first pass after more than 100 additional intervals were checked. Use the same time heuristic at all depths up to a 512-cut restart, then cycle splits. Try 256 cuts per remaining interval in priority order. To avoid recomputing the physical masks from scratch at each leaf, permit reuse only of the independently derived parent masks, updating affected edges and repeating the independent pivot calculation. Match full-mask replay on the toy negatives, retain the truncated-tree controls, require all synthetic checks again, and charge any restart. No partial negative credit.

### Follow-up 3 — branching on reader changes

Fixed while the 256-split pass was in progress. Several intervals already hit its cap with peak depths over 20. Use the same proofs and objective. For still-open intervals try thresholds that separate alternative reader slots. Estimate the number of nearby visits with a narrower range or a unique slot on each side under 0..82 dilation. Give priority to changes in the set of possible readers and to narrowing near forced visits. Both branches remain necessary. Use the same 512-split restart for sparse synthetic controls. If comparing cuts, charge all trials. Optimize arithmetic for single cyclic intervals and process each pending difference once per queue wave. Use an independently implemented pivot sweep with unordered vertex pairs and explicit reverse domains. Before the new Eye pass check arithmetic against direct enumeration on tiny moduli and randomized 83 masks, the toy decisions and both toy cover checkers, and the same bilingual plants and rectangles. Try up to 512 time splits per remaining interval in priority order, subject to the original caps. This changes neither the table model nor the evidence required.

### Follow-up 4 — localize the obstruction at W745’s start

Fixed after both implementations rejected the W745 witness start without branching. Seek a short, checkable reason independent of any W745 assignment. With block 24 phase 338790 fixed, use physical masks alone to find the smallest common cap on emitted events per panel for which root additive propagation already fails. Check both sides of that boundary and the full panels with the interval solver. Greedily drop panels in natural order at the first failing cap while preserving the rejection. For full, boundary and reduced inputs inspect the physical pair domains **before** modular feedback. Count forced rectangles excluding zero by direct differences. If there is no such rectangle, test whether repeated path closure alone suffices. Where it does, reduce the nontrivial domains in lexicographic deletion order and recheck by modular closure. A greedy core is only sufficient. A propagation pass is not an existence proof. Cap this localization at 30 CPU seconds and store only aggregate diagnostics, lengths and panel IDs. No scope or split-budget change.

### Follow-up 5 — one cycle or interacting cycles

Fixed after all 75 initial four-edge comparisons at the W745 start passed individually, yet path closure failed on a reduced set of 22 non-full cells. For the full input at this one start traverse simple cycles of the physically derived initial graph of restricted pair counts. A missing edge is free and the sum on a path that has reached every residue can never shrink by adding another nonempty edge. Prune both. Count only cycles with a non-full final sum, once each, and test for missing zero. Repeat on the greedy core, also enumerating its cycles without sum pruning if small. Compare the signed sums with a direct scalar residue calculation on the core, with a ten-million path expansion cap per traversal and 20 CPU seconds combined. No claim about all individual cycles if capped. Test positive detection on forced inconsistent four- and six-edge cycles and a case with only a joint contradiction. Retain no cell assignments.

### Follow-up 6 — check the reduced obstruction without path closure

Fixed after 101 simple cycles passed individually on the 22-edge subset. Use a separate finite decision on its 15 vertices, anchoring one vertex at zero and pruning possible absolute residues against individual edges. Split a remaining vertex domain in two, validate any complete assignment against every retained domain in memory. Require infeasibility for the subset and feasibility after each of the 22 single deletions to call it inclusion-minimal. Check the same decision on small graphs against exhaustive assignments. Limit to 100,000 total binary splits across the 23 graph questions at this start and 20 CPU seconds. These are relaxed domain questions only. Single deletions could never establish physical existence. Do not retain the graph, any potential or any count.

### Follow-up 7 — test individual cycles across the complete root menu

Fixed during the 512-split pass. Apply the distinction from W745’s start to all 1,062 original intervals, with the physical implementation only, in priority order. Compare with the already recorded pass 0 statuses. First check whether the joint pair relaxation is already empty. Otherwise take all forced pair domains before additive feedback, count empty four-edge rectangles, scan simple cycles with the same full-sum pruning, and test the independent all-pivot closure once. Classify checked root failures by the earliest sufficient contradiction (joint pair, rectangle, longer cycle, interacting domains, or need for feedback to times). Require that a simple failure implies a matrix failure and that full iteration reproduces every baseline decision. Stop a cycle enumeration at 100,000 path expansions per interval, marking that diagnostic incomplete, and the whole attribution at 90 verifier CPU seconds. This is a descriptive breakdown of the original tests with no new exclusion credit.

### Follow-up 8 — search from physical time masks

Fixed during the 512-split pass. The independent physical implementation has more CPU budget left because it replays only complete proofs. Use that implementation to propose covers for still-unresolved intervals, in the same order, and require the interval implementation to check them. Use time cuts, scoring the possible shrinkage of charges at adjacent visits when their time ranges narrow. Give priority to alternatives that separate sets of readers or force tighter counts. Keep both halves. Physical supports still come from exact masks, moves and modular pivots. A positive requires the same potentials and forward checks. Require agreement with both the exhaustive tiny oracle and its negative covers, time cuts on the bilingual supplied paths, and rejection of the forced rectangles, before using this route. Cap at 1,536 splits per interval for this pass and the remaining per-implementation CPU and cumulative split budgets. If either side cannot finish, count only the earlier complete covers. No scope change.

## What was run

Reproduce the completed stages from the repository root with `bash scripts/work/W752/reproduce.sh` in a fresh generated directory. It uses Python 3.9.6 with `-B` and Apple clang++ 21.0.0, arm64, C++17, `-O3`, assertions enabled. No downloads or installations. The wrapper directs new receipts into ignored generated/work_W752/replay. The runs here were made in stages. CPU cutoffs can change how far a replay reaches. Earlier logs lack later instrumentation columns. The two failed development orders are documented above and do not enter any verdict. See [scripts](../../scripts/work/W752/), [coverage](../../results/work/W752/coverage.json), [controls](../../results/work/W752/controls.json), [obstruction](../../results/work/W752/obstruction.json) and [generated file hashes](../../results/work/W752/generated.tsv).

* `build.sh` redirects W724 intermediate paths. `rebuild.py` imports the W745 preparation, which cross-checks W671's deal, W700's eight history totals and W724's counts by block. The independent physical checker uses whole turns and slot permutations. The phase list and ordered intervals match W745's SHA-256 commitments before the single priority change.
* `sum.hpp` extends W745's `joint.hpp`. `timecut.hpp` and `readers.hpp` select partitions. `fastsum.hpp` specializes circular interval sums and skips duplicate pending updates. `audit.hpp` uses W745's `physical_check.hpp` with repeated all-pivot passes. `incremental.hpp` and `pivots.hpp` cache independent parent restrictions. `back.hpp` reverses the search and checking roles. `decide.cpp` uses W745's transmit and `forward.hpp` code. `run.py` checks the schedule and cumulative cuts. A potential witness would be re-encoded in native code and independently through W745's Python card-position replay via an anonymous pipe. `summarize.py` reconstructs the sets of (block, phase) from physical filter tags and checks exact disjoint coverage, priority, leaf counts, cumulative cuts and file sizes.
* `tiny.cpp`, `math.cpp`, `plants.py` and `controls.cpp` implement the controls. `core.cpp`, `graphs.hpp`, `cycles.cpp`, `minimal.cpp` and `roots.cpp` test which constraints suffice for the negative decisions.

### How the test works

Ignore tape motion temporarily and locate each requested glyph after earlier holds. Tape motion fixes slot zero, so warming that coordinate to the current tick gives the physical reader. Holding the card there has the same effect as holding it first and then applying the permutation. By induction the coordinates are fixed by the observed requests and the frame, even when the visits come from different panels. Each shared request prefix has one state (last reader, next arrival tick). All its continuations must work from that state. Terminal requests only need bank membership.

For parent times [l,h] and child times [i,j] at fixed readers a,b, the possible charges are [i−h,j−l] intersected with 0..82 and the allowed domain for (a,b). Each surviving run [f,g] supports parent times in [i−g,j−f] and child times in [l+f,h+g], clipped to their respective inputs. Union the supports before removing times. A visit can constrain a global charge only when every remaining alternative uses that pair. Time subtraction always uses unrolled ticks.

Let X be U on the left of the graph and −V on the right. Every nonterminal charge must equal X[a]−X[b] mod 83. For a fixed schedule, every cycle must sum to zero with alternating signs, including two uses of the same pair. Conversely, assign a zero potential at one vertex of each component and accumulate differences along a spanning tree. The cycle identities guarantee the remaining edges agree. Unvisited vertices can be set arbitrarily. This proves sufficiency **for one simultaneous choice of charges**. Choosing charges separately for each cycle is weaker.

For domains, intersect D[i,k] with D[i,j]+D[j,k] mod 83 and set D[k,i] to the negated reverse. If the two summand sizes exceed 83 in total, every residue occurs by pigeonhole. Feed reductions back to the time projections. An empty set is a contradiction. A nonempty fixed point can still be inconsistent. A proposed path that fails to close a cycle only suggests a split. The full proof must cover both halves of a charge domain or both sides of a time threshold. Even if a charge goes unused it still has a legal value in the total table. Each proof starts from the original interval. Discarded and capped trees earn no negative credit.

The physical route reconstructs the last-reader tracks from decks, with one bit per tick in each 82-tick turn. It intersects shifted masks for each departure, then propagates modular restrictions using a separate directed matrix. Physical and interval variables are matched by the whole request prefix for time cuts. Independent leaf contradictions may occur in different orders. The proof checks require both subtrees and no trailing proof data.

## Results

### Eye coverage

The menu has 9,648,133,120 nominal setting/phase combinations before pruning, with overlaps. Independent histories admitted 2,943,537 starts in 1,192 blocks. Shared histories admitted **95,382 in 198 blocks**. W724's pair relaxation rejected 51,036 in groups and 391 singly, independently checked in 2,562 physical sweeps. The remaining 43,955 formed 1,062 intervals of 1–179 phases in 116 blocks. All entered the new test, with block 24 phase 338790 first.

| Pass | Intervals tried | Split cap | Intervals excluded | Starts excluded here | Starts left |
|---|---:|---:|---:|---:|---:|
| Joint and additive propagation | 1,062 | 0 | 546 | 20,526 | 23,429 |
| Conflict cycle edges | 516 | 32 | 7 | 241 | 23,188 |
| Time cuts through depth eight | 509 | 32 | 235 | 10,046 | 13,142 |
| Deeper time cuts | 274 | 256 | 95 | 4,414 | 8,728 |
| Time cuts at reader changes | 174 | 512 | 58 | 2,566 | 6,162 |
| Physical search, interval verification | 121 | 1,536 | 43 | 2,320 | 3,842 |

All 78 surviving intervals reached the last pass's split cap. The [remaining intervals](../../results/work/W752/unresolved.csv) include their public settings and cumulative cuts. Every one of the [eight direction/frame/preload combinations](../../results/work/W752/cells.csv) still has unknown starts. No selected text exists to read. The decision searches made **304,455** binary splits in total, at most **2,368 per interval** including discarded trees. The 639 separate graph splits at the first start leave it below that maximum. Across the 984 newly excluded intervals, complete trees had **55,751 checked leaves** and the checker recorded 75,269,878 physical interval audits. The largest completed proof used 1,531 splits. No partially explored interval contributes to the exclusion count.

The fraction excluded is descriptive. Overlapping settings and phase multiplicities make it unsuitable as a probability of the proposal or a statistical signal.

### Why W745's start fails

The original compatible pair setting is reverse tape, c3, preload 5 into zero, lo 49, step 25, phase 338790. At that start both solvers reject the additive rule without a split. They agree on the initial physical pair domains. The first common length cap at which propagation rejects is **98 emitted events** after the external frame, using the whole panel when shorter. All smaller caps pass this propagation test. Greedy panel deletion at 98 leaves W1, E2, E3, W3, E4, W4 and E5 sufficient. Removing any further panel stops this particular rejection. For these seven, feedback into times is necessary for the recorded test. There is no claim of an actual solution at 97.

On all nine full panels, 130 restricted cells on 69 vertices remain after pair propagation. All 75 four-cell checks pass individually. So does **every single simple cycle**, considered in isolation. For enumeration, the smallest left vertex starts each cycle, and the two neighboring right vertices fix orientation. A path whose modular sum already fills all 83 residues stays full under addition of a nonempty domain. Thus both such paths and cycles using an unrestricted cell need no further check. Only two simple cycles had non-full final sums and both admitted zero. The full scan ended after 1,918 path visits, uncapped.

Yet all-pivot closure rejects. Greedy deletion leaves **22 cells on 15 vertices**. All 101 simple cycles there passed by direct residue enumeration, agreeing with the pruned scan. A separate search anchoring one vertex at zero and branching on absolute potentials rejected the joint graph in 15 splits. Each of the 22 one-edge deletions admitted potentials. All 23 decisions used 639 splits. This proves inclusion-minimality in the reduced graph, with no assertion about the smallest obstruction in the full graph. The graph domains already incorporate the original pair and timing constraints. Feasibility after dropping one cell would not certify a physical schedule.

### Which checks sufficed at the root

A separate physical sweep reproduced all 1,062 initial statuses. The first sufficient checks were distributed as follows. No counts below are added again to the pass totals.

| Test | Intervals | Starts |
|---|---:|---:|
| Joint pair propagation alone | 273 | 10,443 |
| One rectangle | 91 | 3,196 |
| One longer cycle after rectangles passed | 4 | 237 |
| Combined path restrictions with no individual failure | 37 | 1,002 |
| Alternating graph and time projections | 141 | 5,648 |
| Still open at root | 516 | 23,429 |

Nine supplementary cycle enumerations reached the path limit. None were needed to infer absence of an individual failure in the 37 combined cases. Across the menu the enumeration counts are incomplete. Root statuses themselves were checked independently of cycle enumeration.

### Controls

* The four-card oracle enumerated 4⁵ cost assignments, all 16 reader words per line, both directions, nine phases and all 81² pairs of coordinate words. All search orders matched 43,392 feasible cases among 118,098. W745 allowed 43,572, so the additive restriction removes 180 pair-compatible cases even here. Of 45,072 history passes, 1,680 failed. Among 13,756 additional maximal nonsingleton phase intervals, 13,738 had some solution, including 1,349 containing both outcomes. The remaining 18 needed full negative covers. Each order refused all 150 deliberately truncated branching proofs. Tiny arithmetic uses modulus four and does not assume primality.
* The expanded mask tests matched direct enumeration on 186,309 pairs, exhaustive for nonempty masks modulo 4 through 8 plus 100,000 seeded modulo-83 pairs. Synthetic bad rectangles and six-cycles were detected. A three-column example has pairwise overlapping possible row differences {0,1}, {1,2}, {0,2} with empty joint intersection. The absolute-potential decision matched all 1,000 random six-vertex tiny graphs against 4,096 assignments each, with 708 feasible.
* English and Finnish use data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase, collapsed nonletters to spaces, FI includes ÅÄÖ. Random(752) draws banks, windows and costs with W709's eight keyword orders. Two distinct current-reader entries force a zero and a full charge. Each packet starts just before a period boundary. All 16 full supplied paths survived, with 16,704 emitted events, 199 zero charges, 551 full turns and 144 period crossings. All 16 nine-event prefix cases per interval-search order produced an unsupplied witness verified by potentials and physical replay. Cycle-first used 31–147 splits per case. The time variants include 512-split restarts when needed. The reverse route checked supplied path branches on all full packets and confirmed unique times with costs supplied. Its short-prefix column is null. None of these is a full unsupplied language recovery test.
* Each of eight full-size negative packets contains four specially constructed prefixes, with legal pair continuations to 116 events on nine panels. For a slot e leaving the bank for 82 ticks, a second request for its coordinate forces a zero. The other prefixes use distinct a and s. Requiring e after a forces zero there too, so cells (0,e), (0,s) and (a,e) are all zero. The next requested coordinate after a,s is initially outside and enters at tick one, forcing a nonzero (a,s). The four cells violate the additive identity. Pair re-encoding passed on every packet. Both additive implementations rejected all eight.

### Runtime and accounting

All CPU times are process seconds. Reconstruction took 89.005, pair filtering 101.751 and physical pair checking 7.420. I charged reconstruction to both implementations. The first reconstruction process was interrupted before a receipt was written. Its last observed reading was 13.019 CPU seconds, and it had to be started again. I reserved 200 seconds per implementation for this unmeasured loss. The elapsed minutes in the summary include the interruption.

| Stage | Interval CPU | Physical CPU |
|---|---:|---:|
| Shared rebuild plus respective pair check | 190.756 | 96.425 |
| Root | 12.637 | 22.804 |
| Cycle cuts | 21.013 | 4.341 |
| Time cuts to depth eight | 34.095 | 49.951 |
| Deeper time cuts | 302.413 | 133.872 |
| Reader changes | 550.005 | 91.414 |
| Physical search, interval verification | 179.054 | 918.214 |
| All decision passes plus rebuild and pair checks | 1,289.972 | 1,317.021 |

The five completed control suites plus mask arithmetic took 77.613 native CPU seconds, obstruction localization and graph tests 3.060, and the separate root breakdown 52.8465 on the physical route. I counted the 77.613 and 3.060 against both routes conservatively. Decision passes use a 1,248-second envelope per implementation, leaving 552 for prior work, development misses, controls, diagnostics and the interruption within the 1,800 limit. Compilation and note preparation are separate. The 550-second ceiling in the reader-change pass stopped one interval at 120 cuts and left five untouched by that pass. Earlier complete tests on those intervals still stand. The last pass had 327 interval CPU seconds and 945 physical CPU seconds available and reached all 121 remaining intervals in priority order. I stopped at this completed pass after about an hour elapsed, with about 27 seconds left in the physical decision allowance. The per-interval caps used here were below the 200,000 ceiling. No claim of exhausting that ceiling.

CPU columns in the CSV logs are cumulative within each pass. The physical search reports its partial leaves even for a cap. Only rows with status `no` enter the checked leaf and exclusion totals. Timing, optional instrumentation and early development logs differ in a fresh replay. A time-boundary row can also change the number of intervals entering the next pass.

## Limits

The initial deal, charged tape with zero fixed, 37-slot bank menu, common phase, external frames, holds and reset are assumptions. No timing law outside this menu is excluded. No new statistical evidence about authorship is claimed. The 22-cell obstruction is specific to one start. Capped intervals remain UNKNOWN, even when many branches failed. No fitted recovery, readability test or planted-case recovery gate ran. No Eye plaintext, reader string, schedule or count table was retained.

## Next

* Use the small incompatible sets of restrictions to identify which arrival-time decisions matter. When the same obstruction is forced by fewer decisions than the full branch, check it once for all extensions. Test first on the remaining intervals with leaf-by-leaf independent replay. Estimated cost 60–90 minutes.

WORK_SUMMARY id=W752 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=63
