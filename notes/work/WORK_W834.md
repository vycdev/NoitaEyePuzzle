# W834 — Can one repeating word correct the rows chosen by two cards? (Codex worker, GPT-6, 2026-12-15 05:53:22–06:53:05 UTC)

## Result

None of the 768 literal settings finished even one panel. The longest prefix was `MQGJJQH`.
When both cards look up positions in the same repeating word, both signs fail for every length from 2 through 48.
Giving each ordered card pair its own independent value lets 105 of 132 short-word cases work, including two with a period of two.
Each compatible short word leaves more than 2^2637 choices for the table. All twelve surviving settings work if each clock gets its own correction.
The full proposal remains UNCLEAR. The flexible rule gives no reading, and some intermediate rules still have unresolved cases.

## Test as fixed before running

Tier 1. All nine public panels are already known. This is a feasibility question and a fixed literal menu. No fitted plaintext recovery, ranking, blind test or gate. Targeted searches of notes/IDEAS.md and data/research-map.json for W756, W804, W816, two printed cards, ordered pair rows, periodic corrections and shuffled rows found no identical test. IM30-DICE_ECHO used a seeded row for each pair. [W756](WORK_W756.md) split the row banks, [W804](WORK_W804.md) used the last card, and [W816](WORK_W816.md) used the last two with a supplied clock. The latter's empty pair can be repaired in principle if different visits get different word digits.

Use the 48 W756 settings in original order. Check data/derived/messages.json and base-five data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check the W671 deck.json draws and W756 split.json records from results/work/. With seed 234899046, multiply by 16807 mod p=2147483647 before each R(n)=floor(((n−1)s+floor(p/2))/p). Exchange slot i with R(i+1) downwards from 82 on identity, stopping at 9 draws (D9), 82 (D) or 83 (D plus singleton). Match c0 to slots 74..82. Continue at the matched state. Shuffle A+1 fresh identity rows of 82 with 81 descending exchanges each, all direct or all inverse Q. A=27 for A–Z and space, 30 with ÅÄÖ before space. Columns C(j)=j or floor(82j/A). Draw d[t]=R(A) thereafter, discarding d[0]. Restart the same tape per panel. Preserve raw positions before c1 or c3, initializing g to B[0] or retained c2 respectively. Print rank Q[r][C(j)] in B with g removed in order. At t>0 use the last two printed cards g,h, with initial deletion for h at t=1. Use r=(H[g,h]+d[t]+w[t mod L]) mod A. Identical beginnings force a common row, so redo both W756 split checks.

Literal trials cover all 48 × eight W720 keywords × two signs. Reset on row A. Name j by keyword then ordinary alphabet, dropping characters outside the alphabet and keeping first occurrences. Use the original upper-case keyword's cyclic Unicode code points for w. For H use its code point at slot_B(g) modulo word length plus or minus that at slot_B(h) modulo word length. Test each prefix to first illegal letter both by inverse rank and by direct emission, including re-encryption. Read longest prefixes and any complete panels. Only sustained English or Finnish with exact re-encryption of all nine and independent replay is a solution.

Allow any common r0 in 0..A and any H per ordered pair. Test every residue word of lengths 2..12 for existence, plus both longer W720 words with digits fixed, also testing all shorter supplied words as checks. For each observation intersect all possible rows minus d[t] on its pair and phase. Use differences between phases sharing a pair to prune. Require the whole shifted intersection to stay nonempty per pair when assigning digits. Translation fixes one digit to zero per connected component for free words only. Independently build direct physical output lists from jump-ahead draws and alternate between pair and phase vertices, checking full feasibility. Keep feasibility witnesses in memory only, verify by physical row membership without naming text. Separately test a free digit per clock (shared across panels) and report whether it discriminates. Limit each method to two million splits per cell and length. Unchecked or capped decisions are UNKNOWN. NOTHING requires literal misses and checked rejection of all specified word cases. A feasible free table alone is inconclusive about the Eyes. Free-clock caps are separate.

Check both methods against exhaustive assignments on tiny composite alphabets, with disconnected components, repeated phases and impossible cycles with nonempty edges. Make 48 nine-panel practice packets, one per setting, using both public Kalevala reference texts, varied reset, word and table choices. Include shared openings, multi-phase pairs, disconnected subgraphs and constructed inconsistent cycles. Verify positives from the generating rule and independently retest feasibility. Compare eight common permutations of body labels keeping c0 and eight of slots 0..73 keeping the tail, using the same settings, checking splits anew. Use Python Random streams labelled from 834. Report counts descriptively, no significance test. These are controls on the exclusion method, not gate trials.

### Follow-up 1 — how many different corrections?

The main screen has many compatible cases. Count **word vectors**, once each regardless of how many tables or starts work, for lengths 1..12 and the shared free clock on the twelve surviving settings. Count all A^L possibilities before translation, using only t>0 for the free clock. Report how many have least period L by subtracting proper divisors (finite words extended periodically). For each pair form the exact Boolean relation between its phases by testing all digit differences against the common intersection. Drop universal factors. Use exact summation over local variables if tractable. Check another way using the direct sets or a different elimination order and complete toy counts. Limit to two million explicit search splits per cell and length, counting tabulated finite sums separately. If a count is too costly, retain feasibility and give a checked lower bound or UNKNOWN. Separately count single-phase pairs and bound the number of different H choices on observed pairs for **every** viable word from just those independent factors. No text. For comparison, count length two exactly on every split survivor of the 16 rearrangements and compare free-clock empty edges with their final results. No probability claim.

### Follow-up 2 — keep the two slot lookups

A different H for every pair discards the keyword's two slot lookups. Keep the 12 original split survivors. For each of L=2..13 and 27, first allow arbitrary H indexed by the two **slot residues** modulo L, and arbitrary clock word of the same length. Then require H=U[slot(g) mod L]−V[slot(h) mod L], where U,V and the clock word may all differ. This contains the actual one-word rule with either sign, any naming of the letters, modular shifts and any common reset. Use arbitrary residues for 13 and 27 here too. A single empty edge or a checked proof in a larger family covers its subsets. As a separate bridge back to W816, keep the eight supplied clock words fixed and test unrelated U[g],V[h] on whole card names, with no slot restriction.

Check the three-table condition as modular sums of three residues. Anchor two translations, propagate support in every direction and split on any remaining choices. Replay rejections independently from direct emission lists by testing explicit supported values and covering all children of each split. Use W816's proof interpreters for the two-table bridge. Require direct re-emission for any compatibility. No letter selection. Before Eyes use small complete truth tables and fresh bilingual plants with independent tables plus single-word controls. Compare all 16 earlier rearrangements with their own split survivors. Limit each method to two million splits per cell and length, 240 CPU seconds for Eye decisions and 180 for comparisons for this follow-up. Checked exclusions only, caps UNKNOWN. The primary decision stays unchanged.

### Follow-up 2a — bound the preliminary check

In the controls before Eye testing, W804's binary search changed the starting domains in place. The second W816 interpreter caught this on a toy system. Restore full domains before pinning the checked roots. The corrected toy tests passed. I stopped the practice batch in the slower arbitrary slot-pair relaxation. A 100-split diagnostic reached both caps at length 27. For this relaxation above length 13 switch to W804's binary difference search with both W816 interpreters, removing singleton pairs that extend automatically and using a larger vertex array. Run the independent three-table decision even if the preliminary search caps. Leave preliminary caps UNKNOWN unless supported by a supplied practice witness. Keep the same overall budgets and primary methods.

### Follow-up 3 — one actual word of unknown digits

Test the literal relationship without assuming any spelling or letter order. The same residue vector supplies **all three** lookups. Cover every length from 2 through 27, including every intervening length missing from the literal list. Continue in order to 83, where no two card slots need share an index. Both signs, all twelve survivors, unrestricted common reset. Use already checked supersets when available. Collapse coincident indices into modular coefficients, never dividing by a nonunit. For each distinct left side intersect the row sets. Propagate possible digits in all directions, then split on individual digit values. A checked contradiction rules out that sign and length. Reconstruct the coefficients from the observed printed history and directly generated row lists, check the branches with independent support tests, and re-emit any compatibility. No plaintext names. Verify with exhaustive small systems, particularly cancellation and doubled or tripled digits, and positive single-word practice across both alphabets. Compare the 16 rearrangements through length 27. Two million splits per cell and length, shared between signs, 480 CPU seconds for Eyes with priority to the first 27 and 120 for comparisons. Report caps and incomplete coverage separately.

### Follow-up 2b — resolve the 27-position caps

Ten Eye cases hit the five-second allowance for three independent words of length 27. In the remaining Follow-up 2 budget retry those only. Add all necessary two-position differences from triples agreeing in the other two arguments. Choose anchors on different sides of a tight relation, use rotations for search and explicit lists for verification. Check the extra differences independently from the direct sets. No changes to the model. Deduct previous split counts even when the previous run expired during verification. Prioritize cases with a completed search tree. Allow 182 further CPU seconds for Eyes, 90 for comparisons on their 77 caps (conservatively debit the full earlier split allowance if the previous count cannot be bounded). Recheck the new route on the toy tests and practice cases first. Keep capped results distinct from every one-word result.

### Follow-up 4 — all periods and the smallest correction

The main free-word failures all have empty edges. For the twelve settings, derive the set of locally forbidden periods from clock differences alone. At a fixed pair combine each distinct clock's observations, enumerate inclusion-minimal empty subsets, and forbid every divisor of the gcd of their clock differences. If even one clock is empty forbid all lengths. Check this by fresh direct physical grouping. For all remaining lengths 1 through the number of used clocks find a feasible word and check it physically, or give a cycle contradiction or UNKNOWN. Longer periods are identical to the free clock on the used positions.

Also ask for the smallest change from the original tape, allowing its global shift to be absorbed into H. For each compatible length, first test one changed phase of arbitrary nonzero size. Then test one or two changed phases of ±1 each. For any still unresolved lengths up to 12 minimize the number of changed phases exactly by subset enumeration with free values. Check lower bounds independently on direct sets, testing constants and all smaller changes. Check whether **one common correction** at each length 2..12 can work across all twelve settings with separate pair tables and starts. This last deliberately strict check only measures how weak the filter is. Test the joined graph just as before, with vertices labelled by setting and pair and a single set of word positions. Keep the two-million split limit per decision and use an additional 180 CPU seconds for this follow-up. Check the divisor and change tests on complete tiny systems, and compare the forbidden-period test to the main decisions on all rearrangements. No fitting of letters or reporting row assignments.

### Follow-up 4a — certify the joined obstruction

The primary joined check needed zero projected splits but the binary checker timed out for 10 and 11. For any length 2..12 without an empty edge, seek two phases whose allowed differences already have empty intersection across the banks. Enumerate all 30 differences independently on direct physical sets. Test for the same obstruction across all settings with one arbitrary digit per clock. If a pair cannot prove rejection, keep the earlier checked decision or UNKNOWN. This checks only what happens if one demands the same correction across different candidate settings.

### Follow-up 3a — complete the shortest unresolved lengths first

The first elapsed limits left caps beginning at length 42. Within the original Follow-up 3 limits spend up to 233 additional CPU seconds. Retry in ascending length, prioritizing those whose proof reached the interpreter within each length. Deduct all earlier splits for both signs from the joint cap. Use up to 8 CPU seconds per case. Recheck the six practice caps with up to 6 seconds each, keeping their earlier counts. Do not retry comparison cases that already have independent proofs.

### Follow-up 5 — two whole card tables and a free word

The two-card version of W816 with supplied words failed, while arbitrary pair tables usually pass. Drop the slot-residue restriction entirely. Require H[g,h]=U[g]−V[h] for unrestricted tables on the 83 cards, with a free correction of each length 2..12. This covers either signed sum on one card table. Normalize one word digit to zero. First do lengths 2..5 by direct enumeration of all words passing the unrestricted-pair constraints. Reconcile this enumeration with both exact counts and test each surviving vector using W816's compiled difference search and independent proof interpreter. Intersect rows independently again for each vector. Check positive decisions on forward lists. Next test 6..12 by direct simultaneous constraints on two card tables and one clock word, using pair differences where available. Prioritize smaller lengths. Reuse an empty pair-phase proof immediately. Count a branching node once, sharing the two-million split limit across word and card choices within each length and setting. Cap this extension at 1,000 CPU seconds for Eyes, up to 440 of them for 2..5. Keep partial decisions UNKNOWN. Check tiny full enumerations and fresh full-size bilingual practice with the whole tables. On the 16 earlier comparisons test the length-two and length-three decisions and a deterministic sample of the other lengths (first surviving setting of each packet), up to 140 CPU seconds. No interpretation as a reading or significance test.

### Follow-up 6 — separate the slot period from the clock period

Which part of using one keyword causes the short-period exclusion? Give the two card slots their own common period K, independent of the correction period L. Test arbitrary H on ordered pairs of slot residues, with an arbitrary shared digit at every clock, then L=2..12. For each of the twelve settings and each L, seek the **least K** in 1..83 with a witness, checking all smaller K. A multiple of a working K also works. K≥83 is the unrestricted pair table. Likewise failure with a free clock rejects all shorter periods at that K. Use those implications and existing subset proofs where possible. Record lower and upper bounds if any gap remains, leaving all caps UNKNOWN. A short equal-slot collision can reject a whole setting before a word search. Require both row constructions and either a complete branch proof with independent replay or a physically checked witness. Check each positive K independently of the search by rebuilding its rows. Compare on tiny systems and fresh bilingual practice with different slot and clock periods. Repeat the small K≤12, L=2..12 part on the first split survivor of each comparison packet. Allow 450 CPU seconds on Eyes and 80 on comparisons, two million splits per cell, K and L. Report the degree of freedom in the slot lookup explicitly. A feasible slot table still gives no reading.

### Follow-up 6a — equal periods and free-clock gaps

Fill in the equal slot and correction periods 14..26, since 13 fails in every setting and 27 already works with an unrestricted table of slot pairs in eleven. Check all twelve including the 27th period by reusing the old 27 decisions (ID 7 failed locally). Use the same binary method on 14..26. For any gap or earlier free-clock cap try W804's weighted ordering and anchor sampling. Debit earlier and sampling splits from two million, keep direct physical replay. First check a reduction on both frames. With a free clock, the c1 start adds only c2 and c3 before the common raw c4..end observations. At each of these two additional clocks there is just one ordered pair and at least one common row. Whatever its table value, a free digit can choose this row. The differing tape origins at c4..end can also be absorbed. Confirm this from direct lists for every K, check both resets and the paired suffix observations, then share these free-clock decisions across frames. No such reduction is assumed for periodic words. Use the same practice input family and toy tests to check the weighted route. Allow up to 395 additional CPU seconds on Eyes within Follow-up 6, including the frame audit. Comparison and practice caps stay separate.

### Follow-up 7 — longer words that occur in the two books

The full two-card-table search is already capping at length six. Keep U[g]−V[h] and arbitrary start. For L=6..27 take every distinct length-L token of either public Kalevala text using W720's NFC uppercase A–Z with ÅÄÖ and nonletters replaced by separators. Include the Gutenberg material. Each token gives a **supplied** correction word of cyclic code points mod A. Test the original, every rotation and both directions, identifying vectors after subtracting their first entry. This covers both clock origins without using any plaintext score. Also record how many pass the unrestricted-pair test. The literal same-word law at these lengths has its own stronger result in Follow-up 3. This menu is for the independent card tables. Check vocabulary assembly separately, compare normal forms and counts with a direct route, and use W816's proof and forward checks as for lengths 2..5. Check on complete tiny menus and fresh bilingual practice with supplied book words. Compare the unrotated original words on the first split survivor of each comparison packet. Allow 600 CPU seconds on Eyes and 140 on comparisons. Keep a two-million split limit per length and setting for this finite menu. Compatibility alone gives no reading. No general exclusion from a capped menu.

### Follow-up 8 — how many of the nine panels are needed?

An arbitrary table on pairs of word positions, with K=L from 2 through 12, already fails on a single edge in each of the twelve surviving settings. If a panel is omitted, an earlier split can disappear, so reopen **all 48**. For each of 528 settings and lengths find the maximum number of panels that can be kept simultaneously with one common reset, arbitrary table on slot residues and an arbitrary word. Test subsets in descending size. First find the maximum that avoids empty row sets alone. Then require full graph consistency on candidate subsets until one passes, checking every larger size. Include individual panels if necessary. A compatible subset yields a lower bound. Checked failures give an upper bound. Leave gaps on caps. Rebuild direct lists and check every empty witness, branch proof or positive decision. Check support on fresh bilingual supplied controls, exact small subset enumerations and, as a second comparison, measure the local upper bound at L=12 on the same 16 rearrangements. Limit the graph searches to a cumulative two million splits per setting and length. Allow 450 CPU seconds on Eyes and 80 on comparisons. Interpret any bound only as a statement about retaining entire panels. It does not say that a panel is corrupt.

### Follow-up 9 — are the small corrections enough for card tables?

The unrestricted table never needed more than two changed phases at lengths 2..12. Test every such correction on the two **whole-card** tables, with either changed digit free. Also allow every binary schedule of those lengths, with any two residues and any pattern. A global shift can fix the first digit to zero. Reuse Follow-up 5 through length five, and at a longer length skip a shorter period only when a checked prior rejection covers it. Enumerate the union independently by deviations and by considering each possible dominant residue. Check the binary counts analytically and by exhaustive toy alphabets. Demand the same two independent mask constructions and full proof checks as in the book test. Include fresh bilingual plants with two changed digits or binary clocks. On the first split survivor of each comparison packet use the unit-step binary schedule (digits 0 and 1 before normalization). Keep two million splits per cell and length. Use up to 480 CPU seconds for Eyes and 80 for comparisons. No conclusion for a general longer correction from this test.

### Follow-up 4b — shortest corrections beyond length 12

The two-change result ends at length 12. For every other viable period through the free clock, minimize the number of departures from a constant word. Test costs 1 through 4 in order. A candidate must hit every failed clock subset from Follow-up 4. Search by choosing an unchanged position from a currently failed pair to change, then its nonzero value. Independently enumerate position sets hitting the failed subsets, check remaining possible sums against the direct row lists, and check every reported bound, including the failures at lower costs. If more than four changes are needed give a lower bound. Stop at two million splits per method and case including earlier work, and use at most another 130 CPU seconds within Follow-up 4's original budget. Validate both routes against tiny exhaustive minima. No stored assignments.

### Follow-up 8a — replay all four-panel choices

The first pass gave an upper bound of three in all 528 cases. Revisit the capped subsets, charging their previous splits and trying W804's weighted order. Check the four-panel statement independently on all 126 subsets by direct intersection on each subset, with no reset test and no split shortcuts. Keep the two previous cards from the observed panel when needed and test t>0 only. This discards the entire reset condition. For each locally legal four-panel subset ask for a decision from the projected search and the separate alternating solver, with proof replay where needed. For any unresolved case retain the existing common-reset result separately. Use the same relaxation on the first originally surviving setting per rearrangement and all 126 four-panel subsets at L=12. Keep at least 20 CPU seconds in reserve within the original Follow-up 8 budgets and charge split work cumulatively.

### Follow-up 10 — independent word origins on the panels

The four-panel result assumes that every panel starts the correction at the same place. Keep d[t] fixed but allow w[(t+s_p) mod L] on each panel, with any independent phase s_p. Keep arbitrary H indexed by both slot residues mod L and all 48 banks, dropping the reset test entirely. Use E3,W3,W4,E2 in that order. They are long and include both sides without picking two of the E4,W4,E5 triple. A rejection on those four covers all nine. Normalize the first offset to zero by rotating w. Test all L³ offset choices for L=2..12. If a choice passes, try extending by each other panel, testing all offsets until a checked contradiction or full support. Cap the added work separately. Intersect within each panel, then between panels, independently using forward lists. Charge all choices and graph splits against two million per setting and length. Require verified complete branch coverage for every negative, physical membership for positives. Check the offset normalization exhaustively on small systems and make 48 full-size controls with nonconstant phases and an arbitrary slot-pair table. Compare the same four-panel check on the first originally surviving setting per rearrangement at L=12. Allow 380 CPU seconds on Eyes and 80 on comparisons. The earlier common-origin result stands regardless. A separate generator tape shift, arbitrary phase permutation or different per-panel words are outside this test.

### Follow-up 10a — complete the origins check

The first pair-of-panels check stopped at an assertion before recording any decision. An empty set on one of the five additional panels was visible to only one order of checking when there was no corresponding observation in the other panel. Reject that panel combination first, add this regression to the controls and debit two seconds to the Eye budget. After rerunning the controls and the full test, only ID 23, L=12 timed out. Repeat it with 60 CPU seconds deducting the earlier splits. Request the same positive and negative checks.

### Follow-up 11 — which shared choices matter?

Return to a synchronized correction word and identical slot period L=2..12. The previous all-panel rule required both a common table and a common correction word. With no reset requirement, test (a) a separate arbitrary slot-pair table for each panel with a single word, (b) a single arbitrary slot-pair table with a separate word per panel, and (c) separate tables and words. All three are still bipartite sum conditions. Use all 48 banks. An empty within-panel intersection or one independently impossible panel suffices for all three rejections. Otherwise check the two larger graphs directly. Require independent proof replay on every rejection and physical replay on every positive. Use a two-million split limit per setting and length across these checks together, and up to 440 CPU seconds for Eyes. Validate against complete small tests and new bilingual practice with the indicated sharing choices. Check the first split survivor of each comparison packet at L=12, up to 80 CPU seconds. If even one panel fails by itself, the rejection also covers any cyclic shifts of its correction. No inference about more general changes to the rows.

### Follow-ups 9a and 11a — finish capped checks with remaining budgets

Recheck the two R7 comparison menus with up to 25 CPU seconds each. In the sharing tests try W804's weighted order on the incomplete graphs. Prioritize the shared-word cases, then the shared-table cases. Deduct all earlier splits per setting and length. Keep the original overall budgets, using at most 40 additional seconds on sharing comparisons and stopping at least 3 seconds before the Eye budget. Keep the unweighted results for any completed decisions.

## What was run

**Quick independent check.** Run `python3 -B scripts/work/W834/replay.py` from the repository root. This standalone script needs only Python's standard library, the public trigrams.csv and four W834 JSON receipts. It checked the 36 split exclusions, every literal prefix, the fixed-word outcomes, 144 equal-period slot exclusions and all 1,608 period decisions, including minimum changes, in 1.44 seconds. It constructs the rows by removing chosen cards and assembling the tail backwards. For each period it intersects the possible nonzero digits at positions that hit every initial failure. It does not need the longer extension searches.

**Full regeneration.** All code is in [scripts/work/W834](../../scripts/work/W834/) and compact receipts are in [results/work/W834](../../results/work/W834/). Run from the repository root with the system Python 3.9.6, standard library and clang++ in C++17 mode. No installs. The temporary input copies, compiler files and executables belong under generated/work_W834/. The input adapter redirects W816's copies of the W804/W790/W756 routines to this directory. It uses W816 pairs.py for the rank route and proof.py for positions, jumps and the independent base-five reading.

```sh
w=scripts/work/W834
sh "$w/build.sh"
for arm in tiny practice corners
do
  python3 -B "$w/controls.py" "$arm" || exit 1
done
for job in main widths counts
do
  python3 -B "$w/$job.py" || exit 1
done
for job in slots retry same
do
  for arm in controls eyes compare
  do
    python3 -B "$w/$job.py" "$arm" || exit 1
  done
done
for job in periods joined
do
  python3 -B "$w/$job.py" || exit 1
done
for arm in controls eyes
do
  python3 -B "$w/lengths.py" "$arm" || exit 1
done
for arm in controls eyes eyeslong compare comparelong
do
  python3 -B "$w/cards.py" "$arm" || exit 1
done
for arm in controls eyes compare
do
  python3 -B "$w/classes.py" "$arm" || exit 1
done
for arm in controls eyes
do
  python3 -B "$w/border.py" "$arm" || exit 1
done
for job in books panels sparse origins sharing
do
  for arm in controls eyes compare
  do
    python3 -B "$w/$job.py" "$arm" || exit 1
  done
done
python3 -B "$w/origins.py" retry
python3 -B "$w/departures.py"
python3 -B "$w/four.py" eyes
python3 -B "$w/four.py" compare
for arm in sparse compare eyes
do
  python3 -B "$w/finish.py" "$arm" || exit 1
done
python3 -B "$w/audit.py"
```

The commands give a regeneration order. Independent batches overlapped, with at most two heavy processes. Timed caps may vary between runs. Seeds use Python Random with slash-separated labels beginning with 834. Comparison labels R0..R7 use body/0..7, and B0..B7 use head/0..7. The actual c2 in a relabelled panel remains the starting deletion at c3. No transition crosses panels. No fitted reading of the Eyes was attempted.

## Results

### Splits and literal trials

All 48 W756 records matched, including the first failing split. Thirty-six settings have no usable common row at a shared opening. The remaining twelve all use FI30 and have 1,018 nonreset observations for c1 and 1,000 for c3. They involve 834–836 different ordered pairs. There are 2–15 choices of initial row per setting.

| IDs, c1 then c3 | Deck and draw count | Rows | Columns |
|---|---|---|---|
| 6, 7 | D9, 9 | direct | spread |
| 12, 13 | D9, 9 | inverse | consecutive |
| 20, 21 | D, 82 | direct | consecutive |
| 22, 23 | D, 82 | direct | spread |
| 38, 39 | D, 83 | direct | spread |
| 46, 47 | D, 83 | inverse | spread |

I checked all 768 literal settings, even the ones already excluded by the splits. **0 of 6,912 panels finished.** Counts at lengths 0 through 7 were 5,136 / 1,122 / 420 / 157 / 56 / 13 / 7 / 1. I read all distinct prefixes of length two or more. At five or more they were `Z XIR`, `UGCGD ` (trailing space), `PJMÖYK`, `CRYDÖ`, `XJGYX` and `MQGJJQH`. The last was W2 with ID 11, SALAKIELI and plus. Every prefix re-encrypted and every next glyph was illegal. [literal.json](../../results/work/W834/literal.json) gives the full list.

### Arbitrary ordered pairs

For each pair p and word position i let S(p,i) be the intersection of legal rows minus the clock digit, all modulo A. A word works exactly when for each p, the sets S(p,i)−w[i] have a common member across **all** its positions. Thus w[j]−w[i] must lie in S(p,j)−S(p,i). These differences must sum to zero around a cycle. Differences alone can be insufficient. For instance, {0,1}, {1,2}, {0,2} intersect pairwise but have no common value. The search in graph.py keeps the entire intersection. The second method enumerates supported sums on the bipartite graph, strips leaves that can always be restored, and alternates assignments on pair and phase vertices. Adding a constant to all digits in one component and subtracting it from its pair entries does not affect a row. Both free searches fix one digit per component. Neither normalizes supplied digits.

After the split check, **105 of 132** free lengths 2..12 worked. The other 27 had empty edges. The two routes needed at most 55 splits on any original Eye decision and neither capped. The exact counts below are digit vectors, including shifts, out of 900, 27,000 and 810,000 respectively. The percentages count all possible free-clock vectors on t>0. For a setting, every positive period absent from the failure column works.

| ID | Failing periods, including 1 | L=2 | L=3 | L=4 | Free clock |
|---|---|---:|---:|---:|---:|
| 6 | 1,2 | 0 | 3,990 | 51,090 | 12.360% |
| 7 | 1,2,3,9,27 | 0 | 0 | 144,300 | 12.360% |
| 12 | 1,2 | 0 | 15,000 | 243,450 | 35.147% |
| 13 | 1,2,17,34 | 0 | 6,450 | 229,950 | 35.147% |
| 20 | 1,2,3,7,9,21,63,67 | 0 | 0 | 48,300 | 7.433% |
| 21 | 1,3,7,9,21,63 | 60 | 0 | 60,540 | 7.433% |
| 22 | 1,2,13,26 | 0 | 5,610 | 71,070 | 11.285% |
| 23 | 1,2 | 0 | 4,920 | 125,880 | 11.285% |
| 38 | 1,2,3,7,9,21,63 | 0 | 0 | 68,310 | 7.884% |
| 39 | 1,3,7,9,21,59,63 | 240 | 0 | 93,750 | 7.884% |
| 46 | 1,2,3,7,9,13,21,26,63 | 0 | 0 | 53,520 | 6.411% |
| 47 | 1,2 | 0 | 6,600 | 64,440 | 6.411% |

With the digits fixed to one of the eight words, **13 of 96** worked. Fourteen failed on an empty edge and 69 more failed when the supplied differences were imposed. The longer words are included. KORTITRIIMUJA works only on ID 23 and EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE only on ID 13. The shorter survivors were NOITA on 7,12, SAMPO on 13,20, LUMIKKI on 13,47, SALAKIELI on 6,22, KIRJOKANSI on 13 and TAIVAANNUPPI on 6,13. These survivors permit separate values for every ordered pair.

### Follow-ups 1 and 4 — exact counts and a complete list of periods

To count words once each, replace a pair by an indicator on its positions. Set one local digit to zero when building each table, because only differences matter. Multiply the tables incident on a digit and sum over that digit. Restore the factor A for each remaining free digit. In counts.py the first route builds intersections with rotated masks and eliminates low-degree positions. The second forms possible differences directly from Cartesian products of the forward sets, uses a different reference digit and reverses the tie order. No sum needed more than four free indices. The two routes evaluated 29,870,160 and 29,898,000 local entries respectively across the Eye menus. These are finite table sums, with no search splits. The first comparison check stopped when an early zero count left an incomplete secondary multiplicity product. Computing that product before returning gave agreeing counts and products throughout the rerun.

[Exact counts](../../results/work/W834/counts.json) also give the number of words with least period L by subtracting counts for all proper divisors. Every one of the 105 passing short cases has words with that exact least period. Within those cases the fraction of all words allowed ranges from 3.232% (38, L=6) to 55.556% (12, L=3). At least 786 observed pairs touch just one phase in each case. Each such pair allows as many entries as its intersection has elements, independently of everything else. Even the smallest product over compatible cases exceeds 2^2637, **before** choosing entries for unobserved pairs. Some different row choices could have the same decoded letter. This is a count of table choices, without a claim about distinct plaintexts.

For each pair take a minimal subset of clocks with no common corrected row before adding the word. They collide in a phase exactly when L divides every difference from the first clock. Thus every divisor of the gcd of these differences fails. For ID 21 the only obstruction of this kind comes from (last, earlier) = (54,75) at clocks 3 and 66. The divisors of 63 are 1,3,7,9,21,63. For ID 6 the two triples at clocks 43,69,103 and 56,64,82 each give gcd 2. A period of three is enough to separate the conflicts there.

The converse here is empirical and exact on these panels. Over all 1,608 lengths through the last nonreset clock in each setting, 58 fail locally and all other 1,550 have forward-checked witnesses. Beyond that point no clock repeats a phase. For L=2..12 a single change from a constant word suffices in 73 cases, two changes are necessary and sufficient in the other 32. Restrict changes to ±1 and 49 work with one change, 23 need two, and 33 need more or other digits. [periods.json](../../results/work/W834/periods.json) gives the clock subsets and decisions.

The two independent minimum-change checks in [departures.json](../../results/work/W834/departures.json) finished all 1,445 longer compatible lengths. Across **all 1,550** compatible cases, the minimum number of changed positions is one in 710, two in 732 and three in 108. All 108 three-change cases are on ID 20. The first search branches on an unchanged member of a currently conflicting pair. The second requires a position set hitting every original conflict, then enumerates changes only on that set. Both returned the same costs. No fourth change was needed.

Removing periodicity therefore lets every surviving setting pass. It does not let the settings all share **one** correction. For the pair (54,75) at clocks 5 and 68, IDs 20 and 46 permit only 17 or 21 in common for w[68]−w[5]. ID 38 permits neither. This even applies to a free clock. The direct 30-value check in [joined.json](../../results/work/W834/joined.json) closes the two initial joined interpreter caps at 10 and 11. Only one setting has to be true, so this cross-setting conflict cannot disqualify an individual bank.


### Follow-ups 2 and 3 — requiring the card lookups to agree

The expression U[g]−V[h] allows an independent table on each card. It includes a shared table with either sign by identifying or negating the second one. For each of the 13 compatible supplied words, the two-table check failed. The W816 interpreters in replay.hpp and quick.hpp each checked 200 nodes in total. The remaining 83 were already impossible with separate pair entries. The 116 supplied-word passes among the comparison packets also all failed this test.

If the pair table sees only the **positions in a word** at the two card slots, then for K=L=2..13 a single empty intersection rules out **every** one of the 144 settings and lengths. There is no need to assume how keyword characters map to residues, or that the table uses addition. At K=L=27, ID 7 still fails locally. The other eleven admit arbitrary tables of position pairs. Requiring two independent position tables and a third clock word rules out six more with 470,999 replayed nodes. The first pass had ten caps, and the extra difference checks resolved five. IDs 12,13,20,21,38 remain UNKNOWN for three separate words. On the rearrangements, 49 of 2,847 position-table decisions remain UNKNOWN.

For example, take ID 6 at L=12. W1 c86 has previous cards (82,62), at slots (33,62), and clock 85. W4 c98 has (21,74), at slots (21,50), and clock 97. Both give **(9,2,1)** modulo 12. Subtract the generator digits 28 and 18 from their legal rows. The resulting sets are {8,10,11,13,14,16,27} and {5,6,7,9,18,21,23,25}. They have no common value. Even an arbitrary function of those three positions would fail on this example. Keeping the full card names instead of the two slot residues separates these observations.

The three-table solver stores V with its sign absorbed. One may add a constant to one table and subtract it from a different one. Two such translations set two entries in different tables to zero. The search propagates possible sums and branches on a digit. The checker uses a different queue and tests each remaining digit against the allowed values of the other two. In the retry, two constraints agreeing on two arguments give a necessary difference on the third. The checker constructs this difference by listing pairs of legal sums.

For **one and the same word** there are fewer choices. At a clock, the test adds the digit for g, adds or subtracts the digit for h, and adds the digit for the clock. When two indices coincide, some digits cancel or have a coefficient of 2 or 3. The solver handles each input by its image under multiplication. The checker enumerates supported inputs directly. Neither assumes every coefficient is invertible.

Both signs fail for every length 2..48 inclusive, and minus fails through 59. Among 1,968 decisions through length 83, 292 follow from checked stronger tests, 835 have an empty row intersection on an identical expression and 395 have checked search proofs (1,250,931 nodes). The remaining 446 are UNKNOWN, including all 24 at 83. The first pass left 512 caps. The retries closed 66. The 11,388 comparisons through 27 failed, with 5,540 inherited proofs, 5,842 empty intersections and six further search proofs. This extension allows any residue in every position and a free initial row.

### Follow-up 5 — two independent whole-card tables

For L=2..5 the clock word can be normalized to start with zero by shifting U. The table counts settings admitting a word and the vectors surviving the unrestricted-pair test across those settings. For each such vector, start from full domains and test the differences U[g]−V[h]. W816's compiled difference search supplies a split tree, checked by rebuilding supported pairs from forward row lists. The vector totals equal the exact counts in Follow-up 1 divided by 30.

| L | Settings with at least one word | Normalized words | Proof nodes | Words needing a split |
|---:|---:|---:|---:|---:|
| 2 | 2 | 10 | 65 | 5 |
| 3 | 6 | 1,419 | 3,785 | 333 |
| 4 | 12 | 41,820 | 248,564 | 16,655 |
| 5 | 12 | 1,275,025 | 7,388,765 | 489,073 |

All fail. A two-position correction can repair the pair contradiction in W816. Requiring both cards to keep consistent entries rules it out. At lengths 6..12 an empty intersection for one pair and phase excludes 11 of the 84 cases. There are 61 timeouts at lengths 6..11 and 12 unstarted cases at length 12 after exhausting the 1,000-second budget. These 73 are UNKNOWN. The comparison trial at lengths 2..5 completed 446 of 470 decisions, all rejections. At lengths 6..12 the comparison sample had 43 empty edges and 69 caps.

### Follow-up 6 — separating the two periods

Here H is an arbitrary function on K² ordered pairs of slot residues. Neither card need contribute by addition. A correspondence at small K is more restrictive than one allowing each slot its own name. Compatibility need not be monotone in successive values of K. Refinement is guaranteed at multiples.

For all **105** viable short-word cases the minimum K was found exactly. The other 27 fail even at K=83. A singleton phase at a pair can always be served. Two phases can likewise be discarded if all differences have support. On the rest, the solver uses H and −w as the two sides of the difference graph. Every positive decision restores all discarded constraints and checks the physical outputs. Empty sets and replayed proofs exclude every smaller K, including by inheritance from a free-clock rejection. The table gives the range of minima over compatible settings only.

| L | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Least K | 53 | 53 | 45 | 39 | 37 | 34 | 34 | 33 | 33 | 33 | 30 |
| Largest minimum K | 62 | 63 | 60 | 52 | 46 | 40 | 41 | 36 | 37 | 36 | 35 |

The limiting case K=30, L=12 occurs on ID 12. Thus **even allowing the periods to differ**, every K≤29 fails for every L=2..12. This means literal residues of zero-based slot numbers modulo K. It does not cover arbitrary partitions of the cards. The first-survivor comparison sample gave no pass at K≤12, L=2..12 either. Its separate free-clock test left 17 caps across these K values.

For the free clock, matching c1 and c3 banks have the same K decision. Each has a legal reset. At c2 and c3 the c1 version has one pair each and a common legal row at each clock. Even with H fixed, a new digit can realize that row. From c4 onward both versions have identical printed histories of length two, the same card slots and the same legal rows. Any difference between the two supplied tapes can be absorbed at that clock. The frame audit tested these facts for all six pairs of banks and all 83 K values.

For the free clock the least K lies in 12..15 for IDs 6/7, 10..15 for 12/13, 11..17 for 20/21, 12..17 for 22/23, 12..16 for 38/39, and 11..15 for 46/47. These are bounds, with some smaller K unresolved. The first pass had 37 free-clock caps. The weighted retry on 18 paired cases closed one and left 17 caps. In the equal-period extension K=L=14..26, 109 cases failed locally, 30 needed graph proofs, eight worked and nine remained UNKNOWN. Every K=L through 22 fails. ID 12 at 23 is open. The first verified successes have K=L=25 (IDs 6,7,12,13).

### Follow-ups 7 and 9 — longer supplied corrections

Both of these use independent whole-card tables. The books give 6,137 distinct English-file tokens and 17,779 Finnish-file tokens of lengths 6..27 after normalization, 23,428 in the union. None exceeded 20 among those lengths. I generated the circular vectors once by rotations, and independently from the partial sums of cyclic first differences. [books_eyes.json](../../results/work/W834/books_eyes.json) gives the length-specific counts and hashes. The second finite menu takes the union of all two-residue patterns and all changes to at most two places in a constant word. Separate counts by dominant digit agree. A single word can occur in both menus.

| Menu | Distinct vectors after shifts | Setting and vector choices | Pass arbitrary pairs | Checked proof nodes | Pass two tables |
|---|---:|---:|---:|---:|---:|
| Book words with rotation and reversal | 401,251 | 4,815,012 | 649,772 | 3,881,722 | 0 |
| Binary or at most two changes, 6..12 | 333,652 | 4,003,824 | 395,730 | 1,639,387 | 0 |

All Eye decisions in these finite menus completed. The unrestricted-pair repairs at lengths 2..12 cannot transfer directly to two independent card tables. A surviving correction for that model in the unknown range would need **at least three distinct digits and at least three positions differing from every constant word**. This applies to lengths 6..12 only. For the unrotated comparison words, 17,231 vectors across settings passed arbitrary pairs and all failed the two-table check. The unit-step binary comparisons gave 43 empty edges and 69 further rejections including two retries on R7. All 3,786 vectors passing the pair condition across these comparisons failed the two-table check.

### Follow-ups 8 and 10 — panel subsets and word origins

Reopen all 48 banks. The table now sees only the two slot positions modulo L. Follow-up 8 computed the largest compatible subset of panels by intersecting the possible subsets for each row and checking conflicts independently. The graph search then tested subsets in decreasing size. For the 528 combinations of setting and length, the largest compatible subset has size zero in 239, one in 143, two in 111 and three in 35. This includes ten weighted rechecks, one positive and nine negative, that resolved the eight ambiguous maxima. At L=2..5 even a single whole panel fails. These individual maxima count a panel only if all its clocks work together.

The independent four-panel replay dropped the initial row condition altogether. Among **66,528** choices, 65,491 fail on a single edge and 1,037 by graph consistency. The first pass over the receipts stopped when a missing counter for zero splits was read as required. Reading it as zero allowed the full replay. The 2,016 four-panel comparisons at L=12 gave 1,729 local failures and 287 graph failures. Thus failure also occurs on rearrangements. This is a constraint on the rule, with no inference about the quality of the transcription.

With separate correction starting positions on E3, W3, W4 and E2, there were 291,984 relative phase choices before shortcuts. On the final pass, 161,964 failed inside one panel, 114,130 by a relative offset of two panels, 5,927 by joint intersections and 9,963 by graph checks with 34,000 replayed nodes. The sole timeout on ID 23, L=12 finished on retry. No choice needed the other five panels. This also covers any common rotation of the word. The 16 comparison runs at L=12 all failed on these four panels.

### Follow-up 11 — sharing only one choice across panels

Ignore the initial row and keep the clocks synchronized. Use the same slot and word period L=2..12. Among 528 choices, 460 contain an empty intersection within one panel and one more has an impossible panel despite nonempty intersections. Those 461 fail even if every panel is allowed its own table and word. The table includes these failures and the final weighted rechecks.

| What all nine must share | Compatible | Excluded | UNKNOWN |
|---|---:|---:|---:|
| Correction word only | 22 | 506 | 0 |
| Table of slot pairs only | 0 | 514 | 14 |
| Neither | 67 | 461 | 0 |

With separate tables the same correction works in four settings at length 11 and eighteen at 12. The converse remains open in 14 cases. In the 16 first-survivor comparisons at length 12, seven had empty intersections. Six worked with a common word, nine worked with neither choice shared, and a common table gave eleven exclusions and five UNKNOWN. The freedom to change tables between panels matters even when the word stays fixed.

### Checks on known answers

Both graph methods agreed with exhaustive digit and table assignments on **125,936** small problems. There were 58,448 compatible, 15,069 with an empty edge and 52,419 impossible with every edge nonempty. This included every set of four masks on a square modulo 4, every singleton square modulo 6, all masks on two disconnected edges for both moduli and all singleton 2×3 grids plus 2,000 random grids per modulus. Both methods also caught the three-way intersection failure and returned UNKNOWN at a deliberately zero split limit. The count, period and minimum-change checks added 500, 1,009 and 300 small tests respectively. Of the 1,009 period tests, 589 worked, 392 failed locally and 28 failed on the graph.

[Practice](../../results/work/W834/practice.json) used all nine actual lengths, common openings and 24 packets per language. Half of each language used a literal rule, the rest used arbitrary tables. Each packet had 38–82 ordered pairs seen at multiple phases. Both routes accepted all 48 with supplied digits, unknown digits and free clocks. All 24 literal readings equalled their source strings. Each packet also supplied a disconnected two-component check.

[Cycle checks](../../results/work/W834/corners.json) adapted W816's cycles.py to actual paths through two pairs and two phases of a five-position word. Four visits apiece pinned the first three sums. The last visit was the final glyph of W2. Changing only that glyph produced a contradiction with every edge still nonempty. For instance, in ID 0 use pairs (35,40) and (12,57), phases 2 and 0, modulo 27. The first three sums 12, 4 and 9 force the fourth to be 4+9−12=1. The altered last glyph offered only {8,12,17,18,24}. All 48 originals passed and all 48 alterations failed on the graph. This shows why an empty-edge test alone would be insufficient.

The extensions used their own small truth tables or full menu comparisons and practice packets. The table counts successful feasibility searches after the specified retries. Every other practice search hit a limit. The supplied generating choices were legal.

| Follow-up | Small checks | Practice passes |
|---|---:|---|
| 2, slot tables | 2,000 | 143/144, one length-27 cap |
| 3, identical word | 2,160 | 45/48, three length-83 caps |
| 5, whole cards | 1,000 | 20/20 at 2..5 and 1/28 at 6..12 |
| 6, separate periods | 600 | 48/48 periodic, 30/48 free clock or 32/48 with weighted search |
| 7, book words | 600 | 48/48 |
| 8, panel subsets | 500 | 48/48 |
| 9, small corrections | 8 full menus | 48/48 |
| 10, word origins | 2,781 | 48/48 |
| 11, sharing | 900 | 45/48, three common-table caps |

### Rearrangements

Each denominator after the split column uses only the settings that survived the splits on that packet. The 16 rearrangements gave no complete panel across 12,288 literal settings. All primary comparison decisions completed.

| Input | Pass splits | Free word, 2..12 | Supplied word | Free clock |
|---|---:|---:|---:|---:|
| Eyes | 12/48 | 105/132 | 13/96 | 12/12 |
| Eight body relabellings | 99/384 | 624/1,089 | 52/792 | 81/99 |
| Eight deck rearrangements | 120/384 | 822/1,320 | 64/960 | 110/120 |

All 2,628 free-word and free-clock comparison decisions matched the simple empty-edge check. In particular 191 of 219 free clocks worked and the other 28 had an empty edge. A free clock therefore retains some power on rearranged data, but adds no exclusion on the Eyes after the splits. The supplied words do constrain differences, as the 69 further Eye rejections show. These are descriptive controls. Each packet contributes many related decisions.

### Runtime and audit

The small graph tests took 3.29 seconds, practice 2.64, cycle construction and checks 33.95, and the primary screen including comparisons 29.02. The exact counts took 56.53 seconds. Elapsed seconds for the Eye extensions including their retries were 201.96 for slot tables, 482.29 for the identical word, 105.38 for periods and minimum changes, 1,002.19 for whole cards, 439.37 for separate periods, 135.98 for book words, 35.91 for panel subsets, 54.01 for small corrections, 52.22 for word origins and 436.08 for sharing. Elapsed times include overhead and overlap. CPU limits use the separate CPU counters in [manifest.json](../../results/work/W834/manifest.json).

The final audit checked replay counts, caps, the principal results and file sizes. The 52 compact files including the manifest total 1,541,399 bytes, largest 278,845. On rebuilding, the short-word executable changed after enclosing its main function in a conditional for reuse by the book test. Comparing the preprocessed sources gave identical code after normalizing assertion line numbers. Repeating the 1,000 small checks gave the same 413 passes and 587 exclusions. All 20 short practice results matched apart from timing. The separate timed long-word practice search finished two of 28 on this repeat compared with one originally. The table retains the original run.

## Limits

Only the eight supplied words, the two signs and the specified 48 settings were literal readings. The rest test whether rows are possible. Even an exact count of possible corrections cannot tell us which letters to choose. The rearrangements often work too. There is no readable output, fitted Eye recovery, recovery gate or significance claim.

The short shared-slot exclusions depend on taking the printed cards' zero-based slots modulo the word length. They leave other card groupings open. In particular, 73 whole-card cases at lengths 6..12, 446 longer identical-word decisions and the reported free-clock and sharing gaps remain UNKNOWN. The low completion rate on known long practice words is a direct reason to avoid treating a timeout as a rejection. The main free-pair and free-clock decisions have no caps. Their many solutions make more unrestricted period trials uninformative. All periods are already covered by the clock bound.

## Next

One useful narrower test would keep two whole-card tables and length six only. Assign four correction positions first and use only their observations to seek checked contradictions before adding the last two. Estimate 75–90 minutes including new practice cases and independent replay, with two million splits per setting.

WORK_SUMMARY id=W834 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=60
