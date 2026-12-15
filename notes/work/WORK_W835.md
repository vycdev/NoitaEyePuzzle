# W835 — Shuffle from the read slot to one end of the pack (Codex worker, GPT-6, 2026-12-15 06:01:56–07:01:04 UTC)

## Result

Neither Kalevala book supplied an E1/E4 pair under the interval shuffle.
E1 alone stopped at 21 characters in English and 20 in Finnish. E4 reached 20 at 22 different offsets across the books.
One shared table worked for at most 12 characters on both sides. Even the shorter 24/20 openings require at least five edits in total at these starts.
This rules out the specified passages under this rule. It gives no reading and leaves other sources and shuffle rules open.

## Test as fixed before running

Tier 1, W835 and queue batches 46, 47 and 58. All nine panels have been seen. This is a necessary-condition test on supplied text. Count compatible offsets and keep any assignments in memory only. No fitted recovery, unprovided text, gate or significance claim.

**Prior overlap.** Targeted searches of notes/IDEAS.md and data/research-map.json for reader-specific shuffles, tail shuffles, Fisher–Yates, interval shuffles and Kalevala found a whole-tail RNG practice study (128 packets), keyword-derived fixed moves per reader and fixed Kalevala mappings. [W714](WORK_W714.md) shares two fixed moves, [W822](WORK_W822.md) reverses stored rows and [W823](WORK_W823.md) adds a singleton call on fresh lists. I found no test of a permanent end choice on a live interval with a path-dependent draw count.

**Inputs.** Compare data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order with a reconstruction from the digits of data/derived/trigrams.csv. Check c1,c2 = 66,5, common c1..24 and c1..20 starts of triples one and three. Rebuild results/work/W671/deck.json from identity with s = 234899046, p = 2147483647. Before each call set s = 16807s mod p. Draw R(n) by rounding (n−1)s/p to nearest. Swap i with R(i+1) descending from 82. B and continuation are D9 after nine draws at 1465118639, D after 82 at 278659395 and D after one further R(1) at 1914101305 (D1). Check c0 at slots 74..82. Reset B and stream per panel at raw c1, separately at c3 with the retained c2 card exchanged with the top. Keep earlier fields verbatim and c0 external.

Take both complete local data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately including front and back matter. NFC uppercase, collapse runs outside A–Z (also ÅÄÖ for FI) to one space and trim. Space is a letter. Take all ordered E1/E4 pairs of word starts with 64 characters available in one book, including identical passages and equal offsets. No wrap.

**Rule.** At each letter emit the current card in its permanent slot r in 1..82. Distinct letters require different slots. Exchange r and zero, then shuffle the current cards of either 1..r or r..82 inclusive, a permanent bit per letter. Number in increasing slot order from zero. Exchange local i with R(i+1) descending from the last index to 1, optionally through zero throughout. Cost is size minus one or size respectively, including singleton intervals. No tail rotation. The 3 matched starts × 2 frames × 2 costs × 2 books give 24 cells. Filter by the slot forced by each requested card, rejecting zero, checking all letter equalities and inequalities, branching only on a new end bit. Restore names and require one consistent injection and end table for both starts at lengths 24/20, 40/40 and 64/64. Keep terminal choices and count pairs once regardless of multiplicity. Any partial table extends to unused letters with spare slots.

Use W714 inputs, search, deck, join and verification conventions and W721 M. Compare physical swaps and sequential generator states with an independent inverse-position walk using explicit interval swaps and jump-ahead by accumulated costs. Verify rejected paths and joins as well as successes. Require exact forward replay of surviving pairs. Stop at 50 million visited branches and two million distinct joins per cell, 1,800 CPU seconds per route on Eyes and 600 on comparisons. A cap, discrepancy or failed control leaves that scope UNKNOWN. NOTHING requires completed, cross-checked absence of any 64/64 pair. Compatibility alone is UNCLEAR.

**Controls first.** Exhaust small decks against direct forward enumeration. Plant 48 bilingual practice pairs across settings, checking both singleton ends, late first occurrences including terminal bits, unequal costs at equal clocks, duplicate starts and end-only join conflicts. Check batch 47's X₄ with 2,000 random 80-character windows per book and k = 1..4, cycling settings, uniform injections and fair bits. Replace k characters at offset 20 by a same-book run differing at both ends. Predict that four equal outputs will seldom return within four positions, especially when cumulative costs differ. Record first run start from 1 through 40, censor longer waits. Repeat the 24 decisions on the first 1,000 eligible starts per book on Eyes, eight common uniform body relabellings (c1 onward, c0 intact, c3 uses the changed c2) and eight common uniform permutations of slots 0..73 (keep 74..82), without changing generator instructions. Use Python Random streams labelled W835 and arm. These comparisons are descriptive.
Fixed 2026-12-15 06:03:18 UTC.

<details>
<summary>Follow-up protocols fixed before each run (1–18)</summary>

### Follow-up 1 — How far can one table carry both passages?

The two routes agree on no E1 at 24. At the original 24 cells and 64-eligible word starts, maximize equal supported length t on E1 and E4 under the original rule. Compare with sharing only the readers while giving each panel its own permanent ends. Also extend E4 alone to 64 and locate any 20 hits relative to verse versus other material, without quoting them. These diagnostics cannot promote a short match. Descend until a witness, since longer support implies shorter. Group identical prefixes for existence. Check positive pairs in memory by re-encryption. Check failures both by posting lists on named bindings and by independently partitioning on common letters with bit-sliced tests. Dropping the end from the cross-panel comparison leaves the individual move paths unchanged. Compare to direct joins on small cases and include bilingual planted positives. Keep the primary visit and individual join caps per cell, excluding grouped operations on whole sets. Allow 600 CPU seconds per route.
Fixed 2026-12-15 06:07:43 UTC.

### Follow-up 2 — Any starting point, any spacing, either direction and changing ends

Allow every substring of either stripped book in either direction, with arbitrary spaces inserted anywhere, including before, after or next to another space. Include the all-space corner. Each panel can choose its own direction, spacing, start, readers and end at **every occurrence**, retaining an injection within that panel. Keep both global draw costs and the original matched stops and frames. This contains the original local tests. Find the longest local support through 32 at E1 and E4, also recording the restriction to permanent ends. A checked maximum under 32 suffices for absence at 64. If 32 survives, report only a lower bound unless extended. This is a feasibility bound, with no text inference or statistical comparison.

As in W714 spacing, if a space occurs it occupies one whole equality class of readers. Carry all possible choices as the deck moves. Require the remaining pattern to be a prefix of some stripped suffix, including truncated suffixes. Compare physical previous-gap indexing with independent first-use indexing on inverse positions, verifying surviving and rejected counts. Check short cases against all placements of spaces, and check full bilingual planted cases with runs of spaces, both ends and changing moves. Cap each traversal per panel/setting/book/direction at 50 million path visits and total CPU per route at 600 seconds. A cap cannot exclude anything.
Fixed 2026-12-15 06:09:27 UTC.

### Follow-up 3 — A hidden block of preliminary draws

A deck program could build other tables before using the live pack. Cover zero through 83 × 82 = 6,806 extra calls inclusive from **each** matched continuation, spanning up to one complete 82-draw shuffle per card, including intervening phases. D1+q and D+(q+1) coincide. Test E1 alone, original eligible word starts in both books. Keep an injective reader map. Permit ends to vary at every occurrence and record the permanent subset. Keep the two cost conventions, frames and reset decks. For each phase bound the longest local match through 32. No match at 32 suffices for no 64/64 pair, independent of E4. This says nothing about an arbitrary generator state.

Compare two traversals. One uses sequential draw indices, physical subarray exchanges and previous-occurrence distances. The other precomputes where the shuffle sends each position by jump-ahead, tracking only cards still to be read and using a first-occurrence index. Both can pool the two books by equality pattern. Compare per-phase prefix counts, failures and maximum lengths. Verify short paths and bilingual full-size plants at interior and boundary phases including deliberately varying ends. Include phase zero as a check against the primary. Keep 50 million visited branches per setting and limit each route to 1,200 CPU seconds. If incomplete, report exact common coverage and leave the rest UNKNOWN.
Fixed 2026-12-15 06:12:11 UTC.

### Follow-up 4 — Could three changed characters rescue a 64-character passage?

For the original 24 cells, test E1 and E4 separately under up to **three in-place substitutions per supplied passage**. The largest number of distinct characters in any eligible 64-window is 24 in both books. Through the read introducing the 24th distinct reader, or through 64 if earlier, require at least d−3 distinct supplied letters when there are d readers. Then require an injective correspondence after dropping up to three aligned positions. If still possible, continue the forced reader walk to 64, retaining just passing offsets and stopping at alphabet width. No fill-in or naming of substituted positions. An empty set proves a lower bound of four changes on that side. No conclusion about gaps or different editions.

The match test on two equality patterns is equivalent to covering every conflicting pair of positions (equal on one side only) with at most three deletions. Compare a recursive conflict cover with a distinct implementation counting forced losses per symbol and enumerating small omissions or bipartite matches. Traverse the permanent ends by physical and inverse routes. Include all exposed prefixes in the visit budget, less than 50 million visited branches and two million distinct cross-panel joins per panel/setting (no cross joins needed here). Allow up to 600 CPU seconds per route. Compare exhaustive short patterns with direct namings, check bilingual planted substitutions including changes near 64. If a necessary filter survives without full checking or a cap is reached, leave that part UNKNOWN. Count each offset once.
Fixed 2026-12-15 06:16:43 UTC.

### Follow-up 5 — A grouped check of the short-prefix boundary

The first Follow-up 1 program timed out after 600 seconds with its output still buffered. That attempt is UNKNOWN. Keep the same hypotheses, thresholds, controls and per-cell branch and join limits. Change the algorithm. For large posting searches first partition the right side by an early bound letter. A left row using this letter may search only the identical value, and a left row without it may search all its values. Recurse on a few letters before consulting the exact directory. Compare against W714's independent adaptive partition and bit-sliced method. Replay the final positive and require checked failure at the next length, or leave the boundary UNKNOWN. Record progress by cell. Cap this new check at 480 seconds.
Fixed 2026-12-15 06:18:59 UTC.

### Follow-up 6 — Can a few letters follow a different singleton convention?

Keep the matched starts and two frames, 64-eligible word starts and permanent ends. Let up to **two distinct letters per panel** take the opposite singleton rule to the rest. The two defaults are always omit and always include. This includes arbitrary identities of the exceptional letters, including space or unseen letters, with no constraint that the panels share their tables. A letter's effective cost must still be constant on all its uses. This combines W823's varying call count with the live interval. Test both sides separately through 32. Report the maximum reached by zero, at most one and at most two exceptions. Require exact agreement at zero exceptions with the corresponding earlier bounds.

Compare a walk binding the exception flag when a reader first appears and an independent traversal using the ordinal numbers of the first appearances at which the default changes. Verify both histories against direct small enumeration and bilingual examples including a late exception. Any verified upper bound below 32 rules out a 64-character explanation with those exceptions, without excluding all letter-dependent costs. Keep 50 million path visits per side, book, default, stop and frame, 360 CPU seconds per route. Pool identical patterns if convenient. No extra inference from longer short matches.
Fixed 2026-12-15 06:22:08 UTC.

### Follow-up 7 — Include missing and extra letters

At the original eligible starts, test whether **any three insertions, deletions or substitutions in total per panel** could explain a 64-character read. A source excerpt may end early or run on by up to three characters where available. No change of start and no wrap. Keep the primary deck, framing and permanent bits. The two sides need not share anything. Use a necessary condition only.

At a prefix of t outputs let c count distinct supplied letters in the first t and d count forced readers. If s source symbols have been deleted, at least t−3+s outputs must be direct matches and they use at most c+s letters. Hence at least t−3−c matches must have an earlier matched occurrence of the same letter. For such an output at j, some earlier i with the same reader must admit equal source letters at positions a<b with |a−i| + |(b−a)−(j−i)| ≤ 3. Count every j admitting any such i, even if different pairs need different alignments. Equivalently, d plus the number of repeated positions without any such partner cannot exceed c+3. This also covers a free ending. Check this bound on reaching 24 distinct readers, then at every further step, and at 64 even if 24 never appear. No need to choose the last end when rejecting a reader.

Use direct swaps and inverse positions independently. Compute admissible partners forward from target pairs and backward from equal source pairs. Validate the implication against exhaustive short alignments and changed bilingual controls. A verified empty relaxation proves at least four edits per side. A surviving relaxation, cap or disagreement leaves the question open. Keep 50 million visited branches per cell and side, 600 CPU seconds per route. No names for edited letters and no extension beyond 64.
Fixed 2026-12-15 06:26:00 UTC.

### Follow-up 8 — Can two small corrections on each side repair just the 24/20 openings?

Return to the **short** shared openings. At original eligible word starts, test whether each excerpt can be within two insertions, deletions or substitutions of a supplied passage (source length n−2 to n+2). The bound on 64 alone cannot settle this. Keep the primary settings. Stop at 24/20. Project edits as in W714/punctures.hpp. Delete two positions in the first n+2 source characters, using trailing deletions as free padding. Align remaining positions to all but at most two holes on the output side. In each gap a deletion and a hole together can be one substitution. Require the sum over gaps of the larger of the two gap counts to be at most two. Hold every reader and end constraint through holes.

First check the weaker join requiring just the named letters' readers to agree and be injective. For any hit also require agreement of all end choices including the hole readers and enough letters for the entire union of readers. No naming of holes. Compare independent previous/first occurrence projections with physical/inverse walks. Use posting lists on one route and precomputed forbidden combinations on the other. Compare with all edit templates, tiny direct checks and bilingual edited examples. Require inclusion of all original paths. Keep 50 million path visits and two million individual joins per cell after set filtering. Allow 720 seconds per route. Only a verified empty strict join proves one of the two openings needs three or more edits. This test makes no claim that three suffice.
Fixed 2026-12-15 06:29:21 UTC.

### Follow-up 9 — What if all the changes fall on one side?

Test the remaining distributions of **four total edits** across the 24/20 openings at the same starts. Use ≤1 on one side and ≤3 on the other, or zero and ≤4, in both orders. These and Follow-up 8 cover every split. On the less changed side index the supplied text with at most one edit, retaining use of a reader and its end even for an unnamed position. Group by occupied readers and their ends. At most 27 or 30 readers may be used in the union. For each compatible history on the other side keep the named bindings of the first side. Allow any unnamed reader to take any remaining name independently at every position as a relaxation. If the distance filter passes, check full shared injectivity before calling an alignment compatible. Do not assign new text to holes.

At least one of k+1 disjoint blocks must survive k edits unchanged, displaced by at most k. Test that necessary condition with two different sets of cuts and opposite indexing orders, then check edit distance by bit operations and by the farthest matching position on each alignment diagonal. Check controls with known shared tables, edited inputs, strict refusals and small edit enumeration. Verify both the physical and position traversals. Limit each order and split separately to 50 million visited branches and two million individual joins after set filters per cell. Allow 600 CPU seconds per route. A five-edit lower bound needs verified rejection across **all** splits. Keep any incomplete scope UNKNOWN.
Fixed 2026-12-15 06:32:01 UTC.

### Follow-up 10 — Could one whole word be different?

At each original eligible word start, remove **one whole source word of any length**. Allow zero through eight consecutive unconstrained reads in its place and optionally skip its following space. The rest of the text must agree exactly with the supplied excerpt. This covers complete deletion and substitution by any one word up to eight letters, even when the change shifts all later positions. Require enough supplied characters for the rest of a 64-character read. This is a relaxation only. Ignore what the untrusted positions contain, retain their effect on the deck, draw consumption and permanent ends, and require the remaining letters' equality pattern. No names assigned to untrusted positions. Keep the 12 original stream settings. Test E1 and E4 separately on both books.

The first changed position must be within the longest unchanged local prefix already verified, hence at most 21. Index the source with the specified word excised. During the untrusted reads keep changing the pack but pause the equality check. Compare the maximum supported length through 36 with a second method that omits that span in the position history. Use direct word tokenization versus boundary scans, previous versus first occurrences and separate deck representations. Pool books by pattern. Check all placements on small supplied strings and bilingual examples including the first word, deletion and a length change of eight. Limit each (changed position, number of untrusted reads, panel, setting) to 50 million visited branches and each route to 900 CPU seconds. If no history reaches 36, no such correction can explain 64. A survivor is only a relaxed prefix. This question does not cover multiple changed words.
Fixed 2026-12-15 06:36:41 UTC.

### Follow-up 11 — How much can the actual E4 matches support?

Keep **every** E4 opening match at the original 64-eligible starts. For the other side, allow E1's first 24 letters to come from **any** substring of the same book, or be spliced from any number of its substrings. Bound the changes even without a word-start constraint. Require permanent ends, reader injectivity and the union width 27 or 30 when carrying E4's constraints through E1. Compute the longest possible single unedited fragment, and a lower bound on the number of pieces allowing a fresh naming of the as-yet unnamed readers per fragment. Separately lower-bound edit distance to any one substring by allowing each use of an unnamed reader any unclaimed letter. These relaxations can only reduce the required changes. A reported minimum need not be attainable under one shared table.

Use W714's bounds.cpp with independently produced reader histories and E4 bindings. Check forward and reverse fragments, greedy segmentation versus dynamic programming and bit-vector versus scalar edit distance. Verify small cases by direct enumeration and exercise both positive and negative controls. Check the original path totals and Follow-up 9's projection. Independently enumerate all three-edit alignments for that follow-up's single relaxed Finnish hit to verify its exact rejection. Same per-cell limits, 480 seconds per route.
Fixed 2026-12-15 06:39:39 UTC.

### Follow-up 12 — How unusual are the one-sided matches?

The restricted comparison had only one matched E4 start in all 16 rearrangements and none on Eyes. It gives little context for the 43 full-book setting/offset hits. On **every** eligible start, rerun the primary 24 cells on 199 body relabellings and 199 deck-head permutations using the original W835 streams continued, including the first eight of each kind. Compare the number of E4 setting/offset hits at 20, the E1 count at 24, and the maximum single-sided length through 64 across both sides. Count offset duplicates. Recheck Eyes and all comparison cells by both routes, including any joint tiers, checking full-menu totals. Use inclusive ranks and medians descriptively only. E4 was chosen after seeing it, and an isolated result cannot change the primary verdict. Keep the primary visit and join limits. Allow 600 CPU seconds per route on comparisons.
Fixed 2026-12-15 06:41:11 UTC.

### Follow-up 13 — Does the choice of end explain slow returns?

Replay all 16,000 practice edits, then reuse the **same texts, edits, slots and settings** while changing only the end policy. Compare the original fair bits with always left, always right, nearest end, farthest end and a fair common end for each adjacent pair of slots (use the bit originally drawn for the lower slot of each pair, with independent W835/pairs bits for an absent lower slot). The two intervals have different sizes for every reader. Predict that shorter intervals make four equal outputs more likely to return within four positions, and that unequal cumulative costs need not prevent short returns. Record the same X₄ summary by language and edit size, conditional on equal versus different costs, plus any cases of equal full state at the end of the edit or a return of 13 within four. No real-text inference. Cross-check all practice histories via physical swaps and inverse positions, including equality of generator states. Verify algebraically whether identical continuations can restore full state after divergence. Cap at 240 seconds.
Fixed 2026-12-15 06:43:29 UTC.

### Follow-up 14 — Can the same filters identify the right starts in full books?

The first 48 planted positives used small lists with duplicate offsets. Now place 48 new supplied pairs among all book offsets, two per cell. Require the exact ordered pair, all offsets carrying identical 64-character passages and the actual reader/end restrictions to survive every tier on the generating cell. Include equal offset pairs, duplicate passages, the last eligible start and pairs sharing exactly two letters before a split. Use the same three joins with their original caps. Test the other 11 stream settings for the given language as decoys, using the same supplied sections (a decoy frame changes the starting deck only in this control). Count any survivors at other offsets or settings without assuming uniqueness. Use two implementations and independent forward replay. These are supplied-text checks only. They neither qualify recovery nor change the Eye verdict.
Fixed 2026-12-15 06:44:50 UTC.

### Follow-up 15 — Do repeats alone reject the excerpts?

Test the row's sharp prediction alone. Keep the matched streams and the original 64-eligible starts. Allow **different letters to share a reader** and choose either end independently at every occurrence. Keep only the requirement that equal letters use equal readers within one passage. This is a relaxation of the primary test and need not be decodable. Track the maximum prefix on each side up to 32. A verified upper bound below 32 rules out a 64-character explanation before using reader distinctness, permanent ends or the other panel. No table or text inference.

Index previous occurrences in one direction and first occurrences in the other. Retain every possible split of a reader's occurrences into separate supplied names. Verify with all binary end histories on short cases and bilingual examples using repeated and colliding readers. Compare physical and inverse routes. Keep 50 million path visits per side and cell, 360 CPU seconds per route. Separately replay the sole alternate-setting 64-pair in the full-book control and check if the two initially swapped cards stayed unread throughout.
Fixed 2026-12-15 06:46:24 UTC.

### Follow-up 16 — Does the repeat-only 24 hit carry over to E4?

Only English D at c1 with the final singleton call reaches E1 length 24 under Follow-up 15, with four paths counting terminal choices. For that one cell take all 24/20 local hits. Count distinct offsets, reader collisions and consistency of ends for each named letter. Join every ordered pair requiring just equal readers for common names, then also require one common permanent end per name, still allowing reader collisions. Independently retrieve hits by precomputing the source equality masks and directly checking all required equalities against the full forced slot sequence at each retained start. Replay each compatible alignment in memory, count the first reason for each failed join and verify totals against the independent Follow-up 15 populations. Include colliding bilingual plants with both compatible and incompatible readers. No source claim from a local hit. Same caps.
Fixed 2026-12-15 06:47:55 UTC.

### Follow-up 17 — Does the final singleton call depend on the end and length?

A program could use different loop bounds at the two ends or a different bound for short shuffles. Retain the original starts, permanent ends and injection. Independently for **each** end allow every monotone binary rule for the final call as a function of interval size 1..82. Take size ≤ h for h = 0..82, or size > h for h = 1..81, omitting duplicate constants. Thus 164² = 26,896 pairs of cost rules including the two original conventions and opposite constant choices at the two ends. For each of six stop/frame pairs and each book test E1 and E4 separately through 32 at the original 64-eligible starts.

Carry all still possible thresholds together. Compare closed integer intervals on live cards to explicit threshold sets on the position walk. Verify all pairs on small cases, cycle the four directions on bilingual positives and check constant policies against earlier individual results. Keep 50 million path visits per direction pair, panel, book and stop/frame. Cap each route at 420 CPU seconds. If all individual lengths are below 32 then no 64/64 pair can be supported by this class. Keep incomplete coverage UNKNOWN. No conclusion about free letter-by-letter timing.
Fixed 2026-12-15 06:49:47 UTC.

### Follow-up 18 — How many glyphs are needed to reject every offset?

Make the primary negative independently checkable with standard Python and the two public books plus the CSV alone. For each side and eligible offset compute the **largest** prefix supported anywhere among all 12 matched deck settings for that book. Compare all 48 individual maxima with the two earlier traversals. Return histograms across starts and the smallest single length that suffices to rule out every excerpt on each side. Truncate at 22, one past the previous overall maximum. If any offset reaches 22, report a discrepancy instead of extrapolating. Validate the independent path generator on a supplied example. Keep the primary visit caps and a 240-second limit. No join or widening.
Fixed 2026-12-15 06:52:25 UTC.

</details>

## What was run

[Scripts](../../scripts/work/W835/) and [compact results](../../results/work/W835/) use matching names except that `main.py` writes inputs, controls, full and restricted. From the repository root, the successful runs can be reproduced sequentially with the existing Python 3.12 environment and Apple clang++ 21, C++17 at -O3. The last two scripts need only standard Python. To check the primary negative by itself, run just `proof.py`.

```sh
set -e
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/generated/work_W835"
mkdir -p "$TMPDIR"
run_w835() {
    program="$1"
    shift
    "$HOME/eyeloop/venv/bin/python" -B "scripts/work/W835/$program.py" "$@"
}
run_w835 main controls
run_w835 main primary
run_w835 frontier
run_w835 spacing
for mode in controls A B compare
do
    run_w835 phase "$mode"
done
for program_name in radius flags gaps openings split word conditional recheck context returns localize
do
    run_w835 "$program_name"
done
run_w835 localize alias
run_w835 repeat
run_w835 relaxed
run_w835 cutoff
python3 -B scripts/work/W835/proof.py
python3 -B scripts/work/W835/audit.py
```

`common.py` checks W671's deal, W714 inputs and W721's M framing against the public data. `inputs.json` pins the inputs and normalized books. D1 has the same cards as D with the stream one draw farther along. All 12 input tuples differ. In the results, D9.3.1 means the nine-draw stop, raw c3 start and final R(1) included. Randomness uses Python Random with separate W835/ strings per arm, including label and head. The comparison order is English then Finnish, D9 then D then D1, c1 then c3, omit then include.

**Timing.** Measured seconds below cover the recorded runs. Most omit compilation. Some runs overlapped, with at most two heavy processes. The abandoned 600-second attempt is separate.

| Run | Seconds | Run | Seconds |
|---|---:|---|---:|
| Main controls including build | 21.20 | Full and restricted | 1.16 + 2.05 |
| Frontier, grouped | 115.56 | Spacing | 53.41 |
| Phase, CPU by route | 544.89 + 183.86 | Radius, elapsed | 747.98 |
| Flags | 117.14 | Gaps | 117.91 |
| Openings | 197.42 + 165.65 | Split | 47.90 + 37.99 |
| Word | 245.11 | Conditional | 4.88 + 34.16 |
| Context | 461.30 | Returns | 6.54 |
| Localize | 26.59 | Repeat and relaxed | 3.43 + 0.24 |
| Cutoff | 22.96 | Standalone proof | 21.12 |

Radius used 438.13 and 308.53 CPU seconds within its separate 600-second budgets. The short independent alignment check took under eight seconds including build. `audit.py` checks counts across receipts and writes `bulk.json` with sizes and SHA-256 digests of the reproducible larger files. The two preliminary-draw logs match byte for byte, as do the two opening logs. The 32 compact files total 518,216 bytes, largest 284,146. Bulk files stay in the local generated folder.

## Results

### Whole books

| Book | Eligible starts | Distinct passages | Ordered pairs per setting | E1 at 24 | E4 at 20, setting × offset | E4 paths |
|---|---:|---:|---:|---:|---:|---:|
| English | 145,983 | 145,231 | 21,311,036,289 | 0 | 41 | 311 |
| Finnish | 71,536 | 70,726 | 5,117,399,296 | 0 | 2 | 5 |

The 24 cells cover **317,141,227,020 ordered pairs counting settings** by elimination. There were 2,489,294 visits per route, 1,942,821 English and 546,473 Finnish, at most 183,023 in one cell. Every E1 list was empty before the first join. Consequently there were zero individual joins to try and zero possible pairs at 24/20, 40/40 or 64/64. No cap intervened. No candidate plaintext was selected or read as a solution.

The first walk shuffles cards directly and checks the distance to the previous use of each slot against a prefix tree. The second keeps inverse positions, jumps by the sum of interval costs and narrows a sorted list by first appearances. Once the previous end choices are fixed, each requested card forces exactly one slot. Since distinct letters must have distinct slots, the equality pattern of slots must be exactly the equality pattern of the supplied letters. This explains why a whole group of offsets can be discarded together. A missing repeat edge ended 303,693 branches and a missing new-letter edge ended 874,004. None ended on slot zero. `full.json` records the first failed step, per-depth branch counts, offset multiplicities and traversal digests. Both walks checked failures and retained assignments. The two joins used W714 compatibility and a separate check in both directions between names and slots. A last new letter still has two end choices even if the resulting packs agree.

### Where support ends (Follow-ups 1, 5 and 18)

| Book | Panel | Median best length per offset | Maximum | Offsets at maximum | First length excluding all |
|---|---|---:|---:|---:|---:|
| English | E1 | 9 | 21 | 4 | 22 |
| English | E4 | 9 | 21 | 8 | 22 |
| Finnish | E1 | 7 | 20 | 2 | 21 |
| Finnish | E4 | 7 | 20 | 2 | 21 |

The independent Python check reads the CSV and books alone, encodes the order in which distinct letters first appear as base-32 digits, and takes the union over settings before counting offsets. It matched all 48 individual maxima. Of the 43 E4 setting/offset hits, 40 English and one Finnish were in verse. They cover 20 English and two Finnish offsets.

The first attempt at the short joint limit timed out and stays UNKNOWN. The separately fixed grouped check finished. Two methods agreed on both a replayable pair at the boundary and failure one character later. They also passed 24 bilingual practice pairs. With one table, all 12 English cells reached exactly 12/12. Seven Finnish cells reached 12/12 and five reached 11/11. Sharing only the slots while giving the two passages independent permanent ends raised the English maximum to 13 and left Finnish at 12. Thus different end choices alone cannot explain even the short openings.

### Controls and comparison populations

* The small-deck check covered 205,356 cases with three or four cards, all initial orders, both cost rules, pairs of three-character outputs and a two-letter source with duplicate starts. Direct enumeration used 1,248 named tables. The methods agreed on 21,888 cases with support and 80,328 offset pairs summed over cases. There were 1,024,992 slot conflicts and 181,392 end-only conflicts.
* All 48 bilingual practice pairs passed every tier. All 48 versions with the first shared letter's end flipped on one side gave the intended join conflict despite local support. They exercised both singleton ends, unequal draw totals at equal clocks, duplicate passages and new letters at zero-based positions 19, 23, 39 and 63.
* Follow-up 14 put 48 fresh pairs among **all** book starts. Every generating pair, duplicate and supplied table restriction survived. The generating cells gave 153, 105 and 93 ordered pairs at the three tiers. The last 93 were exactly the offsets carrying the supplied passages. The other 528 cells gave 63, 11 and one pair. The lone 64/64 alternative used the same Finnish passage twice at offset 435032. With the supplied sections fixed, D9.1.0 and D9.3.0 exchanged two initial cards that neither passage read. The same table replayed both, so a passing pair need not identify the frame.
* The first 1,000 starts in each book gave 408 cells across 17 packets, or 408 million nominal ordered pairs. There were 6,091,643 visits, peak 21,047. E1/E4 maxima were 18/18 on Eyes, 19/19 over eight relabellings and 19/20 over eight head permutations. The last group supplied the only E4 hit. No pair survived.
* Follow-up 12 used all starts and 199 rearrangements of each kind plus Eyes, 9,576 cells and 1,394,140,913 visits, peak 302,027. No E1 reached 24 anywhere. E4's 43 setting/offset hits compare with 21–61 for relabellings and 21–59 for head permutations, both medians 41. Inclusive upper ranks counting Eyes were 76/200 and 77/200. The best individual length of 21 ranked 200/200 against both ranges of 21–24. These descriptive comparisons give no reason to single out the E4 hits.

### Which changes to the rule help?

Each entry below is a maximum supported prefix in characters, allowing independent tables on the two sides. A slash separates E1 and E4. Visits count a single traversal of the stated menu, with shared work counted once.

| Follow-up | English | Finnish | Visits |
|---|---:|---:|---:|
| 2. Arbitrary spacing, either direction, permanent ends | 26/26 | 25/25 | 95,143,282 including next row |
| 2. Also allow a fresh end every time | 29/29 | 28/27 | shared |
| 3. Extra initial draws, permanent ends, E1 only | 25 | 22 | 6,522,781,940 including next row |
| 3. Also allow a fresh end every time, E1 only | 26 | 25 | shared |
| 6. One letter may change the final-call convention | 23/22 | 21/21 | 290,921,051 including next row |
| 6. Up to two such letters | 23/25 | 22/22 | shared |
| 17. Final call depends on size and end by a threshold | 23/23 | 22/22 | 324,354,126 |
| 15. Equal letters still use equal slots, otherwise free ends and slot sharing | 24/23 | 22/21 | 8,127,348 |

The spacing check covered 96 cells. The preliminary-draw check covered 54,460 distinct settings pooled across books, with D+6807 covering D1+6806. It peaked at 144,392 visits. The two-exception check covered 48 sides, peak 11,777,346. The threshold check carried 26,896 pairs of policies together in 96 groups by direction, peak 6,475,027. Controls included 96 short spacing checks and 96 plants, 72 preliminary-draw plants, 512 small exception checks and 72 plants, and all threshold pairs on six short cases plus 48 plants.

**Why the one 24 fails (Follow-up 16).** English D.1.1 gave one E1 offset and four paths in the last row. Each required two slot collisions and changing ends. E4 had 396 paths at 24 offsets. Every one of the 1,584 combinations disagreed on a slot for a shared letter, even before testing the ends. Direct equality masks gave the same result. Checks included 24 short and 24 planted cases allowing collisions, then 24 compatible and 24 incompatible pairs.

### How much would the passages have to change?

**At 64 characters, at least four edits on each side.** Follow-up 4 found no passage within three substitutions across 48 sides and 1,904,612,856 visits, peak 39,688,438. Conflict covers and independent matching agreed, including 265,716 short decisions and 96 planted examples with supplied ends. Follow-up 7 also allowed gaps. Even the necessary repeat test had no survivor at 64 in 644,502,278 visits, peak 27,319,771. Its latest passing checkpoints were E1 57 English and 55 Finnish, E4 58 and 52 respectively. These checkpoints only bound how far an actual alignment could reach. The bound passed 145,636 short checks and 192 planted examples.

**At 24/20, at least five edits in total for one common table.** Follow-up 8 covered 2,465 alignment templates at 24 and 1,695 at 20. The table counts paths with alignments and end choices. Terminal insertion and substitution can coincide. These counts do not measure distinct passages.

| Side | Zero edits | One edit | Two edits |
|---|---:|---:|---:|
| English E1 | 0 | 4 | 7,710 |
| English E4 | 311 | 190,919 | 60,367,105 |
| Finnish E1 | 0 | 0 | 117 |
| Finnish E4 | 5 | 5,838 | 2,597,812 |

* At most two edits each gave no join even on the known letters' slots alone, in 39,627,294 visits. There were 48 short decisions split evenly and 24 planted positives.
* Follow-up 9 covered 0+4 and 1+3 in both orders, 96 cells and 226,611,387 visits, peak 15,658,587. The controls gave 25 passes in 96 short decisions plus 48 planted passes. One relaxed Finnish D1.3.1 case remained with at most one edit on E4 and three on E1. The full check rejected it. Follow-up 11 independently tried all 53,478 E1 alignment templates for that case. The E4 bindings rejected 53,475 and the other three violated the equalities or distinctness within E1. These splits exhaust four or fewer edits.
* With E4 held exact for 20, only 90 of 311 English paths and five of five Finnish paths allowed an E1 history of length 24 within the alphabet width. Among 379 English and 2,111 Finnish projected histories, E1 needed at least five copied pieces in either language. The longest possible unedited fragment was seven or eight letters respectively. The separate relaxed distance to any one substring was at least ten or six edits respectively. The two methods agreed and passed 180 short checks. These bounds need not be attainable.
* Follow-up 10 changed one whole word instead. Across 4,752 cells, 2,526,913,323 visits and a peak of 9,531,700, neither side reached 36. Both sides stopped by 31 English and 30 Finnish even with up to eight unconstrained reads in place of the word. There were 216 short checks and 24 planted examples.

### Practice edits and returns (Follow-up 13)

With fair end bits the numbers returning to four consecutive equal outputs within four positions of the first change were 7, 3, 0, 0 in English and 6, 4, 0, 0 in Finnish for edit lengths one through four, each out of 2,000. All eight median waits exceeded 40. In 15,967 of 16,000 cases the start of a run was still unseen at 40. There were nine quick returns in 147 cases with equal draw totals and eleven in 15,853 with unequal totals.

| End choice on the same 16,000 examples | Fair | Left | Right | Nearer | Farther | Paired slots |
|---|---:|---:|---:|---:|---:|---:|
| Four equal outputs starting within four | 20 | 30 | 18 | 161 | 2 | 12 |
| Thirteen starting within four | 3 | 1 | 2 | 3 | 1 | 1 |

Shorter shuffles helped visible returns. None of the 96,000 comparisons restored the full state by the end of the edit. After it, identical letters consume the same number of draws on both paths. A nonzero draw gap stays fixed and 16807 raised to any gap from 1 to 324 is different from one modulo 2147483647. With equal generator states the same permutation acts on both packs, so different packs remain different. Visible agreement can therefore coexist with lasting state differences.

## Limits

The decision concerns supplied word starts in these two editions, the two frames, reset packs and matched streams. Each extension changes only the assumptions in its own protocol. The separate extensions cannot be combined into a general exclusion. The edit counts are lower bounds at fixed starts. They do not say how to repair a passage. The rearrangements give context for an already observed statistic. The practice pairs check the filters with text supplied and give no recovery-gate credit. No fitted recovery or new text was attempted.

All requested cells are decided. Further widening would change the draw rules or source assumptions.

## Next

If there is independent reason to suspect a different final-call rule for each letter, test arbitrary permanent flags beyond the two-exception limit, starting with small exhaustive controls and fresh full-size supplied pairs. Allow about 90 minutes and keep capped cells UNKNOWN.

WORK_SUMMARY id=W835 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
