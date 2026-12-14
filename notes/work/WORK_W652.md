# W652 — Test whole verse against letter-specific permutation moves (Codex worker, GPT-6, 2026-12-14 02:24:42–03:12:35 UTC)

## Result

No two panels can use whole Kalevala excerpts with the same letter permutations, even allowing overlapping rows and arbitrary starts within a runo.
Each panel separately admits English excerpts under the weaker rule. The contradiction comes from requiring them to work together.
Even mixing English and Finnish freely, any such nine-panel explanation requires at least 18 single-letter insertions, deletions or substitutions in total.
This does not show that 18 suffice, rule out other sources or identify a cipher. No plaintext was recovered.

## Test as fixed before running

Use Batch 32 E via W532 eyes (physical, CSV and corpus.py), ranks on the body union. Each payload position t labels body edge t→t+1. Use K as in W372 audit_books boundaries (even the internal BOOK II line if included there), all NFC uppercase alphabetic characters without palette reduction. Test every nonempty verse line start with enough letters left inside its runo, counting duplicate placements. Also check the literal verse-only reading excluding BOOK II separately. No inferred keys, no language scoring.

For each language separately, two menus. Weak requires (letter,origin)→destination and (letter,destination)→origin. Strict adds (origin,destination)→letter. Test local pair constraints, replay by sorting triples under each determinant, retain earliest contradictions and longest prefixes. Joint constraints are pairwise, so join one surviving start per panel with reuse, smallest domain first, cap each join at 2,000,000 nodes, UNKNOWN on cap. Report all inclusion-maximal compatible subsets and minimal failures, with two-triple examples. Extend witnessed partial rows independently by pairing unused origins and destinations in order, verify permutations and replay all edges. Strict disjointness concerns observed edges only. Empty support excludes only that menu. Any witness is conditional compatibility only. No statistical attribution or recovery claim.

Controls before interpretation: SHA256(W652|arm|replicate) big-endian Random, 12 packets per language, nine legal starts each including first and last eligible starts, distinct nonzero shifts modulo 83. Require each supplied packet to pass both variants and completion. Force forward, inverse and edge-name contradictions separately. Compare joins to Cartesian enumeration on tiny menus, including reuse. Any unresolved discrepancy voids that result. W426 completes unnamed edge covers, I2228-2 suggests pattern intersections. Targeted IDEAS and research-map searches found no identical named verse test.

## Follow-up rules fixed before each extension

### Follow-up 1 — remove the line alignment assumption

Fixed before scanning arbitrary offsets. For both K languages and the English heading sensitivity, allow every alphabetic offset with a full in-runo excerpt. Use the same two predicates, subset outputs and node cap. Index equal letters by displacement for whole-book bit operations. Independently scan every offset directly in chronological determinant order, checking sets and earliest failure. Validate pair joins by intersecting bitsets of forbidden letter assignments, independently checking cross-panel conflicts and all maximal witnesses. A missing pair already suffices to refute joint support. No significance claim for local hits. Add tiny deliberately impossible and pairwise-possible but globally impossible joins because the original tiny random menus all had solutions. Verify synthetic packets through the actual placement filter as well as direct triple checks.

### Follow-up 2 — how long can one shared table last?

For each original language and both rules keep exactly the eligible full-length line starts, with reuse, but truncate each observation to its first min(t,payload length) moves. Search the largest common t with a simultaneous nine-panel witness. Feasibility decreases monotonically. Use a bitset constraint join, smallest live domain first, 2 million search nodes per t. Preserve verified lower and upper bounds if capped. Replay the boundary with an independent pair-graph construction and decision algorithm, and sort and complete positive witnesses. As controls require a full cyclic-shift packet per language through this solver and compare tiny menus with Cartesian products. This is a deterministic truncation diagnostic, no evidence of shared source from short successes.

### Follow-up 3 — one edit anywhere per excerpt

The all-offset weak test left E3, W3 and E4 with just 1, 6 and 5 English matches and none in Finnish. Fix those three panels for a robustness test. Allow either language independently, all offsets within runos, even either English heading convention, any one Levenshtein edit per panel (or none). For payload n, try n letters intact, n letters with any one unconstrained, n−1 with a free position inserted, n+1 with one position deleted, including endpoints. Ignore all conditions on free positions, a relaxation of any actual single inserted or substituted letter. Use weak constraints throughout, so any empty pair support rules out nine even under this relaxation. Exhaust local support via intervals of edit positions forbidden by each pair, verify against direct scans, count all cross supports by two algorithms and test triple support if needed with the original cap. Require shift plants with all three edit types and boundary placements recovered. This is a deterministic stress test selected after Follow-up 1, not a population test.

### Follow-up 4 — a lower bound on edits across all nine

Extend Follow-up 3 to the remaining panels to bound total edits when the errors may be very unevenly distributed. Keep the same mixed-language, heading and all-offset freedoms. Collapse duplicate projected strings to minimum cost 0 or 1. For each panel pair determine which cost combinations have any compatible projections. Find the smallest sum over nine choices in {0,1,2}, where 2 denotes at least two edits and bypasses constraints, and choices below 2 must pass all pair tests. Enumerate 3^9 assignments and replay by taking all subsets of the panels charged at least two and solving remaining binary constraints. A lower bound only, even if witnesses for separate pairs disagree. Check every cross relation independently with a transposed determinant index or a direct pair conflicts algorithm and retain positive examples. Validate the pair engine on planted and contradictory tiny sets before using its output. No change to the original verdict.

### Follow-up 5 — resolve adjacent prefix lengths without retrying caps

For languages where a weak prefix join caps, test previously unvisited integer lengths strictly between proven bounds, skipping any length already settled by monotonicity. Proceed upward from below the cap and downward from above. Never retry a capped t. Keep the 2,000,000-node limit per new length. Use the independent determinant engine on fresh lengths, verifying every positive witness by sorted triples and every negative boundary by the positional implementation. Bound the maximum with certified lengths only. These diagnostics cannot overturn an exhaustive full-length failure.

### Follow-up 6 — require the same edited excerpt in every pair

The cost-only bound was 14. For every cost vector attaining that bound, require each panel charged under two edits to choose a single projected excerpt shared across all its pair tests. Count compatible pairs within these cost classes, enumerating all through the positional bitset method, replay by the transposed determinant method, and seek a clique by explicit join with the same cap. Verify failures also by intersecting the incident support lists or independent exhaustive enumeration on the reduced sets. If all minima fail, raise the lower bound by one and retain a projection witness at the first viable cost, if found. Preserve the relaxation of all panels charged two or more.

### Follow-up 7 — locate the strict prefix obstruction

Fixed after observing the strict prefix bounds. At the first failing length for each language, test the two known opening triples (E1,W1,E2 and E4,W4,E5) separately. Every shared edge forces equal letters, hence before each first divergence the excerpts must have a common literal prefix and at the divergence the simultaneous exits must have distinct letters. Group locally legal starts by this prefix, count distinct next letters, and exhaust any compatible branches up to the same cap. Check exact pair and triple feasibility with the positional bitset solver as well. If a smaller group already fails, describe the obstruction. If both triples pass, leave the precise larger interaction unassigned.

### Follow-up 8 — check whether 15 edits could suffice

The first cost consistent on panels charged under two is 15. At that total, every panel charged two must now actually fit within two edits. Every viable cost vector charges E3 two edits. For every vector costing 15 enumerate all compatible assignments of its cheaper panels (two or three), using the same two pair engines and 2M node cap. For each assignment forbid E3 letters that conflict with any retained anchor triple. Check whether any in-runo substring in either edition/language lies within two Levenshtein edits of the resulting sequence of allowed sets. Ignore internal E3 conflicts, which only relaxes the test. Use a bit-parallel substring edit automaton, replay with independent position-by-position start-offset bitsets and check both against ordinary dynamic programming on tiny and full-length synthetic boundary cases. If E3 alone passes, test W3 and E4 the same way, requiring each separately for the same anchors. Reject cost 15 only on exhaustive failure, otherwise retain the proven bound.

### Follow-up 9 — two edits without supplying anchors

Follow-up 8 rules out 15. To avoid relying on cheap anchors, test the three hard panels E3, W3, E4 with up to two edits each, independently allowing either book or heading convention. Keep weak rows, discard constraints on inserted and substituted letters, and deduplicate by minimum cost. Enumerate alignments by walking the fixed payload, branching at most twice on a source deletion, insertion or substitution. Prune at the first forced local conflict. Verify local sets by reversing both texts and walks and exchanging source and destination roles, test exhaustive tiny examples and two-edit shift plants, and compare costs 0 and 1 to existing pools. Check cross supports as in Follow-up 4 for cost combinations through 2, with unaffected panels and other pair constraints retained. Enumerate the resulting capped-cost relaxation with 3 representing at least three edits on the hard panels only, rejecting the already impossible low-cost combinations from Follow-up 6. Use a second derivation of any improved bound. Stop at this depth. This still gives only a lower bound. If a local scan or join is incomplete no exclusion credit applies to it.

### Follow-up 10 — end-to-end control with the full verse menu

The original controls checked planted table support and injected starts through the local filter, and tiny menus checked joining. To check the entire procedure with realistic distractors, replay all 24 original packets through every eligible line start, both predicates, same node cap. Require the genuine starts to survive individually, a nine-way witness to be found without giving the join the answers, and every returned witness to pass sorting and completion. Validate the intact planted packet independently. Do not require uniqueness or grade planted recovery. This checks only implementation, without opening new Eye hypotheses.

### Follow-up 11 — final consistency check at the same two-edit depth

The cost classes alone still admit 17. Every hard-panel pair fails through two edits, so a 17-edit solution would already have cost at most 15 when truncated at two, with two hard panels charged three. Use all 75 actual anchor pairs at truncated cost 15. For every anchor check whether even one of E3, W3 or E4 can use a surviving projection through cost two. Compare indexed forbidden-letter masks to a separate direct comparison against anchor origin and destination assignments. If none pass, at least 18 edits are required. No test above two edits per individual panel.

## What was run

From the repository root, using system Python 3.9 without third-party modules and Apple clang++ with one thread per process. Python on PATH lacked NumPy, so the placement engine uses standard-library arrays. Scripts live in `scripts/work/W652/`, receipts in `results/work/W652/`. A transient interruption left the two original all-offset languages complete. I resumed the English heading sensitivity from its own beginning and restarted the interrupted prefix diagnostic. Runtimes below count completed work measured with monotonic timers, excluding the interruption and discarded partial runs.

```sh
S=scripts/work/W652
D=generated/work_W652
mkdir -p "$D/cache" results/work/W652
export TMPDIR="$PWD/$D"
for x in edit cross verify distance two checktwo anchor
do
  clang++ -fmodules-cache-path="$TMPDIR/cache" -std=c++17 -O3 "$S/$x.cpp" -o "$D/$x"
done
for x in test652 offsets prefix check tighten branches edit bound clique distance two checktwo radius decoys anchor receipts
do
  python3 -B "$S/$x.py"
done
```

The two W372 books have 50 runos each, 22,255 and 22,795 nonempty normalized lines and 581,102 and 450,747 letters respectively. Each runo ends before the next heading, EPILOGUE or Gutenberg footer. English skips the title after each RUNE heading. Removing BOOK II takes out six letters and one line. The edition retains È and É as separate letters. E uses all 1,027 body cells, giving 1,018 transitions, lengths 97, 101, 116, 100, 135, 122, 117, 118 and 112. W532's independently addressed paired rows matched the canonical triangles and CSV, including frame cell, directions and digits. Real data supply no implicit edges across resets.

For positions i and j, exactly one equal endpoint forces distinct letters. Both endpoints equal force the same letter only under strict rules. Different origins and destinations impose no constraint. This single comparison covers the three possible two-triple contradictions. Filtering each placement and then testing every cross-panel pair is sufficient because any failure of a partial permutation or edge name has a two-triple witness. Completion needs no choices on used entries. The number of unused arguments equals the number of unused images.

## Results

### Whole excerpts

The 401,331 original panel placements each faced both tests. The English sensitivity adds 198,512 placements, with identical first conflicts and survivors. Timings were 229.2 s for the main run and 209.8 s for Follow-up 1 including replay. Entries below give weak / strict survivor counts, including reused or duplicate source placements. Prefix columns give the longest locally consistent move count over eligible line starts.

| Panel | EN lines | FI lines | EN prefix | FI prefix | EN any offset | FI any offset |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 15 / 15 | 5 / 5 | 97 / 97 | 97 / 97 | 376 / 376 | 116 / 116 |
| W1 | 2 / 2 | 0 / 0 | 101 / 101 | 94 / 94 | 91 / 91 | 14 / 14 |
| E2 | 0 / 0 | 0 / 0 | 108 / 108 | 102 / 102 | 15 / 15 | 1 / 1 |
| W2 | 22 / 0 | 5 / 0 | 100 / 98 | 100 / 78 | 481 / 1 | 96 / 1 |
| E3 | 0 / 0 | 0 / 0 | 114 / 94 | 101 / 94 | 1 / 0 | 0 / 0 |
| W3 | 0 / 0 | 0 / 0 | 112 / 112 | 117 / 117 | 6 / 6 | 0 / 0 |
| E4 | 0 / 0 | 0 / 0 | 114 / 92 | 107 / 93 | 5 / 0 | 0 / 0 |
| W4 | 3 / 0 | 1 / 0 | 118 / 102 | 118 / 103 | 54 / 0 | 7 / 0 |
| E5 | 3 / 0 | 2 / 0 | 112 / 79 | 112 / 90 | 69 / 1 | 17 / 0 |

**The maximal panel sets are exactly the individual panels with nonzero entries.** Every zero entry gives a minimal singleton failure. Every pair of nonzero entries in one column and rule gives a minimal pair failure. No larger minimal failures remain. English line starts leave 45 / 17 placements, with 0 of 647 / 30 candidate pairs compatible. Finnish leaves 13 / 5, with 0 of 57 weak pairs compatible and no strict pair to test (only E1 survives strict). Total search nodes over non-pruned subsets were 24 / 12 for English and 19 / 10 for Finnish. No full-length cap.

Follow-up 1 covers 5,179,468 English and 4,006,273 Finnish placements per rule, plus 5,179,414 without BOOK II. The latter deletion did not change support counts. English leaves 1,098 / 490 local hits but zero of 408,311 / 45,090 cross pairs. Finnish leaves 251 / 132 but zero of 19,897 / 1,885. Displacement equality masks and direct scans agreed at every offset. For cross pairs, comparing the cardinality of distinct triples with the cardinalities after projection onto each determinant independently confirmed the bitset results. No successful joint excerpt or selected decryption to read.

### Minimal certificates and controls

Source coordinates below are runo number and one-based physical file line. Positions are zero-based payload offsets. Ranks are on the joint sorted chart.

* At English E2 (10, 5570), N sends 63 to 6 at 50 and to 25 at 108. No line start lasts longer.
* At English E3 (4, 2852), E sends 17 and 43 to 4 at 102 and 114. Strict fails sooner because 59→41 carries E at 23 and U at 94.
* Two locally legal English starts E1 (10, 5696) and W1 (15, 7971) give L at 20 and 3, sending both 29 and 62 to 13. Across their 30 weak pairs the first cross conflict is forward 13 times and inverse 17 times.
* Finnish E1 (10, 3753) and W2 (20, 9371) give K at 40 and 11, sending both 44 and 26 to 48. All 25 weak pairs fail, 15 forward and 10 inverse first.

`main.json` and `offsets.json` give denominators, survivors as [runo, file line, letter offset in line], subsets and witness indices. In `conflicts.json`, zlib-decompress each base64-decoded stream to one byte per eligible line in file order. The byte indexes that panel's codes [later, earlier, type], type 0 forward, 1 inverse, 2 edge name. Index zero means success. The two streams are weak then strict. Cross records give rule, zero-based panels, first-type totals and one minimal example. The replay sorts under each determinant with time as final key. Removing BOOK II leaves identical streams, with changed excerpts rechecked separately.

The 24 nine-panel packets passed both tests, completion and forward emission. The 72 forced pairs behaved as required, including edge-name failures accepted only under weak rules. Draw order per EN or FI arm and replicate 0–11 was nine starts in panel order (first for 0, last for 1, uniform eligible placement otherwise), then nonzero shifts sampled without replacement for sorted letters. Each packet starts at rank 66. The 300 tiny menus (arm tiny, 0–299, four domains of three one-edge options) all admitted solutions under both rules. Additional two-color common-origin and common-destination cases agreed with enumeration on all 16 decisions, including impossible triples whose pairs all work. Follow-up 1 also checked all 216 planted excerpts and isolated failures in the local scan.

### Follow-ups 2, 5 and 7 — joint prefix lengths

| Rule | English maximum | Finnish maximum |
|---|---:|---:|
| Strict | 24 | 19 |
| Weak | 35–39 | 35–37 |

Each lower endpoint has a joint nine-panel witness. The first excluded lengths are 25 and 20 strict, 40 and 38 weak. Every weak length strictly above 35 and below its excluded endpoint reached the cap and stays UNKNOWN. The positional solver first capped at English 38 and Finnish 36. Fresh intermediate lengths used the determinant engine, which capped at English 36, 37, 39 and Finnish 37. The booleans in terminal progress logging treated the nonempty string “cap” as true. The saved answer field and bounds distinguish it from a witness. No cap was counted as success or rejection. The progress print now explicitly labels caps.

`prefix.json`, `replay.json` and `tight.json` record the search paths and panel starts. Positional masks compare conflicting pairs of edge indices. The separate C++ replay rebuilds local support and indexes determinants, subtracting exact triple matches from blocked sets. It reverses tie order. Sorted triples and row completion verify positives. The independent verse split matched all lines in both languages. The two full-length shift controls and 600 tiny decisions passed (100 menus, lengths 1–3, both rules, Cartesian comparison). Timings were 617.8, 82.2 and 264.8 s respectively.

`branches.json` shows why a check confined to an opening triple would miss the strict failure. E1/W1/E2 share 23 moves before their three different exits, E4/W4/E5 share 19. At English length 25 the two triples still admit 606 and 15 distinct ordered prefix tuples separately. At Finnish length 20 they admit 13,982 and 3,258. Prefix grouping and positional joins agree for all 16 pair/triple decisions (26.3 s). These counts concern fragments of the same eligible full-length starts, with duplicate fragments collapsed. I did not isolate a unique larger obstruction.

### Follow-ups 3, 4, 6 and 8 — edit bounds

An inserted or substituted plaintext letter is free. I remove all its constraints, even against other free letters. Deleting a source letter consumes no move. Every real alignment projects to one of these relaxed strings, so a contradiction among them is sufficient. All source variants share the same alphabet, with no language marker. Duplicated projected strings use their cheapest available alignment.

* E3, W3 and E4 together have 1,798,399,410 candidate alignments through one edit, counting the two English conventions separately. Only 249, 2,162 and 2,162 unique projections pass their own constraints. There are zero supports among 538,338, 538,338 and 4,674,244 cross products, respectively. `edit.json` records 18.4 s. The first synthetic preflight caught an off-by-one in a bitset initialization which also modified the preceding mask. I corrected that before running the edit scan. The final interval and direct conflict-skip implementations agree, including 72 planted edits and 60 tiny menus with 1,246 hits checked by sorted triples.
* Across all nine there are 4,902,771,690 such alignments, leaving 1,348 unique unedited projections and 441,783 additional one-edit projections summed across panels. The two cross engines agreed on 144 panel-pair and cost choices, only 14 supported. They use explicit positional comparisons and transposed endpoint lists. Both passed 200 small Cartesian cases (50 positive) and two fixed checks. Enumerating all 19,683 cost vectors and independently choosing which panels to exempt gives only three vectors costing 14, none cheaper. See `bound.json` (96.4 s). Its witness positions are [cost, run index, offset within run, source length minus payload length, edit position]. Run indices 0–49, 50–99 and 100–149 denote English, Finnish and English without BOOK II, each zero-based.
* At cost 14 the cheap panels must be E1, W1, W2 with one of E1/W1 exact and the others charged one, or E1, W1, W2, E5 all charged one. No projected string for any of these panels survives intersection of its incident pair supports in its vector. Explicit joins also found zero cliques in 1, 2 and 847 nodes. `clique.json` records 99.2 s.
* At cost 15 all five three-panel alternatives fail. The five two-panel cost patterns allow 1, 41, 2, 26 and 5 pairs. For each of these 75 anchors E3 must fit within two edits. Each E3 position forbids only letters already contradicted by that anchor. Even ignoring all internal E3 conflicts, there is no substring ending anywhere in the 150 runo entries within distance two of the allowed sets. The text-scanning automaton and an independent recurrence scanning pattern positions with bitsets of possible source endpoints agree per runo. Both matched ordinary edit DP on 24 small and full-length synthetic cases including insertion, substitution, deletion and boundary controls. See `distance.json` (71.1 s). This proves at least 16 edits without the next extension.

### Follow-up 9 — two edits on E3, W3 and E4

I stopped the naive two-edit walk after a speed check and replaced it with interval pruning under the same edit definition. Two edits at p and q partition an excerpt into three unchanged stretches. Each stretch uses a fixed letter offset, changing by −1, 0 or +1 at each edit. For any equality that violates a required inequality, the stretch membership of the two indices specifies an excluded range of p and q. This eliminates multiple alignments at once. A deletion at an outside boundary is dominated by moving the free excerpt boundary.

The forward and reversed scans in `two.cpp` returned identical minimum costs per projected string. The 24 tiny menus match brute enumeration with per-string edit DP. A further 24 shift witnesses with mixed edits pass. Every zero- and one-edit set equals its earlier counterpart. A separate scan in `checktwo.cpp` fixes the second edit, then jumps the first edit forward only when a specific colliding pair cannot change in the skipped interval. It matched every two-edit string on the 101 distinct runos, including both English endings of runo 24. Runtimes were 218.9 and 196.2 s.

| Panel | Cost 0 | New at 1 | New at 2 |
|---|---:|---:|---:|
| E3 | 1 | 248 | 39,825 |
| W3 | 6 | 2,156 | 419,655 |
| E4 | 5 | 2,157 | 439,929 |

Across all costs through two, E3, W3 and E4 have **no compatible pair** among 221,101,748,539 possible cross products. The position and endpoint indexes agreed in both directions. The additional sparse bitset path passed 20 Cartesian controls with 800 right candidates each. `radius.json` records 51 new pair-by-cost decisions, including comparisons with the other panels, and 46,656 cost vectors replayed by subset recursion. The relaxed minimum was 17 with two remaining cost vectors (193.6 s). This is only a projection onto costs.

### Follow-up 10 — planted excerpts among distractors

All 24 full packets passed both rules with every line available. Each of the 216 true placements survived both local filters. The 48 joins found complete replayable witnesses in ten nodes each, including 30 joins with distractors. Up to 75 placements survived locally in one domain. See `decoys.json` (41.3 s). No key recovery or gate credit.

### Follow-up 11 — why the bound is 18

Write B for the sum of the nine edit costs after replacing every cost above two by two. The pair counts and exact joins prove B ≥ 15. Independently of that calculation, at least two of E3, W3 and E4 need three or more edits, since no pair survives through two. Thus if B ≥ 16 the actual total is at least 18.

If B = 15, one of the 75 compatible anchor pairs is required. None of the three panels can join any of these pairs with at most two edits. All 67,798,650 comparisons failed both by forbidden-letter masks and by checking forward and inverse assignments directly in reverse position order. Hence **all three** cost at least three, also giving at least 18. See `anchor.json` (27.2 s). This uses the same two-edit pools. There was no search for a witness costing 18.

## Limits

The exclusion covers the two held editions under these letter and framing conventions, one source excerpt per panel, one shared permutation per letter, including the relaxation with overlapping rows. The edit bound measures differences from these particular books, without inferring any Eye plaintext. No permutation recovery, gate run, null-based attribution or readable output is claimed. Independent row completion does not prove that unobserved table entries can all be made disjoint. The negative already holds without requiring that. Context-dependent moves, different source material, alternative framing and arbitrary paraphrases remain open.

The full-length question is exhausted, including every in-runo letter offset. The only unresolved searches concern the supplementary weak prefix lengths. Those reached the stated cap. I stopped at the predeclared two-edit depth because additional edit layers could only refine a robustness bound beyond the requested whole-excerpt question. No further full-excerpt placement or subset remains to check. The compact receipts include a manifest of held inputs and generated data. Timing fields may differ on replay.

## Next

No further test of these uninterrupted excerpts is needed. A different named source with independent provenance could use the same filter in about 5–10 CPU minutes for a comparable line menu.

WORK_SUMMARY id=W652 verdict=NOTHING readable=no gate=none eye_data=yes minutes=48
