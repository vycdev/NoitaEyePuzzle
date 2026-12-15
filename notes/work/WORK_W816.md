# W816 — Can two printed cards steer the next shuffled row? (Codex worker, GPT-6, 2026-12-15 03:17:59–04:11:52 UTC)

## Result

No literal setting finished even one panel. The longest prefix was `VBKBXCNBPJC`.
Fifteen observed transitions rule out all twelve Finnish settings even if every pair can have its own fixed table entry.
Three more transitions cover all 48 English and Finnish settings.
Even with two independent tables, a different constant on every panel and unrestricted first two outputs, all 48 settings fail.
This leaves other row generators and arbitrary clock sequences open. There is no reading of the Eyes.

## Test as fixed before running

Tier 1, W816 only. The nine panels are public and previously examined. [W756](WORK_W756.md) tested rows driven by the previous letter, [W790](WORK_W790.md) decided that supplied-clock rule and [W804](WORK_W804.md) used the previous printed glyph. Its short contradiction need not work when two histories ending in the same card differ one card earlier. Targeted searches of notes/IDEAS.md and data/research-map.json for the job IDs, shuffled rows, predecessors, two-back, penultimate and last two outputs found IM30-DICE_ECHO (a seeded row per pair) and previous-letter contexts, no identical test. Here the two arguments index one table or two separate tables of residues, and the specified generator supplies the clock. Only the literal settings name letters. No fitted Eye key recovery, language optimization, gate or held-out claim.

Use data/derived/messages.json and the base-five digits in data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check c0 against slots 74..82, c1,c2 = 66,5 and the shared openings through their splits. Replay results/work/W671/deck.json, starting at 234899046, multiplying by 16807 mod p=2147483647 before each R(n)=floor(((n−1)s+floor(p/2))/p). Exchange slot i with R(i+1) downwards from 82. B=D9 after 9 draws or D after 82, also D with a singleton draw. Keep the matched continuation. From it shuffle 31 fresh identity lists of length 82 by 81 descending exchanges each. Use the specified direct or inverse orientation Q, C(j)=j or floor(82j/30) and y=Q[r][C(j)]. Draw k[t]=R(30) once per clock after those rows, skipping k[0] for the reset. All panels restart together. Preserve the frame before raw c1 or c3. Delete g from B in order to read rank y, starting with B[0] at c1 or the retained c2 at c3. A deleted first read fails. At t>0 g is the last printed card and h the preceding one, taking the initial deletion at t=1.

Recheck all 48 records of results/work/W756/split.json in both directions. Identical beginnings after reset still imply the same row. Keep its FI30 IDs 6,7,12,13,20,21,22,23,38,39,46,47 in order. Use the W804 model, practice, rows and verify routines and W756 library where applicable. Only write under scripts/work/W816/, results/work/W816/, generated/work_W816/ and this note.

1. Literal first, 12 × 8 keywords × two signs. Deduplicate the W720 keyword followed by A–Z ÅÄÖ space in encounter order to name j. Use H[x]=ord(keyword[slot_B(x) mod len(keyword)]) mod 30 on the original keyword. Start on row 30 then use r=(H[g]+e H[h]+k[t]) mod 30, e=±1. Verify all prefixes and first failures by forward letter trials, re-encrypt prefixes with their frames. Read complete panels and longest prefixes. Only sustained Finnish or English with exact re-encryption of all nine panels and independent replay is a solution.
2. Allow any common initial row 0..30 independently, and add any constant d mod 30 after reset. Intersect the sets of r−k[t] for each ordered pair. For each sign and constant require H[g]+e H[h]+d in every corresponding set. Allow collisions. Enumerate loop values directly. Propagate both ways until stable and branch on narrow domains, covering all remaining values. For minus a common translation can fix one entry to zero. For plus one can shift all entries by 15 without changing any sum. Never invert 2 mod 30. A contradiction at reset or one empty pair already suffices for all constants.
3. Separately allow U[g]−V[h] with unrelated tables (sign and constant absorbed). Use W804's difference search on the two copies of the alphabet. A checked rejection here also excludes both shared rules. Check negative decisions by physical forward row enumeration and exhaustive branch replay. Verify any full feasible witness in memory by emission without naming text. Compatibility alone gives no reading. NOTHING requires literal misses and checked rejection of every shared cell. Capped, unchecked or inconsistent decisions are UNKNOWN. Report the independent result separately.

First compare against exhaustive assignments on tiny composite moduli, including loops, odd cycles, opposite directions and impossible cycles with nonempty edges. Make 48 Finnish practice packets, one per ID, sign and mode (literal or free shared with varied constants and resets), using normalized public data/reference_texts/kalevala_finnish_pg7000.txt, actual lengths and shared openings of the two triples. Check collisions, equal last cards with unequal predecessors, physical round trips, legal generating assignments, literal controls and unrestricted decisions with short diagnostic caps. A timeout is never a negative. Use labelled Python Random streams rooted at 816. Compare eight common random permutations of the body labels (retain c0) and eight permutations of deck slots 0..73 (keep the tail), with unchanged generator instructions, same twelve IDs and both relaxations. Count failures descriptively, no p-value. Limit each of search and verification to 1,500 CPU seconds on Eyes and 600 on comparisons including follow-ups. For the main run allow up to 100 seconds per route per Eye ID and 2 per comparison ID, half for each relaxation, sharing remaining shared time over remaining sign/constant cases. Check both row constructions even when a local obstruction suffices.

The following additions were each fixed before that test ran. They leave the original decision unchanged. The protocol entries are grouped here for reference.

### Follow-up 1 — return after a practice edit

The main literal menu failed. Before generating these additional practice draws, predict that two consecutive equal glyphs ending at or after the last edit force identical continuation, since they reset both inputs. A single match need not suffice. The second input should delay returns compared with W804's typical six places. Measure batch 47's X₄, one plus the last differing offset before four consecutive equal outputs, measured from the first difference, censored at 40. Use 2,000 independent draws per alphabet and edit length 1..4. Take 64 letters from each full public Kalevala (also data/reference_texts/kalevala_english_pg5186.txt, same NFC uppercase and space normalization), first 20 shared, each edited letter changed uniformly, suffix shared. Cycle both signs, all eight keywords and twelve tables, with EN27 counterparts for practice only. Check both direct physical emission and index arithmetic, report medians and share at most four. No Eye statistics.

### Follow-up 2 — a short proof for arbitrary pair tables

All twelve cells have an impossible pair. Test a still larger class with a separate unrestricted residue per ordered pair. Seek a minimum number of observed transitions at c4 or later jointly refuting the twelve by single-pair contradictions, and separately cover all 48 W756 settings if possible (including EN27 with its own modulus and tape). Each observation uses its two preceding cards, with the retained c2 as the earlier one at c4. Enumerate subsets per pair and minimize the union via set cover, pruning dominated choices. Check the lower bound independently and replay the proof directly from base-five digits, with W804's jump-ahead generator, forward lists and no use of the search's inverse tables. Also check minimality or bounds on toy systems. Compare coverage on the 16 earlier packets. Budget up to 60 CPU seconds per route on Eyes and 30 on comparisons. No widening of the main verdict.

### Follow-up 3 — do cycles still matter without those contradictions?

Drop every occurrence of each impossible ordered pair, and every event touching any of its three observed glyphs, separately by panel. Keep only the remaining nonreset events with their printed predecessors. Decide the two independent tables on what remains. Also test every shared sign and constant directly, regardless of the independent result. Require full proof replay, or re-emission on retained events for a positive. Repeat on the same comparison packets. Separately compute the exact minimum number of observed positions hitting every locally impossible subset of pair occurrences, allowing one position to affect three events. For fixed-position substitutions this lower bound can be raised by one if the untouched events are inconsistent. Use practice substitutions and small complete enumerations to check the bound. Limit 90 CPU seconds per route on Eyes, 65 on comparisons. Changes in length, altered clocks and changed tables fall outside this argument.

### Follow-up 2a — bound the covering calculation

The first compact checker stopped because its EN27 comparison included W804's three extra FI30 rows. Restrict it to the first A+1 rows. Then the unpruned comparison run's subset table grew too large. I interrupted it at about the planned 30-second allowance, with no claimed result. Debit 35 CPU seconds to comparison work. Before restarting, prune a partial cover whenever the remaining groups together cannot cover all outstanding settings, with an explicit 25-second comparison CPU cap for this revised pass. Same observations, lower-bound check and decision.

### Follow-up 4 — change the columns

W804 tested affine images for a one-card row rule. Keep the two independent tables, common reset and specified digit stream. For **all** 48 W756 settings, use every a C(j)+b mod 82 with a,b in 0..81 and A distinct positions, including nonunit multipliers. Deduplicate by actual set across both column rules within a given deck, orientation, alphabet and frame. Expect the same 88,560 settings as W804. Test legality first by pair, then require a single difference assignment to all pairs. Verify by mapping columns forward, checking the same exclusions or branch covers. Cover both frames from their own start. Test on an affine plant per original setting with varied resets and unrelated tables, then on the same 16 comparison packets and the Eyes. Count local survivors and checked rejections. Compatibility only, no letter selection. Limit to 400 CPU seconds per route on Eyes and 230 on comparisons. Stop a route at budget and keep any uncompleted cells UNKNOWN.

### Follow-up 5 — change the clock

Keep the twelve original FI30 cells, reset free, independent tables. Replace k[t] by a k[t]+b t mod 30, all 900 coefficients including zero, so a fixed clock, scaling, reversal and linear drift are included. A separate constant can still be absorbed into the tables. Test pair choices and common assignments as in Follow-up 4. Count any duplicate tapes after subtracting their first used digit. Check a fresh practice packet per cell with the modified clock and unrelated tables, and both comparison series, before Eye decisions. Allow up to 175 CPU seconds per route on Eyes and 100 on comparisons. No change to the original decision. For both follow-ups, failed local tests suffice. For passing local tests run W804's exhaustive difference search with full branch replay, charging any timeouts as UNKNOWN. Unfinished cases may be retried under the remaining budgets.

### Follow-up 6 — any two fixed distances into the printed history

Keep SD deletion of the immediately previous glyph and the generator-clock rule. Change just the inputs to the two independent tables. Choose any fixed pair of positive distances i≤j, the same at every nonreset clock on all panels. At t use the printed glyphs at t−i and t−j, substituting the initial SD predecessor for any negative index. No wrap. Order swaps are absorbed by the independent tables. Equal distances are allowed. At maximum body length T, distance T−1 still reaches the first glyph at the last clock. Enumerate through T inclusive, with T representing T and above. Identical beginnings still have the same row. Use the same twelve IDs, all 16 comparisons, unrestricted common reset, no text scoring. A contradiction at reset, a repeated pair with no allowed value or a complete checked branch tree suffices. If the still-empty history already disagrees through t<i, charge that conflict to all j≥i. If the first j clocks already refute a choice, the same evidence covers all larger j. Count all settings before these shortcuts. Replay the forward lists independently and recompute each distance by explicit history lookup. Check a fresh practice packet per ID with both inputs possibly missing and test tiny histories. Cap each route at 100 CPU seconds on Eyes and 70 on comparisons. Keep any caps UNKNOWN.

### Follow-up 7 — leave out entire panels

Follow-up 3 still leaves the possibility of a few changes on one damaged panel. For each of the twelve settings test all 36 choices of seven panels. Allow a new independent pair of tables and common reset for each subset, with the supplied tape. An empty intersection or checked proof on the subset is also a proof for every superset, so failure for all seven-panel choices requires changes on at least three panels. Report the first failing local pair or full branch counts, keeping all caps UNKNOWN. Use 24 fresh controls with unrelated tables and test planted support on retained panels. Compare all 16 packets. First pass using W804's basic order, up to 0.2 CPU seconds per route per Eye case and 0.01 per comparison. For caps retry with W804's weighted order and anchor selection from fresh domains. Total allowance 250 CPU seconds per route on Eyes, 110 on comparisons, with at least 5 seconds headroom. Earlier decisions unchanged.

### Follow-up 7a — finish the capped comparisons

The seven-panel Eye decisions completed. Seven comparison subsets and one unrestricted practice subset remained capped even on the second order. Try W804's weighted order again with up to 4 CPU seconds per route on each unresolved comparison and 10 on the practice case. Recheck the planted assignment whether or not search finishes. Preserve both first passes.

### Follow-up 8 — how many clock readings would have to be wrong?

Relax the twelve independent-table decisions by ignoring any three nonreset clock readings, allowing even unrelated per-panel rows there. This covers any three isolated digit errors. It keeps all preceding printed glyphs, the time indices and the row bank fixed. Group the observations by clock. For every locally impossible pair identify all involved clocks. Find the minimum number q of these clocks whose deletion restores local legality, by exhaustive subsets or branching on a failed pair, checked independently. Drop **all** involved clocks. This spends at least q of any real repair, so it remains to cover at most 3−q clocks outside that union. Partition those into consecutive groups of six. Test deletion of every choice of 3−q entire groups. If q exceeds three, the local bound suffices. A proof on fewer constraints covers all its supersets. If a grouped relaxation passes or times out, subdivide into smaller groups or retain UNKNOWN. Every claimed rejection requires the independent forward route and branch check. Track the number of clock choices covered. First check against full enumeration on tiny examples and planted packets with three changed digits, then apply to the 16 comparison packets and the Eyes. Allow up to 200 CPU seconds per route on Eyes, 110 on comparisons. No conclusion on a skipped draw that shifts subsequent clocks.

### Follow-up 9 — what if panels use different constants?

Identical histories need not share a row if an extra term changes by panel. Keep a common reset but give each panel a fixed bias, with at most two values among all nine. Allow every division of the panels. The two independent tables absorb a global shift. Normalize the E1 bias to zero and choose a nonempty subset of the other eight to receive d=1..A−1, or all zero once. Test **all** 48 W756 settings, since split exclusions after reset no longer apply. Screen both independently built row lists, retaining the supplied clock. Require a checked contradiction for each grouped choice, physical replay for any compatibility. All choices need decisions even when different biases happen to leave the same set of allowed rows for a pair. Compare to exhaustive toy counts and fresh bilingual practice packets with both classes represented. Test the 16 earlier comparison packets in order, dividing their time across the settings. Allow up to 280 CPU seconds per route on Eyes, 110 on comparisons. The comparison budget can limit coverage. No inference from differences in completeness. Use the same rule for retries on caps.

### Follow-up 10 — independently chosen panel biases

All two-bias Eye choices failed. Before extending the menu, finish the two incomplete comparison cells under the original Follow-up 9 budget with 5 seconds each and finish the one capped grouped practice case from Follow-up 8 using W804's weighted order. These retry allowances do not change the main decision.

Now allow each panel its own constant after reset, retaining all other Follow-up 9 rules. This gives A^8 normalized choices in each of 48 settings. First exhaust assignments to the nine panel biases subject only to one allowed residue per ordered pair, using incremental intersections. Check counts independently from forward emissions with another branching order, including counts by number of distinct biases. Compare the ≤2 slice with Follow-up 9 exactly. A local pass alone says nothing about additive tables. For every tractable cell test the local survivors against the two independent tables, in increasing bias-count order, with physical positive checks and full negative proof replay. Give priority to closing the ≤3 slice across all 48. A capped result is UNKNOWN. No likelihood claim or fitted reading. Check against exhaustive tiny multi-panel systems and fresh practice packets with ≥3 biases. Include both comparison series, with explicit counts for partial coverage. Allow up to 850 CPU seconds per route on Eyes and 140 on comparisons, including follow-through work in this extension. Stop early if a full branch cover is obtained. Check the exact local enumerators before allocating the remaining search time.

### Follow-up 10a — check all local survivors

Both local traversals completed on the Eyes. There are 1,134,315 normalized bias vectors across settings after local checks, including 19,390 with exactly three values. Before testing them, fix a single pass ordered by bias count within each setting. Reuse the checked ≤2 slice. For ≥3, intersect rotated masks on a persistent graph and independently reconstruct the edges from direct emission lists. Choose one translation anchor, propagate differences and split until a solution or contradiction. Replay every refutation by a direct table-of-pairs checker in a different queue order. Verify the two sorted lists of local bias assignments exactly before the new decisions. First test on fresh planted paths and tiny graphs, including impossible nonlocal joins. Use up to 780 CPU seconds per route on Eyes (reserve 60 for retries), and 115 on comparisons. Account for both local traversal costs. For comparisons prioritize the three-value slice, then smaller full local lists, dividing the remaining allowance across eligible cells. Report all missing coverage. Counts only.

### Follow-up 11 — standalone replay

Before rechecking the headline result, fix a small independent checker using only the CSV, the keyword list, the compact positions and the generator constants. Reconstruct the direct and inverse rows by tracking individual positions in each exchange. Require the exact reported pair contradictions on the fifteen and eighteen observations, check the literal prefixes through their first failures and count aliases of the complete row-selection functions. Check for an earlier local contradiction on the twelve settings by a forward chronological scan, counting raw columns starting at c0. No search widening or significance test. Allow 20 CPU seconds on Eyes.

### Follow-up 10b — finish the three-bias comparison slice

All 48 Eye cells closed. Use up to 17 remaining comparison CPU seconds per route from Follow-up 10 on the outstanding three-bias assignments, then any earlier individual caps at larger widths. Rebuild the same sorted vectors and test only missed or unfinished indices, changing just the choice of translation anchor. Confirm the full local counts on comparison cells where the first count timed out, up to 3 CPU seconds per route. Any incomplete comparison remains UNKNOWN.

### Follow-up 12 — no initialization assumptions on the first two outputs

The fifteen-observation proof begins after the first two outputs, but the arbitrary panel-bias proof used them. Test whether any special opening rule can matter there. Discard both t=0 and t=1, keeping the observed cards as predecessors and the exact clock alignment from t=2. This removes every dependence on the initial deletion, the missing earlier card, the first two row choices and whether they were common. Check all 48 original settings with unrelated U,V and any one additive bias per panel. Two traversals must agree on local counts, and on the complete sorted vectors used for each new branch search. Recheck even the earlier locally admissible choices because their constraints are now weaker. If very large local sets remain, prioritize three or fewer biases, then the remaining settings in order of local count. Use 48 fresh practice packets with arbitrary starting pairs and confirm planted support after deleting the first two events. Include the same comparisons with capped coverage. Maximum 1,000 CPU seconds per route on Eyes, 90 on comparisons. No new literal search. Report all unresolved decisions. Stop this extension if a complete cover is achieved.

### Follow-up 12a — allocate the remaining decisions

Both local passes completed on the Eyes with 9,181,456 settings surviving. The two largest cells are IDs 13 and 23. Use the same graph search and explicit proof replay as in 10a. Run all choices with at most three distinct biases first, then the smaller cells by count. For the two largest cells use a separate process apiece as capacity permits, with limits reflecting their counts and earlier per-case costs. Try the earlier cases within 185 CPU seconds per route and the large cells within 280 (13) and 490 (23), with any remaining time below the overall allowance for unresolved cases. Comparisons get 75 CPU seconds per route for the branch stage, three biases first. Local counts are independently checked even where deeper tests do not finish. Account for all unfinished cells.

### Follow-up 12b — handle the large opening cases

Three-bias cases in IDs 13 and 23 took 251 and 543 microseconds of search per assignment. To cover the large cells use the same search with priority for small domains during propagation, precomputed reflections, and an independent checker reusing the graph topology. It must still verify the complete split cover from direct row pairs. First compare small exact decisions, all 48 open-start positive controls and both three-bias counts against the first traversal. Keep these timing and cross-check costs within the full job limits. For a cap, resume only the unexplored sorted indices if time permits. Never count an unfinished traversal as rejection.

### Follow-up 12c — complete small comparison cases with the faster checker

The standard opening comparison exhausted its allotted time with some three-value decisions incomplete. In this separate last comparison allow 48 CPU seconds per route from the W816 total for the new propagation order. Test unfinished subsets with at most three distinct constants first, then previously capped individual assignments at larger widths. Enumerate the same indices from the same exact sorted lists. Everything outstanding remains UNKNOWN. No additional Eye menu.

### Follow-up 13 — different numbers of opening draws

A remaining timing question is whether printing the frame and first output consumed generator digits. Moving along the tape is different from adding a constant. Keep the two independent tables, common reset, initial SD deletion and missing-card rule of the main test. Do **not** add panel constants. Independently for each panel consume anywhere from zero through f+1 digits before the first nonreset clock, where f is the raw reset column. These bounds allow one optional draw on each earlier raw field including c0 and the reset itself. At t≥1 use k[t−1+offset[p]]. This includes the original all-one choice. Test all 48 original settings since equal beginnings need not share later rows. The menu is 24 × (3⁹+5⁹) choices. Verify distinct tape phases. Count assignments by intersecting on repeated pairs, with separate forward and inverse checks in different panel orders. Check every local survivor using the independent-table decision and proof replay. Check small exhaustive examples and 48 fresh plants first. Use up to 200 CPU seconds per route on Eyes and 36 on comparisons, with explicit counts of uncompleted choices. No further widening.

### Follow-up 13a — finish the partial comparisons

The Eye offset test completed. Before retrying the small set of unfinished comparison batches, keep the same exact test and give each affected cell up to two CPU seconds per route from the unspent comparison allowance for Follow-up 13. Recheck the local counts and retain the earlier receipts.

### Follow-up 14 — exhaustive six-residue arithmetic audit

Practice only. Complete the mod-6 control beyond the original singleton and loop tests. Test every subset of residues on every edge of a signed triangle and of a loop with both directions, for each sign and constant. Check every four-edge mask tuple on the two-by-two independent graph. Evaluate the reference by enumerating every assignment and marking all supersets of its observed residues. The independent square can reuse a decision under arbitrary vertex translations if the reference agrees on every translated tuple and the enumeration covers every tuple. Require the existing search and proof reader to match every decision, including parity contradictions. No new Eye or comparison settings.

### Follow-up 15 — a single bad terminal card with an explicit impossible cycle

The original 48 Finnish cases were valid, and the impossible cycles were tiny. Check both properties together at full size. Make 48 new Finnish positive/negative pairs across the same IDs, signs and modes. Preserve every length, the opening construction and at least all but 65 letters. Reserve the last twenty positions of E1, W1, E2 and five of W2. Choose four distinct cards giving a rectangle of pairs. Use legal letters to visit three corners four times each, choosing legal successors to narrow their allowed residues. Require those three sets to be singletons. Reach the fourth corner on the very last W2 transition and nowhere else. Replace that final output by one offered at a different residue and absent at the forced one. Use the first successful construction in at most 500 draws per case. The deliberate construction checks correctness and cannot estimate a random edit rate. Demand physical re-encryption of the positive, no empty ordered-pair set in either version and explicit failure of the alternating sum on the negative, checked by exhaustive residue combinations. Also require the two independent-table decisions and the specified shared sign and constant to agree on each pair, with full proof replay, within two seconds per diagnostic. No Eye input or further model extension.

## What was run

All new code is under `scripts/work/W816/` and the [compact results](../../results/work/W816/) include the [short proof](../../results/work/W816/compact.json). Run from the repository root with Python 3.9.6, the standard library and clang++ in C++17 mode. No installations. The new programs adapt W804's model and W790 input redirection for W816 only. The comparison seeds are `816/body/0` through `816/body/7` and `816/head/0` through `816/head/7`. Practice uses separate labelled streams. W804's `verify.py` supplies jump-ahead checks, `spacing.py` the column catalogue and `rows.cpp` its search, anchor and proof routines. No previous job's output is overwritten.

```sh
w=scripts/work/W816
sh "$w/build.sh"
for task in practice tiny
do
  python3 -B "$w/test.py" "$task" || exit 1
done
for task in run forks compact residual
do
  python3 -B "$w/$task.py" || exit 1
done
for task in columns clock
do
  python3 -B "$w/scan.py" "$task" || exit 1
done
for task in retry lags omit finish_omit digits phases finish_controls bias
do
  python3 -B "$w/$task.py" || exit 1
done
for task in test null eyes
do
  python3 -B "$w/biasrun.py" "$task" || exit 1
done
for task in proof biasfinish opening
do
  python3 -B "$w/$task.py" || exit 1
done
for task in null small
do
  python3 -B "$w/openrun.py" "$task" || exit 1
done
for task in test 23 13
do
  python3 -B "$w/quick.py" "$task" || exit 1
done
for task in openfinish delays delayfinish finite cycles buildcheck proof totals
do
  python3 -B "$w/$task.py" || exit 1
done
```

Independent jobs sometimes overlapped. There were at most two CPU-heavy processes. Counts on completed traversals are deterministic. Which cases finish under a CPU cap may vary. The submitted receipts can be checked with `python3 -B scripts/work/W816/audit.py` before rerunning any timed jobs. A fresh run can record its own manifest with `python3 -B scripts/work/W816/audit.py --record`. For a short check run just `python3 -B scripts/work/W816/proof.py`. It only needs the public CSV, the compact receipts and Python. It recomputes the observations before reading the receipts.

### Why these exclusions work

For nonreset observation t let S contain each residue x for which row (x+k[t]) mod A offers its successor among the A columns. The printed pair fixes x. Intersect all its S sets. If any intersection is empty, even a separate table entry for every pair cannot work. If all are nonempty, a separate entry per pair suffices for row legality, but a decomposition into tables may still be impossible.

In `shared.cpp`, subtract the constant, combine opposite directions by the sign and enumerate x+e x on loops. Each ordinary edge filters the recipient values to those supported by some remaining source value. This cannot remove a solution. If propagation stops without contradiction, branch on every value of one narrow domain. The checker uses explicit allowed pairs and a different queue. It demands an actual empty domain at every negative leaf and covers each child of every split. Odd sum cycles retain their full modular constraints. The minus case has a free common translation. Adding 15 to every entry preserves a sum mod 30, so one anchor can use 0..14 for plus.

The independent test has separate vertices U[g] and V[h] and requires U[g]−V[h] in the intersection. Setting U=H and V=−eH−d embeds the shared rule. Translating both tables together leaves the difference unchanged. The solver can therefore fix one vertex to zero per connected component, or just one globally. An empty set can close all 60 shared choices at once. The second route builds forward emissions after physically deleting g. A compact split tree records just the variable choices and contradictions in memory. The checker regenerates the values and verifies the whole tree. `scan.cpp`, `replay.hpp`, `biasrun.cpp` and `quick.hpp` reuse this argument for larger menus. The last two reuse graph connectivity across assignments and check support using independently enumerated pairs.

## Results

### The direct contradiction

Both reconstructions agree on 1,036 glyphs including c0. Both W756 split checks reproduced all 48 records. The 36 split failures occurred first at raw c3 (2), c6 (14), c10 (4), c21 (14) and c25 (2). The remaining twelve have 50 groups each where the same last glyph at the same clock has different earlier cards. The one-card rule's contradiction does not transfer by itself.

Here is the entire short proof. Read the cards in print order h then g. Each column gives the raw position of the successor. The last column credits each of the twelve settings to just one contradiction.

| Earlier, last | Panel and raw column | Successors in order | IDs ruled out |
|---|---|---|---|
| 63, 79 | E1 c85, W4 c91, E5 c33 | 81, 6, 27 | 7, 12, 20, 38 |
| 57, 34 | W1 c84, W3 c58 | 62, 51 | 22, 46 |
| 75, 54 | W2 c6, E3 c6, W3 c6, E5 c69 | 69, 2, 23, 9 | 21, 39 |
| 47, 17 | W2 c70, E3 c104, W3 c44 | 52, 4, 67 | 6, 47 |
| 30, 71 | E3 c83, W4 c57, E5 c65 | 16, 75, 55 | 13, 23 |
| 5, 47 | E4 c21, W4 c21, E5 c21 | 77, 60, 33 | Completes the 48-setting proof |

For example, ID 22 uses D, direct spread columns and frame c1. Delete 34. For W1 c84 the legal row numbers minus the clock digit, reduced mod 30, are {1,3,6,9,10,12,16,18,19,22,23,26}. For W3 c58 they are {4,5,7,13,21}. No number works in both places. This argument never assumes that similar passages say the same thing.

For the minimum in Follow-up 2, enumerate every subset of observations at each pair from c4 on. Keep the cheapest subset for each mask of settings it rules out. Dynamic programming takes at most one subset per pair because unioning two can only help. A second recursion picks an uncovered setting and considers every way to cover it. Both give 15 for the twelve, 18 for all 48. This minimum counts transitions under this local test alone. In particular it excludes no shorter argument using cycles. All 250 tiny covering comparisons passed. `compact.json` contains the exact residue lists. `proof.py` independently confirmed the proof by following each card through the swaps.

### Literal and shared decisions

The eight keywords were NOITA, SAMPO, LUMIKKI, SALAKIELI, KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA and EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE. All 192 literal settings are distinct by cell, letter order and full pair function. Among 1,728 panel prefixes the counts at lengths 0,1,2,3,4,5,6,7,11 were 1,152 / 381 / 132 / 45 / 8 / 5 / 1 / 3 / 1 respectively. I read all distinct prefixes of length two or more. The ones of at least five letters were `YRFCT`, `VBM AD`, `VBMPV`, `VBKBXCN` and `VBKBXCNBPJC`. The last came from E3, ID 47, SALAKIELI, plus. All stopped at an illegal next glyph. None was sustained language.

Paired numbers below give c1 then c3. A singleton stop spends one extra R(1) after draw 82. First failure means the earliest raw column where a pair intersection becomes empty. All 720 sign and constant choices, all reset choices, and the twelve independent-table decisions fail directly.

| IDs | Deck, stop, orientation, columns | Allowed resets | Distinct pairs | Empty pairs | First failure |
|---|---|---|---|---|---|
| 6,7 | D9, 9, direct, spread | 13,2 | 836,834 | 2,2 | 83,91 |
| 12,13 | D9, 9, inverse, consecutive | 12,2 | 836,834 | 1,2 | 91,83 |
| 20,21 | D, 82, direct, consecutive | 11,8 | 835,834 | 4,1 | 69,69 |
| 22,23 | D, 82, direct, spread | 8,2 | 835,834 | 1,1 | 84,83 |
| 38,39 | D, singleton, direct, spread | 15,7 | 835,834 | 2,2 | 69,69 |
| 46,47 | D, singleton, inverse, spread | 6,3 | 835,834 | 2,1 | 69,104 |

No forbidden first reads occurred in the main menu. The 16 comparisons gave no complete panel across 3,072 literal settings. Of the 192 independent cases, 179 failed locally by pair, two at reset and eleven by exhaustive proof. The latter eleven also failed under every shared sign and constant. The short local proof from c4 covered the twelve in ten comparison packets. The remaining six required more than that local test. The comparisons show that these contradictions also occur on unrelated data. I make no statistical claim about the Eyes.

### Practice and comparisons

The tiny shared and independent checks matched exhaustive assignments in 145,948 decisions, with 22,103 impossibilities despite nonempty edges. This includes all edge subsets for a loop, triangle, loop with both directions and independent square mod 4, every assignment of singleton sets on those cycles mod 6, all mod-6 loop subsets and randomized triangles up to mod 30. A further mod-30 example requires x+y=0, y+z=0, z+x=1. It would require twice x to be odd. The minus version would require the sum of three differences around the triangle to be 1. Both fail. The four-vertex colouring contradiction needed five nodes. Zero search and checking allowances both correctly returned UNKNOWN.

All 48 Finnish controls had repeated table entries, with 5–30 distinct values and 28–55 same-clock meetings with unequal earlier cards per packet. All 24 literal plants read completely. All 48 generating paths passed both row constructions and both unrestricted searches found physically checked witnesses. Here the shared search was supplied the generating sign and constant, with the table itself unknown. The independent search had neither table. These were solver checks only.

In the 16,000 paired practice edits of Follow-up 1, two matches ending at or after the last edit always forced agreement thereafter. Even for a single edit, a match followed by disagreement occurred in 1,123 English and 1,067 Finnish pairs. The delay prediction held descriptively. Each cell below uses 2,000 pairs and gives median X₄, percent at most four, then count censored at 40.

| Letters changed | English | Finnish |
|---|---|---|
| 1 | 30 / 15.80% / 814 | 28 / 16.00% / 773 |
| 2 | 36 / 6.60% / 925 | 35 / 5.75% / 904 |
| 3 | 34 / 4.45% / 904 | 34 / 4.35% / 890 |
| 4 | 37 / 2.35% / 949 | 37 / 1.70% / 1,169 |

### Follow-up 3 — checking cycles away from the conflicting examples

Even after removing all transitions involving the troublesome positions, the shared search and checker closed all 720 sign and constant cases in 1,185 nodes. The independent search and checker needed 28 nodes across all twelve. The cases without any initial empty pair in the comparisons are especially useful for checking the branching step. All 192 reduced comparison cases failed for independent tables. Of 11,520 individual shared comparison searches, 22 timed out. The stronger independent proof covers those settings as well.

For the substitution bound, each impossible subset of visits to a pair requires a change at some position in one of its triples. Find the fewest such positions by branching on an uncovered subset, and independently by dynamic programming over the subsets hit. One change can affect at most three overlapping triples. The untouched proof forces one further position outside their entire union. These are lower bounds on fixed-position glyph changes with the original frames intact.

| IDs | Events retained | Local lower bound | With untouched proof |
|---|---|---|---|
| 6,7 | 988 / 975 | 2,2 | 3,3 |
| 12,13 | 1,003 / 975 | 1,2 | 2,3 |
| 20,21 | 944 / 965 | 4,1 | 5,2 |
| 22,23 | 1,008 / 985 | 1,1 | 2,2 |
| 38,39 | 968 / 955 | 2,2 | 3,3 |
| 46,47 | 973 / 985 | 2,1 | 3,2 |

All 400 small covering tests and 120 practice perturbations passed. A separate panel bound follows below.

### Wider menus

Each line changes only the indicated part of the rule. All use two independent tables. Pair failures count cases after reset checks. Proofs count the remaining cases closed by full branch replay. No row in this table had a forbidden start, compatibility or unresolved decision on the Eyes.

| Follow-up | Settings | Reset failures | Pair failures | Proofs | Checked nodes |
|---|---:|---:|---:|---:|---:|
| 4. Column multiplier and origin | 88,560 | 1,024 | 85,285 | 2,251 | 35,600 |
| 5. Digit multiplier and linear drift | 10,800 | 0 | 9,467 | 1,333 | 31,838 |
| 6. Any two distances | 110,166 | 0 | 110,134 | 32 | 773 |
| 9. Two panel constants | 336,648 | 6,631 | 329,404 | 613 | 6,642 |

Follow-up 4 checked both alphabets. Per alphabet the two rules give 13,448 nominal maps. After removing collisions, English had 13,120 maps and 3,280 distinct sets. Finnish had 9,840 and 4,100. There are twelve choices of deck stop, orientation and frame per set. Every letter naming within a set is covered. Follow-up 5 found 900 distinct normalized tapes in each of the twelve settings. Forty-eight column plants and twelve clock plants passed. Of 1,416,960 column and 172,800 clock comparisons, 35,013 and 8,197 needed full proofs. The rest failed at reset or by pair. Four incomplete comparison batches finished on a second pass.

Follow-up 6 counts 9,316 distance pairs for each of the six c1 settings and 9,045 for each of the six c3 settings. Of the 1,762,656 comparison choices, 18,090 failed at reset, 1,744,322 by pair and 244 with checked proofs. The shortcuts agreed with 120 tiny complete menus, and the true distances worked on twelve new plants. This test assumes the same missing-history convention for each distance.

### Follow-ups 7 and 8 — damaged panels and clocks

Among 432 seven-panel decisions, 287 had an empty pair and 145 required a branch proof. Thus even allowing **any two whole panels** to be wrong cannot save the original twelve settings. The 6,912 comparison decisions gave 72 reset failures, 5,284 empty pairs and 1,556 proofs, including seven completed on retry. The true assignments on 24 new seven-panel cases all passed. Unrestricted basic search found 18 and weighted search 23 within half a CPU second. The last weighted case replayed after 83,112 nodes on a longer allowance.

The three-clock test covers 4,705,806 choices across the twelve cells, by 1,310 grouped proofs with 485,949 verified nodes. The clock cover uses a separate minimum per setting, measured on time indices rather than glyphs. If a repair changes at most three digits, at least q changes must be on the union of locally failing clocks. Every other change then fits into at most 3−q groups. Removing the entire union and those groups only weakens the test. The complete grouped rejections require at least **four wrong clock readings**, even allowing the panels to disagree at every damaged clock. This does not cover a change that shifts the clock thereafter. All 250 tiny comparisons and the twelve three-error practice controls passed, the last unrestricted practice decision on retry. The comparison budget checked 5,959 of 28,511 grouped proofs, completely deciding 57 of the 192 comparison settings including the local rejections. The other 135 remain UNKNOWN.

### Follow-ups 9 and 10 — different constants on different panels

After reset there are now three terms besides the clock. In panel p the residue must be U[g]−V[h]+d[p]. Normalize d[E1]=0 by adding its old value to every U and subtracting it from every panel constant. All nine panels participate. This gives 24 × (27⁸+30⁸) = **22,524,708,875,544** normalized choices across the original 48 settings. The two-value subset has 1+255(A−1) choices per setting.

For a fixed ordered pair, first intersect the observations within each panel. Its unknown base residue must lie in the intersection of those nine sets shifted back by their respective constants. At a partial assignment, every pair of assigned panels must still admit a common base residue. For three or more panels check the full intersection as well. If it empties, later panels cannot help. This tests each ordered pair independently. A passing assignment still needs the two tables to agree across different pairs.

The two enumerations fixed opposite end panels to zero, used different panel orders and computed support by rotations or direct forward pairs. Subtract the E1 constant to compare the results. The three-or-more-bias searches sorted and checked the complete lists before testing them. The 613 earlier survivors with two biases had already received checked proofs. The other 1,133,702 cases required 1,750,821 checked nodes, including 40,209 cases with at least one split. No assignment survived. Most of the work came from ID 13 (403,416 local choices) and ID 23 (511,084). The different panel offsets genuinely weaken the split test, but do not repair all the interior transitions.

The comparison packets gave 6,883 local survivors with at most two values and 215,993 with exactly three. All failed the full decision, including the retries. With four or more distinct biases, 1,093,145 additional assignments failed with proof. The first count pass left 47 comparison cells with only the smaller menu counted completely. The retry completed another 45 local counts. At least 10,573,360 locally permitted assignments at larger widths remain untested or unresolved, with two local counts still incomplete. No pass-frequency comparison is supported.

The two-value menu matched direct normalization for 12 tiny choices of alphabet and panel count. All 48 two-value plants passed. The unrestricted local enumerator matched 600 tiny complete counts (174 positive and 426 negative). All 48 new local controls retained their planted three-value class. The graph solver agreed with 1,200 tiny exhaustive tests and an additional four-vertex colouring contradiction requiring a split. A fresh set of 48 three-bias practice paths all passed and were physically replayed. These controls check feasibility. They give no uniqueness guarantee.

### Follow-up 12 — discard the first two outputs as row tests

Keep the printed history and start checking only at t=2. This removes even the common reset and any assumptions about the initial row or the missing earlier card. It leaves 9,181,456 possible choices of panel constants by pair alone. **All 9,181,456 fail** when each card must keep a consistent table entry. The full replay checked 23,315,228 nodes. Of the choices, 1,019,453 needed a split. The following counts are before imposing the two-table condition.

| Distinct constants | With original reset | First two outputs free |
|---|---:|---:|
| 1 | 0 | 0 |
| 2 | 613 | 714 |
| 3 | 19,390 | 36,287 |
| 4 | 168,957 | 498,356 |
| 5 | 496,352 | 2,509,902 |
| 6 | 385,333 | 4,337,229 |
| 7 | 63,670 | 1,798,968 |
| 8 or 9 | 0 | 0 |

IDs 13 and 23 account for 81.1% of the latter column. The faster interpreter matched both earlier counts through three values. It retains the full domain array but gives priority to the shortest lists and reuses explicit relations when the same residue set recurs. The 48 positive checks include a first card barred by the old deletion rule, and they all passed. In the 16 comparison packets, 387,005 local assignments with up to three distinct constants failed, as did another 304,531 with four or more. At least 1,157,385 more decisions at larger widths are UNKNOWN. The local count itself is incomplete above three values in 123 comparison cells.

### Follow-up 13 — cost of printing the opening

The 47,347,392 settings include a first used draw index of 0,1,2 at c1 or 0,1,2,3,4 at c3, counted separately per panel. Every phase within each panel was distinct on its full tape. One direction intersected the available residues as panels were added. The other recomputed each intersection from forward emissions in reverse panel order. They agreed on the complete sorted lists. A common reset failed for 1,953,125 settings. Only 2,984 passed both the reset and pair checks, and 7,515 checked nodes rejected all of them. The 757,558,272 comparison choices gave 25,244 local survivors, also all rejected after four partial batches were completed. The two directions matched 480 exhaustive small systems and all 48 fresh positive packets. This test permits a different draw count at the start of each panel, with no later skips.

### Follow-ups 14 and 15 — cycle checks

The larger arithmetic control compared 23,068,672 six-residue decisions against complete enumeration. On the triangle, 59,070 impossible cases had no empty edge and 8,016 needed a split. With the loop and both directions, 1,222,788 impossible cases had no empty edge. The independent square gave 102,314 such cases among all 16,777,216 tuples. Translating the four vertex values reduced the nonempty-edge square menu to 80,965 representatives. Every translated tuple agreed with its own truth-table entry. These totals overlap the earlier tiny cases.

The extra 48 Finnish pairs all worked within 13 construction attempts each. At most 65 original letter positions changed in making each positive control. All positives replayed. A single substitution of the final W2 card made every negative impossible without emptying **any** pair set. For example, on literal ID 6 with plus, the first three pairs (g,h) = (54,14), (54,17), (62,14) force 8,6,6. The fourth, (62,17), must have value 6+6−8 = 4 mod 30. Its damaged set is {0,7,9,10,15,17,18,19,20,23,24,28}. The independent searches rejected all 48 in 48 checked nodes and the shared searches in 390. This isolates the consistency check requested in W816 even though the original Eyes already fail the simpler pair test.

### Cost and reproducibility

| Work | Elapsed seconds |
|---|---:|
| Original tiny tests / Finnish practice / main run | 4.37 / 2.79 / 7.60 |
| Return lengths | 2.26 |
| Column / digit menus, first passes | 109.55 / 24.09 |
| Arbitrary panel constants, Eye decision above two values | 188.37 |
| First two outputs free, smaller jobs / ID 13 / ID 23 | 303.62 / 180.51 / 691.55 |
| Terminal-card practice / final rebuild checks | 9.41 / 27.87 |

The search and verification routes consumed 770.07 and 700.61 metered CPU seconds on Eyes and 521.24 and 485.60 on comparison packets. Common preparation in a timed batch is charged to both. This includes retries and the conservative 35-second debit on both comparison routes for the interrupted covering attempt. Compilation, practice-only tests and ordinary script startup and file handling outside the timed regions are separate. See `totals.py` and `manifest.json` for the breakdown. Counts from a successful retry replace that case's earlier incomplete count only. All earlier receipts remain available.

The final build was checked in a separate directory under `generated/work_W816/` using the same build commands, followed by `buildcheck.py --rebuild`. Temporary programs and input copies were recorded by size and SHA-256 before cleanup. There are 33 compact result files including the manifest, 2,282,495 bytes total. The largest is 316,872 bytes. The staged-file budget checker found zero staged files. The W816 audit checked the actual result files.

## Limits

All Eye decisions above finished. The reported incomplete cases are comparisons or diagnostics. They earn no exclusion credit. None of the observed failures establishes a probability, a conclusion about Finnish versus English, or that a clock or two-card memory never played a role. Each extension varies the stated choices only. In particular, the unrestricted opening test with panel constants does not also vary the letter spacing, clock alignment or distances. Arbitrary new shuffles, scattered columns and a new digit chosen freely at every clock are outside the result.

I stopped after the opening, timing, full-size cycle and replay checks because all W816 Eye settings had independent contradictions. More searches of those settings would repeat known rejections. Completing the capped comparisons cannot alter them, and a free clock would require a different test.

## Next

A separate Tier 1 study could allow one arbitrary shared digit at each clock. First test the necessary differences between clocks that share a printed pair on practice cases and the twelve original cells. Estimate 60–90 minutes for a controlled screen. A complete decision of the joint tables and free digits could take longer.

WORK_SUMMARY id=W816 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
