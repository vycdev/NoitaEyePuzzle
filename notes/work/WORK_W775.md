# W775 — Turn the spelling book by any glyph table, or drive it by any tape (Codex worker, GPT-6, 2026-12-14 21:41:00–23:01:58 UTC)

## Result
**UNCLEAR.** With W764’s slot turn, no common draw sequence works for any 27-, 30- or 37-letter book. All 16 null packets also fail.
The nested clock orders alone pass on every packet. The contradiction comes when all letters must accept the same draw at each clock.
With matched Park–Miller draws, a working table must use at least four distinct turns and differ from the slot rule on at least 25 of the 83 glyphs, even allowing a global rotation.
The unrestricted table search capped in every cell. No table or text was recovered. Neither arm tests changing both rules together.

## Test as fixed before running

W775 only, [queue](IDEA_QUEUE.md), batches 46–48. All nine panels were already public. The current work order controls this screen. Targeted searches of IDEAS and the research map for homophones, turned books, tape order and Park–Miller found related static or cycling books but no exact duplicate. [W764](WORK_W764.md) fixed the turn and scanned every PM phase. [W732](WORK_W732.md) considered free draws on fixed ranks. Here the reading origin moves and either the draws or the turn map are free. The two relaxations form a union. Freeing both at once makes a larger family.

* Reuse scripts/work/W764 and its W709 dependencies. Check data/derived/messages.json in natural order against every base-5 CSV trigram, the c0 deal from results/work/W671/deck.json, 66,5 and 24/20 body prefixes. Deal from identity with seed 234899046, p=2147483647, advance by 16807 before each draw, descending rounded swaps. Pairs (D9,1465118639), (D,278659395), (D,1914101305). Reset per panel, c0 external. Start with g=B[0] at c1 or c2's glyph at c3. For each payload event t, y is the index of the output after deleting g stably from fresh B. Check by physical deletion. Set b=(a+y) mod 82 then g becomes the output. Partition all 82 entries into exactly A=27,30,37 nonempty sets in arbitrary positions. No plaintext constraints.
* Twelve settings per size per arm (three stops × two frames × two samplers), with stop aliases in A. Zero-based copy index in forward cyclic order from a is the count in [a,b) of members of b's set. For common u in [0,1), R rounds (m−1)u half up, F floors mu. One draw per clock, even for singletons.
* Arm A takes a=slot(g) mod 82 and arbitrary common u[t]. At each endpoint, every additional same-set member between two nested arcs forces a strict edge from the shorter visit's clock to the longer. Same-clock edges and cycles are impossible. Equal counts require no edge. Test jointly over the partition, including singleton choices, by exact finite constraints. Check cycles independently (topological removal vs reachability/DFS). Acyclicity alone need not suffice for R/F. For a full witness require nonempty intersection of the exact half-open inverse bins at every clock and replay all counts. Report the order-only relaxation separately if it differs.
* Arm B takes any function g→a in Z82 (global additive gauge free) and u[t]=s/p from the matched stop, after t+1 steps. Joint finite-domain CP over turns and partition, with W764 quarter and size tests on fixed/conditional arcs only. Check any UNSAT with a separate encoding or replayable proof. Cap at 1,500 CPU seconds per cell, also observing the overall job budget. Share identical cells and sound implications. Time-slice across all packets and sizes before deepening difficult cases. Unfinished cells UNKNOWN.
* Controls seeded by Python Random(775). Rerun W764 tiny exhaustive comparisons and check joint small instances against direct enumeration. Require 80 nine-panel plants per arm at the truth, balanced EN27/FI30 from W764 plants.py's two normalized data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt sources, weighted and extra-singleton books, random common draws in A or independent uniform table entries in B. For each arm, language and k=1..4 measure X_4 in 2,000 new forks across settings, changing each of k letters uniformly to a different alphabet member after 20 shared letters. Shared suffix. First four consecutive matching glyphs, censor lengths above 40. Report median including censoring and fraction ≤4, descriptive only. Once the last changed letter has passed, one common glyph synchronizes permanently.
* Nulls through both arms, eight independent common relabellings of c1 onward (keep c0) and eight random permutations of first 74 cards with final nine fixed. Retain the actual predecessor at c3 on relabels. A deleted first output is impossible. Keep decisions and counts only, check witnesses in memory, no fitted text, recovery or gate run. NOTHING only for verified exclusion in every Eye cell of both arms with controls passed. Any survivor, cap, failed power check or unchecked negative gives UNCLEAR. Call a survival generic if at least half the resolved matched null packets also survive. No statistical promotion.

### Follow-up 1 — bound the number of distinct turns

The unrestricted B pilot caps, so test all functions using at most two, then at most three distinct turn values on Z82. Values shared globally, independent choice per predecessor. Run all 12 settings and the same null menu, subject to time. Fix this before the family scan (the development probe already tried differences 1,13,41 at D9 c1 R on the eyes). Quotient out adding a constant. For every set, branch on predecessor rows. Reject only if every branch forces too many pools by the W764 size bound. Use the relaxed maximum size 56 and 37-pool ceiling together so a rejection covers all three alphabets. Require an independent second traversal or a replayable certificate for all negative claims. Include known-feasible small-image controls. Threshold for exclusion is complete verified coverage. Any cap leaves that portion UNKNOWN and does not change the main decision. Prioritize binary over ternary and target over null if necessary.

### Follow-up 2 — arbitrary monotone copy thresholds

After the A replay, drop R/F and let each letter have its own arbitrary nondecreasing function of a shared scalar draw, fixed across visits. Keep all other A rules. This strengthens the within-entry order screen by comparing ordinals across *all* endpoints of each pool. Enumerate internally valid pools as in A. Between disjoint pools reject reversed strict clock pairs, a necessary condition even without checking longer cycles. Bound total savings by compatible packing. If that is insufficient, require topological ordering of the combined strict edges before crediting any witness. Test both decks at c3 (a subproblem of c1), target 45 savings. Independently confirm any exclusion. Check tiny random packets and plants with independent per-pool thresholds. Try nulls if resources permit. A verified rejection covers every such sampler for that cell. Otherwise report only the resolved scope or UNKNOWN. This does not affect the main decision.

### Follow-up 3 — necessary distance to a turn rule

Fixed before running this extension. In B, center a Hamming ball at every f₀(g)=d·slot(g)+h or d·g+h mod 82, d,h arbitrary. Factor out h by rotating the partition, skip the duplicate constant, keep the same 12 settings, A values and 16 packets. For a table differing on H rows, delete every observation of those predecessors and ignore the replacement visits. Weight each distinct (g,y,t) at most 1/degree(g), using degree in distinct visits. Deletion costs at most H. For each endpoint b under f₀ and each m=1..56 find the minimum deletion cost C_b(m) permitting the nested single-site constraints. Allow independent deletions even within a row. Any valid table needs

    H ≥ sum_b min_m [C_b(m) + λ/m] − λ A   for every λ ≥ 0.

This follows by substituting the actual pool sizes, whose reciprocal sum is A. Maximize the bound on λ=0,1/8,…,8. Round weights and penalties down to millionths before taking an integer ceiling. Check each local cost with a second method (opposite orientation), exhaust tiny deletions, and require bounds no higher than the true distance on positive plants. Only a strictly positive verified lower bound excludes a ball of smaller radius. No claim of attainability, statistical lead or change to the overall rule.

### Follow-up 4 — redistribute the unit cost within each predecessor

The uniform weighting in Follow-up 3 can waste a predecessor's budget on easy visits. Keep its menu, λ grid, controls and verifier. Optimize a lower bound for A=37 by increasing the relative weights of visits deleted by the current cheapest local paths, normalizing within g. Take 12 updates per center (48 for the original slot rule) with relative multiplier 1+1/√round for deleted visits. Credit a bound for any A only when integer weights sum to at most one unit per row and both local-cost calculations agree. Take the strongest verified bound across iterations including the initial one. This remains a deterministic necessary condition. Time-limited runs count only completed centers.

## What was run

Ran from the repository root with the existing Python 3.12.15 in ~/eyeloop/venv and Apple clang++ 21. Only W775 scripts, this note, compact [results](../../results/work/W775/) and local build products/logs in generated/work_W775 were written. Elapsed minutes include the interruption between development and the final packing run. Timed caps can change branch counts on replay. A Python name collision briefly started W709's synthetic controls during follow-up setup. I interrupted that import before its end-of-script write, checked the W709/W764 directories and pinned the W775 import. The initial fork loop repeatedly counted whole books, so I stopped it and replayed from seed 775 with the identical unshuffled letter counts cached. Both languages gave identical books and RNG state on comparison.

Reproduction commands (serial, so allow longer elapsed time). Use the repository root, no installation.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
S=scripts/work/W775
G=generated/work_W775
mkdir -p "$G" results/work/W775
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/clang"
export W764_OUT="$PWD/results/work/W775" PYTHONPATH="$PWD/$S"
for f in pools pack turns images replay mono distance
do
  clang++ -O3 -std=c++17 "$S/$f.cpp" -o "$G/$f"
done
clang++ -O3 -std=c++17 scripts/work/W764/scan764.cpp -o "$G/scan764"
python -B scripts/work/W764/tiny.py
for f in controls acyclic arm_a replay arm_b verify images
do
  python -B "$S/$f.py"
done
python -B "$S/images.py" 2 eye
python -B "$S/images.py" 2 null
python -B "$S/replay.py" --null
python -B "$S/three.py" 0
python -B "$S/three.py" 1
python -B "$S/images.py" 3 null
python -B "$S/distance.py"
python -B "$S/distance.py" --adapt
python -B "$S/weight_replay.py"
python -B "$S/audit.py"
```

[common.py](../../scripts/work/W775/common.py) uses W764's library and W709's reconstruction and checks every deleted rank against a fresh list. Input assertions pass on 1,027 c1 and 1,009 c3 payload events. After dropping exact duplicates of (g,y,t), there are 897 and 895 on both Eye decks. The deck null uses one shuffled index vector on the first 74 slots of both decks per packet. The glyph null uses one common permutation on c1 onward including the earlier fields. No packet needed the deleted-first-output fallback.

**A, order only.** At endpoint b with another member c, set d=(b−c) mod 82. Membership contributes one precisely when y≥d. Add every edge i→j such that y_i<d≤y_j at that b. This includes self-edges when clocks coincide. Taking the union over all ordered pairs of members gives exactly the strict ordinal comparisons within each entry. [acyclic.py](../../scripts/work/W775/acyclic.py) grows consecutive groups until the next addition would make a cycle, then starts another. Splitting a group only deletes edges. A verified construction decides a positive instance exactly. No inference of impossibility from failure of this construction is valid or needed. Bitset transitive closure during construction, DFS on explicit cuts and repeated source removal on independently recounted ordinals agree.

**A, actual common draw.** Any visit uses the number o of other group members in its arc. For fixed size m, the permitted draw interval is [o/m,(o+1)/m) for F, or [(2o−1)/(2m−2),(2o+1)/(2m−2)) clipped to [0,1) for R and m>1. A singleton allows all draws. Equal-clock visits anywhere in one pool must have equal ordinals.

1. [pools.cpp](../../scripts/work/W775/pools.cpp) enumerates every non-singleton pool independently of R/F. For two equal-clock visits whose endpoints are included, the two arc membership sums must agree. Eliminate peers in a same-endpoint difference, and endpoint pairs where a nested difference already contains a required member. During subset growth, if the excess on one side exceeds all still available members on the other, no extension can repair it. Emit precisely the sets with all differences zero. In particular a failed partial set may have valid supersets.
2. [pack.cpp](../../scripts/work/W775/pack.cpp) joins disjoint pools iff their intervals intersect strictly at every shared clock. Pairwise intersection suffices for intervals, since the largest lower endpoint must be below the smallest upper endpoint. Therefore a clique plus unused singleton entries is a legal book. Each chosen pool saves m−1 letters compared to all singletons. A 37-letter book needs saving 45, a 30-letter book 52, a 27-letter book 55. Branch on the largest remaining size. If remaining candidates use U sites in total and have size at most m, they can save at most floor(U(m−1)/m) because they must be disjoint. Also bound by their total weights. The initial cutoff is 44. A reported saving field of zero with cap=0 means **no improving clique**. The actual maximum below the cutoff is unmeasured. The test only needs an upper bound. No claim that intermediate letter counts are automatically attainable.
3. [replay.cpp](../../scripts/work/W775/replay.cpp) independently enumerates subsets in reverse site order using only the pair exclusions, rotates each sorted list to the first reached copy and directly compares ordinals. Integer common denominators and masks of disallowed bin pairs replace the threshold sweep. A separate clique traversal branches by descending size and bounds the remaining union. The replay starts from explicit deletion in replay.py. For each packet the c3 constraints were asserted identical to the c1 tail with clocks shifted down two. Since u is arbitrary, rejecting the tail rejects c1 too. D's two stops alias in A. Thus four completed packing decisions per packet cover 36 named cells. The diagnostic endpoint-only check instead ran both frames explicitly.

**B.** [turns.cpp](../../scripts/work/W775/turns.cpp) uses finite-domain constraint programming. It rotates the entire book so the first used table row has turn zero, then branches over 82 choices per remaining predecessor in descending row frequency. Each choice places every visit in that row. At each touched site intersect the domain 1..83−A with the sizes permitting every pair of points (y,ordinal) including anchors (0,0) and (81,m−1). Sorted count differences must lie between zero and the length difference. This includes W764's reversed-quarter forced singletons. Prune if singleton sites leave too few letters or if the sum of 1/max-size over sites exceeds A, rounding each term down to millionths. This is safe because summing 1/actual-size counts each pool once. At complete tables partition remaining sites by choosing the lowest uncovered entry, its allowed size and every subset of that size containing it, checking every required copy count. The same turn always applies to every occurrence of a predecessor.

The supplied-book path checks all constraints at fixed truth. [verify.py](../../scripts/work/W775/verify.py) also ran W764's original packed scan both directions for the 24 matched stop/frame/turn examples (slot, constant, glyph mod 2 or 3), matching the scalar quick test throughout. Slot forced counts 58/52, 55/54 and 57/50 reproduce W764. These fixed examples cannot exclude unrestricted f.

**Follow-up 1 implementation.** [images.cpp](../../scripts/work/W775/images.cpp) enumerates turn sets modulo adding a constant. For two turns only the shorter separation 1..41 matters. For three, there are C(82,3)/82=1,080 sets, since a nontrivial translation preserving three sites would have order three, impossible on 82. Smaller images are included by leaving choices unused. One traversal picks the lexicographically least translated pair after placing a member at zero, then accumulates backward counts one visit at a time. The other lists positive cyclic gaps summing to 82 with the largest last (strictly larger than the preceding gap to settle ties), then intersects precompiled constraints for each row and each pair of rows conditional on their turn difference.

The second traversal checks forward prefixes of length 82−y with count m−o including b. The codes prioritize rows differently and traverse values in opposite orders. For triples only, rescore the remaining row order after five assignments. These heuristics affect order only. All possible branches must close by the rounded-down pool bound to exclude a set. No restriction is placed on letter frequencies or copy layouts.

## Results

### Arm A — order survives, the tape fails

All 204 distinct order tests passed (17 packets × 2 decks × 2 frames × 3 sizes). In every Eye frame the initial construction needed only 15 groups on D9 or 16 on D, before splitting to the exact requested size. Across packets it needed 14–23. At A=37 the Eye certificates had 312/309 directed clock pairs on D9 c1/c3, 246/243 on D. Every null packet therefore also passes the order-only test. None of the 204 particular constructions had valid common draws for either sampler. Those particular failures leave open other possible layouts until the full packing test. [Order checks](../../results/work/W775/order.json), 1.59 CPU seconds.

| Deck at c3 | Locally possible non-singleton pools | Largest pool | R compatible pairs | F compatible pairs | Saving ≥45 |
|---|---:|---:|---:|---:|---|
| D9 | 38,531 | 9 | 8,371,155 | 8,323,131 | impossible |
| D | 62,638 | 9 | 16,145,455 | 15,971,522 | impossible |

All 36 named Eye cells are excluded by packing. The [independent replay](../../results/work/W775/replay.json) checked 4,869,507 D9 and 12,806,939 D candidate subsets of size ≥2, matching both valid-pool counts and all four edge counts. The same [packing test](../../results/work/W775/arm_a.json) rejected the 64 distinct null graphs (576 named cells), with 28,832–87,485 possible pools. Main graph and packing CPU 5.72 seconds for the eyes, 98.45 for nulls, 169.66 elapsed including enumeration and transfer. Eye replay 7.00 CPU seconds. The [independent null replay](../../results/work/W775/replay_null.json) also agreed on all 64 graphs after checking 351,719,662 candidate subsets in 103.24 CPU seconds. Initial exploratory SAT ordering and a slower coloring-based packing attempt were superseded by these complete checks. No stopped traversal contributes an exclusion.

### Arm B — arbitrary table unresolved

[Full-domain CP](../../results/work/W775/arm_b.json) reached its first 0.4 CPU-second slice on every one of 36 Eye and 576 null cells. The 25 CPU-minute figure is an upper limit. It would take 255 CPU hours to spend it on each of the 612 cells. The Eye search tried 165,683,200 row choices in 14.40 CPU seconds and reached at most 19/20/23 assigned predecessors for A=27/30/37. Nulls tried 2,911,019,008 choices in 230.43 seconds, at most 27 assigned. Neither set reached a complete turn table. All are UNKNOWN. There is no resolved null denominator for unrestricted B. I used the remaining budget to resolve whole subclasses of B and derive lower bounds for the unrestricted problem.

**Follow-up 1, two values.** [Eyes](../../results/work/W775/images2_eye.json) and [nulls](../../results/work/W775/images2_null.json) reject all 41 separations on all 12 settings per packet. The two independent encodings exhausted 3,755,036 and 4,286,504 branch choices on the eyes in 1.95 combined CPU seconds. Each needed at most 18 assigned rows to force the contradiction. The 16 null packets took 29.46 combined CPU seconds. On 48 additional positive controls (24 binary and 24 ternary, 2 languages × 12 settings per size, f(g)=g mod K), both formulations preserved every true path through every visited predecessor. [Checks](../../results/work/W775/images_controls.json).

**Follow-up 1, three values.** [Backward counts](../../results/work/W775/images3_eye_0.json) and [forward prefixes](../../results/work/W775/images3_eye_1.json) each rejected all 12 × 1,080 turn sets. This covers every mapping into each set, including unused values. The traversals checked 13,075,256,952 and 12,887,578,449 branch choices in 1,929.82 and 1,876.71 CPU seconds. At most 22 predecessor rows were needed on a branch. No Eye traversal hit its 480 CPU-second slice per setting. Together they cost at most 727.48 CPU seconds in any one setting, shared over the three A values. Different search orders can give different branch counts. [audit.py](../../scripts/work/W775/audit.py) independently reduces all turn triples to translation classes and checks both menus and tree totals.

The [three-value null scans](../../results/work/W775/images3_null.json) ran one CPU second per traversal per null setting (385.58 CPU seconds total). Both traversals verified 1,931 common set/setting cases, 2–30 out of 1,080 per setting. All 192 null settings capped. Complete exclusion on the eyes is logical and carries no statistical comparison against these partial nulls.

**Follow-up 2 result.** The extra flexibility greatly increased the number of compatible pairs. The D9 c3 graph had 36,140,287 edges under the no-reversal relaxation. [First traversal](../../results/work/W775/mono_eye.json) capped at 180.08 CPU seconds after 481,558,530 candidate branches without a decision. I stopped its alternate traversal and left D and the optional nulls unrun to prioritize the two ternary B proofs. Neither deck is excluded for arbitrary monotone thresholds. [Controls](../../results/work/W775/verify.json) checked 318 decisions on 80 tiny instances by enumerating partitions and testing pairs for reversals. In 24 supplied-book bilingual plants every strict edge across every pool pointed forward in the true draw order (4,240–6,600 edges). Reproduce the capped attempt with `python -B "$S/mono.py" eye`. The driver now stops after the first cap.

### Controls and fork lengths

* [W764 tiny](../../results/work/W775/controls_tiny.json) repeated 41,925 brute subset decisions on 1,200 cases, no mismatch and no false singleton among 653 quarter flags. [W775 joint controls](../../results/work/W775/controls.json) used 120 additional cases on n=4..6. The complete candidate lists agreed over 3,760 nonempty non-singleton subsets. Maximum saving agreed with enumeration of 10,800 partitions and direct attainable ordinals on a common 1/120 grid (all these R/F boundaries are grid points). There were 3,871 acyclic partitions with no tape. Exhaustive turn-and-book enumeration on up to three active predecessors agreed with CP on 56 SAT/64 UNSAT unrestricted tiny cases and 53 SAT/67 UNSAT binary cases.
* The 80 plants in each arm used 40 per language, settings cycled in stop/frame/sampler order. Three books per five used weighted counts, two used W764's extra-singleton rule. The raw body opening shares were 24/20, reduced by two at c3. All 160 direct physical re-encodings agreed. All 80 A true orders and bin intersections passed. All 80 B supplied books and tables passed the CP path. The fractional bound ranged 16.21–22.46 on A, 16.41–21.98 on B. These are checks at truth, with no unsupported recovery claim. Tiny plus plant controls 101.99 elapsed seconds.

[32,000 fork trials](../../results/work/W775/forks.json), 9.37 elapsed seconds with cached book counts. Each entry below gives the number returning within four glyphs out of 2,000, then the median X₄. A value above 40 means the median was censored. Code 41 is the censor flag. The first changed letter always changes the glyph. Once inputs agree, both panels need just one common glyph to agree thereafter, but the next shared letter may map to different ranks under different turns.

| Arm and language | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| A EN27 | 85 (4.25%), >40 | 105 (5.25%), >40 | 80 (4.00%), >40 | 53 (2.65%), >40 |
| A FI30 | 81 (4.05%), >40 | 86 (4.30%), >40 | 85 (4.25%), >40 | 62 (3.10%), >40 |
| B EN27 | 186 (9.30%), 28 | 181 (9.05%), 28 | 144 (7.20%), 28 | 73 (3.65%), 31 |
| B FI30 | 191 (9.55%), 30 | 182 (9.10%), 29 | 117 (5.85%), 31 | 77 (3.85%), 32 |

The four Eye forks use different return lengths Q=4,13,3,3. There is no assumption here that any arose from a single letter edit. No probability of the Eye data or family exclusion is inferred from this simulation.

### Follow-ups 3 and 4 — exceptions to affine turns

All 163 nominal centers per setting were checked after factoring out global rotation. In each [uniform run](../../results/work/W775/distance.json) and [reweighted run](../../results/work/W775/adapt.json), the decision concerns a necessary Hamming distance. It never uses an inferred letter or chooses a best decoding. Each of the 33,252 packet/setting/center triples yields bounds for all three A. For each fixed m, [distance.cpp](../../scripts/work/W775/distance.cpp) maximizes retained weight along a chain with both o and y−o nondecreasing. An independent shortest-path calculation goes the other way with prefix lengths 82−y, reflected draws and skipped-visit costs. Their integer costs agree at every site and size. A row’s weights may change between certificates but always sum to at most one. Taking the maximum of several valid bounds is valid without a statistical correction.

| Lower bound, minimum over Eye settings | 27 | 30 | 37 |
|---|---:|---:|---:|
| Uniform, W764 slot turn up to rotation | 18 | 17 | 13 |
| Uniform, any affine center | 17 | 15 | 12 |
| Reweighted, W764 slot turn up to rotation | 32 | 30 | 25 |
| Reweighted, any affine center | 30 | 28 | 23 |

Thus, even with 37 letters, no table made by changing up to 24 slot turns or up to 22 entries of any affine rule can work. At D after 82 calls, c1 R, multiplier 21 on the slot gives the weakest affine bounds for all three A. This identifies the weakest bound. It gives no working table.

[Uniform](../../results/work/W775/distance_controls.json) and [adaptive](../../results/work/W775/adapt_controls.json) checks compared 79,720 and 1,250,920 site/size decisions with exhaustive subsets. On 24 supplied bilingual packets per run with 0, 4, 10, 20, 40 or 60 changed rows, no bound exceeded true distance. The first adaptive harness expected the old one-round count and stopped during tiny checks. I fixed its expected count to include all rounds before running the full packet menu.

Uniform computation took 18.34 CPU seconds and adaptive computation 211.64 across the 17 packets. At 37 letters the adaptive slot bounds span 25–28 on the eyes, 25–30 on relabels, 26–29 on random decks. The weakest adaptive affine bounds span 23–25, 23–26 and 23–26 respectively. The size of the bound is ordinary relative to these controls.

A [third route](../../results/work/W775/weight_replay.json) checked the original slot and a weakest affine center for each A in each setting (38 setting/center pairs after deduplication, 114 bounds, 3.97 seconds). [weight_replay.py](../../scripts/work/W775/weight_replay.py) checks the selected integer weights against the original visits and the unit cap for each predecessor. It walks each of the 81 other physical positions, taking a zero or one count increment, rewarding matching visits and requiring the final count m−1. All rounded bounds agree. Weights and choices are kept in memory only.

## Limits

Only the stated stable-deletion rule, framing, resets, forward pool order and one draw per event were tested. A proves exclusion for arbitrary common draws with the specified slot turn and R or F. B uses only the three matched stops. A table with four or more distinct values far enough from every affine center remains unresolved. Separate turns by panel, a changing book, a new draw after a rejected copy and a jointly free tape and turn map are outside both tests. The 21 compact receipts total 381,729 bytes, largest 106,952. No readable output was selected or generated on the eyes. No recovery gate, key recovery or message-9 holdout claim.

## Next

1. Strengthen B by making deletion decisions for a predecessor indivisible across all endpoints. Use a shared binary variable per row and the single-entry paths as constraints. Estimate 60–90 minutes for a bound on the same 163 centers.
2. In the monotone extension, propagate paths through three pools to rule out longer cycles before the clique search. Estimate 60–90 minutes for D9 c3 and its replay.

WORK_SUMMARY id=W775 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=81
