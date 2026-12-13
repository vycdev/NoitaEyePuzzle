# W612 — Check all 48 refill partitions against copied passages (Codex worker, GPT-6, 2026-12-13T06:34:51Z–2026-12-13T07:25:08Z UTC)

## Result

**Neither family can copy even one complete registered core.** Every sparse partition fails all 18, and allowing all 27 pools to use double stocks still gives zero.
W1 and E3 alone certify the failure. Each core requires two signs to share a pool where one appears five times in a panel and its partner at most once. Two partial refills can supply at most four.
One shared unrestricted cover can match at most 193 of 515 aligned offsets. Even after accounting for overlaps, at least 127 of 363 physical cells need exceptions.
These are conditional exclusions of literal identity under static refill pools. The observations need not be literal copies and no plaintext was inferred.

## Test as fixed before running

Use the queue’s E and A conventions. Rebuild physical triangles with W595/common and compare against W237 CSV, excluding only raw zero, retaining 66, natural order, sorted ranks. Verify all 18 half-open ATLAS windows against the published mappings. [W595](WORK_W595.md) enumerated the sparse optimum but did not require literal copies. Inputs are [the 48 covers](../../results/work/W595/strict_list.json) and [the registered coordinate atlas](../../results/eye_passage_context_atlas_20261029/ATLAS.json). I2133-3 and the research map's shuffled pools and inert-opcode tests concern refill counts and one-ticket feasibility. Here a copy requires a shared anonymous pool at each aligned offset. Positions repeated across cores count in each core separately.

Resegment all 48 W595/strict_list.json partitions in file order, first 24 pools single, last three double, independent consumed lengths 0 to tk−1 per panel and pool of size k with t tickets per sign. Check complete and partial blocks by capacities and replay by literal padded stocks. Store 48 × 18 mismatch positions. Enumerate all 2^18 subsets with cover bitsets, report minimum blocking subsets and maximum joint hits.

Then require exactly 27 nonempty pools of sizes ≤5, two tickets per sign. Contract equality edges. Reject oversize components or illegal projected component words by heredity (deleting whole signs preserves complete blocks and leaves a legal cut). Otherwise enumerate compatible unions and branch for exact partition. Decide full set and each singleton explicitly, propagate failures up and successes down in the subset lattice. Replay contradictions independently by connected paths or separate search, witnesses by stock consumption. A verified full cover is compatible only (UNCLEAR), absence excludes only that arm. Both absent means NOTHING. Caps or failed checks leave affected decisions UNKNOWN. No language assignment, key recovery or statistical inference.

Check 24 planted legal copied packets and exhaust unordered six-sign partitions on tiny cases with a literal block oracle. For 99 descriptive controls independently permute all 83 ranks on each leg in atlas order, left then right, treating overlaps as separate lists. Compare largest connected component per core and jointly. Python Random seeded by big-endian SHA256(W612|arm|replicate), arms plant, tiny, rename, replicates from zero. These controls describe graph sizes only. They are neither physical packets nor a significance test.

### Follow-up A — How much can literal copies be relaxed?

Before scoring approximate copies, fix the objective as maximum equal offsets summed over all 515 aligned occurrences with multiplicity, and separately for each of the 18 cores. Keep the same unrestricted 27 double pools and free cuts. Report exact optima only with both replayed lower witnesses and matching independent upper certificates. Otherwise report bounds. Also count positions impossible even in isolation by projecting to their endpoint pair, and distinguish count-only obstructions from those depending on order. Compare against removing all stock constraints but keeping the size cap on each core separately. These are deterministic sensitivity checks, with no interpretation as random draws.

### Follow-up B — Separate stock depth from the five-sign limit

For each whole core, keep all nine panels, 27 pools and cap five, testing homogeneous depths t=1,2,… up to the largest single-panel sign count, in sequence. That last depth fits any projection at zero by containing it in one deck. For each smaller failure require an oversize or illegal component, or an exact cover exclusion. Verify first feasible depth by an explicit stock witness. Do not assume feasibility is monotone. Also check how many panels’ counts suffice to block all 18 cores at depth two by enumerating the 512 panel subsets, including the sensitivity to removing body clock zero from every panel. This last test uses only two-sign count contradictions, so surviving subsets need not admit covers. Check by an independent arithmetic rule and record one contradicting pair per core when available.

### Follow-up C — Do deeper stocks reconcile multiple cores?

Keep the same 27 pools and cap five, test simultaneous exact cores under depths three, four and no stock limit. Enumerate the subset lattice, propagating oversize conflicts. Every set left after the size test gets either a confirmed stock conflict or a padded cover (a plain partition in the no-stock arm). Record all inclusion-maximal compatible sets, not just their sizes. Replay maximal witnesses and minimal failures independently. In particular the size-only arm bounds all greater uniform depths. No interpretation as independent draws.

### Follow-up D — Can trimming just the ends save a copy?

For each of the 18 cores take the longest contiguous aligned subwindow that can be copied under some sparse cover, and separately under some unrestricted double cover. Count the empty interval as zero. Check all longer candidates by monotonicity from all windows one cell longer, with an explicit impossible component or exact negative decision for every such start. Require a stock-replayed witness at the maximum. Recompute sparse lengths from direct pool equality. Keep coordinates and orientation fixed, with no gaps, shifts or inserted characters. This distinguishes a short copied interior from arbitrary scattered agreements.

### Follow-up E — Could unequal ticket counts rescue the two-ticket ceiling?

For the 25 nonempty core subsets surviving the five-sign limit without stocks, allow each sign a fixed positive number of tickets from 1 through q, shared across panels. Keep W595 independent cuts and 27 pools. For q=2,3,4, enumerate quota vectors on each required component. Minimize the number of signs exceeding two tickets, breaking ties by total tickets above two. Summing component minima is a lower bound under deletion. Seek an exact witness attaining it by completing at those quotas, allowing free singleton components to use either one or two. Also minimize the number of signs in pools with depth above two if each pool must be internally uniform but pools may differ. Test all feasible alternatives on required components, independently verify quota domains by the boundary rule, and require padded stocks for all positive claims. If a completion is missing report a bound. This tests whether just a few exceptional signs can explain the relaxation to triples, without relaxing the number or size of pools.

### Follow-up F — Is the five-sign cap decisive for joint failure?

Drop stock restrictions entirely, keep 27 nonempty pools, and find the smallest possible largest pool at every attainable whole-core count. Unrestricted mergers may combine disconnected components but may never split one. Enumerate all subsets. Fewer than 27 components is an immediate failure, and largest component size gives a lower bound. Seek explicit 27-pool completions at each optimum or give intervals. Cross-check the frontier by a separate graph traversal. This upper envelope covers any stock law with a shared static disjoint partition of the observed signs. It does not cover unobserved, empty or overlapping pools.

### Follow-up G — Account for repeated physical endpoints

The 515 alignment tests revisit 363 physical cells, some up to eight times. How many different cells have to be exempted from the copy claims? Keep all original emissions and refill checks unchanged. Exempting an endpoint cancels all aligned equalities incident on it, without changing the rank or stock. For each sparse cover, minimize exemptions by exact vertex cover on the physical graph of mismatches. Verify by a separate independent-set computation. For unrestricted doubles, give a lower bound from disjoint incompatible edges and strengthen it using weighted collections of comparisons whose total weight at each physical endpoint is at most one. Bound matches with the connected-piece integer prices from A, then subtract from total weight and round up. A replayed partition and explicit exemptions provide an upper bound. Only coincident bounds prove an optimum. This concerns exceptions to identity, not corrections to the ciphertext.

For G, the physical components have at most five vertices. Also use a stronger lower certificate. Give each physical comparison a possibly signed integer weight. On each component take the minimum over locally possible equality patterns of exemption cost plus weight of matches. Sum these minima and subtract an integer sign-price bound on the matched weight. This is valid for any one shared cover, including when a local pattern would not extend globally. For price proposals use linear optimization, checking every inequality in integers. Do not count a fractional solution as a witness.

### Follow-up G refinement — search the price gap

Use the signed certificate to restrict the search for the minimum in G. Each partition splits into connected pieces and induces one match pattern per physical component. Its cost above the unrounded lower certificate equals the sum of nonnegative price slacks for the selected pieces (including singletons) and component patterns. At a given integer target reject choices that would overspend. Require complete searches or independent proof to raise the lower bound. Restricting the menu is allowed for finding better legal upper witnesses only. Stop at coincident bounds or report the residual interval.

### Follow-up G refinement — price whole neighbor sets

Strengthen the lower certificate by pricing, for each physical component and each sign x in it, the full subset of x’s neighbors that match x in that component. A connected piece containing x fixes this subset. Sum the prices in a piece and bound by sign prices as before. Minimize local cost plus neighborhood prices over every legal local pattern. Use integer checks, allowing columns generated for speed only if the final bound is checked on all 45,444 pieces and singletons. Try to complete integral or rounded candidates and check their exemptions independently. This is the same physical exception objective.

### Follow-up H — Does a reset inside the panel suffice?

For the same 25 nonempty size-feasible subsets, keep the static 27 pools and double stocks but allow a common break between two successive body cells to restart all pool cuts independently. Minimize total additional breaks across the nine bodies. Each required component must work on every segment. Take longest feasible prefixes per panel (feasibility is hereditary under contiguous restriction), independently verify shortest paths by dynamic programming, and seek a 27-pool completion on those segments. Check whether each individual core already fails within either of its two complete carrier panels without any breaks. As a physical control also restrict breaks to the row-pair boundaries shown in CSV, checking the framing against JSON. Report exact minima only with matching replayed covers, otherwise bounds. Resetting here retains every rank and never changes pool membership.

### Follow-up I — How far from the sparse regime is the best partial agreement?

At the 193-match unrestricted optimum every connected piece must be price-tight in A. Enumerate disjoint tight pieces covering every sign, including zero-price singletons. Determine how many different matched-offset sets and how many 27-pool partitions achieve 193. Recombine pieces into pools of size ≤5 only when no match crosses the pieces and stocks pass. Independently count solutions by a second pivot order or a separate dynamic program. Among optima minimize the number of pools requiring doubles, then the population of those pools, using the W595 single-ticket test on all remaining pools. Verify attainers with explicit inventories. Count anonymous partitions only. If enumeration caps, use bounds and mark counts unknown.

### Follow-up J — One extra double pool

Keep the original 27 disjoint pools, cap five and free cuts, allowing at most four double pools instead of three, with every other pool single. Maximize the 515 equality comparisons, counting all occurrences. Price the complete legal pool menu of W595, requiring an integer dual inequality on each admissible column. Seek a matching partition, or give a bracket supported by replayed stocks and an upper certificate. Use the known three-pool optimum and the unrestricted optimum as controls. If practical, price the intervening budgets 5–14 in the same pass, reporting only verified bounds. No extension into plaintext naming.

### Follow-up K — Can one partition achieve both optima?

Use all 23 optimal match patterns from I. Recompute the minimum number of physical exemptions for each by the two G methods. Conversely count aligned matches of the certified 127-exemption witness. If no 193-match pattern attains 127, determine the largest possible number of matches among partitions attaining 127. Price the joint objective 516 times the exemption cost minus matched offsets, so a one-cell change dominates all possible changes in matches. Alternatively certify the frontier by enumerating the residual connected packings at fixed match targets. Require independent upper checks and stock-replayed witnesses for exact claims, otherwise give bounds.

For the upper bound also optimize the coefficient on physical cost as a nonnegative price, substituting 127 for the cost. This directly bounds matches at 127, and avoids losing precision to the fixed multiplier when the relaxation is fractional. Count multiplicity of repeated physical edges in the match reward. For a lower witness use a restricted piece menu with explicit mismatch and exemption variables. Restricted infeasibility cannot exclude anything.

### Follow-up K refinement — intervening physical budgets

For each remaining budget 128 through 134 use the same coefficient optimization, integer replay and stock requirements. This spans the interval between the 127 physical minimum and the first 193-match patterns at 135. Try restricted integer witnesses at the upper bound. Give an interval if no replayed attainer is found. Together with the two endpoints and the constant tail this accounts for all physical budgets.

### Follow-up L — Full overlap positive and localized negative controls

Check the whole pipeline on 24 synthetic pairs using the actual 18 coordinate pairs and nine lengths. First 12 use 24 single pools and three five-sign doubles, last 12 all double. Give each physical connected component of the copy graph a shared latent pool, filling remaining cells with random pool visits. Use singleton 66 at all heads and avoid adjacent identical pools. Generate by independent cut and shuffled deck order in each panel and pool. Require all 83 ranks observed. These plants test literal pooling and overlap indexing, without assuming the observed repeat pattern within each leg.

For a matched negative swap a covered cell with an adjacent uncovered non-head cell of a different pool. This preserves both projected streams. Require no adjacent repeats after swapping and a two-sign count obstruction on an affected edge. Use the first eligible adjacent pair in panel and clock order, preferring a cell belonging to multiple cores. Draw seed arm overlap at replicate index 0–23. Redraw if necessary, at most 100 attempts each. Count only controls with a verified certificate. Require the supplied and an independently solved double cover to accept every original core. On the swap require an exact unrestricted exclusion for the affected cores with a count obstruction and acceptance of all untouched cores jointly. Check the entire swap packet against the original stocks. The negatives are constructed, with no error-rate inference.

## What was run

For a compact independent replay of the main result, run `python3 -B scripts/work/W612/short_proof.py`. It checks both carriers including the frame, prints 18 individual count contradictions and verifies every stored mismatch and sparse cut in 0.56 s.

All paths below are relative to the repository. Use system Python 3.9.6 with -B except for commands using "$PY" below, which use the existing eyeloop environment (NumPy 2.5.4 and SciPy 1.18.1). SciPy passes threads=1 through to HiGHS. No installation. W612_PACE optionally inserts brief pauses between batches. It does not change the search.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
D=scripts/work/W612
python3 -B "$D/check.py"
python3 -B "$D/audit.py"
PY=~/eyeloop/venv/bin/python
W612_PACE=0.25 "$PY" -B "$D/packing.py"
W612_PACE=0.25 "$PY" -B "$D/complete.py"
W612_PACE=0.15 python3 -B "$D/proof.py"
python3 -B "$D/depth.py"
W612_PACE=0.25 python3 -B "$D/joint.py"
W612_PACE=0.25 python3 -B "$D/windows.py"
W612_PACE=0.15 python3 -B "$D/quotas.py"
W612_PACE=0.1 python3 -B "$D/frontier.py"
W612_PACE=0.25 "$PY" -B "$D/pieces.py"
W612_PACE=0.25 "$PY" -B "$D/exempt.py"
W612_PACE=0.25 python3 -B "$D/exempt_audit.py"
W612_PACE=0.25 "$PY" -B "$D/gap.py"
W612_PACE=0.25 "$PY" -B "$D/star.py"
"$PY" -B "$D/finish.py"
python3 -B "$D/resets.py"
python3 -B "$D/optimal.py"
sh "$D/build.sh"
python3 -B "$D/catalog.py"
for name in budget propose exact reprice verify_budget trade interval bridge
do
  "$PY" -B "$D/$name.py"
done
python3 -B "$D/star_audit.py"
python3 -B "$D/bridge_audit.py"
python3 -B "$D/overlap.py"
```

Receipts are in [results/work/W612](../../results/work/W612/). Core P01 uses bit 0, P18 bit 17, panel E1 bit 0, W1 bit 1 and so on. Cover indices and offsets are zero-based. The 1,027-rank framed body signature from W237 is `4f0e965ac6fabf0b288d51eeb25a238a63266eace2d4c2b007c5acac9c69701c`.

Observed elapsed seconds, including any pacing, for successful runs of the listed scripts (rounded) follow. These are individual timings, not sums of concurrent work.

| Stage | Scripts in timing order | Seconds |
|---|---|---|
| Core | check, audit | 3.58, 12.50 |
| A | packing, complete, proof | 98.78, 7.56, 203.81 |
| B–F | depth, joint, windows, quotas, frontier | 1.64, 16.27, 9.03, 96.45, 17.24 |
| G | pieces, exempt, exempt_audit, gap, star, finish | 100.87, 65.47, 198.59, 10.74, 48.77, 3.46 |
| H–I | resets, optimal | 4.60, 12.30 |
| J | catalog, budget, propose, exact, reprice, verify_budget | 51.12, 46.48, 92.23, 1.72, 16.31, 18.54 |
| K and G verification | trade, interval, bridge, star_audit, bridge_audit | 5.35, 36.67, 10.04, 5.97, 38.36 |
| L | overlap | 3.63 |

Run from the root with Apple command-line clang++ for build.sh. The two bulk data products under generated/work_W612 are regenerated by pieces.py and catalog.py. Their byte counts and SHA256 values are:

- rows.txt, 625,997 bytes, `a446a65120848f4915383a8d12da345e90e20ddf4d9161044f80183e30a79562`
- pools.bin, 109,786,800 bytes, `fc826b75c12ffb018c36c107dbabd59450c72e31b65452fb3b0d7f98e3bfbfcd`

I removed these two temporary products and the four local compiler products after verification because this worktree did not ignore them. The exact menus come from W595/menu.cpp and W595/ranks.cpp. Numerical proposals can vary by version or runtime. The receipts retain the actual certificates. Randomized completions use the same hash convention, with the arm strings and trial order in the scripts. A failed completion never supplies a negative.

## Results

### A short contradiction for every core

Project a legal pool down to just the two signs at any aligned offset. Deleting other signs preserves every full refill and leaves at most two partial ends, even when the observation is shorter than one refill. If the smaller observed count is zero or one, no complete double refill is possible. Each end can supply at most two of the other sign. Seeing it five times is impossible. A single-ticket sequence can be grouped into double blocks, so this also rules out sparse covers.

W1 contradicts 17 cores this way, all except P01. E3 covers P01 at offset 8, which requires signs 60 and 77 to pool together. E3 has five of 60 and zero of 77. For P02 offset 22 W1 has five of 62 and one of 24. More generally, pair counts a ≤ b permit some order iff b − 2 floor(a/2) ≤ 4. Remove as many full decks as the smaller count allows and distribute the remainder across two ends. An extra full end is allowed as a complete deck. This arithmetic and a fragment enumeration agree.

Across all 512 subsets of panels, the smallest sets that block every core by pair counts are **W1 with any one of E3, W3 or W4**. Removing the initial 66 from each panel gives exactly the same three minimum sets. See [depth.json](../../results/work/W612/depth.json) for all panel and offset witnesses. These arguments require neither a bound on pool size nor a fixed number of pools.

### Exact decisions

All 48 covers pass all 11,664 pool-panel stock checks. [sparse.json](../../results/work/W612/sparse.json) stores first legal consumed lengths and 864 mismatch vectors as lists of failing offsets. Among 262,144 subsets, only the empty one is possible. All 18 singletons are minimum blockers. The best two covers (indices 46 and 47) still miss 502 of the 515 comparisons. No cover misses more than 507.

The same empty-only answer holds for unrestricted doubles. The equality graph of the full atlas connects 81 signs. P09 alone connects seven. Each of the other 17 cores has a component whose projected word fails all cuts in some panel. Thus the legal superset list for a required component is empty in every nonempty case. There is no need to enumerate unrelated columns. [free.json](../../results/work/W612/free.json) records the full test, the 18 singleton decisions and a double-stock witness for the empty set. All larger failed subsets inherit a singleton obstruction. A second implementation grew components by flooding the edge lists and intersected allowed boundary residues for every three successive occurrences of each sign. Every such triple needs a boundary after the first and no later than the third. This exactly forbids three in a block.

### Controls

[audit.json](../../results/work/W612/audit.json) records 24 legal nine-panel plants of natural lengths with independent cuts and deck shuffles. Each starts with singleton 66 followed by a common random permutation of the 26 other pool identities, then random pool visits. Requiring all eight copies of the first 27 positions leaves 29–35 components. All 24 supplied and independently found covers passed actual stock replay. They test refill compatibility only. They do not model the full Eye statistics.

Each of 48 tiny packets had three independent uniform words of length nine on six signs. For each of 203 equivalence partitions and two or three pools capped at three, the branch solver agreed with scanning all unordered partitions using literal permutations of double decks. Of 19,488 decisions, 13,341 passed, 3,552 failed size, 1,224 failed component stocks and 1,371 required a negative partition decision. This exercises the search beyond the immediate Eye contradictions.

In the 99 rank-renaming controls, the joint maximum component always contained 83 signs. Individual maxima ranged from 3 to 11 over all draws and cores. Per-core medians were four except P11 and P15 at five. The observed individual maxima were 4,3,4,3,5,3,5,4,7,4,5,5,5,5,5,5,5,4. The control independently names overlaps on different legs, so it only illustrates how easily large components arise. No tail probability is assigned. Both graph implementations agreed on [sizes.json](../../results/work/W612/sizes.json).

### Follow-up A results

Of 515 aligned offsets, one already has identical signs. Pair counts alone forbid 66 positions, and sequence order forbids another 39. The remaining 409 nontrivial pairs each admit two-sign stocks in all panels when considered separately. This does not imply joint compatibility. Independently optimizing each core yields 388 matches summed over the 18 separate fits. Requiring a single cover gives a much sharper bound.

For an upper certificate, give each unordered non-loop pair weight equal to its number of aligned occurrences. Split each pool along connected components of its positive-weight edges. This preserves weight and stock legality. Enumerate all connected legal pieces of sizes 2–5 by adding neighboring signs, dropping illegal sets by heredity. Singletons have weight zero. Nonnegative sign prices suffice if the price sum in every piece covers its internal weight. Disjointness bounds the total non-loop score by the sum of the 83 prices. The linear program proposes prices, then the code scales to integers and repairs any deficit. [packing.json](../../results/work/W612/packing.json) stores prices, weighted pieces selected, and the per-offset conflicts. A second traversal starts from each minimum sign, branching on the next boundary sign and forbidding rejected choices. It uses direct block counts instead of boundary residues and checks the integer inequality on every piece. No optimizer status is used as a proof.

The joint price sum is 192 in units of 1,000,000. Equality requires tight pieces, allowing singleton zero-price signs. Of 45,444 connected nontrivial candidates plus 83 singletons, only 159 are tight. Branching on the sign with fewest remaining choices found a packing in 33 nodes. Compatible joins complete it to exactly 27 pools. [complete.json](../../results/work/W612/complete.json) gives all lower witnesses with cuts. The joint cover scores **193/515**, including the identical pair. This objective counts overlapping alignments again when they occur in different cores. It does not measure edits to a single physical packet.

### Follow-ups B–D results

Sparse errors give the range over the 48 covers. Counts and order are disjoint numbers of impossible offsets from the pair tests. Double and size only are maximum matched offsets with and without stock restrictions, each optimizing this core alone. Depth is the first uniform ticket count giving an exact copy. The last two columns give maximum uninterrupted matches, with one unrestricted witness as a zero-based half-open offset range in the core.

| Core | Length | Sparse errors | Counts | Order | Double | Size only | Depth | Sparse run | Double run |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| P01 | 25 | 22–23 | 5 | 1 | 19 | 25 | 3 | 1 | 8 [17,25) |
| P02 | 25 | 25 | 1 | 2 | 22 | 25 | 3 | 0 | 9 [0,9) |
| P03 | 28 | 27–28 | 1 | 2 | 24 | 28 | 3 | 1 | 10 [18,28) |
| P04 | 27 | 27 | 6 | 1 | 20 | 27 | 3 | 0 | 4 [10,14) |
| P05 | 25 | 24–25 | 3 | 2 | 19 | 25 | 3 | 1 | 10 [15,25) |
| P06 | 28 | 28 | 5 | 2 | 21 | 28 | 3 | 0 | 9 [6,15) |
| P07 | 28 | 27 | 5 | 3 | 19 | 28 | 3 | 1 | 9 [6,15) |
| P08 | 28 | 27 | 3 | 4 | 19 | 28 | 3 | 1 | 11 [0,11) |
| P09 | 34 | 33–34 | 5 | 2 | 26 | 33 | impossible | 1 | 7 [10,17) |
| P10 | 26 | 26 | 4 | 0 | 21 | 26 | 4 | 0 | 6 [20,26) |
| P11 | 33 | 32 | 2 | 4 | 25 | 33 | 3 | 1 | 12 [1,13) |
| P12 | 30 | 30 | 3 | 5 | 21 | 30 | 3 | 0 | 6 [17,23) |
| P13 | 28 | 28 | 3 | 4 | 20 | 28 | 3 | 0 | 6 [14,20) |
| P14 | 28 | 28 | 3 | 4 | 20 | 28 | 3 | 0 | 6 [13,19) |
| P15 | 33 | 31–32 | 5 | 1 | 24 | 33 | 3 | 1 | 11 [21,32) |
| P16 | 28 | 26–27 | 5 | 1 | 20 | 28 | 3 | 1 | 11 [15,26) |
| P17 | 28 | 26–27 | 5 | 1 | 20 | 28 | 3 | 1 | 11 [14,25) |
| P18 | 33 | 33 | 2 | 0 | 28 | 33 | 3 | 0 | 10 [10,20) |

For the 262,144 subsets in each [joint arm](../../results/work/W612/joint.json), the histogram of feasible counts by subset size 0,1,2,3 is **1,16,6,2** for depth three and **1,17,6,2** at depth four or with no stocks. The only possible triples are P12–P14 and P15–P17. All pairs lie inside one of those triples. The triples involve overlapping legs, so three is a count of atlas rows. The minimum forbidden sets (116, 131 and 131) and maximal covers independently generated disjoint upward and downward closures covering the entire lattice. Depth zero in joint.json denotes no stock constraint. Depth four therefore achieves every subset allowed by size alone.

The sparse solutions cannot match even two consecutive offsets. The longest unrestricted double run is 12 on P11. [windows.json](../../results/work/W612/windows.json) gives first attaining starts and cover cuts, and a bad component at each start one cell longer. A longer copy would contain one of those impossible intervals.

### Follow-up E results

Allowing different signs to have either one or two tickets still saves no complete core. A third ticket for just one sign suffices for P02. At a three-ticket ceiling the minimum numbers above two for P01–P18 are **5,1,2,4,4,5,7,6,–,–,8,5,5,5,8,6,6,4**. At a four-ticket ceiling P10 becomes possible with six signs above two (seven extra tickets), and P11 drops from eight signs to five (eight extra tickets). All other individual minima are unchanged. P09 remains too large.

At ceiling three the two compatible triples require at least five and nine signs above two, respectively. If every sign of a pool must have the same quota, the minima rise to 20 and 22. For each of 309 distinct required components, the code checks up to 4^5 vectors by both direct inventory subtraction and boundary residues. Every finite lower bound is attained by a full partition. [quotas.json](../../results/work/W612/quotas.json) stores each mask’s three ceilings for independent sign quotas, then the same three for internally uniform pools. This is a new quota menu. Its objective counts excess above two and does not penalize singles.

### Follow-up F results

Even with no stock limit **only seven cores can be simultaneous** if all 27 pools must appear. For 0 through 7 required cores the numbers of feasible subsets without size limits are 1,18,152,151,95,35,8,1. The minimum largest pool sizes are 4,4,5,5,8,24,24,45. The only possible seven are P09 and P12–P17. All eight-core subsets leave fewer than 27 components. The all-18 graph leaves at most three pools. [frontier.json](../../results/work/W612/frontier.json) records witnesses. Depth-first contractions with upward pruning and an independent level-by-level graph flood agree. Each lower bound is the larger of the smallest attainable maximum component and the pigeonhole bound of four.


### Follow-up G results

The 515 alignment occurrences collapse to 365 different undirected physical edges over 363 panel cells. The connected physical groups have size at most five. For fixed pools, exemptions are a minimum vertex cover of the mismatching edges. Branching on either endpoint of a failed edge agrees with maximizing a retained independent set. Of 48 sparse covers, 12 need 191 exemptions and 36 need 192.

With unrestricted double stocks, **127 distinct physical cells must be exempted, and 127 suffice**. Here are the successive bounds and their proofs.

- A greedy disjoint set of impossible pairs forces 40 exemptions. Endpoint weights of total at most one per cell, with matched weight bounded by piece prices, raise the lower bound to 115. A local pattern bound gives 123. See [exempt.json](../../results/work/W612/exempt.json). A price-gap search at 124 capped at 30,001 nodes and earns no exclusion.
- [star.json](../../results/work/W612/star.json) prices the set of neighbors matching each local sign. For any global partition, choose the induced local pattern in each physical component. Its exemption count times one million plus its neighborhood price is at least that component’s certified minimum. The neighborhood price sum is at most the sign price sum, since each matched neighbor belongs to the same connected piece. The local minima sum to 188,939,561, the sign prices to 62,653,868. The difference is 126,285,693. Dividing by one million and rounding up gives 127. The checker enumerates local edge subsets instead of partitions and recomputes every integer inequality. It checks all distinct legal connected pieces against the independent census in A.
- [finish.json](../../results/work/W612/finish.json) contains the 127-cell witness from 49 candidate pieces, verified by padded stocks and independent exemption recounts. The 146 matched offsets of this particular witness can be improved at the same exemption count.

### Follow-up H results

The minimum total numbers of internal resets for P01–P18 are **4,1,3,4,4,4,5,6,–,4,5,5,5,5,6,4,4,6**. Both arms agree on every one of the 25 nonempty feasible masks. The two triples require five and six breaks. The greedy method and shortest paths agree. Each attaining schedule needs at most one restart in any panel, but schedules can differ across subsets. For P02 a single break in W1 at body clock 77 suffices. P01 is the only core that survives both of its own complete carrier panels without resets. All others fail in a carrier or violate size. See [resets.json](../../results/work/W612/resets.json). Availability of a suitable seam is not evidence that the game uses resets.

### Follow-ups I and J results

There are exactly **98,258** 27-pool anonymous partitions attaining 193 matches, but only 23 different sets of matching offsets. All 23 match 172 common offsets, and their union contains 214. Two pivot orders enumerate the same 23 tight decompositions in 11,307 and 11,718 nodes. Each full partition has one canonical connected decomposition. To count its possible completions, join pieces only when no match crosses the join and the union admits stocks. A count by uncovered piece and remaining joins agrees with direct enumeration of disjoint nontrivial unions. Among these optima the minimum is 15 double pools covering 67 signs. The [23 representatives](../../results/work/W612/optimal.json) replay with actual single or double inventories.

| Maximum double pools | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15–27 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Maximum equal offsets | 13 | 77 | 105 | 125 | 140 | 156 | 167 | 176 | 183 | 186 | 190 | 192 | 193 |

Three uses the W595 list and its population lower bound. Four through fourteen use [integer prices](../../results/work/W612/budgets.json) over 35,291 legal single columns plus 13,688,057 double columns. Each reward omits the one identical offset. In units of a million it is bounded by the sum of sign prices in that column plus a common pool price and a nonnegative surcharge if double. Summing gives a bound for q doubles. A single column can be upgraded without changing membership, so exactly q suffices when testing an upper limit q. [Independent rank generation](../../results/work/W612/reprice.json) reproduces the full menus in order and verifies every inequality. The [attaining proposals](../../results/work/W612/proposals.json) were replayed in [budget_check.json](../../results/work/W612/budget_check.json).

For q=4 through 7 the price bound alone exceeds the witness. Any improvement can spend at most the price surplus above its integer target. Filtering by individual column slack leaves 3,091, 781, 143 and 582 candidates for the first better score. [Native exact branching](../../results/work/W612/exact.json) and independent Python bitsets both exhaust them. For q=4 the 78-match decision takes 86,086 and 74,293 nodes. The remaining budgets through 14 have matching rounded price bounds. The prices at q=3 are loose and do not replace W595. At q=15 they coincide with the separate bound from A.

### Follow-up K results

The 23 maximum-match patterns require 135 exemptions in ten cases, 136 in nine, and 137 in four. No partition simultaneously achieves both optima. The complete upper envelope is below.

| Physical exceptions allowed | 0–126 | 127 | 128 | 129 | 130 | 131 | 132 | 133 | 134 | 135–363 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Maximum equal offsets | impossible | 165 | 171 | 178 | 183 | 186 | 189 | 190 | 192 | 193 |

Use the same neighborhood proof as G, now charging each connected piece its match reward as well as neighborhood prices. At budget b with nonnegative cost coefficient p the non-loop reward is bounded by (sum of sign prices + bp − sum of local minima) divided by a million. For [b=127](../../results/work/W612/trade.json) this is (728,000,000 + 127 × 11,230,769 − 1,990,307,650) / 1,000,000 = 164.000013 before restoring the identical pair. The price optimization produced an integral selection here, so the proposed restricted integer solve was unnecessary.

For [128–134](../../results/work/W612/interval.json) the bound is sharp after rounding except at 128, 129 and 133. For these three, the excess over a proposed reward bounds the sum of piece and local pattern slacks. [Residual branching](../../results/work/W612/bridge.json) rejects the next higher scores and replays attaining partitions. Fewer than 27 connected pieces cannot give 27 pools with that match pattern. A [separate check](../../results/work/W612/bridge_audit.json) rebuilt the local minimum from physical edge subsets after each selection and rejected the same improvements in 54,469, 10,664 and 27,224 nodes. All reported optima have verified stocks and physical exemption lists.

### Follow-up L results

All 24 [overlap plants](../../results/work/W612/overlap.json) passed all 515 comparisons on the actual atlas geometry, both with supplied pools and independently found double-stock partitions. Sparse plants use singleton 66, seven repetitions of sizes 2,3,4, two more pairs, then three fives. The all-double arm uses the same sizes. The count obstruction required five redraws in total across 24 paired cases, at most two per case. The controls swap one covered and one uncovered position. Every original pool projection and all nine histograms survive. Exactly one core changes in 15 packets, two in three packets, and three in six packets. All 39 changed core instances have independent stock contradictions. All 393 untouched core instances remain compatible, jointly within each packet. These are deliberately selected negatives.

## Limits

The decisive assumption is one shared, disjoint sign-to-pool assignment and literal equality at all aligned offsets of a proposed core. Every panel may start at its own cut in every pool. No early refill, sign omission or reset occurs inside a panel in the primary test. Isomorphism alone does not require the two sides to pool identically. Other readings of the atlas, changing pool assignments, different frames, edited copies and other refill rules remain open. No glyph-to-letter naming, language scoring, candidate plaintext, gate or fitted Eye recovery was involved. All comparisons use previously exposed inputs. This is a finite family exclusion with no significance claim.

Two early numerical jobs in A, an integer packing attempt and a large join minimization, were interrupted. Their native calls returned late, both with interrupt status. While both interrupts were pending I used paced batches for longer checks. I could not verify the CPU use of the interrupted jobs, so simultaneous CPU load during that overlap is uncertain. An attempt to identify and stop only those W612 jobs by exact command failed because process listing was unavailable. No unrelated process was targeted. A separate capped numerical pass found no witness. The final integer certificate and direct completions replace those attempts. Some restricted proposal runs in J also reached their time limit. They supply verified witnesses only. The exact searches and independent price checks settle all reported bounds. No capped result receives negative credit.

I stopped a redundant empty-set search and replayed the first W595 cover with double stocks. I corrected a missing summary field, an import name collision and a missing sparse-matrix import. An intermediate physical search reached a 26-piece solution that could not supply 27 pools with that same pattern. The final search rejects such leaves and the independent checker uses the same necessary cardinality bound. The first overlap checker compared a tuple to a list. After normalizing types it replayed the same seeds. These implementation corrections changed no test criterion.

## Next

No further W612 run is needed. The subset decisions, count proof, stock and reset sensitivities, optimal alignment and physical exception bounds, and controlled overlapping copies are complete. Further repetitions cannot change these finite results. A different interpretation of “copy” would need a separate hypothesis.

WORK_SUMMARY id=W612 verdict=NOTHING readable=no gate=none eye_data=yes minutes=50
