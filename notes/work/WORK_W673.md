# W673 — Find other Eye positions predicted by the same generator (Codex worker, GPT-6, 2026-12-14 06:17:14–07:07:49 UTC)

## Result

The published shuffle reproduces the first symbols. It did not predict any other complete column in natural order.
Across all 2,147,483,646 seeds, all 75 nine-card windows and all 362,880 message orders, **no single order explains two columns**, even allowing a different seed for each.
The nine lengths never matched in 11,999 ranges. Random seeds often reproduced the two-symbol header and row-pair counts.
This leaves the first-column observation intact. It gives no evidence that the generator directly supplied later columns, and says little about an intervening cipher.

## Test as fixed before running

Owner batch 33, W673 only. The Batch 33 header quotes [Chase Brower's post](https://x.com/ChaseBrowe32432/status/2132229942633202174) and supplies the seed and natural c0 tuple. Use that solely as a positive control. This is a structural prediction test on exposed data, with no cipher-key fit, decoding or gate. Read only data/derived/messages.json and trigrams.csv for the corpus (natural E1,W1,...,E5, zero-based full trigram columns). The brief and notes/EYE_FACTS.md give the lengths and prior opening splits. The queue supersedes the older gathering-only brief. Targeted searches of notes/IDEAS.md and data/research-map.json for the number, 74..82, Park-Miller, seeded decks and Noita RNG turned up prior seed generation and cipher sweeps including notes/RNG_SEEDED_DECKS_20261024.md and removal shuffles, no such other-column test. Use scripts/corpus.py's conventions and the K=5 draw in scripts/rng_seeded_decks_20261024.cpp. Adjacent W671 and W672 own seed provenance and literal decoding.

Let s[t] = 234899046 * 16807^t mod p, p=2147483647. Define F(n)=floor(n*s/p), R(n)=floor(((n-1)*s+floor(p/2))/p), and D(n), the repository's truncated-double version of F. Add the range minimum. Unless stated otherwise search both time directions at every first t=-2048..2048 inclusive (so forward 83 after shuffle, backward 0 before it, and overlap included). Vectors must match completely with no skips. For very short targets separately test only (83,+) and (0,-). Compare to 9999 independent uniform nonzero base states with replacement from Python random.Random(67301), same targets, offsets and conventions for every state. Score by any exact vector hit in each group, plus-one upper tails. Report each exact hit including repeated/aliased settings, group null and target null (union over settings). No statistical credit for partial matches.

* A1. Nine lengths in trigrams, full and after removing c0. Inclusive ranges [0,255], [64,191], [80,160], [90,140], [96,143], [83,165], [100,150] and observed min..max for each vector. Keep impossible ranges. A2. Nine final symbols, [0,82].
* A3. Geometry from physical row lengths, both individual and paired (sum/3 in trigrams). Test flattened message-major vector, row counts per message, first and last widths across messages and every common ordinal row across messages using [0,82], [1,64] and vector min..max. Exclude constant vectors with no information. A4. Header 66,5 once at the two boundary anchors, [0,82]. A5. Same across offset scan. A6. Each distinct opening prefix of lengths 4,8,19,23 after c0 shared by two or more messages (all nodes qualifying by this rule), [0,82].
* B. At **every** full nine-distinct column after c0, search all nonzero seeds by the posted descending identity-deck shuffle with R(i+1) into 74..82. Last nine slots freeze in the first nine draws. Include c0 for audit only. Match all 9! common message orders exactly as controls by identifying every seed with the same unordered set, then its unique order. Compare natural-order any new column hit with the fraction of all orders with any new hit. Report all matching states and whether equal to s[t] for |t|<=1,000,000 (includes ±k, ±9k, ±82k stream steps), or seed ± k, seed times or divided by k or k+1 modulo p. A hit must also pass an independent implementation. This search matches public columns, no key solving.
* C. Test every complete nine-message column after c0 containing repeats as nine consecutive [0,82] draws in natural order, same scan and control as A.

Seven A/C groups plus B. Require any new exact hit with group tail <= .005/8 for a lead, reserving another .005 family error for follow-ups. Conditional on the specified seed hypothesis, these do not address the original seed's discovery menu. A repeated header alone needs corroboration outside c0 and the two header values. No hit closes only the corresponding finite prediction. A cap leaves its unvisited scope UNKNOWN.

### Follow-up 1 — all phases and the far endpoint (fixed before running)

Question after the independent replay found only short-header and low-cardinality geometry coincidences in A/C. Can **any** stream phase or a right-aligned deal explain the columns, including outside ±2048? Test all 98 c0-free complete columns from the left and all 98 from the right (stop before including any c0). For all 196 test consecutive F(83), D(83) and R(83) draws both ways from every legal initial state. For every distinct tuple among those also test the posted R deal and an inclusive F deal, both normal and reversed order. Additionally test the 16 original length/range pairs both ways for F,D,R at all phases. For each seed found, record the same relation menu as B using the one-based distance for right columns. For a second null, independently of message ordering, apply 999 common random permutations of 0..82 fixing the nine c0 labels pointwise (Python Random(67302)), with the same complete menu of column tests. For lengths permute message labels once per null using separate Random(67303). Count any matching state per packet (columns and lengths calibrated separately), plus-one tail. Require p<=.001 per group including all positions, orders and laws. Independent replay of primary B natural deals by inverting required swap intervals and of A/C by Schrage steps and byte-string search. For A/C coincident targets also check a second null of random seed anchors by a different generator and direct search. This is diagnostic only. No credit for the first symbols or an isolated partial match.

Secondary calibration details fixed before its run. For (66,5) and counts of paired rows in [4,6], use 19,999 new mt19937 anchors seeded 67305 (uniform by rejecting the last four 32-bit words and reducing modulo p−1). Report occurrence and number of distinct (t,direction) matches over F,R,D with aliases collapsed. This checks how common the observed multiplicities are without changing the primary decision.

### Follow-up 2 — unknown bounds on lengths (fixed before running)

The first all-phase length menu has arbitrary endpoints. Take every inclusive [lo,hi] within 0..255 containing all full lengths, or containing all c0-removed lengths. To avoid duplicates, express both in full-length units by adding one to both endpoints in the latter case. For each distinct interval and both natural and reversed order, search every nonzero seed for nine direct F,R,D draws and for the final nine slots of the same descending shuffle of [lo..hi] under F and R. Use the same common 1,999 random message orders for every range, Python Random(67306), one upper-tail event of any exact hit anywhere, plus-one p<=.001. Record any relation to s[0] or the ±1,000,000-step stream. Check planted varied-width deals and ground the search in the fixed congruence bounds. Menu covers the integer endpoints only.

### Follow-up 3 — reuse the shuffled pack and enforce no doubles (fixed before running)

A fresh identity pack ignores the previous shuffle and the absence of adjacent repeats. For each of the 196 full columns from Follow-up 1, use the actual preceding symbol in each message as context, including c0 when applicable. Work in each of the numeric, posted deck and inverse-deck orders. In each nonnumeric order test direct 83-way indices again. In all three orders test the 82-way index after deleting the previous symbol by (i) closing the gap, (ii) moving the last item into it, or (iii) starting cyclically just after it. Invert all maps before the test. For each index vector try nine F or R draws or, when distinct, the matching-width F or R descending deal. Also allow the 83-way draws to reject the previous symbol up to twice total across a column, testing every insertion of one or two such rejections. Both message directions, all nonzero seeds. A hit requires all nine actual labels, including an exact replay of all proposed skips. Compare any hit to 1,999 common random message permutations (Random(67308), same permutation of contexts and targets, fixed deck) with identical menu and plus-one tail <=.0005. Context order follows individual messages even in end-aligned samples. No decryption or message-specific parameter search.

### Follow-up 4 — one exception in a column (fixed before running)

A single manually chosen symbol or late edit can defeat exact equality. Test all 196 columns from Follow-up 1 for equality at eight of nine positions, requiring exactly one mismatch. With no change to the numeric order, include all R and F direct draws and 83-card R and F deals, natural and reversed order, every legal seed. Enumerate the nine possible missing places and replace by each other symbol (ignore noninjective replacements for deals). Calibrate any such match, across this entire expanded menu, on 1,999 common message permutations (Random(67310)), plus-one p<=.0005. Independently generate full prospective outputs for every candidate. Any eight-place agreement is a lead only if it passes the adjusted test. It never counts as an exact column.

### Follow-up 5 — interleaved and message-major draws (fixed before running)

A column need not use consecutive random numbers. For all 196 columns from Follow-up 1, use F and R direct draws at fixed strides 2..256, both time directions, across the nine messages. This includes a step per row, packet or shuffle. Also test packed message-major starts for the left columns and packed message-major ends for the right columns, in each case with and without allocating a draw to c0. Use offsets from cumulative full or body lengths respectively, with either sign. Test every nonzero phase for each schedule using its precise powers of 16807. Calibrate any hit in the whole menu against 1,999 common symbol permutations fixing c0 as in Follow-up 1, Random(67312), plus-one tail <=.0005. Require planted verification per schedule and forward replay of all hits.

### Follow-up 6 — other framing positions and successive shuffles (fixed before running)

Last reserved .0005, one joint family. Require a complete new nine-label vector and a plus-one tail <=.0005 against 1,999 common symbol permutations fixing c0 pointwise, Random(67314). Coalesce identical target vectors while retaining origins. No c0 position eligible. Add to the previous 196 columns

* the first nine-value window at every possible start in every individual c0-free message, staying within the message, so a header or short designed block need not fill the whole message
* the 26 positions of the last row pair, indexed from its actual start and keeping only complete columns, and the same for each earlier pair counted from the end through the fourth, excluding c0
* one vector at each relative position −8..+8 about the first position of a message no longer shared with any other message (longest matching c0-free prefix plus one), keeping complete c0-free columns
* 9-grams of the shared prefix trie, keeping only nodes visited by >=2 messages. Serialize once per node in breadth-first or preorder, siblings in first-occurrence order. Also take the first occurrences of values within each ordinary left/right column in message order, concatenate these lists by distance on each side and take all 9-grams. These last targets model drawing once and copying.

For additional targets test F and R direct draws, plus F and R final-nine deals when distinct, both orders, all phases. For **all** targets test successive shuffled decks. Start with the posted full deck and s[82] forward or s[1] stepping backward (first new draws s[83] and s[0]). Test the original deck and 256 further descending shuffles per direction, F or R throughout, either preserving the last deck or restarting from identity each round. Also test the same on just the first 74 cards (restart from this ordered subdeck). Test every contiguous nine-card window within the resulting packs, forward and reverse, including across successive pack boundaries. Do not mix targets and c0, count no c0 positive control as new. Compare the union over both searches to the identical menu per relabeling. A null relabeling preserves shape, ties, opening copies and remaining c0-label reuse. Replay every hit with explicit draws or transpositions. This expends the remaining follow-up allowance.

### Independent check of Follow-ups 1–6 (fixed before running)

Re-evaluate the all-phase Eye predicates by splitting the state into high and low bits. Use no reduced basis. Independently index low-bit contributions to draws two through four, including modular wraps, then check every admitted state. Recreate the shuffled-tail constraints by locating each card in a mutable deck. Require agreement with the lattice results for every real hit including order, seed and provenance, test the c0 control and inject synthetic words for the stride schedules. Include the length ranges, rejection draws and the full substitution sphere. This is a replay, with no new significance claim.

### Follow-up 7 — arbitrary slot window (exploratory, fixed before running)

The all-phase tests so far take a nine-card deal from the tail. The successive-pack test covers all windows but only selected phases. Cross these two axes. For the posted identity-deck R shuffle, test all 75 contiguous nine-card windows per legal seed, all 88 distinct-valued left/right target columns from Follow-up 1, all 9! common message orders as the exact null. Require exact ordered agreement and report the fraction of orders with any such match, the individual column fractions and all seed relations as in B. Include c0 as control only. A 64-bit rolling XOR of fixed per-card tags can reject nonmatching sets safely, provided every candidate is compared exactly. Confirm hits by full ordinary Python shuffles. Check the optimized path against ordinary shuffles on selected whole decks and a known nine-card deal at each window. No primary error allocation remains, so any positive here would be exploratory only and need independent prediction. Aim for every seed, publishing the actual covered interval and treating the rest as UNKNOWN if unfinished by the time budget.

Implementation detail during Follow-up 7. The running filter uses 32-bit tags in place of the proposed 64 bits. Setup regenerates tags until all target sets have nonzero hashes with distinct low 13 bits. Equal sets necessarily reach the exact comparator. Shorter tags can add false candidates only, and the script records their count after exact comparison. Nothing in the menu or decision changes.

## What was run

All code is in `scripts/work/W673/`. From the repository root, using the existing Python 3 standard library and Apple clang++ with C++17 and -O3, run

```sh
for job in main replay phases calibrate ranges contexts exception spaced frames check
do
  python3 -B "scripts/work/W673/$job.py" || exit 1
done
python3 -B scripts/work/W673/windows.py first
python3 -B scripts/work/W673/windows.py second
python3 -B scripts/work/W673/report.py
python3 -B scripts/work/W673/orders.py orders
python3 -B scripts/work/W673/orders.py orbit
python3 -B scripts/work/W673/orders.py combine
python3 -B scripts/work/W673/test_orders.py
```

Run the two window halves in sequence for reproduction. In the measured run the halves overlapped after compilation. The Python drivers compile their helpers under `generated/work_W673/` and write receipts to `results/work/W673/`. At most two compute jobs overlapped. NumPy was unavailable to the Python on PATH. No installation or download. The times below are elapsed seconds per search, excluding compilation and Python preparation unless indicated. Overlapping times do not add to wall time.

* `main.py` calls `deals.cpp` (109.42 s) and `streams.cpp` (32.02 s). Each target set has a bit, intersected as the cards are dealt. An empty intersection cannot recover. Nine distinct cards contained in a nine-card set must exhaust it. The stream search indexes each target by its first pair, then verifies every remaining draw. D denotes `int(n*(s*4.656612875e-10))`, the positive-value form of K=5. F and D are usually identical. The nominal menu counts both.
* `replay.py` (14.52 s) checked all 1,036 labels by CSV and reconstructing triangles from the physical JSON rows. Its shuffle check turns each requested card into a required swap index by tracking earlier transpositions. The first two indices give intervals for the first state and its successor. Split by the wrap count between them, then filter the surviving states through the other seven intervals. The stream check uses one modular jump, Schrage updates and byte searches in both directions. `calibrate.py` and `calibrate.cpp` (6.27 s) directly checked the two observed event types on fresh anchors.
* `basis.py` and `lattice.h` implement the all-phase filter for the six same-named Python/C++ driver pairs below. For sampled states at offsets u starting at zero, the first six states lie in the integer lattice generated by the row (16807^u mod p) and p times each unit row after the first. Its determinant is p^5. Exact rational basis reduction shortens the search. Check each resulting basis B for the congruences, determinant and B C = p I with integer C. Each required digit gives an inclusive integer state interval by monotonicity. For any compatible row x the coefficients x C / p must be integers. Bound each coefficient by extrema on that six-dimensional box and enumerate every integer vector inside those bounds. Verify the canonical states and remaining digits, including any rejection suffix. No sampling or solver cap. Inverting tail deals uses the forced draw indices, with the card in the highest active slot moving into the vacated position.
* `check.py` / `check.cpp` (80.24 s search, 87.82 s with preparation) instead split the first state as 2^18 b + j. For each high block intersecting the first interval, subtract the contributions of b modulo p from intervals 2–4. Index j by the top six bits of each of its three contributions. Visit every overlapping bin, splitting wraps, and check full modular products. The packed schedules here use signed powers directly. The two independent searches agree on all **1,329,831** feasible queries including the known positive, with **19,080** additional boundary and planted checks. They use the same public targets, including the same Follow-up 6 target builder.

## Results

### Original prediction

The full lengths are 99, 103, 118, 102, 137, 124, 119, 120, 114. Their last symbols are 48, 18, 34, 16, 24, 70, 28, 30, 41. The 30 distinct-valued columns after c0 are

```
28 34 36 50 51 53 54 57 60 62 65 67 69 75 76
77 78 79 80 83 85 87 89 90 91 92 93 95 96 98
```

**B.** Zero of these 30 sets is dealt at 74..82 in any order by any of the 2,147,483,646 seeds. Hence 0/362,880 orders have a new hit. That fraction measures the null event rate. The upper tail for an observed absence is 1. I labeled the raw fraction in the receipt `null_event_rate` after the run to avoid confusion with that tail. There are no new seeds on which to test relations. The only control match is the natural c0 vector at 234899046, with required j values 33,77,27,34,63,76,36,27,50. The eighth draw needs slot 27 because card 80 moved there on the third draw. The independent all-order lattice pass covers 31 × 9! = 11,249,280 tuples and agrees. See `deals.json`, `replay.json` and `phases.json`.

**A/C.** Of 2,949,846 nominal comparisons per anchor, only the following two targets matched. Null counts are anchors with any hit in that group. Six A4 trials include both anchors. All others have 8,194 starts/directions per range and law.

| Group | Comparisons | Eye settings matched | Null anchors / 9,999 |
|---|---:|---:|---:|
| A1 lengths | 393,312 | 0 | 0 |
| A2 final symbols | 24,582 | 0 | 0 |
| A3 rows and pairs | 663,714 | 9 | 7,268 |
| A4 common 66,5 at boundaries | 6 | 0 | 7 |
| A5 common 66,5 anywhere | 24,582 | 6 | 8,540 |
| A6 seven longer shared prefixes | 172,074 | 0 | 6 |
| C all 68 repeated-value columns | 1,671,576 | 0 | 0 |

All hits below are (first t, direction), with aliased rules grouped. The target and group tails include the full offset and law choices.

| Target | Forward | Backward | Target tail | Group tail |
|---|---|---|---:|---:|
| 66,5 in 0..82 | −1332 F/D/R | −1304 F/D, 377 R | .8541 | .8541 |
| Pair counts 4,4,5,4,6,5,5,5,5 in 4..6 | −2034 F/D, −839 F/D/R | −1903 F/D, −971 F/D | .7268 | .7269 |

In the fresh 19,999-anchor check, any occurrence had plus-one probability .85295 and .72670 respectively. At least three distinct header occurrences had tail .30745. At least four pair-count occurrences had tail .04110, a retrospective diagnostic after selecting that target and range. It earns no credit under the fixed rule. The geometry is highly constrained. Each complete pair holds 26 trigrams, so the pair counts already follow by rounding full lengths up to a multiple of 26 and dividing by 26. See `streams.json` and `calibration.json`.

### Follow-ups 1–6

No new Eye hit in any row. Each control count is a count of **whole menus** with at least one match. A zero null count without a real match supplies no positive evidence. Each receipt records all control hits, including aliases. The column index in these files is positive for left offsets and negative for distances from the end where a signed index is used.

| Driver / receipt | Settings per packet | Null menus with hits | Positive checks | Search seconds |
|---|---:|---:|---:|---:|
| 1 phases | 1,528 column, 96 length | 0/999, 0/999 | 12,000 | 11.04 |
| 2 ranges | 119,990 | 8/1,999 | 13,952 | 37.22 |
| 3 contexts | 139,672 | 0/1,999 | 1,978 | 68.39 |
| 4 exception | 849,624 | 18/1,999 | 360 | 510.54 |
| 5 spaced | 201,488 | 4/1,999 | 26,300 | 156.27 |
| 6 frames | 17,444 all-phase plus 1,715,927,152 fixed-pack comparisons | 0/1,999 | 32 pack windows | 25.77 |

1. The 98 positions from each end include 30 and 58 distinct-valued columns respectively. Twelve of the 96 original length tests have impossible bounds and are counted in the nominal menu only.
2. The 11,999 admissible range choices cover both length conventions after translation. The ten null matches in eight packets all involve deals without replacement. Each was replayed directly.
3. Reusing the posted deck, changing the order of the 82 legal successors or allowing up to two rejected draws did not explain a column.
4. Even **eight of nine** correct labels did not occur for the tested direct draws or deals. There were 578,592 candidate direct vectors and 271,032 injective deal settings, counting both directions and laws. Twenty null settings passed in eighteen packets.
5. The 255 nonunit constant strides and eight packed schedules take 383.36 s including the construction and checking of 263 bases. All four control hits occur at constant strides.
6. First unshared full indices are 25,25,25,6,10,6,21,21,21. There are 2,659 unique nine-label targets after coalescing origins. None occurs in 645,328 pack windows, including cross-pack windows. Replaying a boundary-spanning sample on each of the 32 paths checks the state and deck updates.

### Follow-up 8 — can one processing order explain multiple targets? (exploratory, fixed before running)

The 44 non-c0 unordered matches in Follow-up 7 use 44 different orders. Check whether the generator could service more than one target if the author processed messages in a common hidden order. Cross the complete window results with the repeated-column mechanism. For each of the 196 c0-free columns and c0, enumerate every distinct ordering of its multiset as a nine-draw F, D or R direct output, all states. Expand ties back to message permutations exactly. For each of 9! common orders count distinct targets with at least one match by either mechanism, coalescing different rules or seeds for the same target. Report the counts at natural order, conditional on a c0 match and over the full permutation null, including the fraction with two or more targets. Independent free seed per target is a deliberate relaxation. A necessary condition for a common order is at least two distinct targets at that order. This test is descriptive only. No credit for selecting a different order for each column. Replay direct matches and check all orders compatible with the c0 shuffle independently by the split-state method.

### Follow-up 7

Every legal seed was run. The two halves took 1,404.35 and 1,405.49 s concurrently. For each of the 82 draw numbers the state is linear in the seed modulo p. `windows.cpp` advances all 82 states by their own increments from one seed to the next, uses the exact posted integer rounding and swaps the card tags. The two halves tested **161,061,273,450** contiguous windows, each against the entire target bank. All 75 planted windows and 8,233 whole-deck checks passed. Exact comparison rejected 3,345 hash coincidences. `windows.py` replayed all 46 true set matches using ordinary shuffles. `report.py` independently traced each output backward through the swaps and walked all 2,000,001 stream positions for the relation check.

* **Natural order has no new match anywhere in the pack.** The 88 other columns produce 44 matches under 44 different orders. The any-hit null rate is 44/362,880 = .00012125. It describes how rarely a randomly chosen order would match. The observed natural-order statistic is zero.
* Of the 88, 48 have no match, 36 have one order, and four (28, −9, −54, −71) have two. No new seed meets any declared relation. The only other tail-window hit is the right-aligned 79th column, at seed 2091732171 under order 8,0,2,5,3,7,1,4,6. The c0 control has two matching orders. Only 234899046 at slot 74 gives natural order. The other, 1374603324 at slot 70, needs order 3,1,5,0,8,7,4,6,2.
* [Every window match and its null rates](../../results/work/W673/window_hits.csv) lists the zero-based window start, seed and message indices. Negative k counts from the end with −1 last. See also `windows_first.json`, `windows_second.json` and `windows.json`.

Follow-up 8 implementation control, fixed after the two direct null results. Plant direct words at state 1, p−1, 234899046, all eight wrap-crossing starts and the first eight positive starts giving repeated labels for each rule. Scramble each synthetic word cyclically. Both searches must report the original state and rule for every plant, including words with repeated elements. No new target test.

### Follow-up 8

**Zero of 362,880 common orders fits two targets.** Among all 197 targets including c0, 362,834 orders fit none and 46 fit one. Both orders fitting c0 fit only c0. This rules out a single alternative message order as the missing link even if each target gets a fresh seed. It applies to the posted R shuffle at any contiguous window and the three consecutive direct-draw laws.

The two methods agree that no target multiset is generated by nine direct draws. `orders.cpp` used 135,811,626 distinct order/law queries in 45.44 s. `orbit.cpp` (55.21 s) instead accumulated rolling sums of tags over the whole cycle and checked sorted vectors exactly, rejecting 259 tag collisions. Unlike XOR, addition accounts for repeated labels. `orders.py` checks the period by verifying 16807^(p−1) = 1 mod p and a result different from 1 at exponent (p−1)/q for every prime divisor q of p−1. `check.cpp` also agrees on all 1,182 direct tests for the two orders compatible with c0 in 0.43 s. See `orders_direct.json`, `orbit_direct.json` and `orders.json`.

Both implementations recovered all 57 planted words, 54 containing repeats. All 107 matching seed/rule/word triples including aliases replayed. The planted-only runs took 9.69 and 53.23 s (`test_orders.json`).

## Limits

These are finite tests conditional on the published procedure. The all-order statement covers complete nine-label columns counted from either end, c0, the posted descending identity shuffle with R and a contiguous window, and nine consecutive F/D/R draws. It allows unrelated seeds at different targets. It does not extend to different orders per column, noncontiguous deck choices, other generators, or labels transformed by a cipher. The one-exception, context, stride and unknown-length tests have narrower order and menu limits. Uniform nonzero seeds and permutations measure coincidence under those choices only. The original discovery process for c0 is unknown here. The data were exposed throughout. No fitted cipher key, plaintext candidate, readability selection or gate was involved.

## Next

Stop this item here. Every legal seed and common message order is exhausted for the direct column and posted contiguous-deal question. The strongest relaxation still gives at most one column per order. Further changes would need a reason to choose a different generator, a noncontiguous dealing rule or an intervening encoding. None is singled out by these results.

WORK_SUMMARY id=W673 verdict=NOTHING readable=no gate=none eye_data=yes minutes=51
