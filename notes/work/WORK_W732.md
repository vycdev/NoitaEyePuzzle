# W732 — Can any Park–Miller start select the observed spellings? (Codex worker, GPT-6, 2026-12-14 12:38:13–13:41:17 UTC)

## Result

No nonzero Park–Miller start works on any of the twelve rank traces. Every start forces at least 68 ranks to be the only spelling of their letter, already more than the 27, 30 or 37 letters allowed.
Even three unrelated draw streams fail when panels sharing a stream reset together and each spelling has one fixed linear interval.
Separate tests also rule out wrapping intervals or independent per-panel reordering under the specified generator.
These are contradictions for spelling selection on the given ranks. They do not identify a plaintext or disprove the initial nine-card deal.

## Test as fixed before running

[Batch 42, W732](IDEA_QUEUE.md#batch-42-2026-12-14t115756z-ranking-job-by-worker-6). Deterministic Tier 1 necessary conditions on published data. The work order supersedes the gathering brief for this item. No statistical selection, recovery gate, fitted book, state selection or decoding.

* Use W721's 12 traces in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Compare JSON to CSV base-5 digits, reproduce W671 deck.json from identity with S=234899046, p=2147483647, advance by 16807 mod p before every draw, swap i with R(i+1) for i descending from 82 to 1. Check c0 from slots 74..82, 66,5 and the 24/20 body triples. Keep earlier fields external. Reset each panel. Use D9 after nine draws and D after 82, c1 and c3, SD (stable deletion of previous, initially B[0] or 5), M0 and M1 (initial top B[0] or swap 5 there, require slot r>0, report r−1, swap with top, rotate tail left by 0 or r). Compare physical lists to inverse positions and replay. A top read fails that trace.
* Partition **all** 82 ranks into A=27,30,37 fixed nonempty ordered pools. Each event, even a singleton, takes exactly one draw, starting at t=0 from the same pre-advance state per panel. Ordinal is R(m)=floor(((m−1)s+floor(p/2))/p) or F(m)=floor(ms/p) throughout. First test D9 at 1465118639 and D at 278659395 and 1914101305 (after R(1)). Then all p−1 nonzero phases per trace. Named 18 × 2 × 3 settings nested in 12 × 2 × 3 full scans, sharing work across A and samplers. SD first. Each traversal capped at 1,500 CPU seconds.
* A rank has a fixed ordinal. Deduplicate equal clocks per rank across panels. In units u=s/p the even m bins break at 1/2 for both samplers. For odd m≥3 only the central bin can straddle 1/2. Its half-width is 1/(2m) for F and 1/(2(m−1)) for R, hence ≤1/4. R is nearest rounding since p is odd. There are no ties at halves or quarters. A rank seen on both sides and outside [1/4,3/4] must therefore be a singleton, even allowing sampler choice per pool. Count with aligned bitsets of consecutive phases. At least A forced singletons rejects since A<82. Record minimum and stage counts without keeping any phase.
* At named stops and for phases surviving this bound compare extreme draws at **every** m=2..83−A (leave one for every other pool). No such m forces a singleton. For each size, match distinct ranks to all ordinals, allowing unseen ranks anywhere. Bound total nonsingleton membership by the union of ranks participating in some full match and by the sum of m times the possible number of disjoint matches for each size. Each bound must be ≥83−A because at least one pool is nonsingleton. No sufficiency claim. Record first rejecting stage. For named stops also check shortest rejecting prefix by clock.
* Require complete coverage, independently verified exclusions and successful controls. Otherwise affected cells are UNKNOWN. Forward from S and reverse from 1 as in W682 orbit.cpp and reverse.cpp, retaining forward event time in both. Check order, seam and aggregate counts with independent masks and scalar arithmetic. Test boundary states, exhaustive small prime cycles against direct bins and tiny book enumeration, synthetic uneven and arbitrary-order pools including singleton advances and full-length bilingual plants with hidden delays (Random(732), batch Kalevala normalization). No positive result merely for a surviving bound. A complete negative closes only this model.
* Targeted searches of IDEAS and research-map for Park–Miller, spelling, homophone and singleton found deck shuffles, cyclic and refill bounds, no exact duplicate. [W683 G](WORK_W683.md) tests fixed schedules on successor rows. [W676 follow-up 6](WORK_W676.md) allows unequal circular intervals on other traces with six origins. [W682 B](WORK_W682.md) varies phase for skips. [W688](WORK_W688.md) motivates distinguishing the singleton stop. Here the generator's whole orbit is quantified for selection on SD and M ranks.

### Follow-up 1 — let the selector have any tape and any linear weights

Fixed before graph calculations, while the two orbit checks run. The named stops fail early. Does even the law of the draws matter? Replace the entire stream by arbitrary common real values u[t], ties allowed, and allow arbitrary fixed disjoint linear intervals within each pool, one per rank, with deterministic boundary allocation. Use all 12 traces. Construct the graph on observed ranks joining those at a common clock, irrespective of panel. A rank's hull from its smallest to its largest observed value intersects every neighbor's hull. At every point at most A hulls may be live, one per pool.

For the first k ranks to finish (order by upper endpoint, arbitrary tie order), every external neighbor must be live at the kth finish, as is the kth rank itself. Therefore 1 + minimum external neighborhood size among all k-sets lower-bounds the required pools. Compute this for k=1..12 (or fewer if needed), allowing pruning by increasing closed union size. Recheck by independently proving absence of sufficiently large disjoint side sets with no cross edges in the clock incidence data. A verified bound >A rejects, lower is inconclusive. Also apply the same bound after a circular cut, losing at most A ranks whose intervals cross that point. A bound >2A rejects even one arbitrary connected arc per rank. Cap each implementation at 300 CPU seconds. Test exhaustive tiny graphs and tapes, full planted controls including unequal weights. Keep aggregate counts only. Earlier W676 uses cyclic intervals on known tapes. Targeted searches for pathwidth, interval graphs and arbitrary shared draws found no exact run.

### Follow-up 2 — arbitrary circular weights on the complete Park–Miller cycle

Fixed after Follow-up 1. Its cut costs too much for 37. Now allow arbitrary connected arcs and arbitrary rotations per pool (as in W676), still deterministic, but on the actual generator with a free common starting state. Split [0,1) into three equal thirds. Two ranks each represented in all three cannot share a pool. Equality of draw values already conflicts. Otherwise select one visit each in each third. Two of the three internal relative orders agree, giving an alternating subsequence around the circle. Equivalently, two disjoint connected arcs cannot each meet all three thirds. Thus the number of such ranks is a lower bound. Use the same 12 traces, all nonzero phases and both traversal directions, compare complete histograms. If ≤37 recheck those phases by exact pairwise circular alternation with a greedy conflict clique (discard a highest compatible degree, lower rank on ties). Require verified bounds >A throughout for exclusion. Check on all tiny two-rank assignments on a discretized circle, small prime cycles, scrambled bilingual circular plants with nonuniform weights and direct scalar seam windows. Cap each traversal at 1,500 CPU seconds. Do not select or decode any phase.

### Follow-up 3 — redraw each pool's order separately per panel

Fixed while Follow-up 2 runs. W683 G's panel-dependent order is an escape from the common-ordinal argument. Keep the 82 ranks, common PM start, R or F and pool memberships, but allow a different arbitrary permutation of **each** pool in **every** panel. Same 12 traces × 2 × 3, all phases. A singleton is still necessary when *one panel* forces it by the quarter test. OR that condition over panels per rank, count as before. For surviving phases test exact bins for all legal sizes, requiring consistency only within a panel. For any pair in one pool require a common eligible size and distinct bins in every panel observing both ranks. For size m iteratively remove vertices with fewer than m−1 remaining neighbors. At least 83−A ranks must survive across the union of sizes. A verified clique of >A mutually incompatible ranks also rejects. Compare aggregate counts in both directions. Use scalar replay of small cycles and full-size sampled windows, exhaustive tiny reordered books, positive bilingual cases with independently permuted orders and fixed common starts. Cap at 1,500 CPU seconds per traversal, any incomplete cells UNKNOWN. No order inference or selection of starts.

### Follow-up 4 — different setup lengths by panel

Fixed before offset enumeration. A single shared reset could be too restrictive. Give panel i its own offset dᵢ with max d−min d ≤h, d integers, and draw at clock t+dᵢ. Use h=3 (the external framing length), then h=9 (the dealt tail length). This also allows one or more skipped startup draws in just some panels. As in Follow-up 1 the tape can be arbitrary, common and linearly ordered, with arbitrary unequal linear intervals. No recovery of offsets, tape or books.

Enumerate relative offsets. Ignore two shortest panels initially, adding them if a bound fails. Require at least 38 live hulls, using the same closed-neighborhood argument on induced rank graphs. Test k=5 first and allow k=3..8 plus deletion of low-degree vertices. Only an obstruction on a prefix or the full graph rejects the corresponding offsets. Compare total rejected counts by two implementations, one using pair masks indexed by differences and one rebuilding simultaneous columns or intersecting non-neighbors. Check exhaustive tiny graphs and offsets and planted independent delays. Count only complete independently verified negatives. Cap each traversal per h at 1,500 CPU seconds. If measured h=3 costs extrapolate past that cap, restrict h=9 to a predeclared structured subcase of starts (nine distinct offsets 0 through 8 in arbitrary panel order, one slot per dealt card). Include these offsets in any complete h=9 count only once.

### Follow-up 5 — one continuing stream for the whole packet

Fixed before constructing the new clocks. W676 used a serial continuation for specific origins on other traces. W672 I shared the deck itself. Here keep SD/M resets, but never reset the **spelling tape**. Either finish one panel before starting the next, or take the first event from each, then the second and so on, skipping finished panels, in natural order throughout. One draw per event including singletons. Apply Follow-up 2's stronger arbitrary circular arc test to the resulting 24 clock tables, every nonzero starting state, same 37/30/27 cutoffs and fallback, independent schedules and reverse scan. Require complete aggregate agreement and verify positive serial and interleaved bilingual plants at hidden delays plus direct scalar checks for seams longer than a packed block. Cap each traversal at 1,500 CPU seconds. No inference about other interleavings.

### Follow-up 6 — let singleton letters consume no draw

Fixed before subset checks. W711 considers consecutive pools of physical cards reduced by a barred glyph, with timing controlled by unknown singletons. Here keep W732's 82 successor ranks and arbitrary fixed order. Suppose a set S of 1..4 ranks makes **no** draw on **any** visit. This covers singletons when at most four singleton letters occur, and even four ranks that trigger a pause regardless of pool size. Reset the draw cursor per panel. Delete just those events from the spelling clock **after** reconstructing SD/M on the entire panel. Any tape and any linear interval selection on all remaining events. Check both the general 37-pool bound and, if needed, 37−|S| for reserved singletons, hence smaller alphabets too. For every subset use the simultaneous graph test, k=5 first with the same options as Follow-up 4. Independently rebuild from rank occurrence times by subtracting prior deletions and use non-neighbor counts. Check exhaustive tiny subsets and bilingual plants with repeated silent singleton visits. Require full agreement. Cap at 1,500 CPU seconds per direction, smallest subsets first. Larger pause sets stay open.

### Follow-up 7 — several independent reset states

Fixed before grouping panels. Could panels reset to one of a small number of unrelated generator states? Allow two, then three, completely arbitrary tapes. Assign panels to nonempty groups in every way up to group renaming. Require fixed linear interval pools across the packet. Only simultaneous events within a group need intersecting rank hulls. Union the required edges from all groups. Use endpoint bounds on induced graphs as in Follow-up 4, with up to 12 first finishes and deletion of up to 10 lowest-degree vertices, plus the following stronger necessary condition if needed. Prefix sets of finished ranks must form a chain, adding one rank at a time, and at every nonempty prefix the external neighborhood has size <A. Empty layers reject. Test k up to 16, cap at 200,000 live subsets per layer per graph, attempt both directions by independent checks, and keep capped claims UNKNOWN. A verified rejection at 37 includes 30 and 27. Test smaller widths separately for undecided partitions. Validate against tiny order enumeration and full bilingual plants. Cap each traversal at 900 CPU seconds total with two groups first. Count only complete verified contradictions, no choice of a partition or a book.

**Follow-up 7 control amendment, before group tests on the Eyes.** All 48 full plants exceeded the 200,000-subset chain limit. Those decision calls remain UNKNOWN. Add a separate supplied-order control. On the very same plants order observed ranks by last point on the known draw axis and check **every** finish prefix directly on the two constructed graphs. Require agreement with a separate calculation from coincident panel pairs. No change to the Eye search, budgets or rejection rule.

### Follow-up 8 — one mistimed draw anywhere per panel

Fixed before slip calculations. The four-rank pause check concerns fixed classes. Alternatively a panel could contain one exceptional visit for any reason. Give each panel a free event b and allow it to take zero or two draws, independently, ignoring the selection condition on that event entirely. All subsequent draws therefore move by −1 or +1. All earlier clocks unchanged. The ordinary no-slip case is included by excusing the last event. Reset each panel. Use any common linear tape and all twelve traces. Rank extraction and deck updates still include the excused event.

Group b into ranges. Only use edges from clocks fixed for every choice in a range. In particular b in [l,r) preserves t<l and, for known sign, t≥r. Subdivide unproved boxes. Count a box by the product of its domain sizes. Initially try the two homogeneous signs, then allow both independently. Require a verified endpoint contradiction above 37 or report UNKNOWN on unproved leaves and caps. Use two graph constructions and direct vs complement subset searches. Check brute tiny boxes and genuine missed/extra draws with full bilingual controls. Cap each traversal at 900 CPU seconds total. No choices of b or tape retained.

## What was run

From the repository root, Apple clang++ 21.0.0, C++17 with assertions and Python 3.9.6 standard library. The system Python had no NumPy, so `common.py` uses only the standard-library portion of [W721](../../scripts/work/W721/w721lib.py) before its hypothesis code. [W713 frames](../../scripts/work/W713/frames.py) supplies an independent deck and physical-row check. Source and regeneration commands are under [scripts/work/W732](../../scripts/work/W732/). The output directory is [results/work/W732](../../results/work/W732/). No bulk data files required.

```sh
d=scripts/work/W732
sh "$d/build.sh"
python3 -B "$d/controls.py"
python3 -B "$d/eyes.py" named
for x in forward reverse compare; do python3 -B "$d/eyes.py" "$x"; done
python3 -B "$d/graph.py"
for s in thirds permute; do
  for x in controls forward reverse compare; do python3 -B "$d/$s.py" "$x"; done
done
python3 -B "$d/offset.py" controls
for h in 3 9; do
  for x in primary verify compare; do python3 -B "$d/offset.py" "$x" "$h"; done
done
for x in controls forward reverse compare; do python3 -B "$d/continuing.py" "$x"; done
for s in pauses groups slips; do
  for x in controls primary verify compare; do python3 -B "$d/$s.py" "$x"; done
done
python3 -B "$d/audit.py"
```

These commands give a serial replay. The precise number of unfinished nodes on a timed arm depends on machine speed. I overlapped at most two heavy processes. CPU times below are per traversal in seconds. Named checks and controls give elapsed seconds. Both scan directions count **draw states at t=0**. Advancing once is bijective, so pre-draw states have the same coverage.

* **Main.** [Controls](../../results/work/W732/controls.json) 9.87, [named](../../results/work/W732/named.json) 5.10, [forward](../../results/work/W732/forward.json) 158.689 CPU, [reverse](../../results/work/W732/reverse.json) 194.303 CPU. `orbit.cpp` uses 65,536-start pages and 256 adjacent lanes. In each page SD precedes M. It checks modular jumps between pages, return to origin, the sum of states and sum of squares mod 2⁶⁴. Forward uses Mersenne reduction, integer inequalities and ripple addition. Reverse uses multiplier 1407677000 and direct R(2), R(3) bins, combining triples of bits by parity and majority. Extra states cover the longest trace, including across the seam. Reverse offsets read the *forward* tape at every event. The last page counts exactly 65,534 starts and ignores its padding. Both traversals include 32,768 pages. Trial division verifies p is prime. For p−1 = 2·3²·7·11·31·151·331, each prime factor q gives 16807^((p−1)/q) ≠ 1 mod p, certifying full order.
* **Matching.** `ordinal.hpp` counts seen ranks per eligible ordinal. For b complete pools of size m, the deficit is the sum over ordinals of max(0,b−count). Unseen ranks must cover this. For this single size the condition suffices, because each seen rank is eligible for at most one ordinal. In a feasible size, any eligible rank can replace the occupant of its slot, and any unseen rank can fill a hole or replace an occupant. Take the union across feasible sizes and separately sum their maximum capacities. Sharing ranks between sizes can only weaken those bounds. Python compares all visits and explicitly augments matchings, including tests with a specified rank forced into the match. On each named input the first rejection is found by binary search over prefix lengths, then both sides of the transition are checked by the Python route. Eligibility can only shrink as clocks are added.
* **Follow-ups 1–3.** [Graph](../../results/work/W732/graph.json) 9.69 elapsed including controls (0.84 and 0.28 for the two target calculations). [Thirds forward](../../results/work/W732/thirds_forward.json) 215.214 CPU and [reverse](../../results/work/W732/thirds_reverse.json) 244.649 CPU. [Reordering forward](../../results/work/W732/permute_forward.json) 170.145 CPU and [reverse](../../results/work/W732/permute_reverse.json) 211.662 CPU. `thirds.cpp` uses sector presence vs absence masks, opposite block traversals and a separate bit transpose. The reordering build of `orbit.cpp` combines within-panel masks instead of pooling visits.

## Results

The 1,036 labels agree by JSON values, CSV digits and physical triangles. The deck, draw vector and c0 agree with [W671](../../results/work/W671/deck.json). Both prefix triples and all pairwise first splits check, with no top read. Each trace uses all 82 ranks. There are 12 different rank packets, 11 different multisets of per-rank clock sets (D9 and D M0 at c3 coincide after renaming). All were scanned. F2 means c3 and F3 means c1 in receipt names. M0 leaves the tail in place after the exchange and M1 rotates it. The 12,216 visits reduce to 10,190 distinct rank-clock pairs. Repetition at a clock supplies no independent draw.

**Named stops.** All 108 settings fail. By the end 79–82 ranks are forced by the quarter bound. The first rejection by any stage takes the following number of payload clocks, counting t=0 as one. Every actual first rejection length is in the named receipt.

|Sampler|27|30|37|
|---|---:|---:|---:|
|R|25–35|29–38|33–45|
|F|25–34|28–38|31–45|

**Complete coverage.** Each R and F column gives starts rejected **at each of A=27,30,37**. Q is the minimum number of forced singletons under the quarter test, with the number of phases attaining that minimum in parentheses. Graph is Follow-up 1's certified lower bound on letters, thirds is Follow-up 2's minimum incompatible set size and reorder is Follow-up 3's minimum number of forced singletons. The three extensions are separate.

|Deck|Ranks|Start|Distinct pairs|Q (count)|R rejected|F rejected|Graph|Thirds|Reorder|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
|D9|SD|c1|851|68 (2)|2,147,483,646|2,147,483,646|66|45|45|
|D|SD|c1|843|68 (2)|2,147,483,646|2,147,483,646|64|45|44|
|D9|SD|c3|849|68 (2)|2,147,483,646|2,147,483,646|66|45|45|
|D|SD|c3|841|68 (2)|2,147,483,646|2,147,483,646|64|45|44|
|D9|M0|c3|835|68 (2)|2,147,483,646|2,147,483,646|65|45|43|
|D|M0|c3|835|68 (2)|2,147,483,646|2,147,483,646|65|45|43|
|D9|M1|c3|866|70 (8)|2,147,483,646|2,147,483,646|66|48|46|
|D|M1|c3|864|70 (26)|2,147,483,646|2,147,483,646|65|47|47|
|D9|M0|c1|837|68 (2)|2,147,483,646|2,147,483,646|65|45|43|
|D|M0|c1|837|68 (2)|2,147,483,646|2,147,483,646|65|45|43|
|D9|M1|c1|866|69 (2)|2,147,483,646|2,147,483,646|66|48|47|
|D|M1|c1|866|70 (38)|2,147,483,646|2,147,483,646|65|47|47|

Both directions agreed on **every histogram bin** and rejection count. The main screen covers 25,769,803,752 trace-start pairs, or 154,618,822,512 settings including A and sampler. None requires scalar refinement after the initial filter. Follow-ups 2 and 3 likewise reject everything before their fallbacks. For R the quarter test even characterizes local eligibility exactly here. If all draws lie on one side, size 2 works locally. Otherwise a rank confined to the middle half fits size 3. Neither guarantees legal partners. Reflecting a start by s ↦ p−s reflects its whole tape, pairing the quarter counts. It cannot change which ranks are forced. No phase was selected. There was no candidate text to read.

**Follow-up 1.** With k=3 alone every trace already gives ≥43. The reported maxima use k up to 12. One route minimizes the closed neighborhood union. The other maximizes the size of a disjoint side with no edges to k vertices. Their values add to 82 before the conversion to a bound. After cutting circular arcs at an arbitrary point the at most A wrapping ranks may be represented by universal intervals. Every other rank still lies in one linear interval, so total simultaneous load is at most 2A. Thus **27 and 30 fail on arbitrary common circular tapes too**. This cut argument alone leaves 37 open. Follow-up 2 resolves 37 on the PM tape.

**Controls.** The main tests passed all 26,568 checks around bin boundaries through size 82, plus 12,120 state pairs in 296 packets. The seven prime cycles p=5,7,11,17,31,67,257 include repeated clocks, wrap and unused ranks. Across 34,920 five-rank cases with 4,423,200 ordered books checked, all 9,972 feasible cases survived. First rejection counts were 16,580 quarter, 624 exact-bin, 4,922 membership and 964 capacity. The relaxation also let 1,858 infeasible cases through. The 48 full-length English and Finnish test packets (48,864 visits, 13,073 singleton visits, largest pool 10) passed all 192 packed checks. These are supplied-model controls, without recovery or blinding claims.

Graph checks covered all 1,099 labelled graphs on one to five vertices, 4,095 nonempty tiny tapes and 48 weighted bilingual packets. [Thirds controls](../../results/work/W732/thirds_controls.json) covered 19,683 assignments of two ranks or neither to nine positions. All 1,728 hitting every sector for both ranks alternated. Direct scalar checks agreed on 25,470 trace-start combinations and 48 bilingual directional checks. [Reordering controls](../../results/work/W732/permute_controls.json) tested 153,000 tiny partitions over 9,180 cases (2,876 feasible), 25,248 scalar window positions and 48 full-size positives. No legal plant was rejected.

During setup a synthetic two-wrap case exceeded the initial 512-clock guard. I raised it to 1,024 and reran the controls. I also corrected relative paths passed to W713's hash helper before the first named settings and removed W713's temporary import path after loading its checks to avoid a control-module name collision. These did not change the tests.

**Follow-up 4.** Both traversals reject every permitted timing with just E3, W3, W4, E4, E2, E5 and W1. Even ignoring W2 and E1 did not weaken the contradiction enough. For each trace, 4⁹−3⁹ = 242,461 relative timings at h=3 and 10⁹−9⁹ = 612,579,511 at h=9 (includes h=3). The primary run fixes the first delay at zero, allows negative relative offsets and joins all pair masks using delay differences. A prefix of spread w with r panels remaining has (h+1)ʳ + (h−w)((h+1)ʳ−hʳ) completions, by separating the case of no new minimum from each smaller possible minimum. The verifier uses absolute delays 0..h with final minimum zero and reconstructs simultaneous columns from scratch. It tests common non-neighbor counts, including the same total multiplicity at each certificate size.

|Spread|Primary / replay CPU s|Seven-panel prefixes per trace, primary / replay|Rejected by k=5, 6, 7 across 12 traces|
|---|---:|---:|---:|
|3|[1.28](../../results/work/W732/offset_3_primary.json) / [1.42](../../results/work/W732/offset_3_verify.json)|14,197 / 16,384|2,907,236 / 2,296 / 0|
|9|[379.69](../../results/work/W732/offset_9_primary.json) / [680.79](../../results/work/W732/offset_9_verify.json)|5,217,031 / 10,000,000|7,349,224,549 / 1,727,727 / 1,856|

The smaller scan projected 471 and 867 seconds, so the structured fallback was unnecessary. [Controls](../../results/work/W732/offset_controls.json) checked 8,634 delay vectors on 1,218 tiny packets and 24 positive full packets.

**Follow-up 5.** Serial order and interleaving both fail even for arbitrary fixed circular weights, covering 51,539,607,504 trace-schedule-start combinations. All 24 histograms match and every minimum is 60–63. No fallback or uncovered start. [Forward](../../results/work/W732/continuing_forward.json) 618.542 CPU seconds, [reverse](../../results/work/W732/continuing_reverse.json) 701.094. The 48 [bilingual controls](../../results/work/W732/continuing_controls.json) used 48,864 visits with 12,722 singleton draws. Another 5,148 direct comparisons checked the long seam. Clock indices were rebuilt by counting earlier events and verified by physical concatenation and ragged transposition.

**Follow-up 6.** All 1,841,023 nonempty subsets of up to four silent ranks per trace reject. Across twelve traces the totals for one, two, three and four silent ranks are 984, 39,852, 1,062,720 and 20,988,720. Every one fails already at k=5 for 37 pools, even without reserving any of the 37 for those silent ranks. [Primary](../../results/work/W732/pauses_primary.json) 88.32 CPU seconds, [replay](../../results/work/W732/pauses_verify.json) 250.62. One route advances the residual clock only on kept ranks. The other subtracts the number of earlier silent positions using a packed mask. Both update the physical rank trace throughout before applying this projection. [Controls](../../results/work/W732/pauses_controls.json) checked 2,160 tiny subsets and 96 full bilingual plants, with 16,771 skipped visits.

**Follow-up 7.** All 255 unordered two-group partitions and all 3,025 unordered three-group partitions fail on each trace. Together with Follow-up 1 this excludes up to three unrelated shared tapes, including three arbitrary PM starts, for fixed linear weights. The 3,060 two-group graph checks all failed by the smaller neighborhood bounds, as did 35,785 of 36,300 three-group checks. The remaining 515 needed the larger-set or additional vertex deletion pass. No Eye graph reached the chain fallback or a cap. A bound on an induced subgraph suffices because deleting ranks cannot increase the number of hulls already available. Direct column unions and independent panel-pair comparisons produced the same decisions. [Primary](../../results/work/W732/groups_primary.json) 89.46 CPU seconds, [verification](../../results/work/W732/groups_verify.json) 119.89.

Of [4,000 tiny group checks](../../results/work/W732/groups_controls.json) 1,246 admitted a finishing order. Direct exhaustive orders and the chain calculation agreed. The 48 full planted decision cases that reached the cap remain UNKNOWN. The separate supplied-order tests directly verified the live neighbors at every one of the 2,993 finish prefixes in both graph implementations.

**Independent checks across runs.** The [audit](../../results/work/W732/audit.json) repeated 30,816 scalar phase counts around quarter thresholds and seam windows on the full traces, including both fixed and varying orders. It checked the input pins, support sizes, reflection parity, both traversal receipts, group-free graph bounds and subset and delay totals. It took 8.87 elapsed seconds.

**Follow-up 8.** All twelve traces fail if each panel misses at most one draw. All twelve also fail if each takes at most one extra draw. In each direction there are 3,135,341,962,548,484,416 possible locations per c1 trace and 2,669,692,653,733,248,000 per c3 trace. The two traversals agreed exactly on the complete cases, including all 434,522 and 506,284 visited boxes respectively. The initial ranges split each panel into thirds. The proofs use only certain edges and subdivide as needed, with at most 15 further splits on these paths. Direct column insertion and inverse position lookup agreed. [Controls](../../results/work/W732/slips_controls.json) checked 36,396 tiny schedules (17,985 rejections) and 72 bilingual plants with 312 missed and 336 extra advances.

**Mixed directions remain UNKNOWN on all twelve traces.** The [primary](../../results/work/W732/slips_primary.json) and [verifier](../../results/work/W732/slips_verify.json) stopped at 891.47 and 890.34 CPU seconds overall, with a 10-second stopping margin inside the 900-second budget. They reached only part of D9 SD c1 in the mixed arm. The other eleven had no mixed checks. No partial negative is credited.

## Limits

The 72 main trace, sampler and alphabet cases have no unresolved phases. They assume a fixed disjoint book of all 82 ranks, the stated rank readers and timing, and deterministic selection by one draw. The extensions relax different assumptions separately. Their conclusions cannot in general be combined. More general pauses, retries, overlapping books, state-dependent intervals and arbitrary panel-specific resets remain open. Nothing here identifies an author's random generator or use of the already known opening deal. No language fit, statistical claim, new plaintext or recovery-gate credit.

## Next

* For mixed slips, precompute shifted pair masks for each range and reuse unchanged edges when subdividing. Budget about 60–90 minutes for implementation and both traversals, retaining UNKNOWN if any boxes remain.

WORK_SUMMARY id=W732 verdict=NOTHING readable=no gate=none eye_data=yes minutes=63
