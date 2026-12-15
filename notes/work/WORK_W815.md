# W815 — Can one edited passage explain all six panel pairs? (Codex worker, GPT-6, 2026-12-15 03:02:10–03:58:06 UTC)

## Result

**UNCLEAR.** One set of changes works for all six pairs over **39 columns** at the known E3/E4/W4/E5 offsets. The pair tests alone reach 40.
Every anchored 35-column explanation changes at least one of the known 28 positions. Keeping them unchanged rules out even a one-column extension if changes must occur at distinct columns.
After selection, 287 of 1,200 edited 35-letter copies passed, compared with 835 of 1,200 copies of just 28 letters and none of 1,200 without an insert.
The two W799 short examples reached 40 and 41. The four original staggered layouts disagree on the E3 and W4 change positions.
A follow-up found that needing two exchanges to reach 35, as the eyes do, was far more common with the shorter practice copy.
The checks constrain local relabelling. They establish neither a common plaintext of length 35 nor a cipher key.

## Test as fixed before running

W815 only. The nine panels, their openings, the published four-way match and W799's triangles have all been seen. The unmeasured result is the longest extension for one shared set of edits on four panels, including the effect of selection on controls. Targeted searches of notes/IDEAS.md and data/research-map.json for four-panel or four-way copies, the panel names, six pairs, interrupted copies, W491, W780, W799 and W805 gave no equivalent test. W780 combined fixed ties and staggered windows. W805 tested errors from interrupted copies. W799 Follow-ups 8–9 checked three roles at a time and found two 28-only examples. Here all roles cover the same interval. No atlas ties, letter guesses, key fitting or recovery gate.

Use the derived JSON and CSV in natural order, and the precise W780 model inputs including W671 deck and EN/FI Kalevala books, via W799. Verify rows, CSV, deck and shared openings. c0 external, D reset for c1. Raw c indices, intervals half open. Rerun W799 detector on all arms. Across 36 pairs use every nonzero offset from c21, retain maximal bijective runs of length ≥24 with ≥3 repeats and ≤25% literal agreements. Form groups by transitive strict overlap. Among 126 quartets take all six-group combinations with consistent offsets, distinct origins and common span ≥28. Anchor on the **first** 28 of that intersection, even if too early to allow c50. Also check raw E3/E4/W4/E5 at 63/72/75/73 separately. Recreate FI50 agreement indices 0 and 124 from W799 short.py and check examples.py's common spans and the previous face results.

For each anchor, every possible start from c50 on all panels, containing the anchor, is eligible. At a given length, choose no change or one change per panel anywhere, different columns for all actual changes. Join feasible cut pairs before checking four roles. W799 flex.cpp requires bijective unmarked runs, no matching pair repeated from the preceding run at a change, and distance ≤2d between runs separated by d changes. Report the maximum with these six tables alone. Extend W799 joint.py by linking all unchanged emissions at each column in template coordinates. The changed label belongs to its old segment and must differ from the common emission. Require injection on every segment. The induced partial map from pre- to post-change labels on shared components must extend to a permutation within two swaps per panel. Compare union-find with graph components and forest rank with path/cycle distances. This is a necessary test. Separately check whether all before/after charts can actually be completed together if the common-component test passes, allowing unconstrained components to coincide. Report both if different.

Maximize length by monotonicity. Shortening while preserving the anchor drops outside cuts, keeps the applicable initial maps free, and only removes constraints. Retain the best per alignment and the maximum over the detector, zero for none. Verify endpoints independently. No clipping the first 28 to c50, no post-selection on strength. Each route capped at 1,800 CPU seconds. Capped maxima are bounds only.

Use 300 matched packets per EN27/FI30 × NC50/NC100 cell. W799 five policy (W1 widths 4,4 and E5 widths 4,1,3,2,1), no atlas links. Use W799 Random streams under section W815, language, activity, zero-based index and purpose. Draw four distinct ordered panels uniformly, redraw infeasible choices, then independent uniform raw starts ≥50 fitting 35 letters, redrawing all starts until distinct. Keep texts, starts and key paired. Long copies the first 35-letter window to all four then changes one letter per panel at four uniformly drawn distinct columns, uniform other alphabet symbol. Short copies indices 3..30 inclusive to all four without edits (floor centering of seven spare positions). Absent leaves the texts alone. Rerun selection on all 3,600 packets. Check the known 35 and true changes directly even on misses. Check the short 28 directly too. Verify encodings by independent card movement. Include all empty packets in denominators.

At cutoff 35 require ≥240/300 long and ≤15/300 in **each** comparison arm in **every** cell. A verified joint maximum below 35 closes that extension only on the tested alignments and anchors. Call NOTHING for the broader detection prediction only for that failure plus discrimination. Otherwise UNCLEAR. A passing structural test supplies neither a cipher identification nor a reading. No threshold tuning or discovery claim.

The follow-up protocols below were recorded before their respective tests. Only the rule above sets the verdict.

## What was run

All code is in `scripts/work/W815/`, with compact receipts in `results/work/W815/`. System Python 3.9.6 with bytecode writes disabled, standard library and Apple clang++ C++17 with -O3. All native builds, W780 input copies and W799 adaptations are under ignored `generated/work_W815/`. W780 removes an unused NumPy import in the local copy. No installation. Run these commands from the repository root, sequentially. The optional all-placement practice census can stop at its CPU limit.

```sh
w815=scripts/work/W815
python3 -B "$w815/prepare.py"
for part in practice focus
do
    python3 -B "$w815/run.py" "$part"
done
python3 -B "$w815/tests.py"
for module in census global batch profiles distinct limits vector
do
    python3 -B "$w815/more.py" "$module"
done
python3 -B "$w815/census.py"
for module in everywhere profiles
do
    for part in focus controls
    do
        python3 -B "$w815/$module.py" "$part"
    done
done
for module in coincident factor distinct conditional single faces windows overlap matching decks limits cost vector fixed bound obstruction probe
do
    python3 -B "$w815/$module.py"
done
python3 -B "$w815/calibrate.py"
python3 -B "$w815/check.py"
```

For a quick check without compiling or regenerating anything, run `python3 -B scripts/work/W815/check.py --receipts-only`. It reads the 39-column witness and the intact-28 obstruction directly against the CSV, checks packet counts and compares 39 scripts and 39 compact outputs with the manifest. Including the manifest there are 40 result files totalling 971,497 bytes, largest 245,630. The full command list above rebuilds the results. Follow-up 3 can terminate at its CPU limit, so run the final check even if that happens.

The primary practice run took 121.4 CPU seconds, the eyes and examples 5.6, the finite controls 18.7 and the independent full-maximum replay 21.9. The JSON receipts give CPU and elapsed seconds, up to the last saved checkpoint for the capped census. `manifest.json` records the compact results, scripts and local build files. `check.py` verifies the witness directly from CSV and cross-checks the counts without importing the solver. W799's 51-column native arrays were widened to 90 entries. The largest common search interval from c50 is 69. The active deck is W671 D. W773's key draws distinct readers, a common shuffle and an optional exchange for each letter with activity .5 or 1. Read before moving the cards. The supplied-key controls replay movement by following card locations.

## Results

### One detected alignment

There are 5,048 nonzero pair diagonals long enough for the interval detector. Before filtering, 138,176,184 distinct quartet offsets have 28 columns available from c21. At c50 there are 23,210,382 for length 28 and 12,013,392 for length 35. To count offsets, put the earliest of four distinct starts at the boundary, then choose the other starts without replacement in increasing order of their range sizes. At length 35 the change menu per placement has 1, 140, 7,140, 157,080 and 1,256,640 choices for zero through four changes. This is 1,421,001 in all. Pair tables and intersections discard impossible tuples before four-way checks.

The original scan and a sliding-window scan agreed. A second join built cliques of raw starts of 28-column subintervals. Direct W780 extension and W799's independent triangle enumeration also agreed on the three focal packets. Raw rows, 1,036 trigrams, D and the 24/20 shared openings passed W799's input checks (`inputs.json`). The eyes have **18 intervals, 12 groups, four triangles and one six-group join**. Its intersection is exactly the named 28. No other group or later anchor was substituted.

| Packet in panel order | First 28 starts | Span | Pair max | W799 joint max | Full max | Full max at supplied 28 |
|---|---|---:|---:|---:|---:|---:|
| Eyes E3 E4 W4 E5 | 63 72 75 73 | 28 | 40 | 40 | **39** | 39 |
| FI50 0 W1 E2 E3 W3 | 57 63 74 70 | 32 | 41 | 41 | 40 | 40 |
| FI50 124 W1 E3 W3 E4 | 64 102 77 86 | 33 | 45 | 45 | 41 | 41 |

The example inserts began three and two columns later than the selected anchors. Their actual common text was exactly 28 on every face. Both reproduced the four W799 face passes. For either example, even allowing several substitutions in a panel, the cheapest actual 35 containing the selected anchor takes **17** substitutions by summing the number of minority letters at each column. See `focus.json` for locations, marked witnesses, previous face results and full 83-card permutations.

### A checkable 39-column witness

| Panel | Raw start | Last included | Changed raw column | Change index from start | Exchange cost |
|---|---:|---:|---:|---:|---:|
| E3 | 52 | 90 | 62 | 10 | 2 |
| E4 | 61 | 99 | 68 | 7 | 2 |
| W4 | 64 | 102 | 82 | 18 | 2 |
| E5 | 62 | 100 | 87 | 25 | 2 |

In `focus.json`, use `cases.eyes.alignments[0].certificate.maps`. For each row, invert the first permutation through the changed column inclusive and the second thereafter. Every unmarked emission at the same relative column has one common inverse label. The marked emission differs. All eight lists permute 0..82. The permutation sending each old image to its new image costs two transpositions for each row. This witness merges two otherwise separate template components. No plaintext was generated or judged readable.

### Why there are three lengths

The pair test checks each unmarked run and the distances between runs of the same pair. The W799 joint test extended to four panels gives each common column one vertex and each marked emission a private vertex. Equal readings within a panel segment identify vertices. Reject forced equality at a change or two different readings for one vertex in one segment. On the components shared across the two segments, the forced old-to-new physical map must have distance at most two. A partial permutation with e arrows and c closed cycles costs e−c, since every open path can close on itself. This equals the rank of the undirected graph of its arrows.

That last check can miss constraints. An old and a new observation can also **reuse the same physical label on different template components**. With the components held distinct, overlay the two matchings between components and physical labels. An alternating path of h edges costs floor(h/2) and a cycle costs h/2−1. Close odd paths by adding the missing edge, and pair even paths of opposite endpoint types with spare vertices if needed. This constructs both permutations and attains those costs. Equivalently, add one to the forced-arrow cost for each open path having two template endpoints.

Some components may coincide. A valid identification cannot join two different readings on one segment or collapse a marked inequality. Identifying opposite template endpoints on different paths concatenates the paths and never lowers the cost. Closing an even path saves one. Thus any solution to an over-budget panel must join some two endpoints from its paths with two template ends. The search tries these joins, including cross-path joins, and rechecks every panel. It only needs up to 73 distinct components. The second route traces paths on physical cards and enumerates possible closures together. A cycle combining q paths consumes q−1 spare exchanges, so only singletons, pairs and triples can help with budget two. It checks all required closures jointly. This proves completion of the local charts, with no global deck construction on real data.

The C++ routes use different pair traversals, component graphs, distance calculations and panel orders. Python independently constructs actual permutations. `tests.json` covers 43,681 pairs of partial four-card maps by exhaustive completion, 1,600 arbitrary chart systems by set partitions, 80 small cut menus, 96 full-size direct pair tables and 1,120 full-size joint witnesses. `decks.json` rechecks every one of the 1,277 practice joins, including 1,265 positive lower bounds and 6,458 candidate windows just above a bound or at the minimum. No primary maximum was capped.

### Practice results at the fixed 35 cutoff

Every entry is out of 300, including misses. The long and short columns give counts over all selected alignments. Each cell needed at least 240 long and at most 15 short and 15 absent.

| Cell | Long any anchor | Long pair / joint / full | Short any anchor | Short pair / joint / full | Absent full |
|---|---:|---:|---:|---:|---:|
| EN50 | 60 | 59 / 59 / 59 | 245 | 228 / 228 / 217 | 0 |
| EN100 | 91 | 88 / 88 / 88 | 236 | 212 / 211 / 199 | 0 |
| FI50 | 80 | 78 / 78 / 78 | 249 | 223 / 223 / 206 | 0 |
| FI100 | 66 | 62 / 62 / 62 | 246 | 223 / 223 / 213 | 0 |

All 1,200 long inserts passed at the true position with the actual cuts, independently of selection. All 1,200 short cores passed directly as well. In the long arm, **903 packets had no qualifying anchor**. In the short arm only 224 had none. The six-group requirement favors an uninterrupted core. Of the 287 long passes, 286 used the planted offsets for at least one pass. All 835 short passes did too. See `practice.json` and the four cell files.

A fifth deck following the original unedited letters verified the true maps across all 4,800 changes. Actual costs 0,1,2 occurred 627, 1,214 and 2,959 times. Forced shared-component arrows alone indicated cost two only seven times. Among the 1,200 edited inserts, 309 had a perfectly relabelled 28 somewhere inside the 35, including 308 where a 28 with a true change looked uninterrupted. Even the whole 35 looked uninterrupted 26 times.

### Follow-up 1 — measure ambiguity and test the map bound independently

Fixed after the main results. For eyes and both W799 short examples enumerate **every** marked pattern at lengths 35 through the pair maximum plus one (including the individual maximum and the next length). Keep the original anchor. Count surviving placements and patterns separately, stratify by changes, and repeat the count with the first 28 protected against changes. Check whether any specific edit is forced among full survivors at 35 and the longest length. At 35 and the full maximum also measure how often a single set of cuts can be shared if each of the four triples merely has to pass W799's joint test separately. Retain the six pair tests throughout. For the two practice examples check whether the actual underlying four text windows could meet the rule. Repeat all decisive full counts using an independent completion procedure. No new threshold decision.

**Result.** At 35, eight placements cover the anchor. Six pass the pair and W799 joint versions, four pass full completion. Those four start 7, 4, 1 or 0 columns to the left of the anchor and admit 1,303, 2, 90 and 11,164 marked patterns respectively. Of 12,559 full passes, 64 use three substitutions and 12,495 use four. At 39, all 78 full passes start 11 left and use four. No particular panel and column substitution is forced at either length. All four faces checked separately **with the same cuts** and the W799 four-way shared-component check both admit 84,582 at 35 and 12,623 at 39. The stronger completion check removes the bulk of those alternatives. Counts are aliases, not probabilities.

| Width | Pair patterns | W799 joint | Full | Full placements |
|---:|---:|---:|---:|---:|
| 35 | 86,457 | 84,582 | 12,559 | 4 |
| 36 | 43,029 | 41,890 | 1,476 | 3 |
| 37 | 40,703 | 39,582 | 958 | 1 |
| 38 | 13,210 | 12,729 | 78 | 1 |
| 39 | 13,096 | 12,623 | 78 | 1 |
| 40 | 1,373 | 1,270 | 0 | 0 |
| 41 | 0 | 0 | 0 | 0 |

Both completion routes agreed on all counts. The two 28-only examples have 256,756 and 483,978 full patterns at 35 (`census.json`).

### Follow-up 2 — separate selection from the length question

Fixed before any unanchored search. Remove the detector altogether and try every distinct-origin quartet at c50 or later on the eyes. Start with 35. Join all viable pair tables to find every surviving placement and offset. Check the maximum and maximum plus one independently for the pair, W799 joint and fully completable versions. Include the two W799 examples. Check truth at 35 on matched controls and record whether a short copy also looks long at its own placement even without the six-group filter. Use the same 1,200 matched sets. Separately count any pass in these seven spare positions by extending the supplied 28 in every possible way at 35, with cuts both free and restricted to the flanks. Compare with the real text using column majorities and per-panel change limits. Counts are descriptive, with no change to W815.

**Result.** Out of 90,572,060 distinct placements at 35, 684 survive the pair test, 682 the shared-component test and 23 full completion, at 627, 625 and 11 sets of offsets. At 39 two placements at the published offsets survive. Only one covers the first 28. No full placement reaches 40. Reversing the panel join confirmed the lists. Global pair / joint / full maxima are 40 / 40 / 39 on the eyes, 42 / 42 / 40 and 45 / 45 / 41 on the examples. At the exact supplied 35 positions, 419 of 1,200 short packets pass. Allowing any legal left/right split around the supplied 28 increases this to 1,020. Requiring those 28 unchanged reduces the counts to 93 and 604. None has a legal actual 35-letter text in this menu. No absent packet passes at these supplied locations (`global.json` and `shifts.json`).

### Follow-up 3 — calibrate the complete placement search

Fixed after learning the eyes had 23 surviving placements at 11 offsets without selection. Rerun the unanchored 35 test across **every** placement on all 3,600 matched packets and count both placements and distinct alignments (panels plus offsets). Compare any pass, at least as many placements and at least as many alignments. Check extension to 39 on all passing 35 prefixes, since a longer common interval must also pass on its prefix. Require the true long placement always, and count fully legal 35s in the actual comparison texts among structural passes. Cross-check at least 12 packets per cell and arm plus extreme counts by the second join. Report no multiplicity-adjusted discovery from these exposed thresholds. One 1,800 CPU second cap, unfinished comparisons left unknown.

Follow-up 3 implementation correction. The first EN50 packet overflowed the initial 8,192-location output buffer for the pair stage. No truncated result used. Several exploratory size checks on the first 12 packets did too. Count easier passes inside the scan, retaining only full placements for the 39 and actual-text checks. Recheck the focused cases after this change. Preserve the 30 CPU minute cap including a conservative 45 seconds for the aborted calibration and size checks. Process packets in round-robin cell order so a cap would leave balanced data. Choose the first 12 in each cell and arm plus the first case in each reaching either extreme (≥23 or ≥11) for independent reverse enumeration.

**Result.** This optional all-placement comparison hit its CPU cap. The scan exited with status 152 at the 1,750-second soft limit, after five complete matched sets per cell had been saved. The last complete checkpoint used 1,018.7 CPU seconds. The 60 saved scans all passed the reverse join. This is fewer than the planned 12 checks per arm and cell. Long, short and absent reached 35 in 20, 19 and 8 of 20 respectively, and 39 in 11, 6 and 0. Only the long arm had legal 35-letter practice text at any surviving placement in those 60 scans. The 300-set unselected rates are UNKNOWN. No partial round entered these counts. Very large numbers of compatible placements dominate the runtime. See `calibration.json`, `unselected_*.json` and the complete analytical subcase in Follow-up 7. The detector-based primary results use all 300.

### Follow-up 4 — how much of a longer solution can be unchanged?

Fixed after the first-28 protection failed at 35. Do not assume the unchanged block coincides with the anchor. Among all 35- and 39-column placements surviving full completion anywhere on the eyes, enumerate the **longest consecutive unmarked stretch**. Check any 28 independently by grouping identical equality patterns of four windows and trying all ways to surround them. At the selected anchor give the longest extension preserving its 28 and count full solutions by the number of hidden changes inside those 28 at each length 28..39. Report a compact obstruction or witness at the boundary. Test the two short examples too, at 35 and their own maxima. This stronger requirement is a separate hypothesis.

Use the same 1,200 matched packets, new flank changes drawn by W799 stream (W815, language, activity, i, flank). All four edits now fall among the first three and last four columns, uniformly distinct, with the original 28 untouched. Compare with the original three arms. Recompute the W799 anchors. Count the unconstrained rule at 35, the rule keeping the selected 28 intact, and the rule requiring **any** intact 28 in 35 globally, with and without selection. Measure false positives from the shorter copy and misses on the new flank controls. Check the real marked cut placement in every new packet. No new verdict or plaintext test.

**Result.** Only one four-panel equality pattern of length 28 exists at distinct starts from c50, the named core. Retaining it unchanged permits exactly **28**. For the immediately preceding column, the sets of matching indices inside the core, numbered 0..27, are {15}, ∅, ∅, {27} in panel order. Immediately after they are {7}, {18,22}, {18,22}, {13}. At either end at least three panels must remain unchanged, but at most two share a pattern. This obstruction uses only constant relabelling on equal letters. The number of allowed swaps is immaterial.

Across **all** placements the longest uninterrupted piece of a feasible 35 is 27, and of a feasible 39 is 20. The anchored 35 has 0, 86, 2,144, 6,050, 4,279 full patterns with 0..4 changes in the first 28. The 39 has 0, 0, 24, 44, 10. The two example maxima have intact pieces of at most 26 and 29. Both examples can fit at least 28 intact somewhere in a 35 if the block moves.

| Arm, 1,200 each | Selected pass | Preserve selected 28 | Any intact 28 in selected 35 | Any intact 28 in any 35 |
|---|---:|---:|---:|---:|
| Long | 287 | 243 | 262 | 334 |
| Short | 835 | 463 | 552 | 683 |
| Absent | 0 | 0 | 0 | 0 |
| Four edits on flanks | 1,023 | 958 | 1,023 | 1,200 |

All new true marks passed. Two equality signatures and two cut traversals agree (`profiles.json` and `flanks.json`).

### Follow-up 5 — permit simultaneous substitutions outside the intact 28

Fixed after observing three distinct repeat patterns at **each** boundary. Retain one substitution per panel but allow several panels to change at a column outside the 28. For each such column consider every partition of altered letters into equal-letter classes. At least one panel follows the template (an unsupported template letter can be replaced by an observed letter). Changed classes differ from the template and each other in pre-change coordinates. For a pair of simultaneously changed panels count no difference if they agree, one otherwise. Keep the W799 pair checks at actual differences and the full four-panel completion check. Determine the longest interval containing the exact intact 28, including left and right possibilities, from c50. Check boundary counts two ways and logical obstructions directly. Check positive cases with four substitutions at two sites, two panels per site, both equal and different alternatives. Use 30 per cell per variant on the same opening/placement law. This sensitivity check cannot change the prior decision.

**Result.** At 35 the eight left/right splits have 7,057 patterns each. Only the all-right extension survives, with 24 patterns. At 36 all nine splits fail the pair tests. No mixed split survives even at 30. A two-sided extension would spend at least two changes on either boundary. With only four available the only unchanged pair at both boundaries would be E4 and W4, forcing E3 and E5 to change twice. The positive controls passed 120/120 for equal and 120/120 for different alternatives (`simultaneous.json`).

### Follow-up 6 — test the shared exchange at simultaneous changes

Fixed after 24 patterns survived at 35 with changes confined to the right. Two different alternatives emitted at the same column have relative changes that must both factor through the template's **same** optional transposition. Test this local condition separately. Enumerate the surviving patterns independently using canonical partitions of all four panel letters per column and W780 pair checks. At 35 try to supply explicit common and alternative transpositions or identities on the template labels for every simultaneous move, with full pre/post permutations consistent with the observations. Try both unrestricted activity and always one transposition. For a negative, rule out possible additional identifications of latent labels or report only an upper bound on the number of exclusions. Recheck by composing the constructed permutations directly and by comparing every observed column including all inequalities. This is local geometry on observed card labels, with no attempt to choose a shuffle, readers, letters or key for the eyes.

**Result.** Independent column-class enumeration reproduces all 24 at 35 and zero at 36. **16 of 24** admit explicit products with one exchange per active rule, even requiring all rules active. Two needed an extra component identification. For instance, change E3 and E5 differently at index 28, E4 at 30, and leave W4 alone. These are indices from 63/72/75/73. In template coordinates the post-map equals the pre-map composed with the alternative exchange and then, in the product, the common exchange. Both factors are conjugated by the same state and shuffle. The eight failures have two common sources with two disjoint target pairs under the two alternatives. Each product must move four distinct labels and is therefore two disjoint swaps prescribed by those two arrows. Neither swap can be shared. Five names are already distinct in a pre-change segment and the sixth must be new there. Trying every optional common exchange independently confirmed that obstruction (`factor.json`). This only tests local moves.

### Follow-up 7 — exact counts for distinct template emissions

Fixed while the unrestricted practice census is running. A different question avoids its expensive cut combinations. Can all 35 (or 39) common **template card labels** be distinct, even if a panel shows repeats? This is a structural subcase, with no restriction on repetition of plaintext letters. For each panel keep no change if it has no repeat. Otherwise try a change at t. Both open sides must be internally injective and at most two physical labels may occur on both open sides. The changed label can reuse its pre-side name, its post-side name if new on the pre-side, or a fresh name. The costs and sufficiency proof will be given below. Join the four cut sets by distinct representatives. Count qualifying placements and distinct alignments globally from c50 on the eyes, examples and all 3,600 packets at 35 and 39. Compare with full counts where available. Check with explicit full permutations and a second enumeration of compatible windows and placements. This gives certified lower bounds on unselected false positives even for packets whose all-pattern census caps. Test whether any of the selected eye explanations are of this form. No revised decision.

**Result.** With distinct common labels, both sides excluding the mark use disjoint template domains. Each physical name common to the open sides gives one alternating two-edge path, costing one exchange. Assign the mark to its earlier template label if seen, to its later label if only seen later, otherwise to a fresh label. That attains the lower bound while differing from the common label at this column. The four choices only have to admit distinct representatives. Hall's condition and explicit enumeration were cross-checked, with full permutations built for a witness of each positive packet.

The eyes have only five eligible single-panel windows at 35 and zero qualifying quartets. Neither short example qualifies either. In the absent controls, however, **51, 36, 40 and 48 of 300** qualify at 35. At least 44, 33, 38 and 44 have ≥23 placements and at least 47, 34, 40 and 47 have ≥11 alignments. These are lower bounds on the full search. Even this one subcase exceeds the 15/300 tolerance in every cell. At 39 only one absent packet qualifies this way (`distinct.json`).

### Follow-up 8 — hold the observed 28 fixed up to relabelling

Fixed after learning the maximum of 39 and the distinct-label control results. To measure dependence on the particular links to surrounding columns, randomize only the label assignment in the published 28. Preserve the precise equality pattern, each panel's core and whole-message histogram, openings, and every position outside. Within the 28 uniformly permute the classes of the same size, with a common permutation on all four panels in one arm and independent permutations in the second. Redraw if a boundary gains an adjacent repeat. Draw 1,999 accepted packets per arm from W799 stream (W815, conditional, arm, index). Rerun the whole detector and full 39 cutoff at every selected anchor. Score zero on misses. Check the original fixed core separately to explain selection losses. The two descriptive comparisons are the inclusive upper tails of the selected maximum with a plus-one correction. Report twice each tail capped at one for this two-arm menu. Check both scans throughout and independent extension routes on the first 30 per arm and any selected successes. The 28 and threshold are post-selection, so this cannot revise the verdict or establish a new signal.

**Result.** Common renaming retains the pair relabellings on the core and reaches 39 in 1,356/1,999 selected scans. Independent naming reaches it in 1/1,999. Upper tails .6785 and .001, adjusted 1 and .002. At the supplied core the counts are 1,354 and one. The second arm can destroy the previously known longer pair matches. Its small tail alone cannot identify an additional passage (`conditional.json`).

### Follow-up 9 — what does the fourth panel add?

Fixed after the two randomization tails diverged. The common shuffle in Follow-up 8 preserves every internal pair relabelling. The independent shuffle can disrupt the known longer E4/W4/E5 comparisons. Change only one panel at a time (the same equal-multiplicity shuffle as above). The priority comparison is **E3 with all 18 original detector hits exactly preserved**, since all three E3 windows coincide with the core. Draw 4,999 accepted permutations by rejecting boundary doubles and any change to the full sorted hit list. Limit 100,000 attempts. Leave every other label untouched. Repeat unconditioned on the hit list for each of the four panels with 1,999 accepted draws each. W799 stream (W815, single, panel number, condition flag, attempt). Score the same selected full maximum at 39. Check two extension routes on at least 30 per arm. Count exact hit-list retention and compare the five inclusive plus-one upper tails with factor five, conditional and descriptive. These tests are prompted by the earlier contrast and do not retroactively change the decision.

**Result.** E3 alone with all intervals held fixed reaches 39 in 1,365 of 4,999 (.2732, adjusted 1). Without conditioning on intervals, E3/E4/W4/E5 alone give 633/24/25/677 of 1,999, adjusted 1/.0625/.065/1. Neither E4, W4 nor E5 alone preserved all 18 in any draw. E3 did in 1,677 (`single.json`).

### Follow-up 10 — do the four original W799 explanations coexist?

Fixed before joining the historical staggered layouts themselves. The primary W815 intervals have four equal lengths. Now keep W799's original three different role spans (template 0..50, 8..50, 0..42) on **each** face, allowing different starts and orders. Rerun its unrestricted placement and cut search on the eyes and both examples at all retained offsets. Reconcile all four faces on one clock by comparing raw change positions on the overlapping panels. W799 found that each face needs a change on every panel, so under one substitution per panel globally its mark must be identical across the three faces that use it. Join the four cut relations before and after the W799 joint test. Check by an independent join. If marks survive, require full four-panel chart completion on each possible union of selected spans, one continuous interval per panel, with no additional changes. Check the join on synthetic controls with four 51-column copies and four distinct internal changes. A negative would concern simultaneous staggered layouts only.

**Result.** The four staggered faces E3/E4/W4, E3/E4/E5, E3/W4/E5 and E4/W4/E5 have 821, 254, 67 and 23,167 W799 pair patterns respectively, collapsing to 493, 208, 50 and 11,655 distinct triples of raw marks. **No four-way join exists even before the joint map check.** The first short example also has none. The second has three common mark tuples surviving the individual joint tests but zero full completions across 1,692 span unions. All 24 supplied 51-letter practice controls pass (`faces.json`).

### Follow-up 11 — condition on all original interval evidence

Fixed after E3-only randomization and before constructing the following conditional draws. Keep both the exact hit list and every within-panel repeat position in every one of its 18 windows, as well as each panel histogram and each position outside the four cores. Independently permute the classes of equal multiplicity on all four panels, fixing any class tied to an outside position in an original window. Reject any remaining change to a window's equality pattern, to the hit list or to no-adjacent-repeat status. Sample 1,999 accepted draws, at most 200,000 attempts (stream W815, windows, attempt). Score selected full maximum ≥39. Check two routes on 50 draws and all successes. This single descriptive tail measures what the earlier independent shuffle broke. It is conditional on exposed data.

**Result.** 35,616 proposals introduced an adjacent repeat, 164,262 changed a window pattern and 118 more changed the hit list. Only four remained, one reaching 39. The intended comparison is UNKNOWN at this draw cap (`windows.json`).

### Follow-up 12 — pinpoint the conflict in the staggered spans

Fixed after the join of W799's original eye faces failed already at E3/W4. Give the projected raw-mark sets as a checkable certificate. Then remove the single global mark restriction for these faces only. If two chosen placements cover the same raw position on a panel, the mark there must agree. Distinct changes on that panel may lie outside the overlap. Require different panels' marked columns to remain distinct on the common clock. Join the four original W799 relations with these overlap rules, initially without enforcing any additional map conditions. Check the original two short examples too. If compatible, report the minimum number of raw substitutions and which constraints were relaxed, without claiming physical realizability.

**Result.** The first and third faces have 133 and ten possible E3/W4 mark pairs. Their only common E3 value is c77. At E3 c77, face one allows W4 c98 only. Face three allows c67, c68, c102 or c103. Even allowing different marks outside the overlap gives **zero** compatible pairs on these two faces. This uses all orders and starts at those offsets. Independent offset-based enumeration reproduced every W799 tuple. The first example still has no four-way join. The second allows 2,148, 3,471 and 1,947 layout combinations using four, five and six marks before any extra map checks (`overlap.json`).

### Follow-up 13 — construct admissible window permutations directly

The rejection sampler in Follow-up 11 reached its fixed 200,000-attempt cap with four draws, so its tail remains UNKNOWN. Fix a different construction before evaluating it. For each panel make a bipartite graph on positions of equal-frequency classes and candidate class names. Keep an edge exactly when substituting that name at that class preserves its comparisons with outside-core positions in every crossing window and avoids boundary doubles. Count completions by subset recursion, draw a uniform perfect matching using those counts, independently per panel. Reject only changes to the hit list. Check the original patterns on every accepted packet and the detector and extension by two routes on 50 plus all successes. Fresh W815, matching, attempt streams. Target 1,999 accepted, at most 200,000 **matched** proposals, the same descriptive endpoint. This does not regrade the capped rejection sample.

**Result.** Of 30,093 matched proposals, 1,999 retained the exact full hit list, and **484 reached 39** (upper tail .2425). Transposing each matching matrix reproduced its count. The comparison explains the dependence of Follow-up 8 on the null. The 39-column result is common once all previously exposed window equalities are retained (`matching.json`).

### Follow-up 14 — compare the structural maps with the actual practice decks

Fixed after deriving the stronger completion test. On all 1,200 long plants reconstruct the copy's original letters from the other panels, start a separate template deck on D and independently derive the **complete** 83-label maps at every column from the actual decks under the known practice key. Verify exact pre/post timing, changed inequalities, constancy between edits, and the zero, one or two exchange costs. Compare those actual costs with the minimum inferred from forced label links. Count cases in which all edits are invisible to the test for an entirely uninterrupted 35, and how often the inserted positions themselves supply an uninterrupted-looking 28 at any of the eight subwindows. Independently recheck every saved primary full maximum and all starts one longer with the physical-path completion solver. Protocol validation only.

**Result.** All supplied moves, full-maximum checks and no-longer checks passed. Counts appear in the main practice and verification sections (`decks.json`).

### Follow-up 15 — dependence on the exchange limit

Fixed after checking the actual maps of all long plants. At the same W799 anchors and same placements/cut menu compare a constant relabelling for each panel (zero), at most one exchange, two as in W815, and arbitrary permutations after a change. With the new budgets use only the run and unequal-change part of the pair tables, then impose the new map limit on completed charts. Fully completed charts imply the corresponding pair distance bound by composition. Find the four exact maxima on the eyes and the two examples. Verify the decision lengths by reversing the joins and checking full maps. For controls compare detection at 35 on the same 3,600 packets. Check that the lower budgets are nested and the arbitrary version always admits the known edits directly. This brackets the local effect of the exchange rule, with no change to the original decision.

Implementation detail fixed before this run. For speed, discard pairs exceeding the **current** bound times the number of differences between the two runs. This pruning is redundant with full completion. It avoids enumerating large numbers of impossible zero-budget cuts. No two-exchange filter is applied to the unrestricted case.

**Result.** For limits 0, 1, 2 and unlimited, the selected maxima are **30, 32, 39, 41** on the eyes, **32, 38, 40, 43** on example 0 and **31, 36, 41, 45** on example 124. At 35 the same four budgets admit 266, 287, 287, 287 long packets and 39, 457, 835, 902 short ones. No absent passes. Thus requiring two rather than one is informative on the selected practice cases (`limits.json`).

### Follow-up 16 — does needing two exchanges instead of one predict the source?

Fixed after the budget sweep. In the initial controls every selected long pass at 35 also passed with at most one exchange per changed panel, while many short passes needed two. Test that **synthetic** contrast on fresh draws. Use 4,999 new paired long, short and absent packets in each cell with section W815_cost, plus an independent 39-copy arm drawn with the same placement law for 39 and uniform distinct edit positions (W815_cost39). Rerun selection. The event is a selected full pass at 35 with two exchanges but no selected pass at 35 with one. Also count its subset reaching 39 with two, and whether it uses the planted offsets. Include all missing detections in denominators. Compare short versus long on discordant pairs by two-sided exact sign tests, Bonferroni over four cells. Check sensitivity to the short-window centering by alternating offsets 3 and 4 by **fresh** index parity. Compare actual 35 and 39 edited placements with the cheaper bound directly, separate from selection. Replay two routes and physical movement on the first 12 per cell and on any long event. Use one 1,800 CPU second cap. This tests a post-hoc discriminator on new practice data, without treating the eye selection, length or cost threshold as fresh, or changing the W815 verdict.

**Result.** The eyes meet the cost event and reach 39. In fresh data this is much more characteristic of a 28-only insert with unrelated flanks. Each column below has 4,999 packets per cell. A count of zero in the absent arm held in all four cells.

| Cell | Short cost event | Long 35 cost event | Long 39 cost event | Also reach 39, short / long 35 / long 39 |
|---|---:|---:|---:|---:|
| EN50 | 1,565 | 1 | 0 | 44 / 0 / 0 |
| EN100 | 1,511 | 0 | 0 | 37 / 0 / 0 |
| FI50 | 1,608 | 1 | 0 | 40 / 0 / 0 |
| FI100 | 1,601 | 0 | 2 | 37 / 0 / 2 |
| Total per 19,996 | **6,285** | **2** | **2** | **158 / 0 / 2** |

All 6,283 discordant matched pairs favor short. For d discordances within one cell the adjusted two-sided sign tail is 4 × 2^(1−d), below 10^−453 in every cell. These tails compare the **practice laws** and have no direct probability interpretation for the eyes. Short offsets 3 and 4 give 3,212/10,000 and 3,073/9,996 events. In 6,283 short events the planted offsets still pass. The original marks at the supplied position pass with a one-exchange allowance in 19,739/19,996 long 35 and 19,608/19,996 long 39. Allowing alternative marks at the true position raises these to 19,943 and 19,912. A sparse change often leaves too few observed links to force its full cost. See `cost.json` (429.7 CPU seconds).

### Follow-up 17 — which panels actually require two exchanges?

Fixed after the uniform budget comparison. Check all 81 choices of individual exchange limits from 0,1,2 at each anchored length 35..39. Report every minimal vector of limits, the least total and the least number of roles that must expend two. Compare the same lengths up to 39 for both W799 examples. Check both completion algorithms, and construct four complete permutations before and after each minimal witness. This tests whether one panel alone is responsible for the sensitivity in Follow-up 15.

**Result.** In order E3, E4, W4, E5, a digit is the maximum transpositions allowed for a panel. Only the componentwise minimal vectors are listed. Every successful vector contains at least one of these, and both routes checked the boundary of the successful set.

| Width | Minimal vectors | Least total | Fewest panels needing two |
|---|---|---:|---:|
| 35 | 0222, 1102, 1211, 2002, 2101, 2220 | 4 | 1 |
| 36 | 1212, 2122, 2221 | 6 | 2 |
| 37 | 2212, 2221 | 7 | 3 |
| 38 | 2221 | 7 | 3 |
| 39 | 2221 | 7 | 3 |

At 39, E3, E4 and W4 must each use two exchanges. E5 needs at least one. The earlier witness uses two on all four. An example attaining the lower cost uses the same starts and change indices 10, 9, 18 and 37. The minimum totals at 39 for examples 0 and 124 are five and four, respectively. This is a lower bound on local exchange distance within the two-per-role envelope. See `vector.json` for alternative witnesses and both practice examples.

### Follow-up 18 — match the actual positions and the surviving changes

Fixed after interim fresh cost counts. The strongest counterargument to the random-location comparison is that the eyes use very particular offsets, with the intact-looking 28 at the **end** of the 39. In each cell generate 1,999 fresh W799 five-policy bases under W815_fixed, language, activity, i. Pair texts and keys across four arms. Use E4 as the source for every copy. Long copies the exact 39 at raw 52/61/64/62, with cuts drawn uniformly over the 78 admitted marked tuples and independent uniform different letters. Random uses the same copy with four uniform distinct cuts. Short copies only the final 28. Staggered uses W799's original 51/43/43 roles at E4 57, W4 60, E5 58 with fixed cuts 10/45/14 and the fourth E3 copy of the 28. No atlas or other insertions. Check the actual long placements and staggered triple. Rerun selection and record the cost event in Follow-up 16, the event also reaching 39, and recovery of the exact selected anchor. Check both decision routes and physical movement on at least 12 per cell per arm and any long event. The 78 marks come from the eyes, so this is a stress test of the practice comparison, without a new significance claim.

**Result.** Each arm has 7,996 packets. All 78 change tuples were sampled in each cell. The cost event remains much easier to reproduce with a short or staggered insertion than with a genuine equal-length edited passage, even at the exact eye coordinates (`fixed.json`, 187.5 CPU seconds).

| Arm | Exact anchor selected | Any full 35 | Need two at 35 | Also reach 39 | Also select exact anchor |
|---|---:|---:|---:|---:|---:|
| Long, admitted cuts | 255 | 1,493 | 0 | 0 | 0 |
| Long, random cuts | 86 | 2,717 | 1 | 1 | 0 |
| Short | 4,201 | 6,393 | 2,425 | 151 | 99 |
| Staggered | 3,624 | 6,550 | 1,073 | 172 | 114 |

The final column requires all three features in the same packet. The staggered insertion itself supplies only one longer triple and the fourth 28. It does not impose four simultaneous W799 faces.

### Independent check of the upper bound

Before replaying in pure Python, fix a shorter obstruction to test at lengths 39 and 40. Rebuild the six tables by W780's direct run dictionaries, with no native cut joins. For each panel, an alternating path with two template ends can close on itself only if identifying those ends preserves every other panel's segment injection and marked inequalities. With h such paths and s legal self-closures, at most floor((h+s)/2) cycles can close. Every other cycle uses at least two paths. Compare this easy bound with full completion on all W799 joint survivors, and reconstruct full maps on all surviving 39s. This checks the exclusion beyond 39 independently of the two C++ routes.

**Result.** Direct Python tables and joins gave exactly 13,096 and 1,373 pair patterns at 39 and 40. The forced partial-map rank removes 473 and 103 respectively. The easy bound removes 2,738 of the remaining 12,623 at 39 and 445 of 1,270 at 40. Exact completion again gives 78 and zero. The full set of 78 relative mark tuples agrees with the fresh placement comparison. See `boundary.json` (42.9 CPU seconds).

### Follow-up 19 — can forced identifications certify the exclusion at 40?

Fixed after the direct replay. At 40 take every one of the 1,270 shared-component survivors. A panel needing d more closed cycles needs at least d disjoint pairs of compatible path ends. Draw an edge for each identification that would preserve every segment's injection, every inequality and every already forced permutation rank. If no matching of size d exists, reject. If forbidding an edge prevents that size, force it, merge and repeat. Also try this with cycles instead of the looser matching count. No branching on uncertain identifications. Count how many failures are certified, leaving any remainder for the completed exact search. Test this necessary filter on all 78 known positives at 39 and true marked copies from the first 30 per cell. This changes no threshold.

**Result.** Maximum matching certifies 693 of 1,270 failures. Counting vertex-disjoint cycles certifies 1,243, of which 898 need no forced merge, 136 need one, 207 need two and two need three. Only cycles of sizes 1, 2 and 3 need testing since a larger cycle spends at least three spare exchanges. Both checks retain all 198 positive controls. See `obstruction.json`.

### Follow-up 20 — check the last 27 obstructions

Fixed after 27 unresolved cut tuples. For each of these, choose one panel still requiring a closure. Test each possible pair of ends on a required cycle by making just that identification and rerunning Follow-up 19's forced cycle check. If every possible pair for this panel fails, this is a certificate with a single case split. Record the cases and which panel fails, leaving any remainder with the general proof. Check the same rule on all 198 positive controls. No deeper probe.

**Result.** One case split certifies 14 more (ten with four branches, three with nine, one with three). All 198 positives survive. The short proofs thus cover 1,257 of 1,270. For the other 13, use the exhaustive completion proof above. These 13 are unresolved only by this shortcut. See `probe.json`.

## Limits

The 39-column maximum concerns equal-length aligned windows, free initial relabellings, at most one substitution per panel at distinct columns and maps changing by at most two exchanges. It proves local feasibility and an upper bound under those constraints. There is no construction of one shuffle, reader bank and repeated letter actions from c1 to all these positions. Neither the staggered-layout contradiction nor the intact-core bound extends to arbitrary edits, insertions or different clocks.

The detector favors uninterrupted text. A short insert can leave room to explain unrelated flanks by changes invisible within the core. The fresh exchange comparison is strong for the specified Kalevala excerpts and W799 key prior. The other windows, the 28, the cost contrast and the choice of 39 were exposed. None supplies independent evidence of a particular reading. No fitted key, planted recovery gate or plaintext trial. The optional all-placement practice census and the first rejection sampler capped as described. All primary comparisons, both short examples and the eye bounds finished. The exhaustive length checks settle the local question and more draws cannot repair the failed fixed discrimination rule. The remaining uncertainty concerns which practice texts resemble the messages.

## Next

Test the exchange-cost comparison with genuinely related flanking prose, varying its extent while holding the 28 and panel offsets fixed. Estimate 15–25 CPU minutes for a fresh four-cell comparison. The present controls separate random flanks from prescribed copies but cannot infer how related the surrounding text was.

WORK_SUMMARY id=W815 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=56
