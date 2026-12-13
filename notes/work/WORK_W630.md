# W630 — Route ragged columns by the lengths of their neighbors (Codex worker, GPT-6, 2026-12-13T21:34:47Z–2026-12-13T22:35:33Z UTC)

## Result

I tested 48 neighbor-sorted readouts against 24 index controls. None yielded sustained English or Finnish.
The longest ordinary run came from index order and 187 of 199 shuffled packets equaled or beat it.
At every common width, the proposed orders fail even with arbitrary fixed glyph numbering, any shared set of 45 source ranks and any shared affine combination of the two shifts.
With arbitrary column order, glyph numbering and any shared affine combination of both shifts, a circular 30-rank source interval fails at every width. A 45-rank interval fails at the six requested widths.
These bounds allow no exception symbols outside the stated set. They do not exclude general transposition or a position-dependent alphabet.

## Test as fixed before running

Fixed 2026-12-13T21:35:48Z. Batch 30 E, K and L. Cross-check data/derived/messages.json rows with scripts/corpus.py and independent physical reads and data/derived/trigrams.csv. Use E1 W1 E2 W2 E3 W3 E4 W4 E5, ascending body-value ranks, W060 ALPHABET, mod 83. Restore raw c0 and body marker 66 unchanged. Reset per payload. Zero-based half-open spans. No held-out claim or fitted key.

Encrypt row-major plaintext at widths 5,6,11,15,22,33. Use cyclic column heights, d = current minus left or right minus left. Sort stably on d or −d, reversing only columns with original d < 0 (others top down). Compare index order at each width/d definition. Add column height or running sum of visited heights including current, constant within column. This gives 48 routes plus 24 controls. Invert all, independently rebuild routes and re-encrypt, check permutations for every remainder with 0 through 3 full rows, K plants from runos I–IX in each language, rank sweeps and one-wire changes on every payload position. Failed controls block inference.

Read all distinct Eye outputs and strongest null in full. Score longest within-panel run of W060 ranks 0–29 (uppercase letters and space), also describe including lowercase. One primary maximum across all 72 vs 199 independent N maxima, inclusive plus-one upper p ≤ .05. N shuffles each payload uniformly rejecting doubles including 66 join, Python Random seeded by big-endian SHA256(W630|N|i), i=1..199. Ties first in declared width, difference, ascending/descending/index, height/cumulative, panel, offset order and earliest replicate. Require coherent sustained clauses on two panels continuing on a third, exact replay and no comparable readable null as well as significance. Attribute to routing only if strictly beating paired index run. Otherwise no lead in this literal menu.

GATHER_2156 F2156-8 concerns another puzzle’s numeric answer and specifies no cipher. Targeted IDEAS and research-map searches found I2147-3 (shifted copies on one cycle), adfgx-direction-stream (coordinate packing), no exact difference-sort plus height test. W020/W035 concern route recovery and W159 tests title orders with tags. Here the ragged shape alone specifies order, direction and arithmetic.

### Follow-up 1 — opening-preserving control and independent score replay

Fixed 2026-12-13T21:37:23Z after the primary scores. Rebuild all 199 N packets, decode by addressing from the source side and recount by counters instead of regex. Require all maxima, settings and actual strings to match. Repeat the same menu on 199 prefix-preserving shuffles P (same RNG convention with P, keep body [0,24), shuffle suffix rejecting doubles including join). Compare maximum, read strongest P. Descriptive sensitivity only. Count strict paired wins/ties/losses and distinguish genuine route changes from equal panels.

### Follow-up 2 — any column order and any within-column routing

Fixed 2026-12-13T21:38:39Z. For each width 1 through 135 (larger widths add empty columns), allow any order independently per panel and arbitrary permutations inside columns. Give each column either its own height H, its inclusive running height C, or independent choice H/C, as additive shift. Compute exact minimum count outside ordinary ranks 0–29 and outside all 45 W060 letters/spaces, and smallest feasible initial segment [0,k) for each law. Compare an even looser bound giving each column any independent constant mod 83 and a circular 30-rank or 45-rank source interval. Only report necessary counts and span, no key or text recovery. Use shortest paths over counts of long and short columns and independent backwards recurrence with brute-force small checks, including positive plants. Positive cost rules out entirely in-set payloads in that family. Zero cost only means inconclusive. Compare common width with even panel-specific widths. No language or statistical inference.

### Follow-up 3 — remove the ascending chart assumption

Fixed 2026-12-13T21:40:42Z. Keep payload framing. Quantify over all shared bijections from observed glyphs to ranks, even allowing 66 to move in that chart. For every common width 1..135, either sign of arithmetic (one common sign), any order and arbitrary within-column permutations, bound forced exceptions for H, C and column-wise choice. Test the same ordinary 30 and full 45 letters/spaces. At each wire position take the union of possible shifts over legal segmentations, ignore dependencies between positions. For each glyph/rank pair count occurrences outside its union of shifted source sets. Lower-bound any bijection cost by feasible assignment dual prices only, never choose a chart. Verify prices and allowed sets independently. Positive means a proved inconsistency with entirely in-set text, zero is unresolved. Use supplied-chart plants to test no false exclusion.

### Follow-up 4 — arbitrary plaintext alphabet on the printed chart

Fixed 2026-12-13T21:42:29Z. Keep ascending ciphertext ranks and positive shift, now allow any fixed subset of mod-83 plaintext ranks, even scattered, and any order per panel at each common width 1..135. For H, C and column-wise choice, derive lower bounds on the number of ranks required. First test which individual omissions are impossible by segmentation reachability. Then for each 12-rank cyclic window compute the minimum number of ranks needed in it, granting all outside ranks free. Sum over 83 starts and divide by 12, rounding up. A lower bound above 30 or 45 excludes any palette that small. Smaller bounds do not establish feasibility. Check by independent explicit enumeration on tiny examples, known-text plants, and direct threshold rechecks. No assignment of letters or key recovery.

### Follow-up 5 — enforce overlap between palette windows

Fixed 2026-12-13T21:44:03Z while the first window scan was running. Independently recompute the 12-rank minima by propagating inclusion-minimal sets backwards rather than testing all permitted masks. Test both membership and minimality for local sets. Strengthen the lower bound by making consecutive windows agree on their 11 common bits. For each of 83 possible cuts compute minimum weight along the resulting 83-rank linear chain, ignoring windows crossing that cut. Take the largest lower bound. If necessary for the 30-rank threshold, repeat at 16 ranks for unresolved widths. Same exclusion rule. Neither procedure produces a key or a decoded text.

### Follow-up 6 — nonlocal conflicts between absent neighbors

Fixed 2026-12-13T21:45:28Z. For the mixed H/C relaxation, every 30-rank palette on the 83-cycle must completely miss at least 23 adjacent rank pairs. Form a graph of pairs that can simultaneously be absent by testing one or two such omissions against full-panel segmentation reachability. An admissible palette requires a clique of size at least 23. Compute a maximum or stop at a 23-clique. Independently check negative conclusions via a second bound or clique test. Apply to widths with 12-rank average ≤30. Use positive controls from 30-rank plants. This concerns palette size only.

Follow-up 6 shortcut fixed 2026-12-13T21:45:46Z. For widths ≥68 all nonempty heights are 1 or 2. At zero-based wire t with glyph y, the two candidate pairs start at y−2 and y−t−2. First test the necessary clique condition with these per-cell conflicts only, uniformly over all widths ≥68. If that already rules out 23, do not repeat with tighter reachability on those widths. Count or bound the clique independently by greedy-color branch and pivoted maximal-clique recursion.

### Follow-up 7 — relax both alphabets at once

Fixed 2026-12-13T21:48:13Z. Keep all 72 specified route/shift schedules. Allow both an arbitrary shared bijection on wire glyphs and an arbitrary shared 30-rank source set. H gives at most two heights per panel so count distinct labels per panel and count unions over panels sharing a quotient. For C, each glyph's set of observed shifts must translate after reflection into the same source set. Test necessary union size on the six largest distinct-shift sets (ties by glyph), allowing even independent translations with collisions. Fix the largest set by global translation. Disprove 30 if no choice fits, stopping at first feasible tuple or 5 million visited partial tuples per setting, recording caps as UNKNOWN. Independent set-based verification and synthetic positives. Only cardinalities and counts, never fit a key, name symbols or emit a text.

### Follow-up 8 — affine combinations of both shifts

Fixed 2026-12-13T21:49:32Z. Keep both alphabet freedoms of Follow-up 7 and use every common width 1..135. At each width keep both neighbor differences, both stable orders and index. Allow rank addition aH+bC+c for any shared constants mod 83. For b=0 apply the two-height count. For b≠0 divide by b, absorb c into the palette and check all 83 ratios a/b by the same six-set cardinality bound. Collapse exactly equal vectors of shifts mod 83 up to global offset before testing. Same 5 million partial tuple cap per distinct vector. Independently validate the negative with a second implementation using set intersections or different branch order. No fitted key, unknown alphabet or literal text emitted. Count exceptions and caps separately.

### Follow-up 9 — test remaining affine patterns by counting glyphs

Fixed 2026-12-13T21:51:40Z. Recover only the indices of the 820 necessary-condition survivors in the deterministic vector enumeration. For each shift value δ let Gδ be the set of wire glyphs emitted with that shift. For each panel, each single shift and each pair of shifts, compare the number of distinct glyphs with 30 times the number of distinct shifts. If larger, even an arbitrary bijection and 30-element source cannot work. For pairs whose union is smaller, record the implied upper bound 60−|Gδ∪Gε| on the intersection of two shifted source sets at difference δ−ε. Sum the tightest bounds over all nonzero differences and compare with 30×29. Independently recompute from masks and sets. Report widths of any residual cases separately. No fitted recovery.

Complementary check fixed 2026-12-13T21:51:46Z before testing survivors. Also take the largest |Gδ∩Gε| for each difference as a lower bound. Require lower ≤ upper at each difference and total lower ≤ 30×29. A smaller source can always be extended to 30. Recheck positive supplied arbitrary alphabets on the same vectors.

### Follow-up 10 — independent threshold certificates

Fixed 2026-12-13T21:52:38Z. For each width where the 12-rank average and the adjacent-pair argument together do not yet exclude 30, independently verify the mixed-law exclusion using the B=12 or 16 overlap test. Recompute the projected masks with forward bitsets, find a cut with no ≤30 path by propagating minimal suffix cost backward in Python, and save the cut and threshold. Check planted feasibility. A failed cross-check makes the corresponding width unresolved.

### Follow-up 11 — simultaneous alphabet freedom with 45 symbols

Fixed 2026-12-13T21:53:44Z. For the original 72 only, enlarge the arbitrary source set to 45 ranks (enough for every W060 letter and space, or 30 plus 15 arbitrary punctuation/filler types), retaining arbitrary shared wire numbering. First count the largest number of distinct glyphs at one shift. For survivors run the relaxed translate-union obstruction on up to ten largest glyph shift sets, again allowing translation collisions. Treat only impossibility as a conclusion. Cap at 2 billion candidate unions per distinct shift vector and 90 seconds per vector, stopping on first feasible relaxed union. Independently recheck any negative by reordering the first two groups and applying an intersection test, same budget independently. Test planted positives and tiny exhaustive cases. Collapse identical shifts. Unfinished comparisons stay UNKNOWN.

### Follow-up 12 — translation collisions

Fixed 2026-12-13T21:54:39Z. For any original schedule still open at 45, rerun the ten-set bound with distinct translations. Equal offsets are impossible for distinct wire glyphs under any bijection. This is a feasibility certificate on sets only. Do not select or report offsets. Same two counting routes, caps, positive and tiny controls, with exhaustive tiny injections and supplied distinct translations. Positive feasibility remains inconclusive. Require both implementations to exclude before calling a contradiction.

### Follow-up 13 — 45-symbol test across the full affine family

Fixed 2026-12-13T21:55:19Z. Extend Follow-ups 11–12 to the exact 33,118 affine vectors of Follow-up 8. For b=0 use the largest distinct-glyph count per equal height. For b≠0 use single-shift counts then the same distinct ten-set bound and both verifiers. No translation or key output. Collapse exact duplicate ordered top-ten groups, preserving weights. Test single-shift counts twice. Cap at 100 million attempted unions per direction per vector and 90 seconds per direction. Stop processing new vectors after 2,400 seconds elapsed in the search. Any cap, missing test or disagreement is UNKNOWN. Recheck all original cases and controls. This tests 45 even with arbitrary punctuation choices and arbitrary bijective charts.

### Follow-up 14 — exact column equality test on verse windows

Fixed 2026-12-13T21:56:41Z. For each original width and panel, test all contiguous payload-length windows in each of the 50 W372 K runos per language, both letters only and normalized with one ASCII space between alphabetic runs. Permit arbitrary bijective substitution independently within each column, arbitrary column direction and order. Necessary and sufficient for this relaxation is a segmentation of the wire into the right numbers of short and long chunks matching the multiset of column equality patterns up to reversal. Filter first by the necessary absence of equal letters at distance w (the actual wire has no doubles), then test exact multiset feasibility. Independent replay by explicit pair masks and chunk counts, with legal synthetic plants and forced contradictions. Also recount after one uniform shuffle within each runo using SHA256(W630|language-format|runo-number). Report exact denominators and hits, separately for ordinary index and the four specified derivative orders with directions as printed. A zero excludes only those source windows. Positive compatibility is not decryption. No inferential p-values or fitted alphabet recovery.

### Follow-up 15 — all stable rankings of local height triples

Fixed 2026-12-13T21:58:50Z. Only width 33, EN letters has a positive unrestricted count on all nine panels in a single K view. Test whether one deterministic rule works across all nine even there. Represent each cyclic left/current/right triple by three bits marking long columns. Use every strict order and one direction per observed type, plus the six original stable routes (which can tie different types). Keep a separate arbitrary bijection per column and panel. Compare exact ordered equality signatures against all eligible runo windows and the matched shuffled book. Independently validate the number of supporting windows per route via explicit equality masks. Require at least one match on all nine for compatibility. No language or significance credit for compatibility. For any compatible rule, additionally test the necessary condition of consistent equality across panels that share the same column index and triple by counting compatible pairs of source windows, without constructing keys.

### Follow-up 16 — locality radius on E3

Fixed 2026-12-13T22:00:53Z. E3 at width 33 has three long columns followed by 30 short. For radius r≥1 the consecutive interior 30−2r short columns have identical neighborhood, so stable sorting (including any ties) leaves them consecutive, in order and with one common direction. Grant arbitrary permutations and reversals everywhere else. At each radius 1..15, find the exact number of EN letters windows that can match E3 under this relaxation, and the same for its shuffled control. Check a second version allowing cyclic rotation and reversed order of that interior block. Compare all equality signatures via independent first-occurrence and pair tests and require r=15 to agree with the order-free count. A first feasible radius is a necessary lower limit for that local model, never sufficient for a common rule. Test planted positives. No key or plaintext output.

### Follow-up 17 — combine arbitrary routes with affine shifts

Fixed 2026-12-13T22:03:55Z. Keep printed chart and ANY column order. For widths below 48 use Follow-up 2's stronger free-shift bound. At common width ≥48 all nonempty heights lie in {1,2,3}. Grant any segmentation into these three lengths, no counts or width consistency. For each panel test existence of coverage by a circular interval of 45 ranks under any aH+bC+c mod 83, counting all 83³ triples. Allow panel-specific parameters first, also count the intersection of feasible triples. Repeat with legitimate pairs of heights {1,2} or {2,3} if the three-length relaxation leaves positives, dropping counts as before. Exact forward DP over masks of offsets, verified by individual backward path tests. Test both pass and fail controls. Only support, no decoding or coefficient selection. Empty intersection excludes such wholly in-set sources.

### Follow-up 18 — arbitrary wire numbering, affine shifts and arbitrary order

Fixed 2026-12-13T22:05:31Z. Keep one common width and one common slope pair a,b, any column order per panel, arbitrary common bijective wire numbering and a circular 30- or 45-rank source interval. A shared intercept is absorbed by rotating the numbering. Enumerate widths 1..135 and all 83² coefficient pairs. At each wire position take the union of allowed ranks over all possible (height,end) pairs on legal paths. Intersect over occurrences of each glyph. Require a distinct rank for every glyph. Only test necessary Hall conditions via counts of empty domains, absent ranks or deficient subsets. Never construct a chart. Count survivors by width and alphabet. Check using independent viable segment enumerations, literal interval sets and supplied positive examples. A survivor is inconclusive. Time cap 900 seconds, unprocessed settings UNKNOWN.

### Follow-up 19 — independent bound for difficult affine cases

Fixed 2026-12-13T22:07:28Z after observing the first 77 unresolved Follow-up 13 jobs. For residual vectors only, prefilter translated shift sets by how many members they add to a current union, using bit-parallel counts over all 83 translations. Retain the distinct-translation requirement on the same first ten sets. Count only partial unions under the 45 limit. When at 45, also require each remaining glyph set individually to fit by some translation (a relaxation). Check independently with a separate direct intersection implementation using early termination on overflow, and reverse the first two sets. Recheck small exhaustive instances and known feasible translated groups. Cap each at 5 million partial unions or 30 seconds per direction and the follow-up at 900 seconds overall. Report unprocessed and any caps as UNKNOWN. No actual alphabet or text selection.

### Follow-up 20 — require reachable whole columns

Fixed 2026-12-13T22:08:26Z. Strengthen Follow-up 18 on the six original widths, both interval sizes, all 83² coefficient pairs. Repeat necessary set intersections over viable complete segmentations. An edge survives only if every glyph on the chunk has at least one rank in the shifted interval in its current domain, and the edge belongs to a complete height word. At each position take the union over surviving edges and intersect across occurrences of each glyph. Stop at a contradiction, fixed point or 150 iterations. Count only contradictions independently verified by traversing from the opposite end and reordering updates. Include supplied positives and check against prior counts. No chart enumeration, selection or text. Remaining settings are UNKNOWN.

### Follow-up 21 — condition on all short/long words for one panel

Fixed 2026-12-13T22:09:26Z. For the six widths at 30 ranks, Follow-up 20 leaves 54 and 60 coefficient pairs at widths 22 and 33. At each width restrict one panel to each height word in turn, choosing the panel with fewest words, then the next fewest if needed. No chart enumeration. Because every column permutation has one such word, exclusion of every word is sufficient. Verify by the two graph traversals and independent forward/reverse combinations. Up to 10,000 words per selected panel and 600 seconds in total. If a necessary condition survives on a panel, merely count survival, do not report the word. No solution or key output.

### Follow-up 22 — free width with a 30-rank interval

Fixed 2026-12-13T22:12:55Z. For unresolved widths outside the original six in Follow-up 18, group identical vectors of floor(n/w) across panels. Drop column counts and allow any segmentation using either q or q+1 per panel. Repeat whole-column pruning at 30 ranks for all coefficient pairs, both directions. For any residual, split on a necessary binary disjunction: whether a given wire cell belongs to a long column. Try cells in natural order, recursively requiring all remaining viable segmentations to satisfy that cell constraint. Use only contradictions, no chart or route output. Cap at 1,000 search nodes per pair per direction, 150 propagation passes per node and 900 seconds for the overall test. Require independent failure in both directions. Unfinished groups and surviving relaxations are UNKNOWN. Check supplied positive witnesses in each group.

### Follow-up 23 — 45-rank interval at the requested widths

Fixed 2026-12-13T22:14:55Z. For the four widths still open in Follow-up 20, exhaust the remaining ambiguity at 45 where possible by recursively conditioning the first uncertain column height in a panel. Retain the exact counts, prioritize panels with fewest height words, and accept a contradiction only if independent traversal directions both exclude the pair. Reflection identifies (a,b) with (−a,−b) by reflecting the rank interval. Cap at 500 nodes per direction and pair, 150 propagation steps per node, 750 seconds total, incomplete comparisons UNKNOWN. Test supplied positives. No output of any route or key.

### Follow-up 24 — free width with a 45-rank interval

Fixed 2026-12-13T22:16:58Z. Repeat the quotient-profile relaxation of Follow-up 22 at 45, on widths still open in Follow-up 18 outside the original six. If q=0 replace it by 1, which permits the only nonempty height as well as an extra height. Reflect (a,b) as in Follow-up 23. First run all profiles without branching, then search surviving pairs. Two directions required for contradiction. Cap 500 nodes per direction and pair, 150 propagation passes per node, 1,080 seconds total. Failures to finish stay UNKNOWN. Positive checks on actual legal segmentations.

### Follow-up 25 — require capacity for the remaining glyph sets

Fixed 2026-12-13T22:26:00Z. For the 27 residual affine vectors from Follow-up 19, bound the union of the first 12 shift sets with distinct translations. At each terminal where the union still has room, require every untested set individually to fit within the remaining capacity, allowing independent translations. This is a necessary condition, not a simultaneous chart. Check again with both orientation implementations, tiny exhaustive cases and supplied positives. Same 5 million partial union limit, 30 seconds per traversal, 600 seconds total. No offsets or chart recorded. Retain all unresolved cases as UNKNOWN.

### Follow-up 26 — last affine vector

Fixed 2026-12-13T22:27:39Z. One distinct vector and one declaration capped in Follow-up 25. Identify only the public menu index and schedule. Recheck all its glyph shift sets for a quick contradiction using a constrained subset: select the largest set first, then greedily maximize the minimum union increase against individual earlier sets under distinct translates (size minus largest nonzero-translation overlap, ties by size then glyph index). Use the same two independent twelve-set union checks and terminal capacity condition, with a 100 million partial-union and 180-second cap per direction. A cap remains UNKNOWN. Recheck known controls before use. Do not recover any chart.

### Follow-up 27 — use both sides of bijectivity

Fixed 2026-12-13T22:28:58Z. Vector 9763 admits the relaxed twelve-set condition after reordering. At each terminal, require that every remaining shift set could fit within the remaining capacity at an unused translation, and every unused translation could serve at least one remaining set. Necessity follows from injectivity and surjectivity on 83 labels. Check using bit masks and direct intersection independently. If unresolved at 12, repeat at 14 and 16 leading groups, stopping at first contradiction or cap. Same greedy ordering extended by the same rule, 100 million live partial unions and 180 seconds per direction per bound. Verify supplied positives, tiny controls and translated injective examples. No fitting of a full chart.

## What was run

Run from the root with `python3 -B scripts/work/W630/NAME.py`, replacing NAME in order by trial, recount, bounds, chart, palette, overlap, conflict, support, affine, residual, threshold, large, large with --distinct, family, verse, local, radius, chunks, domains, reach, word, hard, free, branch, wide, hard with --extend, last, last with --both and verify. Drivers compile overlap.cpp, affine.cpp, large.cpp, verse.cpp, chunks.cpp, domains.cpp, reach.cpp, word.cpp, hard.cpp, free.cpp, branch.cpp and wide.cpp with clang++ -std=c++17 -O3 under generated/work_W630. Keep affine before residual for the executable. Run hard after family.json exists and hard --extend after hard.json exists. See [scripts](../../scripts/work/W630/) and [results](../../results/work/W630/). All times are elapsed seconds per script, with concurrent jobs, so they do not add to wall time. Python standard library, repository helpers and installed compiler for the experiments. I also used local AppKit text sheets and direct text to inspect outputs. All controls are supplied-rule or deterministic feasibility checks. The extra synthetic checks in bounds, chart, palette and conflict use Python Random(630) independently. No fitted recovery or gate. Only necessary-condition arguments were used for alphabet and order generalizations.

## Results

### Fixed menu and Follow-up 1

All 1,036 physical triangles matched. Raw c0 values were 50,80,36,76,63,34,27,77,33. The sorted body chart is exactly 0–82 and the nine payloads have 97,101,116,100,135,122,117,118,112 cells. The column walk and a separate source-cell address calculation agreed on 5,064 shape/settings checks. The latter counts preceding columns, then uses distance from the appropriate end. All 1,296 language panel plants, 53,784 constant-rank panel sweeps and 73,296 single-wire changes passed. Every wire increment changed just the predicted source position and failed comparison to the supplied original. Exact re-encryption passed on all 648 actual panels, including frame restoration. K uses W372 audit_books, the first payload-length letters in each of runos I–IX.

I read all 72 distinct packets (604 distinct panel strings) and both strongest control packets. Nothing sustained a clause across panels. The two best actual settings, IDs 41 and 47, both gave W1 payload [74,83) `QWSIYTGAX`. Both use index order with cumulative height. Sorted routes peaked at eight. Of 48 paired comparisons, 12 sorted settings won, 22 tied and 14 lost. Of 432 panel comparisons, 26 had identical text. A balanced rectangle has d=0 throughout, so sorting cannot change its order.

| Width | Current−left ascending | Descending | Index | Right−left ascending | Descending | Index |
|---|---|---|---|---|---|---|
| 5 | 6/7 | 6/5 | 6/7 | 5/6 | 5/6 | 6/7 |
| 6 | 5/5 | 6/5 | 7/4 | 5/5 | 5/5 | 6/5 |
| 11 | 8/7 | 7/6 | 7/5 | 7/5 | 6/6 | 7/5 |
| 15 | 6/8 | 6/8 | 6/9 | 6/7 | 6/8 | 6/9 |
| 22 | 6/8 | 6/6 | 6/6 | 8/8 | 7/8 | 6/6 |
| 33 | 4/6 | 4/5 | 4/5 | 4/5 | 4/5 | 4/5 |

Each entry gives longest ordinary run with H / C. IDs 0–71 follow table reading order, H first. N reached nine on 187/199 packets (p=.940), P on 177/199 (.890 descriptive). N replicate 2 ID 31 had W3 [63,78) `CPBÅGDWRQPRLVAM`. P replicate 198 ID 36 had W3 [1,18) `TFULNA DCDZHWJARD`. Including the alphabet's 15 lowercase letters gave 14 on Eyes, equaled or exceeded on 193/199 N. Independent inverse and counter replay matched all strings on Eyes and both maxima plus primary winning ID on every N. See [N.json](../../results/work/W630/N.json) and [recount.json](../../results/work/W630/recount.json). Trial and recount took 26.99 and 33.41 seconds.

### Follow-up 2

A payload of length n at width w has r=n mod w long columns of height q+1 and w−r short columns of height q=floor(n/w). For any permutation of these heights, each wire segment ends at t (exclusive) and has height h. It contributes ranks y−h or y−t mod 83. Order within it cannot change the count outside a set. Every long/short word with these counts is achievable by some column order. Thus minimizing over the two next steps at each pair of used counts is exact. For alphabet span replace addition by maximum. For unrestricted shifts, slide a circular interval to start on an observed rank without losing any covered rank. The independent suffix calculation uses prefix counts around a doubled histogram and the largest empty gap. All 75 tiny permutation checks and 648 planted panel checks passed. Runtime 73.99 seconds. [bounds.json](../../results/work/W630/bounds.json) gives triples of exceptions for 30, exceptions for 45 and required span, in H, C, mixed, free order. Each minimum is separate.

| Width | H | C | Either per column | Free shift per column |
|---|---|---|---|---|
| 5 | 657/461 | 647/458 | 604/414 | 464/287 |
| 6 | 656/464 | 658/454 | 611/399 | 450/255 |
| 11 | 648/469 | 640/441 | 563/366 | 370/191 |
| 15 | 654/469 | 629/426 | 548/345 | 320/155 |
| 22 | 633/459 | 613/413 | 495/304 | 243/81 |
| 33 | 636/468 | 619/420 | 477/282 | 164/21 |
| Best common width | 622/450 | 613/412 | 392/212 | 0/0 |
| Panel-specific widths | 580/387 | 583/385 | 392/212 | 0/0 |

Entries count positions outside 30 / 45 letters and spaces out of 1,018. The 45 form one circular interval spanning 68..82 then 0..29. Even free shifts need a circular span of 76,74,71,70,59,54 at the six respective widths. At unrestricted width a singleton can always be shifted anywhere. For H, C and mixed, the shortest initial alphabet segments with common width have 82,83,79 ranks respectively.

### Follow-up 3

For each wire position take all heights and endpoints from viable prefixes. Verify these sets by peeling columns off the other end. For glyph g assigned rank j, cost c(g,j) counts positions with that glyph where even this union cannot produce j from the permitted alphabet. Verify each rotated bitset against explicit sets. Take row minima u, then column minima v after subtracting u, and also the other order. Since u(g)+v(j) ≤ c(g,j), summing either certificate over any bijection gives a lower bound. No permutation need be chosen. Across 135 widths × two signs × two sets × three laws, the smallest bounds for H, C and mixed respectively are **102, 210, 39** outside the ordinary 30 and **69, 69, 7** outside the 45. Signs agree by reflecting the rank circle and translating the alphabet interval. Mixed bounds at the six stated widths are 57,58,39,41,39,40 for 30 and 17,22,7,9,7,8 for 45. These are conservative bounds. All 288 planted law checks passed. Runtime 22.98 seconds. [chart.json](../../results/work/W630/chart.json)

### Follow-ups 4–6 and 10

For an arbitrary **scattered** source set with the printed chart, even mixed H/C at any common width requires at least **31 distinct ranks**. This does not assume the nominal alphabet order. Here is how to check the bound.

* For a B-rank arc W grant all ranks outside W for free. Each bit in the forward DP represents one of 2^B subsets inside W. A step keeps subsets containing every needed rank of that chunk, OR over alternative shifts, then OR over predecessor states. Intersect the panels. The minimum cardinality in each arc is a lower bound. Summing over the 83 cyclic starts counts each selected rank B times. Dividing by B and rounding up yields a bound on total size. At B=12 this excludes 30 for H and C at all 135 widths, and for mixed at 75 widths. The 48 tiny examples used actual permutations and mixed shift choices. Another 24 full-size packets checked against known legal palettes. [palette.json](../../results/work/W630/palette.json), 297.03 seconds.
* A second implementation propagates inclusion-minimal unions of rank sets backward. All 33,615 local minima agree at B=12. For each cut, use a chain of 83−B+1 windows, requiring adjacent subsets to agree on their B−1 shared bits. Charge each rank once. The true palette must project to a valid chain for every cut. The largest of the 83 minima is therefore a lower bound even though the chain ignores wrap constraints. A 16-rank check closed the 33 remaining mixed widths. [overlap.json](../../results/work/W630/overlap.json), 122.30 and 130.50 seconds. Per-width entries give sum, chain bound and seconds. Over all widths, H/C/mixed minima of these bounds are 44/58/31. Width counts above 45 are 122/135/48. At widths 5,6,11,15,22,33 the mixed bounds are 77,73,65,60,46,42.
* An independent argument uses the 83 adjacent rank pairs. Thirty ranks touch at most 60 pairs. So 23 pairs must be entirely absent, and any two of these must be compatible omissions. At w≥68 a wire y at index t needs at least one rank in the two pairs starting at y−2 and y−t−2. Ruling out simultaneous omissions leaves 73 viable vertices, 2,042 edges and maximum clique 16. The initial checker caught that omitting two pairs can implicitly omit a third. The corrected graph checks the full union of the two pairs against the per-cell condition. At smaller widths needing a check, reachability tests every double omission. Coloring-based branch and bound and a pivoted clique search agreed, stopping at 23 if reached. Seven positive packets passed. [conflict.json](../../results/work/W630/conflict.json), 46.78 seconds.
* This leaves widths 35,36,42,43,44,46,47,48,49 after averaging and clique tests. Independent backward cost propagation on forward subset tables gave respective single-cut bounds 33,32,31,31,31,31,35,33,34. Only 47 needed B=16 in this final verification. Both positive checks passed. [threshold.json](../../results/work/W630/threshold.json), 9.04 seconds. There is no assumption that the optimizing segmentations in different windows agree.

### Follow-ups 7–9, 11–13, 19 and 25–27

Allow both a **shared arbitrary numbering** f of wire glyphs and a **shared arbitrary source subset** A. At a fixed shift z, all distinct glyphs must fit in A+z after numbering. At one glyph g with observed shifts Sg, the translate Sg−f(g) must fit in −A. Thus any subset of glyphs must admit translations with union size at most |A|. One translate can be fixed to zero because only the size matters. These tests decide necessary set inequalities, without producing a chart or choosing any letters.

H alone has at most two shifts in each panel. W4 has 68 distinct payload glyphs and would need ≥34 source ranks even if the two shifted alphabets were disjoint. With C, just the first two to four of the six largest shift sets suffice to contradict 30 in all 36 original settings, even allowing translation collisions. The bit and set paths agreed over 36,639 visited partial tuples per implementation. All 72 supplied positives passed. [support.json](../../results/work/W630/support.json), 1.83 seconds.

For aH+bC+c with b nonzero, divide by b, translating and scaling the arbitrary palette. For each of 135 widths, six orders/directions and 83 ratios this leaves 67,230 declarations. There are 400 distinct normalized H,C vector pairs, yielding 33,118 distinct vectors after exact offset collapse. The six-set bound excluded 32,298 (65,130 declarations), with 52,714,330 visited nodes, maximum 8,799. A second traversal starts from the other set and counts only new elements. No cap. The remaining 820 are at widths 1..7 with 498,498,498,398,158,41,9 declarations. Every one has more than 30 distinct glyphs at a single shift. No pair tests are needed for that conclusion. Frequency and mask implementations agreed and 820 supplied controls passed. [affine.json](../../results/work/W630/affine.json) and [residual.json](../../results/work/W630/residual.json), 66.67 and 53.76 seconds. In the latter the six flags are panel capacity, single-shift capacity, pair capacity, lower above upper, upper sum too low and lower sum too high.

At size 45 the 72 original settings yield 36 distinct shift vectors (the cell routes can still differ). One-shift counts excluded 41 declarations, ten-set union bounds with collisions excluded 24 more. IDs 1,3,5,11,15,17,23 admitted a collision relaxation. Distinct glyphs require distinct translations. Enforcing this excluded the last three vectors by the fifth set, using 704,104, 1,210,198 and 1,837,613 attempted unions in each traversal. The independent count uses |U∩V| ≥ |U|+|V|−45, reversed rotation and swapped first two sets. Both checks passed 120 tiny controls apiece (38 feasible with collisions, 36 with distinct offsets) and 24 positive controls apiece, no caps. [large.json](../../results/work/W630/large.json), [distinct.json](../../results/work/W630/distinct.json), 17.32 and 3.82 seconds.

For the wider affine test at size 45, b=0 is excluded directly. Among 810 width/route declarations the largest group of glyphs at a common height always has at least 68 distinct members. A constant shift when a=0 only increases this count. At nonzero b, one-shift capacities exclude 1,446 vectors (3,318 declarations). There are 27,407 distinct ordered top-ten inputs among the rest. The two ten-set traversals exclude 27,320 inputs (31,585 vectors, 63,781 declarations). The remaining 87 vectors (131 declarations) admit a relaxed ten-set union. No cap in this stage. All original cases agreed with the earlier results. [family.json](../../results/work/W630/family.json), 1,786.08 seconds.

Where the ten sets already require 45 ranks, any other observed shift set must translate wholly inside that union. A bit at translation t passes a member v of a set if v+t is present. Intersect those bits, allowing at most the available number of misses when adding each set. Check the bound independently by direct rotated intersections. This excludes 60 of 87 vectors (97 declarations), leaving 27 (34 declarations), after 51,564,355 partial unions. [hard.json](../../results/work/W630/hard.json), 16.09 seconds in the search, 914.62 seconds including setup and waiting for the earlier stage.

With 12 leading sets and a capacity check on each remaining set, another 26 vectors (33 declarations) failed. One reached the Follow-up 25 cap and remained UNKNOWN at that stage. [extend.json](../../results/work/W630/extend.json), 53,442,770 partial unions and 19.07 seconds of search, 80.31 seconds with setup.

The last vector, zero-based 9763 in traversal order, has width 41, ascending current-minus-left and normalized shift 52H+C. Reordering the sets by worst overlap admits a relaxed union of the first twelve. That alone ignores whether unused translations could be assigned to different remaining glyphs. In a bijection every unused translation must still have some possible recipient, and each remaining glyph needs some unused translation. Even these two necessary conditions together leave **zero** branches at twelve, with 2,316,789 partial unions in each traversal. No further cap. [last.json](../../results/work/W630/last.json), 7.60 seconds and [both.json](../../results/work/W630/both.json), 7.51 seconds. The latter runs used 120 tiny exhaustive checks and 24 positive controls each, with 24 extra small injective positives for the final condition.

Thus all 33,118 normalized shift vectors fail at 45, including arbitrary scattered source ranks. This conclusion requires one of the six specified ordering/direction rules and one common width. Beyond 135, every nonempty height is one, so even if sorting changes, the shift vector is unchanged. The separate arbitrary-order argument below assumes a circular source interval.

### Follow-ups 14–16

Repeated ranks within one column must correspond exactly to repeated letters there, even if each column uses its own arbitrary bijection. This gives a separate check on the source, without fixing the numeric chart. In particular any equal letters at distance w would yield adjacent equal ciphertext inside a column. For a window passing that filter, give each column an equality pattern canonicalized under reversal. Walk the wire with both chunk lengths, subtracting patterns from the required inventory. Exact exhaustion matches because every partial bijection between finite equal-size alphabets extends to a permutation. This concerns independent charts for separate columns. The printed routes also require orientation and order. The independent pass checks equality matrices, taking chunks from the other end. All 324 supplied positives and 324 forced distance-w contradictions passed.

Each panel kept its actual payload length. Each column below counts windows with multiplicity across panels. There are 241,770,720 panel/window/width trials including matched shuffles, 443,862 passing the distance filter. No matches even under arbitrary ordering at 5,6,11,15. Values at 22 and 33 give **matching windows / panels with a match / most panels covered by one of the six specified routes**.

| K stream | Windows per width | 22 | 33 |
|---|---:|---|---|
| EN letters | 5,179,432 | 87 / 3 / 3 | 5,064 / 9 / 8 |
| EN letters shuffled | 5,179,432 | 179 / 4 / 2 | 3,421 / 9 / 7 |
| EN spaced | 6,342,331 | 3 / 1 / 0 | 1,320 / 6 / 4 |
| EN spaced shuffled | 6,342,331 | 42 / 3 / 0 | 981 / 5 / 3 |
| FI letters | 4,006,273 | 11 / 3 / 0 | 2,503 / 8 / 7 |
| FI letters shuffled | 4,006,273 | 35 / 3 / 2 | 1,151 / 6 / 4 |
| FI spaced | 4,619,524 | 25 / 3 / 0 | 3,067 / 8 / 8 |
| FI spaced shuffled | 4,619,524 | 1 / 1 / 0 | 1,704 / 8 / 7 |

W214's spaced streams stripped of spaces matched W372 letters exactly. In [verse.json](../../results/work/W630/verse.json) each row gives denominator, distance-filter passes, unrestricted matches, then six fixed-route counts in the same order as the primary table, since constant shifts cannot change column equality. Runtime 22.12 seconds.

At 33 the seven observed binary triple types are 000,001,010,011,100,110,111. Restrict each of 7! orders and 2⁷ direction assignments to the types present on each panel. Recompute ordered signatures by first-occurrence indices and equality matrices. Among 645,120 settings, EN letters covered six/seven/eight panels in 31,360/342,272/271,488 cases. The shuffled book gave 14,336/372,736/258,048. Neither reached nine, so the pair-consistency check was never needed. E3's six order-free hits and eleven shuffled hits all failed its 46,080 local strict rules. [local.json](../../results/work/W630/local.json), 114.01 seconds.

The E3 obstruction extends to arbitrary stable ties and radius two. All 5,456 height words were generated by choosing three long positions and independently by compositions of 30 short columns into four gaps. A matched multiset still has to place the interior block intact. At radii 1–7 the relaxed counts are 0,0,1,1,1,4,6 (also with rotation/reversal allowed). The shuffled control gives 0,0,0,0,0,1,2 without rotation, reaching all eleven at radius twelve. Allowing rotation and reversed block order gives 1,1,4,6,8,10,11. Six supplied examples passed all radii. Compatibility here allows independent substitutions. It supplies no reading. [radius.json](../../results/work/W630/radius.json), 182.78 seconds.

### Follow-ups 17, 18, 20 and 21

On the printed chart no common width permits even arbitrary column ordering and an affine combination of the two shifts with all 45 letters/spaces. Below width 48 the free-shift bound alone suffices. From 48 onward, even dropping counts and allowing any sequence of one-, two- and three-cell chunks, only E1 (50 triples) and W2 (one) had any survivors among 571,787 coefficients per panel. No panel survived either realistic adjacent-height pair {1,2} or {2,3}. Forward offset masks and individual backward searches agreed over all three relaxations. Each had 83 positive and 83 negative tests. [chunks.json](../../results/work/W630/chunks.json), 5.54 seconds.

Now also permit arbitrary shared wire numbering. For 930,015 common width and coefficient choices per interval size, permit every height and endpoint reachable at a position. Intersect possible ranks for each glyph. Empty domains, missing ranks and deficient subsets under Hall's necessary condition eliminated respectively 778,644/10,391/468 at 30 and 550,578/10,439/1,892 at 45. Remaining 140,512 and 367,106 are unresolved by this step. For each width and size, 83 planted packets verified feasibility. Both enumeration directions agreed on the allowed (height,end) pairs. [domains.json](../../results/work/W630/domains.json), 91.04 seconds.

| Width | 30 after cell test | 30 after whole columns | 45 after cell test | 45 after whole columns |
|---|---:|---:|---:|---:|
| 5 | 0 | 0 | 0 | 0 |
| 6 | 54 | 0 | 2,932 | 1,254 |
| 11 | 286 | 0 | 4,122 | 1,866 |
| 15 | 0 | 0 | 192 | 0 |
| 22 | 2,748 | 54 | 5,954 | 4,060 |
| 33 | 3,068 | 60 | 5,946 | 4,108 |

Counts are surviving slope pairs out of 6,889 per row and size, with global intercept absorbed into the arbitrary numbering. The two traversals use long/short counts from the left versus remaining length from the right, in opposite panel order. Every real solution would keep every edge on its true path, by induction over pruning passes. No caps or traversal disagreements. All 996 positive tests passed. [reach.json](../../results/work/W630/reach.json), 12.41 seconds.

At 30 the remaining 54 width-22 pairs all fail when conditioning on each of 231 height words for E5 (12,474 tests). The 60 width-33 pairs all fail for each of 33 W2 words (1,980 tests). Long-position combinations agreed with distinct multiset permutations. Every contradiction was confirmed from both ends. This proves exclusion at the six requested widths for arbitrary order and arbitrary numbering with a circular 30-rank source interval. At this stage four widths still needed a 45-rank check. [word.json](../../results/work/W630/word.json), 8.50 seconds.

### Follow-ups 22–24

The interval exclusion at 30 extends to **every common width**. Outside the six requested widths, the per-cell bound left 67 widths requiring a check. They have 21 distinct vectors of short heights across the nine panels. For each vector allow any number of chunks of either height per panel, in any order. Drop width consistency within a vector after choosing it. Keep the same a,b across panels and shared rank numbering. Require every permitted glyph rank to remain compatible with a complete covering of each relevant panel. Once intersections stop shrinking, if a position remains ambiguous about chunk length, partition coverings according to long or short at the first such position. Every admissible covering must lie in one branch. Thus failure throughout this larger family suffices.

Both directions verified 21 × 6,889 tests, leaving 9,544 profile/coefficient pairs for branching. All failed in 76,120 search calls including both directions. No caps. The forward pass uses offsets from the left and the other reverses the sequence, translating endpoints back to original coordinates. Positive controls used all 67 widths. [free.json](../../results/work/W630/free.json), 39.22 seconds.

For a 45-rank interval at the requested widths, fix the count of each height and prioritize the panel with fewest possible height words. Reflect the interval by x ↦ 44−x, which negates both slopes and relabels the arbitrary chart. Thus each nonzero pair and its negative need only one search. With both traversal checks, the 1,254 / 1,866 / 4,060 / 4,108 remaining pairs at 6 / 11 / 22 / 33 all failed (112,628 calls, 166 positive controls, zero caps). Together with the earlier results at 5 and 15 this closes all six for a circular 45-rank interval. [branch.json](../../results/work/W630/branch.json), 22.04 seconds.

For the extension to other widths at 45, 87 widths required checks across 33 short-height profiles. All profiles finished the nonbranching screen. Widths 7, 8 and 10 had no residuals. Across profiles, 146,906 coefficient pairs remained, counted before reflection reduction. The search took 6,379,372 recursive calls and reached the 1,080-second overall cap (1,086.64 seconds including setup). Of those pairs, 368 were excluded, 2 reached a surviving relaxation, 12,692 hit a node or agreement limit and 133,844 were not reached in branching. Thus **84 additional widths remain UNKNOWN** in this broader arbitrary-order test. The two survivors of the relaxed check do not establish feasibility. In [wide.json](../../results/work/W630/wide.json), rows starting with 0 give first width, profile size and residual count. Rows starting with 1 give first width, exclusions, surviving relaxations, caps/disagreements and calls. Subtract the first three counts from the residual count to obtain untried pairs. Profile memberships and all denominators are retained. The time-dependent partial frontier can differ on rerun.

## Limits

The verdict concerns the literal W630 menu, which finished without caps. All nine panels were already public. The shuffle comparison is one maximum over 72 settings, without held-out credit. The verse checks use only the two specified editions and exact contiguous windows. The single shuffled book per view is descriptive.

The broader bounds require a common width, a fixed shared rank chart and the specified payload framing. They concern exact source support, not a language score. With arbitrary order the 30-rank proof requires a circular interval. With a scattered set of 45 ranks the all-width proof requires the specified ordering rules. One cannot combine those freedoms. Larger alphabets, extra symbols outside the set, shifts varying inside columns, nonlinear schedules and other framing remain open. No fitted recovery or gate took place.

## Next

If the arbitrary-order 45-rank extension matters, retain exact column counts and prioritize the most restrictive panel for the 84 unresolved widths. Budget about 2–4 single-core hours for a capped screen. The loose height-only search spent most of its budget on the widest profiles.

WORK_SUMMARY id=W630 verdict=NOTHING readable=no gate=none eye_data=yes minutes=61
