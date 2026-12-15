# W820 — Can the previous card reorder each letter’s spellings separately? (Codex worker, GPT-6, 2026-12-15 03:42:06–2026-12-15 04:41:20 UTC)

## Result

**NOTHING for W820.** No keyword setting finished even one panel. Even with completely free orders, the most permissive requested split into 16 classes forced at least 50 ranks to be sole spellings. Only 27, 30 or 37 letters were available.
Every common generator start also failed, even allowing rounding to change on each visit and any slot modulus from 1 to 16.
With the original starts the first working moduli were 70, 65 and 45 respectively. Comparable sizes also worked on rearranged data.
The contradiction concerns sharing the same orders. Different families of panels can use different orders successfully. These are anonymous groupings and give no readable text.

## Test as fixed before running

[W820](IDEA_QUEUE.md), batches 56, 46 and 47. Owner-directed Tier 1 test on nine public, previously studied panels. Targeted searches of notes/IDEAS.md and data/research-map.json for predecessor classes, previous-card rank orders, spelling books, ordinal ranks and homophone pools found related rotating and refill rules. [W732](WORK_W732.md) tested fixed orders and separately orders by **panel** over all phases. [W775](WORK_W775.md), [W795](WORK_W795.md) and [W809](WORK_W809.md) move the reading origin. Here the rank always belongs to the same letter. Its position within that letter's list can depend on the previous card, independently for every letter.

* Compare data/derived/messages.json with base-five reconstruction from trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json from identity with p=2147483647, seed 234899046, s ← 16807s mod p before every draw. R(m) rounds (m−1)s/p half up, F(m) floors ms/p. Descending i from 82 swaps with R(i+1) down to 1. Check c0 from slots 74..82, 66,5 and the two 24/20 body openings. Use D9 after nine draws at 1465118639, D after 82 at 278659395 and D after one R(1) at 1914101305. Reset per panel at raw c1 and separately c3, keeping prior fields external. Advance from the matched stop once per clock starting at t=0, including singleton visits. Use R or F throughout.
* Initial bar g=B[0] at c1 or retained c2 at c3, then last printed glyph. SD reads rank y from fresh B deleting g stably. M begins at B with g swapped to top. Read slot r>0 as y=r−1, swap with top, rotate tail left by zero (U0) or r (U1). A barred read rejects. Compare W721 streams and physical replay. Always h=slot in **fixed** B of g modulo q. Thus 3 stops × 2 frames × 3 readers × 2 draws = 36 settings before books or classes.
* Literal first at q=8. Cross W709 EN27 and FI30 group, layers and cycle allocations of 82 ranks with all eight W709 KEYWORDS. For ordinary zero-based letter j with m copies sort ranks ascending, rotate left by ord(word[(h+j) mod len(word)]) modulo **m**, use the draw as zero-based index. Check every legal prefix including the frame and first failure independently. Read every complete panel. Require sustained English or Finnish under one setting, exact independent re-encryption of all nine including frames. Stop widening if credible.
* Then anonymous decisions for q=2,4,8,16 and A=27,30,37 nonempty sets. No text fitting, keep witnesses only in memory. For each size m=2..56 (m≤83−A) reject a rank with inconsistent ordinals within any h. Join remaining ranks unless both need the same ordinal in some common h. Include unseen ranks. Peel degree below m−1 to stability. An m-clique works because each class's partial one-to-one assignment extends to a permutation. Count forced singletons. Reject if the union of possible nonsingletons has fewer than 83−A ranks, or a stronger verified bound suffices. Otherwise seek disjoint cliques saving exactly 82−A groups, m−1 per clique, the rest singletons. Require a second construction of conflicts from pairs of visits and independent search or replayable bounds for every negative. Verify positives by completing the orders and spelling forward. A solution for a divisor of 16 copies to q=16 by reducing h, so a rejection there covers all listed divisors for the **free** model. Check this on plants.
* Controls first. Compare with exhaustive small partitions and orders, including unused ranks, cross-class reuse and overlapping incompatible choices. Check ≥48 bilingual nine-panel practice packets, supplied orders and letters, all readers and stops, both draw types, literal and arbitrary order. Normalize the full local data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately, NFC uppercase, collapse runs outside A–Z (also ÅÄÖ for FI) to one space, trim, space last. Use Python Random streams labelled by 820 and arm. For each arm, language and k=1..4, run 2,000 forks cycling settings with 20 shared letters, k substitutions to independently chosen different letters then common suffix. X₄ counts from first difference to start of first four equal glyphs, censor >40. Expect rapid permanent returns possible on SD after one equal glyph, no guarantee on M as the tail can still differ. Report medians and share ≤4.
* Repeat on eight common glyph permutations from c1 on keeping c0 and eight common deck-head permutations of slots 0..73 keeping the deal. Keep generator instructions, use retained c2 on relabels. Descriptive only. Per route budget 1,800 CPU seconds on Eyes and 600 on comparisons. NOTHING requires literal misses and checked exclusion of every free Eye case with controls passed. Compatibility alone is UNCLEAR. Any cap, unchecked negative or failed control leaves its scope UNKNOWN. No recovery gate, fitted reading or statistical promotion.

<details>
<summary>Follow-up rules recorded before each extension, in run order</summary>

### Follow-up 1 — every common generator start

Fixed after the 432 Eye decisions failed at the local size test. Release the matched stop, keep the same decks and clocks. At q=16 test every nonzero Park–Miller start for each of the 12 rank traces and both samplers. A negative covers all listed divisors and both named D stops. Test once per phase for A≤37 with m≤56, relaxing the exact size ceiling if useful. If a rank has visits in one class straddling 1/2, and one there outside [1/4,3/4], it must be single. Even sizes split at 1/2 and the widest odd central bin is R(3). Combine these W732 quarter tests across classes per rank. On survivors try exact local sizes, charge bounds, or the union compatibility graph. Any independent set of ranks in that graph needs as many distinct letters. Require two complete traversals with independent counts and conflict checks for exclusions. Verify on small full cycles against scalar counts and exhaustive decisions, at seam positions and on full-length supplied English and Finnish practices with delays. Check matched comparisons on the same initial phase window of 65,536 per trace, extend only if resources permit. Keep witnesses in memory, no reading or fitted recovery. Report uncovered phases as UNKNOWN. This and later extensions cannot regrade the main result. Use remaining route allowances including prior work.

#### Follow-up 1a — speed up the survivor check

The first small-cycle check caught a fixed array for nine columns when adapting W732 to sixteen. Correct both the array and the input limit before any Eye run of this extension. Stopped the long practice-window attempt to conserve comparison CPU, used delays through 256 and the exact planted phase instead. After a 65,536-start pilot, add the following common lower bound before the exact size fallback. Let d be the largest same-class draw span of a rank in integer states. For either sampler m>1 needs d(m−1)<p. Thus m≤1+floor((p−1)/d) when d>0. Cap at 82 and use 1 for quarter-forced ranks. Sum 1/m_upper over all ranks rounding each down to millionths, reject only if >37. For other widths compare to that width. Compare extremes against pairwise spans and direct inequalities against R(2),R(3). Otherwise keep W732's per-size rejection separately for each A and sampler. Repeat controls on the final implementation.

### Follow-up 2 — one independent order for every preceding glyph

Fixed while the phase traversals run. Return to the matched stops and give each of the 83 previous cards a class to itself. This is the loosest possible previous-card rule with a fixed rank partition and one fixed sampler. Every partition of the predecessors, including arbitrary classes unrelated to slot remainders, copies to these 83 classes. A rejection here covers all of them. A positive need not copy back. Test the same 36×3 cells and 16 comparison packets, retaining the actual c2 at c3. For each rank take the largest possible size after peeling. Sort these limits. Relax compatibility and allow any group up to each member's limit. Greedily group the smallest remaining limit with as many immediately following ranks as it allows. This minimizes group count in the relaxation. One can fill the group containing the most restricted rank to capacity or exhaustion by moving ranks out of later groups, then exchange any skipped smaller limit for a larger included one without violating the other group's capacity. Recurse on the suffix. Check against a second bound by suffix dynamic programming. Try exact disjoint groups when necessary, respecting that accepting size m need not permit a smaller size. Require an independent check or proof replay for every rejection and completion plus forward spelling in memory for every compatibility. Check small exhaustion and true groups on ≥48 bilingual practices. Only verified decisions count. Initial cap 50,000 branches per cell with optional deepening inside the same total CPU limits. UNKNOWN on caps. No statistical claim, no text inference. Compare the original q=16 singleton demand against a separate scalar check as well.

#### Follow-up 2a — defer the easiest ranks

The initial 83-class search left 25 of the 108 Eye cells unresolved. Before deepening, separate a subset of ranks with few viable sizes from the rest. In a relaxation let unrestricted filler ranks complete any compatible partial group independently. They may even be reused. Choose one remaining restricted rank, try every allowed size m and every compatible subset of the other remaining restricted ranks sharing that group. For an upper bound on the number of sites covered by k groups, keep only maximal subsets at that m. Moving another compatible rank into the group can leave a free space in its old group without invalidating the relaxation. Extra groups may be entirely fillers. For a further safe upper bound on m use any proper coloring of the size-m compatibility graph. If even the relaxed maximum total is below the required rank count, reject, checking by a second traversal or direct proof replay. To confirm compatibility, try completing proposed groups with actual unused ranks and checking every visit by independent forward spelling. A failed completion does not reject. Check against finite enumeration and supplied bilingual controls. Keep the same caps in CPU time, give the Eyes priority, revisit comparisons within the remaining comparison budget.

#### Follow-up 2b — complete the large groups

With ten Eye cells still open, try more restricted ranks in the same bound. Before accepting a size, check that its graph actually has a clique of that size. For an upper bound on the number of seats in a group containing given ranks, require that these members have enough mutually compatible neighbors, using a coloring cut or exact clique search. Replay by a second vertex order and independent visit conflicts. In the positive search choose group sizes and constrained members jointly, reserve larger sizes for the remaining ranks, and check disjoint completion. A partial solution remains UNKNOWN, keep confirmed positives only after physical spelling. Validate the strengthened implementation by small exhaustive decisions and ≥48 fresh bilingual packets. Try unresolved comparisons within budget.

#### Follow-up 2c — assign a cost to using the same ranks

Six Eye decisions still open. Try fractional cover bounds. Give every active rank a weight. If every legal m-clique, including each singleton, has total weight at most D, a partition into k active groups has total weight at most kD. Search for such weights by linear optimization over a growing list of legal groups, using maximum-weight clique searches to add missing constraints. Accept a negative only with **integer** weights, strict total excess, separate graph construction and independent exact verification that no legal clique exceeds D. Floating point suggestions alone earn no credit. Try disjoint covers using groups found while adding constraints. Verify any complete cover physically. Compare with tiny exhaustive decisions and a fresh bilingual batch. Keep failures to find a certificate or cover UNKNOWN. No statistical or plaintext interpretation.

#### Follow-up 2d — branch on the remaining whole groups

One verified price bound rejected a further case. To distinguish an exact cover from a fractional one, try starting the linear calculation with legal pairs and use a steadier pivot rule. Where weights meet the tested integer bound on each clique, a chosen group must leave weight no greater than the number of remaining groups times D. Use this test recursively on whole groups or restrict a rank's permissible group sizes, recomputing the weights as needed. For any further numerical exclusion require exact verification on the branch and checked exhaustion of all children. Separately try to construct covers from nearly tight groups, including large complementary cliques. Any missed cover in this construction is UNKNOWN. Recheck small cases and supplied positives. No regrading of earlier controls.

### Follow-up 3 — smallest working slot modulus

Fixed after testing both extremes. For each A find the smallest q in 1..83 admitting **any** of the 36 matched settings, or bracket it if some decisions are capped. This covers all positive moduli because the 83 card indices are 0..82. Do not assume feasibility is monotone except under divisibility. All original conventions apply, with no keyword or letter names. For two visits to one rank, a disagreement at size m forbids m for every divisor of the difference of the two predecessor slots, including all q when the difference vanishes. Evaluate all q independently a second way by grouping the slots and checking extrema. Apply the sorted capacity bound, then previous graph filters and exact checks as needed. Check smaller moduli first. Once any compatible setting is verified, larger moduli need not be searched for that A. Include all sixteen comparison packets using the same bounds and limited completion attempts within the comparison budget, and ≥48 fresh bilingual positive controls across intermediate moduli. Test the arithmetic exhaustively on small schedules. Only report an exact minimum where every smaller q is excluded and a complete forward-checked witness exists at that q. Unresolved cells are UNKNOWN. No statistical claim.

### Follow-up 4 — all small moduli, every start, flexible rounding

After the matched-stop minima, test the stronger counter-hypothesis that the sampler itself changes on each visit. Keep one common nonzero start per packet, but allow either F(m) or R(m) **independently at every visit**. This includes every floor((m−λ)u+λ/2) for 0≤λ≤1 and u=s/p, since the argument varies between the two endpoints by less than one. Test q=16 down through 9, covering q=1..16 by divisibility. Same 12 traces, all p−1 starts per trace. W732's quarter obstruction still holds because even m split both samplers at 1/2, and the central odd bin union still lies in [1/4,3/4]. On phases below 37 forced ranks, intersect allowed ordinals per class and size, then use sorted capacities and/or reciprocal charges. Test all m through 56, including unseen ranks. A bound over 37 closes A=27,30,37. A survivor of the relaxation is inconclusive. Require independent forward/reverse traversals, threshold checks, direct small prime cycles, supplied practices with mixed draws, and the 65,536-start comparison window. Count active work against prior per-route budgets, stop with partial coverage if necessary. No change to the original decision.

### Follow-up 5 — must the classes follow slot remainders?

Fixed before testing classes chosen freely. With the matched stops and one sampler throughout as in the main test, replace slot modulo q by **any one common function** from the 83 previous cards to at most q classes. Do not recover text. For a fixed compatible rank partition from Follow-up 2, put an edge between predecessor cards if they have visits to the same group where equality of the ranks differs from equality of the ordinals. Check loops. Two cards with this conflict cannot share a class. A proper coloring supplies a valid class assignment since the union of each group's ordinal demands within one color is a partial injection. Thus at a fixed rank partition this is exact. A successful coloring settles existence in the free-class family, whereas a failure here does not exclude other rank partitions.

Recreate the already verified 83-class Eye witnesses in memory. Use the first verified 83-class witness per alphabet per comparison packet from the initial cover pass where available. Also check the three Eye minimum-modulus witnesses. Try greedy saturation coloring with varied tie breaks and bounded search or local changes, testing 16, 8, 4 and 2. Verify successes independently by class/order completion and physical spelling. Report only counts and upper bounds. For fixed-cover lower bounds require a verified clique or exhaustive search. Before the test compare tiny colorings with direct merging and check true colors on at least 48 bilingual cases with random previous-card maps. Use CPU time remaining after the scans, primarily on Eyes. A timeout or failure to color any selected witness is UNKNOWN for unrestricted partitions. No fitted plaintext, statistical claim or regrading of the modulo-class result.

### Follow-up 6 — keep only the numbers of spellings in the six books

Free-group compatibility at large q may require implausible group sizes. Keep **only the multiset of sizes** of each W709 allocation. Allow arbitrary assignment of ranks to these groups, arbitrary orders for each actual previous glyph, the three matched stops and either sampler throughout. These 36×6 named cells include aliases. Every smaller predecessor partition copies to this one. First test whether the forced singletons fit, then whether the 82 ranks can even be assigned to the required sizes by matching, ignoring interactions within a group. Verify rejections by explicit deficient subsets of sizes or direct conflicts from pairs of clocks. A passing relaxation stays UNKNOWN unless completed and checked. Compare all sixteen packets and supplied controls using actual book shapes. Report the first failing bound, no text inference or change to the original rule.

### Follow-up 7 — can any shared draw tape save the six supplied layouts?

Keep the original supplied 82-rank W709 groups, layers or cycle membership but drop both the keyword and the generator. Allow arbitrary within-letter orders at q=16 and separately q=83, with one arbitrary common u[t] in [0,1) per clock and either R or F throughout. This differs from W795's shared starting place in a whole book. Remove all letter names before the decision. For two visits to the same group in the same class, require equality of the two draw bins exactly when ranks coincide. These pair constraints suffice by the same partial injection argument. Collapse the half-open unit interval into the common refinement of the finitely many exact bin cuts. Branch on clocks or bin choices with propagation and independent replay. Check every compatibility by spelling ranks forward, and use an independent search or verified contradiction for each negative. Also try the relaxation of an independent digit for each (clock, size) to distinguish cross-size contradictions where useful. Test small exhaustive schedules and ≥48 fresh bilingual practices. Run all 12 traces per packet, both samplers, six layouts and both class counts. Reuse stop aliases, prioritize Eyes, cap comparison work within the remaining budget and mark any unfinished cells UNKNOWN. No text output, fitted recovery or new significance claim.

#### Follow-up 7a — isolate the actual draw conflicts

All 288 Eye cases failed even in the independent-digit check. At q=83, for each of the 72 reader/layout pairs verify which sizes fail independently. Collapse equality paths within each size. Look first for two different ranks forced to share a digit (including at the same clock), then for a verified clique larger than the number of digits or an odd cycle for two digits. Use exact graph coloring for remaining cases. Check whether a **separate digit per clock and letter group** rather than per size already fails. If possible provide a short checkable example using ranks and clocks only. Verify small cases by direct enumeration and true schedules. This stronger relaxation does not rely on any generator or scalar order.

### Follow-up 5a — vary the rank partition and the previous-card classes together

All selected rank partitions needed more than 16 classes, but those partitions were chosen without trying to save classes. Before testing alternatives, keep their group sizes and allow rank exchanges simultaneously with arbitrary reassignment of predecessor cards to classes. Use only anonymous conflicts. Score one per pair of visits to a common group and class for which rank equality and ordinal equality disagree. Search for zero by bounded local changes on all 62 selected Eye covers, initially at 16 classes, then at smaller counts where useful. Require independent explicit conflict checks, order completion and full physical spelling. A positive suffices to show such partitions exist for that setting and all larger free class counts. No exclusion or statistical credit for failing to reach zero. Check the incremental calculation against direct counting on practice data, include random-map positive controls and repeat on the first selected comparison covers within time. Cap the new work at 300 CPU seconds on Eyes and 35 on comparisons, within the prior route ceilings. No lettering or text scoring.


### Follow-up 8 — may two families of panels use different orders?

Before the new test, return to q=16 and the matched stops. Try every nonempty split of nine panels into two unlabeled families (255, fixing E1 on the first side). Each family gets its own independent ordering of each letter in each previous-card class. Both families share one unknown grouping of the 82 ranks, B, frame, reader, sampler and stop. Apply the same exclusions to the pair (family,h) and replay capacities by a second calculation. Check all 36 settings and three widths, earlier q covered by divisibility. Test small exhaustive schedules and ≥48 fresh bilingual positive packets with distinct paired orders. Repeat the local bounds on comparisons if budget permits. Deepen Eye survivors by the same verified cover methods. A failure only closes the fixed two-order interpretation. A compatibility requires physical spelling and does not indicate readable text.

#### Follow-up 8a — how many sets of orders are enough?

All two-family splits need at least 40 letters by the relaxed size bound. At q=16, try the remaining partitions of the nine panels into 3..9 nonempty unlabeled families, allowing any complete panel partition. Preserve all other assumptions of Follow-up 8. Precompute blocked sizes for every subset by two routes, union across the parts and check the sorted bound for each alphabet. Seek the first number of families with a verified witness for each alphabet across all 36 settings. Use harder bounds and disjoint covers where necessary. A nonconsecutive bracket is reported as bounds, with intervening cases UNKNOWN. A solution copies to any refinement of that partition. Repeat on practice controls and comparison packets within the remaining budgets. Do not retain any fitted assignment.

#### Follow-up 8b — preserve the known opening clusters

The first verified family counts are small. Test whether separating panels with identical long openings was necessary. As a constraint on panel sharing, give each distinct prefix of length L from c1 its own family, common across panels. This is a label supplied from outside the encoder, without a claim that the encoder looks ahead. Keep q=16. Check L=0,3,6,10,21,25 at the known changes of the prefix tree, and verify that no other cut through 25 changes the partition. Any coarser labeling consistent with keeping equal prefixes together can copy to that partition. For each alphabet find the least L admitting a verified cover under any of the 36 settings. Test the separate partition into consecutive triples as well. Reuse disjoint covers and verified bounds, and rerun the six prefix partitions on the corresponding panel indices of comparison packets within budget. Check ordering-table dispatch on fresh practice cases including more than 83 combined classes. Count only complete forward-checked witnesses and replayed negatives, otherwise give bounds.

#### Follow-up 8c — check the six-glyph split separately

Only after looking at the seven index partitions × three widths in 8b, the six-glyph split at 37 has all 16 comparisons compatible and all 36 Eye settings rejected. Independently recheck every Eye setting by integer price proofs and full-group decisions or replayed bounds, including the four that needed the stronger clique check. On fresh comparisons, cycle between the two packet types for up to 128 of each, using streams 820/freshG and 820/freshB. Try the 18 rounded settings first, then floor if needed, with the most frequent prior witness settings first and no exclusion from a search miss. Require full physical replay. Count lower bounds on compatibility, keeping any unknowns separate. Limit to 15 additional CPU seconds on comparisons. Descriptive only because of selection, finite null menus and the solve caps. No new statistical SIGNAL regardless of counts.

#### Follow-up 5b — one remaining color interval

One of the 62 fixed Eye partitions still has an interval of 26..29 after the first 100,000-node search. Deepen just that coloring check to ten million nodes. Replay the upper bound physically. A cap cannot improve the lower bound except via a complete search for a smaller coloring. The verified clique already excludes 16 for this fixed partition.

#### Follow-up 2e — portable proof check

Export the integer branch proofs for the six tight 83-class exclusions and four price-dependent first-modulus exclusions, without changing any decision. Check each tree by a separate verifier rebuilding the allowed groups. At each split visit both alternatives and at each leaf verify the weight excess and all clique inequalities. Retain only proofs that pass. Earlier results depend on the original checks, with any discrepancy requiring investigation. No comparison reruns for this export.

</details>

## What was run

Reproduce from the root with `sh scripts/work/W820/run.sh`. Stock Python 3.9.6 with bytecode off, clang++ C++17 -O3, no downloads or installs. [Scripts](../../scripts/work/W820/) and [compact receipts](../../results/work/W820/) use the same stems where possible. Bulk builds go to generated/work_W820/. The driver orders the jobs for replay. In the original work some independent jobs overlapped. There were at most two CPU-heavy processes. Times below are CPU seconds unless stated. Comparison and search caps can change what remains UNKNOWN on a slower machine.

* `model.py` imports the W732 clock helpers, W721 rank readers, W713 checks and W709 allocations. The three stop labels D9, D82 and D83 mean 9, 82 and 83 calls. D82 and D83 share B and their rank traces, with different tapes. M F2 starts at c3 and F3 starts at c1. There are 12 distinct rank traces, 36 matched settings, 48 distinct literal order tables. The Eye lengths after c0 are 98,102,117,101,136,123,118,119,113. The two starts consume 1,027 or 1,009 calls over all panels. Both input routes agreed on every event. The 24/20, 9, 5 and 2 opening checks passed.
* `practice.py` ran small exhaustion in 2.66 s and known positives in 9.41 s. The edit experiment took 41.42 s for 96,000 forks. Control streams are Python Random with strings beginning `820/` and the task name, with the language, reader and edit count included for forks. Each arm uses 2,000 **per reader** per language per edit count. The literal settings cycle through 288 configurations per reader and language. The other arm cycles 48 configurations with fresh unequal groups and independent permutations.
* Literal trials took 13.85 s including all comparisons. [literal.json](../../results/work/W820/literal.json) stores first failed zero-based clock by setting, book, panel, with −1 for a barred initial read. `decision.py`, `check.cpp` and `graphs.hpp` took 2.84 s for the Eyes and 44.87 s for comparisons. Route A uses ordinal extremes and lists the ranks using each bin. Route B compares all visits in a class in pairs. They agreed on the full graphs before peeling and on the survivors of simultaneous removal versus a queue. [main.json](../../results/work/W820/main.json) records the first rejecting bound at every width. `audit.py` reconstructs the literal and singleton checks separately.
* `orbit.py` adapts W732's reordering calculation inside generated storage, placing each class's clocks in a separate row. The original source is unchanged. The two routes took 137.91 and 161.19 s. The 65,536-start pilot was included in the eventual full coverage, with no new credit. The separate comparison window uses the same initial draw 234899046. `mixed.py` and `mixed.cpp` use the W732 masks, with an independent test of the surviving phases for each draw convention allowed in Follow-up 4.
* `full.py` and `cover.cpp` start with 50,000 calls per direction including partial cliques. `defer.py`, `deepen.py` and `retry.py` deepen only unresolved decisions. See [full](../../results/work/W820/full.json), [defer](../../results/work/W820/defer.json), [tight](../../results/work/W820/tight.json), [joint](../../results/work/W820/joint.json), [price](../../results/work/W820/price.json), [steady](../../results/work/W820/steady.json), [whole](../../results/work/W820/whole.json) and [retry](../../results/work/W820/retry.json) for separate runs and caps. The last retry changes the number of proposed groups per size to one. Each positive was spelled through the physical deck with its own complete orders. No witness or proposed reading was retained.
* `moduli.py` checks the size bounds at q=1..83. `frontier.py` uses increasing q within each width and stops that width at a witness. [edge0](../../results/work/W820/edge0.json) tries fast bounds and positive constructions, [edge1](../../results/work/W820/edge1.json) deepens unresolved cells, [edge2](../../results/work/W820/edge2.json) is comparison-only. The first and second passes on Eyes took 0.73 and 0.65 s. The three comparison slices check elapsed CPU between calls at 2.5, 2 and 4 s per packet.

## Results

### Literal and free orders

**0 of 1,728 settings completed even one panel.** No complete Eye text to read. Of 15,552 panel trials, 11,115 failed immediately. Only 332 settings survived one call on every panel, and none survived four calls on all nine. The longest single-panel prefix was eight, attained 11 times. For example D82 M F2U0 F, EN layers, LUMIKKI on E1 first fails at t=8. Previous slot 50 gives h=2. The group has size four, the draw and left shift both equal one, so rank 55 is required and 67 occurs. A matching prefix has no status as plaintext. All 16 comparison packets also had zero complete panels, with longest prefixes 7–11.

For a proposed size, a rank visited at two different ordinals in one class cannot belong to that size. This holds regardless of how its potential partners are chosen. Conversely, if m eligible ranks make no competing claims on an ordinal in a class, their required positions are all distinct. Pair the unused positions arbitrarily with the still unplaced group members. Doing this separately for each class and group gives whole lists, so disjoint cliques plus the remaining singletons are sufficient. At least one group must be nonsingleton because A < 82. Therefore A forced singletons already rules out A letters.

|q|Forced by one rank's visits|Forced after peeling|Lower bound on letters from largest surviving sizes|
|---:|---:|---:|---:|
|2|78–82|79–82|81–82|
|4|74–81|77–82|80–82|
|8|64–75|66–78|74–80|
|16|50–67|52–69|61–76|

Ranges are across 36 settings, relaxing the largest allowed group to 56 for all three widths. For the last column each rank pays the reciprocal of its maximum remaining size, rounded only after summing exact fractions. In a true grouping the reciprocals of actual sizes sum to the number of groups. Even before peeling, **all 432 Eye decisions failed**. No cover search was needed there. All 82 ranks were seen on every Eye trace.

For d dividing 16, reduce the 16-class index modulo d and copy the order from there. The result gives identical ranks on the same calls, including the first bar, hence identical glyphs by induction. This includes 1, 2, 4 and 8. It gives no such inference for 3 or 5 or for a separately recalculated keyword shift. Every smaller-class practice case replayed at 16, and the graph inclusions were also checked directly.

Of 6,912 comparison decisions at the original four q, 6,840 failed at the same local test. Another 72 were barred at the first event in G1. The minimum forced count at q=16 was 46 for both types of comparison. This contradiction is informative about the proposed rule and is common on rearranged data.

### Controls and returns after edits

[controls.json](../../results/work/W820/controls.json) records 2,418,394 ordered books in 25,484 tiny decisions. Both searches agreed with exhaustive enumeration on 12,455 positives and 13,029 negatives. Five negatives required going beyond the reciprocal bound. For example, with four ranks and denominator 11, one class seeing draws 9,2,2,2 respectively allows three pairs, all involving rank zero. No two are disjoint, and the last three cannot share a larger group. This works with both samplers.

All 144 supplied nine-panel packets passed, 36 per language per arm. There were 146,592 calls including 19,449 singletons, 142 packets with unseen ranks and 36,729 unused class positions in nonsingleton groups. Every packet reused some letter's ordinal on distinct ranks across classes. The 324 checks of original or refined class orders also verified completed orders, including unused positions.

Each cell below gives **median X₄ / share ≤4**, with the count out of 2,000 in parentheses. The censored median >40 means at least half the forks had no observed return by 40. U0 and U1 refer to the moving deck.

|Orders|Language|Reader|1 edit|2 edits|3 edits|4 edits|
|---|---|---|---:|---:|---:|---:|
|Keyword|EN|SD|3 / 69.75% (1395)|4 / 60.75% (1215)|5 / 46.10% (922)|6 / 26.75% (535)|
|Keyword|EN|U0|2 / 70.10% (1402)|3 / 59.95% (1199)|5 / 44.10% (882)|7 / 27.80% (556)|
|Keyword|EN|U1|>40 / 1.25% (25)|>40 / 2.70% (54)|>40 / 1.85% (37)|>40 / 1.40% (28)|
|Keyword|FI|SD|3 / 69.40% (1388)|4 / 58.85% (1177)|5 / 44.45% (889)|6 / 29.10% (582)|
|Keyword|FI|U0|2 / 68.35% (1367)|4 / 55.90% (1118)|5 / 41.80% (836)|7 / 26.40% (528)|
|Keyword|FI|U1|>40 / 1.40% (28)|>40 / 2.80% (56)|>40 / 1.95% (39)|>40 / 1.10% (22)|
|Free|EN|SD|2 / 90.30% (1806)|3 / 81.30% (1626)|4 / 67.95% (1359)|5 / 42.45% (849)|
|Free|EN|U0|2 / 72.00% (1440)|4 / 53.05% (1061)|7 / 36.45% (729)|10 / 18.05% (361)|
|Free|EN|U1|>40 / 1.15% (23)|>40 / 2.15% (43)|>40 / 1.25% (25)|>40 / 1.05% (21)|
|Free|FI|SD|2 / 89.90% (1798)|3 / 81.60% (1632)|4 / 67.05% (1341)|5 / 41.75% (835)|
|Free|FI|U0|2 / 75.00% (1500)|3 / 59.50% (1190)|6 / 41.55% (831)|9 / 24.50% (490)|
|Free|FI|U1|>40 / 1.50% (30)|>40 / 1.80% (36)|>40 / 1.50% (30)|>40 / 1.15% (23)|

For example, the free EN rule after one edit returned by four in 90.3% on SD, 72.0% on U0 and 1.15% on U1. These are descriptive practice rates. A short equal run on M can end again because other slots can still differ.

### Follow-up 1 results — the starting point is not the obstacle

There are 2,147,483,646 possible nonzero first draws. Advancing once gives a bijection from the corresponding starting states. The generator has this full period by trial division for p and modular powers at every prime divisor of p−1. Both traversals verified the cycle end, sum and sum of squares modulo 2⁶⁴, including the final partial page. The reverse traversal reverses candidate order while keeping each message's time forward. The [forward](../../results/work/W820/orbit_forward_eyes.json) and [reverse](../../results/work/W820/orbit_reverse_eyes.json) histograms and rejection stages agree for every trace.

At q=16 there are 25,769,803,752 trace/start combinations per sampler and width. A simple quarter obstruction sometimes forces only 26 singletons, so it alone would not have answered the question.

|Letters|Quarter test rejects|Span or exact size test rejects|Unresolved|
|---:|---:|---:|---:|
|27|25,769,803,748|4|0|
|30|25,769,803,562|190|0|
|37|25,769,313,726|490,026|0|

Counts are identical for R and F. The corrected control builds checked 22,080 tiny decisions including 3,738 positives, comparing histogram counts and verifying that at least that many possibilities remained. They checked 192 packed windows including each true phase individually on 48 delayed bilingual packets. Those windows check candidate phase placement, without recovery or blind-test credit. The control driver for the first long-window attempt was interrupted deliberately. A command to see whether its own child was still active was denied by the sandbox. No process list was obtained.

### Follow-up 2 results — keeping the full previous glyph

With an independent order per preceding glyph, **59 of 108 Eye cells work** as anonymous rank partitions. Every other cell has a checked exclusion. In particular every 37-letter case works, including all U1 readers whose practice returns were slow.

|A|SD / 12|U0 / 12|U1 / 12|Compatible / excluded|Glyph permutations, compatible / excluded / unknown|Deck permutations, compatible / excluded / unknown|
|---:|---:|---:|---:|---:|---:|---:|
|27|5|1|0|6 / 30|46 / 216 / 20|53 / 217 / 18|
|30|8|5|4|17 / 19|150 / 122 / 10|156 / 125 / 7|
|37|12|12|12|36 / 0|274 / 7 / 1|273 / 15 / 0|

Comparison columns omit six barred settings per width for G1. The positive counts alone already demonstrate that compatible books are common on rearranged data.

The first two searches each choose a rank and branch over compatible partner sets with the required savings. They use different pivot orders, different graph constructions and a greedy versus dynamic capacity bound. After this pass 53 Eye cells had witnesses, 30 had exclusions and 25 were UNKNOWN. The next three passes assigned the difficult ranks first, allowing placeholders in the bounds. Their respective new counts (positive, negative) were (6,9), (0,3) and (0,1). The upper bound on the number of seats uses a traversal that can skip nonmaximal choices, verified by a second traversal including them for rejections. Maximality here concerns only filling a partially occupied group of an already chosen size. It never asserts that a clique at size m is valid at another size.

For the last six exclusions, `price.hpp` proposes integer weights in millionths from a linear program with generated clique columns. D=1,000,082. The independent graph checker branches on a rank being in or out and bounds an m-clique by the sum of the m largest color maxima. It verifies that no clique exceeds D before any exclusion. The price and steady passes each closed one case. The latter adds compatible pairs at the outset and changes the numerical pivot tie break. For the other four, `whole.cpp` tried one nonsingleton size of a particular rank versus all its other sizes, allowing the singleton on **both** branches. Numerical suggestions only choose the split. Every leaf needs a proved excess of integer weight. Three cases closed and one had an unresolved leaf. The last, D9 M F2U0 F at 27, closed on retry with 11 nodes and 6 proved leaves. The total for all eight passes was about 14 CPU seconds on Eyes. Earlier capped results remain in their original files.

Each added solver was checked on 1,999 tiny decisions and 72 bilingual practices, including 11 small negative decisions needing actual search in `full.py`. The finite checks compare every claimed decision with direct enumeration. A failure to find a practice grouping is inconclusive. The initial pair of searches found a cover for all 72 supplied positives between them. The later price checks were designed primarily for exclusion. The steady and whole practice passes found no covers within their small positive budgets and falsely excluded none. On the tiny cases the whole pass left 444 open, with all 1,555 decisions correct. This is a one-sided use of those checks.

### Follow-up 3 results — exact first working moduli

All three first witnesses use D82, SD, c1 and R. Each requires a different free partition. The two independent slot calculations tested 2,988 trace/modulus combinations before the three widths. For a fixed size, a pair of visits to a rank either agrees or gives an immediate list of forbidden divisors. Grouping by actual remainders produced the same sets of permissible sizes.

|A|First q passing local capacity somewhere|First q with verified cover|Lower-q settings|Excluded by local capacity|Further verified exclusions|
|---:|---:|---:|---:|---:|---:|
|27|63|70|2,484|2,473|11|
|30|51|65|2,304|2,281|23|
|37|39|45|1,584|1,569|15|

The last column includes 38 exclusions by the placeholder bound, seven after the stronger clique checks and four by checked weights or branching. [moduli.json](../../results/work/W820/moduli.json) records all lower bounds. No inference that every larger q works is needed. The 49,152 small modulus decisions included 22,428 true positives and 22,432 sound capacity rejections. The 72 bilingual test packets supplied 256 successful checks across multiples and the full-card refinement.

Out of 16 comparison packets, the minima were exact on 13, 16 and 13 respectively. At A=27, exact values included 61 and 74. G0, G5 and B1 remain in [67,68], [67,73] and [71,72]. At A=30 all lie from 54 through 66. At A=37 exact values included 39 and 49. G0, G6 and B5 remain in [42,43], [41,44] and [45,47]. Each Eye minimum falls inside its corresponding comparison range. No distributional claim is needed.


**Portable verification of Follow-ups 2–3.** [proofs.json](../../results/work/W820/proofs.json) contains the six last full-card exclusions and all four price-dependent exclusions below the first working moduli. Run `sh scripts/work/W820/build.sh check` then `python3 -B scripts/work/W820/proofs.py replay`. The preorder tree uses 1, rank, size for a split, with the size-only branch first and singletons available in both branches. A zero starts a leaf of 82 integer weights indexed by rank. All 55 leaves checked separately using Python integers and a different coloring bound. Generation took 5.69 s and checking 8.99 s.

### Follow-up 4 results — independent rounding choices

**No common start works for any modulus 1 through 16.** Every positive q≤8 has a multiple in 9..16. Every phase of each of the 12 traces was tested separately at all eight larger moduli, totalling 206,158,430,016 combinations per traversal. This includes all fixed-sampler tests, without counting every sequence of rounding choices as a separate sample.

|q|Trace/start pairs needing the second test|Smallest capacity bound among those pairs|Left open|
|---:|---:|---:|---:|
|16|490,026|44|0|
|15|80,776|46|0|
|14|14,904|49|0|
|13|2,354|50|0|
|12|210|52|0|
|11|26|54|0|
|10|2|55|0|
|9|0|—|0|

The second test was necessary on 588,298 pairs. The [forward pass](../../results/work/W820/mixed_forward.json) used monotonicity of both ends of the allowed ordinal interval. If the smallest draw's largest option is below the largest draw's smallest option, the class cannot agree. The largest possible size was also bounded using m times the draw span < 2p, since each endpoint moves by at most half a unit. The [reverse pass](../../results/work/W820/mixed_reverse.json) instead intersected sets of allowed ordinals at every visit and used no such span shortcut. Each size cap was used in the relaxed grouping bound. Both passes agreed at every trace and modulus, including the 490,026 survivors of the earlier q=16 quarter test. The internal minimum 100 is a sentinel where no survivors reach the second test.

The two passes took 890.85 and 1,147.15 CPU s. The [controls](../../results/work/W820/mixed_controls.json) checked every count against scalar calculations on 4,584 small phases, including 1,290 requiring the second test, plus 48 supplied mixed-rounding packets. There were no survivors in the [comparison windows](../../results/work/W820/mixed_windows.json) on 1,512 unbarred trace/modulus combinations × 65,536 starts each, checked in both directions. The full phase claims apply to the Eyes alone.

### Follow-up 5 results — replacing slot remainders by a free table

`color.py` and `color.cpp` used 200 greedy coloring and clique rounds, local changes and saturation branching. A previous-card pair is incompatible if putting both cards in one class breaks a rank-to-ordinal assignment. The graph built from lookups agreed with direct pair comparisons. A clique is an immediate lower bound. Further branching pins distinct colors on a clique and offers at most one as-yet unused color at a time, exhaustive up to color names. Each returned coloring was replayed with completed orders.

|A|Selected partitions|Minimum required classes, range over those partitions|Classes needed for the particular first-modulus witness|
|---:|---:|---:|---:|
|27|7|27–30|27|
|30|18|25–30|25|
|37|37|22–28|23|

These counts are exact **only for the selected partitions**. Each already had a verified clique of at least 21 previous cards. [color.json](../../results/work/W820/color.json) used a 100,000-node cap on Eyes. [last_color.json](../../results/work/W820/last_color.json) resolved the one unfinished partition, D9 F2 U0 R at 30 letters, at 29 colors after 127,924 nodes. Runtime 5.13 + 0.29 s. In the 48 comparison covers the constructed colorings used 22–32 colors. All 400 tiny checks matched direct merging. All 48 practice maps and computed colorings passed.

`exchange.py` and `exchange.cpp` then varied the rank partitions and classes together. They tried one class reassignment or rank exchange per step with short exclusions on recent moves and restarts from the best score. At 40,000 steps per Eye cover, 2,480,000 steps total and 26.53 s, none reached zero. Final best conflicts ranged from 50 to 132 across the 62 starting points. Comparisons at 6,000 steps had 54–135. The [practice checks](../../results/work/W820/exchange_checks.json) passed all 48 original maps but repaired only 13 of 48 disturbed maps within 500 steps. The first two control launches stopped on a missing Python import and an argument-order error before any target run. The corrected checks compare incremental scores with direct pair counting. Unrestricted simultaneous choice of both tables at 16 classes remains **UNKNOWN**.

### Follow-ups 6 and 7 results — what fails in the supplied books?

`shapes.py` found a simpler contradiction for the matched stops. The grouped and layered allocations share multiplicities within each language. Of four distinct multisets, EN group/layers have four singleton slots, FI group/layers have twelve and the two cycle books have none. Even with a separate order for every preceding glyph, **at least 13 singletons** are forced. All 144 distinct cells (216 named) fail at this first bound. In 2,280 unbarred comparison cells 19 passed the size relaxation and stay UNKNOWN. All 72 bilingual supplied shapes passed. Eye runtime 1.02 s. See [shapes.json](../../results/work/W820/shapes.json).

For the supplied layouts, there is an even shorter proof that **does not depend on the draw source**. With the full preceding glyph available, even a separate common digit per clock and group size fails for all 72 trace/layout pairs. Thus both q and both sampler variants in the 288-case scalar test fail.

* In 70 cases two panels at the same clock, with the same preceding card, require different ranks of the same group. For example D9 SD c1, EN grouped, at t=2 and preceding slot 5 requires both ranks 47 and 48 in a size-four group.
* The two exceptions to a direct clash are D9 M U0 on the Finnish cycle book. At c3, rank 17 at preceding slot 21 occurs at clocks 20 and 85. Rank 10 at preceding slot 67 occurs at 44 and 85. All these groups have size three. The common size-three digit must therefore agree at 20, 44 and 85. Yet at slot 21, clocks 20 and 44 require ranks 20 and 50 of the same group, so the digits must differ. For c1 add two to every clock in this example.
* If each **group** gets its own independent digit at every clock, these last two work. The other 70 direct clashes remain. The 73 comparison cases without a direct clash also admit this extra freedom.

[tape.json](../../results/work/W820/tape.json) compares scalar cells cut at every bin boundary against components of forced equal digits with half-open interval checks. `tape.cpp` used up to 3,000 nodes per Eye search and 150 per comparison. All Eye failures preceded branching in the component route. Of 4,536 unbarred comparison cells, 4,484 failed both scalar searches, 38 had a verified common tape and 14 remain unresolved under the two-route rule. The 600 tiny cases agreed with enumeration, including 250 positives. Both searches completed all 48 supplied schedules. [short.json](../../results/work/W820/short.json) supplies conflict paths, each edge listed as clock, rank, preceding slot, clock, rank. The first edge needs inequality and the following edges require equality. Checks covered another 1,000 tiny decisions and 48 schedules. [pergroup.json](../../results/work/W820/pergroup.json) checks the separate-group assignment by coloring and physical spelling, with 48 further practice packets. The three scripts took 1.19 and 0.34 s on Eyes, then 3.73 s combined for the last script including comparisons.

### Follow-up 8 results — sharing between panels

At q=16, all 255 two-family splits fail. Over 9,180 settings before width, even the smallest relaxed group count is 40. [split.json](../../results/work/W820/split.json) uses pair conflicts within panel subsets versus bitsets of partitions separating different ordinal buckets. There were 22,950 small decisions and 48 bilingual controls. Comparison minima were 35–40. Passing that relaxation need not mean a working split.

[All panel partitions](../../results/work/W820/families.json) tested 21,147 partitions × 36 settings by relaxed capacity. For 1 through 9 families the minimum counts were 58, 40, 30, 24, 20, 19, 17, 16, 16. The two subset checks agreed and the two-part rows matched the earlier enumeration. There were 48 fresh known positives. The lowest feasible family counts are **4 for 27 letters, 4 for 30 and 3 for 37**. Three families at 30 left only three candidates, all excluded by checked placeholder bounds. For 27 at four families, among 160 survivors of the local bound, 154 were rejected, one passed and five remain unresolved. The single positive suffices to establish the minimum. At 30 with four families and 37 with three families the first batches of twelve already produced witnesses. See [family_edge.json](../../results/work/W820/family_edge.json). Runs took 0.75, 1.14 and 3.49 s on Eyes.

The known openings give another way of assigning families. Each row says whether **any** of the 36 settings works for the indicated assignment. Earlier fields remain external as before.

|Body prefix used to label families|Families|27|30|37|
|---|---:|---|---|---|
|0|1|No|No|No|
|3|2|No|No|No|
|6|4|No|No|No|
|10|5|No|Yes|Yes|
|21|7|Yes|Yes|Yes|
|25|9|Yes|Yes|Yes|
|Three consecutive triples instead|3|No|No|Yes|

In particular the two long opening triples can both stay intact at 30 and 37. They cannot both stay intact at 27. The ten-glyph split already gives the other three panels separate orders. This is a property of the supplied labels, without any requirement that the encoder could have anticipated its own output.

[prefix.json](../../results/work/W820/prefix.json) used 4.12 s for Eyes, 48 new controls including 13 with more than 83 combined classes, then a short slice for comparisons. [prefix_more.json](../../results/work/W820/prefix_more.json) used the same construction after capacity screening on the remaining 11 comparisons, taking up to the first four candidates and leaving misses unresolved. At six body glyphs and 37 letters, the Eyes alone failed while 16/16 original rearrangements worked. [Independent weight checks](../../results/work/W820/six_proof.json) confirmed all 36 Eye exclusions. This was selected after looking at 21 cells, with no statistical credit. [Fresh comparisons](../../results/work/W820/fresh.json) gave 50/56 and 51/56 verified positives for glyph and deck permutations respectively, with the other 11 UNKNOWN. The stop check after a complete pair used 15.41 s against the intended 15 s slice. No claim that every rearrangement works.

## Limits

The original decision is complete for the listed readers, resets, alphabet sizes and slot classes. Its 432 rejections use only local contradictions. None depends on a timed-out search or on a language score. The phase extension still needs one common phase, one call per event and the stated rank readers. The free classes, tape, group sizes and panel-family relaxations were tested separately. They do not give a single joint exclusion when several assumptions change at once.

Anonymous compatibility checks only whether lists can produce the required ranks. No fitted Eye text was inferred, no planted recovery gate was run and no cipher solution follows. All nine panels were already exposed. The comparison results are descriptive. A failed construction alone says nothing about feasibility. In particular an arbitrary previous-card classification chosen jointly with a free partition is still open at 16 classes.

The two full phase traversals plus their mixed-rounding extensions used 1,028.76 and 1,308.34 CPU s per direction. Counting the shorter Eye jobs on both routes leaves both inside 1,800 s. Logged comparison, practice and combined small jobs took about 495 CPU s counting the literal pass entirely here. This excludes the earlier corrected-control build (7.34 s), the interrupted practice attempt (under a minute by elapsed time), short failed launches and startup costs. The 600 s comparison allowance was shared across extensions. No complete process-time record exists for the interrupted attempt. The original Eye cases did not hit either cap.

[Audit](../../results/work/W820/audit.json) checks the literal first conflicts, forced ranks, 83-class outcomes, smaller-modulus coverage and all phase totals. The 69 results files total 1,302,857 bytes, largest 181,185 bytes. Staged metadata was empty as requested, so file sizes were checked directly too. Compiled programs and temporary logs are reproducible and omitted.

## Next

1. Test the arbitrary 16-class question exactly by branching on pairs of previous cards that may share a class, propagating all affected rank-size bounds before attempting a cover. Start with one feasible 37-letter full-card setting and a 60–90 minute cap.
2. Check whether the opening-family contrast at six glyphs repeats with a single frozen comparison rule and enough new rearrangements to estimate the miss rate, including verified exclusions for any misses. Allow 45–60 minutes for both comparison types.

WORK_SUMMARY id=W820 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
