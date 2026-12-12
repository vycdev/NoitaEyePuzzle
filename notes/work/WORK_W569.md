# W569 — Try the telepathy log as paired questions (Codex worker, GPT-6, 2026-12-12 21:23:25–22:21:15 UTC)

## Result
Neither the two questions nor the full quotation matched any of the 25 possible placements.
The two copies of LANGUAGE use opposite word parities. Each still needs two pairs of repeated glyphs internally, and no eight-cell window has both.
Even with arbitrary skipped glyphs and panel reordering, neither paired text can preserve all the required equalities.
This rules out these readings of the English quotation. It gives no decoder or evidence against other sources.

## Test as fixed before running

Frozen 2026-12-12 21:24:07 UTC before loading E.
Batch 27 conditional crib test. Take the exact English quotation in notes/gather/GATHER_2259.md F2259-18 (S2259-17, Log #20), bounded by notes/check/CHECK_2259.md to Arn's speculation. Short left ends at the first LANGUAGE. Full left includes THINK through RIGHT. Both right parts begin IF YOU COULD and end LANGUAGE AT ALL. Delete punctuation and spaces after splitting into words with internal apostrophes. Each letter gets its uppercase character, continuous zero-based word index mod 2 and a flag for the 2nd, 4th, … member of a run of identical tagged letters. No seam reset. Report all repeated word indices, parities and corresponding LANGUAGE predictions. No guarantee both nouns have the same parity.

Use W556 guide.load via W483 screen.inputs (corpus.py, data/derived/messages.json and trigrams.csv) and blocks.physical for independent triangle reconstruction. Ascending ranks, omit raw 0, verify value 66 at clock 0, use only clocks 1 through end in E1 W1 E2 W2 E3 W3 E4 W4 E5. For each text exhaust all starts fitting a single payload and each nonwrapping adjacent pair with left flush right, right flush left. Require exactly the same partition across the entire placement. Record first conflicting pair by later then earlier index. Replay from punctuation with an independent pair matrix against first-occurrence codes. Verify 24 injected legal cases including edges and seams and 24 forced binding errors.

Score total exact placements over both texts and both geometries. Use 999 N1 packets, independently shuffling each payload uniformly rejecting adjacent repeats including its head edge, and 999 whole-word controls keeping LANGUAGE in place, shuffling remaining words separately inside each part, short left then full left then common right. Recompute tags and all placements. Seed Python Random from big-endian SHA256(W569|arm|case) with arms N1, words, plant and zero-based case, E order. Require a hit and both inclusive plus-one upper tails passing Holm .05 for SIGNAL. A match alone means compatibility. Zero excludes these placements only, incomplete tests or failed controls give UNCLEAR. No naming, key search, decoding or gate.

Targeted telepathy, IF YOU COULD, LANGUAGE AT ALL, F2259-18 and word parity searches in notes/IDEAS.md and data/research-map.json found the narrative observation and 1054-VOICE2 (word parity in a changing accumulator), no equivalent crib. W556 used another source and per-character occurrence parity.

### Follow-up 1 — isolate the necessary word patterns

Fixed 2026-12-12 21:25:29 UTC after the main scan. Drop every other constraint and look for the two internal equalities of LANGUAGE (A and G), the two of THINKING (I and N), and the unchanged 12-letter I WAS THINKING at its printed lag. Check each separately, the two nouns together at either observed text distance under both same and opposite parity, and both nouns anywhere in E order, nonoverlapping. Include arbitrarily cut words by joining all nine payloads without heads, no wrap. Also report intact within-panel counts. Test the necessary equalities only as well as exact partitions. A zero for a necessary condition closes that relaxation. Verify by direct pairs versus lag masks, with legal planted patterns and broken equalities. Descriptive only, no lead from relaxed survivors.

### Follow-up 2 — how many cells have to be ignored?

Fixed 2026-12-12 21:26:17 UTC. On all primary placements compute exact minimum erasures to make the two partitions agree on retained cells. Each nonempty intersection of a token block and a rank block has weight equal to its size. Compatible retained cells occupy a matching, and conversely every matching allows all its cells. Use maximum weight matching checked by independent min-cost flow and small exhaustive subsets. Also drop either direction (unlimited aliases per token or token collisions), then retain only the necessary condition that the same rank cannot mean different plain letters, even with arbitrary aliases, with and without a fresh alphabet at each panel. Recheck one-way costs by explicit per-block subset or class sizes. These are deterministic distances, no naming, no key construction and no statistical claim. Positive minima reject the respective exact versions.

### Follow-up 3 — any seam and optional separators

Fixed 2026-12-12 21:27:12 UTC. Keep only equal rank implies equal plain letter inside each panel. Use any start on the concatenated forward payloads, with a free wildcard or nothing independently at every word break. Allow seams even inside words. Count minimum erased letters and tied alignments over both versions separately. Test the common right part as a necessary condition too. Reuse W556 panels.cpp with a budget from an explicit feasible witness or a completed independent minimum, two billion node limit per input. Independently compute by bounded enumeration of fixed fragments with panel edges as cuts, retaining costs and multiplicities. Check against tiny complete masks and planted positives/negatives. A positive certified lower bound rejects the exact reading even with arbitrary disjoint aliases per panel. A cap leaves its unproved range UNKNOWN. No statistical selection.

### Follow-up 4 — arbitrary ignored glyphs across the entire inscription

Fixed 2026-12-12 21:29:52 UTC. An orthogonal relaxation. Retain the implication equal tagged letter implies equal rank, allow all collisions and any number of skipped glyphs between any letters. Seek increasing subsequence indices on the full 1,018-cell stream, without wrap. For both quotes and the shared IF part, take projections keeping only the equality constraints of the most frequent token groups, treating all remaining positions as free. In order of decreasing count then first appearance, extend through six groups or stop at the first infeasible projection. Require only index feasibility. Use greedy earliest and latest subsequence bounds, enumerate possible equal-position classes for projected groups, no assignments outside the projection. Replay in reverse and by a second constraint method, check against tiny exhaustive cases and full-size positives. If needed stop at 10 million branches per projection per direction, any cap UNKNOWN. A failed projection excludes the full version with arbitrary nulls on this forward stream. Success in a projection gives no positive evidence.

### Follow-up 5 — panel order and omitted wording

Fixed 2026-12-12 21:31:03 UTC. Extend the subsequence projection on the common right part until failure or 12 groups. Then allow arbitrary permutations of all nine panels, each at most once, retaining forward glyphs inside each. Test the short and full paired versions, count order only as a nuisance parameter. Start with the frequent groups as above and continue to 10 or first infeasibility. Use subset DP on longest reachable source prefix, monotone under extra progress. Restrict class counts by required occurrences when groups share a rank. Check against tiny complete panel permutations and all choices of subsequence. Independently replay exclusions with reverse-prefix DP or explicit propagation of reachable cuts. Include full-size legal shuffled-panel plants. Bound at 10 million partial projections or 600 seconds per version per direction. Any proven failure rejects this arbitrary-order, arbitrary-null reading. No positive inference from partial success or caps.

### Follow-up 3 replay extension

Fixed 2026-12-12 21:34:52 UTC while W556 full is running. Independently count the same minima along one stream using start-to-end dynamic programming. For every physical cut and text prefix, retain only the cheapest prefix cost and multiplicity. For pruning, lower-bound future cost by splitting at additional fixed word breaks and forgetting prior rank classes there. Use no W556 node cap on this separate check, stop at 900 seconds per text with any capped replay UNKNOWN. Check tiny and injected cases by the same oracle as above. No change to the menu.

### Follow-up 6 — isolate the effect of pairing

Fixed 2026-12-12 21:36:40 UTC. On the forward stream extend right-only to all repeated equality groups, leaving singleton letters free. If that survives, check exact partition feasibility by requiring different groups on distinct ranks and handling singleton positions explicitly. No recovery of unobserved text, map output or key extension. Use a next-position table and separate backwards mask replay, matched short brute force and at least 24 injected legal cases. 100 million nodes or 300 seconds per direction for each question. On a cap report only complete results. This distinguishes failure of the IF part alone from failure added by the left context.

### Follow-up 7 — certify the hard subsequence cases

Fixed 2026-12-12 21:38:14 UTC during the first right and permutation runs. Seek an additional exact check of the right-only verdict using both directional position bounds at once. For every repeated group intersect rank supports in the remaining intervals and branch on the smallest domain, optionally further enforcing the ordering of its own occurrences. Check both orientations, tiny exhaustive comparisons and legal injections. Same relaxed then exact tests. Stop at 600 seconds or 50 million visited nodes per direction and mode, report caps separately. No new credit from witnesses.

For panel permutations, cache which panel transitions remain possible after each projection using both forward and reverse attainable prefixes. Children only delete paths. Seek a conclusive replay through ten groups or first failure in each text under 900 seconds or 500 million extensions per text. If needed, use both orientations and reverse the tie order inside a frequency class, retaining the same target projection. Check against exhaustive tiny permutations, injected positives and completed entries of the first solver. A timeout is UNKNOWN for that run. No change to the primary test.

### Follow-up 8 — smaller certificates

Fixed 2026-12-12 21:40:34 UTC. On the forward stream isolate an inclusion-minimal failed set of repeated token groups for each version, starting with the first failed projection already proved or all repeats on right. Remove groups from least frequent upward (later first occurrence first on ties), keeping their cells as unconstrained positions. A group is dropped only after a complete negative. Verify failure of the final set by an independent necessary-subsequence search. Verify minimality by checking actual increasing index witnesses after each single group release. Stop at 60 seconds per deletion or 900 seconds per version, with minimality UNKNOWN on incomplete deletion tests. No global smallest-set claim.

For arbitrary orders, if the short case survives ten, try one projection retaining the top 15 groups, then up to 19 if needed, in the same graph method, both traversal directions. Use 900 seconds or 500 million extensions per run. Seek a separate proof with a different branch ordering if an earlier run caps. Partial matches do not count as solutions.

### Follow-up 9 — unlimited nulls with disjoint homophones

Fixed 2026-12-12 21:42:21 UTC. Keep the printed split and use the necessary right-hand passage on a single panel. Drop its flush-edge requirement. Allow arbitrary skipped positions, even within words. Require only that equal ranks on retained cells imply equal bare letters, with no limit on aliases. For all nine payloads use scripts/work/W556/subseq.cpp, two independent directions (suffix greedy bound and prefix bitset), 500 million nodes per direction and panel. Check small complete enumeration plus 24 legal and broken plants. If a right embedding survives then check the full short concatenation on E3, and the right part with parity and flag retained as distinguishing features, to identify remaining necessary conditions for paired placements. No inference of a key. Reject only on complete proofs. Record any caps.

### Follow-up 10 — punctuation and the two LANGUAGE phases

Fixed 2026-12-12 21:45:20 UTC. Keep all letters in order on the forward stream with unlimited ignored cells, collisions allowed. Independently toggle or keep word parity at every internal question mark, comma and apostrophe in each quoted version, on top of normal word advancement. This includes arbitrary boundary phase restarts at these marks and either parity relation for LANGUAGE. Preserve flagged doubles, leave flag singletons free. Count distinct phase schedules, group by whether the two nouns have the same phase, and test the eight most frequent repeated groups per schedule, expanding to twelve then all repeats if required. For each stage require only equalities of the selected groups. Reconstruct the schedule independently from punctuation positions among letters. Use interval bounds and replay decisive negatives by independent group extensions. Cross-check all schedules with plants and fixed no-toggle cases. Per case 60 seconds for interval search, replay capped at an aggregate 900 seconds, any unverified cells UNKNOWN. No statistical interpretation, and no variation in spelling or word order.

### Follow-up 11 — resolving the longest payload

Fixed 2026-12-12 21:48:27 UTC during the long one-panel run. Target E3 on the IF part and any capped panels of Follow-up 9. Repeat exactly the same rank-to-letter implication by maintaining one unprocessed interval. Strip forced matches, mismatches and free singletons from both edges. For a repeated unbound edge either take or skip it, preferring higher multiplicity, respecting every earlier equality. Upper-bound advancement in the remainder with blocks that forget only new inter-block ties, as in W556 bands.cpp. Use widths 18 and 22 with opposite tie preferences and orientations, one billion outer nodes or 750 seconds each. Replay by independent W556 bands.cpp if both original directions capped, up to 100 million nodes per direction. Verify on exhaustive short controls and planted cases. A complete failure rejects that embedding even if other searches cap. A cap alone remains UNKNOWN.

### Follow-up 12 — audit the loose survivor

Fixed 2026-12-12 21:57:12 UTC after the 600-second reverse cap on the ten-group short permutation check. Seek an explicit index witness to that weaker condition. On the first feasible ten-group projection in dag.cpp forward traversal, enumerate orders lexicographically with an independent greedy scan and export only the panel order and 127 increasing position indices. Check all required pairs directly in Python, record the first contradiction to the full partition and check the same witness backwards. If none exists, withhold the loose survivor. This audit cannot alter the 15-group rejection or the exact test.

Follow-up 10 implementation correction, 2026-12-12 21:59:20 UTC. Short schedules finished. Before any full schedule reached the Eye scan, the full plant caught the two Ts across IT, THEY'RE when flipping that comma. The first implementation flagged only literal in-word runs. Recompute the flag over the phased letter stream exactly as in the main test, independently via run grouping and consecutive-token comparison. The extra T flag is itself a singleton. Keep every mask and threshold unchanged, recheck short.

### Follow-up 13 — independent alias certificate

Fixed 2026-12-12 22:00:54 UTC after both interval passes finished and W556 forward bands capped. Verify the IF-only disjoint-alias result by branching on the next source cell at whichever end has fewer possible indices before a dominating free choice. Bound every node by bit-parallel subsequence reachability using only constraints from previously consumed positions. No block bound. Compare to short exhaustive and 24 positive / negative placements, then run all nine including E3, limit 900 seconds or 4 billion nodes per panel. A cap in this distinct proof remains UNKNOWN. No further changes to the alias rule.

### Follow-up 14 — control the repeat burden

Fixed 2026-12-12 22:01:45 UTC. In the requested word shuffle, moving a word between parities can change its binding burden. Report each repeated word's same/opposite parity counts in the original 999 text controls. As a sensitivity check, generate 999 additional word permutations restricted to slots of the same parity inside each part, LANGUAGE fixed. Shuffle short left, full left and common right in that order, even then odd, arm parity. This holds token histograms and equality pair totals fixed. Repeat the full menu. Recheck all three ensembles and the actual menu independently with equal-pair sets and CSV ranks. Record exact totals, no additional positive decision or change to the original two-test rule.

### Follow-up 15 — isolate the paired nouns under insertions

Fixed 2026-12-12 22:04:05 UTC. The zero-skip noun fails locally. Quantify how much loosening just those words requires, without enforcing the remainder of the log. On the forward stream, keep room for 21 letters before the first L, 85 (short) or 118 (full) between the first E and second L, and five after the final E. Let k be the larger number of ignored cells internal to either eight-letter word. Find the smallest feasible k under the actual disjoint parities and, separately, equal parity. Require the exact 16-cell partition on those words only. Search through k=80 by repeated-rank anchors and check minimality independently via a second traversal or explicit enumeration at k and k−1. Use tiny exhaustive tests and plants. Budget 300 seconds per method and arm, caps UNKNOWN. A partial fit is a measure of how weak this isolated comparison becomes, with no evidential or gate credit.

### Follow-up 16 — account for the three-skip noun placements

Fixed 2026-12-12 22:06:06 UTC after the noun threshold. The two opposite-parity examples use identical relative omissions in the words. Exhaust all masks at k≤3 (including different masks on the two words), every forward start satisfying the same slack allowances as Follow-up 15, with the printed opposite parities. Count shared masks, distinct matching spans and pairs before and after excluding spans crossing seams, intersecting clocks [0,24), or intersecting either leg of A (all 18 rows of results/eye_passage_context_atlas_20261029/ATLAS.json, verify core signatures). Separately check against panel clocks and native joins and identify any examples inherited from a literal or relabelled copy by comparing whole-window partitions. Replay by independent repeated-position enumeration. This is post-selection accounting only. No statistical inference or crib credit even for a shared mask.

### Follow-up 17 — conditional cross-check of E3

Fixed 2026-12-12 22:12:10 UTC while bitreach is running. Only if the bitset-only check caps, combine the independently implemented W556 longest-block routine (width 18) with an ordered list of possible positions for the next text endpoint. Choose the side with fewer candidate cells before greedy dominance, break ties by remaining repetition count. Recheck all small and planted cases, then the right-only bare-letter E3 case. Limit 500 million outer states or 900 seconds, UNKNOWN at cap. This tests that the interval proof is reproducible with a different traversal and state representation. No new arm.

## What was run

From the repository root, prefix paths below with `scripts/work/W569/`. Run `sh scripts/work/W569/build.sh` (installed macOS Command Line Tools, C++17 -O3, executables under generated/work_W569), then `python3 -B` on each Python entry in order. Python 3.9.6, standard library. The compact receipts in results/work/W569/ contain actual timings, counts, coordinates and checks. No external text downloaded. The 22 JSON receipts total 76,273 bytes, largest 15,806.

| Entry | Receipt | Scope | Seconds |
|---|---|---|---:|
| log.py | test.json | main test, plants, both control ensembles | 12.35 |
| anchors.py | anchors.json | local repeats and unrestricted seams | 0.07 |
| distance.py | distance.json | five erasure distances | 0.86 |
| edges.py | edges.json | optional breaks and panel cuts, right / short / full | 1.22 / 20.69 / 136.01 |
| panelcheck.py | panels.json | W556 replay at the observed bounds | 0.74 / 42.46 / 165.98 |
| stream.py | stream.json | extra spacing replay | 0.42 / 7.11 / 26.53 |
| skip.py | skip.json | fixed order, unlimited skips | 2.42 |
| order.py | order.json | longer right projection and reordered panels | 1,433.34 |
| right.py | right.json | all right-hand repeat groups, capped | 78.82 |
| right.py --bounds | bounds.json | interval check of same question | 1.85 |
| dag.py | dag.json | reorder replay with restricted transitions | 27.59 |
| deep.py | deep.json | extended short projections | 409.10 |
| core.py | core.json | certificate reduction, full / short / right | 0.08 / 0.14 / 2.85 |
| aliases.py | aliases.json | single-panel disjoint aliases with skips | 678.98 |
| punct.py | punct.json | boundary phase schedules | 11.57 |
| interval.py --e3 | interval.json | two-sided alias replay and W556 bands | 269.42 |
| witness.py | witness.json | ten-group placement certificate | 11.34 |
| bitreach.py | bitreach.json | independent alias check | 902.17 |
| control.py | control.json | parity-preserving controls and pair replay | 20.74 |
| noun.py | noun.json | minimal internal skips, both methods summed | 0.28 |
| masks.py | masks.json | small-mask atlas audit | 0.98 |
| cross.py | cross.json | W556 block plus endpoint check | 263.35 |

Times are wall durations from monotonic timers. Long jobs overlapped, at most two CPU processes. Compilation and some fixture setup are outside per-case timings. In interval.json the final field of a bands row counts prunes, while the corresponding interval field measures elapsed seconds. All auxiliary seeds use the same SHA256 convention as the primary, with arm strings and zero-based iteration in the scripts. The W556 programs used here are panels.cpp, subseq.cpp and bands.cpp. The Python entry points import W556 guide.py and subseq.py without running their own experiments.

## Results

Implementation checks caught a plant builder using first positions as dense codes, a local phrase check restarting parity at AS, and a missed seam cut in the first version of edges.cpp. The first failed in plant setup, the second in a source assertion and the third in a small exhaustive control. Corrected before using those tests on the target. The punctuation correction is logged above. The small noun oracle also caught a recursion that revisited the second word instead of returning. Fixed before the noun threshold scan. No success threshold or input was changed.

### Main screen

All 1,036 physical triangles agree with the CSV and the independent rendered-stream construction. Removing raw 0 and reserving head 66 on each leaves 1,018 payload cells. In test.json, a site is geometry, zero-based panel number and first body clock. First conflicts and flag positions use zero-based letter indices in the combined text. All nine possible one-panel starts are on E3, clocks 1–9. Full needs 160 cells and the longest payload has 135. Each of the eight joins can accommodate either split.

| Text | Left + right | Types | Equal pairs | One-panel hits | Join hits | First incompatible index range |
|---|---:|---:|---:|---:|---:|---:|
| Short | 29 + 98 | 41 | 232 | 0/9 | 0/8 | 3–13 |
| Full | 62 + 98 | 44 | 367 | 0 feasible | 0/8 | 4–12 |

Every placement already fails in the left part. For example, on E3 starting at clock 1, T in THEY and O in DON'T (letter indices 5 and 10) receive the same rank. On the full E1→W1 join the collision is T and Y in THEY (indices 5 and 8). These are contradictions without relying on what any rank means. Neither noun pair by itself fits its exact 16-cell partition at any placement.

All repeated words are below. The same indices apply in one panel and across joins because word parity continues. The unplaceable full one-panel text has the same source pattern. An odd and an even occurrence require disjoint rank sets under this test.

| Word | Short indices | Full indices | Required parity |
|---|---|---|---|
| LANGUAGE | 5,28 | 5,34 | odd, even |
| YOU | 7,20 | 13,26 | odd, even |
| I | 11,15 | 17,21 | odd, odd |
| WAS | 12,16 | 18,22 | even, even |
| THINKING | 13,17 | 19,23 | odd, odd |
| IT | once at 18 | 8,24 | even, even in full |

The first LANGUAGE starts at letter 21 in either version. The other starts at 114 or 147. Internally each requires A at offsets 1 and 5, G at 3 and 6. Across the two copies the prediction is inequality, including every aligned letter. All eight aligned comparisons differ in all short placements. In full, W1→E2 repeats the rank at offset 1 and E4→W4 repeats it at offset 2. The other six joins pass those eight inequalities alone. The flag marks the second E of NEED, second S of MESSAGE and second L of ALL at 86/101/126 or 119/134/159.

All 24 injections gave a single hit at the intended location and the 24 one-cell splits or mergers gave none. The test included each join in both versions and both ends of the E3 range. The full menu gave zero in all 999 N1 and 999 word controls (49,950 control placements). Inclusive upper tails both 1, Holm-adjusted both 1. These controls also show why the failure is a logical incompatibility with a fixed reading, with no evidence of an unusual Eye statistic. No decoded outputs were generated.

### Follow-up 1

Neither LANGUAGE nor THINKING has even its two required equal pairs in any of 1,011 eight-cell windows. This includes all 955 windows wholly within a payload. Consequently no choice of distance, noun parity or intervening material works if the words themselves are intact and like letters within each word must agree. THINKING needs offsets 2=5 and 3=6. The printed I WAS THINKING occurs twice at distance 14. In 993 windows spanning both copies, 843 have no aligned match and 150 have just one, against 12 required. Across the whole stream there are 13 matching positions at lag 14, none consecutive. Four injected patterns and their four broken versions passed the direct and lag checks.

### Follow-up 2

Minimum to maximum letters erased, across placements. The one-way columns specify which equalities force the others. Local uses independent rank meanings per physical panel. Erased cells do not move their neighbors or change parity.

| Text and geometry | Exact | Token → rank | Rank → token | Rank → letter | Local rank → letter |
|---|---:|---:|---:|---:|---:|
| Short, one | 83–88 | 83–86 | 58–63 | 55–59 | 55–59 |
| Short, join | 83–87 | 82–86 | 57–62 | 54–62 | 36–45 |
| Full, join | 111–116 | 109–115 | 83–88 | 76–84 | 48–59 |

The exact columns use weighted partition intersections. The two solvers agree on every placement and 160 tiny exhaustive examples. Each one-way distance sums block size minus largest compatible class, checked again by counting disagreements.

### Follow-up 3

For W words, M letters and k separators, there are C(W−1,k) choices and 1,019−M−k starts each. All three methods agree, including tie counts. A mask bit in edges.json means one ignored position after that word, starting at bit 0. Example spans are half-open in the concatenated payloads. These are witnesses to the minima only.

| Text | All alignments | Minimum erasures | Ties | Example span |
|---|---:|---:|---:|---|
| IF onward | 15,250,489,344 | 7/98 | 12 | [603,717) |
| Short pair | 941,671,579,648 | 18/127 | 140 | [834,981) |
| Full log | 57,793,079,934,976 | 27/160 | 288 | [749,932) |

Even the longest spaced variant has 196 cells. Crossing three seams would require two entire consecutive middle payloads plus two more cells. The shortest such pair totals at least 198. Thus edges.cpp can split into an independently minimized beginning, optional complete middle panel and ending. A cut is immediately after a consumed cell, so an omitted boundary space belongs to the right. Relaxing rank histories every eight optional spaces bounds the remaining cost below. W556's independent dynamic program propagates prefix minima and counts at panel cuts. stream.cpp scans from each start and merges at the seams with a separate lower bound forgetting history every 11th space and at panel changes. Each passed 240 small complete enumerations and 24 positive / 24 damaged long cases.

### Follow-ups 4–7

For an equality group, all its chosen positions must fall in one observed rank class. Other groups can use that same class in these relaxations. Constrained positions use their earliest possible next occurrence. Free positions still consume one cell. This leaves maximal room for every suffix. Exhausting choices for just a few groups can therefore reject all placements. The following subscripts are word parities. No double flags are active in these groups.

| Text | Last passing frequent prefix in forward order | First failing prefix |
|---|---|---|
| Short | 5 | E₁ A₀ N₁ O₀ A₁ I₁ |
| Full | 2 | E₁ A₀ T₀ |

In natural order, full takes 3,936 nodes at failure and short 37,333. Reverse scans and the Python reverse bit masks agree. Checks included 300 exhaustive small sequences and 24 injections. For the common right part, all first 12 groups fit in this weakened sense. Testing all 23 repeated groups in frequency order hit 100 million nodes both ways, hence UNKNOWN in right.json. A separate complete search in bounds.json intersects the rank sets between earliest and latest possible wire indices at each occurrence, branching by domain size divided by frequency. Both directions proved failure at 1,035,701 nodes each. The 16 singletons are free. The stronger exact check was unnecessary. Both methods were tested on 160 exhaustive tiny problems and 24 legal injections in both directions and both equality modes.

Arbitrary panel orders use all 9! = 362,880 possibilities implicitly. After the same subset of panels, reaching a longer source prefix dominates every shorter one because all extra wire cells can be skipped. order.cpp maximizes over last panels with forward occurrence jumps and a reverse direct glyph scan. dag.cpp additionally drops transitions that cannot join a reachable prefix to an attainable suffix, preserving all possible paths when further equalities are imposed. Both passed 160 tiny exhaustive permutation/subsequence checks in both directions and 24 planted full packets. Full fails on E₁ A₀ T₀ T₁ A₁ N₁ even with arbitrary panel order. There are 1,209,256 visited nodes including the root in each direction and 1,209,255 extensions in the transition replay.

### Follow-up 8

With arbitrary order, short passes its first ten groups under the transition method. Adding five more rejects it. The 15-group test uses the first six listed above plus T₀ G₁ T₁ S₁ U₀ S₀ D₁ H₁ K₁, still allowing collisions and arbitrary nulls throughout. Traversing forward took 118,678,452 extensions and traversing backward with the tie order reversed took 110,613,223. Both exhausted. No test of 19 was needed. This is a necessary-condition proof across all panel permutations, with orientation inside each fixed. Reversing both text and data for verification leaves the same mathematical problem.

For fixed order the 3- and 6-group failures are inclusion-minimal. Dropping any one of their groups admits an increasing index set satisfying every remaining constraint in that projection. The IF part also has an inclusion-minimal 17-group failure, down from 23 repeated groups. It retains E₁ A₀ N₁ I₁ O₀ T₀ S₀ D₁ I₀ O₁ U₀ L₀ S₁ T₁ G₁ A₁ H₁. core.json contains all 26 one-group-release index witnesses. Unconstrained positions still occupy a cell. An independent solver that tries extensions of one group at a time exhausted the three reduced failures in 48, 324 and 19,442 branching nodes respectively. Both methods agree with 240 tiny exhaustive checks. Other, smaller failing subsets have not been ruled out.

### Follow-ups 9, 11 and 13

This test reverses the necessary implication. Multiple ranks may represent one letter, but any one rank must denote a consistent letter on retained cells. The 98-letter IF portion must fit entirely inside a single payload under every requested placement. Its left part and the requirement to touch an edge were both dropped. There are 2,073,591,772,759,322,140,564,144,178,046,180 choices of 98 increasing indices over the nine panels in total.

W556 subseq.cpp exhausts eight panels both ways (E1 is too short). E3 alone offers 2,073,591,755,851,277,569,559,790,636,283,500 choices. Both searches there cap at 500 million nodes, for bare letters and again for the tagged variant. All four capped runs stay UNKNOWN. The short 127-letter complete text on E3 fails in 151 forward and 712 reverse calls. W556 bands.cpp also caps on E3 bare letters after 100 million outer calls each way.

The separate two-ended interval search proves failure for E3 with 48,175,565 and 58,471,267 outer nodes at widths 18 and 22. At an edge a bound rank must be skipped on mismatch, and on agreement it can be taken immediately without harming any completion. A rank with no remaining twin also adds no restriction. Otherwise branch on taking or skipping the edge. For a bound within each block, keep all ties to consumed cells and local ties but forget fresh ties to other blocks. Advancing farther cannot hurt under that relaxation since a shorter required suffix can use a subsequence of any longer one. Both orientations exhausted. This excludes the bare-letter embedding and therefore the tagged one, independently of the earlier caps.

The independent source-endpoint bitset method runs all nine. It agrees on the eight other panels and reaches the time limit on E3 after 2,774,269,952 visits in 900.027 seconds. That run remains UNKNOWN. Each of the alias solvers first checked 600 small exhaustive cases and 24 positive / 24 damaged examples.

### Follow-up 17

The independent E3 check finished in 348,203,313 outer states, with 4,088,998,044 local calls to W556’s block routine. It also finds no increasing placement. It branches on which wire position supplies the next text endpoint and tracks positions constrained by earlier choices. The two-ended interval solver instead branches on whether the outer wire cell is consumed. Thus the failure under arbitrary internal skips with disjoint aliases is confirmed for the last outstanding panel.

### Follow-up 10

Every phase schedule failed using only eight repeated groups, verified by the independent extension search. The short pair has four toggle points and the full log eight. Same-phase LANGUAGE failed 8/8 short and 128/128 full. Opposite-phase LANGUAGE failed the other 8/8 and 128/128. Both implementations accepted a supplied legal example for every schedule. Phase variation here permits altered parity at punctuation and omitted ciphertext cells in natural order. It does not simultaneously permute panels.

### Follow-up 12

The budget in order.cpp is per source, group count and direction. The reverse short ten-group call capped at 600.163 seconds and 7,634,944 nodes, hence UNKNOWN in that call. Forward succeeded as did dag.cpp. A direct witness uses E2 E4 W3 W2 W1 E1 E3 E5 W4. All 127 indices in witness.json are strictly increasing in those joined payloads and satisfy the ten selected groups in both traversal directions. It fails the full partition at indices 0 and 7. This illustrates how much freedom those skips leave.

### Follow-up 14

Ordinary word permutations give 197–261 equal-letter-token pairs in short and 336–423 in full. Among 999 permutations the numbers with same parity in either text are LANGUAGE 0, YOU 482, I 487, WAS 482 and THINKING 483. Full IT has 536. The other cases have opposite parity. N1 keeps the original word indices. The extra 999 parity-preserving controls keep the parity multiset of each word and exactly 232/367 equal pairs. YOU can change order but remains opposite. No extra control hit in 24,975 placements. The independent equal-pair-set check reproduced all three ensembles and the actual menu.

### Follow-ups 15–16

The paired noun by itself becomes possible at just three ignored cells per word in both versions under the printed **opposite** parities. Under **equal** parity the thresholds are three for short and twenty for full. Each threshold was checked by a greedy earliest-placement search from pairs of L positions and by enumerating the A,G,A,G position skeletons at the threshold and one below. For fixed anchors and ranks, taking L as late as possible and E as early as possible minimizes word lengths and maximizes room between them. The 120 small checks include positive insertions and broken repeats.

At k ≤ 3 the single-word scan covers 120 relative masks (1, 7, 28, 84 by number of skips). All 30 occurrences reduce to five ways each of selecting eight cells from the following six eleven-cell spans, shown as inclusive body clocks. They all have the same first-position code 0 1 2 3 4 5 3 7 1 5 10, and the two 38–48 windows are identical even before relabelling.

| Span | Overlapping atlas rows |
|---|---|
| E1 38–48 | none |
| E1 66–76 | P01 |
| W1 38–48 | P03, P05 |
| W1 68–78 | P02, P04 |
| E2 43–53 | P02, P03 |
| E2 78–88 | P01, P04, P05 |

After requiring disjoint ranks across words, enough room for the remaining letters and natural order, short admits 144 mask pairs on 7 span pairs, 28 with the same relative mask. Full admits 84 on 4 span pairs, 16 with the same mask. All are intact and outside the opening cut. Neither version has a pair outside all atlas legs, in a single payload, or on adjacent panels with enough room for the corresponding clauses. Atlas validation checked 18 equality signatures on both legs with 363 distinct covered cells. The equal-parity short witness uses the literal 38–48 copy. The equal-parity full example crosses W3→E4 and W4→E5, borrowing shared openings. These post-selected matches explain why a flexible noun search alone could be misleading.

## Limits

This is a conditional test of the cited English text with the specified normalization. The search compared equality relations only. It attempted no key recovery, generated no plaintext and used no recovery gate. All nine panels were already public. The quote is from a character in The Swapper. Its presence in Noita has no independent support here.

Each relaxation has its own scope. The permutation proof keeps forward orientation inside panels, the punctuation test keeps natural order, and the unlimited-alias proof needs the right part in one payload. Combining all these freedoms, letting the meaning of a rank depend on evolving state, or changing the wording or language remains outside the conclusions. A cap applies to that search alone. No cap supplies a rejection. The complete primary menu and controls determine the verdict.

## Next

None proposed for this quotation. The direct test fails before the first noun, both directions of the binding rule have been relaxed separately, and the loose noun examples depend on previously recorded repetitions. Further changes would need independent evidence for different wording or an encoding mechanism.

WORK_SUMMARY id=W569 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
