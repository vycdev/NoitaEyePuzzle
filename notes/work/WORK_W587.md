# W587 — Decide length prefixes before spelled words (Codex worker, GPT-6, 2026-12-13T01:06:00Z–2026-12-13T01:50:35Z UTC)

## Result

Neither edition supplied even one complete payload in 43,851,164 placements. All 39 pairs of shuffled word orders also missed.
Ten positions of a shared E4/E5 pattern suffice to exclude every placement in the eight original cells.
Even invented words of unbounded length need at least 37 base letters with exact signs, or 41 with modulo-five signs.
These are conditional exclusions. They do not identify a plaintext, rule out verse in other encodings or establish a statistical anomaly.

## Test as fixed before running

Fixed 2026-12-13T01:06:51Z. Batch 28 E, K only. Use W117 read_eyes for JSON row triangles versus CSV base-five reconstruction. Remove external raw cell 0, keep body clock 0 (66) out of payload, ascending body ranks. Natural panel order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use W372 boundaries as in W563, 50 runos each in English PG5186 and Finnish PG7000, NFC uppercase maximal alphabetic words. Four rules per language in order prefix exact, prefix modulo five, suffix exact, suffix modulo five. Give each word one sign disjoint from letters, same sign iff same length code. Retain every letter, separate even copies of each identical letter run by letter-specific flag. Compute on whole words before cropping. No spaces, no crossing runos. Every payload-width offset, even inside a word or at a marker, counts.

Index by predecessor distances, zeroing predecessors outside a crop. Independently scan both directions of the token/rank dictionary at every start. Require identical maximal prefix lengths and complete matches. Equality iff within each payload, no mapping shared across panels. Intersect the eight language/rule cells over nine panels. Empty excludes precisely this K family, positive is compatibility only. Report complete coverage (panels with a hit), surviving starts and longest prefixes. No fitted recovery, significance claim or score selection. I2228-2 concerns pattern dictionaries, W563 tests space purity and alternation, research map kalevala-single tests repeated symbols in other projections. Targeted ledger/map grep found no equivalent length-code screen.

Before E, exhaust all ordered pairs of nonempty binary words of lengths 1 through 4, every rule and crop, checking patterns by literal pair equalities and both matchers including competing starts. Require 24 real verse crops relabelled injectively accepted and 24 single binding errors rejected at their planted starts, balanced across cells and including edge crops. Compare coverage with 39 independent within-runo word shuffles per language, shared across rules, recomputing the full intersection. Python Random seeded by big-endian SHA256 of W587|arm|replicate. A verification discrepancy suspends conclusions pending correction.

### Follow-up 1 — Separate vocabulary size from word order

Fixed 2026-12-13T01:08:56Z after zero complete hits. Can any text, including invented words, fit the same rules with the K alphabet and maximum word length of its edition? First upper-bound distinct tokens by distinct base letters, possible even flags and length signs. For q different exact lengths, all but at most one marker must pay for its entire adjacent word inside the crop. Hence at least q + q(q−1)/2 cells are needed. Also count the actual token inventory across K. Independently replay distinct counts by sorting and grouping.

Then test length signs alone, allowing unlimited distinct letters and ignoring flag constraints. Enumerate possible positions of signs, using the reversed payload for suffix. The first sign may follow 0..M letters, where M is the maximum word length. Successive signs are separated by 1..M letters. The last must have a legal length at least as large as its visible tail. Require each sign rank to occur only at signs, same rank iff same length code. Track all visible marker patterns, counting alternative final lengths separately. Verify with a second implementation using complete rank occurrence sets. Compare tiny cases against all position subsets. For survivors lower-bound required base alphabet by removing sign ranks and allowing even flags only with a unique predecessor (first cell exempt), at most one flag per base. If necessary refine to exact minimum by pairing disjoint base and flag ranks. Report witnesses for minima or obstructions. Empty or too many required letters excludes this wider family. No fitted text or statistical inference.

### Follow-up 1 implementation detail

Fixed 2026-12-13T01:10:53Z while the two marker enumerations run. Use a graph on non-sign ranks. A candidate even flag must always be immediately preceded by the same base rank except at the crop start, where a hidden predecessor requires room in its word. Each pair saves one base letter. Match disjoint pairs, with first-cell singleton wildcard allowed to pair with any otherwise free base when there is room. Each constrained vertex has at most one outgoing arc as flag. The undirected graph is a pseudoforest. Peel leaves by matching their neighbor (exchange argument), then take floor(size/2) for each cycle. For a wildcard singleton compare that answer to deleting it, then using one remaining free vertex if possible. Check witness ranks by direct re-encoding of a symbolic word sequence and minima by independent finite enumeration on tiny cases. These are counts of anonymous roles, never a letter key or a decryption.

### Follow-up 2 — Remove the word-length cap and the choice of length code

Fixed 2026-12-13T01:13:22Z. Permit any deterministic function of positive word length, one disjoint sign per word, all prefixes or all suffixes, arbitrary word lengths, arbitrary letters. Compute per panel a safe lower bound D − q − P where D is distinct ranks, q is the largest integer with q(q+1)/2 ≤ payload width, and P is the maximum matching of all allowable flag pairs ignoring markers and allowing an unlimited hidden predecessor. Verify with a partition into graph components, explicit disjoint edges and a vertex cover or odd-component bound. Compare to 28 and 20 letters and to 30. Even if a sign code merges different lengths, distinct signs need distinct lengths. A failing panel rules out all such codes under the alphabet limit. Repeat on contiguous subintervals to find a shortest self-contained certificate, with ties in panel then start order. For this relaxation report only sufficient contradictions.

### Follow-up 3 — How many exceptional cells could save a verse crop?

Fixed 2026-12-13T01:15:12Z. Keep all eight cells, primary E and K offsets and whole-word parity. Compute the exact minimum number of payload positions that would have to be discarded while keeping alignment for equality iff to hold on the rest. Equivalently, count the fewest changed ranks needed to restore a symbolic copy, ignoring any join to clock 0. For every start weight each (source token, rank) edge by its multiplicity. Maximum retained cells are the maximum weight of a matching. Also report separate one-way minima (source can have aliases, or different source tokens can share a rank). This is an obstruction calculation only. Produce no fitted codebook, guessed plaintext or recovery. Verify every optimum by a second solver or matching lower witness and feasible integer vertex prices proving the upper bound. Exhaust tiny cases by deletion subsets and check planted one-error crops. Report the full minimum per language/rule/panel and sum over panels, counting ties. A positive minimum excludes even all smaller exception budgets in this fixed alignment model. No statistical interpretation.

### Follow-up 4 — Tightness of the unlimited-length bound

Fixed 2026-12-13T01:17:21Z. For each full panel, minimize the required base alphabet over arbitrary positive word lengths. Use exact, modulo five and any deterministic length function, each prefix and suffix. Include no visible signs. Optimize panel by panel, so the arbitrary function may vary between panels. This weakens any common-function requirement. Every fully visible gap forces its length to one sign, and an unconstrained final length can use a new value above the payload width. For modulo five the next five larger values suffice. Enumerate ordered marker subsets by depth-first search, bounding additional distinct signs by remaining length and distinct unused gaps, and pairs by maximum matching outside selected signs. Cap each panel/rule at 300 million visited nodes, report incomplete as UNKNOWN. Require direct replay of every minimum witness, tiny brute comparisons and independent verification of any stronger all-panel exclusion via a different traversal or certificate. Summarize the maximum across panels per rule. This only tests alphabet capacity for arbitrary strings.

### Follow-up 5 — Does the metadata alone eliminate the K windows?

Fixed 2026-12-13T01:20:54Z. Keep all K offsets and word boundaries. Allow letter cells to take any ranks whatsoever except reserved signs. Compare binary purity (W563 plus the two end markers), one deterministic sign per exact length or residue with distinct signs for distinct codes, and arbitrary pooling of lengths where each length still determines one sign. Contrast a different relaxation with any number of separate aliases per length, each alias identifying a single length or residue. Report full hits and placements for each rule. For strict metadata alone compute the minimum number of positions ignored: retaining all letter cells is baseline, assigning a sign rank to a length earns its correct occurrences less the letter occurrences it sacrifices. Use maximum weight matching with only positive gains. Verify binary purity via independent occurrence bitsets and minimum costs via an independent dynamic program or certified bounds. Check tiny cases and verse plants. These are compatibility decisions only.

### Follow-up 6 — Arbitrary framing and shortest local contradictions

Fixed 2026-12-13T01:22:50Z. Keep all eight primary rules, parity still computed before cropping. For every payload start find the maximal length of an exact anonymous match anywhere inside a single runo. Independently replay the original K frontiers by direct two-way bindings along every alignment diagonal. Verify via all tiny intervals. Summarize the longest compatible interval per panel, the shortest interval with no placement even allowing any of the eight choices, coverage after cutting to clock 24, and least common left plus right trim leaving all panels nonempty under one choice. Also compute frontiers when only length signs must match and letter cells are unrestricted except for disjointness. For both tests compare least common trim and longest individual match with the same 39 shuffles, repeating selection each time. These post-hoc controls measure framing flexibility only. No new signal criterion.

### Follow-up 7 — Drop marker reservation as well as letter identities

Fixed 2026-12-13T01:25:37Z. Following the failures at all ten pure Finnish offsets, let signs also appear at letter positions with no constraints there. Only test whether equal lengths imply equal ranks at marker positions. This is necessary even for arbitrary deterministic length functions. Also require the converse separately for exact and mod-five. Count all K placements per panel and rule, same intersections, and separate vacuous successes (no repeated code). Independently index by equal-code pairs and compare first-occurrence dictionaries. Include planted crops and deliberately inconsistent repeated lengths. No language inference.

### Follow-up 8 — Is the alphabet obstruction just the opening?

Fixed 2026-12-13T01:26:39Z. Cross Follow-ups 4 and 6. With arbitrary invented words of unbounded length, ask for the least common left and right trim, minimizing their sum, allowing all nine to use at most 20 or at most 28 base letters. Use the same six rules, panel-local length functions in the widest case. Test the clock-24 cut explicitly. Use monotonicity under contiguous cropping: for a given left trim one failure excludes every smaller right trim. Record an accepting witness per panel at a minimum and a rejecting panel covering every smaller trim. Validate witnesses independently and verify lower bounds via the opposite traversal. Limit each decision traversal to 300 million nodes. If a necessary comparison caps or lacks verification, report only certified bounds and UNKNOWN for that optimum. A surviving trim means alphabet capacity only. No chance claim or new plaintext framing.

### Follow-up 9 — Small checkable witness for the K exclusion

Fixed 2026-12-13T01:29:39Z. E4 payload [49,64) and E5 [50,65) both give the shortest 15-cell contradictions and have the same equality pattern. Find the smallest subset of these 15 positions that still rejects the eight cells while preserving offsets and requiring the entire 15-cell source window. Use all unordered equality and inequality constraints among retained positions. Break ties by increasing position list. Also test the equalities alone. Verify by a standard-library scanner on the resulting subset and supply a compatible K offset for each single-position deletion if minimal. This is a local explanation, independent of global alphabet counts. The two copies supply only one pattern.

### Follow-up 10 — Allow omitted markers and mixed prefix/suffix placement

Fixed 2026-12-13T01:33:10Z. Keep one reserved deterministic length sign at most per word, but let each word independently omit it or place it before or after spelling. Retain all letters with even flags, arbitrary words and lengths and unbounded deterministic pooling. This removes even the need for a common orientation or complete marking. For q distinct signs and r extra sign occurrences in a width n crop, at most two signs can pay no visible letters, so require q + (q−1)(q−2)/2 + 2r ≤ n for q≥2. Every other visible word has at least one letter, distinct signs imply distinct lengths. With P pairs of base and flag, each flag except possibly one needs a forced predecessor and occupies a rank outside the signs. Bound the total P+q jointly by single-occurrence availability, predecessor matching and length cost. Verify by a direct counting inequality independent of parsing, with tiny mixed-word crops checking the relaxation. A bound above 28 or 30 excludes even these relaxed alphabets. No orientation inference from a pass.

### Follow-up 11 — Can switching ends from word to word save the length signs?

Fixed 2026-12-13T01:34:39Z. Keep all K offsets and one mandatory length sign per complete word, exact or modulo five. Ignore letter identities, retaining only that markers and letters must use disjoint ranks. Choose prefix or suffix independently for each word before cropping, even at the edges. This tests the placement assumption behind Follow-up 5 without an alphabet-size limit. Each crop now has fixed word blocks of width length+1. Form a Boolean variable per touched word. Forbid unary or paired orientation choices precisely when two cells violate reserved-role equality, or two markers violate length-code equality iff equal rank. Solve by implication closure. Independently search assignments using letter masks and marker dictionaries. Require identical pass decisions per start. Count viable starts, not assignments. Compare all orientations on tiny words and 24 positive / 24 damaged planted crops (check the fixed orientation for damage and report possible rescues). A missing panel excludes even free switching. If all panels pass, distinguish arbitrary switching from orientation determined consistently by length. No scoring or readability inference.

### Follow-up 11 witness check

Fixed 2026-12-13T01:36:44Z. For the single switched E1 placement, enumerate every orientation of the touched word blocks, check literal role pairs, count distinct assignments and test whether a single placement choice per word length works. Include the same-orientation letter pattern as a separate strict check. No reading is attributed to marker compatibility.

### Follow-up 11 control for the single switched-window survivor

Fixed 2026-12-13T01:43:17Z. The sole nonzero marker-only start under free switching motivates a descriptive reference. Reuse the exact same 39 paired word shuffles with the full four-cell menu (two languages by two codes) and all nine panels, choosing orientation independently for each touched word. Count covered panels in the best cell, total starts and E1 hits in FI exact. Use the dictionary traversal already checked against implication closure on every original start. Require a replay of every surviving start by the other method. This control cannot promote a compatibility hit.

## What was run

All scripts are in [scripts/work/W587](../../scripts/work/W587/) and all receipts in [results/work/W587](../../results/work/W587/). From the repository root, use the installed Python 3.9.6 standard library and Apple Clang C++17 on arm64. The framing sweep uses NEON. No external downloads. Compiled scratch goes in generated/work_W587. For the short certificate alone, run `python3 -B scripts/work/W587/local.py --verify`. For receipt consistency and the W3 proof, run `python3 -B scripts/work/W587/audit.py`. Neither requires compilation.

```sh
d=scripts/work/W587
sh "$d/build.sh" search marker alpha distance distance_replay unlimited reverse metadata frontier shared trim switch
for name in main marker alpha bound distance distance_replay unlimited reverse metadata frontier shared trim recheck local mixed switch switch_witness
do
    python3 -B "$d/$name.py" || exit 1
done
python3 -B "$d/switch_null.py" 0 25
python3 -B "$d/switch_null.py" 25 39
python3 -B "$d/audit.py"
```

Measured wall seconds on completed runs, up to two CPU processes concurrently. Main checks 8.45, original scan 11.86, shuffles 223.93. Markers 171.39, alphabet 108.48, bound 22.06, distance 131.03, second distance 75.71. Unlimited 392.10, reverse 66.73, metadata 49.00, framing including controls 182.17, shared 5.13, trims 961.90 plus 95.93 for the final verification, local 54.93, mixed 2.92, switch 37.06, its witness 0.52 and switched controls 394.82 and 221.90 in two batches. Details and input hashes in checks.json and exact.json. Seeds use arms crop (0–23), words-EN and words-FI (0–38), and the diagnostic arm names in each script. Shuffles start afresh from the original per draw, independently shuffling each runo in sequence.

## Results

### Fixed comparison

The carriers agree on 1,036 triangles, 1,027 body values and 1,018 payload cells. English has 129,261 words and 710,363 encoded cells. Finnish has 68,189 and 518,936. The streams include one more sign per runo than W563 has spaces. Every start is counted within one runo, no wrap. A predecessor distance d at local offset j becomes zero if d > j. Matching this sequence is necessary and sufficient since a nonzero entry copies a prior class and zero introduces a new class. The independent direct scan agreed at **every offset**, including first violations.

All 900 ordered tiny word pairs, 149,536 crops and 935,904 competing starts passed. Each of 24 planted crops hit exactly once in its chosen runo. Splitting one repeated token by changing a single occurrence to an unused rank gave zero hits there in all 24. Arms within each language are balanced across first, last and interior starts. All eight original cells and all 312 shuffled cells have zero covered panels, so every intersection is empty. This is an exact decision, with no tail probability attached.

The table reports longest prefix across all panels, then minimum exceptions summed across panels at **one shared rule**. Independent verse starts and anonymous rank classes are allowed per panel. The last two columns allow one-way consistency only.

| Edition | Marker | Prefix matched | Equality iff | Token determines rank | Rank determines token |
|---|---|---:|---:|---:|---:|
| EN | prefix exact | 21 | 632 | 623 | 335 |
| EN | prefix mod 5 | 21 | 659 | 651 | 332 |
| EN | suffix exact | 21 | 633 | 622 | 334 |
| EN | suffix mod 5 | 21 | 656 | 648 | 332 |
| FI | prefix exact | 19 | 644 | 635 | 330 |
| FI | prefix mod 5 | 19 | 670 | 664 | 328 |
| FI | suffix exact | 19 | 641 | 631 | 327 |
| FI | suffix mod 5 | 19 | 667 | 658 | 327 |

Follow-up 3 counts aligned exceptions. Keeping two occurrences with the same token but different ranks, or vice versa, is impossible. A compatible subset therefore consists of disjoint class pairs, each worth its occurrence count. Independent row or column maxima upper-bound retained cells, leaving 7,998 potentially competitive placements for a sparse weighted matching check. Each has a matching and equal-cost nonnegative vertex prices covering all edges. The second pass groups by rank first, with a square assignment on the surviving cases. The independent grouping over all 43,851,164 starts left 1,460 dense problems after pruning at the claimed optima. Every minimum, tie count and first offset agreed. The deletion oracle checked 8,880 tiny alignments and all 24 one-error crops cost one. The minimum 632/1,018 would require changing 62.1% of the aligned cells. No rank dictionary was output or used to recover text.

### A short certificate and the effect of framing

Follow-ups 6 and 9 use zero-based payload offsets throughout. At each end cell the distance test limits the compatible suffix to the smaller of two unequal predecessor distances. For marker-only comparisons, an incoming letter needs only to avoid a previous marker on the same rank. A direct scan along diagonals tracking both latest bindings independently reproduced every original frontier. All 11,126 tiny interval decisions agreed.

* The longest exact stretches in natural panel order were 24, 22, 24, 23, 23, 23, 24, 24 and 24. No single trim can keep the shortest panel nonempty while bringing E3 down to 24. Dropping through body clock 23 gave zero full remainders. Of 39 shuffled pairs of books, 34 had an individual match of at least 24.
* The shortest impossible lengths even taking the union over all eight cells were 17, 16, 16, 17, 16, 16, 15, 17 and 15. E4 [49,64) and E5 [50,65) are copies of one pattern. Retain relative offsets **0,1,3,4,5,7,8,10,11,14**. The repeated classes are {0,10}, {1,8,14} and {3,11}. The other three positions are distinct singletons. Requiring only the equalities gives 51 starts. Requiring all distinct classes to differ gives **zero of 4,911,596** complete 15-cell starts.
* Offset bitsets over all starts allow a downward search through subsets. A passing subset implies every smaller subset of it passes. Of 660 visited sets, 68 failed. No set of nine positions in this particular window suffices. Each single-position deletion from the stated ten has an explicit witness in local.json. The separate scalar replay scans the original files again.
* With only reserved markers constrained, the longest individual match was 103. Three panels in the best cell survived the clock-24 cut. A common trim of 40 is needed, achieved by FI prefix exact (21 left, 19 right) and suffix exact (15 left, 25 right). Of 39 draws, one reached 103, none reached three clock-24 panels, and one managed a trim of at most 40. These selected diagnostics were added after a full-width miss. Even the smallest inclusive plus-one tail is 1/40 before accounting for six framing comparisons, insufficient under Holm .05.

### Can lengths alone work?

Follow-up 5 recovers exactly W563's ten pure Finnish offsets, with prefix coordinates shifted by one. No English start is pure. Even permitting different lengths to share a sign, all ten fail because some equal lengths have different ranks. Conversely, if one length may have several distinct aliases each identifying only that code, W2 alone has any hits (3, 3, 3, 5 in rule order). With strict markers and otherwise free letters, minimum ignored cells across panels were 63, 77, 59, 76 in English and 31, 41, 31, 38 in Finnish. An independent binary bitset check, 500 tiny deletion oracles, 24 positive and 24 damaged controls and a second optimizer on all 5,006 competitive placements agree.

Follow-up 7 drops even separation of marker and letter ranks. Every English or modulo-five cell still fails on every panel. Requiring only deterministic exact-length signs in Finnish gives prefix counts 79,41,1,43,0,0,0,1,4 and suffix counts 78,37,1,40,0,0,0,0,2. Of 169 prefix and 158 suffix hits, respectively 146 and 139 never repeat a length. Consecutive equal-code pairs and direct dictionaries agree. All 24 positive and 24 forced-error checks at planted starts agree.

Follow-up 11 keeps separation and lets every word switch ends. Of 21,925,582 starts, just E1 in Finnish runo 17 at block-stream offset 3232 survives, exact length only. The first and sixth touched words both have length 14 but demand opposite choices. Only 2 of 1,024 orientation assignments work, neither by length alone. Both fail the full spelling test after nine cells. The implication graph and dictionary recursion agree everywhere. Direct enumeration agreed for 23,112 tiny starts. All 24 injected crops passed, all 24 forced errors failed at fixed orientation, and free switching rescued one corruption. This is marker compatibility only. Across 855,097,698 shuffled starts, 28/39 draws had at least one hit, 10 had at least two starts and five covered two panels in one cell. Six draws matched or exceeded the E1 Finnish exact count. The lone survivor is ordinary under the expanded search.

### Alphabet capacity without K word order

For Follow-up 1, English uses 28 base letters, 19 actually doubled letters and word lengths up to 15. Finnish uses 20, 15 and 20. The total inventories including signs are 62/52 (English exact/modulo) and 54/40 (Finnish). W4 alone has 68 different ranks. Even arbitrary reordering or repetition of the same words cannot overcome that deficit.

Allowing invented words is a stronger challenge. The counts below are legal marker placements with final lengths distinguished, disregarding spelling. Column M caps word length. Minimum bases is the largest of the nine panel minima. A dash means some panels fail even before spelling.

| M | Code | Prefix cases | Suffix cases | Panels with placements, prefix / suffix | Minimum bases, prefix / suffix |
|---:|---|---:|---:|---:|---:|
| 15 | exact | 4,837,956 | 3,514,251 | 9 / 9 | 37 / 38 |
| 15 | mod 5 | 40 | 29 | 4 / 6 | – / – |
| 20 | exact | 118,858,435 | 99,709,492 | 9 / 9 | 37 / 37 |
| 20 | mod 5 | 4,060 | 4,486 | 9 / 9 | 43 / 42 |

The forward parser extends by lengths. The rank-set parser forces all copies of a selected sign, including those still ahead. A third traversal also checks alphabet capacity. All three agree on counts, sign histograms and paired 64-bit path fingerprints for 226,928,749 cases. Tiny oracles checked 2,928 marker comparisons and 1,488 spelling comparisons. Mask and final length suffice to identify a marker parse. Internal lengths follow from the gaps.

The graph test is exact for invented words with positive lengths. Unpaired letter ranks can always be ordinary distinct bases. Each disjoint pair saves one base by treating its constrained endpoint as the even copy of the other. The no-double input prevents two consecutive ordinary copies or two consecutive flagged copies of one base. A flag must follow its own base, so re-encoding a run regenerates the same alternating bits. A first-cell flag may use a hidden base only if there is room. Anonymous witnesses record ranks, pairs and boundary lengths.

Follow-ups 2 and 4 remove M. The simple bound uses D distinct ranks and the most disjoint pairs P even before choosing signs. The next columns are exact minima over invented words. Prefix / suffix order is preserved.

| Panel | D | P | Simple bound | Exact length | Mod 5 | Any deterministic function |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 56 | 20 | 23 | 28 / 29 | 31 / 31 | 28 / 28 |
| W1 | 56 | 19 | 24 | 31 / 31 | 32 / 32 | 29 / 29 |
| E2 | 61 | 17 | 30 | 36 / 35 | 39 / 39 | 35 / 35 |
| W2 | 61 | 23 | 25 | 28 / 29 | 33 / 33 | 28 / 28 |
| E3 | 67 | 21 | 31 | 36 / 37 | 41 / 41 | 35 / 35 |
| W3 | 65 | 19 | 31 | 37 / 37 | 41 / 41 | 35 / 36 |
| E4 | 61 | 19 | 28 | 33 / 33 | 37 / 37 | 32 / 32 |
| W4 | 68 | 23 | 31 | 37 / 37 | 40 / 40 | 36 / 36 |
| E5 | 63 | 19 | 30 | 34 / 34 | 39 / 39 | 33 / 33 |

The shortest simple contradictions at limits 20, 28, 30 respectively are W3 [49,117), [26,119), [1,116). The sharper traversal prunes when even using the cheapest unused lengths for new signs and maximal remaining flag pairs cannot improve the incumbent. A terminal length outside the window can always use an unseen length above its width unless exact length was forced. A reverse traversal inserts earlier signs, checking gap owners and using subset dynamic programming on connected components. Independent reverse exclusions plus direct witnesses confirm all 54 full-panel minima (584,238,873 forward and 475,372,369 reverse nodes, cap per decision, 2,368 and 500 tiny checks). In particular even a panel-specific deterministic function needs at least 36 bases in W4.

### A counting proof that tolerates arbitrary omissions

Follow-up 10 permits mixed ends, omissions and arbitrary pooling simultaneously. W3 has 65 ranks in 122 cells. For at most 30 bases, sign classes plus paired flag classes must account for at least 35 ranks. The following 19 ranks meet every allowable base/flag edge, so at most 19 disjoint pairs are possible.

```
37 48 38 8 69 33 22 43 44 73 81 54 40 41 50 51 76 11 66
```

This forces at least 16 distinct signs. At most two boundary words can hide letters. Sixteen signs already cost 16 + (1 + … + 14) = 121 cells. A seventeenth would exceed 122, and another occurrence of any sign would add at least two cells to the minimum. Thus all 16 signs occur once. Only 29 ranks can possibly serve as flags, counting even the initial wild card, and these include every singleton. Reserving 16 leaves at most 13 flag ranks, contradicting the required 19. This reasoning does not depend on either book. E3 also requires at least 31 bases. Independent evaluations of the relaxed capacity agreed and 167,184 tiny mixed crops passed.

### Common trimming under invented words

Follow-up 8 permits invented spellings throughout. Each cell below gives the minimum total trim and in parentheses one left/right split. Minimum sums are certified by a witness at that trim and a rejected panel for each smaller frontier, using inheritance under contiguous cropping.

| Base limit | Exact prefix | Exact suffix | Mod 5 prefix | Mod 5 suffix | Any prefix code | Any suffix code |
|---|---|---|---|---|---|---|
| 20 | 61 (0/61) | 62 (1/61) | 67 (1/66) | 67 (1/66) | 59 (1/58) | 59 (1/58) |
| 28 | 33 (0/33) | 33 (0/33) | 40 (6/34) | 40 (6/34) | 30 (0/30) | 30 (1/29) |

Clock 24 removes 23 payload cells. No panel passes with 20 bases. With 28 bases the respective panel counts in table order are 4, 5, 3, 3, 4 and 5. Even the widest common cut test therefore fails at clock 24.

The search used 120 tiny checks and 6,335 distinct panel/interval decisions (1,015,480,513 forward nodes across those decisions). The 665 lower-bound checks used 655,413,463 reverse nodes after correction. No single decision hit the cap. The upper witnesses specify sign sets and role pairings, with no alphabet names. The cut is a robustness bound only.

### Verification history

The first alphabet witness routine was interrupted for excessive branching on isolated vertices. Removing inactive vertices and decomposing components made the witness check tractable. A first trim replay stopped at an eight-vertex table limit, so the verifier now allocates per component. The trim tests also exposed a difference between a safe optimistic bound and a realizable match. The preliminary reverse routine could count a first-cell singleton both as a base and as a free flag, accept a sixth modulo sign before checking the limit, or grant an unavailable hidden predecessor at a suffix edge. These only relaxed that check. The corrected verifier checks both roles separately, enforces five signs before success and checks hidden room. It repeated all 54 full decisions and every needed trim exclusion. No forward rule, cost or success condition changed.

Use **trim.json** for the final verified decisions. The concurrent forward search retained its early diagnostic flags in trim_search.json, including 74 unconfirmed exclusions. The script `recheck.py` binds the corrected results to those rows in trim_verification.json and emits the final table. A fresh run now uses the corrected verifier from the outset. The original book scan uses none of this machinery. The final receipt audit passed for 23 files totaling 260,984 bytes, largest 56,550 bytes. The staged-budget checker had no staged files. No commit or push.

## Limits

All Eye tests compare anonymous equality patterns or necessary counts. No fitted key recovery, gate, language scoring, candidate reading or plaintext claim. The upper witnesses for arbitrary words assume a locally sufficient supply of unused token names outside the crop. Imposing one global 83-token inventory or shared rank names can only further restrict them. Other token mechanisms, changing letter roles, multiple signs per word and other framings remain open. No result here is evidence that the actual messages encode Finnish or English.

## Next

I stopped before the hour because the remaining variations inside W587 are covered by stronger exclusions. The fixed family fails even on ten positions, reshuffling words cannot repair the inventory deficit, and replacing the source with arbitrary words still fails under both observed alphabet sizes. A different encoding premise would need its own item.

WORK_SUMMARY id=W587 verdict=NOTHING readable=no gate=none eye_data=yes minutes=45
