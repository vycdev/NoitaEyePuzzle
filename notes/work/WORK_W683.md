# W683 — Decode with a shuffled successor list for each glyph (Codex worker, GPT-6, 2026-12-14 07:35:23–08:23:58 UTC)

## Result

All 288 successor-row settings and 24 sentinel variants required all 82 ranks across the nine messages. Every individual panel needed at least 50.
I read all 36 full-alphabet panels and 216 additional English/Finnish homophone renderings. None gave sustained text.
The first exit from each predecessor alone forces at least 80 ranks. Changing what happens on revisits cannot rescue a 37-character alphabet if those first rows stay fixed.
This rules out the specified rank readings. It leaves other uses of the deal, different initialization rules and general homophones open.

## Test as fixed before running

[W683, batch 34](IDEA_QUEUE.md#batch-34-2026-12-14t071717z-ranking-job-by-worker-3). Literal Tier 1 screen of published data. The known c0 deal and 66,5 prefix supply checks only. No fitted key, held-out claim, statistical ranking or recovery gate.

* Prior art checked by targeted searches of `notes/IDEAS.md` and `data/research-map.json` for successors, predecessor rows, observable state and previous output. Step 999 considered unknown substitutions per state. The map's rank-deletion bound deletes from **one** common order. [W636](WORK_W636.md) advances local wheels on exit. [W672 A/F](WORK_W672.md) uses actions on a moving deck. [W673 follow-up 3](WORK_W673.md) tests nine-draw columns with context deletions. Here each *visible predecessor* owns an independently constructed, persistent row. No exact duplicate found.
* Use `data/derived/messages.json` values and independently `data/derived/trigrams.csv` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check physical triangles too. c counts from zero including the deal. Starting from 234899046, p=2147483647, advance by 16807 mod p before each draw. R(n)=floor(((n−1)s+floor(p/2))/p), F(n)=floor(ns/p). Shuffle by descending i from length−1 to 1, exchanging i and draw(i+1). Starting on 0..82 with R stop after 9 or 82 swaps. Independently verify both decks, their last nine cards in order and both states, including 278659395 at 82.
* For each stop take the next draw for the first shuffle. Base order numeric or that stop's deck, delete g stably before shuffling each row by R or F. Build all rows from one continuous stream in numeric or deck order, or allocate on first exit (no advance for a revisit except by the update). Start c1 with previous c0, c1 with a separate sentinel row equal to the unmodified deck, or c3 with previous 5. Reset everything per panel. Record zero-based rank, then keep the row, move the chosen card to the end, swap it with the last, or shuffle the current row in place with the same sampler. No other row changes. Sentinel is used once, after any eager build. In the primary rule a post-use reshuffle there consumes 82 draws too. Duplicate the sentinel reshuffle arm with no update of that one row as an explicit sensitivity check. 288 settings plus 24. Count exact duplicate rank packets separately.
* Keep all earlier cells verbatim as metadata, verify dealt c0 and replay every event. Count forced rank support per panel and packet. More than 37 rules out every fixed one-rank-per-character book of size ≤37 over those events. Also count on c3 onward only. Decode every in-range cell with A–Z (EN), or A–Z ÅÄÖ (FI), and space first or last, preserving invalid positions. Read all complete panels, inspect any uninterrupted legal span ≥20 as a precaution. For both stops × both base orders with numeric build, R, static, c3, display and read all nine full strings using CANON82 from `scripts/tier1_game_seeded_keyword_autokey.py`. No erasures. Require a single fixed rule for the packet, sustained intelligible English or Finnish and independent exact re-encryption including framing for a lead. Flag any such passage and stop widening. Prefixes, fragments and invertibility alone fail. A miss closes only tested readings and proved rank bounds. Caps are UNKNOWN.
* Before target, round-trip supplied English and Finnish prose, exercise all ranks and revisits, assert self-loop rejection and lazy row chronology. Use independent inverse positions and literal physical lists, distinct RNG calculations, and replay every output forward. No historical answers or private data. Writes confined to this note and the three W683 directories specified by the worker brief.

### Follow-up A — how much of the failure survives arbitrary row updates?

Fixed after the 312 packets. Only the first ordinary exit from g in each panel can depend on its initial row without any assumption about later rearrangements. Gather these events separately, ignoring sentinel. Count support for all of them and subsets at c≥3, ≥16 and ≥25 (past the familiar opening forks), still consuming earlier events. Also use the stronger mask where neither g nor the target is among the nine dealt cards at c≥25. For each subset minimize support over every choice of k of nine panels for k=1..9 and all settings. Count the minimum number of fixed first-exit rank observations outside **any** 37-rank set by summing all counts except the largest 37. These are counts on fixed traces, not edit distances.

For eager tables leave post-use behavior and its random consumption arbitrary, provided unused rows and rank meanings stay intact. For lazy allocation hold the scheduled first-exit draw indices fixed (the four combinations of 0/81 draws per ordinary use with the applicable sentinel consumption, plus non-sentinel starts). The bound needs no behavior on revisits themselves. More than 37 still excludes a common book. Recompute the witnesses independently by following the **single observed target** through the shuffle from its deleted-row slot, compare every rank and panel subset minimum by two methods. Check on compact- and broad-rank plants, with deliberately altered revisit ranks. No interpretation as a decryption for arbitrary updates.

### Follow-up B — drop the assumption of a known build order

Fixed after A. A change to the order in which the program loops over glyphs could change almost every row. Use a necessary condition on **sets**, with no key recovery. At D9 or D and each N/D, R/F combination, consider the multiset of the 83 consecutive 81-draw blocks after the stop. A glyph's initial row must be obtainable from one of those blocks, with the same initial row across panels. Permit even block reuse. This contains all 83! eager build orders. Post-use behavior remains arbitrary for the first-exit test. For a second test leave the rows static. Use the actual starts c1, c2 (the ordinary exits of sentinel) and c3 and additionally c16 and c25 with a fresh reset, always previous c[start−1]. Do not score the sentinel.

1. For each predecessor collect the set of observed first targets, or all targets for static. For each of its 83 possible shuffled rows mark which **common** length-37 modular progressions on Z/82 contain all required ranks. Include all unit steps (reversal duplicates), hence every interval, subset, smaller alphabet and letter order inside one. Intersect the Boolean availability over predecessors. Empty intersection excludes such a book without assigning blocks. Also relax the sampler and base independently per predecessor and count what is left. For static also test free unit-step progression per row, requiring only one impossible predecessor to refute.
2. Stronger static check for an arbitrary shared set of ≤37 slots. Take the two largest distinct target sets (break ties by smaller glyph). For each pair of candidate rank sets form their union U. If |U|≤37, every other predecessor must have some candidate adding at most 37−|U| new ranks. If **every** U fails, exclude even noncontiguous books for this block pool. Apply this bound to homogeneous pools only. A surviving union or progression is inconclusive, never a choice of key. No assignment, fitting or decoding under unspecified keys.

Replay with independent physical shuffles plus inverse position arrays and two ways of computing progression containment and union feasibility. Validate on supplied prose/unrestricted rank-set plants with out-of-order builds and brute small cases. Require controls to pass, report all survivors and caps separately.

### Follow-up C — can a scattered book rescue the eager rows?

Fixed after B. The two-source test left unions alive. Test arbitrary 37-slot sets, using **only eight** sources, fixed by largest distinct target count over the scored exits, ties by glyph. Same two stops, two orders within the row, two samplers and five ordinary starts as B. Use homogeneous keep, move-last, exchange-last or continuing reshuffle. At c2 include both possible sentinel consumptions (0/82 draws before reshuffles). Eager table is complete first. In the reshuffle branch every earlier ordinary exit consumes 81 draws irrespective of rank, so the subsequent permutations of each source are known. Allow any build order, even repeated blocks. No new seed and no optimization or recovery of an order, key, names or plaintext.

For each of those eight sources reduce its 83 possible traces to unlabeled sets of required indices. A necessary condition for any common ≤37-slot book is a union of size ≤37 taking one set from each of these eight families. Propagate attainable unions capped by cardinality, merging duplicates and stripping all block provenance. Independently count from the other end with a different traversal, checking the same empty/nonempty bit. Stop on a nonempty witness at the final level without retaining it. Cap at 500 million pair comparisons per direction per cell, mark incomplete checks UNKNOWN. An empty family excludes even if unrelated rows are unconstrained. A nonempty family gives no evidence of a feasible table. Replay source sets with forward lists vs position updates, check compact synthetic packets and finite brute force. Do not extrapolate to arbitrary row updates or lazy allocation.

C implementation detail fixed before evaluation. For independent traversal start at the last source then alternate ends (8,1,7,2,6,3,5,4), intersecting complements and requiring at least 45 free slots. This keeps both high- and low-degree constraints early. The primary traversal is levelwise 1 through 8.

### Follow-up D — more than one rank per character

Fixed after C. The fixed-cycle and shuffled-bag arguments in [HOMOPHONES](../HOMOPHONES.md#plaintext-independent-cyclic-pool-lower-bound) concern raw labels. Apply them instead to each of the 312 **forced successor rank** packets, restricting to c≥3 (ordinary 82-entry rows, no sentinel) and allowing an arbitrary initial phase per panel. Also test fresh bags at the first scored ordinary exit of each panel, omitting only the sentinel. This tests deterministic pool constraints without naming ranks or fitting a key.

Take disjoint fixed pools. For each rank pair within a pool, the projected occurrences in each panel must alternate for cyclic use. With a new arbitrary permutation per refill, they must pair into AB/BA with at most a singleton at each end. With fresh bags the start cannot have a singleton except as the whole projection. Equivalently, include zero and track count(A)−count(B) over prefixes. Its range must be ≤1 for cycles or ≤2 for partial bags, and its absolute value ≤1 for fresh bags. Use both projections and walks. Certify lower bounds by explicit incompatible sets, using greedy minimum compatible degree with both label tie orders, unforced and with each possible first vertex. Verify every pair of each certificate. More than 37 excludes ≤37 such pools, likewise for 27 and 30. A smaller bound is inconclusive. Use exhaustive short binary sequences, independent repository predicates on samples, deliberately incomplete and complete bag controls, and round trips using the actual successor rules. No internal resets, skips, overlapping memberships or extra interleaved draw consumption.

### Follow-up E — can unequal initial bag phases explain the 51 remaining bounds?

Fixed after D's pair counts. Restrict to the 51 c≥3 partial-bag cases whose pair certificates did not exceed 37. This tests a rank-selection law on the **same** rows. No partition recovery. Within a pool, write each rank's count at prefix t as nᵢ(t). At the start let zᵢ∈{0,1} indicate consumption in the initial partial bag. The values nᵢ(t)+zᵢ must differ by at most one throughout a panel. Necessary pair constraints on the same initial bits become joint constraints for a larger pool. Enumerate potential single-pool subsets by extending compatible pairs, checking these constraints separately in each panel. Use a linear program to propose nonnegative **integer certificate weights** on the 82 ranks, maximizing total weight under unit pool capacities before rounding. Only integer inequalities count as proof. Verify independently with direct initial-bit enumeration and subset/upper-bound pruning. If all allowed pools weigh at most M, total weight >37M excludes 37 pools. If not, leave unresolved. No primal partition, names or decoding. Control by finite bag enumeration, planted pools and small weight problems. Cap at 5 million candidate subsets per graph, 10,000 pivots or 10 million verification branches per case. Incomplete checks UNKNOWN.

### Follow-up F — lazy rows with variable consumption

Fixed while E runs. A leaves lazy schedules that consume different numbers of draws after different exits open. Allow **either zero or one whole shuffle block** after every ordinary exit, decided arbitrarily even per panel and event. Earlier decisions may depend on the plaintext. Allow any changes to used rows but none to unallocated rows. First exit always allocates from the next block. Test every partial posted deal from 9 through 82 swaps. For each stop take N or the current deck, R/F, either delete g then shuffle 82 (81 draws), or shuffle 83 then delete g (82 draws). The optional post-use block always has the same length as the allocation block. Start c1, c2 (ordinary events after sentinel with either 0 or 82 prior draws), c3, c16 or c25, fresh panel with actual predecessor. Ignore sentinel rank. One construction and one 37-site unit-step modular progression on 82 shared across all nine. This contains arbitrary subsets of those progressions, hence EN27 and FI30. No decoding under variable schedules.

Before event j (zero-based), if i initializations have occurred, there are b=0..j extra blocks so far. At a first exit require its successor's rank under block i+b to belong to the progression. After each event propagate both b and b+1. Revisited rows impose no rank restriction. Intersect panel feasibility. An empty intersection excludes all such schedules for those settings. Nonempty is inconclusive. Use a forward program and a backward program with independent block/rank computations and compare every panel mask. Verify against exhaustive short burn schedules, with both row widths and planted prose. Count the menu, alias masks and surviving settings. No unknown key, schedule or word recovery.

### Follow-up G — can the same generator pick a homophone?

Fixed before running. [W672 G](WORK_W672.md) assigned literal homophones on one deck. Here test a necessary condition for **any disjoint fixed pools of successor ranks**, regardless of language weights. One draw selects among the k ranks of the letter using R(k) or F(k), including k=1. Try all 312 settings with either sampler for this choice. Score ordinary 82-rank rows only. Consume no selection draw for a sentinel (treat it as external), or consume one and ignore its selection condition. The selection stream is either a separate copy starting immediately after the partial deal, the same stream after eager build but before any lazy allocation for this exit, or the same stream between allocation and use. Continue all post-use operations as specified, including the applicable sentinel update. Reset per panel.

If rank r is seen under two draws in different bins for k, it cannot have a fixed ordinal in a k-member pool. Check all k=2..82 by min/max draws and independent direct bin comparisons. Count forced singletons. Relax also to per-panel reordering of each pool (same membership across panels). If two ranks are to share a pool, some k must allow each to have a consistent index and require distinct indices whenever both are observed in a panel. Certify lower bounds via verified sets of mutually incompatible ranks. Bounds >37 exclude all such choices, smaller bounds are inconclusive (also report 27/30). No unknown weights, pools, letters or plaintext fitted. Verify all forced ranks and draws via physical vs inverse arrays, test bilingual plants including a singleton and nontrivial pools, count duplicate traces. No rejection sampling or skipping draws at singleton pools.

### Follow-up H — arbitrary choices within fixed pools, conditional on repeated plaintext

Fixed before comparing ranks. Drop the generator selection laws. Reuse the stationary union argument in [HOMOPHONES](../HOMOPHONES.md#exact-stationary-bound), this time on the 312 successor traces and W636's 18 labelled atlas windows (`results/eye_passage_context_atlas_20261029/ATLAS.json`, body offsets +1 for c). Verify both legs are isomorphic. Test the conditional premise that some of these aligned passages are exact plaintext repeats. It does **not** follow from isomorphism.

In each selected window join the two observed ranks for each aligned position. Components cannot be split among different letters. Report the all-window minimum largest required pool, maximum possible used classes, and a lower bound on the number of distinct alignment edges that must be broken to keep pools at most four, by summing ceil(component size / 4)−1 over components. Also find the greatest number of whole windows that could individually and jointly respect caps 1, 3, 4 and 8, over all subsets of the 18. Report overlap explicitly, including the maximum number of distinct event pairs covered by a feasible subset. Require pool size >cap to reject that subset. No assumption that the largest consistent subset is true, or that a retained set is sufficient. Verify with separate component and subset methods and synthetic fixed-pool witnesses, including a deliberate oversized component. No naming, key search, language decision or score.

### Follow-up I — read three fixed 82-rank allocations without a copy assumption

Fixed after H. Arbitrary choices within stationary pools need not follow a generator or repeat the atlas plaintext. On exactly the four CANON82 settings, use W672 G's allocation function at size 82 (instead of its 83 or 74). EN27 and FI30 space last. Try rank mod A and the grouped and layered allocations by largest-remainder counts from the respective local `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`. Read all 24 full packets. Keep the ordinal of each occurrence within the chosen letter's pool as a witness, check independent exact physical replay of text **plus ordinals** including all framing. This cannot show deterministic encryption from letters alone. Check the allocation independently, test with planted prose. Same sustained-reading rule, stop on a credible passage.

### Follow-up J — let each predecessor use a different reading origin

Fixed after I. B's static local progressions do not address time-varying interpretation of ranks. On the primary 312 physical traces, omit the sentinel and test a different necessary condition. For each g separately allow a 37-slot modular arithmetic progression (AP) in Z/82 with arbitrary origin and **any step injective on 37 sites**. Include even steps of order 41. Allow an independent shift v·t mod 82 at each use, with v arbitrary but fixed per g and t chosen per g from ordinary event number in the panel, number of earlier exits from g in the panel, or panel number. All start at zero. The shift translates the read locations only, keeping the physical update based on the actual emitted card and the same RNG consumption. Every smaller progression with step of order ≥37 extends to one of these. No assignment of offsets, names or plaintext.

Count predecessors admitting no such progression at all, by clock and allowing the union. One impossible predecessor excludes the relaxation. Repeat for 27 and 30 slots, also trying the stronger escape where the raw g-to-rank phase is allowed to jump freely by panel (with one common step, no drift within panels). A survivor only marks a limit of the condition. Verify by direct modular membership and an independent shortest-arc computation in each step's coordinates, fixed bilingual plants with row-dependent clocks and steps, and exhaustive small analogues. No relative-motion claim about a physically rotated table.

### Follow-up K — mask the successor index with a continuing stream

Fixed after J. In G, replace homophone choice by addition or subtraction of R(82) or F(82) modulo 82 at the same place in the program. This tests bijective per-event encodings with overlapping possible positions. W672 E tested direct deleted glyph coordinates, here the observation is an index in a separately shuffled successor row. Use G's 1,296 schedules, keeping c1 sentinel external where present. Require the ordinary unmasked ranks to stay in a compact book, count support by packet and panel, decode and read any complete EN27/FI30 messages with space first/last and independently regenerate every panel. Controls include bilingual plants and replay from both raw input sources.

Also ignore the value of the mask. For any one generator state shared across panels, all the ranks it masks must be contained in some common progression. Allow the shift **and step** to vary arbitrarily with this state. Use J's AP definition at widths 27,30,37. Repeat grouping by panel-relative ordinary event index instead of generator state. One impossible group refutes the corresponding relaxation. A survivor proves nothing about which function the author used. Verify by explicit progression intersection vs shortest arc. No estimation of masks or keys.

### Follow-up L — how different would the initial shuffled bags have to be?

Fixed after E and K. The partial-bag ambiguity at 37 came from allowing independent initial depletion in each panel. Revisit **all 312** rank traces starting at c3, with the same arbitrary subset already consumed in each pool when the panel resets, and independent orders of the remaining cards and all refills. For each pair, the same initial consumption bits must now work across panels. Pool the extrema of each prefix walk, resetting the count to zero each panel, and require max−min≤2 globally. Independently test the three possible initial pair statuses by direct simulation. Use D's greedy certificate with both tie orders. Compare to the stronger fresh-start condition at this same c3 boundary.

Allow extra hidden consumptions before c3 or between observed events, provided the actual rank traces stay fixed and the hidden draws advance only their own pool. Remove the union of rank labels consumed in secret. Every remaining pair projects exactly as under the common initial condition, so a certificate of size b requires at least b−37 **distinct** hidden ranks, hence at least that many hidden events across all panels. Count how many settings could tolerate zero, one, two or three hidden consumptions per panel under this bound. Check finite pair words exhaustively, legitimate partial-bag plants with a common initial subset, arbitrary hidden draws and independent refills. Do not equate different starting orders with different starting membership. Failure to rule out a budget is inconclusive.

### Follow-up M — lazy inside a row

Fixed after L. F still allocated whole rows on demand. A program could instead defer individual entries. Begin each ordinary row with 82 holes and a separate pool of the ordered 82 legal labels. On requesting rank r, fill **all** holes from left through r by drawing from this pool. Even if r is already filled, fill preceding holes. A draw on the remaining n labels uses R(n) or F(n). Remove the selected label either stably or by exchanging with the tail and popping (descending shuffle deal order). If n=1, test both taking and omitting the deterministic draw. Only after emission apply keep, move-last, exchange-last or continuing full reshuffle to the 82 slots including any holes. No concealed reordering of the as-yet unused pool. Sentinel stays as in the main test. Every panel resets.

If the observed target is already placed, its rank fixes which holes must be filled. Otherwise the first newly filled slot to receive it is its only possible rank. Decode completely and independently re-encrypt all events. Test D9/D, N/D, R/F, the two removal and two singleton rules, four updates and c1, sentinel, c3 and c16 (also no sentinel update when reshuffling). 544 settings. Same compact-book and sustained-reading rules for every complete EN27/FI30 output. Compare inverse positions against literal lists, exercise all settings on prose and forced revisits, and compare the inverse to exhaustive short plaintexts on tiny decks. Count aliases and give actual draw counts.

### Follow-up N — how many wrong rows or transcription errors would it take?

Fixed after A, while independently rebuilding. On each first-exit trace, make a bipartite graph joining source g to forced rank r. A matching witnesses m **different ranks on different sources**. With b arbitrarily replaced source rows, at least m−b ranks remain forced. Require b≥m−37. Repeat for c≥25 excluding both endpoints of any dealt label, and separately for even and odd raw c among all ordinary first exits. For eager rows only, bound how many individual substitutions of body glyphs would be necessary if all earlier metadata stays fixed. Within one parity the witness transitions use disjoint adjacent cells, so each substitution can change at most one witness edge directly. It can also introduce an earlier visit to one other matched predecessor. Thus b+2e≥m−37 for e substitutions, regardless of later behavior on used rows. No insertions, deletions, changed boundaries, cipher phase shifts or updates to unvisited rows. Never apply the substitution bound to lazy allocation.

Use an explicit matching, verify its positions and ranks and supply an equal-size vertex cover as an independent upper check. Check the bound by exhaustive small sequences with arbitrary substitutions. Keep compact examples by first-exit trace, with all four matching sizes and the minimum over settings. No inference of row changes or corrected ciphertext.

## What was run

Scripts are under [scripts/work/W683](../../scripts/work/W683/). Compact tables and receipts are under [results/work/W683](../../results/work/W683/). Python 3.9.6 standard library and Apple clang++ 21.0.0, C++17 with `-O3` and assertions. No installation. From repository root, the first command verifies the short exclusion certificate without generating any files. The second regenerates the outputs from scratch in a separate directory and compares them with the saved run. Omit `--check` to produce the baseline.

```sh
python3 -B scripts/work/W683/check_certificate.py
python3 -B scripts/work/W683/reproduce.py --check
```

| Stage | Entry point, plus C++ of the same stem where present | Primary work units | Seconds |
|---|---|---:|---:|
| Literal | main.py with rows.py and physical.py | 312 packets | 50.11 |
| A | first.py | 104 distinct first-exit traces × 5 masks × 511 nonempty panel subsets | 29.85 |
| B | pools.py | 80 homogeneous and 20 mixed block pools | 14.93 |
| C | eight.py | 168 cells, 3,229,925,080 set comparisons across both directions | 53.17 |
| D | bags.py | 936 pair certificates | 125.08 |
| E | weights.py | 51 integer weight certificates | 325.69 |
| F | lazy.py | 3,552 schedules × 1,640 progressions | 81.29 |
| G | selectors683.py with select.cpp | 1,296 schedules × 2 samplers × 2 ordering rules | 74.61 |
| H | passages.py | 312 packets × 18 windows, subset bounds at four caps | 6.93 |
| I | render.py | 24 packets | 2.07 |
| J | phase.py | 25,896 source groups, three widths | 36.95 |
| K | mask.py | 5,184 packets and two clock tests on 1,296 schedules | 22.09 |
| L | sharedbags.py | 624 certificates | 8.36 |
| M | deferred.py | 544 packets | 5.88 |
| N | robust.py | 416 matching/cover pairs | 8.42 |

The initial driver timers sum to 845.43 seconds including controls. This excludes builds, inspection and the separate clean replay. Some checks overlapped, with at most two heavy processes. All trials were literal readings or necessary-condition screens on exposed data. Menu cells are correlated and not independent statistical trials. No p-values.

The clean replay regenerated 29 files through M in 757.43 seconds, plus the two N files separately in 7.92 seconds while that replay ran. The final driver includes N. I checked all 31 against the saved outputs. The TSV-derived readings, certificates and CSVs matched byte for byte. JSON fields matched after ignoring elapsed seconds and normalizing the check directory. I also checked table coverage and all 18,839 CSV records for field counts.

The JSON files give counters and timings. For ignored data, `audit.json`, `pools.json`, `eight.json` and `render.json` contain the bulk SHA-256 and size records. Compiled programs and temporary files remain in `generated/work_W683/`. The only additional research inputs were the atlas coordinates and the two named local public texts. The original seed is the batch constant throughout. No staged files were needed. The 31 result files total 2,284,593 bytes, largest 673,430 bytes, checked directly as well as running the repository's staged-budget command on the empty index diff.

## Results

### Literal readings

Both implementations give D9 state **1465118639**, D state **278659395**, and the tail **50 80 36 76 63 34 27 77 33** at both stops. See [audit.json](../../results/work/W683/audit.json) for the full arrays and input hashes. The sentinel reads 66 at index 66 in D9 and 54 in D. This first event does not use a deleted row. In particular the sentinel convention alone cannot guarantee no double *against c0* on other inputs.

[Support by setting and panel](../../results/work/W683/support.csv) uses the name stop–base–sampler–build–frame–update. N is numeric, D the stopped deck, L lazy. `sent` updates the sentinel and `skip` omits that post-use shuffle. `used_all` sums draws **after** the stop. Support is the number of different indices, regardless of spacing or naming.

For example, E1 begins `50 66 5 48 62 13`. At c3 with D, numeric base and R, building in numeric order gives row 5 draws 488–568 (one-based from S). The card 48 is at zero-based rank 20. Lazy construction instead assigns draws 83–163 to row 5 and puts 48 at rank 4. With no update the first three lazy ranks are 4, 11, 65. With reshuffling they are 4, 48, 18 because the shuffle of row 5 consumes the block that would otherwise initialize row 48.

| First event | Settings | Whole-packet support | Individual-panel support | Panel support counting only c≥3 |
|---|---:|---:|---:|---:|
| c1 from c0 | 96 | 82 | 50–74 | 49–73 |
| c1 sentinel | 96 | 82 | 50–73 | 50–73 |
| c3 from 5 | 96 | 82 | 50–73 | 50–73 |
| Sentinel without final shuffle | 24 | 82 | 51–74 | 51–74 |

All 312 rank packets were distinct. Of 2,808 panel readings, 2,663 distinct (panel, ranks) pairs remained after removing aliases. All packets still used 82 ranks on c≥3. Every packet and even every individual panel therefore contradicts one fixed rank per character for ≤37 characters. Reversing rank order, changing the space position or choosing a noncontiguous subset cannot lower the required number.

The inverses and physical lists agreed on all 318,696 decoded events, 25,204,824 post-stop draws and 323,232 cells including framing. Among decoded events, **215,737** were out of range for EN27 and **204,143** for FI30, independent of the two space placements. Longest in-range runs were 9 and 10. No complete small-alphabet reading and no 20-cell legal span. Invalid cells are explicit dots `·` in the generated literal TSV.

I read all [36 CANON82 strings](../../results/work/W683/read.txt) in full. The four E1 starts in file order are `)CÅVP.a9`, `)CÅfÅ.a9`, `:e8FoBcU` and `yQ!N t'N`. The repeats across panels mirror the opening structure. No sustained language emerged anywhere. Each read string maps back to its ranks, then exactly to the source with the three metadata cells restored.

| Static R, numeric build, c3 | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D9, numeric base | 54 | 59 | 64 | 59 | 65 | 69 | 65 | 65 | 60 |
| D9, deck base | 57 | 61 | 64 | 56 | 65 | 64 | 61 | 63 | 55 |
| D, numeric base | 60 | 56 | 60 | 56 | 73 | 59 | 65 | 63 | 62 |
| D, deck base | 57 | 61 | 61 | 58 | 69 | 66 | 58 | 64 | 56 |

The main controls passed 1,248 prose round trips (two languages × two space placements per setting), 312 double traversals of the rank inventory, 312 directed revisit traces and 936 required errors (two self-loop checks plus an illegal ordinary rank 82 in each setting). Lazy draw addresses and source order were checked by counting distinct prior exits independently. The `R` calculation uses integer rounding on one side and Schrage stepping with a remainder comparison on the other. The inverse follows destinations through the swaps in reverse.

### Which parts of the construction are responsible?

**A and N.** The problem already occurs on unused rows. Before any row mutation can influence the rank for g, that panel's first g→x has one immutable index. [First exits](../../results/work/W683/first.csv) records the worst subset of every size. All masks keep earlier events in the state evolution.

| First-exit subset | Events | Nine-panel ranks | Minimum over any two panels | Minimum over any three | Fewest events outside any 37 ranks |
|---|---:|---:|---:|---:|---:|
| All ordinary | 555–559 | 80–82 | 47 | 56 | 180 |
| c≥3 | 541–555 | 80–82 | 46 | 56 | 178 |
| c≥16 | 435–446 | 79–82 | 42 | 54 | 148 |
| c≥25 | 374–383 | 78–82 | 39 | 52 | 125 |
| c≥25, neither endpoint dealt | 299–305 | 76–82 | 33 | 45 | 90 |

The second computation follows only the observed target through each swap and uses panel incidence counts to check every union. All 1,872 compact traces and 312 broad packets passed. In A, the actual lazy sentinel burn pairs (sentinel, ordinary) were (0,0), (82,81) and (0,81). I initially counted four such combinations. A nonzero sentinel burn only occurs with ordinary reshuffles. The 312-setting menu was unchanged.

[Matching witnesses](../../results/work/W683/robust.csv) use panel/c/r, all zero-based. Each line shows that many ranks forced by different sources. The equal-size cover verifies maximality. For the 208 eager settings the smallest matching had 81 edges, so at least **44 source rows** would have to change to leave 37 ranks. For 104 lazy settings the minimum was 80, requiring at least **43 changed rows** if first-allocation addresses stay fixed. Even the late, non-deal mask retained at least 70 and 69 respectively.

For eager tables the better of the two parity matchings always has at least 74 edges. A fixed-length body substitution can destroy at most two of those witnesses. With no row changes, the resulting lower bound was 19 substitutions in 106 settings, 20 in 85 and 21 in 17. This is a lower bound against those rank models, not evidence that the transcription is wrong. The toy check covered 209,952 ordered sequence/parity comparisons. All 1,248 setting/mask checks passed, and the stand-alone verifier reproduced them from CSV plus certificates in 5.39 seconds.

**B and C.** To remove the build order assumption, give each glyph the choice of any of 83 blocks, even a reused one. Each progression test considered 82 origins × 20 unit steps up to reversal. The weakest mixed first-exit test still found at least **six** predecessors impossible under every shared progression, even allowing different bases and samplers by row. For homogeneous pools the minimum was 22. With static rows even a different progression per predecessor left at least six impossible in the mixed test. Giving **each row its own** progression kept every first-exit test open. The two calculations agreed on 10,889,600 membership flags. Controls covered 32 prose tests, 128 unrestricted-book plants and 500 tiny cases.

For an arbitrary scattered book, the two-source check left 577–5,407 anchor pairs per static cell, 96,330 total. C resolved the gap. If a legal book existed, the union of the ranks from any prefix of the eight selected source families would contain ≤37 indices. The [union table](../../results/work/W683/eight.csv) went empty at source 4, 5, 6 or 7 in 12, 109, 44 and 3 cells respectively. **All 168 empty**, confirmed by the reverse complement traversal. No caps, maximum 57,770,075 comparisons in one direction. For c1, c2 and c3 the source order begins 26, 60, 54, 64. Every eager build order fails under these four update laws. This last result needs one base and sampler per cell and a common initial row per predecessor across panels. All 64 prose packets and 500 finite subset controls passed.

**F and M.** Even giving each lazy step a free decision to burn a whole extra block did not help a compact progression. [F](../../results/work/W683/lazy.csv) tested 5,825,280 construction/progression pairs. The forward and backward checks agreed. Out of 3,552 constructions, the maximum panels covered by any one progression was 0, 1 or 2 in 1,667, 1,854 and 31 cases. There were 1,790 duplicate panel-feasibility masks. Both programs agreed with exhaustive enumeration in 128 short cases. All 256 prose plants passed.

[Deferred slot filling](../../results/work/W683/deferred.csv) gave 544 distinct packets. 543 required 82 ranks and `9-D-F-pop-1-mix-c1` required 81. Here `pop` replaces with the last label, `1` draws for a singleton. Individual support was 42–75, with no in-range panel. Draw totals were 2,193–15,241 per panel, 28,367,966 overall after the deal. Every supplied rank trial inverted, including all 21,568 four-character toy inputs across settings. The 2,176 full-size checks included the expected self-loop errors.

### Can a broad inventory still encode ordinary letters?

**D, E and L.** Ranks outside one compact book might be alternate spellings of the same letters. Pairwise conflicts force a minimum number of disjoint pools. For example, two appearances of A without B between them violate fixed cycling. For randomly reordered refills a single such pair can straddle the refill. Both pairing offsets must fail before rejecting an arbitrary partial bag.

| Selection rule | Scored start | Range of certified lower bounds | Settings excluded at 37 |
|---|---|---:|---:|
| Fixed cycling, arbitrary phase | c3 | 77–82 | 312 |
| Fresh bags | First ordinary | 66–79 | 312 |
| Independent partial bags, pair test | c3 | 33–47 | 261 |
| Independent partial bags, after weight check | c3 | 34–47 | 284 |
| Common depleted subset | c3 | 65–78 | 312 |
| Fresh bags | c3 | 66–78 | 312 |

The pair test alone excludes EN27 and FI30 throughout. [D](../../results/work/W683/bags.csv) had 8,191 finite binary tests, 24,648 planted pair checks, 19,968 historical predicate comparisons and direct replay of all 2,056,963 certified conflict pairs. [E](../../results/work/W683/weights.csv) strengthened 23 of the remaining 51 past 37. The other **28 remain inconclusive** at 37. Each weight proof used integer totals and separate bag-state verification. The largest counts were 1,123,183 subset extensions, 1,863 pivots and 2,095,589 verification steps, all below caps. The controls covered 9,841 ternary words and 200 planted problems.

[L](../../results/work/W683/sharedbags.csv) tests a different assumption, common initial depletion. Even with different subsequent shuffles, at least 65−37 = **28 distinct hidden ranks** would have to be consumed to evade the weakest bound. Three hidden events per panel supply only 27. This argument assumes unchanged observed rank traces and ordinary one-card draws. All 261,121 short word pairs and 64 hidden-draw plants passed.

**G.** Of 1,296 schedules, 1,008 distinct (rank, generator state) packets remained. Each has two samplers and two ordering assumptions. With a fixed order, at least 77 ranks were forced singletons and the distinct-pool lower bound was 80–82. With per-panel reordering the corresponding minimum was 63 singletons and the bound 73–82. All 5,184 [selector tests](../../results/work/W683/select.csv) failed the 37-pool condition. Both computations agreed for all observed ranks and draws. All 5,184 positive plant checks passed.

**H.** The 18 atlas alignments contain 515 comparisons, 365 distinct event pairs on 363 positions. I counted position pairs, retaining overlaps between windows. [If all were literal copies](../../results/work/W683/passages.csv), the largest forced component would contain 77–82 ranks and only 1–6 plaintext classes could be used. The lower bound on broken distinct equalities for pools of size four was 19 or 20, depending on the setting. With caps 1, 3, 4 and 8, the largest simultaneously admissible whole-window counts across all settings were 0, 1, 3 and 4. The maximum numbers of distinct aligned event pairs covered were 0, 28, 33 and 53. Both subset methods agreed, with 48 legal synthetic examples and one deliberate violation. No interpretation of the glyph relabellings as known plaintext is justified by this calculation.

**I.** I read the [216 complete renderings](../../results/work/W683/render.txt) from 24 distinct packets. No sustained English or Finnish. The short fragment `ABOOK` in the last grouped English E4 belongs to `ABOOKIOBEHHY` with no coherent continuation. All text plus ordinals replayed exactly, as did 24 prose controls.

**J.** With independent affine readouts per row, 80 admissible steps reduce to 40 up to reversal. [The range of impossible predecessor counts](../../results/work/W683/phase.csv) was as follows. A single impossible row suffices.

| Width | Fixed origin | Best of three drifts separately by row | Free origin per panel and row, fixed step per row |
|---|---:|---:|---:|
| 27 | 71–83 | 34–47 | 20–35 |
| 30 | 69–79 | 24–40 | 15–28 |
| 37 | 57–73 | 10–22 | 4–19 |

The first tiny control run aborted before output. The empty-observation shortcut accepted widths exceeding a toy step's period. The amended check enforces injectivity even with no observations. All 7,424 small tests and 166 planted source checks then passed. No change to the Eye menu or criterion.

**K.** Every [masked packet](../../results/work/W683/mask.csv) still used all 82 ranks, with 47–76 per panel. 4,032 of 5,184 were distinct. Zero complete EN/FI panels. All 46,656 panels re-encrypted and 10,368 prose plants passed. Even with an arbitrary progression per shared state, 1–72 state groups failed at width 37 per schedule. Grouping by ordinary event number gave 46–74 impossible groups. This rules out the tested shared clock interpretations. Arbitrary unrelated offsets on each panel are a different model.

## Limits

* The rank contradiction is exact for these deterministic constructions and the stated extensions. It assumes one emitted label per character and, for the main bound, one fixed rank per character. It gives no evidence about the origin of the c0 match. Nothing here rules out an unrelated use of the Park–Miller stream.
* Different panel-specific tables, state changes to **other** rows, changing letters assigned to the same rank, unrestricted homophones and additional unobserved variable consumption remain open. The 28 independent partial-bag cases at 37 are bounds only. No feasibility or language claim follows from them.
* No statistical significance claim, unexposed input, unknown-key recovery, accepted plaintext or gate credit. No research cap was reached. The inspection covers complete fixed readings, with the extra homophone ordinals explicitly required in I.
* Further variations that only rearrange a used row while keeping first-exit addresses cannot change the short-alphabet conclusion. The arbitrary-order, variable-consumption and homophone tests address the main ways around it. I stopped short of the hour after 14 follow-ups because more mutations of used rows would repeat the same exclusion. A different construction, timing or naming hypothesis would be a separate question.

## Next

One distinct follow-up, estimated 45–60 minutes, would let **arriving** at g change g's row before its first exit. Filtering on first exits would then have to account for entry events. This would test a different update rule and is outside W683.

WORK_SUMMARY id=W683 verdict=NOTHING readable=no gate=none eye_data=yes minutes=49
