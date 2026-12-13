# W592 — Decide whether an omitted move can fool the eight offers (Codex worker, GPT-6, 2026-12-13 02:19:07–02:40:59 UTC)

## Result

On W572’s synthetic pair 9, no omitted move can fool the eight offers through clock 35 (36 readings per panel).
All 768 comparisons were disjoint. Two independent SAT encodings found the same 104 prefix moves, and all 250,900 possible held observations identified a unique move up to fresh glyph names.
Five held clocks per panel already suffice. Four permit 5,882 wrong-singleton observations.
This certificate assumes the exact prefix, anonymous tokens and model. The same test catches the known failure on pair 2. It supplies no Eye reading.

## Test as fixed before running

2026-12-13T02:20:18Z

Synthetic W572 B/D/E only. IDEAS 2130 / 1 and research-map movepropose-2130 cover proposals. No targeted hit for this linked test. W555 E and W572 B already showed false singletons elsewhere. W572 D exhausted 104 moves at 30 for pair 9 but global_reverse stopped at 100,000 incidences. Use scores and horizons deltas, anonymous filter input crib through 36, tape glyphs through 30 and frozen offer order. Match short token partitions up to renaming. No reveal, historical answers, Eye data, source names or gate.

Test the 96 omitted moves in lexical order against the eight offers in order. Each side independently uses an 83-card permutation, width 8–16, space 26 at zero, 27 distinct cyclically nonadjacent readers avoiding the preimage of 82, read then advance then move on space, nine resets. Link all 54 held glyphs by joining exact supports modulo permutations of glyphs absent at 30, using prefix transport and legal reader extensions. A disjoint partial projection suffices to reject. For every shared signature refit the other seven exactly, block the entire signature if tied and continue. Five CPU seconds per comparison including blocks, single worker. Stop at first verified wrong singleton or exhaust 768. Caps or unchecked negatives leave safety UNKNOWN. Replay positives forward and backward, independently check emptiness by separate reverse transport or SAT. Require recovery of W572 pair 2 offer 3 vs its 47/63 swap and agreement with brute physical tiny cases including incompatible pairs. A witness disproves safety, complete emptiness certifies only this list on this prefix and token grid. No statistical inference.

2026-12-13T02:22:10Z

### Follow-up A · Exact separation and shorter holds

All 768 old-token projections were disjoint. Check independently by reverse position transport and exhaust all legal visible readers, including the two new tokens, quotienting unused deck labels. Require equal old projection counts and disjointness. For each end length 30 through 36, count canonical observations, incidences, ambiguous observations, offered ties and false singletons over the full 104 (including omitted/omitted and offer/offer overlaps). Compare the coarsest safe horizon with the first horizon separating all moves. Save one adverse example per unsafe length, if any, verify both physical directions and refit the eight by independent fixed-move SAT. Compare to the known W572 pair 2 full histogram as a positive control. Use at most 900 CPU seconds, no credit for incomplete counts.

### Follow-up B · How many held cells are necessary?

For the same legal pair 9 support, find a smallest subset of the 54 cells separating every omitted move from every offer, and separately distinguishing all moves if possible. Use exact hitting constraints for mismatched prefix-known labels or incompatible equality on two fresh labels. Certify the selected set by direct restriction and its minimality by exhaustive search or independent SAT. Also determine minimum held Hamming distance between offered and omitted observations allowing independent naming of new glyphs. Verify an attaining pair physically, derive the guaranteed erasure tolerance and test whether a minimum erasure actually permits a false singleton. No probability inference. Cap 1,200 CPU seconds and report bounds if incomplete.

2026-12-13T02:26:13Z

### Follow-up C · Arbitrary losses

The minimum distance is two. Characterize *all* inclusion-minimal erasure sets allowing any off-list/on-list collision and separately any two distinct moves. For each old projection pair enumerate forced differences and branch on inconsistent fresh-label alignments. A realizable full difference subset settles every superset. Resolve residuals using all extensions on the three new-token cells. Prove necessity by replay of concrete pairs and sufficiency independently by checking all minimal retained hitting sets or a second difference algorithm. From the resulting clauses count separating masks by size, verify all minimum-size sets and identify every two-cell loss that admits a wrong singleton by exact offer restriction and physical witness. Check single-panel losses too. Cap 1,200 CPU seconds. Collision alone does not count as a false singleton.

2026-12-13T02:29:01Z

### Follow-up D · When do ties actually protect this list?

Test each of the six minimal losses for a false singleton. Then find the smallest number of missing held cells for which offered/omitted overlap remains possible but *every* such overlap is tied between offers. Use counterexamples. Any chosen overlapping observation that has one offer remains such a counterexample under further losses unless another offer can fit. Branch on the minimal additional erasures admitting each rival offer, taking account of all fresh-label permutations. Search in order of loss size from the six roots, prune supersets only by a proven bound, and verify any tie-only result by projecting all supports. Independently certify the lower bound by a SAT check or a second exact enumeration of the recorded branches. Cap at 1,200 CPU seconds. This is a question about changing the observed cells, with fixed token paths and unchanged move menu.

2026-12-13T02:29:55Z

### Follow-up E · Check the 104-move premise independently

W572 D used project.Transport at 30. Feed only the prefix to project.solve with its other backend (FactoredFormula), widths 8–16, 420 conflicts per incremental call, 600 CPU seconds and a stop at 105 distinct moves. Require full exhaustion and set equality against the reconstructed list and replay all returned witnesses physically in both directions. Any cap leaves this independent completeness check UNKNOWN. A new legal move invalidates the census premise and limits the earlier comparison to the explicit menu.

2026-12-13T02:33:42Z

### Follow-up F · Exact false-singleton rule for arbitrary losses

D found that overlap and an actual wrong selection can diverge. Complete the classification for every subset of the 54 cells, keeping the fixed prefix, token grid and eight offers. Partition by retention of cells 44, 45, 50. Bucket observations by canonical values on those retained new-token reads first, with their fresh labels anchored. Within each bucket, for each offered observation find minimal losses allowing any omitted fit and those allowing a different offer. A wrong singleton is possible exactly when the former predicate holds and the latter fails for some offered observation. Combine by ordered Boolean decision diagrams, count masks by cardinality, require agreement on overlap with C, first tie-only loss with D, and compare the classifier with direct full-support restriction on every prefix horizon, the recorded loss examples and at least 64 deterministic masks spanning all eight parts. Check both false and tie-only predictions. Stop after 1,500 CPU seconds or a 1.5 million diagram node cap per part. Any unfinished parts remain UNKNOWN.

2026-12-13T02:37:31Z

### Follow-up G · Independent universal check of F

F found that any observed new-token cell makes cross overlap sufficient for a possible wrong singleton. Verify without the counting algorithm. With no new-token reads, encode exact co-observability of all old signature pairs by conditions on retained cells and equality, and ask SAT for any disagreement with the classifier. With at least one new-token read, seek a proof by covering masks with explicit overlapping pairs. A pair still works on any subset of its agreeing cells as long as every other offer conflicts. Require SAT exhaustion of any remaining uncovered cross masks for all seven parts. Count diagram paths independently and physically check positive examples. Stop after 1,200 CPU seconds. Uncovered masks are UNKNOWN for this verification.

## What was run

From the repository root with the existing eyeloop Python 3.12.15, PySAT 1.9.dev17 and SciPy 1.18.1. Results and scripts are under [results/work/W592](../../results/work/W592/) and [scripts/work/W592](../../scripts/work/W592/). Use the following commands for a compact-input replay.

```sh
source scripts/work/W572/env.sh
export TMPDIR="$PWD/generated/work_W592/tmp"
mkdir -p "$TMPDIR"
for program in link transport separate loss check_loss ties check_ties prefix classify check_class prove
do
    python -B "scripts/work/W592/$program.py" --compact || break
done
```

The original link and transport runs used the W572 anonymous input files directly (omit --compact). I checked the 36-token names truncated to 30 against W572 trial.clip’s separately numbered short partition. I took the offer order from scores.json and checked it against the filter events. I applied horizons.json deltas to each listed generator as in verify_more.census. Both prefix sets were marked exhausted. Inputs for a checkout without the ignored tapes are inputs.json and control.json. The latter also contains the canonical pair 2 adverse signature from W572 reverse_global_2. The check never uses that signature to build a candidate. Offers are indices 0–7 in the combined arrays, then omitted moves sorted lexicographically. For the primary comparison links.json uses a separate zero-based omission index and one-based rank. All clocks below are zero-based, end lengths exclusive.

## Results

### Exact linked comparison

W572's move array maps destination to source after the unit advance. Transport the reset slot numbers forward on each panel. Repeated prefix glyphs identify equal reset slots and distinct glyphs require different slots. W505 maps.maps with W555's linear inverse enumerates prefix reader assignments by propagating slot permutations from every root site of each connected component. Reserve enough unused readers by independent-set completion on the remaining path segments (site zero is fixed). This leaves a partial bijection between slots and glyphs.

Pair 9 uses 69 prefix glyphs. Two independent decks can agree on the held cells exactly when their fixed glyphs agree and their fresh slots have the same equality pattern, with no fresh/fixed mismatch. Any bijection so induced extends to a permutation of the 14 unused labels on each side. Canonically number fresh slots by first occurrence, restarting after restricting cells. Equality of those strings is an exact join on shared glyphs. This also makes blocking a whole tied string valid under any unused-label permutation.

Only cells 44, 45 and 50 read new tokens (cell number = 6 × panel index + clock − 30). Reader choices for them cannot change deck motion. **Every one of 768 comparisons was already disjoint on the other 51 cells**. No shared string required a tie block. Zero caps. Comparisons used 9.809 CPU seconds in total, maximum 0.054 per pair, with a 4.90 CPU second watchdog and five-second hard grading limit. Link including controls took 11.958 CPU seconds.

- Pair 2 offer 3 and its 47/63 output swap produced the recorded common string and no competing offer in 0.988 CPU seconds. Both keys replayed in both directions. Each of the other seven was independently refitted by fixed-move SAT.
- Five-card, two-reader control with two resets and only the initial space glyph fixed. Against exhaustive reader and deck enumeration, 4,517 disjoint and 43 intersecting move pairs agreed on their complete common sets. Every positive replayed physically forward and via reverse slot tracing.
- The independent reverse solver traces each read through earlier events, propagates possible site and glyph-origin domains, branches on unfixed readers and checks unused bank capacity by path dynamic programming. It obtained the same 548 move/signature incidences on the old tokens. Full enumeration found 288,204 visible assignments. Forward extension via W572 rivals.extensions matched each move's complete sorted signature digest. No solver needed the original held glyph values.

### Follow-up A · Shorter horizons

Each row counts possibilities modulo fresh glyph names. Incidences count distinct (observation, move) pairs. Cross means an offer and an omission both fit. False means exactly one offer and at least one omission fit. These are counts, with no sampling weights.

| End | Observations | Incidences | Multiple moves | Cross | Tied offers | One offer | False |
|---:|---:|---:|---:|---:|---:|---:|---:|
|30|1|104|1|1|1|0|0|
|31|42|320|42|15|10|5|5|
|32|90|424|90|19|13|6|6|
|33|95,896|228,790|74,272|10,136|3,742|8,817|7,412|
|34|205,024|249,101|44,077|5,882|708|16,861|5,882|
|35|250,900|250,900|0|0|0|18,365|0|
|36|250,900|250,900|0|0|0|18,365|0|

At 30 all eight offers tie. **35 is the first length with any singleton and no possible wrong singleton**, and also the first separating every move. At 36 the other 232,535 observations have no offer. W572 D's result for the particular drawn continuation thus extends here to every legal continuation of the fixed tokens. In contrast, the independent pair 2 control reproduced all 457 incidences over 448 observations, nine ambiguous, one false singleton at 36. For each unsafe horizon on both pairs, census9.json and census2.json contain one two-key example. The forward and backward replays passed and all eight SAT refits confirmed a singleton. Times were 55.758 and 41.460 CPU seconds respectively.

### Follow-ups B and C · A certificate for any subset of held readings

The following six rows are the inclusion-minimal losses permitting an omitted move to agree with an offer. **Keeping at least one cell from each row is necessary and sufficient for disjointness.** Only the glyph readings are removed. All 36 token positions still drive the deck.

| Lost cells | Cross observations | False singleton observations |
|---|---:|---:|
|4, 28|5,882|5,882|
|51, 53|9,758|9,758|
|1, 3, 6|8,400|8,400|
|9, 10, 13, 16, 38|2,417|2,417|
|1, 3, 26, 31, 48|2,605|2,605|
|3, 15, 19, 25, 26, 29, 31, 36, 48|462|462|

The first four rows are disjoint, proving four cells necessary. One sufficient choice is **E1 clocks 33 and 34, W1 clock 33 and E5 clock 33** (3, 4, 9, 51). There are 20 four-cell choices. To distinguish all 104 moves, including omissions from each other, six cells suffice and are necessary. One choice adds E1 clock 30 and E3 clock 32 (0, 26). There are 540 such six-cell choices. The two objectives have 240 and 1,560 inclusion-minimal retained sets respectively.

Minimum held Hamming distance across the list boundary is two, optimizing fresh-label agreement by maximum-weight bipartite matching. The old reads alone give this lower bound, attained on full wires by combined indices 1 and 59 (offer 2 versus an omission). Their E5 clocks 33 and 35 read 9,9 versus 8,8. The only other dangerous two-cell loss is E1 and E3 both at 34. Losing one whole panel's held glyphs is safe except for E5, where all 9,865 overlapping observations give wrong-singleton possibilities.

To construct the loss certificate, a concrete pair forces retention of a differing cell. I minimized these hitting sets recursively, adding counterexamples under permitted fresh renamings and checking the lower bounds by cardinality SAT. For completeness, unequal fixed values or fixed/fresh disagreements force erasure. Incompatible fresh equalities require erasing one of the two involved cells. Branching on those conflicts and joining residual new-token extensions gives the minimal losses in loss.json. Each has a physical witness. Independently, check_loss.py verified every minimal retained set against reverse-projected observations. All use old reads. SAT found no way to hit every loss row while avoiding all listed retained sets. Inclusion-exclusion confirmed the counts by size, totaling 8,426,416,597,106,688 separating subsets across the list boundary and 7,001,942,375,006,208 distinguishing all moves out of 2^54. CPU seconds were 25.703 for separation, 51.567 for loss and 11.340 for independent verification.

### Follow-up D · Ties versus disjointness

The table in C shows that each minimal loss can fool the list. With fewer than 12 erasures, any mask allowing overlap permits at least one wrong singleton. At 12, erase cells **1, 3, 4, 6, 14, 22, 28, 44, 45, 50, 51, 53**. Exactly nine observations give overlaps, one with two fitting offers, four with three and four with five. None gives a singleton.

The search visited 63 masks by increasing loss size. Each two-key witness implies a necessary condition on a tie-only mask. If every differing cell is erased then a rival offer must also fit the remaining observations. For each of 20 witnesses we collected the minimal erasures permitting such a rival. Cardinality SAT ruled out any smaller overlapping loss satisfying those implications. Dropping the new-token constraints from the rival tests alone did not prove the bound. The independent audit checked each implication by attempting a consistent injection of fresh labels with at least one surviving cell in each rival loss set. It checked 319,872 comparisons using reverse supports and excluded smaller sizes by a separate 47-state recursion. Search and audit took 121.744 and 13.388 CPU seconds.

### Follow-up E · Prefix completeness

The independent factored SAT enumeration exhausted in 337 incremental calls and 121.815 CPU seconds. Exactly 104 moves, zero missing and zero extra, with 1, 5, 23, 43 and 32 moves at widths 12 through 16 respectively. All 104 physical witnesses passed forward and reverse replay. The alternate solver received only the 30-clock prefix, using the corresponding token IDs from the 36-clock grid.

### Follow-up F · Every subset of the 54 readings

For each of eight ways to retain or erase cells 44, 45, 50, group observations by these retained values first. Within a group, treat their fresh names as fixed. For a particular offered observation, an omission can match exactly when every cell of at least one corresponding minimal loss set is erased. A fitting offer is unique if no other offer can match after the same losses. The decision diagram combines these conditions over offered observations and counts subsets by erased cardinality. The largest construction used 63,208 nodes. The reduced diagrams use 71 or 134 nonterminal nodes per part.

| Outcome possible under the retained cells | Number of masks |
|---|---:|
|No overlap across the list boundary|8,426,416,597,106,688|
|Overlap possible, every overlap tied|5,360,119,185,408|
|At least one wrong singleton possible|9,582,621,793,189,888|
|Total|18,014,398,509,481,984|

The 12-cell example above is the only loss of its size in the middle category. **Every mask in that category erases all three new-token readings.** If even one remains, the six rows in C are an exact test of whether a wrong singleton is possible. This is existential over legal continuations. A particular observation can still have multiple fitting offers.

In classification.json, model index bits 0,1,2 mark erasures of cells 44,45,50. Roots give overlap and possible wrong singleton. Nonterminal ID n uses nodes[n−2] = [cell, keep child, erase child], with terminals 0 and 1. check_class.decision implements the lookup. Classification took 146.812 CPU seconds. Independently reprojecting the reverse supports with fresh names assigned by last retained occurrence took 59.310 seconds. All 79 checks passed, including all horizons, the loss examples and 64 deterministic masks from seed 592.

### Follow-up G · Independent universal check

The separate SAT check passed all eight parts in 102.404 CPU seconds. Two observations can agree if every retained named glyph matches and no retained pair has conflicting equality. With all new-token cells erased, 21,179 such comparisons suffice to encode the complete false-singleton condition on the old signatures. SAT found no disagreement with the diagram. In each other part, SAT sought an overlapping loss mask still lacking a wrong-singleton witness. For each candidate, two physical keys were replayed forward and backward. The check then eliminated every mask where that pair agrees and no competing offer fits. All seven searches exhausted after 130 witness pairs in total. The proof used 79,569 comparisons overall. proof.json records counts and up to ten examples per part. Forward counting through the exported decision graphs agreed with the original recursive counts.

## Limits

This is a finite synthetic certificate for W572 pair 9 under its reset, space, reader and move rules. Losing a glyph here leaves its token and clock known. A changed token, a missing clock or a different prefix changes the problem. A legal opening need not satisfy any extra source or full-message framing test. Disjointness for all legal openings also protects any subset passing additional tests, but counterexamples under shorter holds or erasures are opening witnesses only. No language was selected or read, no Eye data were used and no recovery gate was run.

I stopped before the hour because the comparison exhausted, the alternate prefix census agreed, and even the stronger question over all 2^54 held-cell subsets was resolved and independently checked. Repeating on this menu adds no untested cases. The recorded stages total 763.258 process CPU seconds, excluding imports and setup, with at most two heavy processes. All 14 compact JSON files parsed, totaling 263,278 bytes, largest 72,218. No commit or push.

## Next

No further test is needed for this fixed list and prefix. Transfer to different token grids would require a separate item.

WORK_SUMMARY id=W592 verdict=TOOL readable=no gate=none eye_data=no minutes=22
