# W579 — Drive a reversible shuffle with the Sun Quest hints (Codex worker, GPT-6, 2026-12-12 23:41:54–2026-12-13 00:39:32 UTC)

## Result

Neither swap timing produced a readable clause. The longest uninterrupted uppercase-and-space run was five characters on both.
All 119 other event orders tied or beat that score, as did 192 of 199 shuffled packets.
Even allowing both card names and the 30 text ranks to vary, at most 736 of 1,018 payload cells fit those ranks under the printed moves.
This rejects the proposed literal reading. It leaves other uses of the Sun Quest clues and other changing alphabets open.

## Test as fixed before running
Fixed 2026-12-12 23:42:53 UTC before E.
Batch 28 E, K, L. Reuse W556 guide.load (W483 screen.inputs via corpus.py and blocks.physical) for messages.json and trigrams.csv, ascending global body chart after deleting raw 0, natural panel order, preserve clock 0 (value 66), reset separately on the nine panels (1,018 payload characters). Use W060 solver.ALPHABET, ranks 0–82. GATHER_2213 F2213-52 describes the order of hints, without asserting a cipher. CHECK_2213 marks it PARTLY because a sufficiently long Tripping effect also reveals the book. Targeted searches of notes/IDEAS.md and data/research-map.json for Sun Quest, Pahasil, fungal altar, rainbow mushroom, cursor/swap and partial IC found the hint account and I2244-1 (short partial IC with fixed driver), no matching test.

Concatenate PAHASILMÄ FUNGALALTAR RAINBOWMUSHROOM TRIPPING BOOK without spaces and cycle it. Begin with identity deck and cursor 0. At zero-based t advance by current key rank + 1 modulo 83 and transpose cursor site and t mod 83. Emit deck[plaintext] either after this swap (first arm) or before it (second). Invert by card locations. Independently reconstruct by list swaps and cumulative sums, check all 83 ranks each clock, re-encrypt all panels, round-trip EN and FI K samples (W372/W214 boundaries, NFC uppercase alphabetic runs concatenated) and detect a one-rank corruption.

Score each arm by longest within-payload consecutive run of ranks 0..29 (uppercase letters and space), take larger, ties listed then lexical. Compare with same maximum on (i) all 119 other event permutations as controls and (ii) 199 N1 packets, independently uniform payload shuffles within each panel rejecting doubles including the fixed head join. Both inclusive plus-one upper tails must pass Holm .05 over two. Read both actual outputs and strongest control of each type in full. SIGNAL also requires sustained coherent EN/FI clauses on two panels continuing on a third, exact replay and no comparably readable null. Otherwise NOTHING for this literal menu given working controls, failed validation UNCLEAR. No fitted key.

Check numerical power separately with 24 supplied-key K packets (cycle EN before, EN after, FI before, FI after, runo i+1, random start per panel, skip any letter that would emit the preceding wire symbol including head, so these edited samples test the statistic only). For 24 negatives use independent N1 draws of E. Require ≥18 positive and ≤2 negative joint tail detections with full 119/199 comparisons per packet. Literal K round trips separately retain doubles. Use Python Random seeded by big-endian SHA256 of W579|arm|i, zero-based i, arms plant, negative, E and plant-i or negative-i for each calibration's N1 series. Draw in panel order, shuffle afresh from original on rejection.

### Follow-up 1 — Capacity of any shared one-swap alphabet
Fixed 2026-12-12 23:45:40 UTC during calibration.
A changing key could be spelled differently, or the initial deck could be scrambled. Relax both the printed key and the forced site, and ask for an upper bound on the number of decoded letters/spaces over all nine panels, for *any* shared transposition per clock. With k allowed plaintext ranks, at most one new card enters their image per clock. Charge every occurrence outside this image as an exception. Compute exact minimum exceptions by time-expanded integral flow, allowing arbitrary initial set, or fixing it to 0..k−1 just before the first move (both timings). Use k=26,30,36,42,50 and determine the least free-start k giving zero. Verify with a second route via integral schedules plus dual certificates and tiny brute force. Include synthetic legal samples, a static no-change comparison, and no-budget restriction (arbitrary exchange count) as controls. Report how many exceptions even the relaxed schedule forces. No key or plaintext selection, statistical inference or claim that natural text has to meet a universal punctuation threshold.

### Follow-up 2 — Does an initial relabelling rescue the printed key?
Fixed 2026-12-12 23:48:22 UTC.
Keep the two printed 47-step schedules and their 238 order controls. For each, allow *any* initial card labelling. Compute only a bound on total possible ranks 0–29. A wire label assigned to a starting slot has a known set of clocks in that bank. Count overlaps with its occurrences. The maximum bipartite assignment weight bounds every labelling. Keep only the weight, never a recovered chart, key or decoded text. Test all nine together, any three intact panels sharing the same reset and each panel separately (therefore also independent resets). Compare with independent rank renaming instead of initial card relabelling, by summing the largest 30 rank counts. Zero exceptions necessary for letters-and-space-only text. Also tabulate whether any triple can reach 90% or 95% pooled coverage, descriptive benchmarks. Validate all assignment weights by integer dual inequalities, replay occupancy independently, and test supplied-key full-coverage examples including relabelled and corrupted cards. These are deterministic ceilings only. No fitted recovery, no promotion for high bounds.

### Follow-up 3 — Local three-panel capacity
Fixed 2026-12-12 23:49:55 UTC.
For each printed timing and a common arbitrary initial relabelling only, find the largest m for which three distinct payloads can each contain m consecutive uppercase letters/spaces, first from start zero then at arbitrary offsets. A wire card must originate in the intersection of slots reaching the 30 ranks at all specified clocks. Apply Hall's condition. Exhaustively reject m+1, stopping on first feasible triple for a lower bound at m. Prove rejected boxes of windows via explicit deficient subsets, independently replay by path membership and a distinct matching implementation for feasible endpoints. Validate on supplied-key K and tiny exhaustive cases. Keep only lengths, offsets, counts and compact checks. No key, decoded text, new L candidate or significance. Failure means no such letter-only runs. Success is capacity, with no implication of language. Cap at 15 elapsed minutes per timing, unproved range UNKNOWN.

### Follow-up 4 — Exact within-runo language under the same relaxation
Fixed 2026-12-12 23:51:27 UTC.
For both printed timings test every payload substring against every within-runo K substring, EN and FI separately, no spaces, normalization as in the main round trips (retain only W004 uppercase letters). Ask for the longest single span compatible with some initial card permutation, on each panel. Compare equality partitions only. Two positions are equal on the wire iff the scheduled slots for the proposed letters coincide, so this is a necessary and sufficient single-span check. No chart construction. Scan by previous-occurrence distances with no wrap and retain counts at the maximum, zero-based source and payload offsets. Independently validate maxima and exclusion of longer lengths by direct pair tests on candidate starts filtered by necessary repeated pairs or inequalities. Include relabelled positive and forced equality-error controls. Also measure the longest within-runo span that could avoid adjacent doubles on the wire even without the other Eye constraints. Treat any short matches as compatibility only, no new language or source claim and no changes to L. K is a specified control corpus, not evidence that the puzzle quotes it.

### Follow-up 5 — Shared initial deck across verse matches
Fixed 2026-12-12 23:53:04 UTC after the EN swap-before scan produced the same 24-letter source window on E4, W4 and E5.
For each language and printed timing require one source substring and the same initial labelling across distinct panels. Find maximum length on any two and any three panels with independent payload offsets. Repeat excluding equal offsets across chosen panels. Compare the joint partition with allowing a different initial labelling in each panel. Use direct within- and cross-span equality and independent first-occurrence codes. Verify the three observed English hits explicitly, and common synthetic relabelled and inconsistent packets. These exploratory checks ask whether the observed sample hits are even compatible with one key. No significance, readability credit, fitted chart or new decryption. Retain all maximizer counts by source position including duplicates.

### Follow-up 6 — Can shifted patterns be copies under the Sun shuffle?
Fixed 2026-12-12 23:56:28 UTC.
Use Batch 28 A, rows P01–P18 in results/eye_passage_context_atlas_20261029/ATLAS.json, verify body half-open coordinates and signatures, subtract one for t. Hypothesis for each pair separately is identical plaintext ranks at corresponding cells. For every printed schedule and its controls allow arbitrary common initial card names, first with all ranks, then the 30-rank bank. Propagate equality along each connected component of wire labels, starting from every possible initial site. Reject components with no injective option, otherwise check disjoint site sets across components. Return only compatibility, no key. Cross-check with a separate Boolean satisfiability encoding or independent exact domain calculation. Compare with identity initial chart mismatches. Verify supplied relabelled copies and forced failures. Conditional deterministic statements only, since windows overlap and equal patterns need not mean copies. Earlier 1085 copy transport and 1114 reciprocal screens in IDEAS/research-map involve other drivers.

As a schedule-independent check, every different label pair at gap one forces that exact swap in label space between those two emissions for *any* shared single-transposition clock. Combine such forced moves with other pairs, replay the sequence when the interval is fully forced and test whether the same rank reaches the required second label. Record contradictions with coordinates, and distinct-pair and all-pair limits, never infer a key. Check consistency on planted copies and replay each contradiction backwards. No evidence for this premise from a survivor.

### Follow-up 7 — How many shifted-copy relations must fail with any shared swap?
Fixed 2026-12-12 23:58:32 UTC.
Pool atlas relations as unique (earlier payload clock, earlier label, later clock, later label), retaining passage membership but giving exact duplicates no extra weight. Restrict attention to equality of plaintext at endpoints, with *no* plaintext rank restriction. In any interval of d steps, the graph of all internal satisfied relations on labels has graphic rank at most d, since following a fixed plaintext rank connects its successive cards by at most d shared transpositions. Search all contiguous clock intervals. Bound mandatory losses by maximum total excess rank over step-disjoint intervals, check the selected forests independently. Also test budget b=2,3,… swaps per clock until no violated rank cut. Exhaust all subsets of whole passages for the b=1 rank cuts plus gap-one contradictions and report largest compatible size under those necessary tests. Validate on arbitrary legal swaps, undersized budgets and independent enumeration on small graphs. A violated cut disproves the simultaneous-copy assumption only. Passing cuts gives no feasibility or decoder.

### Follow-up 8 — Overlapping interval certificates
Fixed 2026-12-12 23:59:44 UTC.
For b=1,2,3 seek stronger lower bounds on violations of the 365 distinct requirements. Each forest F internal to d steps requires at least |F|−bd misses. Combine overlapping witnesses with nonnegative weights. Solve the fractional relaxation by adding maximum-weight forests under current fractional successes, Kruskal by descending success. Independently validate a scaled integer dual by checking each forest is acyclic and charging excess per-edge coverage above 1 against the lower bound. Also test a second cut type for b=1, a conflicting fully forced chain from Follow-up 6 requires at least one miss among the chain and the failed edge. Use at most 150 separation rounds and 600 seconds per bound. A partial certificate remains valid, optimality UNKNOWN if incomplete. No key variables, no fit. Validate on small complete enumerations and positive diagrams.

### Follow-up 9 — When can the printed order be distinguished?
Fixed 2026-12-13 00:01:16 UTC.
The main plants fill all nine panels, much more than the reading rule demands. Test a weaker signal with unedited verse on just E1, W1, E2. First compute, at each t, the number of alternative orders with exactly the same deck trace up through t, and the first t where ties alone no longer make an order tail ≤.05 impossible. Check traces both by location and forward permutation. Then plant lengths 12,24,36,48,60 either at payload start or flush right, 24 independent packets per cell alternating EN before/after then FI before/after. Use runo i+1, unedited random K starts, sampling with replacement rejecting wire doubles and bad joins. Choose uniformly among legal starts by rejection (if 2,000 tries fail, enumerate legal starts and sample uniformly, if none redraw background, 100 tries maximum). Background is independent N1(E). Keep panels in order. Seed arms bg-m-side-i with background attempt as index, verse-m-side-i with same index and wire-m-side-i for 199 N1s, side left/right. Recompute both complete tails and Holm on each of 240 plants. Report detection fractions, order ties, failure causes and medians descriptively. This measures sensitivity to short *letter runs*, without readability credit.

As a stricter pattern-preserving control for the original two literal timings also use 999 global label permutations fixing 66 (arm labels), rank list ascending otherwise, leaving heads untouched. Repeat on the same 24 main plants and negatives for sensitivity. Report only a diagnostic inclusive upper tail at .05, no new route to a lead. Keep the highest score for manual review. Test by direct inverse renaming and replay.

### Follow-up 10 — Simultaneous uncertainty on both sides of the printed shuffle
Fixed 2026-12-13 00:03:47 UTC.
Follow-up 2 varied either side alone. Keep the numerical moves of each printed schedule fixed. Allow both an arbitrary initial permutation and an arbitrary common bank of 30 plaintext sites. Obtain a dual upper bound without selecting either. For each initial slot j, rank r and wire c, tally demand D(j,r,c) while slot j is at r. Pay nonnegative prices A(j,r), B(r,c). For an allowed r, used triples cost at most the sum of its prices, since slots and labels are in bijection. Thus use the largest 30 rank-price totals. Cover residual positive demands summed over r by row and column prices on j,c. Minimize this upper bound with a linear program, round and repair prices to integer units, verify the inequality directly including independent D reconstruction. Tiny exhaustive checks and supplied-key controls. Both timings first, then control orders within 900 elapsed seconds total. Keep per-schedule bounds, verify the two printed certificates independently, report unfinished controls UNKNOWN. This relaxation neither reveals a key nor guarantees that any chart achieves its bound.

### Follow-up 11 — Exact zero-exception threshold for every panel subset
Fixed 2026-12-13 00:06:31 UTC.
For any nonempty panel subset, arbitrary starting chart and up to b shared transpositions each tick, test the proposed necessary and sufficient capacity k = max over clock intervals [i,j] of |distinct requested labels| − b(j−i). Necessity follows by counting imports. For sufficiency, start with the k earliest next uses and at each transition import up to b earliest nonresident labels, replacing residents with farthest next use only if useful. Maintain the invariant that for every future deadline j at most b(j−t) distinct requests from [t,j] are missing at t. Prove it and independently test by direct schedule validation, exhaustive tiny dynamic programming, the earlier flow threshold and explicit failing intervals for k−1. Exhaust all 511 nonempty subsets for b=1..4 and report how many can be entirely 30 ranks, especially triples. Check full nine for minimum b if still needed. This is a feasibility bound with no language, chart or decoder inference.

### Follow-up 12 — Distinct cells instead of overlapping relations
Fixed 2026-12-13 00:10:52 UTC.
Map each aligned relation back to a pair of physical panel cells. Drop exact duplicates only. If some endpoint cells are unreliable, discard every relation incident to one of them. Lower-bound the number of cells to discard before a shared one-swap clock can satisfy all remaining equalities. Use the same forest and forced-chain witnesses. Now an edge can be discarded only at the expense of at least one of its endpoints. Optimize a fractional cover, then verify an integer-scaled dual without the LP solver. Charge each vertex at most once across witnesses, accounting for an edge appearing more than once. Also report the minimum bound from 167 failed edges using only graph degrees, and the number of linearly independent equality requirements. Check tiny covers by full subset enumeration. Use up to 40 separation rounds. No assertion that any survivors are valid or that an indel costs one cell.

### Follow-up 13 — A smaller alphabet certificate for every control
Fixed 2026-12-13 00:12:08 UTC during the price run.
The full dual took about 278 seconds for the first 20 schedules. To give a verifiable ceiling for all 240 even if the full-price control arm caps, drop label exclusivity across initial slots in the dual. Retain k=30 shared ranks. Use A(j,r) alone and one upper price per j on its maximum residual over all possible labels. The resulting bound is valid for permutations, even though its relaxation can re-use labels. Solve this smaller problem on every schedule. Test whether all 240 upper bounds improve on the arbitrary-move ceiling of 845. Verify by integer arithmetic, alternate path reconstruction and small exact cases. This cannot finish or regrade any missed full-dual solves.

### Follow-up 14 — Restore the requirement that a card is used only once
Fixed 2026-12-13 00:24:10 UTC after the independent-slot bound exceeded the full payload size.
Retain A(j,r) and restore column prices for labels. Eliminate the positive-part variables by supporting inequalities. For each j,c and each subset H of visited ranks, row price + column price + sum of A(j,r) over H must cover the demand on H. The tight subset is exactly where D exceeds A. Solve by adding violated subsets. Use at most 5 rounds per schedule, keep any iterate's A and recompute the tightest residual assignment exactly with integer prices. Verify every inequality by direct summation. No B terms and no claim of LP optimality. Target again a uniform bound below 845. Test both printed timings and every control, with 24 tiny exhaustive checks and full positive controls. Stop adding cuts early if the certified bound is below 845. This addresses the loss of exclusivity in Follow-up 13, without changing the full-price cap or the literal menu.

## What was run

Run from the repository root. All script names in this report are relative to `scripts/work/W579/`. Receipts are in `results/work/W579/`. Timings are elapsed seconds per program, including verification unless noted. Some overlapped.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$PWD/generated/work_W579"
mkdir -p "$TMPDIR" results/work/W579
S=scripts/work/W579
python -B "$S/sun.py"
python -B "$S/audit.py"
for s in capacity ceilings local; do python -B "$S/$s.py"; done
sh "$S/verse.sh"
sh "$S/joint.sh"
for s in copies forest dual power prices threshold cells small exclusive check; do python -B "$S/$s.py"; done
```

The system interpreter lacked NumPy. Used the existing eyeloop Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1, NetworkX 3.7 and PySAT 1.9.dev17. The installed clang++ reported a denied xcrun cache write outside the workspace but built both helpers under generated/work_W579. No installs. The trial uses Python Random and SHA256 as fixed above. New auxiliary controls use the fixed arm names in each script. All relaxations return counts, compatibility flags or inequalities. None fits a decoder or outputs a fitted key.

The head is rank 66 as well as value 66. Both physical reconstructions, JSON and CSV agree. The literal script cycles 47 letters, net advance 78 mod 83. I use **before** to mean swap before emission and **after** to mean swap after. The W372 source reader uses W214 poem boundaries. A first Unicode-wide K conversion stopped on a letter outside the 83-rank chart before loading E. Restricted K to uppercase W004 letters (A–Z, ÅÄÖ), preserving verse boundaries and removing whitespace and nonalphabet characters. Independent line-wise W372 boundary replay agreed on all 100 runos. Three È and one É fell outside the chart in English, none in Finnish. The two pools have 581,098 and 450,747 letters. During implementation a residual-graph index and an out-of-range synthetic order index were fixed on controls before their respective real tests.

| Program | Seconds | Receipt or purpose |
| --- | ---: | --- |
| sun.py | 229.06 | trial.json, literal menu, 48 calibrations |
| audit.py | 7.93 | replay by individual card paths and reverse paths |
| capacity.py | 33.75 | capacity.json, free swap flow |
| ceilings.py | 38.60 | ceilings.json, one side free |
| local.py | 2.98 | local.json, Hall checks |
| verse.sh | 130.52 | verse.cpp + verse.py, verse.json |
| joint.sh | 95.15 | joint.cpp + joint.py, joint.json |
| copies.py | 42.77 | copies.json, fixed copy constraints |
| forest.py | 5.97 | forest.json, interval cuts |
| power.py | 195.84 | power.json, partial plants and global controls |
| prices.py | 900.15 | prices.json and price0/1.json, simultaneous freedom |
| threshold.py | 28.02 | threshold.json, all subsets |
| cells.py | 29.31 | cells.json, vertex certificate |
| small.py | 137.10 | small.json, relaxed slot prices |
| dual.py | 1,557.89 | dual.json, overlapping witnesses |
| exclusive.py | 821.16 | exclusive.json, label exclusivity restored |
| check.py | 1.20 | independent integer verification, size and score checks |

## Results

### Literal test and replay

| Packet | Best run | Letters or spaces / 1,018 | One longest run |
| --- | ---: | ---: | --- |
| Printed before | 5 | 331 | LNÖDT |
| Printed after | 5 | 333 | LNÖDT |
| Strongest order control | 11 | 386 | YNFMJVJETXZ |
| Strongest N1 control | 12 | 374 | KCOYMC RRÄPJ |

I read all nine payloads for all four rows. They are stored in that order in `trial.json` under `eye.texts`. Neither candidate nor either control contained sustained English or Finnish. The order control was FUNGALALTAR PAHASILMÄ TRIPPING BOOK RAINBOWMUSHROOM, after. The N1 winner was index 187, after. The apparent five-letter string in W3 starts at payload offset 6 in both arms. Lowercase symbols in the tail of W004 do not count toward L.

Of 119 competing orders, 18 tied and 101 won. Of 199 shuffled packets, 7 lost, 52 tied and 140 won. The two upper tails are **120/120 = 1** and **193/200 = .965**. Neither passes Holm. Two order controls tied at 11. The order tail measures specificity within this chosen list, without assuming that game events arose at random.

All 24 edited positives scored 135 and passed both tails at 1/120 and 1/200. One negative (index 17) passed, scoring 14. These are numeric checks only. Inverse lookup followed by list emission was exact for 240 × 135 × 83 clock/rank cells. All 480 K round trips passed, and each controlled corruption changed exactly one position. Independent CSV parsing, repeated Fisher–Yates rejection and transport of individual labels reproduced the 240 order and 398 N1 arm scores and all four selected texts. Reversing those transports reproduced all 649,484 tested payload cells (638 × 1,018). Reversibility alone is automatic for these schedules.

### Follow-ups 1–3, 10–11 and 13–14 — How much ordinary text can fit?

Let the bank be k ranks allowed to count as text. For a common reset, each clock has one set of k wire cards in the bank across the panels. One transposition can replace at most one card. Conversely any such exchange can be realized when both swap sites are free. The first relaxation thus computes **exact** minimum out-of-bank counts for arbitrary shared transpositions. The two identity columns fix the initial bank to 0 through k−1. The static column permits the best constant bank. Unlimited changes give zero in every row.

| k | Static | Free start | Identity before | Identity after |
| ---: | ---: | ---: | ---: | ---: |
| 26 | 555 | 217 | 237 | 242 |
| 30 | 499 | 173 | 190 | 195 |
| 36 | 422 | 118 | 131 | 136 |
| 42 | 350 | 69 | 80 | 85 |
| 50 | 263 | 21 | 25 | 26 |

Binary residency variables count card use at each clock, with k residents and at most one arrival. These are k units of flow through unit-capacity label nodes, with a single shared exchange arc per transition. The linear solver produced integral schedules. In the reconstructed residual network integer potentials give nonnegative reduced cost on every arc, certifying optimality. Independent subset dynamic programming agreed in 72 small cases. All four full K timing/language controls required zero exceptions. Free k=56 forces one exception and k=57 permits zero.

For zero exceptions the exact free-start threshold has a short proof. For each inclusive interval [i,j], at most k distinct names can be present at i and at most b new ones per step can enter. Hence k must be at least the largest distinct count minus b(j−i). Conversely, begin with the k soonest needed labels. At each step keep the earliest k by next use among the residents and the b earliest outsiders. For any future deadline j, at clock t there are at most b(j−t) distinct requests due by j still outside. This holds initially by the interval bound. After serving t and advancing, either every resident is needed by j, in which case the bound on [t+1,j] suffices, or every imported request due by j fits. In the latter case the old deficit drops by b or to zero. This proves the invariant, and deadline t forces all current requests inside.

All 511 nonempty subsets agreed with explicit feasible schedules and one-less-than-required interval witnesses. The greedy construction matched exact enumeration in 13,288 small checks. The four columns below count subsets able to use only 30 ranks.

| Panels | Subsets | 1 swap | 2 swaps | 3 swaps | 4 swaps |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 9 | 9 | 9 | 9 | 9 |
| 2 | 36 | 36 | 36 | 36 | 36 |
| 3 | 84 | 36 | 84 | 84 | 84 |
| 4 | 126 | 0 | 126 | 126 | 126 |
| 5 | 126 | 0 | 124 | 126 | 126 |
| 6 | 84 | 0 | 29 | 84 | 84 |
| 7 | 36 | 0 | 0 | 36 | 36 |
| 8 | 9 | 0 | 0 | 9 | 9 |
| 9 | 1 | 0 | 0 | 0 | 1 |

All nine require 57, 41, 31 and 23 sites at budgets 1, 2, 3 and 4 respectively. For example, payload clocks 32–52 inclusive require 77 distinct cards. A single shared exchange per clock can bring in at most 20 after the first clock of that interval. Thus even a completely free reset needs 57, independently reproducing the flow threshold. Four exchanges suffice only for this occupancy condition.

For the specific moves, freeing only card names gives maximum bank counts by assignment. The integer row and column prices dominate all weights and sum to the proposed diagonal optimum on **22,560** panel sets (240 × (1+9+84)). Forward deck membership and inverse locations agree. All 24 relabelled K controls hit the ceiling, with a one-cell loss under the supplied labelling after corruption. As a different relaxation, freeing only the 30 ranks means taking the 30 largest counts.

| Freedom | Before all nine | After all nine | Best of 238 controls | Best triple before / after / controls |
| --- | ---: | ---: | ---: | --- |
| Card names | 686 | 681 | 699 | 85.67% / 85.99% / 88.85% |
| Rank bank | 519 | 516 | 548 | 62.81% / 62.19% / 66.24% |

None of the 20,160 schedule/triple combinations reaches even 90% under either relaxation. Independent card resets raise the all-nine totals to 1,006 and 1,008, with 1,018 possible for a control. Single-panel capacity is therefore a poor rejection test. These are maxima of counts, with no attempt to choose readable labels.

With both freedoms together, the verified price sums are 735.814486 before and 736.778135 after. Integer coverage therefore misses at least **283 and 282** respectively. To check the inequality, let one card c be assigned to each starting slot j. For every allowed rank r, the sum of A(j,r)+B(r,c) over those assignments counts each j and each c once. Only 30 such rank sums can contribute. For each j,c, sum positive remainders max(0,D−A−B) over all r. Row and column prices dominate this sum, so adding them once bounds the remaining contribution. The independent checker walks individual slots and verifies every inequality in millionths. The two 135-character × nine-panel controls with both sides permuted reached full coverage. Twenty-four tiny checks against exhaustive optima passed.

The full price pass returned 64 certified bounds between 734 and 744, including both printed arms. It reached its 900-second budget during a control. The remaining 176 control bounds under this specific optimizer are UNKNOWN. The primary 240-schedule literal screen finished in full. An implementation assertion initially demanded that the smaller, independent-slot relaxation exactly attain the known planted count. Since the relaxation can reuse a label, its upper estimate can exceed the number of cells. I corrected that check before scanning to require the bound to cover the planted count, as it must. On the two full 1,215-character positives, the raw bounds were 4,121 and 4,527. They are vacuous there. The 24 tiny permutation checks passed.

When initial slots can reuse labels, the raw bounds are 1,046 and 1,047 for the printed order and 1,032–1,062 across all 240. All exceed the trivial 1,018 cap. This control shows why retaining the permutation constraint matters.

Restoring exclusivity gives a **uniform upper bound of 746 of 1,018** across all 240 schedules. Thus every schedule misses at least 272 cells, even with arbitrary initial labels and arbitrary choice of the same 30 text ranks. The reduced-price bounds range from 733 to 746, with 737 and 738 on the printed order. For the two printed timings, the full dual gives slightly tighter ceilings. Neither bound is a claim of attainability.

The first round sufficed for every schedule. For each slot and label, start with the ranks having positive demand and also those above 0.5, 1 or 1.5 times each slot/rank's mean over labels. From the resulting A prices, form the true sum of positive residuals over all ranks and compute row and column prices dominating that matrix. This last step verifies validity even if the subset list is incomplete. All 24 tiny exhaustive checks and both supplied full positives passed. Every schedule was checked by tracing locations independently. The receipt retains all bounds and integer certificates for both printed timings and the two extrema.

For three local runs with arbitrary common card names but a fixed bank, both timings allow 38 characters starting at zero on E1, W1, E2. All 84 triples fail at 39. Allowing different starts gives 56 on E1, W1, E3 at 0, 0, 79. All 15,411,574 placements of 57 fail per timing. Partitioning ranges of start offsets lets one deficient set of labels reject a whole box using just the positions present for every start. The 675 and 665 terminal rejected boxes were checked against inverse trajectories. Sparse bipartite matching checked the feasible endpoints. Tiny permutation checks (288) and four full-length K controls passed. A capacity of 56 says nothing about which letters occupy the positions.

### Follow-ups 4–5 — Why the short verse matches fail

For each printed timing the single-span scan visited every runo position at each of 135 possible payload clocks, using a bit per panel to compare previous occurrences. The independent pass checked all maxima and one-character extensions by raw pairs, including seam restrictions. All 36 relabelled 135-character tests passed and the forced change to the first equality rejected all 36 full-length candidates. Here are the longest compatible lengths with one free initial relabelling per span. The last column counts 135-letter K starts passing just the no-wire-double condition, before comparing any Eye pattern.

| K and swap | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Double-free starts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EN before | 23 | 21 | 22 | 22 | 23 | 21 | 24 | 24 | 24 | 7,811 |
| EN after | 23 | 23 | 22 | 22 | 21 | 21 | 22 | 24 | 24 | 7,780 |
| FI before | 20 | 20 | 20 | 20 | 20 | 19 | 20 | 20 | 19 | 226 |
| FI after | 20 | 20 | 20 | 19 | 20 | 18 | 20 | 19 | 19 | 225 |

I inspected all 36 first-maximizer source spans. The striking repetition was `EXCHANGEMYSILVERTOEXCHAN` in English runo XIV, offset 6246, compatible separately at E4[74], W4[77], E5[75] before emission. **Every pair already conflicts at its first character** with one shared initial chart. Rank E uses the same initial slot at these times and the three actual wire labels differ. These letters came from the book search, with no decoded passage.

| K and swap | Separate charts, pair / triple | Shared, pair / triple | Shared, distinct offsets, pair / triple |
| --- | --- | --- | --- |
| EN before | 24 / 24 | 19 / 19 | 16 / 12 |
| EN after | 24 / 23 | 19 / 19 | 16 / 12 |
| FI before | 20 / 19 | 18 / 18 | 15 / 12 |
| FI after | 20 / 19 | 18 / 18 | 15 / 12 |

These compare identical substrings at a common **source position**. Within each start the joint scan intersects same-position constraints and tests all cross-pairs, then checks feasible joins by first-occurrence codes. Twelve tiny packets matched exhaustive counts in all eight variants. The full scan skipped lengths below 12 for independent charts and below 6 for shared charts, all attained maxima are above the respective cutoffs. The best shared triples without an offset restriction sit in the known common openings. In verse.json each record is [length, count, payload start, zero-based runo, K start]. The tenth row checks no doubles alone. In joint.json the order is separate/shared, unrestricted/distinct offsets, two/three legs. Records give length, count, zero-based runo, K start then panel-index/offset pairs. Both files order scans as in the table.

### Follow-ups 6–8 and 12 — A conditional test without guessing the copied words

The atlas contains 515 aligned positions across 18 overlapping pairs. Its forward maps and both legs' first-occurrence codes matched. With the printed initial deck, each timing disagrees at 514 positions. With free card names, an edge from label x at clock t to y at u forces the starting slot of y once that of x is given. Propagating within components and packing disjoint site sets agreed with a separate rank-pair domain test, support propagation and Boolean matching on survivors. All 24 supplied copies and inconsistent variants passed their expected checks.

* In the 30-rank bank, **0 of 4,320** schedule/pair cases permit literal copies. This includes every competing order.
* With all 83 ranks, before allows P02 alone among individual pairs. After allows P02 and P05 separately. Across 240 schedules the numbers permitting P01, P02, P04, P05 were 45, 240, 4, 236. All other pairs failed individually. This makes no joint claim for the surviving pairs.
* Even with arbitrary shared label swaps, unequal labels one step apart force that transposition. Following fully forced paths rejects 45 of 153 pair conjunctions. For example, from payload clock 55 to 56, P18 forces the swap (19,26) while P11 forces (25,26). The reverse paths confirm each rejection. These are assumptions about equal plaintext ranks. Earlier fixed per-letter chart conflicts in EYE_FACTS items 29–34 and CHECK_2244 I2244-7 do not supply the time-dependent swap test.

There are 365 distinct time-and-label relations after exact deduplication. If an unchanged rank emits x at clock i and y at j, the path from x to y follows the swaps of wire labels on that site. Therefore the graph of all satisfied internal relations in d transitions is contained in the connectivity relation of at most bd swaps. Its graphic rank (number of vertices less number of components) is at most bd. Any acyclic set of h demands needs at least h−bd failures. For one swap the step-disjoint intervals with endpoints (29,43), (43,58), (58,73), (73,94), (94,98) force 7+14+25+39+3 = **88** failures. Two swaps still force 28, three force 2, four escape this cut. These clocks index payloads. Graph rank was independently recomputed by connected components and the weighted interval optimum by longest path. Twenty-four synthetic legal and undersized controls and small-graph checks passed.

Of all 262,144 passage subsets, 203 including the empty set pass the one-swap rank and forced-path tests. The largest have five pairs. There are five such sets, listed in forest.json. Failure is monotone, so 315 direct subset checks plus rejection of supersets suffice. These are necessary tests. They do not prove the five-pair sets realizable.

Each forest with h edges and limit q gives at most q successes. Multiply by a nonnegative integer weight. If u is the weight scale and w(e) is the accumulated weight of an edge, at least (Σ min(u,w(e)) − Σ weight × q)/u failures are necessary. Round this quantity up. Gap-one paths give extra inequalities of the same kind. The certificate checker removes leaves to prove acyclicity and follows forced swaps backwards. It uses no numerical tolerances. Twelve tiny transposition enumerations bounded the relaxation and legal examples had zero losses.

| Shared swaps per step | Witness types | Integer lower bound | Rounds | Unadded violations at stop |
| ---: | --- | ---: | ---: | ---: |
| 1 | Forests | 167 | 51 | 1,499 |
| 1 | Forests and forced paths | 167 | 49 | 1,287 |
| 2 | Forests | 53 | 85 | 0 |
| 3 | Forests | 2 | 4 | 0 |

The one-swap loops checked elapsed time between rounds. The final rounds finished at 608.74 and 605.54 seconds, exceeding the planned 600 by 8.74 and 5.54 seconds. Both had already reached 165 by round 41. The 167 results are the separately verifiable final inequalities, outside the intended timed budget. Both one-swap optima remain UNKNOWN. Two and three swaps closed the fractional forest search to numerical tolerance in 343.24 and 0.05 seconds. None of these lower bounds certifies an attainable schedule. Different hardware can change the number of completed rounds. Use check.py on the saved receipts for exact integer checks without rerunning the searches.

The 365 distinct relations connect 363 physical panel positions. The equality graph has rank 252 (transitive redundancies removed). Its endpoint degrees are 126 of degree one, 107 of degree two, 130 of degree three. Even degree counting requires at least 56 unreliable positions for 167 failed links. For a stronger direct check, assign part of each link's accumulated witness weight to its endpoints, pay the rest as if the link could fail for free and subtract any extra charge over one unit at each vertex. This bounds the number of vertices that must cover the failed links.

After 40 rounds the integer certificate is 73.87234728, forcing **at least 74 distinct unreliable positions** among the 363. The optimum is UNKNOWN, with 2,087 additional violated inequalities at the last relaxation. All 24 tiny vertex controls passed. This is about fixed aligned positions. A single insertion could disrupt many relationships, so edit distance remains unknown.

### Follow-up 9 — Sensitivity to short text

A rival order sharing the printed deck prefix has to tie an opening run for that timing or do better. Before emission, 23 rivals have the same first nine decks, five still tie through length 20 and one through 35. After emission the thresholds shift one clock later. Thus an isolated opening score needs at least 10 or 11 characters respectively before the order tail can even reach .05. All 240 partial plants retained unedited K slices on the first background draw. Wire tails were at most .015. The losses came from order comparisons.

| Letters per panel | Passed at left / 24 | Median order ties | Passed at right / 24 | Median order ties |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 5 | 21 | 24 | 0 |
| 24 | 23 | 5 | 24 | 0 |
| 36 | 24 | 1 | 24 | 0 |
| 48 | 24 | 0 | 24 | 0 |
| 60 | 24 | 0 | 24 | 0 |

Global label permutation, which preserves every equality and repetition, gives an upper tail of .983. Its strongest control (218, before, run 14) is also unreadable after inspecting all nine panels in power.json. The inverse relabelling replay passed. This diagnostic flagged 24/24 main positives and 1/24 negatives.

## Limits

All primary cells completed. The two solver time limits described above apply only to supplemental bounds. The shipped 17 JSON receipts total 537,168 bytes, largest 186,495. Run `python -B scripts/work/W579/check.py` from the repository root for the quick standard-library check before regenerating time-limited receipts. It checks the stored score counts, 2,044 threshold witnesses, price certificates, interval forests, forced paths and vertex certificate. The C++ binaries are rebuildable and were removed after use.

The negative result concerns the five printed spellings, one shared reset, the W004 ranks, the stated cursor step and the two swap timings. The historical account motivates an order. It does not specify those spellings as a key. The nine panels and the previously known repeated patterns are public inputs. None was a held-out prediction. The order and N1 tests were the only decision tests. No exploratory compatibility check can turn a five-character run into a reading.

The broader bounds specify which constraints they relax. They count rank membership, copy relations or compatible verse spans. None measures semantic coherence. A 30-rank ceiling assumes uppercase letters and space. Punctuation, other alphabets, nonshared state or a different clock can invalidate a proposed interpretation of that ceiling. The copy limits assume equal plaintext ranks at fixed positions. Gaps, intervening edits or unrelated sources can explain failed equalities. There is no family exclusion for changing alphabets generally, no fitted unknown-key recovery and no gate claim.

## Next

No further literal Sun Quest trial is warranted from these data. A separate structural follow-up could ask how many clock offsets of one cell would be needed to evade the copy bounds, using the existing interval certificates (estimated 45–60 minutes). It would test alignment sensitivity only.

WORK_SUMMARY id=W579 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
