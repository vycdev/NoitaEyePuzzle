# W801 — Let each letter skip its last spelling in a fresh shuffle (Codex worker, GPT-6, 2026-12-15 00:39:57–01:25:59 UTC)

## Result

**NOTHING.** I tested whether a new shuffle at each character chooses the first spelling of a letter while skipping its previous spelling.
None of 1,944 fixed books and shuffle settings completed even one panel. The longest legal prefix was nine characters.
Even with arbitrary groups and a permanent choice of rule per group, every setting needs at least **81 groups**. The proposed alphabets allow at most 37.
Any three panels already contradict this rule. E1 and W1 alone fit 37 groups, as do the same two panels on all 16 comparisons.
The result concerns the specified priority orders and spelling rules. It gives no plaintext and leaves other ways to choose a spelling open.

## Test as fixed before running

Tier 1, all panels already exposed. The W801 work order authorizes this screen. Owned paths are this note and `scripts/work/W801/`, `results/work/W801/`, `generated/work_W801/`. No fitted Eye decoding or gate. Targeted searches for fresh shuffles, last/previous spellings and shuffled homophones in `notes/IDEAS.md` and `data/research-map.json` found no exact test. The map's shuffled-homophone-pools uses exhaustion. [W747](WORK_W747.md) uses increments, [W735](WORK_W735.md) a clock mask, [W709](WORK_W709.md) rotated books and [W770](WORK_W770.md) free choice among draws. Here a new total order and the **last emitted rank of that letter** determine each print.

* Inputs only from `data/derived/{messages.json,trigrams.csv}`, `results/work/{W671/deck,W672/homophones}.json`, `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`. Rebuild base-five triples and check against JSON and physical rows in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check deal, c0, 66,5 and all shared openings including 24/20. Use W709, W713, W720/W735, W721/W732 and W747 scripts. PATH has python3 without NumPy, so use standard-library sections and list storage.
* Start with identity 83, state 234899046, p=2147483647. Before a draw multiply by 16807 mod p. Exchange i with nearest integer to i·s/p for descending i from 82. Use D9 after nine draws (1465118639), D after 82 (278659395) or D after one further singleton draw (1914101305). Reset per panel, retain c0 and any earlier fields before c1 or c3, clock zero there. SD removes the predecessor from B each time, initially B[0] or actual c2. M starts at B or exchanges c2 to top for c3. Read slot r>0 as r−1, swap with top, rotate tail left by 0 (U0) or r (U1). A forbidden first read rejects. Shuffle fresh identity 0..81 with i=81 down to 1 from the continued stream at every clock including singletons. Take the list or its inverse as the order throughout. 36 settings.
* Literal first. W672 records 74 and 83 only. Check both lengths against W709 and use its 82-entry allocation. EN27 and FI30 including space, group/layers/cycle, plain or gather rowwise indices down ragged columns sorted by (keyword character, original index) using the eight W709 keywords without deduplication. 54 books × 36 settings. Empty memory at reset. For a requested nonsingleton always take the first member other than its previous print, even after long gaps. A singleton prints itself. Decode by rank and test each print. Read every complete literal panel. Only sustained English or Finnish under one setting and two exact nine-panel replays including frames could qualify as a reading.
* Anonymous decision next. Allow **any** partition of all 82 ranks into 27, 30 or 37 nonempty sets. Each permanently uses either skip or ordinary first member. At y every earlier x in the same set must have been observed strictly more recently than y in this panel (last unseen = −1). Otherwise x cannot have been skipped. Use this necessary pair graph, enumerate every clique, then test both policies by projecting visits and replaying, as in W747 rings and clique checks with new constraints. Independently scan observations for higher-priority members, requiring none for ordinary and at most one for skip, which must be the most recent group member. Reject a repeated most recent y under skip for nonsingletons even when there are no higher members. Rebuild the graph and enumerate independently. Decide disjoint exact cover by savings of size minus one with singleton fill and by covering ranks. Include unused ranks. Check any witness in memory by forward replay on all nine bodies, keeping counts only. No names or language scores.
* Run controls first with Python Random streams labelled by 801 and arm. Compare exhaustive tiny partitions and both policies against direct generation including empty, unseen and repeated cases. Require 48 full-size practice packets across EN and FI, nine panels at each frame's lengths using normalized Kalevala (NFC uppercase, nonalphabet runs to one space, trim, retain book matter). Include both policies, first uses, long absences, mixed books and wrong-direction comparisons. Check shuffled rows independently by jump-ahead and readers by physical replay. Test ragged columns by a second construction. Run identical decisions on eight global random bijections of c1 onward keeping c0 and eight shuffle-head controls (permute first 74 of D9 and D together by the same index permutation per draw, keep tail and generator fixed).
* Descriptive X₄ per batch 47. For each language and k=1..4 use 2,000 pairs of normalized Kalevala excerpts with 20 shared initial letters, k substitutions to independently chosen different letters then common suffix, cycling literal books and settings. Count from first difference to first four consecutive equal prints, censor at 40, report median and fraction ≤4. No statistical selection. All comparisons are controls. NOTHING requires literal misses and checked rejection of all 108 anonymous cells. A bare cover is UNCLEAR. A failed check or cap leaves affected decisions UNKNOWN. Limit each implementation to 1,500 CPU seconds overall.

### Follow-up 1 — allow an unknown initial list

Fixed after 52 main pair edges, just four legal doubles across 36 settings. Perhaps the priority list began with a secret ordering of the ranks. Keep the 36 settings and all comparison packets, but let **each group** assign its ranks to arbitrary distinct shuffle labels, even reusing labels between groups. This contains any common renaming of the priority lists. In either direction take the printed rank whose assigned label comes earliest, with **optional skip on each visit** of the last spelling only. Start empty as before. There is no claim about inverting a disguised list after renaming its entries. Also pool choices of direction and matched continuation separately per group on each fixed trace.

Under optional skip, deleting other members preserves legality. If the previous member was deleted, the print is now first. Every projected pair and triple must therefore work under the restricted injection. For a pair precompute all clocks when x must precede y and conversely. Intersect the permitted labels and join compatible pairs into triples, then check every triple by projected visits. Independently test order signatures for all ordered label pairs against required clocks derived from projected visits and replay triples by last-use times. Compare feasible sets. For a negative it suffices to hit every feasible triple by fewer than 82−2A ranks, since deleting the hitting set leaves only singletons and pairs. Also use a bound by the ranks incident to feasible pairs. These are one-sided tests. An insufficient bound is unresolved. Use the same caps and no fitting. Check exhaustive tiny injections and 48 bilingual full practice packets using unknown shuffled labels and optional skips, including triples from larger groups, and verify any negative bound by direct set operations. No timetable or labelling recovered.

### Follow-up 1b — account for incompatible partners

Fixed after the first lower bound left some 37-group settings unresolved. For the same candidate sets seek a weight certificate, giving each rank 0, 1 or 2 points. No possible pair may exceed 2 points. No feasible triple may contain three positive weights. These suffice for all group sizes since three positive members would give a feasible triple. A total above 2A excludes. Start with low-degree independent ranks of weight two, strike their neighbors and hit residual triples, or start with a triple hit and increase isolated weights. Try deterministic degree and coverage orders. Verify the total and **every** required inequality independently, including all larger planted groups on controls. Insufficient certificates leave that scope open.

### Follow-up 1c — restore permanent policies for the unknown list

Fixed before the weight test. In the same pass, improve the bound specifically for the requested permanent policies. For ordinary groups check pair priority **at every occurrence**, including after the other member. For skip pairs require alternating projected visits and first-use priority. Larger skip groups may fail this pair test after projection, so grant every rank incident to any discretionary triple as potentially shared. Ranks outside these three unions are forced singletons. Also compute a bound from connected components after adding every edge of discretionary triples to the legal permanent pairs. Check permanent pairs independently by original visit replay versus clock constraints over all injections. Validate against complete injection enumeration on tiny cases and permanent-policy full plants. Retain the same coverage, unresolved rule and caps.

### Follow-up 2 — forget the length of memory

Fixed after the main decision. Keep the matched fresh priorities but let the letter skip **any subset of all previously printed spellings** on each visit, with no expiry, no permanent policy and no obligation to skip. Include per-group stop and direction unions as in Follow-up 1, plus the choice of direction independently on each visit at a fixed stop. This tests whether the length of memory is responsible. A pair is incompatible if an unseen member precedes the output in all available orders on any visit. A set is feasible exactly if on each of its visits some order has no unseen higher member. Check this by first-occurrence positions and independently by physically striking already observed ranks. Use every pair and triple in weight certificates, with component bounds too. If the bound fails, enumerate all cliques of the compatible pairs and check sets directly for exact cover, provided clique volume stays below two million per cell. Treat residuals as unresolved. Test all tiny groups and 48 fresh supplied practice packets, including skipping more than one previously printed spelling on the same visit. Use identical checks on the 16 comparison packets. Same caps.

### Follow-up 1d — disjoint triples under discretionary skipping

Fixed after 1b/c. Even though the permanent version closes, three single settings and six unions still have a weak bound for A=37 with optional skipping and unknown labels. Test the sharper necessary condition that disjoint groups of size ≥3 have total excess (sum of size minus two) at least eight, granting arbitrary pairs elsewhere. For each unresolved set include every set of size ≥3 having all its triples in the candidate set, even if the underlying injections disagree. Enumerate these complete subsets by extension, and independently by joining overlapping faces. Branch over disjoint subsets until excess eight, checking rejections by a second traversal or independently checked bounds on the search tree. A hit only passes this necessary condition. Test tiny random hypergraphs by exhaustive partitions, include examples with groups larger than three, and validate on constructed full books with induced triples. Limit two million nodes per case. Check all unresolved comparisons too.

### Follow-up 2a — exact cover at a tight weight bound

The generic savings search was stopped on a random-head comparison after H5. No interrupted result counts. Retain the same group enumeration, with prechecked integer weights at most two per allowed group. For k groups on remaining ranks of total weight W reject if W>2k. A chosen group must cost at least W−2(k−1). Branch on a rank with fewest eligible groups. Check an empty search by covering all choices at each visited node with an independent implementation or a direct certificate. Compare to exhaustive tiny partitions. Limit two million cover nodes per route per cell.

### Follow-up 1e — actual anonymous groups for the remaining label cases

Fixed after 1d. For each unresolved A=37 decision, check every larger candidate group (≥4) for a single injection within the group instead of granting unrelated triple assignments. For a known group only its previous member may outrank the print. This gives binary inequalities between assigned labels by clock. Intersect domains and search injectively, and independently compare to the order signatures of column pairs by last-observation times. Validate accepted groups by actual priority replay. For the disjoint cover use rank branching, weight bounds and/or disjoint excess with a matching check on leftovers. Verify failed branches with independent group and cost checks. Require every surviving group including pairs/triples to replay under an explicit anonymous injection, reset the memory and re-emit the nine wires. Arbitrary label reuse **between** groups remains allowed. No retained assignment, order or names. Recheck tiny injections and supplied cases before the screen. Limit two million nodes per cell per traversal, leave capped cells unresolved.

### Follow-up 1f — require a single unknown starting order

Fixed after 1e. Discretionary skip with independently reused labels fits at 37. Now require **one permutation** from ranks to labels across groups, still allowing discretionary skipping. Focus on the 36 single settings and corresponding nulls, with previous checked rejections inherited. In particular c3 U0 starts at c2, then only swaps with the top. Renaming initial tail slots commutes with every exchange, so all relabellings and random heads should be exactly equivalent in this variant. Verify by canonical first-occurrence sequences and a full bijection before reusing a decision, and transport and physically replay any witness for each aliased case. Duplicate decisions give no evidence.

For each eligible group enumerate injective label sets satisfying its clock inequalities, retaining only existence within a label set. Find disjoint triples and larger groups providing enough excess with no repeated labels or ranks, then cover remaining ranks by disjoint pairs and singletons using unused labels. Check branches independently on rejections, validate all numerical survivors against physical priority and deck rules, store only counts. Check exhaustive tiny simultaneous permutations and full supplied books. Limit two million search nodes per case and route. Caps are unresolved. No language or key output.

### Follow-up 1g — independent shared-order rejection proof

The two shared-order traversals changed ordering and projection but had equal node totals. Before treating these rejections as closed, recheck using explicit sets. Choose a high-incidence rank and branch on no large group there or every large group containing it. Verify excess bounds on remaining ranks by complete triple hitting. At sufficient excess choose pair rows by a scarce rank or label, permitting singletons with arbitrary unused labels. Require agreement with exhaustive simultaneous tiny books and all non-aliased remaining cells. Same cap.

### Follow-up 3 — skipped calls before and between shuffles

Fixed after 1g. The dealer and selector might share a generator with other operations. Keep fresh 81-call shuffles and the original ranks and memory rule, but allow a common delay d before the first row and j extra calls between rows (including zero, an extra singleton and enough for a second full shuffle). Test j=0..83 and d from zero through a power-of-two block. Select the block using **only practice timing**. Take the largest of 256, 512, 1024, 2048, 4096, 8192, 16384 giving an estimated ≤760 CPU seconds on the slower route for all 17 packets. Estimate with at least 8,000 practice trace/direction/schedule evaluations per route. Hard stop at 900 CPU seconds per route on this extension, retaining only independently completed schedules. Use the same aligned starts and c0, the same nine bodies and all comparison packets. The D82 and D83 menus overlap except for one delay at each end. Count these aliases once. No new literal search or language selection.

Use only the necessary recency graph, so any rejection also covers optional skipping. At least 45 edges are necessary for 37 groups since a group of m contributes m(m−1)/2 edges but saves only m−1 groups. Also at least 46 non-isolated vertices are necessary. Check both by two routes, one merging clock observations and intersecting masks, the other deriving eligible predecessors afresh per visit from intervals within panels, with a different shuffle construction. Require agreement per schedule on counts and/or edge fingerprints. Where the easy bounds fall short rerun the original decision if affordable, otherwise leave unresolved. Check tiny and full bilingual controls over both directions, including nonzero delays and extra calls, first-use ties and silent ranks. A time cap is UNKNOWN everywhere beyond the verified range. No extrapolation to unknown states or other schedules.

### Follow-up 4 — how many exceptions does the rule need?

Fixed while the separate phase sweep runs. For each of the original 36 settings, all three widths and the same comparison packets, allow optional skipping on each visit. Use both empty memory and a stronger counter-hypothesis with an arbitrary initially remembered spelling for every group separately in every panel. In the latter the first observed member can be first or second in priority. Allow any rank of the group on an exceptional print, which still updates memory. Count a fault once per panel and clock regardless of how many higher-priority members intervene. These are selection errors on fixed rank streams. They are not distances in edited raw glyphs, since changing an earlier glyph could change later ranks.

Prove **lower bounds**, not exact minima. For each group G and y in G, let f(y,G) count its required exceptions, C(G) their sum. Assign nonnegative integer prices w(y) and a common allowance L per group. If sum of prices in each G is at most L+C(G), any A-group partition costs at least sum(w)−A·L. Deleting any member can only decrease each remaining f. If the last member vanishes, a previously legal y is first among those left, or still a permitted first visit. Thus a smallest violating group must have w(y)>f(y,G) at every member. Enumerate only groups with positive possible contributions, using per-rank upper prices bounded by visit counts and at most seven. Compute prices by greedy feasibility or dual optimization. Certify the inequalities by a second traversal with independent per-event costs, not by trust in optimization. Report the strongest certified bound among the attempted allowances. A zero bound is inconclusive. Use a two-million-subset cap per cell per traversal and retain only complete certificates. Test against exhaustive small partitions and supplied practice books with known selection exceptions in both languages. No inferred text. Same cumulative CPU limits.

### Follow-up 5 — irregular extra calls

Fixed during Follow-up 3. Replace its constant delay and stride by any nondecreasing cumulative count d[t] in 0..K, reset and shared across panels. The row at t starts after 81t+d[t] calls from the matched stop. This allows K singletons, repeats or other interruptions anywhere including before the first row and multiple at a clock. Keep all 36 cells including both D continuations and all controls. The two D menus overlap on 1..K cumulative calls counted from D82. Each clock vector counts once per declaration. Check K from 1 through at most 8, jumping to the strongest affordable value, and inherit by nesting. If costs grow too fast, retain the strongest completely checked K. No claim for further calls.

For each pair precompute which delays are legal at each clock using actual previous visits. For a fixed prefix, allow each pair a separate nondecreasing completion of the suffix. This superset is a bitset recurrence over clock and current delay. Branch only while at least 45 pairs remain. Independently branch on the delay at middle clocks with permitted intervals on either side, recomputing pair feasibility on the resulting segments from projected visits. Count every monotone clock vector by binomial coefficients at pruned branches on both routes. A complete schedule with 45 or more edges is unresolved pending further checks. Check tiny cases against explicit vector enumeration, full bilingual cases with multiple arbitrary interruptions and wrong timings, and control clocks against direct shuffles. Limit each route to 320 additional CPU seconds including development tests and five million branches per cell, within the same overall cap. No credit for incomplete levels.

### Follow-up 5b — resolve the interrupted-clock caps with interval bounds

The forward tree capped at K=8 on the Eyes and at K=7 on H2. The middle-clock tree used far fewer branches. Before further timing tests, replace the forward implementation by splitting near two fifths of each interval and branching on its delay, choosing the widest time interval first. Use a separate table of feasible segment masks obtained by scanning clocks backwards with a running union over possible next delays. Keep the second route's balanced middle clocks and recursive table. Compare counts against K=6 and tiny controls. Use 128-bit counts. First run K=8, then try K=10,12,14,16 in order for stronger coverage while both routes complete. Stop escalation on the first new cap, any surviving 45-edge graph, or if the previous cost times five would use up the remaining 5b allowance. Use at most 245 CPU seconds on each route here, within Follow-up 5's total, and the same five million node cap. Count only complete cells.

### Follow-up 5c — check the K=12 remainder by rank support

K=10 completed. K=12 completed on the Eyes and the first ten comparison packets before the second traversal capped on a head control. Keep all earlier receipts. For that level add the necessary 46-incident-rank condition at internal nodes in both interval traversals, one accumulating endpoints by set bits and one checking by rows. Repeat the K=12 cells, compare to prior completed decisions, cross-check tiny enumerations including rank support and full controls. No larger K here. Keep the node cap and allow 85 more CPU seconds per route within Follow-up 5.

### Follow-up 6 — private timing for each letter

Fixed after 5c, while the common-phase run continues. The phase rejection concerns a single tape. Now let each group independently take its own matched continuation, direction, initial delay 0..2047 and 0..83 extra calls between rows. These private streams still advance on the **panel clock** including absences. This is a joint cover question across schedules. Keep the 12 rank streams fixed, memory empty. Test both permanent policies and the more permissive discretionary skip. Use all 16 controls.

For every phase, enumerate triangles in the checked recency graph by closing edges and independently by complete neighbor intersections. Test optional and permanent projected triples by direct replay and last-clock constraints. For optional skipping, every feasible larger group induces all its triples in the same phase. For permanent skipping or ordinary prints, a three-member group must pass one of those policies, but for any larger group grant every triangle participating in a four-set with all four optional triples in the same phase. Union across phases separately for each fixed rank trace and policy family. Grant arbitrary pairs. Check whether a hitting set of size under eight exists, else use the disjoint excess test. This is a necessary bound only. Unresolved if it fails. Check against direct enumeration on constructed small graphs and 48 full supplied packets with per-letter timing and mixed policies. Budget 300 CPU seconds per route here, within the cumulative cap. No gate or fitted reading.

### Follow-up 7 — locate contradictions without relying on nine complete panels

Fixed after 5c. For the original 36 settings, measure the earliest equal-length prefix at which the basic 45-edge or 46-incident-rank necessity first fails, truncating shorter panels at their ends. This is a rejection time for a bound, not an exact prefix optimum. Also check every nonempty subset of panels for a simple contradiction. Intersect the respective recency graphs, repeatedly choose a vertex of smallest remaining degree, delete its neighbors and keep the vertex in an independent set. Each kept rank must have a different letter. Compare a few fixed tie orders (ascending, descending and highest original activity). Check every pair within a claimed independent set by a second scan through rank projections. Verify prefixes independently by first conflict clocks. Check controls with known books and every comparison packet. Only certified lower bounds count. No attribution or holdout claim.

### Follow-up 7b — three panels under the actual permanent rule

Seven Eye triples still have at least one 37-group cell not settled by 7's simple independent set. For every three-panel 37-group case below threshold in any packet, drop ranks never printed in the subset. Removing only unseen ranks preserves the printability of all retained sets (singleton always allowed). Enumerate projected pair cliques among observed ranks and retain an edge only if a whole clique passes a permanent policy. Recompute the independent lower bound. If needed, obtain integer dual weights as in 1b counting singleton coverage or test disjoint cover on the reduced alphabet. Verify all eliminations by a second group check and a complete subset traversal. A smaller observed-rank cover is inconclusive unless extended to all 82. Verify the projection on supplied practice books. Limit 100,000 cliques and 100,000 cover nodes per residual cell. No credit for caps or unextended witnesses.

### Follow-up 7c — is the three-panel result sharp?

After the 15 unresolved Eye setting/triple combinations all failed, look for a **positive** two-panel example at 37. Use E1 and W1, the strongly overlapping pair. Test the original settings in declaration order, stopping at the first verified example per packet. Require a disjoint cover on printed ranks, assigning any unprinted ranks together to a free group. Check full membership including unused ranks, both policies, regenerated ranks and both full framed panels. Verify on practice data, compare the same way on each null. This can only show that two panels sometimes suffice for compatibility. A miss or capped heuristic is unresolved, never an exclusion. Limit this constructive check to 40 CPU seconds overall.

### Follow-up 6b — finish the single private-clock comparison

L4/D/c1/U0 alone passed the discretionary excess bound at 37. The same-phase check found zero admissible four-sets, so only pairs and actual triples are possible there. Reconstruct the union of pair and triple choices, retaining one schedule per group transiently. Use disjoint search and W470 maximum matching with component certificates on the remainder, and recheck a rejection independently by branching on ranks. Verify any numerical example by literal shuffles, observing optional skips and replaying all nine comparison panels. Count no larger implications. Limit two million cover nodes and 30 CPU seconds.

### Follow-up 8 — positive control for every literal setting

As a final safeguard against a systematically rejecting decoder, plant nine practice passages at each of the 1,944 literal settings using the first two available members in each priority order. Require the exact requested letters and every rank to replay through the original last-spelling check and the independent reader. Include every keyword, column layout, direction and start. This is a supplied-book test only.

### Follow-up 9 — advance only when the letter prints

While assessing the last remaining timing alternative, I found a direct test. [W704](WORK_W704.md) uses 83 glyph pools and deletion of the previous wire label. Here the groups are on 82 SD or M ranks. For any deterministic per-letter visit clock with identical reset in every panel, including fresh shuffles indexed by visit instead of panel time and permanent skipping, each group prints prefixes of a single sequence. Every projection onto two members must also give mutually consistent prefixes. Compare all pairs on the 12 traces per packet, directly and independently by merging occurrence times. Bound the group count by independent ranks or connected components. Test exhaustive tiny projections and 48 bilingual full practice packets with both policies. This requires identical initial state for each letter across panels, no shared clock and no other reader feedback.

## What was run

Run from the root with stock Python 3.9.6 and clang++ in C++17 mode. [Scripts](../../scripts/work/W801/) and [compact results](../../results/work/W801/) share basenames except that `main.py` writes controls, literal and cover. In the commands below the measured practice choices are pinned at 4096 and 8 for reproducibility on machines with different speeds. The bench commands measure them again. Full regeneration overwrites only W801 results and build products.

```sh
d=scripts/work/W801
sh "$d/build.sh" labels phase interrupt private comparison subsets faults two
for job in main labels weights packing complete shared proof memory faults
do
    python3 -B "$d/$job.py" || exit 1
done
python3 -B "$d/phase.py" bench
python3 -B "$d/phase.py" screen 4096
python3 -B "$d/interrupt.py" bench
python3 -B "$d/interrupt.py" screen 8
for job in interval support private comparison subsets three two audit positive visit
do
    python3 -B "$d/$job.py" || exit 1
done
```

[model.py](../../scripts/work/W801/model.py) uses the W735 shuffle loop with list output, W721's reader through W732, W713's physical frames and W709's books. W747's projected visits and clique checks were adapted to the new rule. Its ring step and shared-tape constraints do not apply. [decision.py](../../scripts/work/W801/decision.py) reuses the two disjoint-cover searches in W747/run.py and adds a witness check. W470/matching.py supplies matching and upper-bound certificates for leftover pairs. Seeds are `Random("801/"+arm)` as specified in the scripts. The two normalized sources contain 804,424 and 539,802 characters.

| Work including comparisons | Measured seconds |
|---|---:|
| Main controls including edits / literal / anonymous | 5.21 / 5.72 / 8.91 CPU |
| Unknown labels, weights, disjoint packing, completion, shared permutation, separate proof | 41.4 / 120.5 / 46.4 / 51.0 / 11.0 elapsed, then 4.2 Python CPU |
| Flexible memory / cost certificates | 37.6 CPU / 70.6 elapsed |
| Fixed delays and gaps | 374.01 and 426.57 CPU, 847.2 elapsed |
| Irregular calls, initial / intervals / support | 22.3 / 61.3 / 50.3 elapsed |
| Private clocks / last comparison | 182.65 and 208.76 CPU, 415.3 elapsed / 5.0 elapsed |
| Subsets / residual triples / constructive pair | 17.0 / 14.8 / 2.7 elapsed |
| Full prediction audit / all-setting practice / visit clocks | 14.95 / 12.90 / 29.24 CPU |

The two longest programs interleave their own implementations in one process. Shorter runs sometimes overlapped them. A conservative research tally charges both implementations' work on the smaller jobs to each route, including 125 seconds for the stopped comparison search, and the corresponding native time on the two long sweeps. This comes to about 1,420 CPU seconds on the slower route, below 1,500. No unresolved main decisions. I stopped extending the menu before the hour because the original family and the size of its smallest sufficient panel sample are settled, and another comparable schedule sweep would exceed the route budget.

## Results

### Fixed books and exact covers

The two data representations, physical rows, W671 draw record, all three stop states, nine dealt cards and all opening lengths agree. There are 12 distinct numeric rank packets per input, each with all 82 ranks observed. The two D stops share ranks, both priority directions share ranks, and neither removes a shuffle setting. No forbidden starts in 612 packet/settings. At c1 there are 1,027 visits, at c3 there are 1,009. All 54 books and induced partitions are distinct.

| Input | Literal panel trials | Complete | Most legal prints before a conflict | Pair edges across settings | Legal two-rank groups | Covers at 27 / 30 / 37 |
|---|---:|---:|---:|---:|---:|---:|
| Eyes | 17,496 | 0 | 9 | 52 | 4 | 0 / 0 / 0 of 36 each |
| Eight body relabellings | 139,968 | 0 | 9 | 494 | 50 | 0 / 0 / 0 of 288 each |
| Eight random heads | 139,968 | 0 | 12 | 469 | 49 | 0 / 0 / 0 of 288 each |

Of the Eye trials, 11,445 fail on the very first print. Across all first failures 17,442 choose the wrong priority and 54 repeat the forbidden spelling, counting the repeat first on overlap. The English maximum is eight at D82 c1 U0 list, group/KORTITRIIMUJA on W3. The Finnish maximum is nine at D82 c1 U0 inverse, layers/EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE on E3. No complete panels existed to read. A separate forward implementation generated all 1,978,992 predicted prints per input from the first two members per letter and matched every first-failure histogram.

**Why 81 is exact.** On observing y, an earlier x of the same letter would have to be the skipped last print. Thus it must have appeared more recently than y. Test both directions of every pair over every reset. Every group must be a clique. None of the 36 Eye graphs has a triangle. Of 52 pair incidences, 48 fail full replay. Exactly one pair each works under skip in D9 c1 U0 inverse and D9 c1 U1 list, and under ordinary printing in D83 c1 U1 list and D83 c3 SD list. The four settings admit 81 groups by filling with singletons. The other 32 need 82. The sole comparison triangle also fails. All 1,836 anonymous width decisions across all inputs were checked by both cover searches.

**Sample size.** The simple pair bound rejects after 50–68 aligned prints per panel across the 36 settings. Every four-panel subset forces at least 46 different letters by pairwise incompatibility alone. All 84 triples reject 27 and 30 groups this way. For 37, 77 triples reject immediately and 15 individual setting/triple cases remain across seven triples. After removing unprinted ranks and checking every candidate group, each residual case needs at least 46 groups. The same three-panel conclusion holds for all comparison packets. Two panels can fit. E1/W1 at D9 c1 U0 list replay all 200 prints with ten singletons, nineteen pairs, seven triples and one unused 13-rank group. All 16 comparisons also fit E1/W1 in at most five tries. No letter names were selected.

### Practice and return times

* 120 tiny packets, 10,800 partitions and 37,720 policy settings yielded 6,263 valid settings. Exhaustive simulation agreed on 298 positive and 302 negative width decisions and all 4,360 nonempty subset checks.
* All 48 supplied practice packets (24 per language) passed, covering 48,864 visits, 1,368 groups, 8,392 first uses, 745 returns after at least 60 clocks and 4,727 actual changes due to skipping. Wrong priority direction invalidated every supplied packet. All 17,496 panels of the separate all-setting positive control reproduced the original practice text and printed ranks.
* The table gives median X₄ and the count with X₄ ≤ 4 out of 2,000. The separate replay matched all 16,000 return lengths by histogram. The scripts record counts by reader and censoring in [controls.json](../../results/work/W801/controls.json).

| Edit length | English median | English short | Finnish median | Finnish short |
|---|---:|---:|---:|---:|
| 1 | 2 | 1,237 | 2 | 1,226 |
| 2 | 4 | 1,049 | 4 | 1,054 |
| 3 | 6 | 872 | 7 | 828 |
| 4 | 8 | 603 | 8 | 553 |

SD and U0 often rejoin quickly. U1 has median 40 (the censoring value) for every edit size and language. This descriptive difference cannot rescue the failed print rule.

### What the relaxations changed

**Unknown initial ordering.** Permanent policies still need at least 59 groups even granting a separate assignment of shuffle labels per group, or 53 allowing each group its own direction and matched continuation. With optional skip and label reuse, one of 36 settings fits 37 groups (D83 c3 U0 list), and six of 12 traces fit when pooling choices per group. These fits replayed all nine panels. The corresponding comparison counts are 17/576 and 84/192. At c3 U0, any permutation of the initial tail positions commutes with the exchange. This explains the same anonymous example on every comparison. The script checked canonical traces and transported the example.

Requiring a common permutation eliminates every single-setting fit. The Eye case admits 12,584 pair, 613 triple and two four-member rank/label combinations. Neither way of traversing the disjoint cover finds a solution (6,985 large-group nodes each). The separate rank-first proof closes in 6,539 nodes plus ten pair checks. The extra H4 comparison case fails as well. Controls include 106,904 tiny pair/triple injections, 255,226 whole-group injections, 1,833,120 simultaneous tiny books and 1,534,200 in the separate proof. The mixed per-group continuation case with label reuse remains only a relaxation.

**Longer memory.** Allowing arbitrary skips of previously seen members requires at least 71 groups for a fixed order, 65 under per-group pooling, or 41 when choosing the direction separately per print. One head comparison, H6 D82 c1 U0, fits the last variant at 37. The replacement weighted search took 42 nodes there. Direct checks covered 5,664 small sets, 429 tiny cover decisions and 48 full plants including 13,902 multiple skips.

**Exceptions.** These are certified lower bounds across the original 36 settings, allowing optional skipping. All 366,118 retained Eye constraints were used for pricing. Independent projected visits checked the final inequalities. [faults.json](../../results/work/W801/faults.json) records each bound, allowance and 82 one-digit prices in rank order.

| Memory at panel start | 27 groups | 30 groups | 37 groups |
|---|---:|---:|---:|
| Empty | 193 | 172 | 126 |
| Any initial spelling per letter | 100 | 79 | 34 |

Greedy price orders used descending visits and ascending constraint incidence. The ceiling per rank was the smaller of seven and half its visits rounded up. On 31 supplied controls the larger search capped, so only separately certified bounds at ceiling three count there. No Eye or comparison price search capped. Tests covered 62,244 inequalities, 48,174 tiny partitions and 48 full practice packets. The comparison minima at 37 span 115–131 and 29–41 respectively.

**Timing.** These are separate extensions. Each changes the clock law with the original rank interpretation and empty memory.

| Extension | Eye coverage after schedule overlap | Checked result |
|---|---:|---|
| Common delay 0..4095, fixed extra gap 0..83 | 8,258,544 | At most 19 edges and 21 incident ranks, below 45 and 46 |
| Up to twelve extra calls anywhere | 4,709,205,411,583,979,592 | All rejected by interval bounds |
| Private delay 0..2047 and gap 0..83 per group | 4,129,776 individual orders feeding 12 unions | All fail, even with optional skips |

The common-delay run tested 12,386,304 declarations before overlap. D83 with delay d and D82 with d+1 give identical rows. Both routes compared the actual edge lists for all 140,395,248 schedules across 17 inputs. The comparison maximum is 22 edges and 23 incident ranks. Practice checks included 5,552 true pairs and 300 independent graph comparisons with silent-rank cases.

For irregular calls the number of clock vectors at horizon H is C(H+12,12) per declaration, totaling 4,840,859,720,800,763,244 over H=136 or 134. Subtract six times C(H+11,11) at each horizon for D overlap. These are counts of schedules covered by proof trees. The first traversal capped at eight calls on the Eyes and seven on H2. The interval traversal closed ten everywhere, then capped at twelve on H2. The final support check closed all 612 cells through twelve with two complete trees. No inference from the incomplete runs. Both routes matched explicit enumeration on 3,895 tiny vectors and retained all 5,552 required pairs on 48 scheduled plants. A zero-delay substitution left fewer than 45 edges on only 15 of those 48 plants, illustrating that the bound is necessary only.

The private-clock sweep found 7,306 Eye triangles, 1,555 passing optional replay and 363 passing a permanent policy, counting occurrences across orders. No eligible four-set occurred on an Eye order. Every trace's union of optional triples can be hit by at most seven ranks. The remaining 75 or more ranks need at least 38 groups even granting every pair. Permanent unions need at most three hitting ranks. One relabelling L4 D c1 U0 survived only with optional skipping. Its 2,290 pairs and 108 triples gave a 37-group example replaying 1,027 comparison prints. All 6,336 planted triples in 48 full practice packets and 2,178 tiny triples passed their respective checks.

**Letter visit time.** If the generator and memory of each letter reset identically and depend only on its own visits, all panels must print prefixes of the same sequence for that letter. Filtering each sequence down to two members preserves prefix comparability. Across the 12 traces at most two pairs per trace meet this requirement. In both two-pair cases the pairs overlap. Independent sets force at least 81 groups throughout and at least 80 on all 16 comparisons. Direct word filtering and binary merges agreed, with 4,800 exhaustive tiny pair checks and 48 full practice packets.

### Checks and corrections

The initial control compared identical inverse rows in two container types. I normalized both to tuples before opening the Eye packet. I stopped the generic memory-comparison search during H6 and replaced it with the checked residual-weight search. The final L4 comparison helper first resolved an unrelated same-named Python module, then omitted the panel count in its native input. I restricted the import path and added input assertions, then reran after fixing a shadowed elapsed-time variable. The final comparison and the independent full audit passed. These implementation corrections changed no decision rule.

## Limits

All panels were known in advance. No statistical discovery, named unknown-key recovery, gate run, readable passage or solution is claimed. The two-panel example and the examples under relaxed rules carry no language evidence. The timing extensions do not combine all relaxations. They assume the specified reset, fixed rank partition and panel clocks. Arbitrary secret priority generation, changing groups and letter clocks with different panel-specific starting states remain open. No UI, external service, install, private fixture or historical answers were used. Nothing was staged or committed.

The 25 JSON receipts total 1,718,768 bytes. The largest is 451,770 bytes. The staged budget check saw no staged files, so the W801 files were also checked directly. Build products are ignored under `generated/work_W801/`.

## Next

No further W801 run recommended. A new priority generator or a different definition of a spelling would need its own prediction and budget.

WORK_SUMMARY id=W801 verdict=NOTHING readable=no gate=none eye_data=yes minutes=46
