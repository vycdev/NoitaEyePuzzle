# W653 — Decide how many stacks or queues can carry the returns (Codex worker, GPT-6, 2026-12-14T02:38:17Z–2026-12-14T03:29:32Z UTC)

## Result
With one fixed device per sign, bodies and payloads both require exactly **19 stacks or 19 queues**.
Mixing types lowers the minima to **17 for bodies, 16 for payloads and 6 for intact M spans**.
Two stacks plus two queues fail even on ten returns in W3, with a contradiction at just two instants.
Six devices are ordinary under matched shuffling (lower tail .898). The bounds apply to these storage rules and do not identify a cipher.
No plaintext or key was sought.

## Test as fixed before running

Use Batch 32 E via W536 screen.load and replay.physical with scripts/corpus.py, messages.json, trigrams.csv and the 18-pair ATLAS.json. Drop raw zero, rank ascending, clock 0 = 66, natural E1,W1,E2,W2,E3,W3,E4,W4,E5. Separately test whole bodies, payloads (drop clock 0 too), and all maximal intact M runs (exclude clocks [0,24) and both legs of every atlas pair). Reset devices per sequence, never link across cuts. One common assignment of signs to unbounded devices per frame. A singleton sends nothing. Every other occurrence ends the preceding arc if any before starting the next arc if any.

For each of three frames pool unordered distinct-sign conflicts on consecutive returns with strict endpoints, ABAB forbids a shared stack, ABBA a shared queue. Test pure minima with maximum clique lower bounds and DSATUR search, independently check one below by Boolean SAT (even if a clique settles it). Decide two stacks plus two queues with typed inequalities and separate check. Rebuild conflicts by active events and replay every claimed routing with actual push and pop operations. Record witnesses and contradictions surviving M. Cap each proof at 600 CPU seconds. A minimum requires both bounds, an impossibility requires proof, a witness proves only compatibility, unresolved bounds or failed checks leave affected decisions UNKNOWN. This nine-decision family test is deterministic. No population inference, anomaly selection, key fit or plaintext trial.

Compare with exhaustive device simulation on 256 tiny random trace packets (1–3 sequences, lengths 1–12, alphabet 1–5, doubles allowed, Python Random seeded per packet with big-endian SHA256(W653|tiny|i), i=0..255). Include pure minima and mixed 2+2, plus smaller mixed settings 1+1, 1+2 and 2+1. Check individual assignments too. Targeted IDEAS and research-map grep for stacks with queues, chromatic number and DSATUR found other graphs (840-proof deck cover and side-bit inventory). W550 counts masked arc pairs, W642 compares stack depths, W628 allocates inclusive intervals even to singletons. Reuse W628 clique and SAT routines on the new graphs. None of these checks persistent typed routing.

### Follow-up A — Exact tradeoff between stacks and queues

The 2+2 rejection leaves open the smallest viable mixed machine. Freeze all splits in the rectangles [0,pure stack minimum] × [0,pure queue minimum] on all three original frames. Use monotonicity (extra unused devices harmless), maximum clique in the intersection for a type-independent lower bound, and exhaustive typed search on boundary cells. Give the least total, every attaining split, and minimum queue count by stack count if proved. Require a simulated witness for each minimal feasible split and independently checked exhaustive search or clique for each maximal infeasible split. At a 600 CPU second cap per proof retain intervals. Validate on all splits up to the sign count in random tiny traces, including explicit five-sign both-conflict and mixed-only controls as all random primary 2+2 cases passed. No statistical claim.

### Follow-up B — Locate the obstruction and measure the cost of persistence

Fix the same three frames. Recompute the entire pure and mixed boundary per panel (M also per nonempty intact span) allowing a different table at each reset. Determine the common hardware splits that work with such resets. For 2+2, find all inclusion-minimal failing panel subsets by monotonicity and two independent searches. For M additionally find a smallest subset of signs certifying failure of 2+2 and a shortest contiguous intact interval failing alone if one exists. Prove minimality by exhaustive smaller subsets after removing vertices with stack degree <2 AND queue degree <2 (more generally, either type degree <2 permits greedy reinsertion), or give only upper bounds if capped. Compare the certificate to direct exhaustive device simulation for small cores. Reuse 600 CPU seconds per proof and require simulated routes and independently checked negatives.

### Follow-up C — Does the failure require persistent routes at all?

Allow a new device on every push, including immediately after a pop of the same sign. No migrations while open. Rebuild both graphs on individual arcs per reset, now ignoring sign identity. Exhaust the mixed frontier per sequence, intersect feasible regions to obtain common hardware for all panels. As a second route, test all cuts as induced subinstances on live arcs (ordered by opening with closing order a permutation). Determine whether a single instant already certifies the hardware lower bound or whether duration matters, in particular at 2+2. Verify by direct simulation with tagged pushes, independent partition search for maximal infeasible points, and independent permutation checks (longest ascending and descending subsequences give pure cut costs). Compare on tiny random traces to direct enumeration. Same per-proof cap and no statistical selection.

Follow-up C implementation addendum before alternative search. Generic partition search slows on E3. For arc-only graphs also branch on a (q+1)-deep nest. Some member must go to a stack. Once remaining nesting depth is at most q, its depth levels give queues. Independently scan pushes in start order, branching over all compatible stacks and the eligible queue with largest last end (exchange with any smaller eligible tail leaves at least as much room for future pushes). Keep previous controls and decision rule. No extending a capped proof.

### Follow-up D — Would a small mixed machine be detectable?

The deterministic M minimum of six is already exposed. Before drawing surrogates, freeze a separate one-statistic sensitivity check. T is the least total over all pure and mixed splits on intact spans, one pooled table. Use inclusive lower plus-one tails at .05 (Holm menu one) against 999 M draws preserving all panel inventories, fixed cells and no doubles including joins, via W606 rejection sampling. A low cost is the prediction. Repeat full optimization with early stopping only by monotonicity and independently check the deciding bounds. Seed Python Random by big-endian SHA256(W653|arm|i), i zero based. Assess calibration on 24 positive and 24 independent negative M starts each with 199 independent M draws under the identical rule. Use arms pos, neg, edit, pos0-M … pos23-M, neg0-M … neg23-M, eye-M. For each positive use a random fixed balanced 2+2 assignment, then up to 10,000 within-panel free transpositions targeting endpoints of offending arcs. Accept only legal no-double moves that do not increase the count of type violations, occasionally moving on a plateau. Require all 24 plants legal, ≥18 calls on positives and ≤2 on negatives, else leave sensitivity UNCLEAR. A calibrated miss supplies no evidence for unusually small cost. An exceedance would remain exploratory due to the already known optimum. This does not revise any feasibility rule.

### Follow-up E — How deep must those devices be?

An unbounded device count omits the amount stored in each lane. Keep one persistent assignment per frame. Minimize uniform depth at both pure optima and **every** split attaining the mixed minimum. For depth one compute the exact minimum independent of type (the union conflict graph), and for depth two find the least total and all optimal splits. Test only feasible unlimited splits at those totals. Peak outstanding arcs after pop then push gives a necessary total capacity. A shared device of capacity d additionally forbids monochromatic (d+1)-subsets of simultaneous arcs. Compare exhaustive typed domain search using this constraint to an independent partition search with literal live-set capacities. Validate tiny bounded traces by direct simulation, and replay every credited assignment with depth checks. Require two independently established bounds, retain intervals on caps. Same 600 CPU seconds per proof.

### Follow-up F — Can two instants already contradict 2+2?

C finds W3 intact fails even per arc although every cut alone passes. Pool constraints only on the arcs simultaneously live at selected post-event cuts, retaining the device of each individual arc across cuts. Minimize number of cuts by increasing cardinality on maximal live sets, enumerate all tied minimal cut sets there. On a smallest example, compare projections of every legal 2+2 partition at each cut onto their common arcs (if two suffice). Seek a smallest contradictory arc subset on that example, by exact branching on deletions or increasing subsets. Check the obstruction by two searches and direct replay of forced choices, and give explicit deletion witnesses. Also determine minimum number of global reassignment opportunities needed to permit the complete W3 timeline by partitioning the ordered cuts into feasible contiguous blocks with independent assignments. This last relaxation permits arbitrary instantaneous repacking. Same 600 CPU seconds per proof, no extra significance tests.

### Follow-up G — Robustness to omitted signs

Give 2+2 its best case if some ranks are filler that never need storing. Delete all arcs of each exempt sign, preserving every other endpoint and order. Maximize the number of retained signs in each of the same three frames (including idle signs), one common assignment. A clique on pairs (sign, device) with no repeated sign and no matched-type conflicts is precisely a routable subset. Bound via clique coloring and independent branch search over independent sets or a second clique proof, verify optimum routes on the projected traces, compare tiny cases to exhaustive simulation including omission. Cap each proof at 600 CPU seconds and report certified intervals on incomplete proofs. This is a robustness bound only, with no claim that any sign is filler.

### Follow-up H — Why does including the head cost a device?

Only the initial rank-66 return in each panel differs between the two unmasked frames. Hold the unique 16-device payload split (8+8). Examine all 512 subsets of those nine arcs reinstated under the original common rank table. Use monotonicity, verify every inclusion-minimal failure separately, simulate every maximal passing subset and identify the fewest heads to omit. Also restore all nine with a distinct common device choice for the initial returns of 66 (the later 66 returns still share the ordinary 66 assignment), and, if necessary, with nine independent initial choices. Test by tagging only the initial arcs in the event stream and checking the corresponding graph construction. No changes to the successor of any other sign. Same 600 CPU seconds per proof and no inference about which frame is intended.

### Follow-up H2 — How many exceptional opening choices?

A common extra opening label fails and nine free choices work. Freeze the cost as the number of distinct devices **in addition to** the ordinary 66 lane needed for the nine first pushes. Start with one common exception on the complements of H's feasible ordinary masks, in decreasing number of ordinary heads then mask order. If one fails, try two and higher as needed, enumerating canonical partitions of exceptions into nonempty groups. Stop at the first witness at the lowest cost, without counting or choosing among ties. Independent search for every necessary rejected lower cost, literal replay, same per-proof cap. This tests only the 8+8 split.

### Follow-up I — Is 66 special for the 8+8 relaxation?

One extra lane choice for rank 66 already suffices with the first arcs of four panels redirected. At the same body 8+8 setting in turn allow each one of the 83 ranks to switch freely between two fixed devices on different pushes. Every other rank is still persistent, every pop uses the corresponding push device. First omit that rank's arcs entirely to get a necessary test. On survivors test SS, SQ, QQ options until a witness, or exhaustion of all three. No optimization of the number of switches. An option is blocked on an arc when a sign with a matching conflict is assigned there. For each arc prohibit every pair of assignments blocking both options. The ordinary nonexceptional graph still applies. Independent partition search with the exception's arcs assigned explicitly or equivalent domain propagation for negative bounds. Compare to exhaustive simulation on tiny synthetic examples. Same per-proof cap. This tests whether the benefit requires that particular sign, not a directional statistical test.

### Follow-up J — Minimum total cells with unequal depths

The uniform-depth results leave a narrower physical storage question. Allow arbitrary counts of stacks and queues with separate nonnegative integer depths and minimize **sum of depths** under one fixed table. Every occupied device costs its largest simultaneous load. The lower bound is the busiest cut, with additional bounds allowed from nonnegative sign prices whose sum in every legal one-device class is at most that class's peak. Verify any price bound by exhaustive independent-set enumeration. Seek matching witnesses with assignment search or set cover. Verify by direct lane lengths, independent live sets and exhaustive tiny controls. Retain the proven interval at 600 CPU seconds per proof. No secondary optimality claim about the number of devices at that cost.

### Follow-up K — Storage at the minimum device count

J proves the least total cells, allowing extra devices. Now fix the **least count of devices** (17 bodies, 16 payloads, 6 M) and minimize sum of individual peak loads, all minimum splits included. Enumerate typed partitions with incremental occupancy and independent bound checks, verify every improving witness by replay. Lower bounds may charge a fixed nonnegative price per allowed device in the class inequality from J, subtracting the charge for all devices at the end. Exhaust tiny problems against simulation. Same 600 CPU seconds per proof, report intervals for gaps. No widening the device counts.

### Follow-up L — Fewest devices at the minimum cell count

Complete the reverse question to K. At the now-proved total cell minima (30, 30, 17), minimize lane count. Use J's price method with a nonnegative per-cell charge λ, bounding each possible class of depth h by 1+λh. Subtract λ times the total cells from the sum of prices and round the lane bound upward. Alternatively enumerate partitions of the positive-price signs using the residual budget and add the zero-price signs. For M, test ascending counts above six with the incremental capacity search, requiring the independently verified certificate for every smaller count. A first packing at a certified bound suffices. Replay as in J and K, check all price inequalities independently, same 600 CPU seconds per proof. Leave intermediate tradeoffs open.

### Follow-up F2 — Check the two-cut proof without device labels

For the selected ten-arc W3 core only, forget individual device identities. Check all binary stack/queue type assignments separately at each cut. A stack type cannot contain three increasing closing times in opening order. A queue type cannot contain three decreasing ones. Compare the projected types of ranks 42,9,67 and test the stronger relaxation that each arc retains only its type between these two instants. Directly verify the premises of a short contradiction by comparing closing times. No additional statistical test.

## What was run

From the repository root with the installed Python 3.9.6 and Apple clang++ 21, run the following. All scripts and compact receipts are under `scripts/work/W653/` and `results/work/W653/`. Build products use `generated/work_W653/`. No key estimation or text selection.

```sh
D=scripts/work/W653
sh "$D/run.sh" build
sh "$D/run.sh" A
sh "$D/run.sh" B
python3 -B "$D/twocuts.py"
python3 -B "$D/verify.py"
```

The primary program is `routes.py`. Follow-up A uses `boundary.py` and `front.py` for the two native passes. Follow-up B uses `local.py` and `core.py` with `core.cpp`. Follow-up C uses `arcs.py` and `geometry.py`. The two shell batches group jobs by dependency and can run concurrently after build. To compare a second execution, set `W653_REPLAY=1` for batches A and B only and run `verify.py --compare` afterward. The replay writes to `generated/work_W653/reproduction/`. Compact results are JSON. Ranks, panel indices, device indices and body clocks start at zero. Device indices below the stack count are stacks. Bit zero of a panel mask means E1.

All random arms use the indicated SHA256 convention. Primary DSATUR fixes the clique to distinct devices in pure problems. In both pure and mixed search, only the first unused device of each interchangeable type need be opened. SAT uses one positive clause per sign plus pairwise negative clauses per matched device, naming the first devices by clique order in pure tests only. Extra selected devices can simply be dropped, so at-most-one clauses are unnecessary. W628 sat.cdcl learns conflict clauses and sat.rup rechecks unsatisfiability by unit propagation. An early tiny-case assertion caught an interaction between precolored singleton domains and unused-color symmetry. Assigning the whole clique before branching fixed it before testing E.

For the mixed frontiers `typed.cpp` uses incremental legal domains. `partition.cpp` separately recomputes compatibility against whole classes, creating stack and queue blocks from opposite ends. Search failures have no force unless exhaustive. The first solver receives graphs from ordered endpoint pairs and the second from an active list at each close. Full positive routes are simulated. The bounded searches use process CPU time with a margin below 600 seconds for periodic checks. The only required storage events are pops of previously open returns and pushes of nonfinal occurrences.

## Results

### Fixed routing

Two arcs of different signs conflict on a stack exactly when the later opener is still above the earlier opener at the latter's pop. For a queue the earlier opener instead blocks the later one's pop when the latter closes first. A failed pop would exhibit just such a pair. This proves sufficiency as well as necessity. Consecutive arcs of one sign never overlap. In particular ABBA describes an endpoint subsequence, with arbitrary intervening signs.

| Frame | Signs present | Returns | Crossing / nesting pairs | Stack / queue edges | Both types | Largest cliques S / Q / both | Exact pure S / Q | 2+2 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Bodies | 83 | 469 | 3339 / 3194 | 1730 / 1692 | 1148 | 17 / 19 / 13 | 19 / 19 | impossible |
| Payloads | 83 | 460 | 3245 / 3000 | 1708 / 1658 | 1120 | 17 / 18 / 13 | 19 / 19 | impossible |
| Intact M | 82 | 101 | 303 / 317 | 267 / 253 | 77 | 9 / 7 / 4 | 9 / 7 | impossible |

The M pair counts reproduce W550. The SAT refutations one below the pure optima used 43/1, 23/27 and 1/1 learned clauses including the final contradiction, in table order. Mixed 2+2 used 22, 22 and 32. Each 2+2 DSATUR refutation visited 19 nodes. `primary.json` holds cliques, colorings, event counts, peaks and solver statistics. Primary run 19.27 CPU seconds including controls. All 2,410 tiny decisions and 334,456 individual assignments agreed.

### Follow-up A

The complete boundary below gives the **least queue count**, indexed from zero stacks. Beyond the last entry zero queues suffice. Extra devices may be left idle.

| Frame | Queue counts at 0,1,2,… stacks | Minimum total | Stack counts at minimum |
|---|---|---:|---|
| Bodies | 19 18 16 15 13 12 11 10 9 8 7 6 5 5 4 3 2 2 1 0 | 17 | 4–12 |
| Payloads | 19 17 16 14 13 12 11 10 8 8 7 6 5 4 3 3 2 1 1 0 | 16 | 8 |
| M | 7 6 4 3 2 2 1 1 1 0 | 6 | 2–4 |

`typed.json` records 120 decisions (3.39 native CPU seconds). `partition.json` independently rejects all 39 maximal infeasible points (10.14 seconds). These and the simulated minimal witnesses settle all 880 splits by monotonicity. Both programs matched 956 feasible and 457 infeasible tests on 128 random packets (arm front) and two designed packets. The latter force five devices of any type or allow three only if mixed. A 0.15-second exploratory scan in front.py had unresolved cells. No bound uses its timeouts.

### Follow-up B

In either unmasked frame each panel by itself rules out 2+2. On M exactly W2 and W3 individually fail, and the other seven together pass. The unique shortest failing intact interval is W3 body clocks [31,93), length 62. The scan used monotonicity of feasibility on subintervals, then checked all ties and all windows one shorter independently. `local.json` gives all 27 panel and 19 span boundaries and maximal positive and minimal negative panel subsets. Total elapsed 17.36 seconds.

With a separate table per panel, both full frames have common hardware boundary 12 9 7 6 5 4 4 3 2 2 1 1 1 1 1 0. The best total is nine at two through five stacks. M gives 7 5 4 3 2 2 1 1 1 0, still six devices. The pooled assignment therefore costs eight additional devices on bodies and seven on payloads, with no increase at the M minimum.

**A seven-sign proof on M.** All pairs in {18,30,37,43,46,51,70} cross somewhere. Two stacks handle at most two of them. In the nesting graph {18,46,51} and {30,37,43,70} are cliques. Two queues handle at most two from each, leaving capacity for only six signs overall. `cores.json` records one endpoint witness per edge as [lower rank, higher rank, panel index, first open, second open, first opener's close, second opener's close]. Panel indices start at zero. These particular edges use E3 and W3.

A minimal obstruction needs two neighbors of each type and four distinct neighbors per vertex, since otherwise a removed vertex can always be reinserted. Iterative pruning leaves 46 signs. At sizes 5, 6 and 7 respectively, 2,336, 14,032 and 77,780 subsets meet the internal degree conditions. The first two sizes have no failures and size seven has 20. Smaller sets fit one sign per device. Two enumerations in opposite vertex orders, direct four-way coloring and splitting into two bipartite induced graphs, agree (1.30 native CPU seconds combined). All 16,384 literal assignments on the displayed example fail.

### Follow-up C

| Routing allowed | Bodies | Payloads | M |
|---|---|---|---|
| Independent per return | 10 6 5 4 3 2 1 1 1 1 0 | 9 6 5 4 3 2 1 1 1 1 0 | 6 4 3 2 2 1 1 1 0 |
| Independent at every instant | 10 6 4 3 2 2 1 1 1 1 0 | 9 5 4 3 2 2 1 1 1 1 0 | 6 4 2 2 1 1 1 1 0 |

Same queue-count convention. Per-return minima are 7, 7 and 5. Instantaneous minima are 6, 6 and 4. In particular 2+2 fails even without permanent sign names in W3's intact run, despite fitting every cut there. Eight of nine full panels in each frame fail even at some single cut (exception W2). A cut is just after processing an event, including any new push.

`arcs.json` records 37 sequence frontiers, their strongest cut bounds and locations. Each arc becomes its own tag, with closing tags before opening tags at a shared clock. At cuts pure costs equal longest increasing and decreasing subsequence lengths of closing times in opening order. For hard low-stack cases a short generic attempt switches to `geometry.py`. A stack forbids future crossing arcs. Queue placement uses the greatest eligible tail, leaving smaller tails free, so every continuation possible with a different choice is still possible. The second method branches on all ways to hit a strict containment chain of length q+1 with a stack. Surviving arcs assigned by nesting height then use at most q queues. Early slow development searches were interrupted without credit. The completed run took 93.64 seconds, including 845 exhaustive comparisons on 128 random traces (arm arc).

### Follow-up D

`sensitivity.py` / `sensitivity.json` used 10,551 surrogate packets and 48 controls. All 24 positives reached a legal 2+2 assignment, in 133–1,147 proposals each (7,029 total, 1,362 accepted, ties accepted with probability .25). All 24 scored four and triggered, with p ≤ .010. None of the 24 negatives triggered (minimum p .070). Every surrogate minimum was checked by literal positive replay and second-search rejection for every split one below. Elapsed 565.15 seconds for the batch, individually short proofs.

| Minimum total | 4 or fewer | 5 | 6 | 7 | 8 | More |
|---|---:|---:|---:|---:|---:|---:|
| M draws on E | 0 | 74 | 823 | 101 | 1 | 0 |

The inclusive lower tail is (1+74+823)/1000 = .898. The fitted-to-four controls check sensitivity to a strong constraint. This gives no reason to infer a preferred physical machine from six.

### Follow-up E

| Frame | Peak live | Depth 1 minimum | Depth 2 minimum | Stack counts at depth 2 minimum | Uniform depth at pure S / pure Q / best mixed counts |
|---|---:|---:|---:|---|---|
| Bodies | 28 | 32 | 18 | 4–15 | 3 / 3 / 3 |
| Payloads | 27 | 31 | 17 | 9 or 10 | 2 / 2 / 3 |
| M | 17 | 17 | 9 | 0–6 | 4 / 3 / 4 |

For the last column each mixed split from A at the minimum total has the stated least uniform depth. At depth one an overlap of any type forbids sharing. Each minimum is witnessed by a clique in the union graph and a routing. Unlike W628, only signs with open returns occupy cells. At higher depths one implementation removes a device from remaining domains on filling a live set, the other counts occupancy of all cuts at first occurrences. A peak must occur when a sign becomes live. Both match direct simulation on 4,032 tiny decisions from 96 packets (arm depth). `depth.py` / `depth.json` took 318.48 seconds elapsed, largest single audit 55.70 CPU seconds.

### Follow-ups F and F2

**Two-cut proof by hand.** In W3 after clocks 70 and 73 consider the following lists of closing times in opening order. They are restricted to ten arcs, nine live at each cut. The trajectories are wholly in [24,123).

```
after 70    91  85  110  113  98  72  75  106  82
after 73    91  85  110  113  98      75  106  82  103
```

With two stacks, three increasing closing times cannot all be on stacks. With two queues, three decreasing times cannot all be on queues. At 70, one of 72,75,82 must be on a queue. Thus 91 and 85 cannot both be on queues. One of them is on a stack, so at least one of 110 and 113 is on a queue. The return closing at 98 must be on a stack, since otherwise it is the middle of a decreasing queue triple. At 73 the same stack among 91,85 and the stack return at 98 force 106 and 103 onto queues. Together with the queue among 110,113 this is a decreasing queue triple. Contradiction.

This needs only the persistence of type on shared arcs while respecting opening order at each cut. `twocuts.py` checks all 512 type assignments at each instant. The surviving types for closing times 91,85,98 (ranks 42,9,67) are SSS, SQS, QSS at 70 and QQS, QQQ, SSQ, SQQ, QSQ at 73. The supports are disjoint.

`instants.py` / `instants.json` checks 17 maximal live sets and 136 pairs. Thirty pairs already fail. Among them (70,73) minimizes union size, breaking ties lexicographically. Two independent deletion enumerations find the same two minimal cores there. They shrink a failing set, then branch on the first member omitted from that core, retaining earlier members to avoid duplicates. The displayed example has ten arcs, with all ten deletion witnesses stored. There are 216 and 252 legal labeled assignments separately on its cuts. For the entire W3 run one arbitrary global repacking suffices. The second independent block of cuts must begin at 72 or 73. This allows changing the assignments of still-open returns. The cut, core, projection and block calculations took about 11.9 CPU seconds.

### Follow-up G

Even after exempting arbitrary ranks from storage, 2+2 retains at most **42 of 83** signs in bodies or payloads and **76 of 82** in M, idle signs included. The two full frames thus require at least 41 exemptions apiece, M six. These are separate optima. Every retained return is still consecutive for its sign.

`omit.py` with `omit.cpp` maximized the compatible sign/device clique by branch and bound. `cover.cpp` independently enumerated maximal stack and queue classes and maximized the size of the union of two of each. Overlap is harmless since a covered sign may choose any covering class. Low-degree signs removed by the reinsertion rule in B are added back at the end. On the remaining graphs assign a weight in [0,1] to each sign. Twice the maximum stack weight plus twice the maximum queue weight plus all sign deficits from one bounds the union size. The second search subtracts lost weight for suboptimal choices and overlap. It checks bounds in integer units of 1/100,000. The floating solver only proposes weights. The two receipts `omit.json` and `cover.json` agree. Native CPU totals on the three frames were 131.28 and 5.02 seconds respectively. Tiny checks used 64 packets (arm omit), including 16 forced five-way conflicts, with and without peeling. Short development caps gave no exclusions.

### Follow-ups H and H2

The initial 66 returns close at clocks 11,11,11,64,78,109,112,32,104. In 8+8, any one of W2, W3, E4 or E5 restored alone breaks feasibility. All other five can be restored together. Exactly 32 subsets therefore work. `heads.py` evaluated 79 subsets explicitly and closed the others by inclusion. One common separate lane for all nine first pushes fails. Independent opening choices work.

`extra.py` needs just one extra choice for rank 66. Its ordinary route is queue 13 (global device index) and its four exceptional first pushes use stack 7. All other assignments stay fixed within this witness. Four is the fewest exceptional pushes because leaving any of the four ordinary contradicts the corresponding necessary test above. A development check caught duplicate adjacent tags at a same-sign pop and repush. Coalescing those two representations of one event restored agreement with the direct arc graph. All 469 original returns replay. `heads.json` and `extra.json` took 41.50 and .31 seconds elapsed.

### Follow-up I

Of 83 single-sign omissions, only **5, 13, 49, 60 and 66** leave a feasible body 8+8 graph. Allowing one sign two fixed choices works for **5, 13, 49 and 66** with a stack and a queue. Rank 60 fails SS, SQ and QQ. The successes need no testing of later options to prove existence. The native search forbids pairs of assignments blocking both choices, the separate partition search tests the two possible placements on every exceptional arc explicitly. They agree on 240 tiny decisions including 40 impossible cases (80 packets, arm switch). `necessary.py` and `switch.py` took 111.91 and 266.88 seconds elapsed. See the same-named JSON receipts. No unique causal role for rank 66 follows from H.

### Follow-ups J, K and L

The number of independently ordered devices and the total number of places inside them have different optima. These are endpoint solutions for fixed routing, with arbitrary unequal lane depths. Each pair below gives **devices / cells**.

| Frame | Fewest devices, then fewest cells | Fewest cells, then fewest devices | Example split at first endpoint | Example split at second endpoint |
|---|---|---|---|---|
| Bodies | 17 / 36 | 27 / 30 | 12 stacks + 5 queues | 24 stacks + 3 queues |
| Payloads | 16 / 40 | 23 / 30 | 8 stacks + 8 queues | 20 stacks + 3 queues |
| M | 6 / 18 | 7 / 17 | 2 stacks + 4 queues | 7 queues |

**J, least cells.** A device costs the largest number of its signs simultaneously live immediately after an event. Assign a nonnegative integer weight to each sign. If every legal class of height h has weight at most D times h, summing over a routing proves a lower bound of the total weight divided by D, rounded up. It suffices to check positive-weight subsets, since removing other signs never increases h. The dual search used `cells.cpp` via `price.py`. Only exact integer checks and direct routes count as proof.

| Frame | D | Weight sum | Legal positive-weight sets checked S / Q | Lower bound |
|---|---:|---:|---:|---:|
| Bodies | 71 | 2,128 | 24,461 / 21,289 | 30 |
| Payloads | 12 | 351 | 20,524 / 17,193 | 30 |

Multiply `prices.json` dual entries by D and round to the nearest integer to recover the weights. `packing.py` enumerates the independent sets and uses exact cover on positive signs, charging each candidate its slack D·h minus its weight. Zero-weight signs are inserted without increasing depth. The same 24 one-place stacks and three two-place queues work in both frames. For M the peak of 17 and a depth-one assignment already match. Tiny comparison used 21,064 typed partitions of 64 random packets (arm cells). Price generation took 4.33 native CPU seconds, plus the independent enumerations and replay. See `packing.json`.

**K, fewest cells at the fewest devices.** Start each permitted device at cost one since an unused lane would contradict minimality. Insert signs and increase the total cost only when a live set exceeds that lane's current peak. A saturated set forbids all further insertions from that set when there is no budget left to raise the peak. The second traversal checks whole assigned blocks in a different order and recomputes saturation using all cuts at first occurrences. All 13 splits at the three count minima have a separate proof rejecting the next lower total. `charge.py` / `charge.cpp`, `charge.json` and `charge_audit.json` cover 896 tiny decisions (arm charge), 15.23 / 96.07 native CPU seconds on the main cases.

**L, fewest devices at the fewest cells.** Now bound each legal class by D + P·h. For any assignment using 30 cells and k lanes, the sign weight sum is at most D·k + 30P. `laneprices.py` generates `laneprices.json`, with weights recovered by multiplying by D and rounding as before. In bodies (D,P) = (13,213) gives a lower bound 332/13 on lanes. In payloads (3064,8793) gives 63878/3064. The 30-cell budget leaves too little slack to reach even the rounded bounds.

| Frame | Devices tested | Eligible positive-price classes after slack filter | Partition outcome |
|---|---|---|---|
| Bodies | 26, 27 | 114, 209 | impossible, witness |
| Payloads | 21, 22, 23 | 142, 1,844, 9,404 | impossible, impossible, witness |

Any full assignment projects to a disjoint cover of all positive-price signs by classes whose individual deficits D+P·h minus weight are nonnegative and whose sum is at most D·k+30P minus total weight. Branch on a sign with few surviving classes. Unsatisfiability of the projected instance suffices. For feasibility, reinsert the other signs and replay every ticket. `decide_lanes.py` / `lanes.cpp` and `residual.py` / `packing.py` check smaller counts separately, with maximal versus all live cuts. `lanes.json` and `residual.json` record the proof sizes. Price generation took 6.36 native CPU seconds and native partitioning about 17.15 seconds. The 22-device Python proof took about 88 CPU seconds in development. M's six-device exclusion follows from K and the seven-queue routing reaches the peak of 17. An interrupted positive search gets no credit. The retained upper bounds all have complete event replays.

### Reproduction and independent replay

Both batches completed again with the final code. `verify.py --compare` checked 22 compact JSON results against the replay, disregarding timing fields. For per-arc proofs it compared decisions, boundaries and cut locations since CPU-dependent fallbacks may select a different witness. The first Python pass printed both payload lower proofs before an unneeded slow upper search was interrupted. The retained `residual.json` comes from the complete rerun, matching the first printed counts of 170 and 701,716 calls. Native search and a full event replay supply the upper witness.

The independent checker starts from the CSV and reconstructs maximal free runs. It checks all 880 pooled splits, 12 cliques, 33 explicit endpoint quadruples and 535 routes with 67,806 pops of tickets labeled by both clocks. Its direct clock masks verify all 258,111 integer class inequalities for J and L. The second execution used the same inputs and random draws, so it supplies no additional independent samples. All requested decisions have both bounds or paired infeasibility proofs where applicable. Further enumeration of the same routes would not improve those decisions.

## Limits

The fixed-table bounds assume the indicated frame, a reset at every sequence boundary, consecutive equal-sign returns, pop before push and one permanent destination per sign. The pure and mixed minima allow unbounded lane depth unless a capacity is stated. The storage-cell counts omit the routing table and control logic. The dynamic experiments grant foreknowledge of the entire trace, so feasible assignments need not correspond to online rules. The two-instant argument uses original opening order within each type. It does not cover arbitrary interior access or movement between types. All M cuts discard links across holes, even between matching signs on either side.

These results do not imply that returns encode anything, that the head is a special instruction, or that a historical cipher used these devices. The shuffle comparison is conditional on the panel inventories and masks, with an already exposed target. No text was generated or rated, no planted recovery gate was run, and the puzzle remains unsolved.

## Next

One bounded extension would price the intermediate device counts between the two endpoints in J–L. Reuse the integer class bounds and cut replay, allowing about two CPU hours for all three frames. The endpoint proofs do not interpolate.

WORK_SUMMARY id=W653 verdict=NOTHING readable=no gate=none eye_data=yes minutes=51
