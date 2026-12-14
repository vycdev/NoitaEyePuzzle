# W785 — Do copied passages break at the observed boundaries? (Codex worker, GPT-6, 2026-12-14 22:45:53–23:44:43 UTC)

## Result
**UNCLEAR.** The eyes have 18 long matches on 12 shifted diagonals. Three diagonals have substantial overlap and up to four matches cover one aligned pair.  
All 18 windows pass separately. Their merged runs on E4/W4 +3, E4/E5 +1 and W4/E5 −2 contradict simultaneous exact copying under the tested slot actions.  
The published repair passes the run checks. None of its 8,000 primary reference packets reached 12 diagonals. Each of the four repair tests rejected 0 of 300 checks without planted shifted copies, short of the required 240.  
Denser alternatives chosen on these eyes can reproduce the totals. Among 162 close practice matches, only 10 reproduced the overlaps and peak in the specified locations.  
No text was decoded. The result does not exclude near-class decks with other sources or identify the actual boundaries.

## Test as fixed before running

Fixed before computing the W785 scan, union witnesses or simulations. All nine panels and the published passage selections are exposed. The repair was chosen on these eyes. The test compares conditional source predictions. It does not fit a key, propose letters, decode text or qualify for the owner gate.

**Overlap with earlier work.** Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for isomorphs, passage atlas, overlapping copies, injectivity, WINDOWIMPLY and SCHEDPRICE found the October 24 precision audit and the earlier trim studies. The former used a different framing and identical-label filter, and measured the precision of inferred copies. Step 2013 in `notes/WINDOWIMPLY_20261128.md` identifies conflicts after trimming four positions on each end, then repairs the windows. W726 used overlapping ties for history bounds. W766 tested the same-clock returns. W773 S5 and its stricter follow-up score fixed atlas positions. Here we audit the **original** unions, then rediscover the windows on the entire body of each draw. We use the three counts in the W785 queue, with no atlas cut in that scan.

**Inputs and controls.** Use batch 50 and 46 conventions, natural E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Compare `data/derived/messages.json` to base-five digits in `data/derived/trigrams.csv`, replay the descending rounded deal from 234899046 against `results/work/W671/deck.json`, check the states after 9, 82 and 83 calls, c0 against slots 74–82, 66,5 and the opening tree. Keep c0 external. Use W773 and W767 with their W679, W721, W758F and W766 dependencies. Use both complete `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt` books normalized to EN27 and FI30 (NFC, uppercase, runs of other characters to one space, trim, space last). Only W785 script, note, result and generated paths are written.

* Expand `results/eye_passage_context_atlas_20261029/ATLAS.json` and the trim windows and edges in `results/schedprice_2027_20261128/TIES.json`. Add one to body coordinates for raw c. Group positions by panel pair and signed offset (second minus first), merging contiguous cells, never bridging a gap. For every run, check forward and inverse assignments, record contradictions and independently compare every pair of equalities. Check individual windows too. Under a fixed read slot and slot permutation per letter, equal consecutive letters across panels keep one permutation of card labels throughout the run. A conflict excludes that simultaneous copy premise regardless of key. It need not exclude any individual span or a source with edits.
* Scan every unordered pair of different panels from c1, both signs of every nonzero shift. A hit is an inclusion-maximal contiguous window on that diagonal with a bijection of observed glyphs, length ≥25, length minus distinct glyphs ≥3 and ≥1 unequal aligned pair. Count H = diagonals with any hit, O = diagonals with a pair of different hits overlapping in ≥12 cells, M = greatest number of hits covering the same aligned pair of positions, zero for no hits. Compare full interval lists from a sliding scan and exhaustive extension from every possible start on eyes and the first 50 reference packets in **each** cell, including N3. Also test small constructed cases, and require the same geometry on eight global body relabellings and eight random deck heads preserving the nine dealt cards. These are invariance checks only.
* Use W773's opening tree, fork edits (lengths 1–4, 1–4, 1–4, 1), required partings, excerpt assignment and retries. P adds all atlas links, R replaces just those with the 246 repaired edges, N omits just those. Check all 64 length settings per source against every required difference including edit endpoints **before** drawing. Verify the resulting links and differences. Use W767 NC50 and NC100, one fresh key per packet, same D reset per panel, verify no doubles. Independent physical replay on the first 50 of each reference. These are existing encoders. N3 uses W773's random no-double labels with the opening and fork masks. Use Python Random with separate streams seeded by 785 and arm. Run controls before scoring the eyes.
* Menu of 3 sources × 2 activities × 2 languages plus N3. For each draw 2,000 reference and 300 separate check packets. Per statistic use inclusive two-sided plus-one tails, p = min(1, 2(1 + min(count ≤ observed, count ≥ observed))/2001). Per reference reject when min(1, 3 min p) ≤ .01. This means a smaller tail count ≤2. No pooling or picking a best language. Compare every reference with all check groups, including the 300 fresh independent N packets of the same language and activity. Require ≤6/300 false rejections per own reference. A failed check leaves its scope unknown. A source fails only on checked rejection in all four cells. NOTHING for R requires those four rejections and each R reference rejecting ≥240/300 matched N checks. Otherwise UNCLEAR. N3 is an additional baseline. The deterministic copy test stays separate. No significance claim from selecting across sources or from reusing these same eyes.

### Follow-up 1 — do indirect links fill a gap?

Fixed after the direct run audit and before inspecting indirect ties. For each of the 64 edit settings and P, R, N, close all source letter equalities, including the opening and fork constraints. For every extra implied nonzero cross-panel pair, test the maximal consecutive forced runs for the same bijection requirement, including positions outside the listed atlas edges. Separately reproduce the step 2013 check on the twelve repaired sets even when disconnected, reporting gaps, without assuming that a change across a gap must preserve the map. A real contradiction must be within a contiguous forced run. Check closure both by graph traversal and W773 components. Report how many removed pairs are still forced. No alteration to the simulation verdict.

### Follow-up 2 — check every classification by a different search

Before the eye scan, fix an independent replay on every stored packet, including the eyes. Seed by the exact equality patterns of **every** length-25 substring, group matches across panels and extend to both ends with direct dictionaries. For completeness use each seed as a potential left endpoint, extend right first and reject if also extendible one to the left. Compare every interval and its repeat count, count common cells explicitly, then reproduce all tails and rejections by direct counting without bisection. No replacement reference or decision change.

### Follow-up 3 — how many copied cells actually have to change?

The fixed rule cannot distinguish R from N in the required direction. P gets the three totals but its literal links contradict the eyes. To test the gap between P and R, minimize removed **distinct original aligned pairs** (unit cost each, no endpoint constraint). Keep W773 opening and edit links. Enforce the necessary condition that every forced contiguous shifted run have a bijection. A cut must separate the panels at some cell between each pair of conflicting positions, inclusive, even when there are alternate paths of equalities. Enumerate all minimum cuts by connected component choices and bit masks of covered conflicts. Independently search by first uncovered conflict and local disconnections. Verify all optima by explicitly recomputing the forced runs. Check all 64 edit settings or prove that their differing components cannot affect the answer. Count how many optima still require dropping a complete atlas window as an unbroken copy and whether the repaired 246 can all be kept. Also compute a second optimum under the stronger constraint that each original window must retain one nonempty contiguous interval of its own positions, allowing other windows to fill its omissions. For this variant, charge the loss from the union of retained intervals. This is a geometric lower bound on edits, no inference of text or proof of a deck.

### Follow-up 4 — keep the entire repair, then test the gaps

All nine minimum four-pair deletions sacrifice at least one R edge. Repeat the exact minimum with the 246 R edges mandatory and P as the allowed pool. Next require each individual gap of one removed alignment, between consecutive forced runs on the same pair and offset, to permit the two observed partial relabellings to differ by at most two arbitrary swaps. Under NC a single change of letter cancels the shared shuffle and leaves at most two transpositions of labels. Also require the emitted pair at that gap to be consistent with **different** letters if restoring equality there would violate the forced-run condition. For one deleted direct bridge in a minimum cut, restoring equality restores the edge, so it must differ. Apply to both sets of minimizers. Test every such gap with an exhaustive finite check of the relative maps up to two swaps, independent constructive or combinatorial replay, tiny exhaustive permutation controls and true NC copies around one change. Report transposition constraints only as necessary conditions. No key fitting and no revision of the fixed verdict.

### Follow-up 5 — minimum loss with one-letter gap constraints

The six-deletion R-preserving optima all fail the two-swap test. Determine the first R-preserving size that passes the following **necessary** tests. Search all irredundant deletions (omitted pairs remain disconnected) in the original late component by increasing cost, keeping all other links. A failed adjacent-run test can be resolved only by breaking at least one of its neighboring equalities or by a change at the gap itself. Branch on every component cut that breaks such a run and check all earlier conflicts too. Include induced diagonals. At a gap force different letters if identifying the endpoints would reconnect a deleted link. Independently enumerate local partitions up to the claimed bound, checking all terminal cases again using the alternate support test. Cap at 120 seconds per route or cost 10. Capping leaves that bound unknown. Check the same local tests on R alone, allowing all missing positions to be either equal or unequal. These are geometric constraints, without any guarantee of compatibility of different maps or of a full key.

### Follow-up 6 — do the overlaps line up across three panels?

The observed overlaps are on the three sides of one aligned panel triple. Count this as one exploratory prediction chosen after viewing the eyes. Define T as the maximum number of consecutive columns of an aligned triple of different panels on which **each** of the three aligned pairs lies under at least two hits. All three offsets must be nonzero and consistent. Take the maximum over every triple, location and shift including both directions, with zero if none. No requirement about which panels, clocks or glyphs. Compare an interval implementation and literal cell enumeration. Use the same scanner and test on P, R, N and on the two denser copy alternatives below. Use the original N3 baseline for context.

* U selects uniformly one of the two four-deletion masks that pass the local tests. V selects uniformly one of the six eight-deletion masks retaining R that pass those tests. Keep all other P pairs. Require each omitted pair to have different letters. Hold the selected mask fixed and redraw the whole W773 source until that condition holds, at most 500 proposals, then report unknown on failure. Check all component settings before sampling. All other generator choices as above. Treat U and V as stress tests derived from these same eyes, even if a stronger necessity test subsequently eliminates some masks.
* For each of five sources × two activities × two languages, draw 10,000 fresh packets and 1,000 fresh checks from separate streams. This gives five times the earlier tail resolution. Report the same three-count test on U and V with separation including matched N, and the four-count test on all five with Bonferroni factor 4, two-sided inclusive plus-one tails at .01. Require own rejections ≤20/1,000. Report the observed upper tail of T and the frequency of all four counts simultaneously at least as large as on the eyes as a description only. No post-selection significance claim or alteration of the fixed verdict. Recheck all intervals by the independent length-25 index, all counts by direct cells and physical encoding on 50 reference packets per cell. Record the locations of overlap relative to true differences in the simulated letters. No claims of independent validation of a source selected on these eyes.

### Follow-up 7 — can the card pair at a required break recur?

An inspection of the R gap conflicts suggests a sharper test. If R forces unequal letters at E4 c90 and E5 c91, and the same two glyphs are printed again during the immediately following copy, the two letters must leave the cards just printed in **the same slot** after the action. Verify the premise by matching every necessary gap and its later copies directly, independently replay from trigrams, and check all R, U and V gaps. Report deterministic consequences separately. Bound the exact probability of coincident slots for a given differing pair under W767 conditional sampling for both languages and both activities. Derive it by counting eligible swaps, check independently by explicit enumeration and physical replay, and contrast with a key conditioned to have distinct slots after the read. Also bound the chance anywhere in a single key over all letter pairs. Test on simulated single changes through four shared letters, including deliberately forced slot coincidences. This check is selected on the eyes. Report conditional probabilities, no adjustment to the three-count verdict or claim of a calibrated discovery.

**Follow-up 7 refinement before counting.** Also count the stronger event forced by the changes of both 26 and 78 on E4. If the arrows have four different endpoints on E5, exactly two disjoint swaps are required. Quantify the chance that one swap connects the two letters' outgoing positions and the other is disjoint. Use a union bound over the alphabet separately, without treating it as a menu-adjusted eye p-value.

### Follow-up 8 — can both changed arrows actually appear in the short return?

Given the two disjoint swaps and equal slots from Follow-up 7, one swap links the two outgoing sites and the other has two unrelated sites. On the first five shared letters after the R gap, the common slot left by the two emitted cards must be read again and one of the unrelated sites must also be read. Otherwise the two observed disjoint changes cannot both be visible. Test this necessary event **anywhere in those five letters**, allowing any order, plus the narrower observed third/fourth order as a diagnostic. Check the derivation by direct physical gathers.

Use the W767 key prior conditional on the two disjoint swaps and common slot, testing every equality pattern of five suffix letters relative to the distinct two starting letters, including repetitions of those letters. Fix reader slots by permutation symmetry, flip a fair coin for which active letter links the two outgoing sites, choose the second swap uniformly off them, and sample the other letter moves as in W767. Draw 1,000,000 conditional keys per language/activity, sharing draws across patterns. Multiply the worst conditional frequency and its simultaneous one-sided 99% Clopper–Pearson upper limit (Bonferroni over all four cells and suffix patterns for the any-order event) by the exact prior probability from Follow-up 7. Check physical returns and both support sets for all patterns on the first 10 keys/cell, and compare the bound calculation by two routes. These are probabilities of necessary conditions at this **fixed R gap**, for text independent of the key. They do not account for choosing this repair or this question on the eyes.

### Follow-up 9 — what if we looked for such a break everywhere?

The fixed-gap probability assumes the retained alignments really are copies. To see the cost of choosing the location and inferring copies, rescan each whole packet in the original 13 groups (references and fresh checks separately), with the eyes last. Every different panel pair, both orientations, all nonzero shifts and all possible single holes preceded by 29 aligned cells and followed by 5 are eligible. Require bijections on both sides, the hole pair repeated on the right, and two shared source labels changing to four distinct target labels between sides, including the source label at the hole. This uses exactly the local R lengths. Count packets with any such break and count distinct breaks (merge orientations). Also count breaks restricted to a hit diagonal from the original three-count rule. Use equality of repeated pair lags and independently scan starts with matching five-step return masks, comparing every listed break. Check the actual copied-letter premise on each planted break where text is available. Report upper-tail plus-one proportions by group. This sensitivity check neither replicates the historical repair algorithm nor pays for selecting these criteria. No change to the original decision.

### Follow-up 10 — are the reported endpoints the true copy boundaries?

On the original rescan, use the known simulated letters to check every hit. For P, R, N, count full letter matches in the detected span, endpoints exactly at a letter-match run boundary (both sides, also individually), and how many unmatched outer letters can be removed before the longest internal exact copy is reached. For each merged same-diagonal union count the minimum deletions needed for bijective **contiguous runs on that diagonal alone**, with and without stripping four pairs off each end of every hit before merging. This local cost ignores links to other diagonals. Use greedy interval stabbing over all conflict pairs, checked against an independent optimum by prefix dynamic programming. Compare the number of conflicting diagonals and total local cost to the eyes under the two trims (four descriptive upper plus-one tails, Bonferroni four within a reference). Also report actual false aligned pairs before and after the uniform trim, counting a shared pair once per diagonal, and how often the uniform trim gives a completely correct nonempty selection. Use the fixed 2,000 references and the 300 checks separately. This diagnoses the trim premise and makes no new model decision.

### Follow-up 11 — which repaired ties does the rare return depend on?

Test the sensitivity of the R diagnosis to false copy ties. For each of the 246 single-edge deletions and each unordered pair of deletions, keep all other R links. Close equalities again and check whether the same E4 c90/E5 c91 break still forces distinct letters and the repeated pair through +4. Check separately whether the two disjoint changes are still forced. Use contiguous implied cells only and verify with direct graph cuts as well as connected components. Give the shortest adjacent flanks that suffice and distinguish losing the witness from making a valid key. No statistical decision.

### Follow-up 12 — independent check of the conditional sampling law

Before this check, fix a replay using W767 itself on the full 83-card decks. Capture its shuffle choices, draw its ordinary key, and replace only the first two letters' moves with a draw conditional on coincident exits and disjoint swaps. Compare to the compiled sampler on each cell's worst any-order and worst observed-order suffix patterns, plus the single-letter repeats 00000 and 11111 and all-new 23456. Take 50,000 fresh keys per cell. Track the three relevant cards by inverse moves instead of composing gathers. Verify that every physical changed arrow agrees, and that each proportion overlaps its compiled counterpart's interval using exact binomial intervals with .01 Bonferroni over both routes, all 674 possible selected patterns, two events and four settings. Treat disagreement as a failed control of Follow-up 8. This does not select new settings or change the main decision.

### Follow-up 13 — would the four breaks be necessary in a packet from U?

U avoids the reprinted-pair condition. Its two masks each omit only four of 365 pairs. If four deletions really are necessary for the forced-run test, putting back **any one** of those four must produce a conflicting run after closing all links. Two omissions disconnect the same component in the same way, leaving three distinct restorations. Test the necessary event that all three restorations reveal a conflict, and only for those packets check whether any alternative set of up to three deletions could suffice. Also report the original H/O/M counts reaching all three observed thresholds among packets that need four.

Fix 4,096 independent W773 texts per mask and language with the same U rule. Use 256 independent keys per text and activity, allowing both languages and both activities. Choose reader names by symmetry, sample fresh W767 moves, and count within each text. Check the first key on 50 texts per cell by independent card replay. Test every restoration by two implementations on these controls and on every packet where all three restorations fail. For deciding cost ≥4, search component separations through cost three, independently checking the result by a second finite search. Report descriptive frequencies and how many independent texts supplied them. Shared texts mean the keys are not millions of independent text draws. Rerunning the deletion test allows different cuts but still uses the original atlas coordinates. The masks and comparison are selected on the eyes. No change to the fresh-scan decision.

### Follow-up 14 — does the four-deletion requirement survive rediscovery?

For each scan of the original 29,900 simulated packets, suppose its own detected hits are all copies. Form the union of their shifted pairs and close equalities, with no supplied text or opening ties. This tests the geometry induced by the detector alone. Count packets needing at least four distinct direct-pair deletions before every implied contiguous shifted run is bijective. Compare with the eyes by the same code. Report an upper plus-one tail per reference and the subset also reaching H, O and M. Test the cost threshold by independent graph searches through three deletions. Use the local disjoint-interval lower bound when it suffices. Limit the two searches to 300 seconds each in total and mark any remaining scope unknown. Check full-size positive controls by restricting each packet's candidate ties to actual equal letters. The eye cost was known before this exploratory control.

**Implementation note for Follow-up 13.** The first template alone sent 76/256 keys to the slow confirmation step. I stopped my initial Python per-key implementation before any complete cell. Keep all settings, seeds, sample sizes and checks unchanged. Move the two finite tests to compiled code. Compare the full implementation to the Python paths on controls before accepting the count. The incomplete attempt contributes no packets.

**Implementation note for Follow-up 14.** Simulated overlaps produced components with up to 87 vertices even in the first reference. I interrupted the initial Python local subset enumeration before the first full group. Charge 110 seconds against each 300-second search cap and allow only 190 further seconds per route. Use compiled path witnesses and a separate graph search under the same threshold.

**Correction before accepting Follow-up 13.** The independent compiled checks caught two errors in development. Skipping a redundant conflict interval must still update the last-seen positions. Also a cheap E4/W4 cut between c100 and the last edit can hit two intervals even when neither endpoint can (e.g. [67,101] and [101,105]). Retain every position c100 through that last edit. Recompute all cells with the original seeds and both corrected checks. Discard all counts from the interrupted versions.

### Follow-up 15 — a change in the map or just the mismatched glyph?

The restoration check can fail just because the glyph at the changed position conflicts with its earlier or later partner. In the same U draws, **exclude that position from the map** and check whether either adjacent copied flank contradicts the other. Count visible map changes across all three edits, and how often that also requires four deletions and reaches the three observed count thresholds. Check the criterion on both eye masks first, compare direct maps with a second implementation using conflicts between positions, and report only paired diagnostics. No new text or key draws and no regrading.

### Follow-up 16 — can isolated wrong glyphs alone explain the rediscovered breaks?

The gap tests condition on the presumed locations of edits. Remove this dependence in one final comparison. On each newly discovered diagonal merge the hit cells into contiguous runs. For each run find the fewest cells to discard to leave a single bijection on all remaining cells, even across holes. This is the length minus the weight of a maximum-weight matching of glyphs, weighted by occurrence counts. Check independently by branching on contradictory pairs of arrows. Subtract the minimum when the map may change after each discarded cell (Follow-up 10). Take B, the number of diagonals with a positive saving, and C, total cells saved. Zero on empty packets. This measures the cost of the same-map restriction. It cannot certify actual letter changes.

Use all original primary references and checks plus 2,000 new references and 300 new checks for each U and V setting from the same laws. Verify these new scans by the 25-cell pattern index. Report inclusive upper plus-one tails for B and C with Bonferroni two at .01, own rejection counts with the same 2% check and the descriptive frequency of reaching H, O, M, B and C simultaneously. These are exploratory checks for selection effects. No changes to the fixed primary decision.

### Verification of the original draws

Before this last verification, require a second implementation to reproduce each saved practice text, edit setting, panel retry count per stream and encoded glyph, including N3, from the original seeds and public inputs. Any mismatch requires investigation before relying on the affected comparison. This adds no statistical test.

### Follow-up 17 — do the 162 joint matches rediscover the supplied structure?

Before this final paired check, take all 162 U draws in Follow-up 15 with three flank changes, four necessary deletions on the supplied atlas and H/O/M at least as large as observed. Count distinct contributing text draws across both activities. On those packets alone, use the whole scan's own hits in the two Follow-up 14 searches. Count how often four deletions are still necessary, with 60 seconds per route and the remainder unknown. Separately count how many of the 12 atlas diagonals are detected and how many have a hit covering at least 25 cells of the original union. Require all 12 such hits, overlap ≥12 on each of the three original overlap diagonals, and M ≥4 on E4/E5 +1 for location agreement. Check by sets and intervals. These conditions are selected on the eyes. Report descriptive counts only, with no change in the main decision.

## What was run

Reproduce at the repository root with Python 3.9.6 on PATH and Apple Clang 21.0.0. The Python entry point here is `python3`. Its standard library suffices. `inputs.py` stages exact local input links and script copies in `generated/work_W785/src`. W721 supplies only its shuffle and deck functions, so the staging step omits its unrelated NumPy import and matrix routines. The build keeps its bulk files out of Git using a local ignore file inside that generated directory. No source file outside W785 was edited. Use assertions throughout.

```sh
sh scripts/work/W785/build.sh
D=scripts/work/W785
python3 -B "$D/inputs.py"
python3 -B "$D/experiment.py" generate
python3 -B "$D/experiment.py" compare
python3 -B "$D/closure.py"
python3 -B "$D/replay.py"
python3 -B "$D/surgery.py"
python3 -B "$D/gaps.py"
python3 -B "$D/extend.py"
python3 -B "$D/triangles.py" generate
python3 -B "$D/triangles.py" compare
python3 -B "$D/return_slot.py"
python3 -B "$D/conditional.py"
python3 -B "$D/selection.py"
python3 -B "$D/endpoints.py"
python3 -B "$D/sensitivity.py"
python3 -B "$D/conditional_replay.py"
python3 -B "$D/necessity.py"
python3 -B "$D/rare_replay.py"
python3 -B "$D/rediscover.py"
python3 -B "$D/validate.py"
python3 -B "$D/same_map.py"
python3 -B "$D/source_replay.py"
python3 -B "$D/location.py"
```

All result names below refer to `results/work/W785/`. Input hashes are in `geometry.json`, with original packet file sizes and hashes in `manifest.json`. The two books have 804,424 and 539,802 normalized characters. W773's links take priority over fresh excerpt letters in natural panel order. Edits are at W1 c25,33 and E5 c21,28. Require different endpoints, every initial parting and the later differences at E1/W1 c50 and E4/E5 c32. W773 retries a panel up to 50 times and the packet up to 200 times. NC50 activates letters independently with probability ½ and NC100 activates all. Both draw an injection of letters into read slots, a common shuffle taking those slots outside the read bank, and a single legal swap for each active letter.

Each primary reference and check stream uses Python Random with string `785:<source>-NC<activity>-<language>:<ref or check>` or `785:N3:<ref or check>`. Follow-up 6 inserts `triple:` immediately after `785:`. Other controls use the named streams in the scripts. The conditional calculation uses C++ mt19937_64 seeded by the first 64 bits drawn from `785:conditional:<alphabet size>:<activity>`. The bulk receipts in `triangles.json` and `conditional.json` record sizes and hashes. The 50 bulk output files checked by `validate.py` total 63,275,161 bytes. Timing is elapsed seconds for the indicated stage, including any contention. Some stages overlapped, with at most two heavy processes.

* Input audit, 192 initial component checks, 500 small random scans, eight examples and four edge checks. The main 29,900 packets took 134.13 s including controls, followed by 1.00 s to compare. W773 returned 103,567 panel retries across accepted packets. No failed packet or key was substituted by W785. N3 uses no letters or key.
* Using the same seeds, books, constraints and deck, `source_replay.py` rebuilt all 29,900 original draws in 10.58 s. It used graph components and per-panel trial assignments, sampled moves in terms of the slots where each card ends up, and generated N3 from the opening masks. All 27,600 practice texts, 29,900 glyph packets, edit lengths and retry totals agree exactly. See `source_replay.json`.
* Closure took 0.62 s. Independent replay of **all 183,847 simulated hits**, the eyes, 13 eye comparisons and the 13 × 13 check matrix took 5.97 s. Minimum cuts and gap checks took about 0.42, 0.99 and 4.26 s respectively.
* Slot counts and controls took 8.58 s. Conditional key simulation took 79.65 s. The location rescan, endpoint analysis and deletion sensitivity took 57.10, 17.08 and 11.81 s. Further timing is given with the results.

## Results

### Direct contradiction and independent scan

If two deck states are permutations A and B from slots to cards, their card map is B ∘ A⁻¹. A copied letter reads the same slot and updates both states by the same slot permutation U. Thus BU ∘ (AU)⁻¹ is still B ∘ A⁻¹. On a continuous copy **every occurrence of a given glyph must have exactly the same partner**, in both directions. The implication needs neither a common history nor knowledge of A and B. It does need matching slot actions across shifted copies.

All 18 published windows pass alone. Their 365 distinct aligned cells form 12 runs. Exactly the following three fail when merged. Positions here and below are raw c, ends inclusive. A witness lists the first panel's positions and their aligned glyph pairs.

| Panels, offset | First span | Second span | Atlas rows | Conflicting index pairs | Example |
|---|---|---|---|---:|---|
| E4/W4 +3 | 68–107 | 71–110 | P09–10 | 2 | c79 and c102 give 67→73 and 67→14 |
| E4/E5 +1 | 57–99 | 58–100 | P11–14 | 6 | c58 and c91 give 38→8 and 62→8 |
| W4/E5 −2 | 68–102 | 66–100 | P15–17 | 2 | c73 and c101 give 37→60 and 37→72 |

The other nine runs pass, including W4/E5 −1. `geometry.json` lists all ten conflict pairs. Forward/inverse maps, pairwise equality comparisons and W773's bijection predicate agree. R has 246 cells, **15 contiguous runs** on 12 diagonals, all passing. Even grouping disconnected pieces on each of the 12 diagonals gives no conflict. E4/W4 +3 skips c90, E4/E5 +1 skips c74 and c90. A gap can change the map.

**Follow-up 1.** Across all settings, closing the equalities restores 21 of the 119 removed pairs, including c74 on E4/E5 via W4. R then forces 338–343 shifted pairs including links outside the original list. All forced runs pass. P forces 477–486, extending E4/W4 to c65–107 and leaving the same three faulty diagonals, now with 14 conflicts. N forces no shifted pairs. Graph traversal and W773 agree for all settings. See `closure.json`.

**Main scan and Follow-up 2.** There are 8,144 nonzero diagonals across 36 panel pairs. 6,416 can fit 25 cells. At a new cell, unequal distances to the previous instances of its two glyphs force the left edge past the more recent predecessor if still present. Emit the previous interval before that move or at the end. This gives right- and left-maximal intervals. `scan.cpp` also extends every eligible start with two maps, checking the predecessor explicitly. This agrees on all 650 designated reference packets and the eyes. Independently, `seed.cpp` and `replay.py` recover all intervals by grouping equal 25-cell patterns. Every maximal hit starts with such a pattern. All six fields, the aligned-cell counts and rejection decisions agree. Eight body relabellings and eight shuffled deck heads preserve the result. The fixed scan does not consult the deck. For each changed head the induced card relabelling was also tested. Independent card tracking reproduced all 600 designated NC packets. See `replay.json`.

The fresh scan recovered exactly the 18 atlas intervals. **H = 12, O = 3, M = 4**. E4/E5 +1 has all four hits over E4 c72–89. The two E4/W4 hits overlap for 20 positions and the three W4/E5 −2 hits all cover W4 c75–100. These are familiar published features, with no holdout.

### Fixed statistical decision

The three upper counts are inclusive counts at or above the observed H, O and M out of 2,000. The adjusted p uses both tails. The last three columns are numbers rejected out of 300 **independent checks of each source**, holding language and activity fixed. Diagonal entries are the own checks. Full histograms, both tails and cross-setting comparisons are in `controls.json` and `decision.json`.

| Reference | Language, activity % | Max H | Upper H / O / M | Adjusted p | Reject P | Reject R | Reject N |
|---|---|---:|---|---:|---:|---:|---:|
| P | EN 50 | 18 | 934 / 1231 / 254 | 0.764618 | 0 | 47 | 300 |
| R | EN 50 | 10 | 0 / 186 / 59 | 0.002999 | 198 | 0 | 0 |
| N | EN 50 | 3 | 0 / 0 / 0 | 0.002999 | 300 | 256 | 0 |
| P | EN 100 | 18 | 967 / 1274 / 260 | 0.782609 | 2 | 116 | 300 |
| R | EN 100 | 10 | 0 / 154 / 50 | 0.002999 | 187 | 4 | 0 |
| N | EN 100 | 2 | 0 / 0 / 1 | 0.002999 | 300 | 251 | 0 |
| P | FI 50 | 18 | 968 / 1264 / 292 | 0.878561 | 0 | 57 | 298 |
| R | FI 50 | 10 | 0 / 170 / 41 | 0.002999 | 201 | 2 | 0 |
| N | FI 50 | 9 | 0 / 0 / 0 | 0.002999 | 300 | 191 | 0 |
| P | FI 100 | 18 | 948 / 1245 / 253 | 0.761619 | 2 | 126 | 300 |
| R | FI 100 | 11 | 0 / 163 / 55 | 0.002999 | 189 | 0 | 0 |
| N | FI 100 | 4 | 0 / 0 / 0 | 0.002999 | 300 | 190 | 1 |

N3 had 1,990 zero-hit references, maximum H = 1, upper counts 0 / 0 / 0, adjusted p = 6/2001 and 0/300 own rejections. All 13 own checks pass. Both R and N reject the eyes in every cell. R's problem is the number of diagonals. Its O and M upper counts alone would not reject. **Every R reference rejects 0/300 matched N checks**, well short of 240. Even H = 0 occurs 12–14 times per R reference, above the critical count of 2. The discrete low tail cannot identify an ordinary N packet. The required verdict is **UNCLEAR**. Separately, P reproduces the summary counts while contradicting the observed positions under its literal copy premise.

### Follow-ups 3–5 — how little could be changed?

A conflict at positions i and j means **some** letter pair in the closed interval i through j must differ. Deleting a direct link does nothing if the rest still connects its endpoints. In the full graph the 14 relevant intervals touch 204 links spread over 46 components. The same components and conflicts occur for every opening edit setting. Removing links can split a run but cannot introduce a new equality. Thus breaking all 14 intervals is necessary and sufficient for this particular run test.

For each component, `surgery.py` tries subsets of its edges, keeping the cheapest total for each set of broken intervals. A second search takes the shortest uncovered interval and tries all bipartitions separating one of its pairs. Every successful deletion must include one such cut. All returned minima pass a fresh closure. To test endpoint trimming, extend a row's retained span as far as possible within its own undeleted cells. This cannot lose coverage. Try each such maximal piece for each row and require exactly the undeleted union.

| Required links | Minimum lost for bijections | Masks at minimum | Pass separate one-change checks at that minimum |
|---|---:|---:|---:|
| None beyond opening model | 4 | 9 | 2 |
| Keep all 246 in R | 6 | 3 | 0 |

All nine least-cost cuts interrupt six or seven whole windows. Three allow one nonempty contiguous piece per original row, still costing just four distinct pairs. None keep all of R. The two passing four-pair alternatives U both drop E4/E5 c67→68 and c71→72, and W4/E5 c74→72. They differ in dropping E4/W4 c101→104 or c102→105. These arrows are **positions**. See `surgery.json`.

For the stronger check, W767's gather permutation is S ∘ Tₓ, with Tₓ either identity or one swap. At a single difference of letters a and b, the relative card map changes by a conjugate of Tᵦ ∘ Tₐ⁻¹, of length at most two swaps. For partial maps F before and G after, a shared source x requires the change to send F(x) to G(x). Other known F images must avoid G's known images. The changed letter's emission cannot follow the old map because read slots are distinct. These constraints test whether the two partial maps separately admit that local transition, allowing unobserved values to be completed freely. They do not impose the full NC key.

`gaps.py` first fixes a violated image with one swap, then checks whether one more suffices. The independent enumeration on source labels tries identity, single swaps, three-cycles and pairs of disjoint swaps. Both agree with exhaustive full permutations on 324 small cases, plus a four-cycle negative. All 400 NC single-change controls pass. For example, the E4/W4 c100→103 deletion would require a change even though the pair 26→21 is already established on its left. Other masks fail by needing too many changes. See `gaps.json`.

R itself passes these local tests. Across E3 c81/E4 c90 and E4 c90/W4 c93, the maps can simply continue. Across E4 c90/E5 c91, two swaps are needed. With R mandatory, all three six-deletion candidates fail. `extend.py` found **six eight-deletion alternatives V**. The first search visited 10,419 partial deletions up to cost ten, tightening the bound on finding better solutions. The second enumerated partitions of each component, testing all 3, 66 and 699 candidates at costs 6, 7 and 8 that already passed the run test. No cap was reached. The six passing alternatives keep 357 of 365 pairs. They all drop the three links separating E4 c90 from its companions, the E4/W4 c102→105 link, one of three earlier E4/E5 pairs and one of two groups of three links separating E5 later. Full lists and neighboring lengths are in `extend.json`. These counts concern the local tests only.

### Follow-up 6 — aligned triples and denser sources

The eyes give **T = 17**, over E4 c82–98, W4 c85–101 and E5 c83–99. At every column each of the three aligned pairs lies under at least two hits. Interval intersections and individual cell counts agree. On 220,000 fresh packets, both interval finders and both peak counts agree. Generation took 1,460.30 s, with a further 0.7 s to summarize. See `triangles.json`.

Each entry below gives counts per 10,000 references in order EN50 / EN100 / FI50 / FI100. The last column requires H ≥ 12, O ≥ 3, M ≥ 4 and T ≥ 17 together.

| Source | T ≥ 17 | All four at least as large |
|---|---|---|
| P | 2850 / 2869 / 2830 / 2802 | 403 / 375 / 385 / 360 |
| R | 519 / 519 / 482 / 502 | 0 / 0 / 0 / 0 |
| N | 0 / 0 / 1 / 0 | 0 / 0 / 0 / 0 |
| U | 2270 / 2229 / 2208 / 2181 | 269 / 279 / 270 / 283 |
| V | 1868 / 1815 / 1962 / 1836 | 201 / 172 / 240 / 191 |

T was zero on all 2,000 N3 references. Across the 20 new cells, own errors were at most 6/1,000 for three counts and 5/1,000 for four. Adjusted three-count p ranged from .5891 to .6209 on U and .5357 to .5946 on V. Both references rejected 987–997 of their 1,000 matched N checks under either test. Four-count adjusted p was .786–.828 on U, .714–.793 on V, 1 on P, .0008–.0032 on R and .0008 on N. All four R references again rejected **zero** matched N checks. In these larger R references, H alone reached 12 or more 3 / 0 / 1 / 1 times.

Among aligned cells under at least two hits, the two letters actually differed at 4.51% on P, 6.91% on R, 10.91% on N, 5.19% on U and 5.53% on V. Double coverage is compatible with a real copied core and occasional interruptions. Both dense alternatives fit the summary counts yet still have to explain the particular observed breaks.

### Follow-ups 7, 8, 11 and 12 — a local consequence of R

R links E4 c61–89 and c91–95 to E5 one cell later. c74→75 follows through W4 c77. Check the following entries directly in the base-five trigrams. They show why even **passing** the repaired run checks can be demanding.

| E4 c | 66 | 67 | 90 | 93 | 94 |
|---|---:|---:|---:|---:|---:|
| E4 glyph | 78 | 26 | 26 | 78 | 26 |
| E5 glyph at c+1 | 75 | 54 | 73 | 70 | 73 |

The old map would send 26 to 54. Consequently the E4 c90 and E5 c91 letters **must differ**. At +4, where the letters are stipulated equal, both panels print their own gap card again. All intervening slot moves are shared. Because slot permutations preserve inequality of positions, the two letters must leave the cards just printed in **the same slot** immediately after their different actions. Any rule that always gives different letters distinct slots after the read fails on this premise.

NC has a further restriction. In E5 card labels the change must send 54 to 73 and 75 to 70. This needs exactly two disjoint swaps, since the four endpoints are distinct. For read slots rₐ and rᵦ put u = S⁻¹(rₐ) and v = S⁻¹(rᵦ). The post-read slots are Tₐ(u) and Tᵦ(v). For disjoint swaps to make them equal, **one swap must be (u,v)**. The other avoids both sites. This prediction is independent of the two decks before the break.

For this calculation only, take alphabet size A, M = 83 − A and B = C(83,2) − A. Each active letter chooses uniformly from B swaps, excluding the A swaps of its outgoing site into a reader. For activation probability p put q = p/B. The chance of equal slots for a given different letter pair is 2q − Mq². Each slot stays at its own site with probability 1 − (M−1)q and takes any other non-reader site with probability q. For disjoint swaps and equal slots the probability is **2 C(81,2) q²**. Enumeration gives 6,480 ordered choices. It caught an earlier extra subtraction of A from C(81,2). Avoiding u and v already excludes every illegal partner on that second swap.

| A, activity % | Equal slots | Also disjoint | Upper bound anywhere in a key, disjoint | Largest conditional count / 10⁶ | 99% upper bound per fixed gap |
|---|---:|---:|---:|---:|---:|
| 27, 50 | .00029498 | .00014214 | .04990 | 5,869 | 8.84 × 10⁻⁷ |
| 27, 100 | .00058750 | .00056855 | .19957 | 5,755 | 3.47 × 10⁻⁶ |
| 30, 50 | .00029531 | .00014239 | .06195 | 6,031 | 9.10 × 10⁻⁷ |
| 30, 100 | .00058829 | .00056956 | .24777 | 5,878 | 3.55 × 10⁻⁶ |

The key-wide column is only the union bound C(A,2) times the disjoint probability. On 20,000 ordinary keys, none of 19,995 checked unequal-slot pairs printed both gap cards again in four common letters. The paired positive test produced 200 forced +4 returns. See `return.json`. Under U no required gap has the same reprint witness. V retains the R case.

The final column adds one more necessary condition. In coordinates just after the gap the first five equal letters must read the common slot again and also reach the support of the other swap. Without the second visit the 78 change cannot be seen. Test any order within five, allowing **all 674 equality patterns** of the suffix relative to letters a and b. Patterns share key draws. A permutation of slot names allows fixing the reader bank, and S⁻¹ has the same law as S because both must take readers outside the bank. `conditional.cpp` uses that symmetry. It checks all patterns on ten full physical deck pairs per cell. The largest any-order count in each column is converted to a simultaneous upper confidence bound for the simulation probability and multiplied by the exact disjoint probability. Binomial inversion by W767 and a 40-digit decimal recurrence agree to 10⁻¹⁰. Requiring the actual third and fourth steps gives at most 818/10⁶ conditional occurrences, descriptive only. See `conditional.json`.

The independent replay took 92.82 s. W767 supplied 200,000 fresh full keys with two moves replaced under the condition. I tracked slot positions through inverse moves and checked every step against physical deck reads. The 40 simultaneous interval comparisons agree, including both selected extremes per setting. See `conditional_replay.json`.

The result is sensitive to individual ties. Given the left run c67–89 and the right run c91–94, the equal-slot requirement already follows. Adding c66 forces the second swap. Removing **any one** of the five E4/E5 links starting at c67–71, E4 c74→W4 c77, or W4 c77→E5 c75 loses this witness. Removing E4 c66→E5 c67 only loses the second change. Of all 30,135 two-edge deletions, 28,179 retain both requirements, 238 retain only the return and 1,718 lose it. Components and explicit local cuts agree in `sensitivity.json`. No independence or uniform error assumption is made.

### Follow-up 9 — a false copy can imitate the local result

`selection.py` finds exactly one qualifying location in the eyes. Two independent searches agree on every packet. The table counts packets with at least one lookalike in 2,000 references. Parentheses restrict to a diagonal with a qualifying scan hit.

| Source | EN50 | EN100 | FI50 | FI100 |
|---|---:|---:|---:|---:|
| P | 13 (8) | 12 (6) | 16 (9) | 17 (10) |
| R | 12 (6) | 18 (10) | 18 (8) | 10 (5) |
| N | 4 (0) | 4 (0) | 5 (0) | 2 (0) |

N3 gave 4 (0). The any-location plus-one proportions for R run from 11/2001 to 19/2001. The check cohorts added 10 P, 6 R and 3 N packets. **Every one of the 165 individual breaks in the letter simulations had a false copy premise** somewhere on its flanks. N3 has no text to check. See `selection.json`. This is why the conditional key bound cannot be treated as an eye discovery probability.

### Follow-up 10 — actual endpoint precision

The local minimum number of removals is three on three diagonals, or two on two diagonals after trimming four cells from both ends of each hit (365 → 269 distinct pairs). Earliest-right-end interval cuts agree with dynamic programming. There is no charge here for indirect links. In the R references 154–186/2,000 reach the untrimmed counts, 43–51/2,000 reach the trimmed counts. Even the smaller of those trimmed tails gives 4 × 44/2001 after correction. N and N3 never reach either count.

The following totals pool the four 2,000-packet references for description only. A complete hit is equal in letters throughout. Such hits also start and stop exactly at the letter-copy boundaries, since another equal letter would preserve the bijection.

| Source | Complete hits / hits | Median cells outside longest internal copy | Wrong distinct aligned pairs | Wrong after uniform trim | All correct after trim / nonempty packets |
|---|---:|---:|---:|---:|---:|
| P | 24,132 / 119,667 | 2 | 226,718 / 2,882,423 | 33,056 / 2,205,143 | 2,708 / 8,000 |
| R | 4,845 / 39,469 | 5 | 104,706 / 929,341 | 29,273 / 689,728 | 1,778 / 7,947 |
| N | 127 / 681 | 3 | 4,115 / 18,933 | 2,268 / 14,437 | 250 / 484 |

On R the scanner starts exactly at a true boundary in 14,877 hits and ends at one in 16,580. Even both endpoints can be right with a difference inside. The fresh R checks have 786/6,088 complete hits and 255/1,193 entirely correct nonempty trimmed packets. The historical repair also used extra removals beyond this simple trim. See `endpoints.json` for the individual groups, outer lengths and controls.

### Follow-ups 13 and 15 — why the same number of breaks can mislead

Restoring either missing link at E5 c72 reconnects the same group. Thus U has three distinct restoration tests, at E4 c67, c71 and c101 (U0) or c102 (U1). All three fail on both eye masks **even if the changed position itself is omitted from the map**. For example, the E4/W4 c67 break has 78→32 before and 78→74 after. The early E4/E5 c71 break has 4→60 before and 4→72 after. The last E4/W4 break has 42→54 before and 42→82 after.

`necessity.py` and `necessity.cpp` used 16,384 new texts, 4,096 per mask and language. Each text had 256 keys at each activity. The text stream is `785:restoration:<mask>:<language>`, with `:<activity>` appended for key seeds (one 64-bit draw per text into mt19937_64). A per-panel card relabelling cannot affect a bijection test, so the first pass can start at c57. The whole-body scan uses a common deck, equivalent to D by one global renaming. These shortcuts affect neither required output.

| Mask | Language, activity % | All restorations fail | Need 4 | Need 4 + H/O/M | All 3 flanks change | Texts with ≥1 such key | Also need 4 | Also reach H/O/M |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| U0 | EN 50 | 275335 | 241739 | 8855 | 321 | 309 | 236 | 7 |
| U0 | EN 100 | 304131 | 262316 | 9385 | 1697 | 1351 | 1239 | 42 |
| U0 | FI 50 | 276550 | 242024 | 8923 | 302 | 288 | 219 | 8 |
| U0 | FI 100 | 303882 | 261415 | 9323 | 1675 | 1384 | 1212 | 35 |
| U1 | EN 50 | 276366 | 240031 | 8794 | 244 | 239 | 176 | 6 |
| U1 | EN 100 | 302541 | 258383 | 9266 | 1498 | 1239 | 1100 | 35 |
| U1 | FI 50 | 277461 | 240135 | 8830 | 248 | 240 | 186 | 5 |
| U1 | FI 100 | 302696 | 257656 | 9124 | 1442 | 1209 | 1022 | 24 |

Each row has 1,048,576 keys on shared texts. H/O/M means reaching all three observed thresholds. The last two columns further restrict the keys with all three changes. Four deletions were necessary under **at least one key for every text**. Only 7,427 of 8,388,608 key draws showed all three changes away from the missing cells. Just 162 of those also needed four deletions and reached all three summary counts. These frequencies depend on choosing these two masks and the exact positions in them.

For the cost test, use E4 c as the common coordinate. Only E4/W4, E4/E5 and W4/E5 can conflict. The local graphs are a single link, a two-edge path at c65–67, a triangle at c68–71, a complete four-panel group at c72–99, then a single link at c100–107. One route covers the conflicting intervals with sets of broken connections costing at most three. Another tries the unit cuts, then checks whether the remaining intervals admit the one remaining larger split. In a triangle any two incident links can be cut at cost two. In the complete four-panel group isolating one panel costs three. `threshold.hpp` implements both. In addition to the paired control replay, the accelerated whole-body threshold check agreed on every original packet, including all 554 positives. See `necessity.json`, `validation.json` and `rare_replay.json`.

The main run took 224.72 s. For independent replay, `rare_replay.py` regenerated the same streams and selected every three-change case. W767 physically encoded each from D. The general graph search, which does not use this template's special cut costs, verified all 7,427 classifications. Two whole-body scans agreed on every one of the 5,390 four-deletion cases among them. This took 117.87 s. The template choices, need for four cuts and visible changes are intertwined. These are diagnostics at fixed positions, with no calibrated probability for choosing U on these eyes.

### Follow-up 14 — recomputing the cut after discovery

Without any supplied ties the eyes still need four deletions. When every packet supplies its own hits, at least four are needed fairly often under P. The numbers below are out of 2,000 per reference in the same EN50 / EN100 / FI50 / FI100 order.

| Source | Need ≥4 | Also reach H/O/M |
|---|---|---|
| P | 871 / 911 / 937 / 891 | 97 / 105 / 135 / 100 |
| R | 45 / 40 / 42 / 41 | 0 / 0 / 0 / 0 |
| N | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

N3 also gives zero. Upper plus-one tails range from .436 to .469 for P and .0205 to .0230 for R. Fresh checks give 548/1,200 P and 28/1,200 R. The local cost already proves the threshold on many packets. For the others one search branches on a forest of surviving paths, the other records sets of edges that must be cut from shortest paths. Keeping all those edges would leave an entire conflict interval connected. Both searches agree. All 27,600 text controls restricted to true copies passed, with no contradictions. All 600 tiny exhaustive graph comparisons pass. Final elapsed time 84.33 s, with 164.80 and 117.09 s charged to the separate searches including the earlier interrupted attempt. No packet left unknown. See `rediscover.json`.

### Follow-up 16 — same card map across holes

The eyes need **nine** removed pairs to leave one map per direct run, compared with three if maps may change across holes. The three costs go from 2, 5, 2 down to 1, 1, 1 on E4/W4 +3, E4/E5 +1 and W4/E5 −2. Thus B = 3 and C = 6. This ignores equations across different diagonals.

`same_map.py` took 130.39 s, using the original 29,900 packets plus 18,400 new U/V packets (`785:single:<cell>:<part>`). An omitted length import in the first attempt was corrected and the exact seeds restarted. Assignment by target-set dynamic programming and exhaustive deletion of incompatible arrows agree. All own checks passed with at most 3 errors per 300. See `same_map.json`.

| Source | B ≥ 3 | C ≥ 6 | Adjusted p range | Also reach H/O/M together with B and C |
|---|---|---|---|---|
| P | 269 / 300 / 299 / 285 | 178 / 188 / 198 / 152 | .153–.199 | 42 / 54 / 61 / 37 |
| R | 25 / 19 / 18 / 17 | 21 / 11 / 19 / 20 | .012–.022 | 0 / 0 / 0 / 0 |
| U | 243 / 248 / 258 / 232 | 137 / 146 / 152 / 137 | .138–.153 | 35 / 34 / 43 / 37 |
| V | 225 / 220 / 201 / 210 | 142 / 128 / 124 / 131 | .125–.143 | 34 / 34 / 25 / 33 |

All entries are counts per 2,000 references in the order above except the adjusted p column. N and N3 have no upper matches for either count (adjusted p = 2/2001). R clears .01 on these two counts. Its shortfall in the original screen comes from finding too few distinct diagonals. Once locations are free, even packets whose real breaks have little effect can display the apparent savings seen on the eyes.

### Follow-up 17 — locations in the 162 closest practice cases

The 162 cases came from 162 separate text draws. With the scan discovering its own links, **147/162 still require at least four deletions**. The local lower bound settles 137. Graph closure adds ten more. The other 15 allow three or fewer. Both searches finished, taking 0.98 and 0.12 s for the graph decisions. The entire replay including regeneration took 74.60 s.

* 155/162 have a hit on all 12 target diagonals. In all 155, each target has a hit covering at least 25 cells of its original union. The other seven recover 11 diagonals.
* 40/162 have overlaps of at least 12 on all three original overlap diagonals. Only 18/162 reach peak coverage four on E4/E5 +1.
* **10/162 meet the complete location rule**, and all ten need at least four deletions after rediscovery. Nine are NC100 and one is NC50. Four use English and six Finnish. This rule allows the endpoints to move. It does not require the exact 18 intervals.

The interval and cell calculations agree. See `location.json` for the text indices and counts. This nested selection asks where the matches occur once the overall counts and fixed changes have already been met. Its denominator cannot stand for an unselected sample.

## Limits

The three contradictions rule out treating every position of the original atlas as a copied letter under a rule with the same reader and slot permutation for each letter at every step. An edit, a different alignment or a clock-dependent update can invalidate that premise. Passing a run test or a local swap test establishes only a necessary condition. No common key or complete text is implied.

P and R use passages selected on all nine eyes. U and V also choose omissions from the observed conflicts. N retains the opening and fork rules, omitting the planted shifted copies. The simulations depend on these constraints, the two books and W767's key distribution. The primary correction covers three statistics within each reference. None of the follow-ups correct for choosing the atlas, repairs or later questions on these same eyes. The fixed-gap probabilities cannot be used as discovery probabilities. No unknown eye key was fitted, no plaintext was selected or read, and no recovery gate was run.

The primary test lacks the required power against N, including in the larger independent check. More draws under the same rules would refine the frequencies while leaving the reused locations and weak separation unresolved. The actual copy boundaries remain unknown.

## Next

1. Freeze a rule for choosing and repairing overlaps on separate practice examples, then repeat the entire selection on fresh packets with interrupted copies at independently drawn locations. Measure both false ties and the frequency of apparent card returns after selection. Allow about 1–2 CPU hours for 40,000 packets including graph checks.

WORK_SUMMARY id=W785 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=59
