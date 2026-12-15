# W819 — Where do copied passages appear after undoing the printing shuffle? (Codex worker, GPT-6, 2026-12-15 03:34:16–04:31:18 UTC)

## Result

**NOTHING.** The printed Eye panels have 18 long matches at 12 distinct shifts counted by panel pair. Undoing each of the four printing shuffles left zero. The upper tails were .982 for shuffled deck heads and 1.000 for unrelated streams.
In each practice group, 480–488 of 500 packets revealed at least three of their four interrupted copies at the true setting. No unrelated print and at most three no-insert controls per group reached that threshold.
Across the wider printing menu, even allowing early starts, no setting admitted two disjoint 44-letter near-class copies with at most one substitution each.
The result leaves room for shorter copies, different editing rules and other printers. No letter tie was established and no text was decoded.

## Test as fixed before running

Tier 1 structural screen. No letter fitting or reading trial. The published opening structure, shifted matches and repairs on all nine panels are known. The unexamined prediction here is the **count of rediscovered diagonals after undoing the four printing rules**, with no supplied copies. Targeted searches of notes/IDEAS.md and data/research-map.json for the job IDs, printing and clock shuffles, shifted isomorphs, interrupted copies, fresh ranks and trimming found related tests such as Step 932 (short rules) and 1760 (COPYTRIM). W783 and W797 checked specific stretches, W785 searched printed panels, W805 studied the reliability of letter ties. Here neither the atlas nor the repairs enter the search.

* Use W785 input checks on data/derived/{messages.json,trigrams.csv}, results/work/W671/deck.json, results/eye_passage_context_atlas_20261029/ATLAS.json, results/schedprice_2027_20261128/TIES.json and data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt. E1 W1 E2 W2 E3 W3 E4 W4 E5, c0 outside, first searched position c1. Replay D with seed 234899046, multiplying by 16807 modulo 2147483647 before each swap. Swap i with nearest integer to i times state divided by modulus, descending 82..1, optionally spending the singleton at 0. Check dealt cards, lengths and opening splits.
* Settings in order 82W, 82I, 83W, 83I. Continue from each stop at zero delay. Reset per panel. At each clock shuffle fresh 0..81 by the same law, i=81..1. P is that order (W) or its inverse (I). With both predecessors initially D[0], remove the previous print from D, find the current print's zero-based rank, apply inverse P and index D with the previous **internal** card removed. Forward uses P on the internal rank. Verify both histories independently, including forward printing back to every input. An illegal start scores −1.
* From c1 test the 36 unordered distinct panel pairs, both signs of every nonzero offset b−a, every inclusion-maximal bijective interval of length ≥25 with length minus distinct count ≥3 and some aligned cards different. Count distinct (p,q,b−a), p<q. Compare all hits from W785 scan.cpp and seed.cpp including starts, lengths and repeats. Use the maximum of four counts. Separately report the original printed count, outside the menu.
* Generate 500 fresh matched triples per EN/FI × NC50/NC100 with W805 common.sample, batch W819-main. W773 N opening and fork rules, W767 keys, lengths as observed. Pair eight random distinct panels in order, starts independently uniform from c50 to last c minus 43, redraw both if equal. Copy 44 letters and change one target at zero-based index 10..33 uniformly to a different letter. Redraw only the key from a separate stream if first card equals D[0]. Cycle settings by index mod 4. Print the changed packet at truth and again at the same stop and orientation from a uniform unrelated initial state, and the same base packet without inserts at truth. Search all four settings for each print using the original stream. Count a detected plant only at the true setting of the true print with ≥20 aligned places of overlap with **one** qualifying hit on its own diagonal. Check by sets as well as endpoints.
* For power require in **each** group ≥400/500 packets detecting ≥3 plants and separately ≤10/500 full maxima ≥3 for each control. Rank the Eye maximum against 1,999 fresh uniform permutations of D[:74] keeping D[74:] and the stream fixed, then 1,999 fresh uniform nonzero initial generator states advanced to both stops, keeping D fixed. Share a draw across panels and settings in each replicate. Use Python Random with W819-specific streams. Recompute the maximum each time. Inclusive tails (1 + number ≥ observed)/2000. With power, SIGNAL only at a maximum ≥3 and both tails ≤.01, otherwise NOTHING. Weak power gives UNCLEAR. No individual tie is certified. Incomplete searches stay UNKNOWN.

<details>
<summary>Follow-up rules recorded before each additional test</summary>

### Follow-up 1 — could the detector miss all the required copies?

Fixed after the practice counts. Test the actual 44-letter geometry directly, even at offsets with **no** long match. With fixed distinct readers and per-letter permutations of slots, a common letter run transports the relative card bijection unchanged. Permit independent bijections before and after a changed letter. At the change the aligned card pair cannot already have occurred in the left flank (it would read the same slot). For the NC laws additionally require the two partial bijections to admit extensions within two transpositions of each other and the old map to disagree at the change. The common shuffle cancels and each letter has at most one exchange. These are necessary tests, with no attempt to find a key.

For each of the four unprinted lists and the printed baseline, search all unequal start pairs at c50 or later, gap 10..33. Count placements, panel pairs and maximum disjoint pairs, also allowing a completely unchanged copy. Repeat from c1 with the change anywhere. Fewer than four disjoint pairs excludes that particular geometry under those assumptions. If it fails, quantify the margin by the largest common minimum length up to 44 with four disjoint pairs, permitting an unchanged copy or one edit. Check by direct maps and by preceding conflicts, W785 gaps and W805 bridge checks, and two matching methods. Use 25 fresh interrupted packets per group and their base controls, stream W819-geometry. Require all true placements to pass. No adjustment of the original decision.

### Follow-up 2 — independently replay the decision and allow a delay

The primary result was zero at all four settings. Implement a separate 25-position search using a rolling index of repeats with exact verification of candidate matches. Recompute the decision, including all 2,000 practice triples and both sets of comparisons, from the streams using separate slot and permutation code. Check every score including barred cases. For the main practice packets also count how many of the planted diagonals remain visible on their original prints (before undoing), with the same ≥20 overlap rule.

Then allow 0..4095 unused generator draws as in W783. D, c1 and fresh rank shuffles stay fixed. The two stops overlap, giving 4,097 distinct starts (82..4178 inclusive) × two orientations. Test the same count from scratch. Recompute the maximum over these **8,194** settings on both types of nulls (fresh, tag delay, 999 each), use inclusive plus-one tails and require both ≤.01 and at least three diagonals for an exploratory lead. Verify all Eye scores by the two original scans. Check the larger menu on 100 fresh matched triples per cell, uniform among the 8,194 settings, stream W819-delay. Require ≥80/100 detecting three at truth and each type of control ≤2/100 reaching three in each cell before interpreting a miss as a powered miss in that menu. In any case report whether a wrong setting ties or beats truth. Stop this extension at 30 minutes of computation if necessary, with incomplete comparisons UNKNOWN. This does not revise the primary test.

### Follow-up 3 — can a different printing convention hide all four placements?

The delayed Eye maximum is two. Apply the **necessary placement test** to W783's entire original printing menu, without its supplied stretches. Include both starts c1 (bar B[0]) and c3 (bar 5), B=D9 at stop 9 or D at 82/83, unused draws 0..4095, fresh and cumulative shuffles in either orientation, SD ranks or direct permutations of the 83 labels. Keep fields before the start outside. Reject any internal start at its bar and any internal double. Cumulative means Q after the previous map, reset to identity for each panel. Use raw c50 and later on both sides, 44 places and at most one substitution with ten clear letters on each side. All unequal starts. No published ties or panel pairing. Count feasible disjoint pairs, with and without the two-swap condition. A maximum below four throughout is a deterministic contradiction for that template, even if the primary detector has low power in an enlarged menu. Passing is only local compatibility. No null ranking for this test.

Use W783 clock.cpp with zero supplied spans and separate inversion, forward replay, and scan all placements twice by independent methods. Include one fresh interrupted case per language, activity, stop, frame, output, schedule (stream W819-broad), covering delay endpoints and interiors. Check the inserted locations at truth even if direct printing yields adjacent repeats. The primary comparisons are unchanged. Cap the new search at 20 minutes of computation, with skipped or incomplete cases UNKNOWN.

### Follow-up 4 — a second substitution or an extra letter

At c50 even a single 44-letter placement failed after each of the four inversions. At c1 the near-class (NC) constraint removed all remaining 44s. On each of the same four settings and the printed baseline, try all 44 vs 44 placements with **two** different letters, still c50 and ≥10 clear letters on each outer end, also c1 with arbitrary edit sites. Require a bijection on each of the three runs and a changed pair absent from its preceding run. In NC also require both adjacent maps to meet the two-swap condition, plus a necessary outer-map test at distance four. The map in the middle may use different completions for the two tests. This is deliberately permissive.

Independently permit a single extra letter in either row, 44 vs 43 (including the case of one deletion from 44), or 45 vs 44 (one insertion into 44), with two freely mapped flanks, under the same two start and padding choices. Keep initial shifts nonzero but allow the second part to become aligned. The unmatched action need not be a small change, so do not impose a two-swap condition across it. Compare disjoint pairing maxima separately and in union with the previous unchanged and single-change possibilities. Less than four excludes only that variant. Verify the nonempty edges by a second route, the distance bound by tiny exhaustive checks, and use 25 fresh cases per cell (W819-extra) with known placements of each type. Any failed numerical checks leave that variant UNKNOWN.

### Follow-up 5 — remove the c50 and protected-end restrictions in the large menu

Follow-up 3 found eight settings admitting three arbitrary-map pairs, but only 33 admitting even one NC pair. Test every surviving SD mask again from its actual first body place c1 or c3, with a possible change **anywhere**, still 44 positions. Keep the two disjoint-pair scores. Cross-check all starts by the two searches. Independently validate the swap test by a second, graph-based permutation distance that ignores the old-map inequality (therefore only a permissive necessary condition), and check every NC survivor by W785. Include the old c50/ten subset in that comparison. Report both the permissive and exact local maxima. A failure at four still bears only on the four-copy model. Check the same procedures on fresh supplied cases including changes near ends. Stop this extension after 30 minutes of computation, retaining only completed scopes.

### Follow-up 6 — test shorter passages without requiring an unbroken relabelling

The largest compatible common minimum in Follow-up 1 was much shorter than 44. The printed matches are 25–34 places. Test **one** alternate score for that length range. In each pair of 34-place windows starting at unequal positions ≥c50, count 34 minus the number of distinct **ordered pairs** of internal cards. A paired repeat counts even if other letters elsewhere in the window break a bijection. Take the best value per panel pair, then sum over a maximum-weight choice of four disjoint pairs, then maximize over the original four shuffles. There are 945 pairings. No atlas, length fit or known placements. Check rolling counts against aligned recurrence distances and check the matching by a different optimization. Score the printed panels separately.

In 500 fresh matched packets per group, W819-short, use the same N and key rules. For each of four disjoint pairs independently choose length 25..34 uniformly, unequal starts as in W805, and change one letter anywhere uniformly. Also change one more distinct letter in a paired second arm. Use the full search on both true prints, both unrelated prints (same unrelated stream), and no insert. At truth require a score ≥13 (four groups averaging above three repeats), uniquely beating all wrong settings and with ≥3 true pairs each scoring ≥2 on a window containing its entire plant, in ≥400/500 packets per group. Also require ≤10/500 maxima ≥13 per corresponding control, including no insert. Judge each arm separately. Compare the Eye maximum to 1,999 new common heads and 1,999 new unrelated streams, tag short. Require ≥13 and both inclusive plus-one tails ≤.005 for an exploratory lead, reserving half the .01 level for this additional statistic. Failing power leaves that arm inconclusive. The primary W819 rule stays fixed.

### Follow-up 7 — how far below 44 can the large menu be ruled out?

Follow-up 5 has begun finding four-pair placements when the two flanks may use unrelated maps. The NC restriction is much tighter. Find the **largest common minimum length up to 44**, under the necessary NC rules, across every legal setting of Follow-up 3. Do this separately for all starts from the actual frame and arbitrary edit location, and for c50 with ten places protected on both ends. Allow either one change or no change. Certify the boundary with an explicit placement witness and a complete second search at one more place. Use two different ways to extend the partial bijections, the W805 exchange search and a graph distance accounting for the changed pair. Check the latter against exhaustive tiny permutations with an inequality and against W785 at every final witness. Verify actual delayed practice cases in both frames, including placements of different lengths and an unchanged arm. Rising length bounds and stopping on a witness are allowed, since cutting an end preserves eligibility at a shorter length (cut opposite the short flank or discard the change). Use the same nonzero initial shift throughout. This tests local feasibility only. Give this computation at most 32 minutes per route and keep incomplete bounds UNKNOWN.

### Follow-up 8 — could a fresh random printing layer itself leave the printed matches?

The primary replay lost all 8,000 practice copies at their printed locations. There is a second question independent of their source. Could the *printed* hits themselves survive a fresh random printer, for **any** fixed internal lists? The two strongest printed hits have seven repeats each. Their later-clock intervals are disjoint. They were already known. Account for all candidate starts rather than testing their coordinates as preselected.

Use two idealized nulls. At each clock use an independent uniform 82-permutation or an independent permutation made with the same descending nearest-integer exchanges using independent uniform nonzero states at each draw. The same row serves all nine panels, either orientation throughout. The internal lists and deck are fixed before the random printing and internal ranks do not depend on the current or future random rows. Compute the largest probability of any specified image of one rank, including rounding bias, in exact arithmetic by two routes. Bound the chance of any shifted bijective interval of length ≥25 reaching seven repeats, and of two such intervals with **disjoint later-clock ranges**. Count all pairs, unequal starts and admissible later ranges, allowing arbitrary extensions. Check the bound by exhaustive small random-printer examples, verifying overlapping clocks explicitly. Also compare both independent laws and the actual generator on 100 fresh W805 packets per group, using the same planted internal lists, full scans and forward checks. Include a deliberately concentrated internal rank stream using the worst marginal. This retrospective calculation concerns only the two idealized laws. No change to the original decision.

### Follow-up 9 — can a single strong pair account for the short-copy false positives?

Count contributions by panel pair on all Follow-up 6 no-insert prints over the cutoff. Check if these are lone high weights, accidental literal text copies or broader effects of the NC key. For each such case compare to a matched control with each text suffix from c50 permuted independently under the **same key**. Keep the four-setting comparison for each. Compare the longest literal agreement on the high-scoring shift against an arbitrary long agreement on that panel pair. These selected controls diagnose errors only.

Test **one** stricter rule on fresh packets. Cap each panel-pair contribution at four before taking the maximum-weight matching. Keep threshold 13, all other criteria, and both one- and two-letter edits. Use 1,000 new W819-cap packets per group, requiring ≥800 true successes, ≤20 unrelated and ≤20 no-insert hits per group, separately per edit arm. Check true-position overlap as in Follow-up 6 and require the four-setting search throughout. Since every Eye weight was ≤2, its score cannot change, but recompute both full null distributions under the cap, with 1,999 fresh draws each (tag cap). This nested diagnostic cannot promote the original decision. Its power concerns only copies in the specified shorter range with that placement distribution.

### Follow-up 10 — remove disjointness and measure the required move size

The largest NC pairing in Follow-up 5 has size one. This alone does not bound the number of copies if several share a panel or panel pair. For each of those same SD settings, group every unchanged or once-changed 44-placement by **panel pair and signed offset**. No disjointness for the diagonal count. Take the smallest necessary number of transpositions between the maps on that diagonal. Tabulate the maximum number of qualifying diagonals at costs 0, 2, 4 and 6 and with no cost constraint. Also find the minimum common cost for three diagonals, and separately for four panel-disjoint pairs. Do this for both Follow-up 5 start rules. An action differing from one common permutation by at most k swaps permits cost at most 2k. Below a threshold is an exclusion under that assumption, above it only local compatibility. Retain the distinct-reader condition. Compare to the old totals and independently check the NC diagonals, using every surviving placement, and any claimed threshold witnesses. Require fresh supplied controls for k=0,1,2,3 in both languages and direct physical replay. No fitting. Allow 20 minutes for this enumeration.

### Follow-up 11 — can multiple offset explanations hold at once?

The first delayed groups produced many NC diagonals on overlapping places, for example 13 at stop 82, c1, W, delay 2047. Individual compatibility need not imply joint compatibility. Independently collect **all** NC options from Follow-up 10, including choices of change site. For an unchanged placement equate every aligned pair of letters. For an edited placement make the changed pair unequal. Add only the equal opening letters through first disagreement and the immediately unequal pair, necessarily implied by common reset, distinct readers and fixed actions. Check the transitive closure of all these equalities. Reject forced inequalities within one class. For each consecutive run of implied equal letters, including within a panel, require a consistent bijection of cards. If the immediately following card pair already occurred in the run, its two letters must be identical. Propagate this implication to stability. Require the two-swap bound across one intervening place between runs. If joining the runs intact works and no difference is known, allow that too.

Count settings with at least two or three distinct compatible diagonals under these necessary conditions. Enumerate pairs then triangles of mutually viable pairs and test each triangle jointly until the first success per setting, separately for both start rules. Record examples and how many involve three distinct panel pairs. Independently check the closure and the decision by a second route. Use genuine placements with three shared offsets in both languages and both laws, including overlap on a common source panel. No ranking for a selected delayed setting. Stop after 20 minutes of computation for this check, incomplete claims UNKNOWN.

### Follow-up 12 — how often could short copies leave so few paired repeats?

Capping contributions failed to separate the two practice populations well. Ask a narrower question about missing repeats. In Follow-up 6 no complete 34-place window on any of the four inverse lists after c49 had more than two repeats of aligned card pairs. Include the previously untested shorter windows at both diagonal ends. Compute R, the largest such repeat count at **any length 25..34**, unequal starts at c50 or later, any panel pair and any of the four settings. Every true insert contributes its own repeat count to this maximum regardless of how its ends line up. This gives a conservative check of the short-insert source law at any true setting, without using the observed letter ties.

Use 4,999 fresh matched packets per group, stream W819-scarcity, both Follow-up 6 arms and both kinds of controls. Search all four settings on every print. Report the inclusive lower tail (1 + count ≤ Eye R)/5,000 for the maximum over just the four known inserts after unprinting at truth and for the full-search maximum. The first is a conservative upper estimate of the full-search tail, since each maximum includes these four inserts. Show both full control distributions too. Call the lack of repeats unusual under an edit arm only if the conservative tail ≤.005 in every group. Require ≥80% of each full control group at or below Eye R to call it an effective separator. This retrospective source check leaves the primary result unchanged. Verify counts by two routes and limit the run to 20 minutes of computation.

### Follow-up 13 — do the long matches and legal placements coincide?

A setting can admit many placements with different offsets but no disjoint pair. Intersect the actual detector with these options, leaving the two earlier tests unchanged. Run W785's two full scans after each legal W783 unprinting from the relevant first clock. Count distinct diagonals as originally defined, and separately those with ≥20 places of overlap with at least one NC-compatible 44 from Follow-up 11. Report the two start rules separately. Test the latter for any simultaneous compatible triple. Count overlap directly and by interval arithmetic. Require complete recovery of planted cards in one fresh packet per SD mode with all four truth placements recorded and validate candidate intersections against explicit cell sets. This is a finite intersection check over all settings, without ranking uncalibrated maxima or declaring significance. Allow ten minutes for this pass.

### Follow-up 14 — how much reuse is required?

At most two panel pairs occur in any single setting's list of NC candidates. Replace the panel-disjoint requirement by the weaker condition that positions may not be reused, even when two placements share a panel. For any two or three distinct 44-diagonals locally feasible in one setting, minimize **88 times the number of placements minus the number of distinct physical panel positions covered**, counting both sides including the edit sites. Give the same minima after Follow-up 11's joint necessary conditions. Report the two start rules separately. Test pairs and triples only, independent of the hit score. A positive minimum proves reuse, zero gives a locally possible disjoint placement. Verify optimum overlap costs by explicit position sets, an independent interval count and by inequality lower bound over the candidate lists. Replay the joint test with compiled equality components and graph traversal. Check the same fresh positive examples. Enumerate pairs then eligible triples until a lower bound is attained, or exhaust them. Cap this refinement at six minutes.

### Follow-up 15 — what kind of passage could the overlapping offsets describe?

Eleven unrestricted settings pass the joint test for three offsets, but none uses three different panel pairs. Two placements sharing the same panel pair and having different shifts can force repeated **letters within one panel**. Each physical position in their overlap on one side, other than either change, links two letters on the other side. Their distance is the absolute difference of the two shifts. For every jointly admitted triple, compute the strongest necessary self-repeat among its same-pair comparisons, then minimize over triples. Use only these direct implications. Count total forced equalities in one overlap, longest consecutive run, and the same two maxima restricted to shifts differing by ≤8. Minimize each separately. For speed precompute each possible pair, then search eligible triangles ordered by these lower bounds, or enumerate them. Verify the minima by independent intersection of literal ties and interval arithmetic. Check examples by the Python closure and confirm true positive controls with deliberately overlapping copied strings. A periodicity requirement constrains an interpretation, without ruling out a repetitive source or declaring a positive. Cap this refinement at 12 minutes.

### Follow-up 16 — can those self-repeats occur in the practice sources?

Every surviving triple forces at least 37 equalities within one overlap on one panel. This need not be a single contiguous run. For each shared-pair comparison needed by any triple, take the overlapping interval on either side. The two opposite letters must agree at the shift difference except where one of the proposed changes intervenes. Test for that repeat geometry anywhere in each normalized book, for all obligations with ≥37 forced equalities. Require each such obligation to occur somewhere, freely allowing separate excerpts for each, and combine this with the joint condition. Count whether any triple per setting passes, per language and pooled. Test by direct position differences and by independent bit sets for each shift. Use the true periodic controls as positives for the geometry calculation. This concerns an extra assumption that the affected pieces come from unedited continuous excerpts including both compared runs and the gap between them. A failure says nothing about fabricated repetitions, reworded passages or other books. Do not select or report candidate words. Cap this check at eight minutes.

### Follow-up 17 — do the length-bound examples survive the opening constraints?

The local 39/36 limits allow independent completions. Revisit **at those lengths**, applying the simultaneous rule to the entire four-placement witness and all implied comparisons, including shared openings. Search the full SD menu for all settings admitting four local pairs at each boundary, then enumerate placements in those settings until a joint witness is found or the list is exhausted. For any witnesses count W785 coincidences under the ≥20 overlap rule. If no witness survives, the corresponding length is an upper bound only. No additional shorter-length search. Verify positive packets of each width and both frames with all four positions supplied, compare matching and map checks to the independent methods on surviving settings, and allow ten minutes of computation.

For final verification separately rerun the slower Python closure on the 33 c50 settings and on the unrestricted examples from the compiled enumeration. The compiled traversal is the complete one. No decision or new threshold depends on the speed of the redundant Python pass.

### Follow-up 18 — are different frame witnesses independent placements?

Two settings at the 39-letter boundary differ by the two clocks between c1 and c3. For all boundary settings and the eleven unrestricted triples, compare represented positions, internal cards and schedules. A fresh c1 SD run at delay d uses the same rows from c3 onward as c3 at delay d+162, holding stop and orientation fixed. Its printed predecessor there is 5. Different internal predecessors can give equal cards, or the two slots immediately on either side of the common rank. Test the first point after which lists agree permanently and whether any differing card participates in a witness. Verify by explicit W783 removal and an independent recurrence. Do not equate cumulative schedules by that rule. Report distinct evidence rather than treating shifted frames as independent. This is an alias check only.

### Follow-up 19 — exact tails at zero and a portable decision check

At zero the inclusive null tails have an exact shortcut. Count which possible first cards can bar any panel, using every one of the 74 head slots, and compare the resulting exact tails to the two sampled tails. Separately reproduce the observed scores and decision in standalone Python from the physical trigram digits and the compact comparison and practice rows. Rebuild the deck and rows, use explicit card deletion, and test interval starts by comparing the equality of preceding positions. Check the barred comparison indices by regenerating only the heads. Keep the queue's sampled tails as primary. This verification adds no fitted choices or flags.

</details>

## What was run

For a standalone check, run `python3 -B scripts/work/W819/portable.py` from the repository root. This repeats the primary Eye search from the trigram digits and uses the saved rows for power and comparison counts. `python3 -B scripts/work/W819/check.py` checks the input hashes and compact results. Neither command needs a build.

I used Python 3.9.6, Apple Clang and the standard library. W773 N draws English or Finnish Kalevala excerpts, with space included in alphabets of 27 and 30 letters. It imposes the opening splits and the two edited openings, with no supplied shifted passage. In W767's near-class (NC) rules each letter reads a distinct slot and then moves the deck by a common permutation followed by at most one fixed exchange. The exchange is active independently per letter with probability .5 in NC50 and 1 in NC100. The move cannot immediately reread that same card. Each packet shares one key. SD means keeping the order of the deck while deleting the previous card.

<details>
<summary>Reproduction commands and receipt conventions</summary>

From the repository root, run the following in order. The build outputs and input adapters in `generated/work_W819/` are regenerable. No retained bulk results are needed.

```sh
set -e
w=scripts/work/W819
sh "$w/build.sh"
python3 -B "$w/main.py"
python3 -B "$w/delay.py" replay plants eye head stream
for name in geometry broad extra relax short cap ideal scarcity
do
    python3 -B "$w/$name.py"
done
python3 -B "$w/limit.py" 0
python3 -B "$w/limit.py" 1
for name in offsets collect quick_joint review intersect overlap period books boundary aliases portable check
do
    python3 -B "$w/$name.py"
done
```

All reused module destinations are redirected to W819. In addition to the queue's named scripts, the adapters load the W679, W720, W721, W735, W758F, W766, W767 and W773 libraries, W785 input, interval, source and permutation checks, W783 clock.cpp, and W805 nc.cpp and intervals.cpp. `joint.py` supplies reference functions. Use `quick_joint.py` for the complete search. Runtimes below are elapsed per invocation or phase. Some ran concurrently, with at most two heavy processes.

* `main.py` took 85.39 s. `base.py` loads W783 core and controls, W805 common and W785 inputs, experiment, replay and source_replay. The local `cards.cpp` uses slots, checked against literal removal lists for every conversion in both directions. The W783 routines check each orientation and stop directly. W785 sliding and canonical 25-card seed scans agree on complete interval lists. Also checked exhaustive extensions for the eyes, 8 constructed examples, 500 small random trials and two triples per group. W785's independent source generator and position-based encoder reproduced each primary text, copying intervention, key retry count and both sets of internal cards.
* `delay.py replay plants` and `delay.py eye head stream` can run in parallel. The main replay took 30.66 s. `index.cpp` uses a different generator calculation, ranks from physical deletion, and all 25-card starts grouped by the distances between consecutive equal cards inside the window. A rolling hash only finds candidates. Exact forward and reverse label dictionaries check them. Any qualifying interval starts with such a 25-card window, and extending a qualifying subinterval cannot decrease its repeat count or erase a difference. Thus this counts the same diagonals without needing maximal endpoints. All 24,000 practice setting scores and 15,992 comparison scores, all four Eye scores, overlap lengths, and both tails agree.
* Compact receipts in `results/work/W819/`. Input hashes and deck in `inputs.json`, summaries in `main.json` and `replay.json`. The four language-law files contain rows [setting index, key redraws, four best overlaps, true-print scores, unrelated-print scores, no-insert scores]. `head.json` and `stream.json` keep the four scores for each comparison. In all hit lists use zero-based panel IDs, raw c starts, length and repeats, ordered [p,a,q,b,n,r]. In the delay.py results the start is the **absolute** number of generator draws already spent. The broader W783 receipts give delays relative to the indicated stop. I corrected the reporting field `passed` to null on descriptive 125-case slices, where the 500-case rule does not apply. I regenerated these summaries from the same rows and checked that every count and all four group decisions were unchanged.

</details>

## Results

### Fixed four settings

The 1,027 places have panel lengths 98, 102, 117, 101, 136, 123, 118, 119 and 113. Each scan has 6,416 nonzero diagonals long enough for a hit. For each of 2,000 independent practice draws, all three arms went through the full four-way comparison. Each setting was true 125 times per group. Overall, 1,936/2,000 met the detection rule, compared with 0/2,000 unrelated prints and 4/2,000 no-insert controls reaching a count of three or more.

| Group | Packets detecting 1 / 2 / 3 / 4 actual inserts | ≥3 at truth | Unrelated max ≥3 | No-insert max ≥3 | Key redraws |
|---|---|---:|---:|---:|---:|
| EN NC50 | 1 / 11 / 123 / 365 | 488 | 0 | 1 | 9 |
| EN NC100 | 2 / 18 / 153 / 327 | 480 | 0 | 0 | 6 |
| FI NC50 | 1 / 15 / 119 / 365 | 484 | 0 | 3 | 3 |
| FI NC100 | 1 / 15 / 127 / 357 | 484 | 0 | 0 | 7 |

Every group passed all three checks. The weakest single setting had 117/125 successes. The true setting was the unique highest count on all 2,000 interrupted prints. The separate replay found that just 8 of those printed packets contained any hit before undoing. **Zero of 8,000** inserted passages was detected there at its planted location. A shuffle really could hide this sort of copy.

The original Eye list gives 18 maximal hits on 12 diagonals, matching W785. Every inverse list gives **zero**. Only the four inverse scores competed. Each printed diagonal is listed below by panel pair and signed offset (second start minus first).

* E1/E2 +12 and W1/E2 −25, +5, +10, +40.
* E3/E4 +9, E3/W4 +12 and E3/E5 +10.
* E4/W4 +3, E4/E5 +1 and W4/E5 −2, −1.

| Comparison | Barred | Max 0 | Max 1 | Max 2 | Max 3 | Inclusive upper tail at 0 |
|---|---:|---:|---:|---:|---:|---:|
| Common head | 36 | 1,922 | 39 | 1 | 1 | 1,964/2,000 = .982 |
| Unrelated stream | 0 | 1,962 | 36 | 1 | 0 | 2,000/2,000 = 1 |

A head with 66 at its first slot bars the common first print. This is the entire reason for the first tail being below one. No letter strings were generated from the eyes or selected for reading.

### Reading the follow-ups

The main additional result is a direct placement test (1, 3 and 5). It checks where a copied passage **could** go even if neither side shows a long match. The length bounds (7, 17 and 18) narrow that claim. The overlap checks (10–11 and 13–16) allow multiple copies on the same pair. The delayed and shorter detectors (2, 6, 9 and 12) were less reliable. None changes the four-setting decision.

### Follow-up 1 — direct placement check

`geometry.py` / `geometry.cpp`, 31.09 s, `geometry.json`. One implementation accumulates the last incompatible aligned repeats, bounding the gap by the first failure from the left and last failure from the right. The other grows direct dictionaries from the two ends of each pair of starts. Both give the same lists. W805's bridge checks the change by exchanging the images of a violated slot and allowing one more exchange. W785's search on the opposite map and its direct permutation-type check agree at length 44. There were 324 tiny W785 checks. Pairing by recursion agrees with checking all 945 pairings. All 400 true changes were admitted, none of 100 no-insert packets allowed four disjoint pairs, and none allowed even one NC pair in the c50 design.

| Cards | c50 placements / disjoint | c1 placements / disjoint | c1 NC placements / disjoint | Largest minimum up to 44, c50 free / NC | Same, c1 free / NC |
|---|---:|---:|---:|---:|---:|
| Printed | 87 / 2 | 117 / 2 | 3 / 1 | 36 / 31 | 39 / 34 |
| 82W | 0 / 0 | 108 / 2 | 0 / 0 | 29 / 28 | 39 / 33 |
| 82I | 0 / 0 | 24 / 2 | 0 / 0 | 34 / 30 | 42 / 34 |
| 83W | 0 / 0 | 48 / 1 | 0 / 0 | 35 / 30 | 39 / 33 |
| 83I | 0 / 0 | 14 / 2 | 0 / 0 | 36 / 30 | 37 / 34 |

“Free” allows an arbitrary new card mapping after a change. Placement counts include every distinct choice of edit site and starts, even overlapping ones. None of the five lists allowed an unchanged 44 at any unequal starts. All c50 NC counts were zero. c50 uses ten protected places per end and c1 uses none. The baseline minimum lengths reproduce W805. In particular **no** NC copy of 44 with at most one substitution can occur on different panels at different starts under any of the four original unprintings. A longer such passage would contain a 44-place subpassage. This is stronger than simply missing the detector threshold.

### Follow-up 2 — unknown delay

`delay.py`, receipts `delay-*.json`. Eye 26.59 s, practices 182.81 s, heads 143.36 s, streams 154.71 s. Checked every Eye interval by both W785 scans as well as the new count, and replayed selected maxima for the practice and comparison packets. The scores across the 8,194 settings were 8,131 zeros, 62 ones and a single two. The two occurred at absolute call count 3217, forward order, i.e. delay 3135 from 82 or 3134 from 83. They are E2 c60 / E4 c55, length 25, and E3 c36 / W3 c24, length 26. Each has three repeats. Neither meets the practice start rule on both sides. They give no proposed plaintext.

| Group (100 each) | ≥3 detected at truth | Unrelated ≥3 | No insert ≥3 | Wrong tied / beat truth |
|---|---:|---:|---:|---:|
| EN NC50 | 98 | 8 | 8 | 4 / 0 |
| EN NC100 | 96 | 7 | 6 | 4 / 0 |
| FI NC50 | 96 | 8 | 12 | 3 / 1 |
| FI NC100 | 98 | 6 | 13 | 5 / 1 |

A wrong setting tied or beat truth in 18/400. Each group fails specificity. For maxima of −1, 1, 2, 3 and 4, the head counts were 14 / 601 / 289 / 94 / 1 and the stream counts were 0 / 571 / 328 / 99 / 1. Neither group had any zero maxima. Tails at two were .385 and .429. This extension is **inconclusive**, with no exceptional Eye score.

### Follow-up 3 — full W783 printing menu

`broad.py`, `print.cpp`, W783 `clock.cpp`, 84.40 s, `broad.json`. The two D stops share 4,095 starts. That leaves 8,193 deck/start choices including D9. Crossing two frames, four schedules and two output rules gives 131,088 cases after removing the shared starts, covering 196,608 declarations. For direct printing no case passed the internal bar and no-double rules. For SD all 65,544 passed. Both inversions agreed on the internal sequences and violation counts. The W783 replay used physical deletion lists. All 192 printed practice packets recovered their planted cards and admitted the four actual changes. There were three key redraws and 652 individual direct-print panels with adjacent repeats.

| Disjoint count, c50 with ten protected on each side | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Free | 53,920 | 11,114 | 502 | 8 | 0 |
| NC | 65,511 | 33 | 0 | 0 | 0 |

All shifts and possible pairings were rediscovered. This excludes the four-copy design for this finite menu under distinct reads and fixed slot actions. It uses no assumption about which 18 windows to retain. The direct condition depends on forbidding internal doubles, even though a direct print can have doubles.

### Follow-up 4 — changes and shifts

`extra.py`, `extra.cpp`, 8.65 s, `extra.json`. The table gives maximum disjoint pairs for exactly two substitutions, then for a single insertion or deletion of either permitted length in either direction. The last column also allows each pair to choose any tested edit type, including zero and one substitution. Only substitutions use the NC swap bound.

| Cards | Two changes c50 free / NC | Two changes c1 free / NC | One extra letter c50 / c1 | Union with NC c50 / c1 |
|---|---:|---:|---:|---:|
| Printed | 3 / 2 | 4 / 3 | 2 / 2 | 2 / 4 |
| 82W | 3 / 1 | 4 / 4 | 0 / 2 | 1 / 4 |
| 82I | 4 / 1 | 4 / 4 | 1 / 3 | 1 / 4 |
| 83W | 4 / 2 | 4 / 3 | 0 / 1 | 2 / 3 |
| 83I | 4 / 1 | 4 / 3 | 0 / 2 | 1 / 3 |

Under the c50 and ten-place design, allowing either two substitutions or a one-letter shift still fails for NC. **Changing both the start restriction and the edit budget matters.** From c1, 82W and 82I reach four even with the NC tests. Those local tests allow different completions of the middle map. They neither exhibit a common key nor test every combination of edits. The two gap searches agree by counts, and each reported edge has a directly checked witness. All 400 known placements per edit type passed on fresh packets. For the one-letter tests the two searches used direct dictionaries versus pairwise equality comparisons.

#### Why the map distance is a necessary bound

Draw the two partial bijections as matchings of two colours between the left and right card sets. A completed alternating cycle of 2k edges is a k-cycle of the relative permutation, costing k−1 swaps. An already closed cycle contributes that cost. An open path of h edges contributes at least floor(h/2). To see the lower bound, a completed cycle joining r paths adds r edges, so its cost is (sum of h + r)/2 − 1. This covers the sum of those floors for r≥2, and for r=1 closure needs odd h. The bound is attained by closing odd paths individually and pairing even paths with opposite endpoint imbalances, including isolated vertices. The two sides have equal size. Thus the sum gives the minimum distance when no mismatch is specified. Two NC edits cost at most four swaps by the triangle inequality. Tested all 1,156 and 43,681 pairs of partial maps at sizes three and four, plus 2,000 pairs each at five and six, against exhaustive completions.

### Follow-up 5 — early starts and unprotected ends

`relax.py`, 552.69 s, `relax.json`. All 192 fresh placements with changes at offsets 0, 1, 42 or 43 passed. The two searches agreed on all options. Replay of the restricted subset exactly reproduced the sequences and placement summaries in the previous menu by group digest. Among 2,942,720 placements in 65,544 SD settings, only 2,044 met the NC distance requirement. Ignoring the mismatch in the graph distance calculation after the flank checks and then requiring it by W785 gave the same counts. For c50 the corresponding totals were 279,663 and 198.

| Disjoint count from actual start | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Free | 21,177 | 29,260 | 12,975 | 2,048 | 84 |
| NC | 65,288 | 256 | 0 | 0 | 0 |

Thus the free-map contradiction depends on the later starts or the protected ends. The NC one does not. Even two disjoint 44-letter placements are impossible under the stated NC action and printing rules, without fixing their locations.

### Follow-up 6 — shorter copies

`short.py` / `short.cpp`, 81.41 s, `short*.json`. A forward sliding count of repeated pairs agrees with counting the window starts at which each aligned pair will recur. A dynamic program over unused panels checks the 945-way maximum. Literal sets check all 36 weights on the printed and four internal Eye lists. The matching score fell from 16 printed to **7, 8, 7, 8**. No individual internal weight exceeded two. At eight the head tail is 1,965/2,000 and the stream tail is 1,989/2,000.

| 500 per group | Passed all positive conditions, one / two changes | Unrelated ≥13, one / two | No insert ≥13 |
|---|---:|---:|---:|
| EN NC50 | 465 / 437 | 0 / 0 | 22 |
| EN NC100 | 455 / 435 | 0 / 0 | 9 |
| FI NC50 | 468 / 453 | 0 / 0 | 11 |
| FI NC100 | 452 / 421 | 0 / 0 | 11 |

Every positive group exceeded 400. Three of the four no-insert groups exceeded ten, so neither arm passes all checks. This is inconclusive for short copies. The score allows one unusually strong pair to compensate for several weak ones.

### Follow-up 7 — exact boundary for the local NC test

`limit.py 0` took 255.79 s and `limit.py 1` took 346.50 s with `limit.cpp`. The two `limit*.json` receipts agree on every group digest of the 36-bit panel-pair masks, length queries and matching counts. One route uses preceding conflicts and W805 exchanges. The other tries start pairs in reverse order, grows forward and reverse dictionaries and uses the graph distance. Each route verified 96 new unchanged or interrupted packets (including both frames) and checked every record-setting witness by two W785 tests. If the best witness so far has length m, checking m+1 on the next mask suffices unless it passes, in which case continue raising m. A longer eligible interval can be shortened by one at a suitable end, so skipping a greater length after a failure loses nothing.

To include a forbidden old map edge x→y, first reject if already present. If both endpoints lack an old edge, the minimum increases by one exactly when they are the ends of the same odd path. Closing that path would force the edge. Joining it to another path instead costs at least one, attainable by exchanging its closing edge with an unused assignment. For distinct paths the old edge is avoidable because there are spare isolated vertices on both sides (at least 40 in a 44-place comparison). Two spare isolated vertices on each side suffice. Of 1,600 small cases checked by complete enumeration, 171 were impossible, 227 added one and 1,202 retained the ordinary distance.

The longest lengths allowing four disjoint placements are **39** from the actual frame with free change location and **36** from c50 with ten protected on either side. Thus even lengths 40 and 37 respectively already fail the four-copy test everywhere in the original W783 menu. Local examples below use raw c starts and zero-based edit sites. They need no supplied positions. Other equally valid local examples can differ.

| Length | Printing | Four necessary-test witnesses |
|---:|---|---|
| 39 | D, stop 82, c1, inverse, delay 1339 | E1 56 / E4 72 at 9, W1 58 / W2 5 at 21, E3 7 / E5 23 at 12, W3 48 / W4 39 at 33 |
| 36 | D, stop 82, c1, cumulative forward, delay 3124 | E1 53 / W2 50 at 24, E2 62 / E3 72 at 17, W3 86 / E4 78 at 22, W4 66 / E5 68 at 14 |

### Follow-up 8 — printed-side calculation

`ideal.py`, 14.82 s, `ideal.json`. This calculation concerns random printing. For fixed starts, look at each aligned pair in order of its **later clock**. The earlier card is already known when that row is drawn, even when the ranges overlap. If this earlier card repeats, a bijection requires one particular later card. It may even be barred. Let p bound the conditional probability of any specified image of a single rank. Seven repeats require seven successful predictions. Their times can be chosen by the past, since at each step the earlier card is known before drawing the later one. By conditioning at those successive trials the probability is at most p⁷. Extending until the seventh success needs no extra choice of endpoint.

There are 288,741 possible unequal starts for a 25-place interval. For two hits with disjoint later-clock ranges, order them by later start, require the starts to be at least 25 apart and require the first to finish before the second starts. There are 19,273,437,144 such pairs of candidate starts before testing repeats. The first seven predictions must finish by the second start. Conditional on the entire history up to then the second seven still cost at most p⁷. Summing these bounds covers the selection of panels and starts. The actual printed ranges on the later clocks are c34–61 and c71–104. No independence of panels or of overlapping windows is needed.

| Ideal per-clock law | Largest one-rank probability | Upper bound for one | Upper bound for two |
|---|---:|---:|---:|
| Uniform permutation | 1/82 | 1.159 × 10⁻⁸ | 3.102 × 10⁻¹⁷ |
| Rounded exchanges, independent states | .062591068 | .001087 | 2.730 × 10⁻⁷ |

Forward card masses and backward slot probabilities agree exactly for all 82² cells. The largest rounded entry occurs at positions 0 and 1 for label 0. Inverting transposes the table. The calculation uses one orientation throughout and applies to either. Small exhaustive tests used 6⁷ possible shared-row sequences in each law and orientation. For 400 new interrupted packets per law the counts with any printed hit were 0 uniform, 5 rounded and 0 generator, and all five hits had only three repeats. Constant worst-rank inputs had no hits. The generator and worst-rank combination has only four settings, repeated for framing checks. **A deterministic generator is not covered by the bound.** The conclusion uses conditional unpredictability of a new row and cannot be inferred merely from a nearly uniform marginal over starting states.

### Follow-up 9 — one strong pair does not explain most false positives

`cap.py`, 142.82 s, `selected.json` and `cap*.json`. All 53 selected no-insert crossings were won by the true setting. For the strongest contributing pair in a maximizing matching, 7 had a literal run of ≥25 at the selected shift. In the other 46, even the best nonzero shift for that panel pair had a longest literal match ≤10 after c49. After reordering letters within those same suffixes, 20/53 still crossed 13. The capped score retained 44/53 original crossings and 19/53 reordered crossings. These examples were selected for high scores.

| Fresh 1,000 per group | All positive conditions, one / two changes | Unrelated ≥13, one / two | No insert ≥13 |
|---|---:|---:|---:|
| EN NC50 | 826 / 745 | 0 / 0 | 33 |
| EN NC100 | 792 / 707 | 0 / 0 | 28 |
| FI NC50 | 823 / 756 | 0 / 0 | 15 |
| FI NC100 | 797 / 702 | 0 / 0 | 10 |

Both edit arms fail. The four Eye scores remain 7, 8, 7, 8. Upper tails at eight were .9765 and .993. A cap on one pair does not make the short-copy detector reliable.

### Follow-up 10 — diagonals can be concentrated on one pair

`offsets.py`, 259.79 s, `offsets.json`. All 384 supplied copies with zero to three exchanges per letter met their respective bounds. A separate construction completed the alternating paths, using a spare assignment if the old map would identify the changed pair. It verified the cost on every NC placement and threshold witness. The W785 test agreed through distance two. The counts below are over the 65,544 SD settings. An entry counts distinct shifts on a given pair separately, but never counts multiple change sites on one diagonal. No assumption of simultaneous compatibility is made in this table.

| Maximum allowed relative cost | Most diagonals from frame / c50 | Settings with ≥3 from frame / c50 | Largest disjoint pairing from frame / c50 |
|---|---:|---:|---:|
| 0 | 1 / 0 | 0 / 0 | 1 / 0 |
| 2 | 29 / 10 | 34 / 6 | 1 / 1 |
| 4 | 52 / 22 | 1,273 / 113 | 2 / 2 |
| 6 | 173 / 65 | 9,658 / 1,185 | 4 / 2 |
| Unlimited | 322 / 92 | 31,051 / 6,161 | 4 / 3 |

At stop 82, c1, W, delay 2047, E1 c50 paired with E4 c52, c53 or c55 gives three different offsets at cost two or less, using edit indices 33, 32 or 30 respectively. They use the **same 44 positions** on E1. The minimum common cost for three local diagonals is one from the frame, two from c50. Four disjoint pairs from the frame first become possible at cost six, in five settings, so even **two** swaps per letter do not suffice. No number suffices for four from c50 with ten protected letters per end. The receipt uses gap 0 for intact and 1 + edit index otherwise.

### Follow-up 11 — simultaneous placements

`collect.py` took 291.70 s. From the 65,544 SD settings, direct dictionaries and graph distance selected the same 256 nonempty settings, with the same 2,044 placements. The restricted subset contains 198 placements on 33 settings. `candidates.json` contains all of them. The 44-place choices in this file and in `compiled.json` use [p,a,q,b,z] with z=0 for intact and 1 + the zero-based edit index otherwise. The opening constraint uses only equality until the first different internal card and inequality there. No post-opening passage ties were supplied.

I stopped the slow all-Python traversal after the compiled traversal completed. The slow partial run gets no credit. `quick_joint.py` / `join.cpp` used the `joint.py` pair and triangle search, comparing a union-find and direct map implementation with a graph, pairwise equality and permutation-distance implementation on every tested combination. It took 11.41 s, including 96 fresh three-way placements all retained. `review.py` took 37.78 s to check the restricted decision and all 71 saved unrestricted examples by the original Python implementations. See `compiled.json` and `review.json`.

| Placement rule | Settings with one | With two compatible offsets | With three | With three different panel pairs |
|---|---:|---:|---:|---:|
| From the frame | 256 | 60 | 11 | 0 |
| From c50, protected ends | 33 | 13 | **0** | 0 |

All single choices survived. From the frame, 72,027 of 90,762 distinct-diagonal placement pairs survived together. From c50, 1,776 of 2,059 survived and all 9,114 remaining triangles failed. Thus at c50 even allowing repeated use of a panel, the three-offset version of the 44-letter NC premise fails. The surviving earlier triples make heavy use of the same letters.

### Follow-up 12 — short-copy lower tails

`scarcity.py` / `scarcity.cpp`, 605.54 s, `scarcity.json`. Including the shorter end windows, R was **2 at each of the four settings**. Extending cannot remove a paired repeat. A diagonal of length at least 34 needs only its length-34 windows, and a shorter one needs only its entire length if ≥25. Direct enumeration of all allowed lengths on the four lists confirms this reduction. The table gives **numerators including the added one**, all over 5,000. Paired entries are for one / two changes.

| Group | Maximum within four true copies | Full search | Unrelated full search | No insert full search |
|---|---:|---:|---:|---:|
| EN NC50 | 3 / 15 | 1 / 1 | 848 / 861 | 366 |
| EN NC100 | 8 / 23 | 1 / 2 | 901 / 882 | 440 |
| FI NC50 | 6 / 10 | 3 / 2 | 891 / 896 | 360 |
| FI NC100 | 12 / 23 | 4 / 2 | 880 / 891 | 448 |

At the four planted sites alone, seeing so few paired repeats was unusual even with two changes (largest lower tail .0046). A full search can only add to their maximum. However, the low count is also uncommon in both full comparison arms. At most 900/4,999 unrelated and 447/4,999 no-insert controls were this low, far below the required 80%. This retrospective discrepancy does not reliably distinguish missing copies from other differences in the source or deck. It gives no new detection claim.

### Follow-up 13 — the two tests find different locations

`intersect.py`, 72.09 s, `intersection.json`. Of the 65,544 SD settings, 65,162 gave zero qualifying diagonals, 379 gave one and three gave two. **No setting had even one qualifying hit overlapping any locally possible NC 44 by 20 places on its own diagonal**, even allowing early starts and an edit anywhere. The c3 searches exclude c1 and c2. Canonical and sliding scans agree, and explicit sets agree with endpoint intersections. The 24 fresh SD packets admitted all true placements. The detector found four of them in 19 packets, three in four, and two in one. The large-menu counts are exhaustive for those declarations and carry no uncalibrated significance claim.

### Follow-up 14 — reuse of physical positions

`overlap.py`, 12.56 s, `overlap.json`. The 256 nonempty settings use one panel pair in 245 cases and two pairs in 11. All 33 nonempty c50 cases use one pair only. Across settings the possible placement combinations with distinct diagonals include 90,762 pairs and 5,029,973 triples from the frame, or 2,059 pairs and 16,422 triples from c50. Triple reuse is the sum of pair intersections minus the triple intersection, hence at least the sum of the two largest pair intersections. This bound skips candidates that cannot improve the minimum. Interval lengths, bit sets of positions and explicit witness sets agree. The 96 shared-passage controls each reused 88 positions as expected.

| Positions used again | Pairs before / after joint test | Triples before / after |
|---|---:|---:|
| From the frame | 33 / 33 | 116 / 116 |
| From c50 | 79 / 79 | 167 / no joint triple |

For instance D9, c3, cumulative forward, delay 3927 allows E1 c10 / W4 c74, E4 c36 / W4 c63 and E4 c41 / W4 c73 with edit indices 14, 34 and 29. They visit just 148 distinct places out of 264 references. Requiring no reuse of any physical position already excludes **two** placements on different diagonals across this menu. No assumption of disjoint panels is needed for that statement.

### Follow-ups 15 and 16 — forced repetition inside a message

`period.py`, 12.92 s, `period.json`. Across all eleven surviving triple settings, some overlap in every compatible triple forces at least **37** equal-letter comparisons on one panel at a fixed lag. The minimum, taken separately, of the longest uninterrupted run of such comparisons is 16. Four settings allow a triple with no such implication at lag ≤8, so a restriction solely to very small periods would miss cases. This uses only the overlapping equalities, ignoring any extra requirements from the full key. Interval subtraction and actual link intersections agreed, including on 64 genuine periodic controls.

`books.py`, 9.95 s, `books.json`. Among the relevant local choices there are 24,748 distinct combinations of lag, length and required equalities, at lags 1..32. Each requires ≥35 matches within its first 37 comparisons, because only two changes can intervene. The English and Finnish normalized books each contain **zero** such windows at any of these lags. Direct sliding counts and shifted letter bit sets agree. The test detected all 312 relevant obligations in the constructed positive examples. Hence neither book can supply all those particular self-repeats as unedited continuous excerpts, even if a different excerpt or language can be used for each. This does not test a source that deliberately constructs repeats by editing or copying.

### Follow-up 17 — joint examples at the two boundaries

`boundary.py`, 271.21 s, `boundary.json`. All 32 fresh controls passed. Of 65,544 SD settings, two allowed four disjoint pairs at length 39 from the frame, and one at length 36 under the c50 rule. In each, both versions of the joint test accepted the first four placements tried. The W785 scans found zero qualifying diagonals on each of these internal lists. The table gives raw c starts and zero-based change indices for these joint examples. The earlier table gives local examples, which can differ.

| Length | Stop, frame, schedule and delay | Joint example |
|---:|---|---|
| 39 | 82, c1, fresh inverse, 1339 | E1 56 / E4 72 at 9, W1 58 / W2 5 at 21, E3 5 / E5 23 at 14, W3 48 / W4 39 at 33 |
| 39 | 82, c3, fresh inverse, 1501 | E1 56 / E4 72 at 9, W1 58 / W2 5 at 21, E3 5 / E5 23 at 14, W3 48 / W4 39 at 33 |
| 36 | 82, c1, cumulative forward, 3124 | E1 53 / W2 50 at 24, E2 51 / E3 71 at 23, W3 86 / E4 78 at 22, W4 66 / E5 68 at 14 |

These lengths are attainable for the necessary tests. Whether a common legal key and text actually realize any such example remains unknown.

### Follow-up 18 — repeated examples under two starting conventions

`aliases.py`, 0.16 s, `aliases.json`. Two clocks consume 162 draws. For a fresh schedule, advancing by that much before c3 reproduces every shuffle from c3 on. The preceding print is 5 in both cases. If the common inverse rank is y and the preceding internal slot is a, the next slot is y plus one if y ≥ a, and y otherwise. Consequently two answers that differ are adjacent slots y and y+1. A disagreement can persist only if the next rank is y again. Once the slots agree they remain equal.

For the length-39 settings the internal lists agreed from c3, giving **one** reported example. At length 44, the pairs D82 forward 2047 / 2209 and D9 inverse 16 / 178 differed at c3 on all nine panels, agreeing everywhere from c4. No differing position was used in those examples. W783 removal and forward printing, both compiled inversions and the slot recurrence agreed. The eleven triple settings therefore give nine distinct saved examples, whether compared by placements, covered positions or internal cards at those positions. This counts the examples returned by the search. It neither enumerates all possible triples nor implies statistical independence.

### Follow-up 19 — exact tails and verification

`portable.py`, 4.78 s. Converting the base-five digits directly, using exact fractions for all draws, and comparing previous occurrences within every pair of windows recovered all 18 original intervals and the four empty lists. The four settings, both directions, used explicit card removal. The comparison and practice rows give the same decision.

There are no adjacent doubles in the bodies. The first card is always 66. Exactly one of the 74 possible head cards bars it, and all later ranks exist for any legal first card. Every legal score is at least zero. The exact upper tails at zero are therefore **73/74 ≈ .98649** and **1**, consistent with the sampled .982 and 1. Regenerating the heads alone identified all 36 barred draws. The sampled inclusive tails remain the fixed test results.

## Limits

The primary result weighs against the prediction that undoing one of the four shuffles reveals several shifted matches. The stronger placement exclusions assume distinct read slots, the specified fixed letter moves, a reset at each panel and unequal starts. For NC the key condition is at most one exchange per letter relative to a common shuffle. A local pass gives neither a key nor a certified letter match. Shorter or differently edited copies, equal starts, other printing rules and other message sources remain possible. The comparisons use exposed messages and two particular practice books. Exploratory checks do not supply independent evidence of a solution.

A clean rebuild reproduced the deck, all input checks, the 18 printed intervals and the four zero scores. The primary menu and the broader finite placement checks are complete. Further scans under these same assumptions would repeat those checks. The remaining substantive changes require a different editing or printing rule. No unknown key was fitted to the eyes, no recovery gate was run, and there was no candidate text to read.

## Next

One possible extension, estimated 35–50 minutes, is a 44-letter copy with one insertion and a later deletion restoring the original shift. Test the three intervening alignments at all four original settings, keeping ten clear letters on each outer end and checking true placements on fresh practice cases. The single extra letter in Follow-up 4 never restores the shift.

WORK_SUMMARY id=W819 verdict=NOTHING readable=no gate=none eye_data=yes minutes=57
