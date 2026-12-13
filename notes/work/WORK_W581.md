# W581 — Test Finnish lines that mark repeated word initials (Codex worker, GPT-6, 2026-12-13T00:08:17Z–2026-12-13T00:40:24Z UTC)

## Result

No Finnish Kalevala crop matched even one payload in any of the four marking modes or the unmarked comparison.
The richest marked crop has 49 distinct tokens. Each panel needs 56–68.
Even allowing a different word order in every line and unlimited marks, at least 247 of 1,018 positions must be ignored for repeated signs to mean the same letter.
The result rules out this continuous verse reading. It gives no plaintext and leaves other sources and changing sign meanings open.

## Test as fixed before running

Fixed 2026-12-13T00:09:17Z before the scan. Tier 1 conditional crib, no fitted key.
G2253 and CHECK_2253 F2253-3 document alliteration and parallelism, without evidence for encoding them. Targeted searches of IDEAS and research-map for alliteration, repeated initials, verse and Kalevala initials and flags found no identical test. I2228-2 motivates whole-pattern constraints, step 876 uses generated partner lines, W547 condenses word edges into one token, W532 tests clocks. Here one spelled letter occupies each position.

- Reuse scripts/work/W532/prepare.py eyes() and scripts/corpus.py to reconcile physical triangles, JSON and CSV. Rank the 83 body values ascending, drop external raw 0 and exclude body head 66. E1 W1 E2 W2 E3 W3 E4 W4 E5 payload lengths 97 101 116 100 135 122 117 118 112. No concatenation. No holdout claim.
- Manifest-pinned Finnish PG7000, W372 runo boundaries, NFC uppercase maximal alphabetic words on each printed line. No separators. Mark if a prior word on that line has the same first k letters (k=1,2, both words long enough), mark initial only (I) or whole word (W). Also plain P. For each of P,1I,1W,2I,2W alternate a flag 0,1,0,... along each maximal identical (letter,mark) run. Compute before slicing, reset flag runs only on token change or runo boundary. Index every complete payload-width window at every letter offset within a runo. Compare first-occurrence codes exactly, allowing independent offsets and renamings per panel. Independently parse words and test equal and unequal pairs, including every hit. No need to compute substitutions.
- Per mode inject 24 crops across all lengths, including runo edges, interior words and nonzero prior context. Use distinct random ranks with legal head join. Break one tie or force a collision in each, preserving no doubles. Require all original locations found and all altered bindings rejected there, agreement on complete scans or UNCLEAR.
- Compare feasible panels and total occurrences by mode on 39 independently shuffled books (uniform word permutation separately inside each line, recompute marks). Also 999 N1 panel sets, shuffle each payload independently rejecting doubles including head. Python Random seeded with SHA256(W581|arm|case) as big-endian integer, arms words and N1 from 1, plants by mode. Compatibility requires nine feasible panels under one marked mode. Zero rules out only corresponding exact template. For any compatible marked mode extend words to 999 per C. Statistical support requires compatibility and maximum hits among compatible marked modes (zero if none) above both nulls by inclusive plus-one upper tails with Holm .05 over two comparisons. No widening for a reading. No inference from short matches.

### Follow-up 1 — Remove the choice of marking rule

Fixed 2026-12-13T00:11:38Z after seeing the original class gap. For every printed-order crop allow **arbitrary binary marking at each letter**, even inside words, with the same alternating flag and any possible incoming flag. Compute the maximum number of distinct tokens possible by letter, using independent identical-letter runs. For a letter with n copies and d disjoint adjacent pairs (sum of floor(run length/2)), one pair can provide a flagged version and two pairs can provide both colours flagged. Test the bound min(n,2+min(2,d)) plus boundary correction for an incoming flag by exhaustive binary assignments on small patterns. For an upper bound always allow one extra class at the left edge, capped by four per letter. Also test the weaker order-free bound sum min(n,4) under any rearrangement of all letters inside a crop. For any internal word permutations of printed lines including partial edges use a separate upper bound by counting all letters of both edge lines in full, even outside the crop. Independently repeat maxima by direct counting. A shortfall excludes even the indicated relaxation, otherwise inconclusive.

### Follow-up 2 — Remove the limit on the number of marks

Fixed 2026-12-13T00:11:38Z. For any number of marks or homophones, a rank must still imply a unique underlying letter. For every original crop measure the minimum cells to ignore for this one-way requirement by summing, within each rank, multiplicity minus largest letter count. Verify minima separately by trying all representatives per rank on competitive windows. Require zero for compatibility. Also compute longest compatible stretches with arbitrary starts on both sides, independently verify by repeated-pair offsets, and compare with full lengths. No significance or reading from short stretches. This does not construct a mapping. Both follow-ups are deterministic necessary conditions, with tiny checks and positive controls.

### Follow-up 3 — Adversarial rearrangement within each line

Fixed 2026-12-13T00:13:00Z. The unrestricted order capacity bound did not close the problem. Keep every within-runo letter start but allow any permutation of whole words independently in each printed line, including clipped lines, with any number of marks. For each rank intersect its attainable base letters over its positions. Compute letter masks by subset sums of other word lengths and verify by enumerating every word order. Count windows passing all intersections and minimize the sum of unsupported cells (per rank take the most frequently supported letter, ignoring competition). Replay by direct letter counting and also the dual counting of all subsets of supported positions. Zero survivors excludes all orders for the one-way rank condition. If any survive, solve for joint line orders by branching and replay separately. Test legal full-size shuffled positives and forced failures. No statistical claim.

### Follow-up 4 — Require one consistent ordering per line

Fixed 2026-12-13T00:14:11Z after eight starts survived the independent-cell relaxation. Resolve them with explicit joint line choices and a separate test via rank intersections on restricted line domains. Extend to the exact minimum ignored cells per panel over all orders and starts. First prune by Follow-up 3. Replace one line's masks with its actual letters and branch with a bound on remaining support. Independently test the final minimum and one less by per-rank allowed-letter restrictions or an independent line-based dynamic program. Check small brute-force cases. If exact minima prove costly, stop after 600 seconds per implementation, retain certified lower and upper bounds separately and mark the unresolved optima UNKNOWN. No mapping or reading. The first Follow-up 3 control hit a subset-size assertion on a large synthetic class. Added the exact all-but-one test for large classes in those controls, then reran unchanged definitions.

### Follow-up 5 — Bound the minimum without enumerating every order

Fixed 2026-12-13T00:16:50Z. Both exact checks reject the eight starts. The simple optimization is expensive, so try a stronger integer certificate for the same fixed loss and verify every bound used for exclusion. Index each occurrence j of a repeated sign by the letters c available there. Give (j,c) integer price p between 0 and S. A supported cell contributes S, split as p for the line and S−p for the repeated class. An ignored cell contributes zero. Sum the maximum price over each line's orders and the maximum residual over each class's common letter, ignoring impossible occurrences. This upper-bounds retained cells even with inconsistent choices. Tighten prices by coordinate updates, split line domains if necessary and verify exclusions by recomputing the certificate independently. Verify attained costs by counting equal cells directly. Freeze a separate 600 second cap for this improved algorithm. Any incomplete minimum stays UNKNOWN. No statistical claims or fixed-key inference.

### Follow-up 6 — Could the signs share an alphabet even in different verse?

Fixed 2026-12-13T00:20:02Z. Keep C and one binary tag per letter, drop all word, line and source constraints. Require one equality convention across each nonempty subset of panels (511 subsets). With unknown crop entry a flagged sign can only pair with an unflagged sign seen immediately before all its noninitial occurrences. For nonempty observed predecessor sets use singleton predecessors only. Pairs must be disjoint. A sign appearing only at starts can instead be flagged by any observed partner, or use an absent partner which saves no base tokens. For D signs and maximum disjoint pair count M, require at least D−M preflag tokens and ceil((D−M)/2) letters. Check by two independent graph recursions, direct exhaustive token partitions on tiny strings and full synthetic flag sequences. Count surviving panel sets and minimum independent conventions needed at 20 letters (this edition) and 29 (expanded Finnish chart). No partner list, key or significance. This extra shared convention is not assumed for the primary test.

### Follow-up 7 — Can local changes in spelling or line breaks account for the class deficit?

Fixed 2026-12-13T00:20:02Z. Permit any binary marks again. For each panel and every source width m from 1 to 270, find the maximum reset capacity U(m) of Follow-up 1 in printed order. A single substitution or insertion increases the count of disjoint same-letter pairs for the affected letter by at most one, a deletion can join two runs and gain at most one pair. Thus each edit increases U by at most one. Give the crop one extra possible incoming class. Also, insertions and substitutions can increase the capped four-per-letter count by at most one, deletions cannot. Minimize the resulting necessary number of edits across widths, accounting for the length difference. Test on all short ternary strings and their single edits. Independently bound U by sorted interval events or direct letter-run arithmetic at decisive widths. Include changes outside the original alphabet. Larger widths already require more than a full payload in edits. Report deterministic lower bounds, never inferred corrections.

### Follow-up 8 — A direct bound on inconsistent repeated signs

Fixed 2026-12-13T00:22:16Z. The two slow searches are spending most of the budget on early panels. Try a different exact proof over the same line orders, with a 600 second cap. If letter c is available at t occurrences of a rank, charge each position showing c a fraction 1/t. For the most frequent letter in any actual order the sum of its charges is at most one. Every other position costs at most one. The total charge minus one thus lower-bounds the loss for this rank. Sum minimum charges over whole line orders and subtract the number of repeated ranks. Round upward and combine with independent support bounds. Split remaining lines recursively, dropping dominated equivalent choices and checking bounds directly or against exhaustive examples. Prioritize panels without an exact minimum. Report verified bounds if capped. Compare completed minima with other implementations wherever possible. This is a deterministic check on the word-order relaxation only.

### Follow-up 9 — Account for repeated signs inside a single line

Fixed 2026-12-13T00:30:44Z. The preceding bounds spend most of their time on unusually flexible windows. For a final exact check of the same minima, group the occurrences of a rank within each line. For each such incidence let H(w,c) be the number of its cells containing letter c in line order w. Upper-bound retained repeated cells by separate maxima over line and rank choices using additive terms P(w)+Q(c) ≥ H(w,c) for every incidence. Tighten this inequality with integer arithmetic, recompute the inequality directly on pruned states, branch on unresolved orders, and compare with brute-force examples. No cross-panel constraints, no decoded substitution, no tuning of the compatibility test. Allow at most 600 seconds per batch, two batches of outstanding panels (alternating long and short workloads). Check agreements with other methods on completed cells. Preserve UNKNOWN for any incomplete optimization. End this optimization after these batches.

## What was run

Run from the repository root with system Python 3.9.6, standard library only, and Apple Clang 21 in C++17 mode, assertions enabled. The generated books and controls are under generated/work_W581 (ignored). Programs and compact receipts are under scripts/work/W581 and results/work/W581 respectively. The manifest covers every generated input, excluding compiled executables. Regenerate sequentially with the following commands. The search caps are elapsed seconds per executable, so the exact stopping rows and timings can vary.

```sh
export PYTHONDONTWRITEBYTECODE=1
s=scripts/work/W581
d=generated/work_W581
o=results/work/W581
mkdir -p "$d" "$o"
export TMPDIR="$PWD/$d/" CLANG_MODULE_CACHE_PATH="$PWD/$d/modules"
python3 -B "$s/inputs.py"
for a in screen relax orders bounds exact joint prices charges edits lines
do
  clang++ -O3 -std=c++17 "$s/$a.cpp" -o "$d/$a" || exit 1
done
"$d/screen"
for a in relax orders bounds exact joint
do
  "$d/$a" > "$o/$a.txt"
done
"$d/joint" dual > "$o/dual.txt"
for a in prices charges edits
do
  "$d/$a" > "$o/$a.txt"
done
python3 -B "$s/flags.py"
"$d/lines" 2 6 8 3 > "$o/linesA.txt"
"$d/lines" 4 5 7 > "$o/linesB.txt"
python3 -B "$s/verify.py"
```

The Python reader checks the Finnish manifest hash, parses by heading regex and independently by a line walk and letter test. It asserts exact agreement of the word lists. The Python tagger keeps seen prefix sets. For all 40 books the C++ reader in base.hpp rechecks every word against earlier words in that line directly, then checks the two flag constructions (alternate within full runs and look back at the last emitted token). Reading the earlier part of a line matters even for a crop that begins inside its last word. Shuffling changes order, never line membership.

- inputs.py took 21.74 s, screen.cpp 22.10 s. The screen streams every source start through a 14-cell first-occurrence prefix index and extends matching buckets to each entire requested length. No hash-only hit. Independent sliding distinct counts reject unequal cardinalities, with an all-pairs check for any survivors. Each N1 replicate preserves each panel's count vector. A source distinct-count deficit against an Eye panel rejects every N1 permutation of it too.
- relax.cpp took 12.89 s. It uses both rolling runs and direct disjoint-pair counts, with all 1,023 ways of splitting one to ten copies into runs and all binary colours checked. It also checks 4,096 pairs of six-cell binary strings by brute force. Longest stretches use a sliding window on each alignment diagonal and a second scan that extends each start to the first failed repeated pair.
- orders.cpp took 14.21 s. It checks all word permutations per line against subset sums, verifies each mask cost by subsets and uses 900 shuffled crops with 900 forced conflicts. exact.cpp took 0.42 s for both joint feasibility checks with 256 miniature comparisons and 216 additional positive tests (first five occurrences per base letter retained, others unconstrained). bounds.cpp records the lower-bound histogram for costs 0 through 23 by panel. joint.cpp and its dual use line choices and common-letter occurrence subsets, respectively. Their first two output columns are length and minimum, followed by minimizing starts, starts checked, mask survivors, exact hits, nodes and elapsed seconds. The stronger prices.cpp uses S=32 and verifies each pruning certificate directly, with 256 tiny exhaustive comparisons.

## Results

The two Eye carriers agree on all triangles. The framed payloads have 1,018 cells. The book has 50 runos, 22,795 word-bearing lines, 68,189 words and 450,747 letters from AEGHIJKLMNOPRSTUVYÄÖ. At most seven words occur on one line. There are 4,006,273 complete windows summed over the nine widths for each book and mode. All offsets are zero-based, end exclusive, with runos numbered from one.

| Mode | Tagged cells in book | Panels feasible | Largest distinct count | Largest in 39 shuffles | Planted / altered accepted |
|---|---:|---:|---:|---:|---:|
| P | 0 | 0/9 | 30 | 31 | 24 / 0 |
| 1I | 20,417 | 0/9 | 36 | 36 | 24 / 0 |
| 1W | 162,229 | 0/9 | 49 | 50 | 24 / 0 |
| 2I | 11,569 | 0/9 | 34 | 35 | 24 / 0 |
| 2W | 94,620 | 0/9 | 47 | 48 | 24 / 0 |

All 39 within-line permutation controls have zero feasible panels in every mode. All 999 N1 replicates also have zero. The menu comprises 801,254,600 book/panel placements including controls and plain, plus 20,011,333,635 N1 comparisons represented by indexed queries. Both observed inclusive upper tails are 1. No mode met the condition for additional permutations. This is a deterministic incompatibility, with no claim of an anomalous deficit. The controls include 12 splits and 12 merges per mode, checked at the injected locations. No full hit existed to read, re-encrypt or select.

### What causes the failure?

The original counts below are maxima across all starts for each width and mode. Binary is the upper bound allowing a separate mark choice for **each** character, including a possible incoming flag. Ignored counts and longest spans instead drop the binary limit and require only that ties imply the same underlying letter. They use independent alignments.

| Panel | Width | Signs needed | P | 1I | 1W | 2I | 2W | Binary | Min ignored | Longest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E1 | 97 | 56 | 28 | 33 | 45 | 31 | 45 | 50 | 26 | 41 |
| W1 | 101 | 56 | 28 | 33 | 45 | 31 | 45 | 50 | 28 | 35 |
| E2 | 116 | 61 | 29 | 34 | 47 | 33 | 45 | 52 | 37 | 40 |
| W2 | 100 | 61 | 28 | 33 | 45 | 31 | 45 | 50 | 24 | 39 |
| E3 | 135 | 67 | 30 | 36 | 49 | 34 | 47 | 54 | 46 | 43 |
| W3 | 122 | 65 | 29 | 34 | 48 | 33 | 46 | 52 | 39 | 41 |
| E4 | 117 | 61 | 29 | 34 | 47 | 33 | 46 | 52 | 38 | 41 |
| W4 | 118 | 68 | 29 | 34 | 47 | 33 | 46 | 52 | 33 | 44 |
| E5 | 112 | 63 | 29 | 33 | 47 | 32 | 45 | 52 | 32 | 44 |

For each letter, at most two unflagged tokens are available. Each additional flagged type needs its own disjoint pair of that letter, unless it comes in at the left edge. Starting with a reset, one pair and one spare occurrence suffice for three types, and two pairs suffice for four. Allowing entry context left all nine maxima unchanged. The much weaker bound that permutes letters arbitrarily within each crop reaches 68–75 and whole boundary lines raise the range to 72–75. Those counts alone cannot decide compatibility.

### Arbitrary word order

For each line, a word can start after exactly a subset sum of the lengths of its companions. Taking the union over words yields the attainable letters at each position. The same letter must be possible at every occurrence of a repeated sign. The independent-position test passed just eight windows out of 4,006,273. E1 passed in runo 17 at 2904, runo 24 at 686 and 693, and runo 47 at 3297. W1 passed in runo 37 at 3622. W2 passed in runo 5 at 2650 and runo 24 at 688. W4 passed in runo 24 at 683. Every one fails when the choices must come from a single order per line. This closes all within-line permutations for the one-way test, independently of any later optimization cap.

### Cost of the best order

The minimum ignored cells for the one-way rank condition measure how close any rearrangement comes. They count fixed positions that must be set aside, with no gaps or shifts. Even these relaxed minima do not imply that changing those positions would make the actual tagging rule work.

| Panel | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Independent masks, lower bound | 0 | 0 | 1 | 0 | 3 | 1 | 2 | 0 | 2 |
| Joint orders, exact minimum | 21 | 24 | 30 | 17 | 39 | 32 | 31 | 27 | 26 |

Thus even choosing orders separately for each panel leaves **247 of 1,018 positions** to ignore. Printed order alone needed 303. These minima concern only rank implying letter.

Four preliminary searches each reached their own 600 s limit. Their unfinished cells are UNKNOWN. The direct joint search finished E1 and W1 before timing out, and the rank-subset optimization timed out on E1. The integer prices search independently completed E1 and W1 and bounded E2 at 28–30. The fractional charge search (units of 1/60, 280 brute comparisons) completed E2 and W2 before timing out on W4. It processed E2, W2 and W4 in that order. The first two completed results agree across direct search and prices, and the next two agree across charges and the final method.

lines.cpp completed the remaining seven panels in two batches of 125.38 and 142.73 s. It uses units of 1/64 and up to six alternating sweeps per node. For each rank and line the two terms upper-bound how many cells can agree for every possible combination of letter and word order. Summing the line maxima and rank maxima therefore bounds all consistent choices. Each node checks all nonzero terms directly against the word arrays, checks nonnegativity for the zeros and reconstructs both sums. Orders that lose more than the remaining slack cannot improve the best count. All other choices are partitioned by a varying cell. The lower witness for retained cells is counted again by trying each representative within its class. Both batches checked 180 tiny exhaustive windows. These certificates and the independent zero-cost scan resolve the stated minima and compatibility despite the earlier caps.

The verify.py audit confirms the original and randomized counts, head joins, one-cell control mutations, agreement on overlapping optima, 41 ignored input hashes and compact results of 50,640 bytes total (largest 13,408). The manifest records hashes for regeneration. The compiler launcher reported an unavailable external cache during builds. All builds succeeded with repository-local temporary storage.

### A restriction independent of the source wording

Call a sign with flag one a second copy. Except at the left boundary it must immediately follow the same unflagged token, hence the same sign every time. Each unflagged sign has at most one second-copy partner. Two signs can save one preflag token only if that directed predecessor condition holds in some direction. Conversely a disjoint collection of such pairs can be realized in the anonymous model. The partner rule forces the entry into each flagged cell, and every internal return from flagged to unflagged is legal. An initial flagged cell may have its partner just outside the crop. This argument allows arbitrary tag assignments and need not correspond to actual words.

The maximum numbers of disjoint pairs, in panel order, are 20, 19, 17, 23, 21, 19, 19, 23, 19. They leave 36, 37, 44, 38, 46, 46, 42, 45, 44 distinct preflag tokens. At two tokens per base letter this requires **18, 19, 22, 19, 23, 23, 21, 23, 22 letters**. Only E1, W1 and W2 survive even this count at the book's 20 letters, no two together. Thus six panels fail for *any* wording on that alphabet. With 29 letters the only viable pairs by this test are E1/W1, E1/E2 and E4/E5. No triple survives. At least seven separate conventions would be necessary. Across all nine there are zero legal pairs, hence at least 42 letters for a shared convention. This stronger sharing condition is optional.

flags.py took 8.22 s for all 511 nonempty subsets, 24 synthetic packets and 453 small canonical patterns generated from every anonymous token partition and both initial flag choices per crop. Two matching recursions agree. The first attempt was interrupted during synthetic checks because start-only signs created a dense graph. Such signs can pair with anyone. The rerun matched the ordinary vertices first, then used free starts on exposed vertices and each other. The second method enumerated ordinary and cross-pair counts, with unshortened recursion on tiny graphs. No test cases were replaced. In flags.tsv bits 0 through 8 follow panel order. In flag_summary.json 999 denotes an impossible partition.

### Robustness to local spelling edits

Changing the letter at a position can add at most one disjoint pair for its new letter, and affects no other letter positively. Inserting a letter has the same upper bound. Deleting a letter may join the two neighbouring runs but adds at most one disjoint pair. Since the contribution is the minimum of the occurrence count, four, and two plus the disjoint pair count, each edit adds at most one to reset capacity. With D required signs, panel length k, starting width m and maxima U and W for reset capacity and the four-per-letter bound, the necessary cost is at least the maximum of |k−m|, D−1−U(m), and D−W(m)+max(0,m−k). This last term accounts for mandatory deletions. The extra one in the U bound covers entry context. An empty starting string would take k insertions.

Minimizing over widths gives **5, 4, 8, 9, 12, 11, 8, 14, 10** single-letter edits as lower bounds, allowing completely free retagging, moved breaks and even new letters. These are necessary costs, with no claim that any of them suffices. edits.cpp took 1.81 s. Forward counts and a backwards search for the first two disjoint pair endpoints and first four occurrences agree at all 270 widths. All 703,672 single edits of ternary strings through length eight, including introductions of a fourth letter, satisfy the inequalities.

## Limits

The all-nine comparisons reuse known data. They are conditional checks of the stipulated equality law. The unlimited-mark extension still needs every occurrence of each sign in a panel to mean the same underlying letter. A code changing those meanings by position, a different unit of writing, skipped text, arbitrary transpositions across lines and unrelated sources remain open. The alphabet and edit arguments have their own narrower assumptions. No actual-key recovery, gate, plaintext claim or selection of a readable short fragment was attempted.

The closed scope includes all four rules, any marking that preserves the underlying letter, and every within-line word permutation in this edition. More shuffles or prefix lengths could not reverse those contradictions. I stopped short of an hour because further rescue would require changing the source, alignment or sign interpretation.

## Next

No further scan under the same assumptions. A new source or framing would need independent evidence.

WORK_SUMMARY id=W581 verdict=NOTHING readable=no gate=none eye_data=yes minutes=32
