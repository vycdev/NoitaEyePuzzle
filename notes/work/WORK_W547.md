# W547 — Test verse initials and endings as paired row codes (Codex worker, GPT-6, 2026-12-12T13:04:46Z–2026-12-12T13:44:17Z UTC)

## Result

Of 720,784 verse starts paired with full-width triples, 15,143 fit all three lengths. None preserved the required repetitions.
Neither suffix convention covered even one panel in English or Finnish. Reversing each line also gave zero, as did all 999 shuffles.
The closest packed full-width comparison required ignoring 22 of 76 positions. Even allowing two missing words and two extra signs per pair gave no triple.
This rules out the stated Kalevala word-edge readings. It gives no plaintext and leaves other sources and changing codes open.

## Test as fixed before running

Frozen 2026-12-12T13:06:13Z. Batch 26 conditional crib only. Targeted searches for I2253-1, verse lines, acrostics, word edges and Kalevala row pairs in notes/IDEAS.md and data/research-map.json found no identical test. H05 uses row bookends, A17 tablet initials. I2253-1 warns against inventing verse boundaries. W409 tests synthetic partial abbreviation, W532 tests continuous letters. Here both printed lines and physical cuts constrain every placement.

- Use W532 prepare.eyes to reconcile both derived carriers via scripts/corpus.py and direct physical indexing. Cross-check R (results/rowlayout_1824_20261126/LAYOUT.json) against triangle counts. Natural order, ascending 83 body ranks, raw 0 external, clock 0 = 66 fixed outside payload. Complete pairs have two 39-eye rows, including the first after removing framing. Also report the subset of untouched 26-cell rows and the inclusive extension to every recorded pair, even a short final pair. No wrapping. Use every consecutive triple in each scope.
- K manifest-pinned PG5186 and PG7000, 50 runos each, omit headings, English subtitles, BOOK II and stop before EPILOGUE or Finnish Gutenberg footer. Within each nonempty printed verse line use maximal NFC uppercase Unicode letter runs. Never cross runos. Start at every line, greedily add entire lines until each of three payload widths is filled exactly. Overshoot or exhaustion fails geometry. Replay via cumulative word totals. Count geometry once per start and triple before crossing suffix lengths 1,2 and normal vs within-line reversed words. Token = ordered pair of initial and final k letters (whole suffix if shorter).
- Compare every pair for equality iff ranks equal, independently via first-occurrence codes. Record first contradiction ordered by later then earlier index in ignored bulk for every length survivor failing equality. Count cross-row ties, within-row and cross-row survivors separately and full hits. One common language and k must cover at least two panels, allowing independent placements and naming. No key completion, decoding or gate. Zero exact survivors closes only the corresponding finite menu, zero geometry fails before glyph evidence. A hit is compatibility only.
- N1 draws 1–999, Python Random seeded by big-endian SHA256(W547|N1|case), canonical order, fresh uniform payload permutation per attempt rejecting adjacent doubles including head. Repeat all selection by exact pattern lookup. For each scope use maximum forward panel count over four settings and its difference from maximum reversed coverage. Require two panels, positive difference and both inclusive plus-one upper tails passing Holm .05 over six tests for statistical support. This is a conditional crib, use 24 legal natural synthetic placements balanced over language/k/order, and 24 forced violations, including boundary cases. Require both implementations correct throughout, otherwise UNCLEAR. No held-out claim.

### Follow-up 1 — Can a different reading order within lines rescue the ties?

Fixed 2026-12-12T13:08:46Z after seeing zero primary hits. Keep all original verse cuts, including the inclusive scope. Permit **any permutation within each printed line**, and drop the requirement that equal tokens have equal signs. A repeated rank must still have the same (first,last) at all its occurrences, a necessary condition for either suffix convention, even if a token has many signs or carries extra information. Also test first-only and last-only separately. Count placements with no impossible tied pair of lines (including multiplicity two in one line), then no impossible rank class (one common value at required multiplicities throughout). Independently replay via union of supported line subsets or direct counts. For remaining classes check simultaneous capacities by exact branching on repeated ranks, with singletons free. Report necessary-condition survivors separately from feasible ones. As a sensitivity check, count the minimum number of repeated rank classes with empty support and the number of cells necessarily wrong using the best supported value separately per rank, ignoring competition. Verify on positive, negative and tiny brute-force examples. Deterministic compatibility only, no statistical credit or new Eye naming.

### Follow-up 2 — Remove the row and verse alignment requirements

Fixed 2026-12-12T13:10:36Z. Keep printed order or reverse each printed line as before, but start at **every word** and **every Eye payload position** and allow endings anywhere within runo and panel. In addition to original words, join adjacent letter runs connected by internal hyphens or apostrophes (ASCII hyphen, straight or curly apostrophe, U+2010/2011), stripping those marks. Compute longest compatible contiguous stretch for both k values, and independently the one-way rank → token condition (permitting homophones) and token → rank condition (permitting collisions). Count all hits at the actual triple coordinates by shape under all three tests. A maximum below the shortest triple excludes even free offsets for that condition. Preserve first conflicts via lengths to failure for triples. Use next-occurrence or previous-occurrence distances with an independent pairwise implementation on all triple placements, and check global maxima by a second route. Test synthetic placements and mutations including runo and panel endpoints. Descriptive finite bounds only. No fitted maps, no inference from the best short stretch.

### Follow-up 3 — Joint relaxation and independent capacity replay

Fixed 2026-12-12T13:12:36Z before reading the free-offset totals. Check the original arbitrary-order result by treating each rank's occurrences as distinct slots and enumerating disjoint choices of actual word positions (including competition among ranks). Then allow *both* arbitrary within-line permutation and every word start for each physical triple, releasing the three exact cuts and allowing partial first and last lines to draw any subset of the full line. Test both tokenizations of Follow-up 2. Require just the common initial and final per repeated sign, independent of suffix width. Count candidates, class survivors and disjoint feasible placements. Verify by a separate implementation and check each geometry including overlapping line ends on tiny examples. For survivors check the stricter two-letter ending. Compatibility only. No ranking or statistical support for relaxations.

### Follow-up 4 — Could omitted words explain the failure?

Fixed 2026-12-12T13:16:23Z. Keep each physical triple but drop the verse cuts. Test both editions and tokenizations in forward and line-reversed order at every word start. Allow up to 26 omitted source words anywhere (one full row pair's extra words), an arbitrary subsequence within that budget, never crossing a runo. Preserve only rank → (first,last), necessary for either k. Use source offset i + d[i] for cell i relative to start, d[0]=0, nondecreasing d up to min(26, available slack). Count feasible starts. Check by two independent routes, monotone domain pruning and exact branching for any unresolved constraints, with exhaustive tiny comparisons, boundary and full-size positives/negatives. If no candidates, even this relaxed condensation cannot cover a triple. Survivors give compatibility with the weak rule only. No statistical claim, no decryption.

### Follow-up 5 — Independent verse starts and alphabet resets at every physical pair

Fixed 2026-12-12T13:20:13Z. For each full-width row pair allow any exact packed start in its edition independent of every other row, with its own local iff pattern. Also test every word start without exact cuts (in the original words). Count eligible rows per common setting, triples and panels, even when allowing edition, suffix and direction to vary by row. Compare geometry-only with free starts and tabulate maximum forward panel coverage over settings on N1 and a second 999-draw null preserving every row histogram (independent uniform within-row shuffles, reject the panel for any double including joins, arm Row, otherwise N1 seed procedure). Independent replay by scanning equal pairs for each nonempty candidate set. Descriptive only, no new lead rule. This checks whether arbitrary local resets would remove the original contradictions or instead make compatibility routine. Do not select or decode verse.

### Follow-up 6 — Resolve the omission survivors

Fixed 2026-12-12T13:20:36Z after the first two omission cells (zero and four weak survivors). Recompute all starts in nonempty cells of Follow-up 4, localize and match their counts. For each weak survivor, find the least omissions needed and test full iff for both k values at the same 26-word cap by exact domain search. Independently validate surviving placements or exhaustion with a second decision procedure. If full iff survives, separately require complete lines at all three cuts, allowing omitted words within them. Compatibility only, no statistical claim.

### Follow-up 7 — Exact order-free tests by incidence counts

Fixed 2026-12-12T13:24:00Z after 87 weak placements in Follow-up 3. Under arbitrary permutations **inside each printed line**, a necessary condition for iff on all complete interior lines is equality of the multisets of per-class line-count vectors. Compare every start of Follow-up 3 and both suffix lengths. If the interior passes, enumerate the two boundary subsets to test exact compatibility and check the result against the 87-placement upper bound. Also allow arbitrary permutations across all words of each **physical pair** with fixed printed-order membership (both word conventions, packed and free starts). Here equality of three-dimensional nonzero count-vector multisets is necessary and sufficient. Independently replay the latter by counts of column multiplicities and cross-row intersections, or sorted lists of row memberships. Test examples against all tiny row permutations. No statistical credit. This tests whether membership alone, even stripped of order, already contradicts the ranks.

### Follow-up 8 — How many aligned cells must be exceptional?

Fixed 2026-12-12T13:26:30Z. Keep all packed starts and both word conventions from Follow-up 2 (also the two orders and suffix lengths). For every placement form the undirected graph on cells with an edge for an equality contradiction. The minimum number of positions one must ignore to make iff consistent is its vertex cover number. Compute the number alone via exact graph recursion (isolates, leaves, components, branching), with no substitutions, recovered keys or mapping output. Independently check the minima by another decision algorithm on all placements not ruled out by simple one-way bounds. For each rank, at most its most common token count can remain. Also reverse this bound. Check tiny exhaustive examples and report the minimum for each scope and its fraction, including the worst surviving residual for a 1–3 error explanation. This is a fixed-alignment lower bound for changes and does not model insertions or shifts.

### Follow-up 9 — Mixed missing words and extra signs at native cuts

Fixed 2026-12-12T13:30:21Z. Keep printed line boundaries, both languages, both tokenizations, both k values, both orders and all triples. Let each pair separately omit up to **two source words and two rank positions**, including alignment shifts or paired omissions anywhere. Require iff on the remaining ordered cells across the entire triple. Enumerate every set of three nonempty consecutive line spans within ±2 words of the physical widths. Count cuts with at least one valid alignment, irrespective of how many masks work. For a row with n signs and m words it suffices to retain exactly max(n,m)−2 matches, since extra matches can be dropped on both sides. Search from opposite ends with independent equality checks and compare accepted cut sets, plus forced positive, negative and brute-force tiny controls. No score, repair or fitted key. This last test covers row-wise shifts and paired errors while preserving a short fixed corruption budget.

Follow-up 9 replay fixed 2026-12-12T13:38:20Z after zero mixed hits. Independently index first-row matches by complete equality signatures, extend them through the second and third rows with direct comparisons, and count surviving paths of verse cuts at each depth. Retain the same allowed errors. This verifies the middle-first implementation and identifies how soon the row sequence becomes impossible. Prefix counts are diagnostic.

## What was run

From the repository root, `sh scripts/work/W547/run.sh` regenerates the data and compact receipts. Python 3.9 standard library, C++17 with clang++ -O3, no installations. The driver is sequential. Development used at most two heavy processes. Durations below are measured elapsed seconds of the completed components, excluding compilation, discarded attempts and write-up. Concurrent times overlap. Seeds for random placements and shuffles use the Batch 26 convention above. Small property tests also use deterministic generator seeds in the scripts.

| Under `scripts/work/W547/` | Receipt under `results/work/W547/` | Seconds |
|---|---|---:|
| base.py, main.py | main.json | 26.76 |
| replay.py | audit.json | 27.52 |
| order.py | order.json | 77.41 |
| free.py and free.cpp | free.json | 86.73 |
| disjoint.py, slots.cpp and checkslots.py | capacity.json, checkslots.json | 348.96 + 14.51 |
| omit.cpp and omit.py | omit.json | 210.85 |
| local.py | local.json | 54.95 |
| recover.cpp, recover.py and checkskip.py | recover.json, checkskip.json | 9.94 + 1.04 |
| incidence.cpp and incidence.py | incidence.json | 139.64 |
| distance.py | distance.json | 195.91 |
| mixed.cpp and mixed.py | mixed.json | 62.68 |
| prefix.cpp and prefix.py | prefix.json | 191.54 |
| finalcheck.py | finalcheck.json | 3.21 |

Generated data stay under `generated/work_W547/`. SHA-256 and sizes are in the parent receipt's `bulk` field for reject.tsv (main), free.in and free.bin (free), capacity.in (capacity) and prefix.in (prefix). Executables are disposable build products. The 15 compact receipts total 294,817 bytes, largest 106,165. Their generated-data pins were checked directly. No changes were staged. Runos are 1-based, verse and word positions within a runo, row pairs and local cell positions are 0-based. In main.json each window is [panel index, pair index, start relative to payload, three widths, scopes]. Add one to a payload start for body clock. A free.json maximum is [length, panel index, payload offset, runo, word offset]. The digit of rev is 1 for reversal within each line. Join 1 removes the listed internal word connectors before splitting.

## Results

### Geometry and primary comparison

The two derived carriers, physical extraction, rank inventory and all R intervals agreed. The retained payload has 1,018 cells. K has 22,254 English lines / 129,259 words and 22,795 Finnish lines / 68,189 words. The Finnish asterisk divider carries no letters. The English table-of-contents mention of EPILOGUE is outside the verse. The alternate joining rule leaves 124,581 and 67,291 words respectively.

Every panel starts with a 24/26/26 triple. Each has 104 eligible English starts and 849 Finnish. A further seven 26/26/26 triples (E2, twice in E3, W3, E4, W4, E5) each admit 83 English and 855 Finnish starts. These are counts of **start × physical triple** placements. Many triples reuse the same verse span. The scopes overlap.

| Scope | Triples | Starts tried including overshoots | EN packed | FI packed | Packed × 2 suffixes × 2 orders | Full hits |
|---|---:|---:|---:|---:|---:|---:|
| Full width, framing removed | 16 | 720,784 | 1,517 | 13,626 | 60,572 | 0 |
| Untouched full width only | 7 | 315,343 | 581 | 5,985 | 26,264 | 0 |
| Including short endings | 25 | 1,126,225 | 2,280 | 21,185 | 93,860 | 0 |

The 16 primary windows require 17–33 equal-rank pairs across row boundaries each (378 total, counting overlaps). **Zero** candidates reproduced even just these mandatory ties. Conversely none preserved every cross-row token repetition as a rank tie. None matched the three within-row patterns independently. With short endings included the 25 windows require 11–33 ties each (526 total). Still none preserve all mandatory rank ties. Only Finnish k=2 gives any survivors of the converse alone, 26 forward and 25 reversed. Neither direction alone suffices for iff.

| Full-width source | k | No adjacent token repeat forward / reversed | Longest exact prefix forward / reversed | Exact panels forward / reversed |
|---|---:|---:|---:|---:|
| EN | 1 | 905 / 978 | 17 / 17 | 0 / 0 |
| EN | 2 | 1,371 / 1,421 | 25 / 18 | 0 / 0 |
| FI | 1 | 91 / 142 | 21 / 23 | 0 / 0 |
| FI | 2 | 2,707 / 2,818 | 26 / 26 | 0 / 0 |

One example from reject.tsv is English runo I lines [20,24), [24,28), [28,33), k=1 forward on E1 starting pair 0. Positions 4 and 10 both encode (W,H), yet the ranks are 75 and 66. They are the first conflict by later then earlier index. Each TSV line stores language, k, direction, runo, four cuts, panel and pair, then later j, earlier i and whether the token was equal. The independent Python check worked backwards from line ends and compared previous-occurrence distances. It verified all 93,860 contradictions, their earliest coordinates, every count in the 200 per-window records and all 24,975 N1 windows. The free.bin extension uses four bytes per full triple placement, (j,i) for rank → token then token → rank, in free.cpp setting, runo, panel, window, start order. A j equal to window length denotes no conflict in that direction.

All 24 full-size legal positive placements passed and all 24 corrupted placements failed in both comparisons. main.py uses successive placement cases 1–24, EN then FI, k=1 then 2, forward then reverse, first, interior and short-ending shapes. A random legal packed placement receives distinct sampled ranks excluding the head, then one cell at the second-row start, third-row start or last position is changed to force a contradiction without doubles. All 999 N1 packets (34,448 single-panel attempts) had zero panels in either direction, as did the Eyes. Every inclusive tail and Holm-adjusted value is 1. The test distinguishes exact planted examples, but zero is also the entire observed null distribution. There is no statistical evidence for an unusual mismatch. No candidate plaintext was selected or decoded.

### Follow-ups 1, 3 and 7 — What order can change

For a repeated sign to designate an edge, at least one edge type must be available in every implicated line at the required multiplicity. Distinct signs can then compete for the same word slots. In the 1,517 English full-width placements, 17 pass pairwise availability, 14 pass each sign individually, **zero** pass simultaneous capacity. In Finnish none pass even pairwise availability. At least five Finnish sign classes lack support and at least five positions conflict even before competition. The English separate lower bounds are zero. With short endings, EN gives 20 → 17 → 0, FI 0 → 0 → 0 and a minimum of three unsupported classes and three cells. This obstruction also applies to richer tokens that determine both edges. Requiring only initials gives 0 EN and 0 FI full-width feasible cases, only final letters gives 5 EN and 3 FI. These are weaker one-way tests.

Removing all cut requirements as well admits weak placements. Counts below allow arbitrary order inside lines and arbitrary boundary subsets, still requiring a repeated sign to preserve both word edges.

| Words | Starts across 25 windows | Individually possible | Simultaneously possible | Also possible with two-letter ending |
|---|---:|---:|---:|---:|
| EN original | 3,140,225 | 16,007 | 43 | 24 |
| FI original | 1,613,475 | 0 | 0 | 0 |
| EN joined | 3,023,275 | 15,172 | 44 | 23 |
| FI joined | 1,591,025 | 0 | 0 | 0 |

All 87 weak placements fail iff even on the interior lines alone, independently checked in checkslots.py. Counting each edge type's occurrences per complete interior line gives a vector that must equal some rank's corresponding vector, including multiplicity of identical vectors. None of the 18,736,000 starts × suffix choices pass. The distinct alternative of permuting **all words inside each physical pair** also fails 0/18,736,000, including 0/94,194 packed. Three-row count vectors suffice there because equal vector multisets let each row place its occurrences independently. Sorted row memberships and base-27 counts agreed. Small-case checks covered 502 capacity cases, 500 subset cases and 500 permutation cases. The word-slot search and a separate search consuming line inventories agreed in all 100 window/tokenization records.

### Follow-ups 2 and 5 — Free offsets and resets

There were 1,585,311,040 pairs of starts across the 16 settings, counting even short available suffixes. A scan along alignment diagonals stops at the earliest equality violation. The reverse scan tracks the longest valid suffix instead. Each checks both implications as well as iff. The longest exact match was 33 EN / 34 FI, versus 59 cells in the shortest triple. The 34-cell case is reversed Finnish k=2, original words, E5 payload 59 and runo L word 778. It is only a length diagnostic. The one-way maxima were 41 EN / 40 FI for rank → token and 49 EN / 61 FI for token → rank. **None** of the 37,472,000 physical triple placements pass even one implication in full. Direct repeated-pair scans and 24 positive / 24 damaged boundary checks passed.

With completely independent starts and naming by row, only E3 pair 2 and W3 pair 2 of 34 full-width pairs have any packed match. Free starts add E2 pair 2, E3 pair 3 and E5 pair 1. No triple survives, even varying all settings row by row. Among 999 N1 packets the maximum forward panel count under a common setting is 0/1/2 in 982/17/0 packed and 914/83/2 free. The same counts under the row histogram null are 999/0/0 for both. These comparisons are descriptive.

### Follow-ups 4 and 6 — Skipped words

Two exact solvers compared all 18,736,000 placements under the 26-word allowance. The forward solver raises minimum offsets using consecutive equal-rank constraints. The backward one uses predecessor chains over whole classes to lower maximum offsets. Each branches if the bounds do not themselves form a witness. They agreed and passed 1,000 tiny exhaustive cases and 26 legal positive / 26 negative endpoint examples. The weak counts in original forward / reverse, joined forward / reverse order were EN 0/4/3/12 and FI 0/5/0/5. Every case used a short ending (E3 pair 3 or W3 pair 2) and needed 22–26 omissions. The 29 overlapping starts yielded **0/58** exact cases over the two suffixes. A domain search on ordered positions verified each minimum and a separate all-pairs bit-mask decision checked the exact rejections, with 500 tiny brute-force comparisons. No line-cut survivor step was needed.

### Follow-up 8 — Aligned exception counts

A retained set must contain no contradictory pair, so ignored cells have to cover every edge of the conflict graph. The exact recursion removes isolated vertices, keeps vertices whose neighbours are mutually adjacent, splits components and branches on deleting a vertex or all its neighbours. For the independent check, group co-occurring rank and token values with multiplicity m. Construct m unit edges between levels i and m+1−i at the two endpoints, i=1,…,m. Any consistent retained set can use disjoint unit edges for all its cells. Thus maximum unit flow bounds the number retainable from above. This is enough to check a lower bound on ignored cells. Equality also follows from bipartite matching duality, since integer endpoint charges covering each multiplicity m cover the unit edges by taking that many lowest levels. Only scalar counts are used, with no cipher key output. One-way bounds plus 12,032 flow checks confirmed lower bounds at the shape minima. There were 439 additional checks of placements attaining the minima and 300 tiny exhaustive cases.

| Scope | Packed tests including joined words | Minimum ignored | Smallest fraction ignored |
|---|---:|---:|---:|
| Full width | 121,256 | 22 | 28.95% |
| Untouched | 51,884 | 23 | 29.49% |
| Including short endings | 188,388 | 15 | 23.61% |

The minimum count and fraction can occur on different windows. On the original full-width menu the English forward / reverse minima are 24 / 25 and Finnish 23 / 22. Even granting three arbitrary aligned exceptions still leaves at least 19 more necessary on full-width windows, or 12 including short endings. Ignoring cells gives a bound. It does not construct replacement words.

### Follow-up 9 — Shifted errors

Both scans in mixed.cpp index middle-row deletion masks and compare the retained cells from opposite ends. One uses first-use codes and pair comparisons, the other previous distances. The independent prefix.cpp replay starts at the first row, uses full first-position strings, then joins compatible masks across row boundaries. It parses the targets from CSV and encodes the two word tapes separately. finalcheck.py counts eligible cuts independently by summing earlier paths at each line end. These counts include different legal cuts of the same start, two orders and both k values.

| Scope | Cut and setting comparisons | Middle row passed initial filter | All three compatible |
|---|---:|---:|---:|
| Full width | 15,103,524 | 452,821 | 0 |
| Untouched | 6,596,436 | 351,217 | 0 |
| Including short endings | 23,600,036 | 462,961 | 0 |

All 400 replay cells agreed. The independent search admitted 217,846 first-row cut prefixes across all settings and windows, zero through two rows. A prefix only reserves one nonempty line for each remaining row, so it need not have an eligible continuation by length. The negative applies to prefixes that could begin these triples. The middle filter uses hashes for candidate retrieval only, with full checks for acceptance. Tests passed 300 tiny brute-force comparisons and 24 positive / 24 negative repeated-label full-size controls, with a separate 24 nearly all-distinct plants and their invalid mates checked at planted cuts.

### Implementation checks

The initial note saved the literal date command in the freeze line. I replaced it with the UTC shown by the same shell call. The test itself was written before evaluation. The independent reader initially stopped at a table-of-contents heading. Its first conflict check also initially used the nearest previous occurrence instead of the earliest. After correction it reproduced every verse token and rejection. Two slow word-slot traversals were stopped and replaced with a connected-component search. A missing zero field in the replay printer was treated as zero and the complete comparison rerun. The first expensive graph decision replay was replaced by the flow bound. For mixed errors I stopped slow all-distinct stress runs, fixed an empty-list check in a pruning optimization before the completed scan and used repeated-label controls. The original stress examples were separately checked by direct witnesses and the prefix implementation. No stopped attempt contributes a negative. The compiler launcher reported a blocked external cache write, but local builds succeeded. All measured menus above finished, no candidate required a plaintext reading and no fitted Eye recovery was attempted.

## Limits

This is a finite rejection of two editions, stated word boundaries, specified edge tokens and a stable equality pattern across a triple. The tests use already published panels. A repeated rank need not identify one word edge under a changing code, and other source texts may have different patterns. The relaxations were tested separately. For example, the arbitrary permutation and 26-omission allowances were never combined. The absence of exact null hits makes the primary statistic uninformative for near matches.

## Next

No further W547 run proposed. The exact menu is exhausted and fails even without fixed verse cuts, with line or row permutations, or with the stated mixed errors. The independent prefix check fails before a third pair. A different source or a changing edge code would need a separate hypothesis. I stopped short of an hour because those changes would leave this item's claim.

WORK_SUMMARY id=W547 verdict=NOTHING readable=no gate=none eye_data=yes minutes=40
