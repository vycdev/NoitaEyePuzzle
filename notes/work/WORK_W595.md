# W595 — Decide homophone refills with two tickets per sign (Codex worker, GPT-6, 2026-12-13T02:49:02Z–2026-12-13T03:39:56Z UTC)

## Result

**Independent cuts fit. Zero cuts fail.** With two tickets per sign the exact minima are 17 and 41 pools respectively, against a target of 27.
The panel counts alone settle both decisions. One free-cut partition works for every ordering, while even the best ordering needs 29 pools at zero.
Sharing the cut length still allows every one of the 710 possible size profiles. Sharing the remaining signs requires 38 pools.
If every other pool uses one ticket per sign, the minimum is three double pools containing 15 signs. There are 48 such anonymous partitions.
This is compatibility and a scoped reset exclusion. It gives no letter names, decoder or readable text.

## Test as fixed before running

Use W257's E frame from physical JSON rows, separately checked against CSV digits. Keep raw index 1 onward, including all heads in natural panel order. No concatenation. Search only for anonymous compatibility of all 83 labels with 27 disjoint pools of sizes 1–5. The two arms allow independent consumed lengths 0 through 2k−1 for each body and pool, or require zero everywhere. Every shuffle is free. Group projected positions by floor((position + consumed)/(2k)), zero-based. Reject any group with more than two of a sign. This forces exact double inventories on complete blocks and suffices to pad partial blocks, including a sole fragment once. Deletion of whole signs maps a legal stream to legal smaller inventories with a possibly different cut (zero stays zero). Enumerate from pair compatibility with hereditary pruning, then exact partition by branching on an uncovered label. Independently validate positives by building complete padded blocks and matching their slices on CSV. For negatives require another complete partition decision from independent legality checks. Caps give UNKNOWN.

Compare both predicates and every individual cut on all 9,841 words of length 0–8 over three signs with literal shuffled blocks. Check 24 seeded full-size planted covers (12 zero, 12 free), verifying supplied classes and finding a cover without supplying the partition. Include failed words and verify comparison to W257's normalized prefix spread two, using exhaustive offsets on tiny cases and proof where applicable. These are deterministic feasibility tests. Exclude only checked impossible arms, report any feasibility as UNCLEAR, no statistical or readability criterion, plaintext labels or fitted recovery.

Prior search in notes/IDEAS.md and data/research-map.json found I2133-3 and one-ticket shuffled pools. [GATHER_2133 F2133-15](../gather/GATHER_2133.md) and [W257](WORK_W257.md) concern one ticket or bounded prefix leads, W257 minimizing exceptional population under a three-exception budget. Neither enforces the double block partition for all classes. Use W237's CSV reader and adapt W257's triangle reader to avoid optional solver dependencies.

### Follow-up A — Test the W257 optimum under real refills

Keep the same E, nine independent starts and five-sign cap. Require 24 one-ticket pools and three genuine double pools, minimizing their population. One-ticket words concatenate in pairs into doubles. Doubles imply spread two, so W257's lower bounds apply. Recheck its strict weight floor, search its full 14-label frontier (one pool of four and two of five) using W257's published eligibility and strict membership rule, and count surviving rosters and exceptional splits. Replay a positive by padding both kinds. Check counts independently and reconcile against W257 before reporting exact totals. If 14 fails do not infer 15 without a witness. This tests the sharpest sparse version of I2133-3.

### Follow-up B — Measure the cost of initial cuts

Same two menus. Seek exact minimum pool counts without the 27 requirement, then at 27 minimize (separately) the number of pools requiring nonzero cuts anywhere and the total number of pool/body cells requiring nonzero cuts. Also classify subsets of the nine bodies that can be required to start at zero everywhere. Larger sets inherit failure, smaller sets inherit witnesses. Use verified integer inequalities over all legal columns or complete independent search for negative bounds and padded covers for positive bounds. Numerical optimization is only a way to propose certificates. Any remaining gap stays open. No statistical claim.

### Follow-up C — Find the physical replacement for the spread optimum

No 14-label split survived A. Retain the same 27 pools with independent starts. Price one-ticket-compatible groups at zero, all other double-compatible groups at one per group or at their size. Minimize each cost, then minimize exceptional population conditional on the optimal group count if the two optima do not coincide. Integer dual inequalities over the entire double catalog and/or checked finite branches must certify each negative, and explicit one- and two-ticket padded witnesses must certify each positive. This includes the remaining 15-label three-group question. If a numerical bound leaves a gap, report it.

### Follow-up D — Remove order information completely

Hold fixed only the 83 per-panel counts and the 27-by-five framing. Ask for one common partition that works for **every** rearrangement within each panel, with cuts and shuffles allowed to depend on the ordering. Include all permutations, even ones that change the head or introduce repeats. Compare with the opposite relaxation that asks for **some** ordering, separately for both cut arms. Use exact local count criteria with proofs and literal small-word cross-checks, then checked partitions or integer bounds. Seek the minimum numbers of pools as well. If a universal 27-cover exists, report that the compatibility decision is predetermined by the counts under that arm. No distribution or p-value is needed for a universal result.

### Follow-up E — Classify optimal physical exceptions

A three-group, 15-sign physical witness was found. Count every disjoint exceptional triple and its distinct 15-sign union which admits a 24-group strict complement. Use the checked dual slack for the three-group objective to filter the double catalog, then search strict complements by union, caching verified covers. Check every positive with both inventory sizes and recheck negative decisions by an alternate search or inequality. Report forced exceptional signs and groups only after complete resolution. This is a count of exceptional choices, not of all strict completions.

### Follow-up F — Shared panel starts

The main arms separate, so test two intermediate reset assumptions. In the first each pool chooses a single consumed length shared across panels, but its missing tickets can differ. In the second the same tickets remain in the first block across all panels, in any order. Subsequent shuffles stay independent. For common length intersect the nine phase sets. For common remaining tickets of total h, also require the sum of panelwise maxima for each sign in the first h projected emissions (or whole shorter word) to be at most h. Each maximum must be at most two and any extra slots can be filled from the remaining capacity. These properties are tested directly on all free rows. Common length need not survive projection to smaller pools, so do not prune it by common-length pairs. Seek 27 and minimum pools under both rules with checked covers and integer bounds. Recheck common remaining tickets independently by inserting identical prefix padding, and check tiny menus by literal intersection over missing multisets. These are shared reset models, with no cross-panel continuity assumption.

### Follow-up G — Dependence on pool sizes

The universal free-cut witness uses nine singleton pools. For 27 groups summing to 83 enumerate all 710 possible multiplicity vectors for sizes 1–5. Test each both with independent cuts and with common cut lengths (free missing signs). In particular include the most even split of 25 triples and two fours. Check positives by inventory replay and negatives by a verified bound or two independent complete searches. A cap stays UNKNOWN. For the count-only universal free-cut test require the nine forced singletons and verify a cover for each of the 64 arithmetically remaining profiles if possible. No counting of labelled plaintexts.

### Follow-up H — Can the two cut minima coexist?

The four-active-pool and 15-active-cell optima came from different witnesses. Keep the same frame and independent cuts. For each upper bound q from 4 through 11 on active pools, minimize the number of active pool/panel cells. This suffices because the existing 15-cell witness uses 11 pools. An active cell has no legal zero cut, and a pool is active iff it has an active cell. Use price certificates with a nonnegative surcharge per active pool, exact residual decisions, and replayed covers. Bounds from the linear relaxation require integer verification on all columns. Where the certificate leaves an integer gap, use two searches or preserve the gap. This concerns physical reset cost only.

### Follow-up I — Strict completions of the two optimal rosters

E left two exceptional rosters. Count distinct anonymous 27-pool partitions on that exact optimum (three doubles, 15 exceptional signs). Compute strict completion multiplicity per roster, forced pools and pair co-membership across all completions and all 12 exceptional splits. Count each unordered partition once, independent of phase, block order and naming. Use a memoized residual exact-cover count with the fixed integer slack and a second enumeration or independently verified recurrence. If complete counts are impractical, retain lower bounds and avoid claims of necessity without exhaustion. No recovery of named letters.

### Follow-up J — How many different initial inventories are necessary?

The shared-inventory test rejects one common initial stock and the independent test accepts nine. Partition the nine panels into the fewest nonempty groups such that all panels in a group can start with the same remaining multiset in every pool. A single partition of panels applies to all pools, which themselves remain common across all panels. Shuffles stay independent. First classify the exact minimum for each of I's sparse-optimal covers with one ticket in strict classes and two in exceptional classes, using all 511 nonempty subsets and an unordered partition recursion. Then seek the unrestricted all-double minimum at 27 pools with sizes 1–5. A witness at two suffices for the minimum given F. If necessary use global bounds or exhaustive partition checks before any larger lower bound. Replay positives with identical prefix padding inside each group and use a separate direct state-intersection route for negatives. This is a question about physical starting stock, not order or common keys.

### Follow-up K — Exhaust the two-stock alternatives

J found an unrestricted witness at two. Classify all 255 unlabelled nontrivial bipartitions of the panels under that same rule, without changing the pool or reset assumptions. Use pair-incompatible cliques where possible, exact weight bounds or two checked searches otherwise. Verify every positive through explicit common padding within each group. Check the classifications independently by comparing missing-multiset domains, without using the rank implementation. Report any cap as UNKNOWN.

### Follow-up L — Adversarial controls for the extra reset assumptions

The short paired test in F contained no incompatible common lengths. Extend it to every ordered pair of three-sign words through length eight, including empty words. Generate literal starting-stock domains by growing words through actual blocks, then compare them with first-slot maxima and separate cut calculations. Group identical domains for exact pair counts. Check for counterexamples where every projected pair passes but the full pool fails, and where common length fails to survive projection. For partition-level controls compare a direct unordered-partition oracle with legal-column generation and cover search on a deterministic six-sign suite containing positives, negatives and boundary-sensitive inputs. These controls have no inferential or gate interpretation.

### Follow-up M — Are pair projections enough?

The extended tiny controls found a three-sign pair trap for free cuts and none for zero. Prove or disprove sufficiency of all pair projections at zero, including trailing partial blocks. On E tabulate minimal illegal groups through size five for both arms (all one-deletion subsets legal). Count each group once, regardless of how many panels obstruct it. Compare the entire catalog with W257's independent spread-two predicate, to distinguish failures already visible to the lead rule. Use exact difference constraints, a separate check on the full count or a compressed combinatorial replay, and explicit witnesses for any new obstruction size. This tests the pruning assumption, with no inference about plaintext.

### Follow-up N — Does order matter for the sharper conclusions?

Unlike unrestricted 27-pool compatibility, the sparse optimum and nonsingleton compatibility might depend on order. Seek explicit counterorders with all panel histograms, first 24 positions, pairwise opening lengths and absence of adjacent repeats fixed. For the nonsingleton question, try concentrating five occurrences of one sign in a single suffix, separated by signs already incompatible with it on other panels. Check isolation from all 82 partners. Separately, group repeated signs as closely as possible in each suffix without adjacent equality. Try deterministic priorities and at most 64 seeded variants, stopping at a checked clique of 40 pairwise one-ticket-incompatible signs. Three double pools at 27 can give at most 39 one-ticket pools by splitting, so such a clique proves order dependence of the three-exception conclusion. Retain the unrestricted free-cut universal witness and check it on each counterorder. This is a constructive comparison, not a randomization p-value. Non-discovery in this menu is UNKNOWN.

### Follow-up N2 — Preserve the prefix occurrence

No sign occurs five times in the mutable suffix of a single panel. Keep all N invariants. For each sign with at least five total in a panel and four in its suffix, keep all prefix uses. For each potential partner choose where its remaining copies fall among the five gaps around those four uses. Require a pair conflict on this panel or a pre-existing conflict elsewhere. Combine gap allocations, fill each gap without adjacent repeats, then recheck all 82 pairs and N invariants. If a partner survives every allocation report that obstruction for this one-panel isolation attempt. A full valid counterorder suffices.

## What was run

For the primary result run `python3 -B scripts/work/W595/core.py` from the repository root. This [stand-alone checker](../../scripts/work/W595/core.py) took 1.34 s on system Python. It reads CSV digits and five receipts, replays all three primary covers with full blocks, and checks lower bounds over pair cliques. It needs no external libraries.

All code is in [scripts/work/W595](../../scripts/work/W595/), receipts in [results/work/W595](../../results/work/W595/). The full check below rebuilds the catalogs and audits the results without trusting optimizer status or overwriting the receipts.

```sh
PYTHON="$HOME/eyeloop/venv/bin/python" sh scripts/work/W595/recheck.sh
```

The [clean replay receipt](../../results/work/W595/receipt.json) records 296.90 s for the main checks and 99.53 s for the extended controls, excluding compilation and the separate full-catalog partition pass. All five catalog hashes matched. I removed the generated scratch files after the audit. The 48 JSON receipts total 784,737 bytes, largest 246,438. The size check used the actual untracked W595 files because nothing was staged.

The shell's system Python 3.9.6 had no SciPy. I used that interpreter for the initial standard-library runs and the existing eyeloop Python 3.12.15 with NumPy 2.5.4 and SciPy 1.18.1 for numerical work and replay. No installs. Native code uses C++17 at -O3. All scratch files and binaries go under generated/work_W595. Runs used at most two heavy processes. Durations below are elapsed seconds for the indicated steps, which can overlap.

| Work | Code and scale | Selected runtime |
|---|---|---:|
| Framing, tiny and planted controls | common.py, words.py, solve.py plants, menu.cpp, seeds 595000–595023 | 2.33 + 9.43 |
| Primary | solve.py eye, 20 s partition guard per arm, full separate enumeration | 0.37 zero, 54.31 free |
| Full-menu exact cover | catalog_cover.py, pack.cpp, unit weights, seed 595, 20 s partition guard | 0.22 zero, 12.05 free |
| Independent catalogs | ranks.py, ranks.cpp, one and two tickets | 0.54 + 4.50 |
| W257 comparison | frontier.py, joins.py, W237 OffsetOracle and independent difference constraints | 7.19 + 8.94 |
| Exact bounds and covers | bounds.py, free.py, mixed.py, reduce.py, target.py, counts.py, rosters.py, independent.py | 6.92 zero, 10.98 counts, 17.98 rosters, 3.99 replay |
| Partial resets | subsets.py, pack.py, pack.cpp, verify.py subset | 237.45 preliminary, 153.81 completion, 20.44 audit |
| Shared starts | shared.py, shared.cpp, replay_shared.cpp, verify_shared.py | 23.60 + 55.63 catalog passes |
| Size profiles | profiles.py, shape.py, shape.cpp, universal.py, seed 595123, completion seed 595423 | 141.01 + 5.23 + 1.04 |
| Joint costs | pareto.py, trade.py, pareto.cpp, verify_trade.py, seed 595 | 31.96 pricing, 5.12 search |
| Sparse enumeration | count_strict.py in both orders, strict_list.py, stocks.py | 101 nodes in explicit listing, 4.11 stock check |
| Panel splits | groups.py, group.cpp, bipart.py, verify_groups.py | 51.49 classification, 59.28 audit |
| Extended controls and subset census | adversarial.py, obstructions.py, obstructions.cpp | 13.64 + 97.43 |
| Counterorders | counterorders.py, isolate.py | 0.34 + 0.11 |

Each packed pool code lists signs in ascending order, with each sign increased by one and encoded in seven bits. The two main catalogs are stored as sequences of little-endian 64-bit codes during replay. Temporary rank files use bits 54–62 for the panels where zero is impossible. Panel masks use bit 0 for E1 through bit 8 for E5.

The only Eye inputs were data/derived/messages.json and data/derived/trigrams.csv. The sources give sizes 98,102,117,101,136,123,118,119,113. Body SHA-256 with 0xff separators is `4f0e965ac6fabf0b288d51eeb25a238a63266eace2d4c2b007c5acac9c69701c`. Prior receipts used for the sparse comparison were W237 weights_eye.json and relaxed_tight.json, W257 catalog_eye.json and short_rule.json. The 48-cover count is also checked without relying on the W257 membership rule.

## Results

### Exact decisions

Each legal projected fragment fits an inventory iff every count is at most two. A full fragment of length 2k then uses exactly two of every sign. I padded the first fragment on the left by the chosen number of missing tickets, added any unused tickets on the right, and checked that slicing the resulting complete blocks reproduces the projection. A short unsplit word uses one inventory. The independent rank check instead requires a boundary between each occurrence and the second following occurrence of the same sign. Both enumerators returned the same sorted pools for both arms.

| Start assumption | Legal pools of sizes 1–5 | Minimum pools | 27 pools |
|---|---:|---:|---|
| Free per panel and pool | 13,688,057 | 17 | Yes |
| One cut length per pool | 6,474,908 | 18 | Yes |
| One remaining inventory per pool | 104,929 | 38 | No |
| Fresh full inventory every time | 103,902 | 41 | No |

The free 27-pool search generated candidate rows on demand from the pair graph and tested 1,038 rows in 15 nodes. [Its padded witness](../../results/work/W595/arm1.json) covers all 243 projections. A [second exact-cover search](../../results/work/W595/catalog_cover.json) read both complete catalogs, retained every row and found another padded free witness in 2,394 nodes. It exhausted the zero-cut arm in 14 nodes. [The 17-pool witness](../../results/work/W595/free17.json) attains the size bound ⌈83/5⌉. For zero cuts, 13 forced singleton choices already leave 70 signs for 14 slots, then the next singleton cannot fit. Independently, the CSV search found [22 signs with no legal partner](../../results/work/W595/arm0.json). They force at least 22 + ⌈61/5⌉ = 35 pools. The sharper [weight certificate and cover](../../results/work/W595/bound_zero.json) give 41. The weights sum to 40,650,000 and no legal pool carries more than 1,000,000.

Common length still permits different missing signs. Its weights sum to 17,100,000 at capacity 1,000,000. For identical remaining stock, the 38 labels in [shared_audit.json](../../results/work/W595/shared_audit.json) are mutually incompatible. All 703 pairs fail every possible common initial multiset. Removing signs from an identical stock leaves identical projected stock, with an empty remainder interpreted as a fresh block. That justifies this pair bound. [Shared-length](../../results/work/W595/shared0.json) and [shared-stock](../../results/work/W595/shared1.json) witnesses attain both minima. Two separate enumerations agreed row by row, one using first-fragment counts and one intersecting ternary vectors of consumed tickets.

### Why the 27-pool answer is independent of order

Let m and M be the least and greatest count of a pool member in one panel. For **some** ordering to work, zero cuts require M ≤ 2⌊m/2⌋ + 2. Free cuts require M ≤ 2⌊m/2⌋ + 4. At most ⌊m/2⌋ full blocks can be present, with one or two partial blocks. Conversely emit that many full blocks and distribute the remaining counts across the permitted end fragments, never more than two of a sign per fragment. Across disjoint pools any chosen projections can be interleaved.

For **every** ordering, a singleton always works. A larger zero-cut pool requires M ≤ 2, since three identical signs could come first. A larger free-cut pool requires M ≤ 4, since five identical consecutive signs cannot fit. For k ≥ 3, at most one sign may occur more than twice in a panel. Otherwise the substring AAABBB requires two boundaries at distance at most four, impossible with block length ≥ 6. For sufficiency, put a boundary just after the second occurrence of the only overrepresented sign, or use zero if none. No block can now be overfull. For k = 2 and M ≤ 4, append tickets to make four of each. Among the eight cyclic windows of length four, the A-count averages two and moves in unit steps, so one is balanced. Its complement is balanced too. Cutting at that phase and truncating back to the original word works.

| Ordering quantifier | Free minimum | Zero minimum |
|---|---:|---:|
| Some ordering | 17 | 29 |
| Observed ordering | 17 | 41 |
| One partition for every ordering | 24 | 62 |

[Counts and witnesses](../../results/work/W595/counts.json) and [second checks](../../results/work/W595/audit.json) include 438 tiny count cases. The existential zero menu has 118,349 rows, total weight 28,066,662 and capacity 1,000,000. At zero, 56 signs have a panel count above two. With free cuts, nine signs exceed four (2, 5, 11, 13, 21, 37, 60, 62, 66). Making these forced singletons and packing the rest attains 62 and 24 respectively.

Consequently any **three or fewer disjoint legal free-cut pools** can be included simultaneously in a 27-pool solution. Remove their signs from the universal 24-pool cover, discard empty pools, add the requested pools and split other pools until there are 27. Projection preserves legality, and at least 68 other signs remain. In particular every free-cut candidate pool can occur in a complete cover.

The [size-profile witnesses](../../results/work/W595/complete_shapes.json) give a stronger result on the actual order. Explicit padding and projected-rank checks cover [172,530 projections](../../results/work/W595/profile_audit.json). All 710 nonnegative vectors with Σ nᵢ = 27 and Σ i nᵢ = 83 for i = 1…5 work even at shared cut lengths. The first is 25 triples and two fours. All 64 profiles with at least nine singletons also have a universal free-cut witness. The other 646 cannot be universal because of the nine forced singletons.

### What spread and pair tests miss

In a real double inventory, initialize a sign's counter to its number of missing tickets. After each emission the counters consist of a common even baseline plus 0–2 tickets per sign. Subtracting their initial minimum preserves the spread. Thus every double word satisfies W257 spread two. The converse fails for **AAAABCA** with starts (0,2,2). Four initial As force the boundary between the second and third A. The next block would contain AABCA, already three As. **AAABC** fits free cuts but fails at zero. These are projected words, so adjacent symbols in them need not be adjacent in a panel. Spread one is exactly a one-ticket stream, since no counter already one ahead can advance before the others catch up. Consecutive one-ticket blocks can be paired to form double blocks.

At zero, all pair projections suffice, even for the last partial block. Consider the first 2k symbols or the entire word if shorter. If they include three As, some B occurs at most once. Three As then fall in the first four positions of their pair projection. Otherwise a full block is balanced and removes exactly one full block from every pair projection, so induction applies. Free cuts break the argument because pair boundaries need not agree. For example **AAABBBC** passes the three free pair tests but has no common refill boundary. Common cut length across panels also need not survive projection. For AAABC and CAABBCCB, cut 5 works on ABC, whereas the AB cut sets are {2,3} and {0,1}.

| Pool size | Zero | Free | Spread ≤ 2 | Minimal free failures | Of these, pass spread |
|---:|---:|---:|---:|---:|---:|
| 1 | 83 | 83 | 83 | 0 | 0 |
| 2 | 501 | 2,840 | 3,047 | 563 | 207 |
| 3 | 3,296 | 61,641 | 71,078 | 4,308 | 3,614 |
| 4 | 18,261 | 996,353 | 1,209,251 | 215 | 215 |
| 5 | 81,761 | 12,627,140 | 16,091,215 | 506 | 506 |

[Subset census](../../results/work/W595/obstructions.json) over 30,967,383 groups. Minimal means all one-sign deletions pass on all panels. For instance {1,6,7,40,59} fails on E3 despite legal four-sign subsets and spread two. The E3 projection is 40 7 59 40 59 1 40 6 1 7 59 6 1 1. The spread test enforces start(y) ≥ start(x) + max-prefix-count-difference(x,y) − 2 in each panel. One pass raised starts from zero to the least feasible values or detected overflow. The second used directed cycles with positive total lower bound. After all proper subsets pass, any violating simple cycle must touch every sign. The empty prefix enforces range two. Both methods agree on 17,374,674 spread-compatible groups.

### The sparse version of I2133-3

Keep 27 pools but permit a double inventory only where a single inventory cannot fit. A strict pool is one-ticket compatible in every panel. The strict catalog has 35,291 pools. Rechecking W237's integer weights on all of them gives total 37,833,330 against capacity 1,000,001, hence at least 38 strict pools. Replacing g exceptional groups containing p signs by singletons gives 27 − g + p strict pools. Therefore p ≥ 11 + g. Since p ≤ 5g we need at least three exceptions. At three, only 14 or 15 signs are possible.

[W257](WORK_W257.md) achieved 14 using spread alone. Two join orders reproduced 17,140 rosters and 327,839 exceptional splits. **Zero** of those splits fit actual double refills. On the 22 potentially exceptional signs after removing 19 and 80, 1,098 four- and 1,293 five-sign spread exceptions shrink to 132 and 69 physical ones. See [frontier](../../results/work/W595/frontier.json) and [reverse join](../../results/work/W595/joins.json).

At 15, every optimal roster consists of **26, 32, 40, 43, 45, 47, 49, 54, 59, 64, 68, 75, 77, 79** and one of **34 or 57**.

| Fifteenth sign | Disjoint 5+5+5 splits | Strict complements per roster | Anonymous partitions |
|---|---:|---:|---:|
| 34 | 4 | 4 | 16 |
| 57 | 8 | 4 | 32 |

The [full double-catalog bound](../../results/work/W595/price_groups.json) gives a separate check. For each column r let c be 0 if strict, 1 otherwise. Its integer weight is at most 383,810 + 1,000,000c. At three exceptions the sum of column slacks is exactly 62,999. No larger individual slack is possible. Only 6,681 strict rows and 216 exceptional rows survive. No 4+5+5 triple fits the bound. There are 818 candidate triples on 682 fifteen-sign unions. The first strict-complement search rejected 680 unions. [An independent bitset traversal](../../results/work/W595/independent.json) rechecked all negatives in 927 nodes and certified all 12 surviving splits.

The strict counts used a memoized residual partition sum with one fixed pivot per state and a second pivot order. A third, explicit traversal [listed all 48 covers](../../results/work/W595/strict_list.json) and replayed the one- and two-ticket inventories. For example, the first listing uses exceptional groups {26,40,43,59,77}, {32,34,49,64,68} and {45,54,68,75,79}. Across all 48, [19 pools and 95 same-pool pairs are forced](../../results/work/W595/strict_count.json). No whole exceptional pool is forced. All these restrictions depend on minimizing the exceptional population.

### How much reset freedom is needed?

An active cell is a pool and panel where the zero cut is impossible. A pool is active if it has such a cell. On all-double 27-covers the exact tradeoff is as follows.

| Maximum active pools | Minimum active cells out of 243 |
|---:|---:|
| 0–3 | Impossible |
| 4 | 17 |
| 5 | 16 |
| 6–27 | 15 |

For a column r let c(r) be its active cell count and a(r) indicate any activity. [The integer checks](../../results/work/W595/trade_audit.json) verify Σ weights in r ≤ H + S c(r) + T a(r) over all 13,688,057 rows, with T nonnegative. A limit of q active pools forces at least ⌈(total weight − 27H − qT)/S⌉ cells. At q = 4,5,6 the unrounded bounds are 16.2790661, 15.0333316 and 14.520707. The respective padded covers attain the ceilings. A separate [active-pool bound](../../results/work/W595/bound_pools.json) gives 3.456718. With no pool restriction the [cell bound](../../results/work/W595/bound_cells.json) gives 13.973835. At 14 cells only 6,443 columns have slack ≤ 26,165. The ordinary and bitset searches exhaust them in 43 and 14 nodes, respectively, with no cover. A 15-cell witness closes the gap.

If a prescribed subset of panels must start at zero in every pool, [all 512 cases](../../results/work/W595/subset_audit.json) are decided. For subset sizes 0 through 9 the feasible counts are **1, 9, 36, 84, 100, 17, 0, 0, 0, 0**. Of 126 choices of four panels, 26 fail. Of 126 choices of five, 109 fail. Verified covers pass to smaller subsets and independently checked integer weight obstructions pass to larger subsets. [The 286 supporting decisions](../../results/work/W595/packed.json) use bit zero for E1 and increasing bits in natural order.

There is also a sharp distinction between *length* and *identity* of missing tickets. With two starting stocks for the whole collection of pools, [exactly three of 255 unordered panel splits](../../results/work/W595/bipart_audit.json) work. Taking the side containing E1, they are

- E1, W1, E2, W3
- E1, W1, E2, W2, W3
- E1, W1, E2, W2, W3, E5

The other side is the complement. Shuffles may differ even within a side. [The three certificates](../../results/work/W595/bipart.json) use masks 39, 47 and 303. There are 223 checked incompatibility cliques larger than 27 and 29 separate weight obstructions. For the latter, direct missing-multiset enumeration rebuilt the sorted menus and verified every bound. For the sparse optimum with strict pools actually using one ticket, [all 48 covers require nine initial stocks](../../results/work/W595/sparse_stocks.json). Explicit consumed multisets and the maximum-count method agreed on every nonempty panel subset. Minimum grouping by recursion agreed with enumerating all 21,147 unordered panel partitions. None of these panel groups is evidence of a shared plaintext or source.

### Controls and counterorders

- [Literal shuffled blocks](../../results/work/W595/words.json) agreed for all 59,046 word/cut cases for three signs through length eight, including the empty word. Of 9,841 words, 1,351 fit at zero, 7,111 fit free, and 8,347 pass spread two. Another 511 two-sign and nine singleton words pass the same cross-checks.
- [All 24 planted cases](../../results/work/W595/plants.json) passed both supplied-partition checks and a separate search without the planted rows. Each has two copies of each sign per block, five pools of every size plus two more fours, independent block shuffles and the nine Eye lengths. Finding a different legal partition is permitted.
- [Six-sign tests](../../results/work/W595/adversarial.json) used seed 595333, four eight-symbol bodies per case, two or three pools capped at three, and exhaustive unordered partitions. Of 144 cases, 60 fit both starts, 31 only free and 53 neither. Every legal column and both decisions agreed with the literal-block oracle.
- The initial 14,641 short word pairs (lengths 0–4) had 4,218 common-length-only cases and no length conflicts. Extending to all 96,845,281 ordered pairs of three-sign words through length eight, compressed by 678 exact stock domains, gives 46,278,960 failing individually on at least one word, 11,913,480 passing separately but lacking a common length, 26,963,922 sharing length only and 11,688,919 sharing stock. These are exhaustive counts, with no sampling assumption. For example, AAA and AABBB each work separately and share no cut length. A and BBB share a length but cannot share the same starting stock.
- [A reordered E3](../../results/work/W595/isolate.json) forces sign 2 into a singleton. The first attempted five-use cluster was impossible because no mutable suffix had five copies. N2 kept two early uses of sign 2, distributed the other signs around its four suffix uses, and checked a conflict with every one of its 82 partners. Separately, [the first deterministic clustered order](../../results/work/W595/counterorders.json) forces at least 50 strict pools by a 50-sign incompatibility clique, beyond the 39 obtainable by splitting three double pools. Both counterorders preserve panel counts, the first 25 signs on the first three panels and first 24 elsewhere, every pairwise opening length and zero adjacent repeats. The universal free witness still fits both. Thus the sharper conclusions really can depend on order.

## Limits

These are finite compatibility tests under one fixed E frame, disjoint static pools, no skipped emissions or early refills, two identical tickets per sign, arbitrary block orders and the stated reset rules. A shared inventory constrains its contents only. Free-cut results give no information about how an encoder might have picked those cuts. They cannot distinguish the observed order from all rearrangements on the primary 27-pool decision. Counts of partitions ignore letter names, internal shuffles, phases and plaintext plausibility. The counterorders do not preserve every longer repeated window.

Some restricted numerical searches hit 30-second solver limits. I stopped my own slow mixed-integer and partial-reset attempts and switched to exact residual search. Capped or stopped branches had no exclusion credit. The first tiny-oracle edit omitted its word-extension step. The one-character check caught this before any Eye run, and the repaired oracle passed every cut. All reported decisions use verified integer certificates, complete finite decisions or replayed witnesses. The paired controls and censuses are exhaustive within their stated menus. No statistical inference, unknown-key recovery, gate run, language scoring or plaintext output was attempted. I inspected the pool and inventory witnesses. An impossibility applies only to the exact start and pool assumptions in its row.

## Next

None within W595. Both arms, the spread implications, all size profiles and the full sparse-optimum partition list are decided. That exhausted the useful tests of this refill rule before the hour. Additional arbitrary shuffles cannot alter the primary conclusion. A language assignment or a specific rule for producing starting inventories would need a new work item.

WORK_SUMMARY id=W595 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=51
