# W464 — Screen a continuous crib across East 3’s partner change (Codex worker, GPT-6, 2026-12-11 22:16:24–22:39:20 UTC)

## Result

Neither Kalevala edition supplies a continuous crib. None of 1,027,343 starts matched either arm exactly.
East 3 has 37 distinct labels in 46 cells, more than either book’s letter inventory. Only four late positions repeat early labels, so the required six predictions are impossible here.
Even allowing several labels per letter, 349 starts pass the early test and 5,809 pass the late test, with no overlap.
This rules out the specified book passages under local substitution. It leaves the published join and other source or cipher models open.

## Test as fixed before running

Fixed 2026-12-11 22:17:35 UTC. W464 alone. F2288-25 and I2288-6 in notes/gather/GATHER_2288.md supply the already selected join and the reported 109 conflict. Targeted ledger/map checks for the join, coordinates, PG5186 and Kalevala found the idea, containment proposal I2303-4 and prior book/opening work, no identical screen. Adapt W109/prepare.py heading logic for all 50 runos and Unicode letters. This tests a previously unexamined book consequence of published all-message structure. No fresh mural, fitted key, or recovery claim.

Use forward raw zero-based derived messages.json and trigrams.csv. For each of the two checked-in Kalevala texts (English PG5186, Finnish PG7000), take every length-46 start in each numbered verse body (omit titles and separate English epilogue), including line and word interiors. NFC casefold, NFC again, retain alphabetic characters, mark cuts at runs of nonletters and preserve line numbers. Compare the equality partition (both equal and unequal pairs) to E3[63,109), and separately compare [0,28) to E3 and E4/W4/E5 at 63/72/75/73 and [28,46) to E3 and E1/W1/E2 at 91/58/60/70. Count early, late, both, whole, and whole given early (undefined for denominator zero). Count late positions with an earlier equal in the first 28 once each. Direct pair replay for every hit. Check the next registered donor labels against E3[109] separately, never select on it.

Statistic is maximum cross-prediction count among complete hits, zero if none. Compare the pooled two-book menu to 399 independent uniform permutations of right halves against fixed left halves within language and word-cut yes/no at the join (fixed points allowed, equivalent to independently permuting both). Evaluate permutations lazily by drawing without replacement only for qualifying early rows. Inclusive p=(1+#banks tying or beating)/400. Lead requires full hit, at least six predictions and p<=.05. Zero hits closes only this exact local substitution and corpus test. A hit missing the thresholds is inconclusive.

Control seed 464, exchange seed 464399. Plant 12 continuous and 12 split per language, sampled from eligible windows with split tails drawn from other starts in the same stratum. Independently substitute into 83 labels for E3 and each donor. Require planted source acceptance, exact agreement with direct comparisons, and detection of a changed equality in any donor. Check whether split plants also occur continuously by partition. Control errors invalidate conclusions until repaired.

### Follow-up 1 — independent replay and many-to-one decoding

Fixed 2026-12-11 22:19:25 UTC after the empty exact scan. Rebuild E3 and donors from physical rows, recompute pair sets, and independently extract verse via stripped heading blocks and Unicode word runs. Audit all exact starts including arm counts, line and word boundaries, the 109 conflict and the six-prediction feasibility bound. Test the strongest local relaxation retaining unambiguous per-label decoding. Equal labels must imply equal letters, different labels may now carry the same letter. Keep all nine constraints if nine pairs are confirmed. Count first arm, second arm, both and complete. Compare observed total complete starts against 399 matched permutations (seed 464400), and count all possible compatible exchanges exactly by bridge-letter tuple counts. Second null conditions on both internal patterns passing and uniformly permutes their qualifying tails within the same strata (seed 464401, 399 banks). Include ties and the observed bank. If no qualifying starts this null is degenerate. Report survival through each bridge in late-position order and minimum equality violations. Controls use 24 continuous and 24 split homophone plants sampled as before (seed 464402), testing exact acceptance under decoding and rejection of a broken repeated pair. These diagnostics cannot promote a failed primary test.

### Follow-up 2 — how much text must change?

Fixed 2026-12-11 22:21:02 UTC. The older notes/HOMOPHONIC_KALEVALA_SCREEN.md covers full bodies, not this local span or a split at 91. For the six nearest continuous windows by equality violations and every compatible split exchange, independently reconstruct the source offsets and direct pair checks including each donor, and record the 109 extension separately. Count every split solution, also permitting book halves anywhere in the runo without unused flanking context. Retain the same cut class and language. This determines whether the negative depends on the donor change or single-letter framing.

Over all continuous windows find the minimum number of free character replacements needed to attain the exact partition (new letters allowed). Use maximum weight matching of glyph classes to source letters and cross-check best cases by an independent assignment algorithm. This is a lower bound for alphabet-restricted editing. For the weaker equality-only model, exhaust unit Levenshtein edits through cost two over within-runo lengths 44–48 (edits permitted anywhere). Any inserted target position can take its mate's letter. Remaining mismatched edges each cost one replacement since the nine edges are disjoint. Compute by bitsets, replay every winning alignment explicitly, verify on exhaustively enumerated small strings with an independent edit-distance oracle. The observed three-replacement witnesses already bound the optimum above. Report minimum and multiplicities, no significance test or new selection for the primary.

### Follow-up 3 — would two edits work with arbitrary bridges?

Fixed 2026-12-11 22:23:13 UTC. The exchange null has no leverage over near hits. Use a separate conditional reference set fixing all five within-arm edges and both endpoint sets of the four bridges. Enumerate the 24 permutations of their pairing, dropping any that force an adjacent repeat, and including the original. Rank pooled minimum edit distance then number of distinct source intervals attaining it (smaller cost then more intervals), with ties inclusive. Also tabulate split-pair counts as descriptive checks only. Hold book menu, boundaries and cost cap two fixed. Independently enumerate gap scripts as paths, compress by surviving equality coordinates and verify that the observed optimum intervals agree with Follow-up 2. Compare split totals by direct arm combinations. This is a sensitivity diagnostic under exchangeable bridge assignments, not evidence that the actual cipher draws them uniformly.

### Follow-up 4 — change the unit without fitting a key

Fixed 2026-12-11 22:24:39 UTC. Thirty-seven distinct classes cannot be literal letters here. Test the same registered passage as 46 successive fixed-size groups of letters, words or verse lines. Use each retained letter, each maximal letter run or each nonempty normalized line as an atom. A word or line atom is its complete letters. Preserve boundaries between atoms within groups. For each runo of N atoms, every d=1…floor(N/46), every start with 46d atoms remaining, compare nonoverlapping blocks of d consecutive atoms, no gaps. Test equality-only first and exact partition second. If even the first atoms of corresponding groups disagree, any greater width at the same stride also fails, including overlapping groups. Verify the projection and all full survivors directly. Separately enumerate the middle ground of all fixed pairs of possibly different widths (one per arm, consecutive groups, lengths 28d and 18e) if feasible, comparing literal tuples across the join. A cross equality forces widths equal, so unequal widths are analytically impossible. No new statistical lead rule. This is a finite necessary-condition extension. Verify both positive and negative cases against direct enumeration on tiny synthetic sequences and implant full-size exact target signatures at nonzero offsets in each atom type.

### Extraction correction

2026-12-11 22:27:26 UTC. A separate uppercase and numeral audit found an English non-verse division title BOOK II at file line 14063. Both initial parsers included it at the very end of XXIV. This added six out-of-scope English starts (initial total 578,852, zero matches) and one line. Exclude the title in both routes as required by the original verse-body rule and rerun all affected work, same seeds. An earlier Python 3.9 random.sample incompatibility with array inputs was fixed with lists before any scan completed.

### Follow-up 5 — how informative are four predictions in the relaxed model?

Fixed 2026-12-11 22:27:49 UTC. To distinguish a powerless exchange from lack of a continuous source, test actual book passages with synthetic sparse equality patterns. Independently of the Eye labels, use 100 continuous and 100 split plants per language (50 per word-cut stratum and source type), seed 464405. Draw starts uniformly within stratum, use different runos for split halves. Random greedy disjoint equal-letter pairs without adjacent endpoints within a pair, in order three early, two late, then four cross. Retry source draws if necessary. Assign remaining positions distinct singleton labels, use independent label permutations on each mural. Require the exact 3/2/4 topology and replay the planted text against all seven. This matches the class counts, not the actual lags. Evaluate nested 0 through 4 bridges to quantify their contribution. For each plant, pool both books in the full continuous scan and 399 matched exchanges (seed 464406), using the count of compatible continuous positions and inclusive upper tail at .05 for the four-bridge diagnostic. Report the other depths descriptively, fraction with at least one match, and actual origin recovery/ambiguity. Check independent direct counts on a subset and the real pattern. These conditional simulations neither retrofit the six-prediction rule nor validate a fitted solver. Report any sampling or control failure.

### Follow-up 6 — could one omitted passage account for the failure?

Fixed 2026-12-11 22:30:22 UTC. The 13 split solutions were all between runos. Test a single deleted stretch under equality-only decoding, forward and within one runo. Remove any positive number of normalized letters between output positions h-1 and h, first h=28 (the published join), then the whole menu h=1…45. Permit differing cut classes too. Report every satisfying (runo, start, h, gap length), minimum deletion, and which delete an integral number of words or lines (both ends at cuts). Index by internal equality edges and match on all remaining crossing endpoints. Replay every original hit against physical labels. Check all gaps on short sequences by brute force and plant one true deletion for every h. Compare the minimum pooled deletion length with the same 18 legal bridge assignments as Follow-up 3, scanning the same h menu for each. Compare by inclusive rank only, ties including no solution. No evidence of actual omission follows from a deletion witness. This tests contiguous omissions, not arbitrary textual alterations.

### Follow-up 7 — source conventions and independent omission replay

Fixed 2026-12-11 22:32:33 UTC. Reuse only the pure normalization function of scripts/homophonic_source_screen.py on each numbered verse body (including original punctuation for whitespace decisions). Four prior policies, NFC or NFKD accent removal, letters alone or including collapsed whitespace. Add separate single markers for every nonletter run, line breaks alone, or word and line cuts distinguished, each under both accent treatments. For each of these ten policies keep runs intact, collapse identical consecutive characters, or insert a distinct filler between identical consecutive characters (30 settings per language, including baseline). Scan every 46-cell window for the complete nine equalities and exact matches. Recheck by independent direct iteration and report all hits as diagnostics only. Recompute the no-deletion and one arbitrary deletion counts for the original normalized text by a separate prefix/suffix join using the first and last conflicting endpoints, checking against brute force on random small inputs.

### Follow-up 8 — bounded text preparation for doubles

Fixed 2026-12-11 22:34:45 UTC. The corpus has adjacent identical letters and the Eyes have no adjacent equal glyphs. Constant keep/collapse/filler conventions failed. Test the envelope of optional contraction for each repeated-letter run in the letters-only books. Keep at least one of each run, up to its full multiplicity, at every occurrence independently. Count minimal source spans by starting letter and final consumed letter with 46 retained positions. Start at any raw normalized letter and never skip a different letter. Check all five within-arm edges first and then all 18 endpoint permutations, comparing counts of distinct starting positions inclusive. Disclose all original hits and check whether any can also arise by consistently keeping or fully collapsing each letter's doubles across the span. This is a feasibility bound, no inference of a cipher key or discretionary edits credited as a solution. Validate by exhaustive subsequences on small strings and a second run-length implementation on the full books.

### Follow-up 9 — exercise the complete decision rule on the original controls

Fixed 2026-12-11 22:35:42 UTC. The real exchange test reduces to an empty early set. Check the nonempty path on all 48 exact plants, using the original selected starts and seed 464410 for 399 whole-menu exchanges. Independently index both arms by previous-occurrence distances. Verify through pair comparisons, count compatible split pairs and continuous starts, replay each survivor, apply the original threshold and report conditional sensitivity and false calls. Independently check the sampling against the exact combinatorial event of at least one match where possible. No changes to the real rule.

## What was run

From the repository root with system Python 3.9.6, standard library only. Each script writes its namesake JSON in `results/work/W464/`. Input SHA-256 values, raw slices and plant cut locations are in `screen.json`. All times below are measured seconds for the final successful runs. Two jobs at most ran concurrently.

```sh
for name in screen replay distance bridges units power omission conventions doubles decision
do
    python3 -B "scripts/work/W464/$name.py" || exit 1
done
```

| Script | Seconds | Check |
|---|---:|---|
| screen | 38.13 | First-occurrence codes, full book scan, controls and 399 exchanges |
| replay | 15.71 | Physical triangles, separate text extraction, class counts and relaxed tests |
| distance | 31.00 | Assignment bound, split witnesses and minimum edits |
| bridges | 67.81 | Independent edit paths and 18 bridge pairings |
| units | 16.52 + 42.44 | Fixed-width units and independent replay |
| power | 194.64 | 400 sparse plants, each with 399 exchanges |
| omission | 7.02 | Exhaustive one-gap census |
| conventions | 57.38 | Source variants and independent gap index |
| doubles | 27.72 | Optional contraction by two methods |
| decision | 25.21 | Full rule on 48 original plants |

## Results

### Registration and primary screen

The CSV and JSON agree. Rebuilding the values from the physical rows gives the same slices. The first 28 cells have repeated pairs (1,5), (18,22), (12,25) in local zero-based coordinates, the last 18 have (12,15), (10,17). Each donor triple exactly reproduces its own arm. The donors supply no further pair constraints within each arm.

| E3 early raw | E3 late raw | Common label |
|---:|---:|---:|
| 70 | 91 | 63 |
| 77 | 94 | 64 |
| 90 | 99 | 22 |
| 63 | 105 | 6 |

These four bridges and five internal repeats have disjoint endpoints. Thus the early, late and whole requirements are 25, 16 and 37 distinct letters. Counting the two repeats internal to the second arm toward six would use information unavailable at the end of the first arm. I kept the original threshold. At raw 109 the E1/W1/E2 next labels 4/13/23 each repeat their local position 14, implying E3[105] = 6. E3 prints 79, repeating E3[73]. This discrepancy played no role in selection.

| Book | Letters | Inside word at join | At word cut | All starts | Max distinct early / late / whole |
|---|---:|---:|---:|---:|---:|
| PG5186 | 581,096 | 450,027 | 128,819 | 578,846 | 21 / 17 / 23 |
| PG7000 | 450,747 | 380,652 | 67,845 | 448,497 | 19 / 16 / 20 |

The full inventory sizes are 28 and 20 respectively. Both parsers now agree on all letters, word cuts and source line offsets across 100 runos. Every exact count (early, late, both, whole, complete) is zero in all four strata. Continuation given an exact early match is **undefined (0/0)**. An exchange cannot create an early match. All 399 bank maxima are zero, as is the observed maximum, giving inclusive p = 1. This is a deterministic tie. No decryption or candidate plaintext was selected.

### Follow-ups 1–3

- **Unambiguous but many-to-one decoding.** English gives 194 early and 2,476 late hits, Finnish 155 and 3,333. No early hit predicts even the two internal late equalities together (0/349). Thus the failure precedes testing the bridges. Both sets of 399 banks give p = 1. The conditional bank has no eligible rows. Exactly 13 of 368,617,524,619 same-stratum ordered pairs satisfy all nine equalities. A random permutation has expected count 6/450027 + 7/380652 ≈ 0.00003172. A zero is unsurprising.
- **Split replay.** Six English and seven Finnish placements give 12 distinct strings. All join inside words, all cross runos, and extending the search to halves lacking unused context adds none. Direct pair checks for all seven murals agree. One right continuation agrees with the printed repeat and another with the donors, none with both. I inspected the split strings and edited witnesses recorded in `distance.json`. They are excerpts chosen from books, not decoded text.
- **Exact substitution distance.** Even allowing fresh letters, the minimum replacements are 21 English (three starts) and 23 Finnish (one). Match source letters to distinct classes, with the number of preserved positions as edge weight. A letter on a monochromatic pair can always be assigned there without loss. Reserve those bonuses and singleton letters, then maximize the rest by augmenting paths. The Hungarian algorithm confirms the optima and 200 random windows (seed 464403).
- **Relaxed distance.** With replacements only, at least three disjoint equalities fail, attained at three starts per language. With gaps, 4,373 alignment profiles before compression give no cost-zero or cost-one source. Cost two suffices in seven alignments over six intervals. In (runo, normalized start, length) form these are EN (10,13211,44), (49,4614,44) and FI (7,4700,46), (30,5540,45), (39,3445,45), (39,3446,44). A separate path generator reproduced the intervals. The small binary edit oracle passed 620 comparisons.
- **Alternative pairings.** Six of 24 permutations force a double at raw 90/91. Among the 18 others, 15 allow two edits and two including the published pairing give at least six intervals. Inclusive rank 2/18. The other three have distance above two. Split counts range from 10 to 43. The reference set is small and conditional.

### Follow-ups 4–8

- **Units.** All 135,724,117 (runo, unit, stride, start) trials fail even the first atom of at least one pair. English letters/words/lines contribute 81,712,493 / 3,999,342 / 109,668 trials, Finnish 48,702,773 / 1,085,523 / 114,318. Maximum strides are 483/110/18 and 361/54/18. Bitset and direct scans agree. Any larger overlapping tuple at that stride includes the failing first atom. Unequal widths on the two arms cannot produce equal literal tuples across a bridge. All 350 small cases and 12 positive plants passed.
- **Sparse controls.** All 200 continuous sources remain present with four bridges, 196 uniquely by start. All 200 have inclusive p ≤ .05 (numerators 1–3 of 400). Of 200 split plants, 180 have a continuous alternative before checking bridges, then 35, 4, 0, 0 after one through four. No split plant passed the four-bridge diagnostic. There were 406 source draws for 400 plants. Direct iteration checked one per stratum and source type plus the Eye pattern. This conditional test builds equalities from real passages and cannot estimate power for arbitrary ciphers.
- **One omission.** Zero hits across 5,974,942,945 possible forward omissions at 91, or 268,872,432,525 placements across all 45 breaks, with no word-cut restriction. Both inclusive ranks are 18/18. An independent prefix/suffix index agrees. The two implementations passed 300 and 250 tiny cases, plus planted gaps at all 45 breaks for the first.
- **Conventions.** English 19,796,298 and Finnish 14,812,476 comparisons across 30 settings each, including repeats of the baseline. Regex backreferences and direct iteration both give zero. Even occurrence-specific optional contraction gives just six English and ten Finnish distinct (start, end, text) triples satisfying both internal arm tests. None passes all bridges under any of the 18 pairings (rank 18/18). Two enumerators agree across both books and 350 tiny cases.

### Follow-up 9 and controls

All 24 exact continuous plants pass the complete rule, each at one original start with p = 1/400. All 24 split sources pass at their actual pairing and none occurs continuously. Each target has 1–32 compatible ordered pairs. No sampled bank hits. Inclusion-exclusion over disjoint compatible rectangles gives exact single-bank hit probabilities from 0.00000222 to 0.00047167 (also checked against an exhaustive five-row example). The exact plants have 12–18 predictions, much denser than E3.

The first independent control replay counted only immediate previous occurrences crossing the join. Its assertion caught an undercount for classes recurring several times late. Tracing back to the earliest position fixed it without changing the primary code or rule. All 288 one-donor mutations fail as intended. Separate relaxed controls passed 24 continuous and 24 split witnesses and detected 336 mutations. These are pattern checks with supplied sources. No fitted key, gate or plaintext recovery was attempted.

## Limits

The original criterion is unattainable on this registration even for a larger alphabet. The negative rests on exhaustive incompatibility, not a significance claim. Overlapping windows, duplicate verse and post hoc extensions do not supply independent evidence. The checks cannot rule out continuous text under a changing cipher, another source, variable-length encoding or more extensive editing. The scope was exhausted before the hour. Every start, permitted half exchange, fixed grouping and single omission has a count or a necessary-condition proof. Further choices of cipher, books or coordinates would change the question.

## Next

No further run recommended under the fixed premise. A future test would need independent evidence for a different source unit or decoding rule.

WORK_SUMMARY id=W464 verdict=NOTHING readable=no gate=none eye_data=yes minutes=23
