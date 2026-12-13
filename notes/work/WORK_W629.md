# W629 — Test a place and ritual announcement as a repeated entry form (Codex worker, GPT-6, 2026-12-13T21:33:14Z–2026-12-13T21:42:36Z UTC)

## Result
Neither constructed announcement pair fits the Eye payloads under the required shared bindings.
Both letter openings fail even in isolation. Whole words give 25 equal-offset pairs that pass separately, but none keep the repeated location.
Of 124 matching seven-word suffix pairs with room for both openings, every pair shares too many opening symbols.
This rules out the printed forms under the specified equality rule. It leaves other record grammars open.

## Test as fixed before running

W629, Batch 30 C and E. G2213 F2213-12 gives fragments from the Sauna Update and a separate hotfix. These are constructed entries, not quotations of two intact announcements. Targeted searches for I2261-5, the phrases, header slots and repeated entry form in notes/IDEAS.md and data/research-map.json found the unrun grammar proposal and source gathering, no exact screen. W615 tests a different line. Reuse its scripts/work/W615/crib.py physical reconstruction, CSV/corpus checks and pattern routines.

Take A NEW WELL HIDDEN BIOME (A) or NEW WORK IN PROGRESS AREA (B), then DEEP UNDERGROUND (place), then MAKES A SECRET RITUAL EASIER (action). NFC uppercase alphabetic letters concatenated or printed whole words. Mark even copies in runs across boundaries within each entry, reset between entries. Natural panel order, ascending full-body ranks, remove raw index 0 and retain body 0 (66) outside payload. All coordinates below in body indices. For both modes try all 72 ordered distinct panels at 1, at 24, and separately every common start ≥1 fitting both entries, including the anchors. Count overlaps in their respective arms.

Compare first-occurrence indices on A then B to explicit pair equality and inequality. Count complete hits, first conflict by entry and slot, longest prefixes with coordinates and conflict pair, single-entry and simultaneous unlinked passes. Count distinct token types common to both openings and those reused between an opening and the other entry anywhere, also realized within consistent prefixes. Check 24 synthetic pairs per mode across start, interior, last and post-24, and 24 corrupted pairs per mode including cross-only contradictions.

A zero rules out only that exact form for the stated placements and one bijective pattern. Use six joint hit totals with 999 N independent panel payload permutations rejecting adjacent doubles including the head join and 999 text replicates. Shuffle each distinct word's letters once in first appearance order A then B, reuse throughout. For words shuffle each opening then place then action separately, sharing fixed slots. Rebuild flags. Seed Python Random with big-endian SHA256(W629|arm|i), i=1..999, arms N, letters, words. Repeat full menu, inclusive plus-one upper tails, Holm .05 over six maxima of paired p-values (require both controls). Only significant compatibility merits a lead. No fitting, gate or decryption. Files owned only under the assigned W629 paths.

### Follow-up 1 — independent replay, arbitrary starts and word order

After the six zeroes, independently parse CSV and code runs by a state machine. Check every slot and best tie in both directions via pairs, including each single window. Give B-first counts, and for all unlinked full pairs separately check opening/opening, opening/fixed and fixed/fixed consistency. For the one deepest word miss inspect all shared and changed-slot constraints, not just its first error. Check word-order robustness exactly at arbitrary independent starts in distinct panels. For every permutation of words within each slot shared on the suffix, the seven suffix glyphs must be identical across entries and distinct internally. Count all such pairs and all compatible orderings, independently verify via direct comparison. Use planted edge cases. Further relax by allowing arbitrary five-word introductions on both sides (no tests on those words), and arbitrary displacement of the fixed suffix. Count exact suffix matches alone for both tokenizations at every possible pair of starts, even without room for introductions. Report maximum common run and how often the repeated suffix is compatible in isolation. These are deterministic necessary conditions, no new statistical lead from relaxed hits.

### Follow-up 2 — free gaps and an insertion bound

Allow arbitrary unscored gaps independently between contiguous openings, place and action. Preserve the order of slots and the joint bijection. Count every geometry for printed words and all within-slot word permutations. Enumerate identical action and place occurrences, then opening windows, and independently replay by enumerating the two slot starts in one panel and looking up the other. Diagnose whether any geometry even allows the two introductions to share exactly one word. Plant an unequal-gap example. For letters bound arbitrary intervening glyphs even inside words via the longest common subsequence of each pair of payloads. A common 39-letter suffix requires ≥39 shared positions in order even if words move within slots (the first D after a reordered opening could change flag, so also check ≥38). Verify by independent bitset and grid DP. These are necessary tests only. No fitted mapping or inference on successes.

### Follow-up 3 — check what the two gapped word hits mean

Record all gapped printed witnesses as slot starts, verify directly from CSV and physical rows. Compare the total to all 500 equally weighted within-slot word equality patterns (NEW positions, opening A position and action A position), also 999 fresh N and 999 controls fixing body [0,24) plus all cross-panel identical five-glyph runs and shuffling the remaining payload in each panel without doubles. SHA256 as above with gapN, gapFixed. Replay the entire printed gapped scan on each. Report inclusive tails as exploratory diagnostics only, no promotion for this post hoc relaxation. Complete the insertion bound by trimming the obligatory 19/21 opening cells before suffix LCS on all ordered pairs (a quick check on the high-LCS pairs gave ≤28). Replay the corresponding word test with no gaps to reconcile both enumerations.

### Follow-up 4 — how many shared words can the changed openings support?

Measure the contiguous word-prefix limit after both complete five-word openings at equal or independent starts. For each k=0..7 require exactly the first k fixed words, try printed order and any within-slot order, count geometries once each. Keep NEW as the sole common opening type and A as a repeated action word if present. For reordered partial action allow A to be absent only if the unseen part can hold it. Verify surviving longest prefixes via independent equality-pattern enumeration. At k=7 characterize all preceding five-word pairs for the 124 suffix matches by positional agreement, number of shared types and opening uniqueness. This tests whether changing other vocabulary with the same opening structure can rescue the form. No statistical claim from partial matches.

### Follow-up 5 — source hyphens

The original F2213-12 wording has well-hidden and work-in-progress. Close the word-boundary ambiguity by independently retaining or fusing all three printed hyphens (eight segmentations including the baseline, changing opening widths but no letters). Reuse all 178 exact seven-word candidate pairs, testing independent starts, equal starts, and both anchors. Count all printed and reordered survivors for each by opening overlap and corresponding A, NEW reuse, then verify by explicit pair constraints on the finite set of distinct equality patterns. Include a distinct positive and a forced contradiction per segmentation. Structural robustness only, no new lead from expanded choices. A zero covers these hyphen decisions, not arbitrary contractions.

### Follow-up 6 — control and cross-binding audit

Independently regenerate every primary control with the same draw order. Precompute within-window repeat links, compare every local pattern in full where needed and join by offsets with explicit cross-pair checks. Verify the zero null totals and exercise both cross-only error directions (split a shared type, merge two exclusive types) on valid local patterns in both modes. Tabulate cross-binding successes even beyond first failure for the 25 unlinked word pairs. Diagnostic only.

## What was run

From the repository root, run each script with Python 3 and bytecode disabled. No external dependencies or downloads. Files of the same stem in results/work/W629/ are JSON receipts.

```sh
for step in screen replay gaps controls envelope hyphens audit
do
  python3 -B "scripts/work/W629/$step.py"
done
```

Measured successful runs in that order took 12.88, 1.47, 1.09, 17.60, 12.35, 4.57 and 27.26 seconds (77.22 total). Before the gap run reached Eye data, the installed Python lacked int.bit_count in the plant check. Replaced that call by counting ones in binary. No other change to the test. The physical checks used data/derived/messages.json, data/derived/trigrams.csv and scripts/corpus.py via W615. Replay read CSV values independently. Payload lengths were 97, 101, 116, 100, 135, 122, 117, 118, 112. Each printed A/B has 58/60 letters or 12/12 words.

## Results

All 10,577 arm placements (10,289 after removing the two duplicated anchors per mode) failed. In this table, separate means both full entries passed at this placement with no cross-entry conditions. Prefix counts positions before the first error in A followed by B. O, P, R denote opening, place and ritual action. Blank categories have count zero.

| Mode | Body start | Pairs | Separate | Joint | First failing slot | Best prefix (ties) |
|---|---|---:|---:|---:|---|---:|
| Letters | 1 | 72 | 0 | 0 | A.O 72 | 5 (72) |
| Letters | 24 | 72 | 0 | 0 | A.O 72 | 5 (56) |
| Letters | All equal | 3,451 | 0 | 0 | A.O 3,451 | 7 (20) |
| Words | 1 | 72 | 0 | 0 | A.R 72 | 8 (72) |
| Words | 24 | 72 | 0 | 0 | A.O 16, A.R 56 | 8 (56) |
| Words | All equal | 6,838 | 25 | 0 | A.O 418, A.P 756, A.R 5,603, B.O 60, B.P 1 | 17 (1) |

- Single-entry letters passed 0/505 A and 0/487 B. The best A prefixes had seven letters at E1 and W1 body 39 and E2 body 44. For example E1 at 39 merges the initial A and flagged second L at 46. B reached ten at seven sites. Reversing evaluation order puts all 3,451 first failures inside B's opening.
- Single-entry words passed 8/919 A and 431/919 B. A passed at E1 29, W1 29, E2 34 and 97, W2 7 and 61, W4 23 and 55. B simply needs twelve distinct values. At start 1, A and B passed on 0 and 2 panels, respectively. At 24 they passed on 0 and 6. With B first, all-offset failures were 418 B.O, 756 B.P, 2,483 B.R and 3,181 A.O.
- At both anchors a longest A miss on E1 loses the E repeat at relative 2 and 5 for letters, or the A repeat at 0 and 8 for words. The unique deepest joint word placement is **E2 and W3 at body 34**. NEW agrees at E2 35 and W3 34. DEEP fails at E2 39 versus W3 39 (56 versus 4). Only NEW and MAKES agree among nine required cross-entry pairs. In screen.json each tie gives panels, common body start, zero-based earlier and failing indices in A+B and conflict kind. The single lists give all hits and best ties. replay.json stores both full windows for the deepest case.
- Distinct shared types between openings / touching either opening across entries / anywhere are 7/15/19 for letters and 1/2/8 for words. The shared opening letters are A, E, I, N, O, W and flagged W. A's opening shares 10 types with all B and B's shares 12 with all A. For words these counts are 2 and 1. The best realized counts before first conflict are 0/0/0 for letters and 1/1/1 for words. Among the 25 unlinked word pairs, even counting beyond conflict, 1 reproduced NEW, 0 reproduced the article A, 4 reproduced one fixed word and 21 reproduced none. All coordinates are in audit.json.
- Each of 999 N and 999 text replicates per mode produced zero joint hits across all three placements. All six raw and Holm upper tails are 1. This statistic is at its floor. The contradiction is deterministic, with no evidence for statistical depletion. The primary 48 positive and 48 corrupted controls passed, including 24 cross-only corruptions. A further 27 shared-type splits and 16 exclusive-type mergers passed both local tests and failed jointly as intended. The previous-occurrence replay agreed on all null totals.

### Follow-up results

1. **Independent starts.** The longest exact common run was 23 glyphs, at body 1 on each pair of E1, W1 and E2. The 39-letter suffix alone had no local hit, best prefix seven. For words, 803 single seven-distinct windows gave 178 ordered identical pairs. Of these 124 fit both preceding openings, all at equal starts. No order survived out of 120 × 120 × 2 × 120 = 3,456,000 within-slot permutations. There are just 500 different equality patterns, each realized 6,912 times.
2. **Free gaps.** Across 72 ordered pairs, two exact LCS algorithms gave a maximum 49 before reserving openings, then 28 after allowing the required 19 and 21 cells for them. Even the last 38 identical suffix positions cannot fit with arbitrary unscored insertions. For words 132 matching action pairs with room gave 954 place/action combinations, 858 with seven distinct fixed values. Among 58,642 resulting opening placements, 57,160 had locally distinct openings, 12,684 shared one type and 382 put NEW correctly. There were 1,726 geometries compatible with some order (11,930,112 order/geometry pairs) and two printed matches.
3. **Gapped controls.** Slot starts (opening, place, action) were E1 (30,36,42) with W1 (31,36,42), or both places at 37. These reuse the same action and openings. Both require unequal opening offsets and unequal first gaps. The two-hit upper tails were 1/1,000 for N, 89/1,000 fixing the shared runs and head, and 162/500 across all word-order patterns. The latter two comparisons explain why the N result alone carries no weight. No readable output was inferred from these anonymous compatibility witnesses.
4. **Prefix limit.** Counts below include only geometries fitting the tested prefix. With independent printed starts only E3 44 and E4 78 reach both location words. They fail on MAKES. Among the 124 complete suffix pairs, 114 had identical five-distinct openings, six identical openings containing four types, and four different openings sharing two types. None can encode two five-distinct openings sharing only NEW, whatever the other words are.

| Fixed words after openings | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Equal, printed | 66 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Independent, printed | 7,521 | 86 | 1 | 0 | 0 | 0 | 0 | 0 |
| Equal, any order | 1,684 | 22 | 4 | 4 | 2 | 0 | 0 | 0 |
| Independent, any order | 188,024 | 2,064 | 28 | 4 | 2 | 0 | 0 | 0 |

5. **Hyphens.** All eight fuse/split choices gave zero complete contiguous hits even with independent starts and all orders. Depending on opening lengths, 124 or 130 suffix pairs had room and 0–3 passed the sole-common-opening-type condition. All eight planted and eight corrupted checks passed.
6. **Independent controls.** Results are included with the primary counts above. No caps, unfinished placements or selected decryptions.

## Limits

This tests the equality pattern of the constructed entries with a single shared token alphabet. The conclusion depends on one token per glyph, forward order, full containment and exact reuse. It does not settle the broader header-grammar idea, other wording or state-dependent encodings. The gapped matches are exploratory. All nine panels were already public. No key was fitted and no gate was attempted.

## Next

None within W629. The exact menu, displaced starts, word orders and source hyphens are exhausted. Free gaps already give dependent coincidences under ordinary word orders. Further variants would require new wording or a different binding rule, so I stopped early.

WORK_SUMMARY id=W629 verdict=NOTHING readable=no gate=none eye_data=yes minutes=9
