# W800 — Can a final shuffle stay fixed for unequal blocks? (Codex worker, GPT-6, 2026-12-15 00:39:39–01:38:26 UTC)

## Result

All 180 constant settings fail. With unequal blocks of 2–16 clocks, **one of 12 settings survives the requested 15 separate maps**, so W800 is UNCLEAR.
It uses the inverse shuffle from the state after draw 83 and starts at c1. There are 782 ways to cover the copied region in that setting.
If the repaired stretches are simultaneous plaintext copies under fixed letter moves, their overlaps force an E4/E5 link that defeats every one of those schedules.
Just four stretches prove this stronger rejection, even allowing internal doubles. It depends on shared timing, the generator start and the copy assumption.
With longer generator delays some schedules pass even the stronger check. No letters were inferred and no recovery gate was run.

## Test as fixed before running

Tier 1, W800 only. This is a necessary-condition decision on published data, with no plaintext or key recovery. The opening tree and the repaired copy choices already used the eyes. W766 tested one map after a fork. W780 warns against treating all the original windows as exact simultaneous copies. W783 tried fresh and cumulative changes every clock, including all phases for fresh direct shuffles. Targeted searches of notes/IDEAS.md and data/research-map.json for held or unequal blocks, block permutations, printing masks, clock shuffles, output permutations and block boundaries found block serialization and continuous shuffles but no such shared holding test.

* Use W783 core.py, the nine messages in data/derived/messages.json and independent base-five reconstruction from data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json, check slots 74..82, 66,5 and all opening lengths including 24 and 20. From identity and 234899046, advance by 16807 mod 2147483647 before each swap of descending i with nearest integer to i times state divided by modulus. Use D9 after 9, D after 82, D after 83 (singleton), with their matched states. Reset at raw c1 with internal predecessor B[0] or at c3 with predecessor 5. Leave earlier fields including c0 unchanged.
* In results/schedprice_2027_20261128/TIES.json check the 18 trim_windows against the 246 distinct trim_edges, merge consecutive columns per ordered panel pair and signed offset without crossing gaps. Convert by t = body index + 1 − frame. Each of the 15 stretches needs its own partial bijection between internal cards, as identical letters reading the same slots and applying the same slot permutations preserve the relation between the two starting decks. Two columns must agree on both sides or neither. No reverse implication.
* Make a fresh Q[t] on 83 cards with 82 draws every clock including unused clocks, no delay. Apply Q[s] to internal labels (W), or its inverse (I), with one direction and one sequence of starts s shared by all panels. First start 0. Take steps 2..16 to the longest body, clipping only the final step and counting identical clipped paths once. Shorter panels stop in place. Three stops × two frames × two orientations give 12 cells. First score the 15 constant lengths separately in each. Then decide existence over all paths including constant ones. Count cut stretches (a start strictly after the first column and no later than the last on either side), failures and direction, distinguishing equality comparisons across one and both sides' boundaries. An uncut comparison must retain the printed equality pattern. Enforce all internal predecessor and adjacent comparisons, including outside copies. Printed doubles allowed.
* Precompute internal labels by position and covering start. Route A treats intervals as edges of a path. Learn conflicts from the at most four edges covering a mismatched column pair, or one or two for a predecessor conflict. Route B independently branches at the next uncovered clock and extends partial maps, checking both directions. May merge histories that cannot affect remaining constraints. Require independent decisions, plus full forward replay including preserved fields and independent equality checks of any witnesses, retained only in memory. Give each route 1,500 CPU seconds on eyes and 600 on nulls, sharing remaining time across outstanding cells. A checked survivor is UNCLEAR. NOTHING requires checked rejection of every path in every cell under these assumptions. A cap, failed check or incomplete rejection is UNKNOWN in that scope.
* First exhaust short paths on tiny decks against literal enumeration. Use 48 W783 NC100 practice packets (EN27 and FI30 × all 12 cells × two), from the two batch 46 Kalevala texts with imposed openings and copies. Use Python Random streams labelled 800 and arm. Require unequal lengths, cuts inside overlapping stretches, a truncated ending and exact passage at truth including physical printing. Redraw forbidden initial internal reads. Test the wrong direction at the same boundaries. Also record paired X₄ on 2,000 W767 edits per language and k=1..4 with 20 shared initial letters, 60 following, censor above 40. Same-clock equality must be unchanged. Check identity and run the same decision on eight global body label permutations and eight new deck heads preserving the nine dealt slots and fixed generator instructions. Deck heads can affect only the initial bar. The controls are descriptive, with no significance claim or gate.

### Follow-up 1 — count the freedom left by the maps

Fixed after both decisions. A variable cell survives, so count **all** clipped paths, using integer counts in both traversals, with and without the initial and neighbour constraints. Count bar-only paths too. Check bar-only totals by a separate recurrence over adjacent blocks, including the end clip. Count the same categories for the 16 controls, sharing exact aliases. Use the same CPU limits cumulatively. A capped count supplies no exclusion. Compare passes to the number of schedules, without treating those schedules as independent. Also find how much of the timing is actually determined inside the copied region. For every cell passing the joint screen, project to the sequence of covering starts on the union of copy clocks. Deduplicate paths differing only outside that projection. Check by extending through the free prefix and suffix with exact multiplicities and matching the full integer count. Report common boundaries and how many stretches are cut, retaining no individual timing key.

### Follow-up 2 — simultaneous copies

Fixed before testing compositions. A separate map per stretch can miss implications through other panels or offsets. First close all opening and repaired text ties by transitivity as in W780. Test the equality patterns of every implied consecutive run, including within a panel. Then follow cards through shared moves. At boundary v let (v,g) denote the slot of card g. All panels use B at reset. For tied emissions, join the two read slots. For each pair of tied actions, equal slots before the action imply equal slots after for the same two respective cards, and conversely. Iterate these implications. Two distinct cards at one boundary may never be joined. This is necessary for fixed per-letter readers and slot moves, without supplying any names or inferring letters.

Check every projection from Follow-up 1. When ignoring unknown prefix and suffix use only implications inside the projection, a relaxation. Also test the stronger assumption of universal internal double prevention (every possible next letter) separately. Then a slot occupied just after emission by the just-emitted card cannot be any reader. Use two closure algorithms, tiny checks and the W783 practice truths. Compare with identity and all passing controls. Any resulting contradiction only narrows the specified deck model. It does not change the original decision or exclude more general card sequences.

### Follow-up 3 — how often does a whole search pass after relabelling?

Fixed before drawing new controls. Reuse the complete 12-cell screen and count rule on 4,095 new global label permutations (Python Random streams 800/calibration/i, i=0..4094). Keep c0, B, initial bars, printed equality pattern, repair and all other instructions unchanged. This tests merely whether label assignment relative to the generator matters. It conditions on the entire visible repeat pattern. It is not a null model for letter-driven decks. Count the number of packets with any survivor, and compare the maximum fraction of clipped paths passing over the 12 cells, denominators specific to frame. Use integer cross products, inclusive plus-one upper ranks, report both with a factor of two for these two summaries. No promotion or change to the original decision on these exposed comparisons. Use the faster forward exact count, physically replay one witness for every passing cell and independently check every cell of the first 32 packets by the reverse search. Stop after 360 CPU seconds per route or less if needed to respect the cumulative null budget. Retain the completed prefix only if capped, with no tail claim.

### Follow-up 4 — a small independent certificate

Fixed after all 782 projections failed the implied-run check. Rebuild the 333 pairs independently from the 18 supplied windows, using only text equality and integer coordinates. For each implied run, count every mismatched column pair over the original projections. Identify all individual comparisons or runs excluding every projection. Retest the original menu plus each sufficient run directly in both traversals, dropping the bar and double assumptions and including **all** copy-only paths. Also decide the full set of implied runs on every cell from scratch with both traversals, with and without bars, and on the 16 controls. Verify the smallest extra witnesses with a second implementation using reversed swaps and independently checked CSV labels. Check fixed W783 practice truths on the full expanded menu, and tiny failures by exhaustive orders. This is a separate conditional test of simultaneous copies, leaving the 15-map outcome unchanged.

### Follow-up 5 — the critical block length

Fixed after the extra-run certificates. Require all simultaneous copies, and vary the maximum hold, keeping the minimum at two and the final clip. Find the smallest feasible maximum in each cell by monotonic decisions (a path legal at h is legal at every larger bound). Compare with the corresponding threshold for the original 15 maps. Separately allow full blocks of length **one** at the original maximum 16. Test the same controls, verify threshold and predecessor independently, and physically replay each pass. Use a third path implementation to check the forward decisions. Exhaust tiny decks including unit steps. Verify additional bilingual truths with holds longer than 16. Keep the same cumulative CPU caps. These checks are conditional and do not identify a key.

### Follow-up 6 — sensitivity to one break

Fixed before any deletion tests. Go back to 2..16 and the full bar requirement. For each of the 246 supplied aligned pairs independently drop just that tie. Separately drop **every** tie incident on one physical position. These drops relax the copy assumption only, with no change to physical cards, panel lengths or bars. Recompute transitive equality and all maximal contiguous implied runs after each deletion, including any tie forced back via other bodies. Compare two closures and two schedule decisions. Deduplicate identical tests, count settings admitting a schedule and replay each successful decision in memory. Include the same 16 controls. A pass tolerating one break measures sensitivity only. It does not locate a wrong letter. Use at most 180 additional CPU seconds per route on nulls and 200 on eyes, subject to the cumulative caps.

Follow-up 5 continuation. The one-second null slices left some unit-step decisions unfinished, and exact head aliases inherited those caps. Preserve those first results. Use the outstanding budgets to retry all unfinished unit decisions with 4 CPU seconds per distinct null cell and 25 on eyes, subject to the same cumulative caps. Check the original threshold claims separately.

### Follow-up 7 — W783 delays and the late copies

Fixed before testing delays. Extend 2..16 to all W783 delays 0..4095 raw draws after each matched deal, retaining the fresh direct rule in both directions. Require simultaneous copies. First ask whether the late implied runs (raw starts on both sides at least 61, E3/E4/W4/E5) already exclude the phase. Test all runs on late survivors. First ignore bars and adjacent doubles, then reinstate them separately per literal setting on copy survivors. Use absolute raw index h = stop + delay − 82·frame. The shuffle at a raw start c uses h + 82c prior draws. Either frame may realize every sequence in the copy region, since the first block covering c33 starts no earlier than c18 and is always reachable using 2s and 3s from either reset. Extend freely beyond c104, clipping only at the longest panel. Thus both copy-only decisions depend on h and direction only. Check both choices of origin where both are available, by running one traversal with the earliest compatible framing and the other with the latest. Reinstate **all** aliases for the bar check. Require two implementations, full forward replay and independent truth checks on new practice delays with endpoint cases.

The eye menu is 49,152 declarations. Run the same menu on the 16 controls if the remaining null budget permits. As a timing check, use 128 evenly spaced phases per direction on the first relabelling. If either route projects above the remaining budget with 25% margin, reduce **null** delays to 0..1023, 0..255 or 0..63, whichever is the largest fitting interval under the same projection. Keep the wide eye menu. Heads with unchanged bars may share decisions. No claim that a smaller null menu measures the frequency of full-menu success. Any incomplete phase is UNKNOWN. Preserve the cumulative caps.

### Follow-up 8 — could the original pass use a short timing key?

Fixed after the projected counts. Return to exactly the original separate 15 maps with bars, including the one surviving relabelling and the exact head aliases. Does an actual short repeating pattern of hold lengths suffice? Require repetition starting at t=0, compare every cut and noncut before the last clip, and find the minimum period in clocks. Also minimize the number of lengths in the menu without requiring periodicity. The unobserved part of the final length is free within 2..16. Use each surviving projection, counting ways to complete the remaining prefix and suffix with all seam checks. Independently test by the direct periodicity of the start bits or by enumerating the remaining length choices. Require tiny exhaustive agreement and full physical replay. Report costs and counts only. No timing key selected or retained. This is about timing complexity, independent of the simultaneous-copy refutation.

### Follow-up 9 — does the single break survive the slot checks?

Fixed after the delay and deletion counts. For every distinct successful single-link or single-position deletion and cell, compare the two exact full schedule counts. Recompute the projections with that surviving geometry and apply both common-slot closures from Follow-up 2. A pass of those checks remains inconclusive. Record how often the stronger universal no-double consequence matters. Check fresh projections against the path multiplicities and check practice truths on the successful geometries. Use a separate CPU cap of 180 seconds for the projection checks on eyes and 100 seconds for the nulls. Stop before a group if insufficient time remains and report partial coverage. Include all exact head aliases.

### Follow-up 10 — drawing only on a change

Fixed before testing an alternative consumption rule. A natural implementation could call the generator only when a new block starts. Keep 2..16, initial matched stops with no delay, both frames, both directions, original 15 maps and simultaneous copies separately. At the start of block k (from 0) apply Q[k] throughout it. Check full panels including all seams and final clip. Also test the two implementations with a final singleton draw after **each** shuffle (call 83, leaving that row unchanged) for both the original clock stream and the new block stream. No cumulative products. This adds 36 declarations per packet. Require agreement of the two forward traversals (block extension versus individual cut bits) on exact integer path counts, using the number of blocks already consumed in any cache key. Check tiny exhaustive counts with unequal steps and full true and wrong-direction replays of 48 fresh bilingual practice packets per added rule. Run controls first and use all 16 null packets. Allow 65 more CPU seconds per route on nulls and 200 on eyes, subject to the same cumulative caps. A compatibility result stays inconclusive. Keep these rules separate from the original question.

### Follow-up 11 — resolving unit-step caps with a shorter necessary test

Some 1..16 null cells in Follow-up 5 remained unfinished. Keep those cap records. For each unfinished cell first test the late simultaneous runs alone with bars, as in Follow-up 7, then test the full simultaneous set only if those late runs pass. Use both forward traversals, retaining the already checked passes and independently checking any new full survivor. Spend at most 50 additional CPU seconds per route on the nulls. Any unresolved cells stay UNKNOWN.

### Follow-up 12 — grouping identical slot problems

Follow-up 9 exceeded its projection slice. Preserve its partial receipt. For the same deletion questions, use the symmetry of the slot equations to decide whole groups at once. Within a panel, split the boundary line into connected intervals by retaining only tied action steps. Within one interval, consistently renaming the cards preserves the slot equations, collisions and reader prohibitions. Record the equality pattern of the local reads and previous cards at those boundaries. Test one representative per pattern per geometry using both slot closures. Compare with direct tests on earlier completed groups and verify integer path totals and all successful deletion aliases, including any differing singleton ties. Check the symmetry on synthetic panels. Limit this new traversal to 300 CPU seconds per arm for eyes and 300 for nulls. Report any incomplete group. No changes to the earlier scope or outcome.

### Follow-up 13 — which late stretches are actually needed?

Fixed before varying the late subset. For the simultaneous-copy test with no delay at 2..16, try all 512 subsets of merged stretches 6–14 (the E3, E4, W4 and E5 late group). Recompute all consequences within each subset. Ask if **any** of the 12 settings survives, omitting all initial and adjacent tests as a relaxation. Also require the original bar and adjacent tests and compare the smallest rejecting sets. Use monotonicity only in the safe directions. Every superset of a proved rejection fails, every subset of an accepted set has the same witness. Cross-check by opposite subset orders and independent interval decisions. Check exact head aliases and the eight label permutations. Give each route up to 60 CPU seconds on nulls and 120 on eyes subject to the cumulative limits. Incomplete subset checks give bounds only. A rejection here would make the earlier stretches unnecessary for that conditional negative.

### Follow-up 14 — which groups need a common clock?

Index clarification. The numerical rule in Follow-up 7 (both starts at least c61) retains eleven runs. The parenthetical panel list was incomplete. Besides the nine E3/E4/W4/E5 runs it includes the implied E1 c62 / W1 c64 run of length 12 and W1 c64 / E2 c74 of length 19. Follow-up 13 used the nine as stated. Keep both results. Test adding each of the two E1/W1/E2 runs individually, then both, to those nine, separately with bars and without. In addition ask whether each of the two disjoint panel groups can pass **all** its runs with a separate timing sequence in the same stop, frame and direction. Omit the irrelevant panels' bars for that independent-group test, then include all nine. Mark the isolated W2 and W3 panel bars separately if needed. Replay every positive test with both procedures. This distinguishes conflict over common timing from failure in a group by itself. Use all 12 settings on all packets, within 30 additional CPU seconds per route on nulls and 60 on eyes.

### Follow-up 15 — a short rejection using W1 and E2

The nine late stretches alone pass, but adding stretch 4 breaks every cell. Fix that stretch and repeat the 512-subset test, with no bars. Check inclusion-minimal rejecting subsets, not just individual hits. Attribute minimality only within this ten-stretch set. Use the same two independent implementations and nulls, giving each route 30 more CPU seconds on nulls and 120 on eyes, subject to the original caps. For the individual-group slices that capped in Follow-up 14, use monotone implications from the completed tests (a witness with extra requirements also works with fewer, and an impossible subset rejects the larger set). Rerun any remaining unknowns for at most two CPU seconds per cell inside these budgets.

### Follow-up 16 — a standalone four-stretch proof

Fixed after finding 4, 9, 11 and 14 in the subset test. Recheck that particular rejection independently from trigrams.csv and trim_edges alone. Print no witness. Ignore everything outside c61–98, allow every first covering start from c46 to c61 and allow a final truncation on c98. Drop all bars and adjacent checks. Expand only these four ties, stop each branch at the first failing comparison and count all continuations it represents. Require an exact partition of the projected menu in every cell. Report the last clock needed across the 12 cells. This replays a selected certificate. It adds no new statistical claim.

### Follow-up 17 — is failure intrinsic to the draw sequence?

Fixed after the 4,096-delay exclusion. To distinguish an absolute impossibility from rare coincidences, extend the **simultaneous-copy** screen to all raw delays 0..524287 (2¹⁹), one direction for every block, lengths 2..16. Preserve the previous counts as a checked prefix. Recompute the overlapping end phases because new declarations alias old ones. As before, test the eleven late runs first, all twenty next, then full bars on every surviving declaration. Include both reset frames and all three deals. Record coverage, counts and per-chunk agreement digests only. Return no timing key or phase. A schedule is only a counterexample to extending the rejection. Require two complete traversals and physical replay, including the earliest and latest equivalent frame where possible. Test new upper-end and interior bilingual practice truths. Cap at 1,000 additional CPU seconds per route on eyes, subject to the original cumulative limit. Within the remaining ten-minute null allowance use a fresh contiguous band of 2,048 delays at the upper endpoint on all 16 controls (40 more CPU seconds per route). Compare only with the corresponding eye band, not the wide run. A partial orbit stays UNKNOWN.

Follow-up 12 continuation. All 16 eye cases finished. The relabellings completed 25/44 cases within the symmetry budget. For the other 19, keep that incomplete record and check all projected classes with two compiled closures, one joining components and one following labelled paths. First compare with the Python closures on tiny and full-size examples. Reserve up to 140 further CPU seconds for these null checks within the common 600-second slot budget. Any incomplete multiplicities stay UNKNOWN. This step cannot change the eye decision.

### Follow-up 18 — checking the delay counterexample at every boundary

The first wide chunk with legal settings covers raw offsets 8192–16383. Recheck that chunk from both frames for every compatible alias. For one forward and one individual-clock witness in **each** legal declaration, test slot implications including all shifted ties, observed openings, every panel reset and the universal internal bar, extending the earlier projected check. Compare three implementations. Check a fresh W783 practice packet per language and frame. On the relabelled controls use the legal declarations in the already completed 0..4095 menu. This is purely a consistency test of passing examples. A failed representative would leave other schedules open, and none of these consequences is sufficient to construct the underlying deck. Report counts only, including how many checks use actual frames and any remaining contradictions. Limit 90 CPU seconds per route on eyes, 15 on nulls, within the cumulative caps.

### Follow-up 19 — is four the global minimum among these 15?

Fixed before the full subset comparison. Losing any one of the three successful direct-link deletions restores an actual path with bars. Thus every rejecting set of **whole stretches** must include stretches 9, 11 and 14, containing those links. Their triple is a subset of the passing late group, so four is already a lower bound. Check this directly with two traversals, find every possible fourth stretch and classify all 32,768 subsets if feasible. Rebuild transitive runs per subset. Use the original zero-delay, 2..16 rule, bars included. Propagate success to subsets and failure to supersets. Verify each claimed extreme set by replay or by all twelve empty path decisions. Use both forward methods in different subset orders. If capped, report bounds from proven implications only. Spend at most 300 additional eye CPU seconds per route. Give each route 32 more CPU seconds on the eight relabellings, checking the same extremal claims where possible. Reuse head aliases. This is a minimality statement about the supplied 15 stretches only.

For an additional independent check of the four-stretch minimum, try every candidate fourth from the opposite end with the reverse path implementation. Sparse early ties can force the left-to-right searches to spend their time before reaching the necessary late runs. Check all positive witnesses by a second, fixed-path traversal and literal replay. For any proposed additional rejecting fourth, require independent full rejection, using the late necessary runs first to avoid enumerating free prefixes. This verification is limited to the eye certificate, 120 CPU seconds for each route. It gives no extra credit for unfinished larger subsets.

Both subset traversals capped. Their fully checked extreme sets coincide, leaving just one maximal set outside the two covers. Attempt to close this gap by starting on the right, using the existing reverse solver for up to 150 CPU seconds. Check every new witness by fixed-path replay with the other implementations. On rejections require a second complete decision or the earlier proven rejecting subset. Preserve the capped results. This continuation applies only to the eye comparison. The supplementary null subset enumeration remains bounded.

Repeat the standalone four-stretch proof for any second size-four rejection identified by both searches, extending the inspected clock range only as needed. This is an independent replay of the same conditional result.

## What was run

All scripts are in [scripts/work/W800](../../scripts/work/W800/), with compact receipts in [results/work/W800](../../results/work/W800/). Python 3.9.6 on PATH and the local C++17 compiler suffice. No new dependencies. Only the local shared libraries are generated. From the repository root, the main decision and the small independent proof can be reproduced with these commands.

```sh
d=scripts/work/W800
sh "$d/build.sh"
python3 -B "$d/controls.py"
python3 -B "$d/fixed.py" constant
python3 -B "$d/fixed.py" reverse
python3 -B "$d/fixed.py" forward
python3 -B "$d/four.py"
```

The remaining commands reproduce the additional checks in dependency order. CPU limits can change the list of unfinished cases on another machine. The scripts keep these lists separately. For the long traversals I used at most two CPU processes. In particular, the two wide runs may proceed together.

```sh
for r in reverse forward; do python3 -B "$d/count.py" "$r"; done
python3 -B "$d/projection.py"
python3 -B "$d/joint.py"
for r in reverse forward; do python3 -B "$d/calibration.py" "$r"; done
python3 -B "$d/certificate.py"
python3 -B "$d/widths.py" controls
for r in events forward; do
    python3 -B "$d/widths.py" "$r"
    python3 -B "$d/unit.py" "$r"
    python3 -B "$d/breaks.py" "$r"
done
python3 -B "$d/report.py"
python3 -B "$d/delays.py" pilot
for r in events forward; do python3 -B "$d/delays.py" "$r"; done
python3 -B "$d/rhythm.py"
python3 -B "$d/after_break.py"
python3 -B "$d/consumption.py" controls
for r in events forward; do
    python3 -B "$d/consumption.py" "$r"
    python3 -B "$d/unit_late.py" "$r"
    python3 -B "$d/subsets.py" "$r"
    python3 -B "$d/groups.py" "$r"
    python3 -B "$d/core_sets.py" "$r"
done
python3 -B "$d/orbits.py"
python3 -B "$d/slot_check.py"
python3 -B "$d/wide.py" controls
for r in events forward; do
    python3 -B "$d/wide.py" "$r"
    python3 -B "$d/counterexamples.py" "$r"
    python3 -B "$d/lattice.py" "$r"
done
python3 -B "$d/fourths.py"
python3 -B "$d/four_alt.py"
python3 -B "$d/finish_sets.py"
python3 -B "$d/check.py"
```

### How the decision was checked

All 1,036 labels and 36 opening lengths agree. Body lengths at c1 are 98, 102, 117, 101, 136, 123, 118, 119 and 113. This gives 1,027 positions at c1 and 1,009 at c3. Matched states are 1465118639, 278659395 and 1914101305. The c1 bars are 0 for D9 and 70 for D. W and I use opposite directions on the same row. The three reset offsets are distinct, including the singleton step. Even clocks with no cut consume a full new row.

For a start s and raw label g at clock t, store Q[s]⁻¹(g) in W or Q[s](g) in I. A schedule is a path from 0 to H, the longest observed body. An edge [s,e) has length 2–16 except that e=H also permits a single clock. One clipped last block counts once regardless of how far its intended length overshoots H. If n clocks remain, there is one direct ending when 1 ≤ n ≤ 16 plus the sum of all continuations after steps 2 through min(16,n−1). The totals are 11,536,742,850,680,946,387,388,786,768 at c1 and 4,408,435,787,363,078,725,905,934,426 at c3.

* **Reverse.** `reverse.cpp` uses W783 clock.cpp's checked forward and inverse swaps. Visit intervals from the right. When present, the right neighbour of the last card on an edge ending at e uses Q[e], so all predecessor tests belong to a single edge. At the earliest clock of a column comparison, all four covering starts are known. Remember a failed comparison with those starts. Any future path repeating them fails, regardless of the other edges.
* **Forward.** `forward.cpp` generates rows by Schrage arithmetic and opposite swap orders. It extends an edge one clock at a time, keeping two dictionaries for each stretch. At the later clock of a column, bind both cards or require consistency with prior bindings. Once a binding fails, lengthening that edge cannot repair it. Undo all new bindings on return. For the wide run the Schrage states at earlier draw counts are cached.
* **Individual clocks.** `events.cpp` tests hold versus cut, jumping to each shuffle and comparing distances to previous equal labels. If either column has a predecessor within the stretch, both must have one at the same distance. This characterizes equality patterns by induction on the column. All three implementations can merge outside the copy region once the seam is accounted for. The forward cache at a start is consulted only after its incoming bar comparison. Block-indexed variants also retain the number of completed blocks.
* **Replay.** `common.py` uses W783 core, physical forward masks, both dictionaries in positions.py and equality classes. `report.py` uses W783 replay.py's subset sums on the constant runs. The full counts use 128-bit integers with a checked path bound. `projection.py` independently enumerates the distinct covering starts on c33–104, weighting each by its number of legal prefix and suffix extensions. These weights sum to the full counts. The final `check.py` replay prints one complete nine-panel extension for every one of the 782 eye and 1,220 relabelled projections. It verifies all reachable edges outside those projections too. No individual timing path is saved.

## Results

### The fixed decision

Every constant setting breaks at least eight stretches. The count of stretches cut on at least one side is 11, 13, 14 or 15 in 6, 48, 60 or 66 settings respectively. Of the 180 settings, 53 avoid internal bar violations entirely. The other 127 incur 350 violations combined. Even **without** checking bars, stretch 14 alone and stretch 15 alone each rule out all 180.

Here and below c ranges are inclusive. In the cut columns, “one” counts a cut inside exactly one side of the alignment. “Failed” counts settings with any mismatch. The last two columns count individual column-pair mismatches, grouped by the side on which a card repeated.

| # | Left | Right | Neither cut | One cut side | Both cut | Failed | Left repeats alone | Right repeats alone |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | E1 57–73 | E2 69–85 | 0 | 0 | 180 | 166 | 225 | 213 |
| 2 | W1 66–82 | E2 41–57 | 0 | 0 | 180 | 177 | 240 | 330 |
| 3 | W1 33–52 | E2 38–57 | 0 | 0 | 180 | 178 | 428 | 444 |
| 4 | W1 64–82 | E2 74–92 | 0 | 0 | 180 | 178 | 258 | 342 |
| 5 | W1 36–52 | E2 76–92 | 0 | 0 | 180 | 172 | 306 | 289 |
| 6 | E3 82–86 | E4 91–95 | 54 | 66 | 60 | 13 | 6 | 7 |
| 7 | E3 67–86 | W4 79–98 | 0 | 0 | 180 | 171 | 276 | 361 |
| 8 | E3 67–86 | E5 77–96 | 0 | 0 | 180 | 174 | 276 | 274 |
| 9 | E4 72–89 | W4 75–92 | 0 | 0 | 180 | 174 | 267 | 273 |
| 10 | E4 91–101 | W4 94–104 | 6 | 24 | 150 | 118 | 94 | 85 |
| 11 | E4 61–73 | E5 62–74 | 6 | 0 | 174 | 111 | 86 | 101 |
| 12 | E4 75–89 | E5 76–90 | 0 | 6 | 174 | 126 | 144 | 115 |
| 13 | E4 91–92 | E5 92–93 | 114 | 66 | 0 | 0 | 0 | 0 |
| 14 | W4 72–98 | E5 70–96 | 0 | 0 | 180 | 180 | 685 | 552 |
| 15 | W4 38–62 | E5 37–61 | 0 | 0 | 180 | 180 | 470 | 457 |

Every one of the 7,604 mismatches straddles a boundary on at least one side. There are 1,151 crossing just the left, 1,135 just the right and 5,318 crossing both. This also follows from the visible equality patterns. If the two clocks on each side share their covering start, each side undergoes one bijection and its equality cannot change. [constant.json](../../results/work/W800/constant.json) gives first violations, with zero-based panel and body clock for a bar. A first map failure gives the one-based stretch, two zero-based local columns, side of the repeat (1 left, 2 right) and crossed sides (1 left, 2 right, 3 both). Within a stretch record the first value gives cut sides, followed by four counts for left repeats and four for right repeats in crossing order 0,1,2,3.

**Variable lengths change the outcome.** Both searches reject 11 cells and accept only D after 83 draws, c1, I. The reverse search tries 9,827,130 edges and reuses a stored contradiction 1,516,094 times. The forward search tries 270,107 extensions. These are decision costs, stopping on a witness. [Reverse](../../results/work/W800/reverse.json) and [forward](../../results/work/W800/forward.json) receipts use status 1 for existence. The separate counting runs supply multiplicities.

| Draws | Frame | Direction | Fewest clocks needed as maximum, 15 maps | Same minimum, simultaneous copies |
|---:|:---:|:---:|---:|---:|
| 9 | c1 | W | 35 | 35 |
| 9 | c1 | I | 35 | 37 |
| 9 | c3 | W | 35 | 35 |
| 9 | c3 | I | 27 | 31 |
| 82 | c1 | W | 36 | 36 |
| 82 | c1 | I | 35 | 37 |
| 82 | c3 | W | 35 | 35 |
| 82 | c3 | I | 32 | 32 |
| 83 | c1 | W | 24 | 35 |
| 83 | c1 | I | **16** | 37 |
| 83 | c3 | W | 35 | 37 |
| 83 | c3 | I | 36 | 36 |

### Follow-ups 1 and 8 — how many schedules, and how simple?

Of 95,671,071,828,264,150,679,768,327,164 declared paths across cells, 4,717,873,338,888,446,293,904,344,465 pass just the bars and adjacency checks. With only the maps required, 917,181,213,670,760 pass. With both, **362,960,855,228,592** pass. Even ignoring all bars the same single cell survives. The settings overlap heavily. These are counts of schedules, with no assumption that they are independent.

* [Projection](../../results/work/W800/projection.json) reduces the jointly legal paths to 782 distinct patterns on the 72 clocks c33–104. Each extends in 2,348,089,912 to 3,713,826,914,850 ways. There are 17–23 interior boundaries, 16 required in every projection and 26 possible. At 57 of the 72 clocks the covering start is forced. All 782 cut both sides of 14 stretches and only the left side of stretch 13.
* A period p means the decision to start a block repeats after p clocks wherever both clocks are observed. A required start at residue zero and all forced starts and gaps leave a path problem on one period. A step must pass the seam test on every occurrence of that step. A separate check extends the known bit sequence from its first forced block around one cycle. The minimum period is **81 clocks**, with 1,964 paths across 160 projections. No pattern repeats twice in full in 136 clocks.
* Without periodicity, at least **five distinct nominal lengths** are necessary. One five-length menu suffices for 12,679,415,789,950 clipped paths. The two methods retain inclusion-minimal length sets from each end or directly enumerate allowed length menus. Both allow the final nominal length to extend past the panel. [rhythm.json](../../results/work/W800/rhythm.json) includes 298 exhaustive tiny comparisons. The passing relabelling needs period 68 or at least six lengths, optimizing separately.

### Follow-ups 2, 4 and 13–16 — why the pass fails for simultaneous copies

Let D and E take slots to cards just before two copies. Reading the same slot gives cards related by E ∘ D⁻¹. After a common slot move U, the relation becomes (E ∘ U) ∘ (D ∘ U)⁻¹, which equals E ∘ D⁻¹. This holds along an uninterrupted copy, including one shifted in time, when the same letters determine the same readers and moves. Identical plaintext positions are transitive. This adds 87 pairs to the supplied 246, making 333 pairs in 20 maximal runs. The earlier opening ties do not reach the shifted intervals.

**One added equality suffices.** Stretch 9 ties E4 c74 to W4 c77. Stretch 14 ties W4 c77 to E5 c75. Hence, if these are copies, E4 c74 and E5 c75 must also match as letters. That fills the one-column gap between stretches 11 and 12, requiring one map from E4 c61–89 to E5 c62–90.

Across **every** one of the 782 projections, E5 c66 and c76 repeat internally, but E4 c65 and c75 do not. In the other direction E4 c71 and c75 repeat, but E5 c72 and c76 do not. The implied E4 c69–89 / W4 c72–92 run also fails in every projection, at E4 c71,c75 versus W4 c74,c78. Requiring either entire extended run on top of the original 15 rejects even all copy-only paths. The [certificate](../../results/work/W800/certificate.json) gives window-indexed chains and comparisons. Two direct traversals of all 20 runs independently reject all 12 cells, even ignoring every internal predecessor. Slot-equality propagation and an independent closure of all pairwise relations agree. No universal double-prevention premise is needed here.

**Four supplied stretches suffice.** [four.py](../../scripts/work/W800/four.py) is a standalone check, without the other work scripts. Use 4, 9, 11 and 14 in the table. The last three imply E4 c69–89 / W4 c72–92 and E4 c61–89 / E5 c62–90. Every extra column has a two-link proof. Keep only raw c61–98 and allow all 16 possible starts of the first covering block. At the first contradiction the branch represents every suffix obtained by holding if the current length is below 16 or cutting if it has reached two. The independent count adds to **881,645,746 rejected projections per cell**. Across 12 cells it visits 524,828 partial histories. The checker verifies a crossed block boundary on at least one side of every rejecting pair and groups all 10,579,748,952 rejected declarations by first failed run and crossed sides. The latest failing clock varies from c87 to c98. See [four.json](../../results/work/W800/four.json).

The key restriction is timing shared across groups. Stretches 6–14 alone pass together, so all their 512 subsets pass. Add stretch 4, ignore bars, and 64 subsets reject. All 64 contain 9, 11 and 14. This proves inclusion-minimality in that ten-stretch set. Follow-up 19 below extends minimality to all 15 supplied stretches. With independent schedules, all E1/W1/E2 runs pass in each cell. The E3/E4/W4/E5 runs pass with all nine panels' bar checks at c1, I after either 82 or 83 draws. The two groups cannot use **one** common schedule. The remaining W2 and W3 bars alone pass in all cells. Tests of isolated groups that initially capped were checked via the smaller and larger tests and the remaining retries. Final decisions agree in [core_sets_events.json](../../results/work/W800/core_sets_events.json) and [core_sets_forward.json](../../results/work/W800/core_sets_forward.json).

### Follow-up 19 — two smallest contradictions

**Exactly two sets of four stretches suffice, and no three suffice.** Each of the three individual ties whose removal restores a schedule belongs to exactly one merged stretch. Any collection omitting stretch 9, 11 or 14 is therefore a subset of a known passing collection. The triple 9, 11, 14 itself passes. Testing all 12 possible fourth stretches gives only **1 or 4** as rejections. Positive cases were checked by fixed-path replay. Both negative cases also fail without bars. For 1, [four_alt.py](../../scripts/work/W800/four_alt.py) checks 6,037,977,668 projections per setting from c57 to c98. An assertion caught a stale W1 panel reference on the first attempt to check E1. The checker now derives the panels from the runs. I reran both certificates.

The wider classification is **partial**. In the 32,768-subset menu, the two 300-CPU-second runs reached 29,107 and 29,156 passes respectively and 3,404 rejections each. Taking only the fully verified extreme sets common to both runs, then adding independent suffix-first checks with a 150-second limit, proves **29,156 passes and 3,419 rejections, with 193 UNKNOWN**. The declarations were counted again by ordinary set inclusion in `check.py`. The two four-stretch proofs and global minimum do not depend on resolving the remaining subsets. Further enumeration would refine the optional count only. The 32-second supplementary null slices also capped. No null rate is inferred from these partial subsets. [Individual cap records](../../results/work/W800/lattice_forward.json) and [conservative bounds](../../results/work/W800/finish_sets.json) are separate.

### Follow-ups 5, 6, 9, 11 and 12 — how much the stronger result depends on

The table gives the exact maximum-length thresholds with minimum two. The first simultaneous pass needs a maximum of **31**, at 9 draws, c3, I. Allowing single-clock steps while keeping the maximum 16 gives zero simultaneous passes on the eyes. After the unit-step retries, only 12 of the 96 relabelled cells lacked two complete decisions. All 12 fail the shorter late-run check in both implementations. One other relabelled cell passed the unit-step test.

Removing one of the 246 direct ties at a time, then recomputing transitive equality, restores compatibility in only **three** cases. These are E4 c71 / E5 c72, E4 c74 / W4 c77, and W4 c77 / E5 c75. All use the original surviving cell. Dropping every incident link at one position succeeds at 15 of 278 positions, E4 c71–78, W4 c77 and E5 c71–76. W4 c77 also permits 9 draws, c1, W. These tests are summarized in [report.json](../../results/work/W800/report.json). The two deletion menus give 232 distinct sets of consecutive-run checks including the original. A deletion can be undone by another path of ties.

At a boundary, join two (boundary, card) entries if the cards must occupy the same slot. Equal reads force a join. Apply each join forward through equal moves and backward through their inverses. A component containing two cards from one boundary is impossible. Under universal double prevention also forbid any component that joins a read to the card just emitted at a preceding clock, in its **post-move** slot. A complete equality check on the whole deck would need more than these implications. We used only c33–104. A prefix, suffix or unknown reuse of a letter can add constraints.

The direct per-projection check hit its time slices after 9 of 16 eye cases and 5 of 44 relabelled cases. Grouping by local equality patterns completed all 16 eye cases. Each tied move connects two boundaries. Within each connected interval, the equations are unchanged under a common renaming of its cards, including the preceding card at the first boundary and any reader at the last. Between intervals no move is constrained. All 34,571 projected cases counted with repetition across deletion groups pass both extra checks, covering 2,637 local patterns. This demonstrates sensitivity to a single break. It does not show which tie, if any, is wrong.

### Follow-ups 7, 10 and 17 — generator choices

With the original lengths and zero delay, the three additional consumption rules all give **zero** paths under the 15 maps and internal bars. These were 82 draws only on a block change (including the first block), 83 draws at every clock including a singleton, or 83 draws only on a block change. Both traversals count all 36 added cells per packet. The 16 controls also have zero paths. The original 82 draws every clock is the only one of these four conventions with a separate-map pass on the eyes.

The W783 delay extension uses the original 82 draws every clock and the **simultaneous** copy requirements. The two frames and three deal offsets give 49,152 declarations over 4,096 delays. Removing the bars leaves 4,334 absolute draw offsets from −237 to 4,096 on the raw c axis, each with two directions. A negative offset is only a change of origin. All actual draw indices are positive on the copied region. Of the 8,668 cases, 23 pass the eleven late runs and **zero** pass all twenty. Both routes agree for every case. The eight relabellings have 0,1,1,3,1,2,0,1 copy survivors respectively and 0,0,6,12,6,6,0,0 legal declarations after restoring all aliases and bars. All eight new heads reproduce the eye rejection. The time pilot allowed the full menu on all controls.

[Both](../../results/work/W800/wide_events.json) [traversals](../../results/work/W800/wide_forward.json) agree for all 6,291,456 declarations at delays 0–524,287 and on every chunk digest. Of the 1,049,052 distinct offset/direction pairs, 2,193 pass the eleven late runs and 113 pass all twenty. Restoring each actual stop, frame, delay and initial bar leaves **358 legal declarations**, counting aliases. All are outside the 4,096-delay menu. This prevents extending the matched-start rejection to arbitrary delays. The separate 2,048-delay band at the upper end gives no legal eyes or new-head setting, and six declarations on one of the eight relabelled packets. The smaller control band gives no wide-menu probability.

For Follow-up 18 the first positive chunk has ten passing declarations. Each method took a physical witness per declaration, verified the whole panel set including the unchanged frame and applied the slot checks on all observed boundaries. Equal opening histories force equal decks from reset to each branch, so the common predecessor can be checked against every branch read directly. There is a gap of untied actions before the shifted ties. They form a separate system of slot implications. Both sets of ten representatives passed all checks, as did the 30 passing short-delay relabelled declarations per method. This leaves compatibility only. The opening controls used four additional bilingual examples.

### Controls and Follow-up 3

[controls.json](../../results/work/W800/controls.json) records the seeds' identifying arguments and results. Random streams are Python Random seeded by strings beginning with `800/`, followed by the arm and its slash-separated arguments. Practice texts use the complete local `data/reference_texts/kalevala_english_pg5186.txt` and `kalevala_finnish_pg7000.txt`, NFC uppercase, A–Z with ÅÄÖ added for Finnish and runs of nonletters changed to single spaces. W783 packet imposes the ties and opening differences. W767 NC100 uses one shared slot move per letter, applying it after the read.

* All 48 practice packets pass at their supplied timings, confirmed by tracking card positions and reprinting the complete panels. Two keys were redrawn at the initial bar. Every packet cuts both W1 c36–52 and W4 c79–98, where stretches overlap. Each cuts 12–15 stretches in all. There are 63 printed doubles on 32 packets. The wrong direction at the same boundaries fails 8–14 stretches every time.
* Tiny tests exhaust 17,736 paths on 624 cases. Of these cases, 282 admit no path, 251 admit some but not all and 91 admit all. Additional controls cover 177,204 paths on 468 small cases and 8,576 paths on 384 cases including variable consumption. The slot check admits all 209,952 tiny legal constructions and all 12,096 universally safe ones. A second 6,561 output pairs give 5,778 run conflicts, 351 failures of the stronger no-double assumption and 432 remaining pairs.
* All 48 long or unit-step practice truths, both 48-packet delay cohorts and all 144 additional consumption truths pass. All 144 wrong orientations in the last cohort fail 8–20 of the expanded runs. The long or unit cohort has no first-bar redraws. Each other additional cohort has one.
* Unshuffled identity passes the maps in every packet by construction. The eyes pass its internal checks, too. One head control violates the identity initial bar in two declarations. In the actual masked menu the eight new heads have the same first-bar decisions as the eyes and all pass the same variable cell. The eight relabellings give no constant passes. Only labels0 passes the variable screen, at 9 draws, c3, W with 280,042,181,564,328 paths and 1,220 projections. All 1,220 fail the added E4/E5 run. Two relabelled cells across the entire menu have a forbidden first read. No relabelling passes the simultaneous test at zero delay.
* Against 4,095 further common relabellings, 124 have a pass anywhere in the 12 cells, each in exactly one cell. The largest passing fraction among the 12 eye settings is 3.1461 × 10⁻¹⁴. Twenty-one controls reach or exceed it. The inclusive ranks are 125/4096 and 22/4096, or 0.06104 and 0.01074 after multiplying by two. The first 32 whole menus agree independently. This is a label-assignment diagnostic on selected copies. The count statistic was motivated by the pass, and the pass itself contradicts simultaneous copies. These ranks supply no independent cipher evidence.

A shared permutation preserves equality at the same clock, so the first return to four matches has exactly the same location before and after masking on all 16,000 paired edits. There were 200 first-bar redraws. Each entry gives median X₄ and count ≤4 among 2,000, in order of edit length. Values beyond 40 are censored. There was one such case, English k=4.

| Practice text | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| English | 1 / 1900 | 2 / 1604 | 3 / 1282 | 5 / 952 |
| Finnish | 1 / 1873 | 2 / 1585 | 3 / 1296 | 5 / 948 |

### Cost and verification

Times are measured CPU seconds except where stated. The complete constant menu took 5.70 seconds, including the 16 controls. Main decision wall times were 22.66 s reverse and 0.52 s forward, with 1.19 and 0.026 CPU seconds respectively spent inside the eye searches. Full counting including controls took 29.27 and 2.46 seconds. The final standalone proofs took 2.23 and 10.28 seconds. The table gives selected additional costs. The two forward routes are named by their scripts.

| Stage, including controls unless specified | events | forward |
|---|---:|---:|
| Width thresholds and first unit slices | 49.39 | 58.36 |
| Unit retries | 75.60 | 113.19 |
| Single-break menu | 129.23 | 173.82 |
| W783 delays | 43.63 | 49.85 |
| Alternative draw consumption | 6.61 | 6.65 |
| Separate groups | 15.40 | 18.88 |
| Added stretch 4 and group checks | 13.12 | 15.31 |

The fresh relabelling comparison took 127.50 s forward and 44.41 s for the 32-packet reverse audit. Direct slot classification used 180.02 s on eyes and 100.02 on controls, with a timer check at expiry. Grouping by local equality patterns took 61.37 and 300.04 seconds. The two compiled slot checks finished the remaining 19 null cases plus a repeated overlap case in 23.00 seconds. In all, 83,984 projected cases on the relabellings pass, grouped into 21,771 local patterns. The original cap records remain separate. No main-scope case is unresolved.

The wide comparisons took 632.25 and 678.38 CPU seconds on the eyes, plus 27.39 and 28.66 for the matched upper band including the eyes. Follow-up 18 took another 9.18 and 10.83 seconds on the eye chunk. The optional full subset searches used another 300 CPU seconds per forward route on eyes and 32 each on nulls. The suffix-first continuation used 150 seconds. The cumulative costs fit within the 1,500 eye and 600 null CPU seconds per route.

The final build and `check.py` cross-check passed. The [check receipt](../../results/work/W800/checked.json) pins the other 48 result files. All 49 files together use 568,499 bytes and the largest uses 75,035 bytes. The staged-budget script had no staged files to inspect, so I also checked these actual file sizes directly.

## Limits

The fixed screen only demands 15 separate internal maps. It cannot certify common letters or actual letter moves. The stronger rejection requires the tied positions to be exact simultaneous plaintext copies, with the same slot reads and moves at corresponding positions. This holds under the stated letter rule. It need not hold for time-dependent readers, interrupted copies, or a move depending on other state. Allowing different boundaries in different groups also evades the proof. A successful timing only makes the comparisons consistent. The main question and the minimum-size contradiction are settled under their respective assumptions. The optional count of larger rejecting subsets remains bounded. There is no selected literal text to read, no fitted key, no gate credit and no fresh holdout.

## Next

1. Allow readers to alternate between two tables on odd and even clocks while keeping letter moves fixed. Derive which copy comparisons remain valid across odd offsets before testing schedules. Estimated cost 45–60 minutes.

WORK_SUMMARY id=W800 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=59
