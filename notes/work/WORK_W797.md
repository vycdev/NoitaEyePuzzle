# W797 — Finish the fresh rank shuffle search over every generator start (Codex worker, GPT-6, 2026-12-15 00:25:05–00:59:19 UTC)

## Result

No generator start works for either fresh rank shuffle on either deck if the repaired passages are uninterrupted copies.
The two traversals agree over the remaining 2,080,372,188 phases. Combined with W783 that covers all 2,147,483,646 starts, including every common warm-up.
Only 38 settings survive three comparisons even after dropping uncertain columns. Following the card history leaves 11, and 12 more aligned columns rule out all 11.
All 48 practice packets pass at truth. The test neither establishes the copies nor decodes a message.

## Test as fixed before running

Tier 1, W797 only. No fitted key, language search or new blind claim. Targeted searches for fresh SD, rank shuffle, W783, stable deletion and 234899046 in `notes/IDEAS.md` and `data/research-map.json` found no matching entry. [W766](WORK_W766.md) tested fixed card maps at forks. [W780](WORK_W780.md) warns that overlapping untrimmed passages can demand conflicting maps. [W783](WORK_W783.md) Follow-up 5 supplies the first interval, already seen. Its direct rules use a different shuffle width. The unknown quantity here is survival in the remaining fresh 82-rank interval.

* Use W783 core, orbit and fresh with the two derived files, natural order, and matched deals checked against W671. Rebuild the 15 maximal consecutive stretches on fixed panel pair and offset from the 246 distinct trim_edges in `results/schedprice_2027_20261128/TIES.json`, adding one to body indices. Check the trim_windows union and sort as in W783 by decreasing length, ties by original number. Use copies only as a necessary condition. Shared letter readers and permutations of slots make the two decks at the starts of a copied run differ by a fixed relabelling of cards throughout that run. Require equalities to match both ways separately in each stretch.
* Verify W783 rank, rankcheck and rank_controls receipts for [0,L), L = 2²⁶ + 2594. Do not traverse it again. Check prime modulus p = 2147483647, order of 16807 and inverse. Phase h counts advances from 234899046 to just before the shuffle at raw c32. For each h in [L,p−1) test D9 (stop 9) and D (82 or 83) × W (Q) or I (inverse Q). Q resets to identity 0..81 each clock, swapping i from 81 down to 1 with nearest integer to i times the next state divided by p. Common clock resets per panel. Printed rank deletes the previous print from B. Undo the shuffle. For adjacent unmasked ranks r,s retain slot `s + [s > r]` if unequal. Omit the whole aligned column if either side ties, keeping the map across omissions. A conflict excludes that start regardless of earlier internal cards.
* Run only the eyes in two exhaustive traversals, one forward with descending swaps and last visits, one backward with ascending swaps and first visits from the right. Use common chunks of 2²⁴ phases with a short last chunk and different internal block boundaries. Compare phase counts and sums by chunk, at input and after each stretch. Check jumps, both endpoints, the old/new seam and period wrap. Cap both runs together at 65 minutes elapsed from paired launch. For any all-stretch pass use delay (h − stop − (32 − start)·81) mod (p−1) at every matching stop and start c1/c3, bars B[0]/5. Physically delete each predecessor, invert all nine messages, check all 15 full maps, print forward again.
* Require 48 fresh W783 NC100 packets using the local English and Finnish Kalevala, opening and repaired ties. Two per language × stop × frame × direction, covering the join, both endpoints and wrap. Require truth passes by both routes, literal inverse and forward replay, check wrong phases descriptively. Exhaust the local slot implication. Run each of W783's eight global body relabellings and eight random heads over 2²⁰ consecutive new phases, starting uniformly in [L,p−1−2²⁰] inclusive per packet, both decks and directions. Use Python Random with W797-specific streams. No statistical interpretation for the short nulls.
* NOTHING requires verified exclusion over the combined period in all four cells under the repaired-copy premise. Any full pass is UNCLEAR. Incomplete coverage or failed checks leave that scope UNKNOWN. No conclusion on other output rules or on whether the repairs themselves are true.

### Follow-up 1 — sensitivity to a single bad position

Fixed before the new runs to avoid a third traversal. Stretches 14 and 15 use disjoint physical positions on both panels. For the new range only, retain phases passing **either** one in both traversals, verifying the two lists. On those phases test whether all failures could be repaired by excusing one physical position everywhere it occurs, even allowing a fresh map on the far side. A failed stretch must contain that position and every conflict interval must straddle it or touch it. Use both a necessary intersection check and direct independent replay on remaining candidates. Phases failing both are already impossible. Also check how often the first two relaxed passes survive full physical inversion and which third stretches would suffice. These are conditional robustness checks, separate from the decision. W783's old aggregate does not license extending new sensitivity counts to that interval. If practice timing threatens the main cap, keep only the first-two joint passes and omit the single-position test.

### Follow-up 2 — damage on one panel

Fixed while the paired traversal was in progress, before the sensitivity analysis. Test whether a single damaged interval of up to seven raw positions on any one panel could save the new range. This allows wrong copied letters, bad glyphs or both, with no change to the clock or length. A print at c affects ranks at c and c+1, hence possible local slots through c+2. Ignore up to nine consecutive positions of that panel and let each affected stretch restart its map across the gap. Outside, every retained comparison stays necessary. Stretches 14 and 15 are at least nine positions apart on both panels, and 3 uses other panels. Thus at least two of these three must still pass unmodified. On their saved candidates, intersect the possible panel and gap starts from every failed comparison. Independently try all relevant gaps by actually splitting rows, cross-check tiny overlapping examples and include a positive damaged-copy control. Also count passes if a single whole panel other than W4 or E5 is ignored. For these five active alternatives or either unused panel, both long stretches remain mandatory. No conclusion on the two untestable panel omissions or on clock shifts. Keep the primary rule unchanged.

### Follow-up 3 — shorten the whole-period contradiction

Fixed after the two routes agreed, before searching for a shorter certificate. W783 already has zero passes after 14, 15, 3. Across the period only 38 settings pass all three, so hold those three assumptions fixed. Search the remaining 12 stretches for a minimum total number of additional aligned columns that would suffice, permitting either no use or one contiguous subinterval of each stretch. Report the minimum for a single additional interval, then optimize across combinations. Score an interval by the settings it contradicts using only retained column pairs. Verify the optimum independently by a second finite search or explicit lower bound, and publish a conflict witness for every remaining setting. This explains the exclusion and does not change it. No minimum claim over other anchor choices.

### Follow-up 4 — resolve ties from the preceding clock

Fixed after Follow-ups 1–3. Four new-range settings survive omitting all comparisons involving E2 under the tie-dropping rule. Test that omission, and the other six testable panel omissions, on the full physical inversions already made. Also check each of the 38 whole-period three-stretch passes by propagating both possible slots at c32 separately on every panel, keeping any slot on which both paths agree and still dropping uncertain columns. This stronger necessary condition uses no earlier bar, stop or frame. Verify by checking all 83 predecessor choices, compare to all physical aliases, count the remaining three-stretch passes and repeat the shortest extra interval search under both checks. Record any difference in scope. Use the same decision rule.

### Follow-up 5 — the E2 omission

Fixed after Follow-up 4. In the new range, one setting passes the remaining ten full comparisons when E2 is omitted. For every such setting and alias, replay the physical histories by direct removal and a separate slot recurrence. Report failures per original stretch. Find the minimum number of breaks confined to E2 with the same free restart convention, charging a position once across comparisons. Each unequal repetition on a failed alignment forces a break in a closed interval on E2. Verify by disjoint intervals and direct deletion. Also compute the unrestricted minimum for these settings using both W783 position searches. As a consistency check, close the ten retained copies under transitivity of equal letters, testing all maximal consecutive runs of newly implied pairs, including within a panel. Do not add opening ties or impose new source equalities. These are checks of a weakened premise only. No credit toward the 15-stretch decision.

### Follow-up 6 — can the last three panels alone suffice?

Fixed after the E2 exception failed the implied E4/E5 comparison. Step 2013 checked composed charts and W780 checked implied intervals on another geometry. Here use just W797's exact internal cards, no extra phase traversal. In the new interval hold 14 and 15 fixed and try all 32 subsets of stretches 9–13 on E4, W4 and E5. Compare the supplied stretches alone with closing the equal letters in those stretches and checking every resulting run. Keep every matching stop and frame. Check each outcome by graph closure and by direct equalities in a common column coordinate on these three panels. Require positive full-history practice cases in both languages and identify a specific repeated-card contradiction for the E2 exception. Report minimal subsets by inclusion, without extrapolating to the first interval.

### Follow-up 7 — dependence on individual E4 columns

Fixed after 9, 11, 14, 15 proved sufficient in the new interval. Retain both W4/E5 runs, then permit **any subset** of the added equalities in 9–13. An E4 position linked to either of the other panels also links to the third wherever 14 already ties them. This leaves 40 binary choices, one per E4 clock in c61–89 and c91–101. A hole allows a free restart. Find every inclusion-minimal set of choices sufficient for rejection on the 735 physical pair passes. Check each required clock by omitting it alone and give a passing example. For a setting, each conflicting pair rules it out if the full interval between those columns is selected. Intersect these conditions by retaining minimal unions. Check independently by branching on available clocks, using literal runs to verify the final sets. Check on all tiny subsets of a reduced problem. Report only the tested three-panel implication within the new interval and retain the original decision.

### Follow-up 8 — smallest extra set with transitive copies over the full period

Fixed after the new-range three-panel check. For the whole period keep 14, 15, 3 as before. Allow any subset of the other 174 edges, each costing one. Derive equalities by transitivity only, checking the same partial bijection on each consecutive run. For each of the 11 remaining physical three-run passes, each conflict requires all equalities on a closed interval of one of the induced runs. Combine these requirements and minimize the number of supplied edges that imply them. Check the upper bound by physical replay on every alias. Independently bound smaller costs by a second finite search using equality components. Include the restriction to W1, E2, W4 and E5 alone to see whether a fifth panel is needed. This is a minimum conditional on the three fixed stretches and these map checks. No change to the original decision.

## What was run

From the repository root with Python 3.9.6 and Apple Clang 21.0.0 on arm64. The output folder is [results/work/W797](../../results/work/W797/). Build products and sorted binary lists stay under `generated/work_W797/`. Use an empty W797 results directory to regenerate. The driver refuses to overwrite an existing traversal.

```sh
sh scripts/work/W797/build.sh
python3 -B scripts/work/W797/qualify.py
python3 -B scripts/work/W797/run.py
python3 -B scripts/work/W797/check.py
python3 -B scripts/work/W797/edges.py
python3 -B scripts/work/W797/robust.py
python3 -B scripts/work/W797/physical.py
python3 -B scripts/work/W797/damage.py
python3 -B scripts/work/W797/witness.py
python3 -B scripts/work/W797/ties.py
python3 -B scripts/work/W797/exception.py
python3 -B scripts/work/W797/late.py
python3 -B scripts/work/W797/columns.py
python3 -B scripts/work/W797/core_size.py
python3 -B scripts/work/W797/bound.py
python3 -B scripts/work/W797/validate.py
```

[common.py](../../scripts/work/W797/common.py) uses the W783 library, including the two different methods of removing the preceding printed card. `pass.cpp` uses W783's span loader and both comparison routines. Each internal block handles phases grouped by residue modulo 81, with 80 extra clocks of context. Moving 81 phases forward reuses the next clock's entire shuffle. Forward blocks hold 82,944 phases, reverse blocks 82,807. Each checks its far state by a separate power jump. The paired driver runs only two workers. For each deck and direction, each chunk stores 16 counts followed by 16 sums of phase numbers, starting before any filter and then after 14, 15, 3, 7, 8, 4, 9, 1, 2, 5, 12, 11, 10, 6, 13. Binary lists store sorted little-endian 64-bit words, 32h + 8·cell + pass14 + 2·pass15 + 4·pass3, where cell = 0..3 in table order. Each chunk's size and SHA-256 are in its receipt.

The compact check `python3 -B scripts/work/W797/validate.py` runs without compiling or using bulk files. It compares receipts and replays all 110 declarations that passed the first three relaxed comparisons, testing both short proofs by first-occurrence codes. It cannot itself certify that the initial sweep missed no settings. The commands above give a serial reproduction order. The original run compiled the separate `literal.cpp` check while the forward traversal finished, and overlapped some independent replays, with at most two heavy processes.

## Results

### Geometry, generator and controls

Both derived files agree on all 1,036 labels. Two reconstructions from the edges and one from the 18 windows agree. The first three comparisons use W4 c72–98 against E5 c70–96, W4 c38–62 against E5 c37–61, then W1 c33–52 against E2 c38–57, inclusive. The earliest previous rank is at c32. Internally, deleting one card puts the previous read at slot r or r+1. Deleting either of those slots next gives the same answer when `s < r` or `s > r`. There are 6,806 tie cases among 558,092 checked triples. An omission leaves every remaining equality constraint valid, including those spanning the hole.

Trial division verifies p. For N = p−1 = 2·3²·7·11·31·151·331, 16807 raised to N gives 1 mod p and raising it to N/q for each distinct prime factor q never gives 1. Its inverse is 1407677000. The transition at phase 67,111,457 to 67,111,458 is 1129147354 → 266590139. At phase 2,147,483,645 to zero it is 816101205 → 234899046. The last old delay 2²⁶−1 with stop 83 and c1 gives exactly the last old phase. Earlier frames and stops are just translations of the period within each deck. No independence of settings is assumed.

[Controls](../../results/work/W797/controls.json) took 4.77 s for qualification and 15.29 s for nulls. Both routes passed all 48 true phases, with full physical deletion and print replay on 48,864 characters. Each direction includes L−1, L, N−1 and 0. Eight seven-phase practice blocks straddling the two joins agreed with slow rank inversions in all four cells, including sums of phase numbers after wraparound. At phase +1 the packets passed only 2–6 individual stretches out of 15. Practice seeds are `797/practice/i/j` in language, stop, frame, direction order with replicate j. Each null uses the W783 packet with an independent `797/null/tag` start. The table gives counts after 14 and after both 14 and 15, out of 8,388,608 phases per cell and family. None also passed 3.

| Null family | D9 W | D9 I | D W | D I |
|---|---:|---:|---:|---:|
| Eight body relabellings | 2375 / 4 | 2414 / 4 | 2392 / 3 | 2320 / 2 |
| Eight shuffled heads | 2391 / 3 | 2324 / 4 | 2387 / 3 | 2416 / 2 |

### Exhaustive eye comparison

The [forward](../../results/work/W797/forward.json) and [reverse](../../results/work/W797/reverse.json) routes agreed on every count and phase sum in all 124 chunks, including the final 16,774,620 phases. The sorted lists for settings passing at least one of the first two stretches also agreed byte for byte, 10,824,615 records or 86,596,920 bytes per route. Forward took 869.99 s elapsed and 862.90 CPU, reverse 766.00 and 758.88. The [pair](../../results/work/W797/paired.json) took 870.09 elapsed seconds against the 3,900 s cap.

[Coverage](../../results/work/W797/coverage.json) checked in 4.70 s. Each new row covers [67,111,458, 2,147,483,646), with phase sum 2,303,591,029,981,097,682. The two W783 receipts agree on 68 old rows, including the four eye rows, with 67,111,458 starts apiece. They recorded counts at every layer and phase sums after 14 and 15, with no later eye passes. The combined phase sum is 2,305,843,003,844,984,835 per cell. The old interval uses the two published receipts. [Boundary checks](../../results/work/W797/edges.json) used a third implementation with Schrage arithmetic and physical deletion tables on 81 phases at both ends of each chunk. All 80,352 cell checks agreed on list membership and all 113 saved entries agreed on the three pass flags in 6.98 s.

Columns below are cumulative. The last four columns coincide between the new and combined ranges because W783 had no pass of the first three. There were **8,321,488,752 new** and **8,589,934,584 combined** phase/deck/direction settings.

| Setting | New 14 | New +15 | Combined 14 | Combined +15 | +3 | +7 | +8 | +4 through all 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D9 W | 588549 | 610 | 607470 | 636 | 7 | 0 | 0 | 0 |
| D9 I | 588298 | 594 | 607321 | 609 | 14 | 1 | 0 | 0 |
| D W | 597054 | 595 | 616274 | 621 | 7 | 1 | 1 | 0 |
| D I | 597227 | 609 | 616377 | 628 | 10 | 2 | 0 | 0 |
| Total | 2371128 | 2408 | 2447442 | 2494 | 38 | 4 | 1 | 0 |

No setting required the all-15 survivor procedure. The one five-stretch pass, D W at phase 2,063,881,588, fails stretch 4. No plaintext was produced or selected for reading.

### Follow-ups 1 and 2 — one position or a short damaged run

For the **new interval only**, any repair at one physical position has to leave two of 14, 15, 3 untouched. They are disjoint, including their two appearances on W4 and E5. Of 164,964 settings passing at least two of these three, none even has a common position in all failed stretches. The best passed 12 individual stretches in this restricted set. [Conflict intersections and literal deletions](../../results/work/W797/robust.json) agreed, including 19,683 tiny overlapping examples with holes (61.96 s). All other settings already fail at least two disjoint stretches.

The seven-print relaxation likewise leaves **zero**. Only five settings among those 164,964 had any panel common to all failures. None admitted a nine-position gap. This covers one damaged run of up to seven printed cards, with unchanged clock and length. It also covers one nine-position interruption of copied letters alone. In 32 fresh damaged practice cases the true gap always worked, with 31 needing an explanation and one already consistent. [Checks](../../results/work/W797/damage.json) included 59,049 tiny gap trials (20.79 s).

[Physical replay](../../results/work/W797/physical.json) took 87.53 s. On the 2,408 new double passes, the relaxed comparison had omitted 5,753 of the 125,216 aligned columns across the two long stretches. For all 7,224 matching stop and frame declarations I inverted the prints, compared all maps and printed forward again. All 7,354,032 card positions replayed exactly. Only 189, 184, 194 and 168 settings respectively still passed both long stretches, 735 in total. The aliases of each setting agreed on the full map decisions. Every choice of one more complete stretch still left at least one of the 735. The pass masks are in `patterns0..3.json` and `literal0..3.json`, with the least significant bit corresponding to 14 in the listed order.

### Follow-ups 3 and 4 — smaller whole-period proofs

Holding the first three stretches fixed, the [38 local witnesses](../../results/work/W797/witness.json) require 20 extra aligned columns if the original drops are retained and only one continuous interval per added stretch is allowed. No single one of 1,535 intervals suffices. W1 c64–78 against E2 c74–88 excludes 36 and E3 c67–71 against W4 c79–83 excludes five, with three overlaps. Branching on an uncovered setting and separately testing all length partitions below 20 agree (0.63 s).

The stronger [tie check](../../results/work/W797/ties.json) took 1.38 s. At c32 keep both possible slots. After that, once the paths meet, even equal successive ranks are unambiguous. Enumerating all 83 earlier bars gives the same forced positions. Just 11 of the 38 pass the three comparisons on those positions. Full histories give the same 11 settings, representing 30 of the 110 declarations. **E1 c61–72 against E2 c73–84 rules out all 11.** For example at D9 I phase 207,558,394, E1 c64 and c69 give slots 9 and 45, while E2 c76 and c81 both give slot 9. There is no bijection. The 12-column minimum under both refinements holds even allowing several extra intervals on distinct stretches.

### Follow-ups 5–7 — why the E2 exception fails

These results concern **only the new range**. Ignoring one whole panel other than W4 or E5 left four local passes, all for ignoring E2. On full histories there was just one, D9 I phase 1,210,675,041. The delays from stop 9 are 1,210,672,521 at c1 and 1,210,672,683 at c3. Both histories give 1, 5, 8, 3 and 2 conflicts on stretches 1–5 respectively. [Direct motion and physical deletion](../../results/work/W797/exception.json) agreed (0.07 s). Fixing the separate map checks would need at least five E2 breaks. Disjoint intervals 40–44, 45–48, 50–55, 76–82 and 85–90 certify the bound, and their right endpoints work. Allowing positions on either side costs four by both W783 searches. This only repairs the separate map tests.

Even without E2, the ten other copies imply more equalities. Stretch 11 equates E4 c61–73 with E5 c62–74. Stretch 9 links E4 c72–89 to W4 c75–92, which stretch 14 links to E5 c73–90. Thus E4 c61–89 and E5 c62–90 must be copies **without a break**. E4 c62 and c78 both read card 80 while E5 c63 and c79 read 41 and 79. So the apparent exception also contradicts the retained copies.

[All 32 subsets](../../results/work/W797/late.json) of stretches 9–13 with 14 and 15 fixed took 17.48 s. The separate tests leave seven passes even using all seven stretches. Combining implied copies leaves none. The sole inclusion-minimal sufficient subset of whole stretches is 9, 11, 14 and 15. On those four the count falls from 27 to zero. Graph reachability and a shared column coordinate agree, and all 16 fresh bilingual practice histories pass all subsets.

[Individual columns](../../results/work/W797/columns.json) took 9.93 s. For E4 clock t, its partners are W4 at t+3 and E5 at t+1. On t = 69–95 those partners are already linked by 14, so either E4 equality supplies both. With both W4/E5 runs fixed, there are four inclusion-minimal sets of extra E4 clocks. They are 62–89, 62–88 plus 97–101, 62–87 plus 93–101, and 62–82 plus 91–101. Thus **28 additional columns suffice and 21 specific ones are indispensable** for this three-panel test. Dropping any one of c62–82 even with every other column present admits a pass. Minimal unions of conflict intervals and an independent 7,811-node deletion search agree. The receipt gives an example for each needed clock. Both procedures agreed on 25,600 tiny subset checks.

### Follow-up 8 — whole-period minimum with the first three stretches fixed

[Counting additional equalities](../../results/work/W797/core_size.json) took 0.30 s. Identify the endpoints of the 72 fixed pairs, then partition possible extra links into connected groups. The 174 supplied choices reduce to 135 distinct links in 65 groups of at most four vertices. In each group enumerate all subsets and price each requirement by the fewest supplied links that imply it. A setting fails if at least one conflicting interval is fully linked. Branching on an unsatisfied setting gives **12** extra equalities even with transitivity. For a proof using only W1, E2, W4 and E5 the minimum rises to **13**.

| Required raw copies | First side | Second side | Columns |
|---|---|---|---:|
| Fixed 14 | W4 72–98 | E5 70–96 | 27 |
| Fixed 15 | W4 38–62 | E5 37–61 | 25 |
| Fixed 3 | W1 33–52 | E2 38–57 | 20 |
| Finish with 1 | E1 61–72 | E2 73–84 | 12 |
| Or finish with 4 | W1 68–80 | E2 78–90 | 13 |

Either finish alone suffices. The two certificates use four uninterrupted comparisons each, with 84 or 85 aligned columns. Both were checked on the actual histories for every remaining alias.

The [independent lower bound](../../results/work/W797/bound.json) took 406.83 s. For every possible conflicting interval, count only the groups needing **some** extra link. Combine the possibilities across all 11 settings. With four panels, no combination uses at most 12 groups. With all panels and a budget of 11, just one set of 11 groups remains. Each must then receive exactly one link. All 2,097,152 distinct assignments of those links leave some setting without a contradiction. This proves both minima under the stated restrictions.

## Limits

The 246 repaired pairs came from the observed panels. They have no independent status as plaintext copies. All exclusions require the specified fresh rank printing rule, common clock, one fixed direction, predecessor deletion, and shared letter-driven slot changes throughout each assumed copy. Passing a map test would still not demonstrate a cipher or a reading. The two small null families provide no significance claim. Other printing rules, different panel clocks and interrupted copies beyond the tested relaxations remain open.

The full-period result relies on the old counts through 14, 15, 3. W783 did not retain the individual phases passing only the two long stretches. The three-panel and damage results therefore apply only to the new interval. The whole-period minima hold with those first three stretches fixed. No global optimum over different initial stretches is claimed.

## Next

The prescribed period is exhausted and both histories and abbreviated proofs have been checked. I stopped before an hour because extending the remaining robustness claims needs another eye traversal outside the assigned interval. A separate item could collect the old two-stretch passes and test the three-panel result there, about 3–5 minutes including both routes and physical replay. No new phase range remains for the main test.

WORK_SUMMARY id=W797 verdict=NOTHING readable=no gate=none eye_data=yes minutes=34
