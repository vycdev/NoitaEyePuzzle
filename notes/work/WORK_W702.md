# W702 — Do neighboring deck slots behave like the same letter? (Codex worker, GPT-6, 2026-12-14 09:36:43–10:31:05 UTC)

## Result

Grouping neighboring or regularly spaced slots in the full deck D gave 3, 1, 1 and 4 cross-panel matches after the shared starts. All four adjusted p values were 1, and no primary layout had three disjoint contributing panel pairs.
The screen caught all 128 uniform-choice plants and flagged no paired controls. In a separate test it missed every plant that reused a favorite card whenever possible.
Trying all 83 cuts gave no lead. The apparent excess over shuffled panel order disappeared when controls preserved the 15 exact raw triple pairs.
The sampled Kalevala passages repeated triples far more often than the eight primary groupings permit. This limits those specific source models and leaves other ways of assigning cards to letters open.

## Test as fixed before running

See the [primary counts and panel deletions](#primary-screen), [matched sensitivity experiment](#follow-up-d--matched-panel-histograms) and [limits](#limits).

* This is the structural screen in [batch 37](IDEA_QUEUE.md#batch-37-2026-12-14t090730z-ranking-job-by-worker-5). Targeted checks of notes/IDEAS.md and data/research-map.json for 234899046, D9, shuffled heads, grouped/slot/deck/triple homophones found no exact prior test. A51 tried eight literal 3×27+2 books. [W672 G](WORK_W672.md) assigned names and tested selectors. [W683 H/I](WORK_W683.md) dealt with successor ranks, [W679](WORK_W679.md) with starts, [W680](WORK_W680.md) with conditional link counts. Here the primary prediction is an excess of cross-panel triples in four **unnamed**, static slot partitions of the full deck after cutting all starts. All panels have been exposed previously.
* Use data/derived/messages.json and separately reconstruct from data/derived/trigrams.csv, E1 W1 E2 W2 E3 W3 E4 W4 E5. c0 is the deal. Check the Park–Miller generator (seed 234899046, multiplier 16807, modulus p=2147483647, advance before each swap i with floor((i s + floor(p/2))/p), i=82 down to 1 from identity) against results/work/W671/deck.json and W678's deck_from. Verify D9 after nine swaps and D after 82, states 1465118639 and 278659395, both tails equal to c0, next singleton leaves D unchanged with state 1914101305.
* Keep c26 to end only. Use previously published c1 lengths from W680 minus 25, verify against both inputs. In each B = D,D9 find i with B[i] equal to label. Assign group floor(Ai/83) (block) or i mod A (mod), A = 27,30. Count **every** pair of length-three windows (overlaps allowed) from different panels, once per unordered panel pair, whose groups agree in order and whose raw labels disagree at **each** coordinate. Do not cross boundaries. Compare direct tests with group equality followed by inclusion-exclusion on raw-coordinate matches. Keep all 36 pair totals, sums and all nine sums deleting one panel.
* Before Eye scoring, use Python Random(702) as specified by this batch. Iterate EN27 then FI30, block then mod, 32 packets per cell. Use data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt in full, uppercase, runs outside A–Z (also ÅÄÖ for FI) become one space, space last. For each packet draw nine independent uniform valid substring starts at retained lengths, shuffle group IDs once in alphabet order, then draw uniformly from that group's slots in ascending order excluding the previous slot, resetting per panel. Use D. Keep the same slot paths for a control emitted on D with a uniformly shuffled first 74 cards. In both cases the tested book is D. Draw 999 fresh uniform head permutations per packet, shared across the pair, preserving tail and wire. Compute inclusive upper p=(1+#null≥observed)/1000. Require ≥24/32 detections at p≤.0025 and ≤2/32 control flags per cell. Otherwise report that cell underpowered. No fitted recovery test.
* Then use 9,999 new uniform head permutations, shared across eight settings, fixing the last nine slots and every wire. Use one common randomized order of the 74 labels for both decks since they have identical head sets. Use inclusive plus-one upper tails and Holm at .01 over eight, including underpowered cells. Credit D only with power, corrected pass, strictly higher raw count than matching D9 and at least three vertex-disjoint positive panel pairs (exact maximum matching). D9 is a comparator. Report deletion of the most incident panel and of the largest single pair, breaking ties in natural order. Recompute that maximum in each permutation for sensitivity tails. Also give fixed deletions as descriptions. No additional discovery via deletions. A failure only concerns this statistic under this calibration. No independence of windows, naming, selector fit or decoding.

### Follow-up A — replay and finite conditional mean

Fixed during calibration, before the Eye count. Recreate both decks by following individual labels, independently parse CSV and replay the random choices and panel-pair counts for every observed setting and every primary Eye shuffle. Use a third count based on an index of raw middle-label pairs whose labels are distinct, then test only endpoints for eligible middle pairs. Check inclusive ranks and Holm by threshold sets and independently brute force matching witnesses. Check synthetic slot, source and selector paths and both unshuffled arms by direct Python window enumeration with NumPy. Include adjacent/overlapping, identical and fully conflicting small examples.

For each of four distinct uniform-head nulls, compute the **exact** conditional mean of the primary count. Each eligible comparison requires that the edges between opposed labels have equal groups. Collapse connected components, condition on fixed tail labels, then count injective head-to-slot assignments using falling factorials with capacities reduced for each earlier component. Sum probabilities, not independent trials. Check against exhaustive small shuffles and report deviations of empirical means in simulation standard errors. Split by number of tail labels and report comparisons impossible for every head. This checks the null and whether the fixed deal dominates. It adds no rejection rule.

### Follow-up B — arbitrary choices of copies and order information

Fixed after the primary result. If one favorite card is reused, genuine repeated letters can be invisible to the all-different count. The sum over **all** equal group triples, including raw matches, is exactly invariant to any such choice under a fixed disjoint partition with one group per letter. It is also invariant to renaming letters. Separate this sum into buckets by 0,1,2,3 raw differences. Under head shuffles the zero bucket is constant. Under any selector the total must equal the corresponding plaintext triple count. The distributional comparison differs from the literal book search in IDEAS item 98 and [the October source screen](../HOMOPHONIC_KALEVALA_SCREEN.md).

* Use c26 and the same eight cells only. Compare the total to 9,999 fresh common random heads. Also compare to 9,999 new packets, each panel independently uniformly shuffled subject to no adjacent equal raw labels (whole-panel rejection). The latter fixes every within-panel raw and group histogram and D/D9, testing ordering alone. Upper plus-one, Holm over 16. Treat as corroboration only with both corrected p≤.01, D>D9 and ≥3 disjoint contributing pairs with at least one unequal coordinate. No primary regrading.
* First simulate 128 fresh packets per cell, same source and common naming as the primary. Test three policies coupled on the text and names. Uniform as before, round robin by occurrence of each letter resetting at each panel, and always the first available slot (favorite). Require no raw doubles and exact recovery of the supplied group sequences. Recount equal-group totals independently from source letters. For each policy also emit the same paths on one shared random head. On each wire use 999 head shuffles shared across paired arms, comparing both original and inclusive counts in the true cell at .0025. For the order control use 999 panel shuffles on each plant. Use the same 75% detection and 6.25% false flag limits where paired. Order controls test a different null, so a scrambled book is **not** a negative for order. Check order tails on a separate exchangeable no-double shuffle of each planted wire (its rank among the other draws and itself). Use Python Random(702) with distinct 64-bit child seeds by stage, cell and packet in script order. Report sensitivity, with no universal claim for arbitrary selectors.
* Compare the eight Eye totals to a further 16,384 independent book packets per language via lower inclusive plus-one tails, Holm .01 over eight. This only tests those source distributions in the specified static partitions. Report how many individual panel deletions preserve any separation, using the minimum book score and maximum Eye score over all single deletions as a conservative descriptive check. No language identification and no extrapolation to all natural text.

**Follow-up B implementation check.** Whole-panel rejection may be expensive for a favorite card. Before observing B's results, specify an equivalent fallback for any unfinished synthetic calibration. Keep the same cases and random seeds. Sample successively from remaining cards excluding the previous label, correcting the probability of each full path by rejection. With n cards initially, after a choice let t cards remain and let r of those share the chosen label. The proposal multiplies the ordinary probability of a legal permutation by t/(t−r) for the next draw. Accept that step with probability (t−r)(n−1)/(t(n−1−r)), skipping the terminal step. This is at most one. After cancellation the remaining product depends only on the multiset of r values (each frequency f contributes f−1 through 0). Thus accepted legal orders are uniform. A dead end is rejected. Check by exact small enumeration and calculate original expected proposal counts by inclusion-exclusion. Capped draws earn no credit. If used, keep the direct sampler for the actual wire. This changes neither the target law nor the test.

### Follow-up C — an arbitrary origin for the printed alphabet

Fixed while B simulates, before any shifted Eye grouping. A physical pack might have been cut anywhere. Allow a **single common** origin t=0…82, applying the same two layouts to (i−t) mod 83 with the original deck and wire fixed. Include the old origin and compare reversed layouts for partition aliases by equality matrices, with no new test for a reversal if it is already present. No changes to c26, the alphabet menu or the all-different count. Take the maximum over all 83 origins for each cell on every wire and every head shuffle. Report the first maximizing origin, all ties, all 83 counts, its positive pairs, and maximum after dropping its largest panel (reselect the origin for the deletion statistic, with each origin trimming its own maximum). No use of deletion for discovery.

Before scoring, try 64 independent packets per cell, true offset uniform in 0…82 before the packet's normal draws, primary uniform selector using slots in ascending physical order. Same paired sham, 999 shared shuffles, compare **maxima**, p≤.0025, power ≥48/64 with ≤4/64 flags. Track recovery of the true offset as unique or tied for diagnostic purposes. Then 9,999 shared head shuffles of the Eyes, Holm .01 over eight max tests. A follow-up lead needs power, corrected pass, ≥3 disjoint contributing pairs at first maximum and D maximum strictly above D9 maximum. Validate with the original counters across all 664 observed settings and sample shuffled maxima. Use Random(702) child seeds as recorded in code. The max test is exploratory given the origin-zero result.

### Follow-up D — how many planted repeats can the test see at the observed frequencies?

Fixed before simulating. The primary power benchmark may be too easy because the books have very common letters. Test the original all-different count at the **exact observed 83-label histogram in each c26 panel**, including missing labels, and no raw doubles. Discard all original order. This follow-up uses nominal D and the four original partitions only. It is a synthetic sensitivity study, with no new Eye test or key inference.

* In a random round-robin tournament of nine panels (randomly permute the panel identities and round order), use the first 0, 3 or 9 rounds and then two complete cycles for doses of 0, 12, 36 and 72 prescribed cross-panel triple pairs. Each round pairs eight panels once. Within each prescribed pair, sample three aligned raw card pairs without replacement from the remaining occurrences. Give each ordered pair of occurrences with equal group equal probability, **allowing identical labels**, excluding a raw double within a block. Restart the packet on exhaustion. Shuffle blocks plus singletons independently in each panel by uniform item shuffles rejecting raw doubles at joins. Verify the panel histograms, designated window positions, group agreement and absence of doubles. Up to 1,000 packet proposals and 10,000 join shuffles per panel per proposal. Report caps and restart rates. Keep the 0 dose as a matched order control.
* Use 128 fresh packets per dose and cell, Python Random(702) with a separate child stream in the code. Repeat the 999-head true-cell calibration, reporting p≤.0025, incidence of ≥3 disjoint pairs, and the stricter combination p≤.001 (sufficient for Holm eight at .01), matching ≥3 and D>D9. Compare each to the same wire relabelled by a uniform head permutation. Report the first tested dose achieving ≥96/128 primary detections with ≤8/128 sham flags, conditional on successful generation and ≤8/128 null-dose detections. No interpolation or claim of a universal threshold. Validate sampled arms by independent pair counting. Compare guaranteed all-different hits to actual totals to expose the cost of the raw mask.

### Follow-up E — can unequal widths rescue a printed alphabet?

Fixed before computing any variable-width bound. The equal-width layouts leave open different copy counts. W672 G tried frequency allocations with fixed names and selectors. [HOMOPHONES](../HOMOPHONES.md) imposes specified plaintext alignments. Here use the inclusive cross-panel statistic, no assumed alignments and no fitted segmentation. Treat slots in circular order stepping by 1 for block or by A for mod. Since 83 is prime, each is one ring, and each original group is a consecutive interval on its respective ring. Allow **every** segmentation into contiguous nonempty groups of length at most h, any common origin and any order of the groups. Check h in 4,6,8,10,12, D/D9, EN27/FI30 and block/mod. A bound that even drops the exact number of groups is conservative.

* For two raw triples to name the same letters, every opposed pair of slots must be in one group. For h below half the circle this forces the entire shorter arc between them to have no cut. Reject a comparison if its union of forced links contains h consecutive links. Two retained comparisons are incompatible if their combined union has such a run. Greedily partition comparisons into cliques of incompatibility (in increasing and decreasing degree order and in natural order, keep the smallest valid bound). At most one comparison in each clique can occur, counting multiplicity. This gives a simultaneous **upper** bound on the number of repeated letter triples. Do not recover or select any grouping, mapping or plaintext. Report both the simple bound and the clique bound, documenting enough to reconstruct and verify each certificate. Replay all individual and paired exclusions used in the certificates by a separate interval test. Check against exhaustive small rings and sampled legal full-sized segmentations.
* Use B's independent book ensemble and its identical seeds. Compare each upper bound to the corresponding lower tail with inclusive plus-one and Holm .01 over 40. A low result limits that **source law** for every partition covered. It cannot implicate D. No discovery credit from this exploratory check. Keep nonsignificant bounds inconclusive. The primary head null and decision remain unchanged.

### Follow-up F — what makes the order null look unusual?

Fixed after B showed order rejections despite no corrected head success. All eight groupings include the same 15 exact raw triple pairs. Distinguish their effect from new information in the groups. Use **two** stricter order controls, 9,999 accepted packets each, c26 and the same eight inclusive counts. In both, preserve all original occurrences of cross-panel shared raw triples and reject a packet if it gains even one additional raw triple pair. Use the same packet across the eight cells. Upper inclusive plus-one with Holm .01 over these 16 checks. Compare specifically to the five order rejections in B. Call an order result robust only if both new corrected tests pass. This remains diagnostic and cannot override a failed head test.

1. Pin all positions covered by exact shared triples. Uniformly permute the other occurrences per panel, rejecting raw doubles and then rejecting any new cross-panel triple pairs. This preserves coordinates as well as histograms.
2. Keep the entire raw directed bigram multiset in each panel and both endpoints. Merge the two edges of every shared triple into a path, taking the transitive closure when edges overlap. Treat each resulting path as a single edge with its own expansion. Uniformly permute outgoing lists at every vertex, starting at the original first label. Accept only if the resulting walk uses all edges. Expand paths and apply the same packet rejection. This samples labelled Euler trails of the compressed graph uniformly since each complete trail specifies its outgoing orders. This null explicitly treats the fixed path tokens as distinguishable. Their coordinates may move.

Use Python Random(702) child seeds. Cap each panel at 100,000 attempts per draw and each null at one million proposed packets. Verify the raw masks, endpoints where required, histograms, compressed trails and no doubles on accepted samples, enumerate a small Euler example, compare scores by direct cross-panel counts on selected draws. Repeat B's inclusive head values independently, including a separate shuffle series of 99,999 uniform heads with the same eight tests, Holm .01, to quantify the stability of D 30 mod's unadjusted .0232. No selection of a new cell or change to the discovery rule.

### Follow-up G — charge a match to one interval

Fixed after E and F. E ignored the total of 83−A within-group links. Tighten the three largest caps h=8,10,12 by using that budget. Separately test the two **multisets of widths** of W672 G's 83-slot English and Finnish frequency allocation, on the block ring, any order, circular shift and naming. Reproduce that earlier largest-remainder calculation from raw uppercase book character counts as W672 did. This special profile constrains widths only, without imposing its names, exact text, selector or descending order. Use the same independent book draws for the triple-count comparison. No allocation inference.

* Remove the 15 fixed raw matches and charge each other comparison to its longest required coordinate arc, breaking ties in coordinate order. In any valid partition a matched comparison must be charged to exactly one actual interval I of the partition. For each possible I, discard demands crossing either end of I. Cover the remaining comparisons charged inside I by incompatibility cliques as in E. Use the smallest of first-fit in natural, increasing and decreasing global degree order, with clique legality independently checked. This gives an upper weight w(I). Never choose a segmentation.
* Bound the sum of those weights for any A disjoint intervals covering 83 slots. For each integer λ from −500 to 0, assign slot i the maximum of (w(J)−λ)/|J| over intervals J containing i. Add the 83 prices plus Aλ. Take the smallest valid bound using exact arithmetic. Also bound by maximum total of the best weights of each size under the count and size budgets alone (no locations retained). For the W672 profiles only allow supplied sizes, summing at most the top k weights for a size of multiplicity k. Add back 15, round down, and intersect with E's upper bound at that cap, recomputing E if needed. Validate against legal toy partitions and full-sized examples. Compare by lower inclusive plus-one and Holm .01 across 24 cap cells and four profile cells. No additional discovery or cipher rejection. Stop here after verification because the next step of selecting actual boundaries or letter assignments is outside this screen.

## What was run

[Scripts](../../scripts/work/W702/) and [receipts](../../results/work/W702/) are self-contained apart from the stated repository inputs and W678 loader/deck helper. I used the preinstalled eyeloop Python 3.12.15 with NumPy 2.5.4 and Apple clang 21.0.0. Python Random(702) drives the declared primary sequence. B uses 512 64-bit child seeds followed by separate book and null seeds. C, D and F separate streams by the strings in the scripts. B and F's C++ order samplers take 64-bit Python seeds and use mt19937_64 with rejection before reducing modulo the draw range. The four cell indices 0 to 3 mean 27 block, 27 mod, 30 block, 30 mod throughout. The data and build hashes are in [audit.json](../../results/work/W702/audit.json) and [manifest.json](../../results/work/W702/manifest.json).

The 33 JSON receipts total 2,100,983 bytes, largest 216,428 bytes. The manifest includes the hashes of the four temporary shared libraries before cleanup. The commands below rebuild them and reproduce the completed calculations from the repository root. They can run serially. During the work at most two heavy processes ran together.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export TMPDIR="$PWD/generated/work_W702" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W702/modules"
mkdir -p "$TMPDIR" results/work/W702
s=scripts/work/W702
for name in triples spectrum phase conditioned
do
  clang++ -O3 -Wall -Wextra -std=c++17 -shared -fPIC "$s/$name.cpp" -o "generated/work_W702/$name.so"
done
python "$s/screen.py"
python "$s/replay.py"
python "$s/conditional.py"
python "$s/acceptance.py"
python "$s/selector.py" fast 0 1 2 3
python "$s/selector.py" compare
python "$s/phase.py" 0 1 2 3
python "$s/phase.py" compare
python "$s/dose.py" 0 1 2 3
for b in D D9
do
  python "$s/width.py" "$b"
  python "$s/charge.py" "$b"
  python "$s/archive.py" "$b"
done
python "$s/width.py" finish
python "$s/charge.py" finish
python "$s/conditioned.py"
python "$s/verify_proofs.py"
python "$s/check.py"
```

| Computation | Approximate elapsed seconds per completed invocation or cell |
|---|---|
| Primary calibration, then Eye screen | 74.2, 9.1 |
| A full independent replay, exact expectation and small checks | 497.9, 8.7 |
| B acceptance audit, selector controls, comparison | 22.1, 297–420 per cell, 64.8 |
| C cut calibration, comparison | 35–44 per cell, 12.7 |
| D matched repeat experiment | 41–43 per cell |
| E certificates, source replay | 40–41 per deck, 22.7 |
| F two conditional order tests and larger head check | 42.4 |
| G interval scores, source replay | 44–45 per deck, 22.6 |
| Independent proof export, verification | 32 per deck, 11.2 |

The first calibration failed to serialize a NumPy integer before reaching Eye scoring. I converted the count to a Python integer and replayed the same seed. In B I interrupted the initial synthetic order simulation before any cell report. Direct rejection would require an expected 10.36 billion panel proposals just for the favorite policy, with roughly nine expected million-attempt overruns. The specified corrected proposal reduces the expectation to about 196 million. Exact enumeration of 171 legal small orders verified uniform mass. I reran all four B cells with it and kept direct rejection on the Eyes. A missing import in follow-up D was fixed before any measured cell. No interrupted result was graded. No final cell capped.

## Results

### Primary screen

Both input routes give the nine dealt cards 50 80 36 76 63 34 27 77 33. All rounded draws, both stops and the singleton agree with the specified values. The c26 suffixes have lengths 73 77 92 76 111 98 93 94 88, totaling 802 cells. There are 784 windows and 272,588 cross-panel comparisons, of which 262,410 differ at all three coordinates. All eight group partitions are distinct as equivalence relations. For the two decks the uniform null is identical within a layout, since the free label set and the ordered fixed tail coincide.

**Before Eye scoring**, all 128 plants attained the minimum possible p=.001. None of the 128 paired controls was flagged. Each cell cleared the power requirement. These observations refer to four finite calibrations, with no claim of perfect population power.

| A and layout | Plant min / median / max | Paired control min / median / max | Minimum control p | Plant / control flags out of 32 |
|---|---|---|---:|---|
| 27 block | 175 / 246.5 / 363 | 0 / 4 / 20 | .123 | 32 / 0 |
| 27 mod | 129 / 242 / 355 | 1 / 4 / 11 | .028 | 32 / 0 |
| 30 block | 76 / 112 / 151 | 0 / 3.5 / 13 | .010 | 32 / 0 |
| 30 mod | 48 / 121.5 / 210 | 0 / 2.5 / 9 | .032 | 32 / 0 |

**Observed counts.** The null intervals span the empirical middle 95% of counts. Matching columns give the maximum number of positive pairs with no panel in common. Every adjusted p equals 1.

| Layout | Null mean [range] | D | p | Matching | D9 | p | Matching |
|---|---|---:|---:|---:|---:|---:|---:|
| 27 block | 4.608 [1,10] | 3 | .8200 | 2 | 5 | .4817 | 2 |
| 27 mod | 4.351 [1,9] | 1 | .9846 | 1 | 4 | .6142 | 2 |
| 30 block | 3.024 [0,7] | 1 | .9401 | 1 | 0 | 1 | 0 |
| 30 mod | 2.941 [0,7] | 4 | .3442 | 2 | 3 | .5496 | 2 |

Only the two 30-group scores rose from D9 to D. In the largest D count, two of four matches use the very same raw triples **34 60 63** and **48 54 55**. E4 c29 matches E5 c38, and E4 c38 matches E5 c29. They count twice by definition but give just one panel pair. Removing E5 leaves one hit. The [hit list](../../results/work/W702/conditional.json) includes zero-based c positions for all matches.

**Counts remaining after removing one panel.** Subtract a cell from the full score to get that panel's contribution. Last two columns give remaining count and unadjusted sensitivity p after deleting the largest incident panel or single pair respectively. Each null draw loses its own largest contributor. All 16 sensitivity p values exceed .5 before adjustment. [All 36 pair contributions and nine deletion ranks for each cell](../../results/work/W702/eyes.json) are in natural order.

| Cell | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Largest panel removed | Largest pair removed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| D 27 block | 2 | 3 | 3 | 3 | 3 | 2 | 1 | 2 | 2 | E4 1 (.8502) | E1–E5 2 (.7976) |
| D9 27 block | 3 | 5 | 3 | 3 | 5 | 5 | 4 | 5 | 2 | E5 2 (.5875) | E1–E5 3 (.6176) |
| D 27 mod | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | E4 0 (1) | E4–E5 0 (1) |
| D9 27 mod | 4 | 4 | 3 | 3 | 2 | 4 | 3 | 4 | 1 | E5 1 (.8345) | E2–E5 3 (.5744) |
| D 30 block | 1 | 1 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | W2 0 (1) | W2–E3 0 (1) |
| D9 30 block | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | none 0 (1) | none 0 (1) |
| D 30 mod | 4 | 4 | 4 | 2 | 4 | 4 | 2 | 3 | 1 | E5 1 (.6358) | E4–E5 2 (.5245) |
| D9 30 mod | 3 | 3 | 2 | 3 | 3 | 2 | 2 | 2 | 1 | E5 1 (.6358) | E2–E4 2 (.5245) |

### Follow-up A — independent checks

The direct route indexes windows by their middle group and tests both endpoints. The second route indexes whole group triples and adds the eight signed intersections of equality events. They agree by pair for all 256,000 calibration maps and 40,004 distinct-setting rows including the shared nulls. A separate NumPy implementation joined on unordered raw middle-label pairs, with opposite endpoints tested explicitly. It regenerated the 128 paired slot paths, checked 256 observed synthetic scores and reproduced all 256,000 calibration and 40,004 Eye count vectors. It also checked the inclusive ranks, largest-contributor tails and Holm corrections. Additional tests covered 208 small masked examples and 10,125 six-label exact assignment cases.

For a comparison using h distinct free labels, the denominator is the falling factorial (74)ₕ. Each equal-group component with k free labels assigned to a group with u free slots contributes (u)ₖ, then consumes k slots. A component containing two different fixed groups is impossible. Sum over group choices for components without fixed labels. There were 473 distinct component signatures including fixed-slot identities. Summing the resulting exact rational probabilities gives the expected score even when the comparisons overlap.

| Layout | Impossible among 262,410 | Exact mean rounded | Part from comparisons touching the tail | Sample minus exact in MC standard errors |
|---|---:|---:|---:|---:|
| 27 block | 115,675 | 4.59221 | 1.04295 | +0.69 |
| 27 mod | 6,059 | 4.37765 | 2.12687 | −1.21 |
| 30 block | 108,052 | 3.02000 | 0.76922 | +0.20 |
| 30 mod | 6,082 | 2.92509 | 1.46634 | +0.85 |

In 27 block, the fixed nine cards occupy three entire groups. A comparison involving just one distinct tail card has no possible partner for it, ruling out all 95,132 such comparisons. The mod layout spreads those cards across groups. Thus the same deal has quite different effects across layouts. The shuffle and exact means reflect those constraints.

### Follow-up B — separating group repetition from card choice

The inclusive count is the actual repeated-letter triple count **if** every card has one stationary meaning and each letter has one disjoint group. The raw mismatch mask can remove any repeat that reuses a card. This distinction mattered on planted packets.

| 512 packets per policy | Masked head detections / sham flags | Inclusive head detections / sham flags | Inclusive order detections / null flags |
|---|---:|---:|---:|
| Uniform | 512 / 2 | 512 / 3 | 512 / 2 |
| Round robin | 512 / 1 | 512 / 3 | 512 / 3 |
| Favorite | 0 / 1 | 0 / 0 | 512 / 0 |

All four cells behaved the same on detections. No cell had more than two flags per 128 controls in a column. Under the favorite policy, most repetitions use **identical** raw triples. Even the inclusive head test then lacks power because shuffling a head preserves those matches. For example, 27 mod had median 850.5 identical matches and zero masked matches on favorite plants. The order control changes those repetitions. See the packet records in selector_0.json through selector_3.json.

| Grouping | Counts by 0 / 1 / 2 / 3 unequal coordinates | Total | Head p | Order p | Order Holm16 |
|---|---|---:|---:|---:|---:|
| D 27 block | 15 / 2 / 9 / 3 | 29 | .6442 | .0008 | .0096 |
| D9 27 block | 15 / 4 / 4 / 5 | 28 | .7381 | .0037 | .0370 |
| D 27 mod | 15 / 2 / 7 / 1 | 25 | .8794 | .0078 | .0702 |
| D9 27 mod | 15 / 3 / 10 / 4 | 32 | .2648 | .0003 | .0045 |
| D 30 block | 15 / 3 / 7 / 1 | 26 | .5952 | .0004 | .0056 |
| D9 30 block | 15 / 6 / 5 / 0 | 26 | .5952 | .0004 | .0056 |
| D 30 mod | 15 / 5 / 10 / 4 | 34 | .0232 | .0001 | .0016 |
| D9 30 mod | 15 / 3 / 3 / 3 | 24 | .7233 | .0022 | .0242 |

Five of eight order tests pass. **No head test passes** (best Holm16 .1856). Order randomization destroys pre-existing raw repeats. Follow-up F controls for them directly.

The inclusive scores on the [independent book draws](../../results/work/W702/inclusive.json) were far larger. Across 16,384 packets per language, English had minimum 364 and median 856, Finnish minimum 216 and median 460. In all eight cells the lower tail is 1/16,385, Holm8 .0004883. Even the smallest result after deleting any one panel was 259 for English or 133 for Finnish. The largest corresponding Eye result was 33, so **all nine** single deletions preserve separation. This weighs against these literal sampling laws for any selector on the eight partitions. It gives no evidence that one deck is special.

### Follow-up C — moving the origin

There are 664 distinct forward partitions. Reversal at t coincides with forward t+40 for 27 block, t+36 for 30 block and t+1 for both mod layouts, modulo 83. The search detected 64/64 plants and 0/64 shams in every cell. That high power does not mean the true origin can be recovered reliably.

| Layout | True cut uniquely / among maxima, of 64 | D max at cuts | D p | D9 max at cuts | D9 p | Max after trimming one panel, D / D9 |
|---|---|---|---:|---|---:|---|
| 27 block | 15 / 38 | 9 at 33 | .5448 | 7 at 5,77 | .8986 | 5 / 4 |
| 27 mod | 20 / 45 | 6 at 44,49 | .9688 | 12 at 46 | .0989 | 3 / 5 |
| 30 block | 11 / 45 | 7 at 12,37,59 | .4480 | 5 at 74 | .8852 | 4 / 2 |
| 30 mod | 9 / 41 | 6 at 5,6,7 | .6727 | 8 at 66 | .2459 | 3 / 4 |

The strongest maximum belongs to D9 with Holm8 .7912. Every D adjusted p equals 1. The bitset intersection over cuts agreed with both original counts on the full observed menu and selected shuffled heads. All cut counts, trimmed counts and the 36 contributions at each first maximizing cut are in [cuts_eyes.json](../../results/work/W702/cuts_eyes.json).

### Follow-up D — matched panel histograms

Each entry gives **detection / strict detection** counts out of 128, with identical panel histograms at every dose. Strict adds the .001 tail, three disjoint pairs and D>D9. The rightmost column is the mean number of designated pairs passing the raw mask at dose 36, then the total including incidental matches.

| Layout | 0 pairs | 12 pairs | 36 pairs | 72 pairs | Designated / total at 36 |
|---|---|---|---|---|---|
| 27 block | 0 / 0 | 10 / 4 | 104 / 91 | 128 / 127 | 10.96 / 15.89 |
| 27 mod | 0 / 0 | 11 / 8 | 81 / 71 | 127 / 127 | 9.68 / 14.20 |
| 30 block | 0 / 0 | 6 / 4 | 105 / 91 | 128 / 128 | 9.27 / 12.78 |
| 30 mod | 1 / 1 | 9 / 7 | 104 / 94 | 128 / 127 | 9.28 / 12.76 |

All 2,048 packets completed without a packet restart. Two sham flags occurred, one each at 27 block dose 72 and 27 mod dose 36. For 0 / 12 / 36 / 72 pairs, the numbers with ≥3 disjoint positive pairs were 58/113/127/128, 50/112/128/128, 39/93/128/128 and 25/96/127/128 in row order. The first dose clearing the detection target was 36, 72, 36 and 36 respectively. Twelve planted repeats are easy to miss. These additions use disjoint windows and cannot establish how passages were copied. See dose_0.json through dose_3.json.

### Follow-up E — simultaneous bounds for unequal widths

Here each entry gives the number of individually possible comparisons followed by the **upper bound** after grouping mutually incompatible comparisons. For example, on D stepping by 1, all segmentations with groups of at most six cards can retain at most 188 repeated letter triples, whatever the names or copy choices. A segmentation attaining 188 need not exist.

| Deck and ring step | h=4 | h=6 | h=8 | h=10 | h=12 |
|---|---|---|---|---|---|
| D 1 | 165 / 74 | 605 / 188 | 1,555 / 373 | 3,061 / 646 | 5,217 / 1,041 |
| D9 1 | 172 / 77 | 632 / 186 | 1,479 / 366 | 2,954 / 640 | 5,122 / 1,016 |
| D 27 | 156 / 68 | 568 / 165 | 1,462 / 339 | 2,877 / 610 | 4,902 / 993 |
| D9 27 | 170 / 74 | 575 / 179 | 1,439 / 344 | 2,788 / 599 | 4,868 / 985 |
| D 30 | 161 / 76 | 627 / 183 | 1,499 / 363 | 2,928 / 633 | 4,954 / 1,010 |
| D9 30 | 179 / 79 | 588 / 180 | 1,488 / 357 | 2,916 / 633 | 5,040 / 1,027 |

For **both** decks and both corresponding layouts, the English source comparison passes the lower-tail cutoff through cap 8 and Finnish through cap 6, adjusted p≤.00269 over 40. The next caps are inconclusive. The counts at step 1 serve both languages. These are conditional source discrepancies even when the segmentation is unknown. A control on 467 small ring partitions and 960 legal full-sized segmentations verified the bounds. Base-A codes reproduced the book ensemble's 36-column count arrays. [All 40 comparisons](../../results/work/W702/width_summary.json) include the lower ranks and corrections.

### Follow-up F — preserving shared raw triples

Pinning the shared triples fixes 46 cells. The alternative joins 30 internal transitions into path tokens and keeps each directed bigram count. The two samplers accepted 9,999 of 18,633 and 28,292 proposed packets respectively. All accepted packets preserved all 15 raw matches, their pairwise multiplicities, histograms and no-double constraints. The second also preserved every merged path, bigram and endpoint. Exhaustive outgoing permutations matched the eight valid labelled trails of the small example.

| Layout | Fixed positions p, D / D9 | Fixed bigrams p, D / D9 | Fresh 99,999-head p, D / D9 |
|---|---|---|---|
| 27 block | .5405 / .6893 | .0710 / .8667 | .65244 / .74446 |
| 27 mod | .8658 / .2195 | .4933 / .5146 | .88271 / .27224 |
| 30 block | .5155 / .5153 | .3326 / .7408 | .59572 / .59572 |
| 30 mod | .0696 / .8018 | .5051 / .9242 | .02268 / .73034 |

**None of B's five order rejections survived** either stronger null. All 16 adjusted order p values equal 1. A separate frequency counter reproduced the original head tails. With ten times the resolution the best inclusive head result still misses, D 30 mod Holm8 .18144. The unrestricted shuffles removed raw repeat structure shared by every deck, which weakened them as controls for testing the deck. [Conditional receipts](../../results/work/W702/conditioned.json).

### Follow-up G — interval budgets and the frequency allocations

The size budgets improved three general bounds at cap 12, all FI30. D step 1 fell from 1,041 to 1,026, D9 step 1 from 1,016 to 992, and D step 30 from 1,010 to 996. No cap decision changed. For the special size profiles the W672 allocation function and independent largest-remainder calculation agree. At most k intervals of a width used k times can contribute their respective weights. Taking the k largest weights at each width remains an upper bound even when the corresponding intervals would overlap.

| Unordered W672 widths on the step-1 ring | D bound | Book packets ≤ bound | Holm28 | D9 bound | Book packets ≤ bound | Holm28 |
|---|---:|---:|---:|---:|---:|---:|
| English | 282 | 0 | .00171 | 274 | 0 | .00171 |
| Finnish | 275 | 106 | .13714 | 272 | 92 | .12487 |

Thus the English discrepancy survives this specific unequal allocation, even with arbitrary ordering of the pool widths. The Finnish profile remains inconclusive. These are simultaneous inequalities, with no attempt to choose a segmentation by language score. The budget checks included 367 small partitions and 896 full-size examples. [Weights and all results](../../results/work/W702/charge_summary.json).

**Independent certificate check.** The width_proof and profile_proof JSON files use zero-based comparison IDs ordered by the panel pair in eyes.json, left start, then right start. Width keys are ring step and h. Profile keys are width and clockwise start, omitting singletons of weight zero. Each inner list is a set of mutually incompatible comparisons. The [standard-library verifier](../../scripts/work/W702/verify_proofs.py) reconstructs the deck and CSV geometry, derives forced paths by walking both ways, checks complete coverage and replays 121,966 pair exclusions for E plus 5,533 for the frequency profiles. It recovers all four profile bounds from those lists alone without using the greedy builder. [Proof check](../../results/work/W702/proof_check.json).

## Limits

* NOTHING applies to the predeclared deck prediction. The primary and cut searches detected dense repetition under their plant laws. Sparse repeats and favorite-card behavior can evade the masked test. Unknown selectors have no universal power guarantee.
* The conditional reference is a uniform order of the 74 unfixed cards, preserving the deal and wire. It need not describe the distribution of seeds of a particular pseudorandom generator. No assertion here makes windows or panel pairs independent.
* The lower-tail diagnostics in B, E and G concern these two book editions, normalization and independent-window law. They reuse one ensemble and are exploratory, with corrections within their stated menus. They give no family-wide exclusion or preference for D. Nonstationary groups, overlapping meanings, altered sources and unrestricted noncontiguous pools are outside the bounds.
* No naming search, literal plaintext output, unknown-key recovery, gate attempt or new held-out evidence. No text was selected for reading.

## Next

No further W702 run proposed. The controls separate raw repetition from a deck effect and quantify the sparse and favorite-card blind spots. Selecting a grouping or inferring names would change this structural test into a different investigation.

WORK_SUMMARY id=W702 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
