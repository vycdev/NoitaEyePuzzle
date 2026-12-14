# W734 — Redraw a forbidden card on the letter’s private stream (Codex worker, GPT-6, 2026-12-14 13:01:42–14:00:57 UTC)

## Result

With one shared reset tape per letter, redrawing the previous glyph requires 83 singleton pools in both frames.
All 12 generator settings fail for 27, 30 and 37 pools. Even an arbitrary choice of each letter’s tape cannot help.
Only the initial bar can block the first proposal of a card. At c3 the order of first appearances alone forces 62 cards into different pools.
Starting at c3, the first 29, 31 and 35 glyphs per panel exclude 27, 30 and 37 pools respectively.
These tests give no plaintext. Other ways of sharing streams or advancing them remain open.

## Test as fixed before running

Write only to the W734 paths under notes/work, scripts/work, results/work and generated/work_W734. This is a feasibility test on the published packet. The input allowlist is data/derived/messages.json and trigrams.csv, results/work/W671/deck.json and data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt. Use the Batch 42 rules in IDEA_QUEUE, W704/core.py and its W672/replay.py cross-check, W704/controls.py for tiny partitions, W704/relax.cpp for prefix branching and W704/origins.cpp and weights.cpp for the independent generator arithmetic. The targeted ledger and map check found per-letter RNG actions (IDEAS line 23956), cyclic, depleted and recency homophone pools. W704 A synchronizes visit numbers and J permits multiple origins with deletion before sampling. Here retries change private draw counts within the panel. W727 uses a common stream.

Check every value in E1,W1,E2,W2,E3,W3,E4,W4,E5 order against 25a+5b+c, the two shared c1 prefixes (24 and 20), 66,5 and the external c0 deal from slots 74..82. Copy earlier fields unchanged. Start with identity and s=234899046, p=2147483647. Before a draw take s=16807s mod p and R(n)=floor(((n−1)s+floor(p/2))/p). Swap i with R(i+1) descending from 82. Use D9 after nine draws (1465118639), D after 82 (278659395) and D after 83 (1914101305). At c1 bar nothing initially, at c3 bar 5. Reset each private stream at each panel to the continuation state or advance by its minimum zero-based pool slot, one policy for the whole packet. Draw on the full pool in increasing slot order until the proposal differs from the preceding wire glyph. A barred singleton cannot emit. Do not spend private draws on other pools.

First grant each pool any common reset tape. Project to member events, keeping actual wire predecessors. Intersect the allowed proposals across unfinished panels, advancing every matching cursor and allowing rejection only on an in-pool barred predecessor. Memoize cursor tuples, discard only all-reject loops here and allow exhausted panels to stop. Branch on membership at first appearances, pruning when fully decided prefixes alone fail, even if a panel must be truncated. Include sizes 1..57 (83−27+1) with exact subset accounting. Independently intersect the regular languages obtained by preceding each emission by zero or more copies of its barred predecessor when available, with arbitrary suffix after the last emission. Use run lengths and a separate subset traversal. Replay all viable candidates at actual starts, consuming every retry. Also check every interval including sizes above 57 and every subset through size four directly, both free and seeded, with independent arithmetic. Report first conflicts and aliases.

For 27, 30 and 37 disjoint nonempty pools decide each menu by exact cover or by a verified upper bound on the total savings Σ(|pool|−1) against 83 singletons. A complete contradiction under arbitrary tapes excludes the corresponding reset family. Seeded negatives alone close only their cells. Positive feasibility earns no reading or fit. Limit each subset traversal to 30 million nodes per frame, each cover to two million nodes per cell and each seeded emission to 4,096 draws. Caps or unverified answers remain UNKNOWN unless independently decided. Report counts only. No fitted key, language scoring, selection, statistical test or recovery gate.

Before interpreting the packet, compare with exhaustive tiny partitions by interleaved forward encoding, brute short tapes, changed and empty observations, singleton blocks, long rejection streaks, staggered private visits, unused members and forced caps. Use Python Random(734), NFC uppercase, runs outside A–Z (also ÅÄÖ for FI) collapsed to single spaces and ends trimmed, space last. Plant nine-panel EN27 and FI30 cases across the 12 cells, scattered and interval layouts. Require passage of each known pool and independent replay.

### Follow-up A — how many different reset tapes would be needed?

Fixed after the two one-tape searches and direct checks found only singletons. Give each pool up to d unrelated proposal tapes. Each panel can choose any one at its start, independently for every pool. No switching within a panel. Measure the minimum feasible d for each frame and group count, starting with d=1..4 and extending to 9 as needed. This grants more freedom than panel-specific shifts of one tape. Count pools of each size by minimum number of tapes. Use all sizes to 83 for the one-tape extension. For d>1 use 1..57 for negatives, with a successful restricted-size cover sufficient for positives. No output assignments.

For a fixed pool form a conflict graph on the panels, joining incompatible pairs of run languages. A pairwise compatible set of panels has a common tape because run symbols agree through the shorter list and integer run length intervals have the pairwise intersection property. Thus a coloring decides the minimum. Independently check via two-panel proposal products and independent subsets or feasible panel splits. For pruning, suppress consecutive repeated members **after** projection and prepend a virtual bar if in the pool before suppressing. With at most d tapes these strings must lie on at most d prefix chains. Filtering those strings to a smaller pool and suppressing repeats again preserves the prefix relation, so a failure of this weaker rule cuts off all supersets. Do not treat exact run lengths as hereditary. Enumerate arbitrary subsets passing this necessary condition in two orders, checking full run compatibility on survivors. Cross-check with direct small powersets, exhaustive tiny panel partitions, bilingual multi-origin plants, and the original one-tape result. Confirm any positive cover by disjointness and direct proposal intersection. Confirm negatives by independently counted bounds on disjoint savings (including excess over two per pool), or an independent exhaustive cover check. Keep 30 million subset nodes per frame per traversal, two million cover nodes per cell. If larger d is difficult, give verified bounds only. No generator or language inference.

Follow-up A implementation refinement. The first minimum-column cover traversal for d=3, c1, 37 groups was interrupted before a result. Its partial work gets no credit. For a constructive check, prioritize excess above pairs, use seeded randomized row order and short restarts, then finish the residual with pairs and singletons. Give this traversal at most 1,000,000 nodes per cell. Independently validate a positive with all 511 nonempty panel subsets for every selected pool. Keep failures UNKNOWN unless separately proved.

### Follow-up B — fractional bound and tight covers

Fixed while the constructive d=4 traversal runs. For each d through four, bound the fewest disjoint pools even if their number is unrestricted (use the same chain test extended through size 83). Maximize total savings with nonnegative fractional pool weights and at most one unit per card. Check an upper bound by nonnegative integer card prices with each pool priced at least its savings times a common denominator. Round only toward safety and verify all inequalities in integers on both enumerations. Try for a matching integer cover at the implied floor, using fractional support for prioritization and a fresh direct acceptance check on all selected pools. If the floor cannot be reached give a range, with caps as before. This measures the size of the shortfall even outside the three requested counts. Do not retry a capped cell under the original protocol or infer impossibility from an optimization failure.

Follow-up B verification fixed after the fractional pass. A q-pool cover must spend exactly total price minus (83−q) times the denominator in excess price. Any individual row costing more excess than this is impossible. On the floor cells check exact cover of the remaining rows with two independent branching methods (one can ignore residual price). For any proved floor miss, test the next integer by direct verified construction and continue only as needed. For A, if d=4 fails 27, seek a verified d=5 cover using sizes through four first. On the positive side large exhaustive enumeration is unnecessary. Use fresh finite checks of these decisions and keep the same node caps.

### Follow-up C — mixed actual restarts including carry

Fixed after A/B, where four arbitrary origins suffice for 30 but fail 27. Test the W704 J alternative on the retry rule. In natural panel order let each pool restart independently at each boundary or keep its post-retry state, starting fresh on the first panel. On D9 allow zero or minimum-slot delay, on D allow those delays from either stop 82 or 83. Carry never changes the frame bar. The resulting union contains the primary cells, pure continuous use, and independent choices among these specified starts. Check every subset of sizes 2..57. Decide 27/30/37 by the same savings or excess bound. For pairs independently classify which continuous and reset-only options work. Count subsets once regardless of paths.

Traverse by wire order with minimum, size and observed ordinals pinned and gap capacities checked. The previous member’s ordinal is known after a wire emission. At the c3 frame edge only, if 5 is unclassified, permit either accepting the first draw or consuming its entire constant run and taking the first different ordinal. This is a safe upper bound. Recheck survivors against the exact bar. Compare with a separately implemented raw-state traversal with binomial mass and exact direct segmentation of candidate subsets. Restrict exact conclusions to completed, checked traversals. Reuse 30 million subset nodes per frame per traversal, 4,096 draws per emission, two million cover nodes per cell. Require tiny direct powersets, interleaved bilingual plants with real retries and carry, unused cards and capped checks.

### Follow-up D — one panel grouping shared by all pools

Fixed after C. The positive thresholds in A/B allow a different panel split for each pool. Instead let the panel choose a single origin for **all** its pools at reset. Each origin still gets an arbitrary fixed proposal tape in every pool. Ask for the minimum number of origins permitting each requested count, enumerating unlabeled panel partitions as necessary. A check at d origins covers every smaller d by refinement. No choice of splits is credited as a solution.

Use the same compressed-prefix bound on every shared pair of panels and the exact incompatibility graph for whole pools. Join compatible pools to panel partitions by their pair conflicts. Exclude a partition if it has insufficient disjoint savings, e.g. if too few cards in total participate in its larger pools, by verified integer prices or checked exact cover. Seek a positive first on sizes through four, then larger if necessary, with disjointness and direct proposal checks within every panel block. Use the same 30 million subset nodes per frame per traversal and two million cover nodes per cell. If a simultaneous traversal caps, allow an alternative proof by covering panel partitions with their co-required pair equalities and enumerating only those supersets still needed. Require independent replay of any decisive bound or construction. Check tiny exhaustive panel partitions and mixed-origin plants. Preserve any incomplete counts as UNKNOWN.

For arbitrary reset tapes c1 and c3 are equivalent even for these fixed panel blocks. The two common c1 wire emissions 66 and 5 visit exactly the same pools, with the same bars, in every panel. Strip the identical portion of each tape consumed by those two events to get c3. Conversely prepend just those members of (66,5) falling in that pool, with no rejections, to get c1. This works independently for each origin. Use c3 for search and c1 for replay, retaining the actual bar. This equivalence does not change the seeded tests.

D implementation correction. The single-split seven-origin query bypassed the size cutoff in its branch condition and reached the 30 million node budget before any cover call. This traversal is UNKNOWN. Correct the missing size check and use only the directly counted size ≤4 menu for a constructive test, requiring its count to agree with the simultaneous survey. No larger seven-origin negative is sought.

### Follow-up E — one draw apart on the same private tape

Fixed after D. Nine unrelated origins ignore that the nine cards were dealt consecutively. Let panels start at nine consecutive proposal positions (relative delays 0..8) on each pool’s **one** arbitrary tape. Test deal order, reverse order and all 9! common orders, leaving c0 external. This includes any PM sampler whose private starts are spaced one draw apart in that order. First permit the order to differ between pools as a necessary condition. Treat c1 and c3 separately again. No common prefix stripping with unequal phases.

For consecutive launches u then v in one pool, spend exactly one proposal on u alone, possibly a rejection, then require a common suffix by the primary product test. The directed graph of these compatible pairs must have a Hamiltonian path. A weaker hereditary requirement bounds the search. Restrict a feasible tape to a subset of its labels, then compress repeats. Each similarly restricted projected word must be a prefix starting at the first compressed run at or after launch, allowing a leading 5 if that was initially barred and is in the subset. Moving forward one original draw advances this starting run by at most one. Thus two adjacent words must be prefix-compatible either directly or after removing the first run of the earlier word (try the optional bar where relevant). Failure to admit any panel path even in this weaker graph prunes all supersets. Do not prune supersets by the exact adjacency rule.

Test 1..57 and bound savings for the union, then individual common orders if necessary. Check all surviving orders by a delayed product if needed. Before the last launch even an all-rejection step matters. Verify decisive counts independently by regular languages after one proposal and another path algorithm or an independently checked cover bound. Use tiny exhaustive orders and positive interleaved staggered EN/FI controls, variable lengths, and cases where the first proposal is rejected. Caps and interpretation as in the main test. A relaxation survivor alone gives no positive.

Follow-up E exact phase. After the adjacency pass, 8,804 and 8,978 nonempty subsets survive the necessary path check. For every nonsingleton and possible order test all overlaps together. Use a forward frontier of cursor tuples at each launch, with all-rejection steps before the last launch retained. Independently enumerate orders by pairwise distance constraints (spend the delay on the earlier row alone, then test a shared suffix), then check remaining orders by a whole-word product. Check survivor lists exactly and test the bounds on total savings for common orders and the union, with exact prices/covers if needed. No negative from just a count of combinations visited.

E decision after the joint products. For an order with u distinct cards in any viable nonsingleton and e summed excess over pairs, twice the savings is at most u+e. Check this and also sum a charge of (k−1)/k per covered card using its largest available k as an upper bound. Use the best verified bound per order. For the relaxed union of orders per pool use checked integer prices and constructive covers, rechecking each selected pool with an independent complete delayed replay. The order search states represent fixed-subset time and order alternatives, counted separately from subset membership and cover nodes.

### Follow-up F — common offsets in a nine-draw window, allowing gaps and ties

Fixed after E. Keep one arbitrary proposal tape per pool and allow every panel any delay 0..8 common to all its pools. Normalize the minimum to zero. This removes E’s permutation restriction while preserving the span of the deal. Test all common delay vectors, without inferring any phases or keys. D already bounds vectors with few distinct positions.

Start with pools of size at least three. In launch order the sum of minimum compressed displacements between successive projected words cannot exceed eight. Use this hereditary necessary test or the stronger consistency of all compressed overlaps. Independently validate candidates using another order or a different bound. For each surviving pool derive feasible differences of delays between every two panels by the two-language intersection. Enumerate globally consistent differences and, if necessary, require an exact simultaneous product. For each schedule require total excess over pairs ≥83−2A. Refine survivors by actual support, disjoint excess bounds and pair replays. Use the same caps for subset and cover searches. Schedule counters and time-state traversals are separate, with a 15 minute elapsed cap per pass and UNKNOWN on truncation. Verify any decisive negative independently. Validate by exhaustive tiny panels, staggered plants with ties and gaps and the E special case. A partial necessary screen supplies no existence claim.

F support refinement fixed after the sum-of-excess stage. For each normalized schedule with six or more distinct offsets and excess at least nine, gather every surviving pool larger than a pair. Mark cards until every such pool has at most two unmarked members. Verify the inequality for every included pool. With fewer than nine marks, 37 groups cannot cover the unmarked cards. Independently re-enumerate with regular-language differences and reversed tie order. For unresolved schedules derive compatible pair support from all 36 differences. Give a card weight 1/k if its largest available pool has size k (one for a forced singleton). A total greater than 37 excludes all three requested counts. Refine by exact products or exact cover if needed.

### Follow-up G — how early does the primary result become unavoidable?

Fixed after the delay checks. Return to one arbitrary shared reset tape per pool. Find the smallest common prefix length t from c3 that rules out each requested number of pools, and the first t where no nonsingleton is possible. Use c1 prefixes of length t+2 as the independent replay. Clip each panel at its own end. The forced prefix argument in D carries over. Feasibility is monotone under prefix truncation.

Keep the bar and all observed labels as active. Absorb other unvisited labels in any pool, or give each its own singleton. They cannot change any event, allowed rejection or observed prefix. A minimum below A gives a positive only when an actual A-pool completion is checked. Decide by both candidate traversals (cursor prefixes and run languages), integer bounds and complete cover where necessary. Binary search the thresholds and verify each neighboring yes/no pair. Require direct replay of all panels for every positive, including any padding. Verify the omitted-card rule with small complete partitions. Keep the primary caps. No claim about corrupted interiors or held-out prediction.

### Follow-up H — a short certificate independent of the large searches

Fixed after G. A/B's compressed counts suggest the failure can be checked on at most three cards. Keep common reset and allow a panel to discard any number of further copies of the most recently emitted pool card even when other pools intervene. Require only prefix agreement of the compressed projected words, prepending the virtual bar where applicable. This contains the retry model. For every pair and triple test just this necessary property by direct projection. If T triples pass, at most T units of total excess over pairs are possible because each k≥3 contributes binomial(k,3) distinct triples. Compare to the A counts. Also test the still weaker first-appearance order alone. Each pool must form a chain in the componentwise order of first-occurrence vectors, missing entries last. Use matching and explicitly verify an antichain of equal width. A width above A rules out even that relaxation. Measure the earliest common prefix supporting each decisive simple certificate. Use direct tests and an independent route via first positions and run merges. Require small inclusion checks and positive controls. No permutation, assignment or plaintext output.

### Follow-up I — robustness of the first-occurrence obstruction

Fixed after H. Check all 511 nonempty subsets of panels, recording which first-order widths alone preclude each requested count. Compute widths independently by a maximum set of pairwise noncomparable labels and a minimum chain cover with both certificates checked. For altered payloads with the same framing an insertion or deletion changes relative first order only for its own label, a substitution for at most two labels. The width surplus therefore bounds necessary edits. Combine inequalities over disjoint subsets of panels, using a finite partition DP and independent set partition enumeration.

Also allow cost-free rejection of any previously emitted local card, but charge one exception per panel and label where an as-yet-unseen card is bypassed. For c3 treat 5 as already seen. Order each pool by first proposal, putting the virtual card first in its pool. For each adjacent x→y in that order, every panel first showing y before x (including x absent) needs an exception on x. These adjacent charges use distinct left endpoints. Bound the total by minimum-cost matching of 83−A links with distinct left and right endpoints, ignoring cycles. Verify via integer dual inequalities, independent augmenting paths and tiny exhaustive orders and exceptions. This is a lower bound on departures from the common reset rule, no reconstruction or pricing of the original cipher.

### Follow-up J — standalone exact certificate and reproducibility

Fixed after H/I. Independently of any compiled helper, recheck every compressed-compatible pair and triple with the original free-tape rule. Fewer than four compressed-compatible triples exclude any set of size ≥4. Verify all singletons. Re-run the drivers on the final sources into generated/work_W734, compare every saved non-timing field, and investigate any discrepancies. This is a replay of a structural decision, with no new selection.

### Follow-up K — large positive and truncation controls only

Fixed during the full reproducibility pass, with no further Eye trials. The initial bilingual plants emphasize sizes 2..4. For each size 1..83, language, offset convention and interval or scattered layout, plant a designated pool and give its complement a separate stream when nonempty. Use Random(734), projecting the two public texts to vowel versus other requests, forcing the sole pool for size 83 and redirecting illegal singleton repeats. Cycle stops and frames. Check the complete and independently truncated panels using both free-tape and seeded replays on the known pools. Check every first-appearance branch along the designated pool's path for false pruning. Compare observed retry totals against interleaved generation. These supplied-group checks do not infer a key.

### Follow-up L — positive controls at the exact excess boundary

Fixed after K. The F support filter left no Eye schedule for the final pair check. Exercise that branch on synthetic nine-panel packets with exactly nine disjoint triples and 28 pairs, where a working schedule must reach equality at nine units of excess. Use six, seven, eight and nine distinct delays in 0..8, both frames, both languages, permuted slots and known private PM streams. Reserve 37 groups by assigning a second pool to common symbols on alternating requests. Check actual full products on the selected groups and require both schedule enumerators to retain a feasible schedule through the marking and pair checks. Contrast with nine overlapping triples supported on the same pair plus absent cards. The raw excess is nine but one mark should suffice. No new Eye setting.

### Follow-up M — let the dealt card set the restart delay

Fixed after L, before any such test. F covers a delay based on deal position. As a counter-hypothesis the **value** printed at c0 could instead advance the private streams by more than eight draws. Use the same decks, c1/c3, earlier fields and retry rule. At every restart on panel i, take any of C's specified PM origins and advance a further c0[i] draws, without reducing modulo the pool size. Equivalently, on D add c0[i] to each of 0,1,min slot,min slot+1 measured from stop 82. On D9 add it to 0 or the minimum. Still grant independent continuation with no extra draws at any later boundary. The first panel must restart. No other header transformation. The targeted checks found literal ring-clock offsets in IDEAS but no such per-pool redraw.

Use the same two independent ranked subset searches, direct exact segment replay, exhaustive tiny controls and bilingual counterexamples as C. Keep all C caps, inputs, success and failure rules. Compare both fixed- and mixed-origin policies by direct enumeration of pairs. Any verified upper bound uses the union. Recheck C unchanged when the switch is off.

## What was run

All new code is in [scripts/work/W734](../../scripts/work/W734/) and the numeric receipts are in [results/work/W734](../../results/work/W734/). From the repository root, `python3 -B scripts/work/W734/short.py` reproduces the full-packet arbitrary-tape exclusion in a few seconds with just the standard library and CSV. For the entire set use `python3 -B scripts/work/W734/audit.py`. It regenerates the data in generated/work_W734/verification and compares the non-timing fields with the compact records. The C and M drivers adapt the independent ordinal and raw-state traversals from W704/carry.cpp and weights.cpp. The runs used Python 3.9.6 and Apple clang 21 with `-std=c++17 -O3 -Wall -Wextra`. No added dependencies. The simplex and matching implementations are local. Python's Random seed is 734.

The table gives elapsed seconds from the successful research drivers, excluding initial compilation. The audit has separate timings. All file stems below are Python drivers. They build their C++ helpers in generated/work_W734. Run in table order if invoking individual drivers.

| Stage | Drivers | Seconds |
|---|---|---:|
| Main controls, free search, direct menus | validate, primary | 5.62, 0.21 + 31.93 |
| A and B | origins, covers, price, tight, threshold | 31.63, 4.19, 4.37, 7.38, 14.32 |
| C | carry | 35.08 |
| D | shared, groups, six, seven, rejoin | 7.21, 32.37, 43.04, 25.71, 82.40 |
| E | delay, overlap | 34.11, 26.35 |
| F | window, phase, mark | 45.90, 26.09, 59.49 |
| G through I | prefix, certificate, robust | 9.69, 7.89, 10.70 |
| J and K | short, wide | 1.97, 2.21 |
| L and M | boundary, carry --card | 46.87, 27.18 |

## Results

### Main decision

The two input routes agree on 1,036 glyphs. The 12 settings combine three continuation states, two frames and two offset rules. The deal, stops, first two payload glyphs, both triple prefixes and all pairwise opening lengths pass. The c1 and c3 payloads have 1,027 and 1,009 events. No adjacent wire equality occurs within either frame, including the first c3 comparison to 5.

A candidate pool fixes its own visits. In a partition each label has exactly one owner, so the visits are precisely the member events. No other request advances that stream. Conversely a disjoint cover by passing pools would reproduce all events by requesting their owners in wire order. Induction supplies the same predecessor at every step. This argument needs no assignment of plaintext names.

At the next event x with actual predecessor b, the admissible proposals are x, and b when b is a member. Proposing b spends a draw without emitting on that panel. Every unfinished panel uses the same proposal number, even when waiting at different events. A common all-rejection step can be erased on a freely chosen tape. Erasing a seeded step would change the generator and was never done. Stopping a panel at the first unclassified label only removes constraints.

The independent language check uses a virtual initial 5 if that card belongs to the pool at c3. A rejectable b must be the last projected emission or this virtual card. Rejections can therefore extend only the current run. Its minimum length is the number of copies observed. Its maximum is the same unless the next emission may reject this last card or the panel ended, in which cases it is unbounded. Match the run labels up to each panel's end and intersect the length intervals at each run. These conditions suffice by choosing lengths in the intersections. A prefix of a panel works the same way.

| Start | Cursor search nodes | Independent run search nodes | Compatible singleton pools | Compatible sizes 2..57 |
|---|---:|---:|---:|---:|
| c1 | 15,389 | 275,647 | 83 | 0 |
| c3 | 13,007 | 265,183 | 83 | 0 |

Each traversal accounts for exactly 2⁸³ subsets including the empty set and size-pruned branches. The requested range represents 9,669,577,003,576,835,766,249,663 nonempty subsets per frame. The independent all-size extension also finds no larger pool. Zero possible savings closes all three counts. Every singleton passes, so the exact minimum is 83.

| Seeded menu | Direct population per setting | Nonsingletons passing | Rejected at first payload event | Latest first error across settings |
|---|---:|---:|---:|---:|
| Intervals, sizes 1..83 | 3,486 | 0 | 1,098–1,661 | 829 |
| All sizes 1..4 | 1,932,987 | 0 | 51,931–71,382 | 994 |

The table includes every direct trial, even those already impossible under free tapes. First errors use a flat zero-based payload index with panel resets. The reported first-event counts are ranges across settings. The 12 settings per row give 23,237,676 pool checks total with the overlap counted twice. Both direct menus include every free survivor. The full range, intervals and bounded subsets each fail for all 12 settings and all three counts, **108 negative seeded decisions**. No decision reached a draw or search cap. The longest direct emission checked used nine draws. Direct and Schrage replays agree event by event on first failure, rejected draws and worst draw count. See [all.json](../../results/work/W734/all.json), [menus.json](../../results/work/W734/menus.json) and [bounds.json](../../results/work/W734/bounds.json).

Stops 82 and 83 have the same slots. Their continuations differ. Zero minimum slot makes the two offset policies coincide for that pool. Every singleton gives the same visible output under every start. Each direct menu nevertheless has 12 distinct first-error histograms. The unrestricted free test is independent of slot order and generator.

### Controls

* Tiny trials covered 240 packets, 24 mutations, 9,840 subsets, 2,952 short brute tape checks and 92,320 full partition re-encodings. There were 839 feasible and 1,321 infeasible count decisions. Empty panels, unused members, barred singletons, staggered visits and forced caps were exercised.
* A genuine two-card run from state 35752273 rejects card 1 sixteen times before accepting on draw 17. A forced cap at 16 initially revealed that one implementation updated the longest-draw diagnostic only on completed emissions. That counter was corrected before the Eye test and controls repeated. A separate free-tape example forces at least 4,095 rejections on one panel while another accepts 4,095 copies separated by nonmembers.
* Across 24 EN and 24 FI full-size plants, 432 panels, 48,864 characters and 1,368 known pools all pass. There were 1,307 rejections, four at the frame, and 1,256 unobserved slots summed over packets. Flipping the offset rule breaks at least one pool in every packet. Interval and scattered cover checks pass.
* K adds 664 packets, 675,952 characters and 1,320 known pools. Both implementations accept all full and clipped cases across sizes 1..83. They agree on 17,457 full-packet rejections. All 110,888 checks along designated membership paths pass.

### Follow-ups A and B — the exact cost of independent origins

Here each panel can select a different tape for every pool. Counts below allow **up to** d tapes. The two frames have identical exact pool sets at each tested d through four.

| d | Pairs | Triples | Size 4 | Size 5 | Minimum pools covering all 83 |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 | 83 |
| 2 | 175 | 0 | 0 | 0 | 56 |
| 3 | 964 | 174 | 1 | 0 | 36 |
| 4 | 2,300 | 2,316 | 269 | 13 | 28 |

Every row has all singletons and no candidates beyond size five. With d tapes, the sequences of run labels must be prefixes of at most d common sequences. Deleting labels and collapsing equal neighbors preserves this property. This permits pruning even though deleting members can alter exact rejection opportunities. Conflict-graph coloring agrees with the independent panel subset DP. Controls include 138,006 finite panel-partition comparisons, 16,236 multi-origin subset comparisons, and 1,368 planted pools under multiple starts. Of the 1,368 pools, 986 actually require more than one tape.

[prices.json](../../results/work/W734/prices.json) gives nonnegative integer card prices. For each eligible g the total price of its cards is at least 1,000,000 × (|g|−1), checked directly. The resulting maximum savings are 0, 27, 47 and 56 after rounding down. For d=4, saving 56 would allow only 7,674 excess price units across the whole cover. Of all candidates only 109 individually fit this allowance. Independent exact covers with and without tracking remaining price both reject 27 groups in 22 and 54 nodes. This also resolves the interrupted constructive d=4 search, which yielded no evidence. A verified 28-group cover attains the new floor. The d=3 floor of 36 is attained by 26 pairs, nine triples and a four. For d=2 a cover uses 27 disjoint pairs and 29 singletons.

| Requested pools | Minimum tapes with pool-specific panel choices | Minimum with a common grouping of panels (D) |
|---:|---:|---:|
| 27 | 5 | 7 |
| 30 | 4 | 7 |
| 37 | 3 | 6 |

Every entry in the threshold table has a positive cover check. For instance 27 pools become feasible at d=5 even with sizes ≤4. Every supplied cover for A/B was checked for disjointness and tested by the original proposal product on all 511 nonempty panel subsets per pool. None of these arbitrary origins establishes feasibility at a PM seed. [tight.json](../../results/work/W734/tight.json) and [threshold.json](../../results/work/W734/threshold.json) contain the floor and positive checks. The deferred d=4 cells in covers.json are resolved there.

### Follow-up C — actual PM origins and carry

| Frame | Deck | Pairs, reset choices only | Pairs including optional carry | Size ≥3 through 57 |
|---|---|---:|---:|---:|
| c1 | D9 | 7 | 16 | 0 |
| c3 | D9 | 7 | 16 | 0 |
| c1 | D | 31 | 58 | 0 |
| c3 | D | 31 | 59 | 0 |

All pure continuous choices separately give zero pairs. The union allowing carry and fresh starts still requires at least 42 pools when each has size ≤57. The two traversals agree even before exact verification of the relaxed c3 frame edge. The indexed and raw-state traversals took at most 12,359,804 and 12,846,897 nodes per frame respectively, summed over decks. Each retained subset is tested by segmenting the nine panels into runs between actual resets. The independent tiny powersets include 7,787 subsets, with 47 false positives from the deliberate relaxation and no false negatives. The 48 bilingual plants have 1,369 retries and 870 of 1,368 pools require both continuation and restarting in the sense that neither pure endpoint works. See [carry.json](../../results/work/W734/carry.json).

### Follow-up D — a common panel grouping

A single choice of origin per panel is substantially more restrictive. A pool is allowed in a grouping exactly when none of its conflicting panel pairs lie in the same block. Any feasible grouping can be refined, so failure for every grouping of a given size also excludes all smaller sizes.

| Origins | Unlabeled splits tested | Lowest verified pool lower bound among splits | Splits still in contention for 37 |
|---:|---:|---:|---:|
| 3 | 3,025 | 41 | 0 |
| 4 | 7,770 | 38 | 0 |
| 5 | 6,951 | 38 | 0 |
| 6 | 2,646 | 33 | 29 |

The D–F bounds on negative cases allow sizes through 57, which covers every possible pool in a requested partition. These lower bounds suffice for exclusions. They need not be tight. For example, if marking b cards leaves every candidate with at most two unmarked cards, at least ⌈(83−b)/2⌉ pools are needed. The integer prices above resolve additional cases. The c3 search and independent c1 replay agree on all 2,991,186 candidate memberships for three through five origins and 2,887,940 for six, including singletons. The largest completed subset traversal took 9,749,761 nodes.

One of the 29 surviving six-origin groupings admits a verified 37-pool cover. At seven origins both 27 and 30 work already on sizes ≤4. The restricted survey counts all 462 seven-way splits. A successful construction needs only one. Direct products verify every selected pool within every block on both frames. The 592 tiny splits and 26,848 comparisons agree, and all 1,368 known groups pass on the shared-origin plants. See [rejoin_5.json](../../results/work/W734/rejoin_5.json), [rejoin_6.json](../../results/work/W734/rejoin_6.json), [shared_6.json](../../results/work/W734/shared_6.json) and [shared_7.json](../../results/work/W734/shared_7.json).

### Follow-up E — a different deal order cannot rescue consecutive starts

| Frame | Pass adjacency in some order, including singletons | Exact pairs in some order | Exact triples | Exact fours | Exact larger |
|---|---:|---:|---:|---:|---:|
| c1 | 8,804 | 1,695 | 1,345 | 34 | 0 |
| c3 | 8,978 | 1,762 | 1,354 | 34 | 0 |

In natural order there are only 35 pairs and three triples beyond the singletons. In reverse there are 38 pairs and nothing larger. Even the sum of all possible savings is only 41 and 38 respectively. Both frames give the same counts for these orders.

The forward product launches a new panel each draw and keeps every reachable cursor tuple. The second method intersects distance constraints between every pair before testing all launches together. They agree on the exact order ranks for each candidate. There are 12,913,592 and 12,994,592 order/pool combinations passing the distance filter beyond singletons. The forward checks visit 66,070,093 and 66,729,056 time and order states after selecting a pool. Membership searches stay below 2.76 million nodes. Among 9,064 tiny orders, 274 pass all adjacent tests but fail the joint product. The staggered plants exercise 1,505 later rejections and a real first-draw rejection.

For an order, each slot in a chosen k-pool saves (k−1)/k of a pool relative to singletons. Giving every card its largest available k can only increase the bound. The maximum over all 362,880 orders is 340/12 at c1 and 346/12 at c3. Thus integer savings cannot exceed 28 and **at least 55 pools** are required. The independent support-plus-excess inequality also suffices, giving twice the savings ≤63 in either frame.

Allowing a different permutation of the nine delays in every pool is a real escape at 37. Verified covers use 20 pairs, 13 triples and four singletons. The price bounds still require at least 36 pools at c1 and 35 at c3. This relaxation fails for 27 and 30. See [delay.json](../../results/work/W734/delay.json) and [overlap.json](../../results/work/W734/overlap.json).

### Follow-up F — all common delays in the nine-draw span

There are 9⁹−8⁹ = 253,202,761 delay vectors after normalization. D excludes those with five or fewer distinct positions. The remaining 183,859,200 include ties, gaps and all of E's distinct permutations.

Restrict a proposal tape to a subset of its cards, suppress repeats, and count the completed runs before each panel starts. These new offsets still span at most eight. Each compressed observed projection must fit at its offset. One implementation inserts the projected strings into a common word. The other intersects all constraints on differences of offsets. At c3 remove 5 for this necessary test, then explicitly test extensions by 5 with the true initial bar. Every candidate of size ≥3 still contains at least two other cards. The exact two-panel tests use the uncompressed observations with actual predecessors. One implementation considers how many emissions can occur before the later start. The other follows the allowed transitions for each draw and intersects the remaining run languages.

| Quantity | c1 | c3 |
|---|---:|---:|
| Size ≥3 candidates passing all pair differences for some common delays | 8,407 | 8,578 |
| Candidate and schedule combinations, ≥6 positions used | 108,592,321 | 108,838,278 |
| Schedules reaching nine units of summed excess | 266,252 | 269,523 |
| Candidate memberships on those schedules | 2,743,136 | 2,777,688 |
| Maximum marks required by either verified construction | 5 | 5 |

A 37-pool partition needs at least 83−2×37 = 9 units of excess. On every schedule reaching nine, marking at most five cards leaves every surviving pool with at most two unmarked members. The 78 or more unmarked cards need at least 39 pools. This uses a necessary pair condition only. No assumption of joint sufficiency is needed. Both passes check every inequality, with different branching and tie choices. The finite controls check 384 subsets and 968 delay vectors, plus 1,368 known planted pools. See [window.json](../../results/work/W734/window.json), [phase.json](../../results/work/W734/phase.json) and [mark.json](../../results/work/W734/mark.json).

### Follow-up G — shortest failing uniform prefixes

| Requested pools | Last feasible c3 length | First impossible c3 length | First impossible c1 length | Active cards at first failure | Verified pool lower bound |
|---:|---:|---:|---:|---:|---:|
| 27 | 28 | 29 | 31 | 71 | 29 |
| 30 | 30 | 31 | 33 | 77 | 31 |
| 37 | 34 | 35 | 37 | 79 | 41 |

Lengths count payload events per panel. The c1 check includes the two common symbols. Both tests retain 66 and 5 even if absent in a clipped c3 payload. Every immediately shorter length admits a verified full 83-card partition. The two candidate censuses agree after removing unvisited ordinary slots. The reduction also passes 2,916 tiny subset checks and complete partition decisions. At c3 length 105 two pairs remain. At 106 only singletons remain. This last threshold clips completed panels. [prefix.json](../../results/work/W734/prefix.json) lists the intermediate bounds.

### Follow-ups H and I — why the first visits alone are enough

Suppose two cards belong to one pool. Whichever comes first on its tape must be the first of those two observed in every panel that reaches either. A card cannot be rejected before it has appeared, except for the initial 5 at c3, counted as a virtual first appearance. If one panel first shows x and another first shows y, x and y cannot share that pool. Missing cards count as coming last. Pairwise conflicts alone produce **61 mutually incompatible cards at c1 and 62 at c3**. The checks verify both a set of that size and a matching chain cover of the first-occurrence vectors. This argument survives arbitrary extra discards of cards already seen in the pool. The width is the largest number of pairwise incompatible cards.

| Pools | First c1 length with too many mutually incompatible cards | First c3 length | Necessary edits c1 / c3 | Necessary first-proposal bypasses c1 / c3 |
|---:|---:|---:|---:|---:|
| 27 | 33 | 31 | 17 / 18 | 51 / 53 |
| 30 | 39 | 35 | 16 / 16 | 42 / 44 |
| 37 | 47 | 45 | 12 / 13 | 28 / 30 |

Every one of the 84 six-panel subsets has first-occurrence width ≥38 in either frame. All 126 five-panel subsets have width ≥31. An individual substitution can touch only two labels, and an insertion or deletion one, so even the 37-pool contradiction cannot be explained by a few glyph errors with fixed framing. These are lower bounds on single-event edits, with no attempt to correct the observations.

The last column counts distinct panel and label combinations where an unseen card would have to be skipped, allowing arbitrary rejections of previously seen members. The adjacent links in first-proposal order use distinct tails and heads. Minimum-cost matching ignores any cycles and lower-bounds the required exceptions. Integer primal and dual values agree with independent shortest augmenting paths, 240 tiny matchings and 10,464 single-pool orders. The edit and bypass columns concern different modifications of the model. Neither gives sufficient modifications. See [certificate.json](../../results/work/W734/certificate.json) and [robust.json](../../results/work/W734/robust.json).

### Follow-up J — short exact replay

Filter a tape to any two or three of a pool's members and collapse identical runs. The resulting observations must still be prefixes of one word. Of 3,403 pairs, 406 and 326 pass at c1 and c3 respectively. Only three of 91,881 triples pass per frame. Even the compressed rule alone needs at least 40 pools because three passing triples permit at most three units of excess over pairs. A four-card pool would require **four** distinct passing triples. Therefore no larger pool needs testing. [short.py](../../scripts/work/W734/short.py) independently reads the base-five CSV digits, then tests the remaining pairs and triples by deleting accepted events from each pending suffix. Every one fails. All 83 singleton tests pass. This reproduces the primary all-size conclusion without native code.

### Follow-up L — the support check accepts real covers

The 16 planted 37-pool cases include 592 known groups and 251 rejections. In each packet only one normalized schedule with six or more distinct positions reaches the nine-unit bound for the nine supplied triples. It is the planted schedule. All 16 pass the pair support check at exactly 37. In the four contrasting packets the overlapping triples admit 205,522 possible schedules in total by raw excess. All are rejected by a single mark per schedule. Both enumerators agree. These checks use the designated candidates, without asserting uniqueness over all synthetic partitions. See [boundary.json](../../results/work/W734/boundary.json).

### Follow-up M — using the c0 value instead of its slot

Advancing by the printed c0 value at reset admits zero nonsingletons under any of the 12 fixed policies. Even selecting an allowed start independently for every panel and pool gives just one eligible pair on D9 and 20 on D at each frame. Including carry increases these counts to 15 and 111 respectively. Pure continuous use admits no pair. Neither traversal finds any eligible size 3..57, so even this union cannot reach 37 groups. The largest observed draw count is ten. The 120 tiny checks cover 8,750 subsets, and 48 bilingual packets supply 1,368 known pools with 1,414 retries. All pass. With this option disabled, the C replay reproduces all non-timing fields. See [card.json](../../results/work/W734/card.json).

### Reproduction checks

An ad hoc comparison after M initially imported W672's similarly named audit helper. Restoring the local module path after loading W704 corrected the import. A direct field comparison confirmed the C replay. All new C++ files also pass the compiler’s syntax and warning checks with `-Wall -Wextra -Werror`. The final [audit](../../results/work/W734/audit.json) ran 25 commands in 446.79 seconds including builds. All non-timing fields in the 28 experiment files matched, and the standalone verifier returned 83, 0, 0 in both frames for sizes 1, 2 and 3. Including the audit, 29 compact results total 61,518 bytes, largest 9,991 bytes. The staged budget check had no staged inputs, so these files were measured directly. The temporary binaries and verification copies were removed. No files were staged or committed.

## Limits

All negatives require stable disjoint membership, one output per request, the stated framing and the specified reset or continuation law. The first-appearance obstruction uses common reset and permits no bypass of an unseen proposal except the initial bar. The private-cursor proofs do not cover shared draws across letters, changing pools, overlap, arbitrary extra state updates or unrelated phases outside the tested laws. The arbitrary-tape positive covers may require streams unrelated to the generator. All nine panels were already public. No distributional or held-out claim, fitted Eye key, plaintext search, readable output, solution or gate credit is involved.

Interrupted searches and the oversized seven-origin query remain UNKNOWN in their own right. The reported decisions use completed independent bounds or verified constructions. No negative above depends on partial counts from either interruption or the cap.

## Next

For a separate item, determine how far apart the panel starts must be if each panel chooses a single delay shared by all pools. The span must exceed eight. A 60–90 minute structural follow-up could bound the minimum span by combining the six-origin panel restrictions with the pairwise displacement checks, starting at span nine and requiring direct full overlap validation of any positive. The reset law requested here is decided for all sizes.

WORK_SUMMARY id=W734 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
