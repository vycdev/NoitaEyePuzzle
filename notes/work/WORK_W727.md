# W727 — Draw until a card belongs to the requested letter (Codex worker, GPT-6, 2026-12-14 12:05:48–13:06:56 UTC)

## Result

Every requested start and delay fails for 27, 30 and 37 pools. Every original setting requires at least 81 distinct letters for 83 labels.
Even overlapping pools fail for every common delay with replacement, and through 2,147,483,151 discarded proposals with refills.
E3 and W3 alone rule out one shared partition even with separate draw rules and starts in the tested range.
At 37 pools some delays work if the partition changes between panels, but they require at least eight different partitions.
This tests fixed pools and first hits. It supplies no text and makes no claim that the published deal drove the bodies.

## Test as fixed before running

Fixed 2026-12-14 12:07:08 UTC before the screen. Only [W727](IDEA_QUEUE.md#W727--draw-until-a-card-belongs-to-the-requested-letter), the surviving shared-stream entry in batch 41. The work order supersedes the older gathering brief. All nine panels exposed. Decision only, no statistical test, delay or coloring selection, text inference, fitting or gate.

* Compare all of data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order with a reconstruction from the individual digits in data/derived/trigrams.csv. Check the 66,5 pair, the two 24/20 body openings and the deal against slots 74..82. Copy fields before the start unchanged. Reset per panel at c1 with no bar, or c3 with 5 barred. Keep c0 external.
* Replay results/work/W671/deck.json by descending swaps of slot i with R(i+1) from i=82. From 234899046 advance by 16807 modulo p=2147483647 before each draw, R(n)=floor(((n−1)s+floor(p/2))/p). Use B=D9 after 9 draws (1465118639), D after 82 (278659395), D after 83 (1914101305). Draw B[R(83)] with replacement, or swap-pop at R(size) from a copy of B through R(1), restoring B only when empty. Use one fixed rule throughout. Compare delay zero separately with each common discard 1..65535 raw proposals, keeping a partial pack. Three stops × two laws × two frames × 65536 delays × A in 27,30,37 gives 2,359,296 decisions before aliases.
* Partition all 83 labels into A nonempty pools. Consume through the first member of the requested pool other than the barred preceding glyph. For each panel track the first hit of each required output. A barred output fails. Over 4096 proposals for any hit is UNKNOWN. Join each output by an undirected edge to every distinct intervening proposal other than the bar. Union over the packet. Cache suffixes by first hit, recomputing the initial constraints. Record graph multiplicity and bounds without choosing any start. For the exact stops also report early contradiction diagnostics, distinguishing a sufficient prefix from a first impossible prefix.
* Prove impossibility by a clique larger than A or exhaustive saturation-degree branching. Cap at 2,000,000 branches per distinct graph and 1200 CPU seconds per traversal. Verify every negative using an independently stepped tape and graph and a check of every clique or branch cover. A validated contradiction rejects that cell for every partition and every request sequence. A valid completion proves feasibility only. Any unfinished case, broken control or disagreement stays UNKNOWN.
* Before Eye decisions check exhaustive tiny tapes against all partitions including unused vertices, barred retries and impossible repetitions. Exercise branch-only negatives, threshold waits and delayed starts with the same first hit and different initial constraints. Use Random(727) and the two batch Kalevala reference texts, NFC uppercase and runs outside A–Z (also ÅÄÖ for Finnish) replaced by one space, ends trimmed. Plant both languages across the stop, proposal and frame menu with legal singleton requests, repeated letters, forbidden retries, partial packs, refills and unequal local skips. Require exact replay and agreement with known pool constraints. Test controls with supplied keys only.

Targeted terms in notes/IDEAS.md and data/research-map.json included first hit, draw until, rejection sampling, conflict graph, pool partition, swap-pop, Park–Miller and the seed. Step 821 concerns mod-101 first returns, the depth-one recency census has different pool semantics and the earlier XGAK generator constructs tables. [W682 A/D](WORK_W682.md) tests skip ranks. [W704](WORK_W704.md) gives each pool a private visit clock. [W688](WORK_W688.md) supplies the removal precedent. Here one common stream can consume arbitrarily many wrong-pool proposals. I found no exact prior test.

### Follow-up A — remove the delay bound for replacement

Fixed 2026-12-14 12:12:55 UTC after the first D9 misses while the primary screen continues.

Use the six panels W2 E3 W3 E4 W4 E5 only. All emit 49 at c3. For any common reset at c3 the first hit of 49 must coincide. A c1 reset forces identical hits of 66 and 5 first, so that conclusion still holds. Drop every constraint through that common 49. Pretend the preceding stream is free. For each of B=D9,D with replacement, test **every** possible state of that hit, regardless of earlier calls or continuation stop. For a stronger diagnostic, tally missing undirected edges in the six-panel graph after each such hit. With m missing edges there is always a clique of size at least 83−m (delete an endpoint per missing edge). If necessary also build explicit cliques greedily. A bound above 37 throughout rejects the full menu of A for all delays on that chart. Any loose bound is inconclusive.

Check complete order of 16807 and every raw slot count, include cycle wrap, use two independent stream generators, interval queries versus direct consumption, and compare aggregates including graph fingerprints. Verify on short periodic tapes against the Python oracle, supplied bilingual streams, forced rejections, end-crossing anchors and adjacent roots with diverging and coalescing paths. Keep 4096 wait and 1200 CPU second traversal caps. No phase selection, key, statistical interpretation or gate. Exact-stop results and the 65535-delay counts continue to use all panels and all initial conflicts.

### Follow-up B — the same long horizon with refilling packs

Fixed 2026-12-14 12:16:32 UTC while A runs. For each of the three swap-pop tapes, check every 49 in the first p−1 proposals as an anchor using A's two implementations and six panels. Continue through later packs without wrap at that cutoff. This includes every common delay d with 0 ≤ d ≤ p−1−3×165 at either start, since any desired card arrives in at most 165 proposals and at most three hits lead to c3. Verify pack counts and the initial generator cycle. Compare every aggregate. Same bound, decision rule and caps. The pack boundary shifts relative to the generator cycle because gcd(83,p−1)=1, so this is not exhaustive over all possible refill states.

### Follow-up C — let the panels start at different positions

Fixed 2026-12-14 12:17:43 UTC before any independent-start test.

Remove the common-delay assumption. Keep one stop and one law per packet. Allow independent choices of c1 or c3 and delay 0..65535 at each of the nine resets. Relax further by throwing away all constraints through each panel's c3 hit. For each tape allow every occurrence of the required c3 label in the first 65535 + 3×4096 proposals. Validate the wait bound including the initial draws so that this covers both starts. Use the same assignment across panels. No common trajectory is required, even for identical openings.

For efficiency partition each panel's possible roots by the endpoint reached 24 further emissions on. At each group take only edges forced at every member. This can only weaken the constraint. Cross the groups starting with the longest panels, pruning as soon as the union rules out 37 colors. Two sufficient tests are a 38-clique or fewer than 55 missing edges (37 nonempty pools need at least nine triples and 28 pairs in the minimum-pair allocation). Independently reconstruct the groups and check the whole product by a second traversal, with alternate safe bounds as needed. Allow refinement to single roots for inconclusive blocks. Require a verified proof covering every tuple for exclusion. Count represented tuples exactly. A cap, disagreement or surviving relaxed choice is UNKNOWN for that tape. Use 1200 CPU seconds per traversal. Check tiny products exhaustively and inject known legal English and Finnish packets with unequal starts. No return of individual delays, partitions or texts.

### Follow-up D — locate the first impossible prefix

Fixed 2026-12-14 12:23:01 UTC after the full primary misses. At delay zero, determine the first simultaneous payload horizon h for which the prefix of length h in each panel has no A-coloring. Use monotonicity and the primary sufficient clique horizons. Check both the final no certificate and its immediate predecessor. Two independent graph constructions, with every no verified as before. Require any yes to pass both an inequality count and a second decision check. Return no assignment or letter names. Preserve a bracket on any cap. Repeat the two-million-branch limit per distinct graph across widths, and the 1200 CPU second traversal cap. Control with finite exhaustive prefix counts and all earlier branch-cover fault checks. This locates the contradiction. Compatible prefixes carry no language evidence.

### Follow-up E — can a different draw rule per panel or a carried cursor rescue the pools?

Fixed 2026-12-14 12:27:53 UTC after the shorter two-panel proof in C.

Test all 36 unordered panel pairs. Independently allow either proposal law, any of the three stops and any required c3 hit within the first **200,000 proposals** per panel. Include all initial pack phases reached from the prescribed fresh start. Disregard everything through the hit and retain only the common partition. For replacement the D-after-singleton stream is a one-position shift, so include the extra terminal proposal in D instead of counting the overlap twice. Use C's 24-step endpoint groups. Reject a pair if every product has a verified clique of at least 38 in the forced graph union. Check by two independent input passes with different greedy clique orders, optional larger clique search for the undecided products and witnesses checked edge by edge or by adjacency intersections. Leave unproved products inconclusive. Record counts only. No ranking or selection. Apply the same wait and CPU caps. Use planted same-key cross-law pairs as positives, and tiny pairs with exhaustive color checks.

As a corollary test carrying the generator and partial pack uninterrupted across complete panels, in **any permutation** of the nine panels, per-panel choice of c1/c3 bars as before. One common tape and an initial delay of 0..65535. Compute the latest forced c3 and end cursors over all orders and framings by subset recursion from the last allowed delay (first hits are monotone). Check independently with a bound obtained from appending panels using chronological draws. The mixed-pair exclusion transfers to that law only if the necessary anchors are covered. No interleaving within a panel. A surviving order or group proves nothing about plaintext.

### Follow-up F — how much does the common partition matter?

Fixed 2026-12-14 12:30:04 UTC after the E3/W3 finding, before individual-panel decisions.

Give each panel its **own arbitrary partition**, retaining the primary generator, bar and common delay. Count how many delays survive the nine separate feasibility tests, with delay zero separate. Also count individual panel decisions, to distinguish a single-panel obstruction from incompatibility across panels. No delay, partition, spelling or plaintext output. Even a yes would say only that the relaxed rule could emit the observed labels.

Use the same 12 stop/law/frame cells and the same three widths. When consecutive delays first hit the same label occurrence their suffixes are identical. As the delay increases the first gap can only lose edges. A yes extends right to the end of that interval, a no left to the start. Use these implications to count ranges. Verify both interval membership and edge nesting with independent chronological steps and indexed occurrences. Require a checked clique or complete verified saturation-degree branch tree for every no, and verify all inequalities and the chronological emission path in memory for every yes. Test all partitions of tiny decks against the range counts, planted unequal pools and deliberate proof faults. Respect 4096 waits, two million branch nodes per distinct graph, 1200 CPU seconds per traversal. Keep separate upper and lower counts if any case remains open and do not infer language from feasibility.

### Follow-up G — can any pair still share a table?

Fixed 2026-12-14 12:34:20 UTC after the first E pass left 61,176 group products unproved and F admitted 37 private pools at some delays.

For all 36 pairs use the same mixed menu as E. On any group product without E's clique, try the exact 37-color decision on its forced edges. If those alone permit a coloring, split to the individual c3 hits in that product, testing their actual post-hit graphs. Check every negative and replay feasible post-hit outputs internally, keeping no witness. As before missing prefix constraints make even a yes inconclusive for the full encoder. Check the expanded counts by two independent graph passes, exhaust tiny mixed products, plant shared-pool and different-pool controls. Keep the 4096 wait, two million branches per graph and 1200 CPU second traversal caps. If all pairs are excluded, then any private-pool survivor in F needs nine distinct tables. Otherwise check the original common delay and complete prefix constraints on the remaining pairs at F's surviving settings, without selecting a survivor. Report counts and scope only.

Independently verify F's panel and joint counts by using a second search/interval implementation that traverses first hits in reverse and checks all changes of the first edge set. Require equality of every aggregate. Keep the same caps and rules.

### Follow-up H — permit completely overlapping pools

Fixed 2026-12-14 12:40:04 UTC after the partition and private-table results, before the overlapping-pool test.

Keep the draw and retry mechanism but let every requested letter have an arbitrary nonempty set of labels. A card may spell several letters and repeated emissions of the same card may use different letters. First hits remain forced. Replace the label graph by a graph on emission events (output x, unbarred skip set S). Events (x,S) and (y,T) conflict when y belongs to S or x belongs to T. Test for a clique of 38, a sufficient contradiction even for overlapping sets. An unsuccessful clique search is inconclusive.

Use the six-panel common c3 hit of 49 as in A. Test the first 65535+3×4096 proposals of all six tapes, covering both starts and every primary delay. Then check all replacement phases (D9 and D) within the same 1200 CPU second limit per traversal. Omit every constraint through that hit. Use large skip sets first, mark the selected outputs incompatible with each still possible label, and check every clique against actual skips. Independently traverse via chronological steps versus indexed occurrences. Require no uncovered roots for a complete negative, stop credit at the range verified by both. Check small finite overlapping pools against every assignment, deliberately overlapping supplied-key bilingual plants, and periodic and block-boundary cases against an independent oracle. Keep caps, no pool assignment or start returned. No claim about changing pools.

### Follow-up I — overlapping pools through the refill horizon

Fixed 2026-12-14 12:42:45 UTC after the six short H checks, while its long replacement scans are in progress. Test H's stronger allowance for every c3 anchor in B's whole p−1 proposal horizon for each refill continuation. Require the same independently checked 38-event contradictions throughout, without counting the short run again as new coverage. A loose bound, cap or disagreement leaves that scope open. Use the same two traversals and per-traversal caps. This tests whether allowing overlap can exploit a later pack state.

## What was run

Python 3.9.6 with bytecode disabled, standard library and Apple clang++ 21, C++17 -O3, at most two single-threaded CPU jobs. From the repository root use the following commands. Compiler scratch and native executables stay under generated/work_W727. No downloads or installations.

```sh
python3 -B scripts/work/W727/controls.py
python3 -B scripts/work/W727/primary.py
for mode in controls replace pack
do
  for scan in indexed direct
  do
    python3 -B scripts/work/W727/orbit.py "$scan" "$mode"
  done
done
python3 -B scripts/work/W727/check_orbit.py
python3 -B scripts/work/W727/independent.py first
python3 -B scripts/work/W727/independent.py second
python3 -B scripts/work/W727/check_product.py
python3 -B scripts/work/W727/prefix.py
for scan in first second
do
  python3 -B scripts/work/W727/pairs.py "$scan"
done
python3 -B scripts/work/W727/separate.py
python3 -B scripts/work/W727/separate.py reverse
for scan in first second
do
  python3 -B scripts/work/W727/mixed.py "$scan"
  python3 -B scripts/work/W727/common.py "$scan"
done
for mode in controls short replace pack
do
  for scan in indexed direct
  do
    python3 -B scripts/work/W727/overlap.py "$scan" "$mode"
  done
done
python3 -B scripts/work/W727/verify.py
```

All script names below are in scripts/work/W727. Receipts are in results/work/W727.

### Why the graph decides the original question

Suppose a legal request emits x. Its pool must be the one containing x. With the preceding label fixed and different from x, no earlier x on this event can be passed over. That would already have satisfied the same request. By induction the tape position after every emission is forced. All other unbarred proposals consumed before it must belong to other pools. These are precisely the conflict edges. There is no edge for a rejected occurrence of the preceding label, which could legally share the pool.

Conversely, from a proper coloring request the color of each prescribed output. On every step, earlier proposals are barred or have another color. The forced hit is legal, so induction gives the exact output and cursor. This includes singleton requests. Repeating a barred singleton could never produce a hit. For any coloring with fewer than A colors, split nonsingleton classes until exactly A are present, possible since A ≤ 83. Splitting preserves every inequality. Unused labels are vertices too, including any that occur only among skipped proposals. This proves equivalence for all completed paths with no barred output. Unresolved waits never enter the proof.

### Implementation

* model.py uses W682/bounds.py's one-based occurrence lists and a table of interval unions. primary.py groups delays by the tuple of first hits. A group runs through the discard just before the earliest such hit. For every discard within it the first gaps are recomputed. The second pass uses W682/scalar.py's jumped states and card positions, direct chronological consumption, and a backward extension of the first gaps. Both compare full symmetric graphs for all 786,432 packet settings. This adapts the ordered-hit ideas from W682/support.cpp and threads.cpp to actual skipped labels. Counting distinct skips alone would lose the edges.
* The clique routine deletes a vertex of largest missing degree until complete. Each negative is checked against the second graph. When necessary the solver fixes distinct names on the seed clique and branches on a maximum-saturation vertex, trying every legal existing color and at most one new one by symmetry. A separate verifier reads the preorder vertex list and reconstructs every required branch using color classes. The primary full-packet run needed no such branches on Eye data.
* For A and B, orbit.cpp uses 262144-position blocks in increasing root order with occurrence bitsets and interval unions, or 196608-position blocks in decreasing root order with direct forward steps inside each path. The second build uses the Schrage form of the generator and floating-point rounding. No ties are possible, and the distance to the nearest half-integer is at least 1/(2p), greater than roundoff. Both replace the incoming skip mask even when an endpoint has rejoined a cached path. Any insufficient overlap aborts the scan. Count each unordered missing edge once from opposite triangle directions. Check both the sum and XOR of 64-bit fingerprints of root positions and directed rows, the full histogram of missing-edge counts and all 83 frequencies. Checksums are diagnostics. The proof uses the complete traversals.
* The order check in orbit.py factors p−1 and checks 16807 raised to (p−1)/q differs from one modulo p for every prime divisor q, as in W682/cycle.py. It checks primality, the full power, cycle closure in generation, and exact counts from the boundaries of rounded slots. Prefixes through the wrap enter the same first-hit calculation.
* For C and E the input to each product traversal keeps the intersection of conflicts at a common later endpoint, including forced earlier edges. C uses 54 words of missing-edge bits versus rows of higher non-neighbors. The first implementation can delete the smaller endpoint of every missing pair. The other greedily builds a clique. A partition into 37 groups minimizes within-group pairs when sizes differ by at most one, by moving a member from the larger to the smaller group. The resulting 28 pairs and nine triples need 55 missing edges. This additional bound need only be sufficient.
* D steps down from the first sufficient clique horizon. Feasibility is monotone under prefix truncation. Negative decisions use the same branch verifier as the primary controls. Positive checks use an independent class-based traversal and explicit inequalities. E's order bound works because appending a panel is a nondecreasing function of the entering cursor. Keep only the largest end cursor for each completed subset. From each subset appending any remaining panel at either framing gives the latest possible c3 hit under that choice.
* F and G use independent implementations with per-vertex forbidden colors versus explicit color classes. F counts feasible portions of nested first gaps by interval bisection. The reverse pass inserts a proposal at a time, carrying a yes only while the added edges respect its witness. Each new witness checks edge inequalities and exact emission. Any deficit of nonempty classes can be filled by splitting, as proved above. G contracts a group of c3 hits only if the shared edges certify a negative. Otherwise it checks each concrete post-hit graph pair. common.cpp restores the initial conflicts and counts pair compatibility inside the private-feasible intervals. No assignment, text, delay or list of surviving positions is saved.
* H and I use overlap.h with orbit.cpp. Keep an actual event with largest skip set for each label, breaking ties by first encounter in panel and event order. This subset suffices for a lower bound. Try these events by decreasing skip count, then by label. If that misses, iteratively drop the vertex missing the most edges. For each selected event, every later output outside its skip set must have skipped the selected output. Check this directly. Counts stop at 38. A smaller result would only be a lower bound.

## Results

### Controls and primary results

Both input routes give 1,036 labels. Slots 74..82 give **50 80 36 76 63 34 27 77 33**. All three continuations match, including the final size-one advance. The W671 truncation control differs on 15 swap indices and puts 51 in place of 50. All panels have 66,5. E1 W1 E2 share exactly 24 body glyphs, E4 W4 E5 exactly 20. Payload sizes are 1,027 at c1 and 1,009 at c3.

controls.json records 364 finite tapes, 56,784 target words and 283,920 partition checks. An additional two-panel case has the same hits but a different initial edge and a fourth unused card, checked on 30 partition/start combinations. Both implementations distinguish waits of 4,096 and 4,097. Among 5,418 small graph decisions, 34 negatives needed branches, with 102 broken proofs rejected. The bilingual plants use the two named Kalevala books and 48 nine-panel packets. All 48,864 emissions replay, including 4,244 singleton requests, 1,522 consecutive equal requests, 632 barred same-pool retries and 7,860 events crossing a refill. The first two panels have 4,572 unequal local skip counts across the plants. One development assertion expected a natural retry in every packet. An English packet had none. I kept all texts and added a forced two-request retry per key before running the screen.

**Exact stops.** R means replacement, P means refilling by swap-pop. Stop numbers are shuffle draws. Each row fails all three pool counts. The last three columns give the first impossible number of payload glyphs per panel, including the start. The immediately shorter horizons pass the decision check. No language interpretation applies.

| Stop | Law | Start | Edges | Clique | 27 | 30 | 37 |
|---:|:---:|:---:|---:|---:|---:|---:|---:|
| 9 | R | c1 | 3402 | 82 | 21 | 23 | 26 |
| 9 | R | c3 | 3402 | 82 | 19 | 22 | 25 |
| 9 | P | c1 | 3403 | 83 | 21 | 22 | 27 |
| 9 | P | c3 | 3403 | 83 | 16 | 20 | 24 |
| 82 | R | c1 | 3403 | 83 | 22 | 23 | 27 |
| 82 | R | c3 | 3403 | 83 | 20 | 21 | 27 |
| 82 | P | c1 | 3403 | 83 | 21 | 23 | 27 |
| 82 | P | c3 | 3403 | 83 | 19 | 21 | 25 |
| 83 | R | c1 | 3403 | 83 | 22 | 23 | 27 |
| 83 | R | c3 | 3403 | 83 | 20 | 21 | 27 |
| 83 | P | c1 | 3403 | 83 | 20 | 22 | 26 |
| 83 | P | c3 | 3403 | 83 | 17 | 20 | 24 |

D's prefix.json covers 75 distinct graphs and 94 decisions, 22 branch-certified negatives with 1,754 cover nodes. The maximum combined search count on one graph is 1,432. The prefix controls compare 4,608 decisions with exhaustive colorings. This is why the exact horizons can precede the sufficient clique certificates in primary.json.

**Positive delays.** Each row of the next table excludes **65,535 of 65,535 at each of 27, 30 and 37**, with zero unresolved. The columns count delays by certified clique size, distinct final graphs within the row and maximum wait including delay zero. Each primary graph has at most two missing pairs. These clique sizes also give the exact chromatic numbers. Two disjoint missing pairs save two colors, two incident missing pairs save only one. The greedy rule removes the common endpoint in that latter case.

| Stop | Law | Start | 81 | 82 | 83 | Graphs | Wait |
|---:|:---:|:---:|---:|---:|---:|---:|---:|
| 9 | R | c1 | 636 | 7414 | 57485 | 17 | 1321 |
| 9 | R | c3 | 549 | 7125 | 57861 | 18 | 1321 |
| 9 | P | c1 | 66 | 7424 | 58045 | 29 | 163 |
| 9 | P | c3 | 37 | 7095 | 58403 | 35 | 164 |
| 82 | R | c1 | 0 | 4441 | 61094 | 16 | 1326 |
| 82 | R | c3 | 88 | 4973 | 60474 | 23 | 1326 |
| 82 | P | c1 | 0 | 8578 | 56957 | 28 | 163 |
| 82 | P | c3 | 0 | 8259 | 57276 | 38 | 163 |
| 83 | R | c1 | 0 | 4441 | 61094 | 16 | 1326 |
| 83 | R | c3 | 88 | 4973 | 60474 | 23 | 1326 |
| 83 | P | c1 | 0 | 5125 | 60410 | 22 | 164 |
| 83 | P | c3 | 0 | 5041 | 60494 | 29 | 165 |

Across rows, 1,464 / 74,889 / 710,067 positive delays have clique size 81 / 82 / 83. Five of the 14,251 first-hit intervals including zero contain more than one graph, all at D9 R c3. For R, stop 83 with d discards gives stop 82 with d+1, an overlap of 65,535 inputs per frame across the combined zero and positive menu. Removing those aliases leaves 655,362 packet settings before graph coincidences. This identity does not hold for P, since the partial pack also matters.

### Follow-ups A and B — the six-panel bound

For the common reset, no choice of the earlier labels' pools could make the six 49s hit at different times. Giving away the entire prefix through that hit still yields the following bounds. There are 3,403 unordered pairs. The maximum missing count is over every possible anchor in the indicated scan. Subtracting that maximum from 83 suffices everywhere. No fallback or cap was needed.

| Law | Stop | Tested 49 hits | Most missing pairs | Pools needed, at least | Largest gap |
|---|---:|---:|---:|---:|---:|
| R | 9 | 26,188,825 | 18 | 65 | 2,752 |
| R | 82 or 83 | 26,188,825 | 16 | 67 | 2,752 |
| P | 9 | 25,873,297 | 18 | 65 | 165 |
| P | 82 | 25,873,297 | 16 | 67 | 165 |
| P | 83 | 25,873,297 | 17 | 66 | 165 |

Both traversals agree. For R this exhausts all nonzero generator states. For P the latest possible c3 anchor is at most 495 proposals after the discard, since every label occurs once per pack. Thus 0 through **2,147,483,151** discards are covered at all three stops. Counts do not get added to primary coverage. The controls compare 452 periodic tapes/word sets and 12 planted bilingual runs across 45,374 anchors, including block boundaries. See check_{indexed,direct}.json, replace_{indexed,direct}.json and pack_{indexed,direct}.json.

### Follow-ups C and E — independent starts and carry

* C covers 3,510,561,759,599,666,777,305,024,616 nominal tuples of individual c3 hits across the six tapes, including aliases. Zero open. The first traversal certifies all using at most E3, W3, W4 and E4. The replay needs only E3 and W3. A separate Python check verifies those two-panel cuts. Both full passes agree on every group input digest and on total counts. Controls cover 150 tiny products with 4,050 weighted tuples and 12 unequal-start plants. The two sufficient tests leave respectively 1,752 and 1,762 tiny tuples open, with every cut verified by the finite oracle. See product_{first,second,check}.json.
* E allows unrelated tapes up to proposal 200,000. The five lists after merging the D replacement shift yield 11,995 c3 anchors per panel starting with 48 and 12,078 per panel starting with 49. Among 238,722,110 grouped products across 36 pairs, all but 61,176 have a checked 38-clique from this test. Nine whole pairs are excluded including E3/W3. Controls include 200 small pairs, six cross-law plants and 7,680 exhaustive short carry schedules. Both passes agree on all 512 subset ends per tape. The latest c3 positions for 9R, 9P, 82R, 82P, 83R, 83P are 150271, 114694, 151427, 114324, 151426, 114785. This also excludes an uninterrupted cursor for **every** whole-panel order, with up to 65,535 initial discards and independent c1/c3 framing, under any single tested law and stop. See pairs_{first,second}.json.

### Follow-ups F and G — changing the partition

At delay zero, separate partitions still fail in all 36 cells. For delays 1..65535 they fail everywhere at 27 and 30 pools. At 37 pools the following counts are feasible. The pair columns require simultaneous individual feasibility and use the full earlier constraints. A dash means no pair, even allowing all other panels separate partitions.

| Stop | Law | c1 private | c1 can share | c3 private | c3 can share |
|---:|:---:|---:|---|---:|---|
| 9 | R | 10,817 | — | 17,758 | 71 E1/W1 |
| 9 | P | 10,637 | — | 15,474 | 153 E1/W1 |
| 82 | R | 12,925 | — | 18,062 | — |
| 82 | P | 9,594 | 6 E1/W1 | 12,639 | 72 E1/W1 |
| 83 | R | 12,925 | — | 18,062 | — |
| 83 | P | 11,303 | — | 15,205 | 89 E1/E2 |

There is at most one possible sharing pair per row and frame. Before removing aliases, **165,010** settings need nine partitions and **391** need exactly eight. A feasible pair and seven individually feasible panels suffice because the latter can choose their partitions independently. Any further saving would require another feasible pair. This measures the cost of dropping the common-partition assumption.

For the much looser E inputs, G checks the 61,176 unresolved group products by exact decisions. The implementation uses a fresh clique pass over the full product and verifies all negative cuts. Only 10,106 products require expansion to 560,112 concrete pairs. Of **5,227,572,315** concrete pairs covered including cuts, 3,973 are compatible after the c3 hit. E1/W1 has 3,351, E1/E2 one, E1/W2 248, W1/W2 361, W1/E5 four and W2/E5 eight. The other 30 panel pairs are excluded. Mixed feasibility omits the earlier constraints and cannot establish a full message path.

Two passes agree on every F count, all 36 G pair totals and the conditional full-prefix table. F's 7,077,888 panel/delay checks per width use 85,497 first-hit intervals. The first pass checks 22,460 exhausted trees and 83,117 positive decisions. Its peak is 9,827 branches per graph, the reverse pass peaks at 7,598. Neither caps. Controls include 140 finite packets with 36,120 individual and joint decisions, three damaged proof checks, four private-pool plants, 1,152 small anchor pairs, two shared-key cross-law plants, a triangle that needs separate pools and 144 conditional count controls. See separate.json, reverse.json, mixed_{first,second}.json and common_{first,second}.json.

### Follow-ups H and I — labels may spell more than one letter

Overlaps break the original label proof. For example, on proposals 0 1 0 2 0 2 1 with no initial bar, requesting pools {1,2}, {1,2}, {0,1}, {0,1} emits 1 2 0 1. The first 1 skips 0, the 2 skips 0 and the last 1 skips 2. That is a triangle of label conflicts, yet two overlapping pools suffice.

The event test still applies. If x's event skips y unbarred, the same request set cannot serve both that event and an event emitting y. A collection of 38 pairwise incompatible events therefore requires at least 38 request sets, even if a glyph can be produced by many different letters. It need not be possible to decode the chosen letter uniquely.

Both short passes certify 38 events at all 940, 938, 958, 937, 958 and 938 anchors respectively in 9R, 9P, 82R, 82P, 83R and 83P. The full R passes agree on **26,188,825 of 26,188,825** contradictions on each deck with arbitrary common phase. For P the two long passes also agree at **25,873,297 of 25,873,297** anchors per stop. Thus even overlapping pools fail over the same common-delay ranges as A and B. These are lower bounds, with no attempt to maximize the clique.

The event oracle compares 381,024 forward requests and 26,244 target words on finite ternary tapes, then 450 periodic cases, four overlapping bilingual plants and 3,190 roots in the block-boundary test. A development type error in the Python oracle's skip-set count was corrected before the Eye scans. The distinguishing control above uses seven proposals so four hits can have three skips. See overlap_check_{indexed,direct}.json and overlap_{short,replace,pack}_{indexed,direct}.json.

### Runtime and verification

Times are seconds. The paired columns show indexed and replay traversal times where available. CPU refers to process time. Elapsed includes the driver unless labeled native. Jobs ran concurrently only in pairs, so adding durations does not give wall time.

| Test and scripts | Measure | First | Replay |
|---|---|---:|---:|
| controls.py | CPU | 6.19 | together |
| primary.py | elapsed | 151.54 | together |
| A, orbit.py replace | native CPU | 171.62 | 355.19 |
| B, orbit.py pack | native CPU | 356.84 | 705.98 |
| C, independent.py and join.cpp | elapsed | 45.86 | 81.42 |
| C, check_product.py | CPU | 43.95 | additional |
| D, prefix.py | CPU | 3.06 | together |
| E, pairs.py and pairs.cpp | elapsed | 158.09 | 245.10 |
| F, separate.py with separate.cpp or reverse.cpp | elapsed | 10.00 | 22.38 |
| G, mixed.py and mixed.cpp | elapsed | 96.19 | 110.34 |
| G, common.py and common.cpp | elapsed | 6.95 | 11.79 |
| H, overlap.py short | native CPU | 0.035 | 0.055 |
| H, overlap.py replace | native CPU | 268.87 | 520.20 |
| I, overlap.py pack | native CPU | 593.47 | 963.82 |

verify.py reconciles the receipts. No primary or extended traversal timed out. The 28 result files total 216,060 bytes, largest 33,462. The staged budget check had no staged files, so sizes were also checked directly. Temporary binaries were removed. The scripts rebuild them locally.

## Limits

These are deterministic existence tests on exposed data. There is no statistical ranking. No delay or coloring was selected and there was no literal output to read. No fitted recovery, gate run or decryption claim. The observed deal is only a control.

The long scans require a common reset. They do not exhaust the full combined refill and generator cycle. The separate-start and whole-panel carry extensions assume disjoint fixed pools and have their own finite bounds. Changing pool membership during a message, reordering or returning rejected cards, interleaving panels mid-message and other proposal generators remain open. Private-table feasibility assumes arbitrary requests and gives no evidence that the author used any of these rules.

## Next

One direct remaining variant is to restore the full pack after each **accepted** request while carrying the RNG state. Each next hit would then be forced within 83 proposals but the later tape would depend on all earlier stops. Estimated cost 20–35 minutes for the original delay range with independent replay.

WORK_SUMMARY id=W727 verdict=NOTHING readable=no gate=none eye_data=yes minutes=61
