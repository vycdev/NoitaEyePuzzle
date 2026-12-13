# W626 — Decide whether words fold inward around a central sign (Codex worker, GPT-6, 2026-12-13T10:39:51Z–2026-12-13T11:23:46Z UTC)

## Result

Neither Kalevala edition matches any of the nine payloads under the proposed fold. All 19,897,664 full-length placements fail, with no prefix longer than 24 signs.
Even if each word can reorder its folded tokens, omit its center and add a separator, every panel fails.
E3 alone rules out any within-word pairing under a fixed sign-to-pair meaning with those optional emissions.
If all positions can move, sorted Finnish pairs can reproduce each panel’s inventory separately, but no two panels can share a chart.
These are exclusions of specified readings of these two books. They do not identify the source or cipher.

## Test as fixed before running

Fixed 2026-12-13T10:40:50Z before loading E or folding K.
Batch 30 E/K/C. Reuse W117 read_eyes via W602 common, checking physical triangles against CSV, raw zero discarded, body 66 retained as head outside payload, ascending chart. Compare each payload in natural panel order against all windows of its length (one sign per token) within one runo of K. Use W602 verse (W372 boundaries, EN pg5186 and FI pg7000, NFC uppercase alphabetic runs). Targeted IDEAS and research-map searches for I2228-2, word folding, outer letters and outside-in pairs found pattern dictionaries but no identical test. Unlike W602 word bags, folding changes the number of units and enforces token identity across words.

For each word pair first with last, second with penultimate and so forth, tagging a leftover letter separately. Keep left then right or sort each pair. Emit outside first or reverse the token order within each word. After concatenation flag copies 2,4,… within each consecutive run of identical tokens, including across word boundaries. Reset only at the runo. Divide starts into whole (both boundaries) and clipped (at least one broken boundary), also report their union. Eight edition × representation streams, 16 disjoint search arms, nine panels per arm. Require equal tokens iff equal ranks throughout a placement. Permit independent unnamed bijections. Index by previous distance truncated at window start, verify with literal removal and an independent equality check. Report longest prefixes and first witnesses, ties by runo then token start. Check all nonempty ternary words through length seven, run joins, 24 legal planted placements covering endpoints and interiors and 24 forced contradictions. Use Python Random with big-endian SHA256(W626|arm|replicate), zero based.

A missing panel per common arm rules out the corresponding full reading, including under pooled boundaries if the union fails. A hit is compatibility only. For nonempty arms compare total hits with 999 N and 999 consistent distinct-word internal letter shuffles refolded per edition, larger inclusive plus-one upper tail, Holm .05 over 16 including p=1 for zero hits by definition. Require full coverage and adjusted excess for attention. Failed validation or incomplete cells stay UNCLEAR. No fitted key, recovery or readability claim.

### Follow-up 1 — How far can either implication stretch?

Fixed 2026-12-13T10:42:48Z before running the relaxation.
Allow both arbitrary trims of each payload and any contiguous folded K substring (no word endpoint restriction). Exhaust every diagonal in both wire directions. Separately require token equality implies sign equality (aliases allowed), sign equality implies token equality (homophones allowed), or both. Preserve run flags. Find the longest simultaneous interval and count all complete payload hits for each choice. Validate by direct function-table reconstruction on witnesses and an independent search for any interval one longer, plus tiny exhaustive comparisons. A miss at full length even in one direction excludes that relaxation. Short extrema are deterministic bounds only, with no significance claim or revision to the primary test.

### Follow-up 2 — Any disjoint pairing within each word

Fixed 2026-12-13T10:44:23Z before testing arbitrary pairings.
Drop the outside-in order, even the choice of pairs. For each occurrence of each word permit any pairing, any position for the one leftover in an odd word and any order of emission, clipped ends and either wire direction. A fixed sign must still designate the same unordered pair with multiplicity or the same singleton letter, ignoring flags. Distinct signs can be homophones. For every start of a payload-length window, charge a lower bound on sign exceptions. For each sign independently, keep the largest subset of its occurrences whose aligned source words contain a common pair, or all have odd length and share one letter. Charge the rest. Ignore competition for letters, even within a sign. Positive minima suffice for impossibility. Cross-check all minima by independent intersection or subset logic, include small exhaustive and legal planted cases, save coordinates. No statistical claim.

### Follow-up 3 — Can the same letter be spent twice?

Fixed 2026-12-13T10:47:27Z after seeing some Finnish zero bounds and before capacity checks.
For every zero in Follow-up 2, test each word for competition between positions. For a sign intersect the sets of possible unordered pairs and odd singletons from its aligned words. In each word allocate disjoint letters to the constrained positions from those sets, using at most one singleton. Ignore global agreement between allocations for the same sign. Unconstrained positions can take leftover letters. Cross-check failed words with an independent allocation test, verify source starts against the previous histograms, test legal plants. A single impossible word per placement suffices. Any survivor is only a local pass. No naming of a key.

### Follow-up 4 — Propagate support between words

Fixed 2026-12-13T10:49:00Z before propagating the single surviving window.
For each sign in the local survivor remove a candidate type if requiring it at each of its occurrences in a word prevents a local packing there. Iterate to an empty domain or fixed point. Use a second physical-letter-mask replay and verify a surviving plant. If empty, minimize the supporting set of words by single-word omission to an irreducible contradiction, releasing constraints outside the set. If undecided, report only local consistency. This is a necessary-condition filter. No search for a key or readable output.

### Follow-up 5 — Variable centers and order

Fixed 2026-12-13T10:49:59Z before variable-length search.
E3 already blocks both books with arbitrary pairing at fixed lengths. Keep its full 135-sign payload as the required panel, both directions, unordered outside-in pairs with a tagged actual singleton. Now allow every individual word occurrence independently to reverse emission order and to suppress or emit its odd center, even one-letter words. Permit arbitrary homophones and ignore flags entirely, requiring only equal sign ⇒ same underlying token. Search a necessary slice E3[2:61) first, chosen for early repeats on inspection. Allow any clips on source and wire. If needed extend to the full panel, recording inconclusive cases if no contradiction. Exhaust all source start positions within runos. Replay by independent traversal, tiny brute languages including empty emissions, and mixed-order plants. Zero slice hits excludes the full nine-panel form. No probability test.

### Follow-up 6 — Optional word signs

Fixed 2026-12-13T10:50:47Z before enabling separator transitions.
Add an optional delimiter after each nonfinal word independently to Follow-up 5. All delimiter signs designate a dedicated separator type. Empty one-letter emissions may still have a delimiter. Use identical E3 slice and checks. Rebuild both languages as token graphs for independent replay. Test positive detection under random emissions and exhaustive short path controls. The relevant decision is absence of any full path, even if an internal slice survives.

### Follow-up 7 — Any order of folded tokens

Fixed 2026-12-13T10:51:57Z before allowing arbitrary order with varying lengths.
Retain E3[2:135), both directions and both books, allowing each word to emit its unordered outer pairs and optional odd center in any order whatsoever, plus an optional dedicated separator at each join. Ignore flags and allow homophones. Enumerate the lengths and endpoints. For each sign require a common token among its aligned words, with at least the multiplicity needed within each word. Initially ignore competition between signs. If inconclusive, enforce local matching of slots. Validate by tiny direct enumeration of layouts, planted random permutations and a second calculation for decisive absences. A miss already on the suffix rules out the full form.

### Follow-up 8 — Combine arbitrary pairing with optional centers

Fixed 2026-12-13T10:54:12Z before combining the relaxations.
For E3 now permit any pairing within each occurrence of each word, any order, optional emission of any leftover in an odd word, no separators. As before a sign denotes a fixed unordered pair or singleton and distinct signs can coincide. Search either direction, arbitrary clips, in both editions. Reject a layout if the common letter multiset of any sign across words (floor divide counts by repetitions of this sign inside each word) cannot supply a pair or legal singleton. Count layouts accepted by this relaxation. If any survive, test local disjoint allocation and propagate support as in Follow-ups 3–4. Validate against tiny literal enumeration, planted layouts and a separate search. Limit 500 million partial layouts per runo per direction and one million total surviving layouts for refinement. A surviving filter is inconclusive, a cap is UNKNOWN. A missing E3 rules out full coverage.

### Follow-up 9 — Combined model with separators

Fixed 2026-12-13T10:56:48Z before enabling both arbitrary pairs and separators.
Allow an optional dedicated separator at every join in Follow-up 8. Repeated signs aligned to a separator anywhere can only be separators, including in the homophonic relaxation with many separator signs. Search full E3. Screen first by the same multiplicity-aware common domains, then by disjoint allocations as needed. Count partial layouts and record every cap. A first pass may stop at 100 million partial layouts or 100,000 filter survivors per runo per direction. Allow earlier capacity pruning and recheck with a second implementation for decisive results. Cap the refined search at 1 billion partial layouts per runo per direction or 1,800 seconds per process, whichever comes first. Validate on mixed-order and separator plants and exhaustive short cases. Only an exhausted negative relaxation excludes the full form.

### Follow-up 10 — How many changes of sign meanings?

Fixed 2026-12-13T11:01:53Z before scoring changes.
Return to all fixed folded K streams with run flags carried unchanged, exact lengths, all endpoints and both directions. Keep a single contiguous placement and allow independent anonymous equality patterns on consecutive segments. Minimize the number of segments when (a) cuts are arbitrary or (b) only at source word boundaries. Greedily take the longest feasible segment. A violation interval must contain a cut, so taking the last legal cut before the violating position is optimal. A violation within one word can make (b) impossible. Report per-panel minima, witnesses and histogram. Validate by dynamic programming on tiny exhaustive layouts and by independent checks on full-size placements. As a second, source-independent-of-placement bound within K, allow each segment to take its own source passage, edition, arm and direction. Find the minimum number of segments and of single-position edits needed to avoid disjoint forbidden stretches under that relaxation. Use only deterministic incompatibility, no sustained-text or significance claim.

### Follow-up 11 — Does the flexible fold depend on one panel?

Fixed 2026-12-13T11:04:14Z before testing other panels with arbitrary folded-token order.
E3 suffices for nine-panel exclusion even with arbitrary pairing. Test whether any single panel can stand alone under the actual outside-in pairs with arbitrary order, optional singleton, optional delimiter and homophones (Follow-up 7). For each remaining panel use an internal anchor chosen for early repeats, scoring each orientation and offset leaving at least 69 signs by sum over k=1..10 of repeat-copy count in the first 5k signs divided by k^1.5. Best (direction, offset in that direction) in panel order excluding E3 is (−,22), (−,24), (+,44), (−,24), (−,27), (+,33), (+,34), (+,4). Require compatibility from this offset through the oriented end in both source directions, including runo-internal clips. If it passes, test full length in the same runo. Check independently, use tiny mixed-language controls. Allow 1 billion branches per runo per direction and 1,200 seconds per implementation. Report any cap as UNKNOWN. These are deterministic necessary conditions with no null inference.

### Follow-up 12 — Hard boundary controls

Fixed 2026-12-13T11:05:42Z before running additional scanner checks.
For every payload length × four representations × two editions plant one start at an even flagged token whose predecessor is clipped, and one whole placement, using any K window with at most 83 distinct flagged tokens. Relabel injectively, require a legal head and no doubles, then exchange two unequal signs, preserving all frequencies, legality and at least the first half unchanged while breaking the equality pattern. Verify both previous-distance and explicit-pair scans at the planted location and compare full prefix histograms on a surrounding short source interval. If a length lacks an eligible placement report that limitation. Independently reconstruct the physical E rows and verify the first conflicts at the reported maxima. No inferential claim.

### Follow-up 13 — Could different pairs collapse to the same sign?

Fixed 2026-12-13T11:07:23Z before testing arbitrary order under the converse implication.
The flexible tests used sign ⇒ underlying token, which can fail if a large pair inventory is compressed to 83 signs. Reverse the implication on E3. Keep actual outside-in pairs (ordered or sorted) with an optional tagged odd center and any permutation of these tokens in each word. Allow many-to-one deterministic sign assignment after the ordinary run flags. Both wire directions, arbitrary clips, no required separators. Also permit one optional dedicated separator at each join. Require that occurrences forced to be unflagged have a common sign among their aligned word slices. In a fully observed word any token appearing twice or more must have an unflagged copy. A token appearing once must be unflagged if the last nonempty emission could not have contained it. Ignore clipped endpoint words when necessary. Use mandatory unflagged witnesses alone for rejection, then tighten only if needed. Enumerate lengths, no sign assignment search. Test literal plants with aliasing, repeated runs, clips and tiny words. Replay decisive results independently. If resource-limited at 200 million nodes per runo per direction and form or 1,200 seconds per implementation, label only exhausted scopes. Inconclusive relaxations stay open.

## What was run

All code is in `scripts/work/W626/`, compact JSON in `results/work/W626/`. From the root, run these in order with the installed Python 3.9.6 and Apple command-line tools. No third-party package is needed. The build puts disposable libraries in `generated/work_W626/`. The only bulk data file there is `layouts.txt`, generated by combine.py and verified by combinecheck.py and refine.py. Its byte count and SHA-256 are in combine.json. Generated binaries and bulk layouts are disposable and removed after checking because this working tree does not ignore them. Input pins are in primary.json. verify.py independently checks the W372 headings and 129,261 English and 68,189 Finnish words, then cross-checks the receipts and sizes. All checks passed on 26 receipts totaling 245,025 bytes.

```sh
D=scripts/work/W626
sh "$D/build.sh" trim pair variable graph flex flexcheck combine combinecheck join strong mask reset all allcheck alias aliascheck inventory joint
for x in fold replay trim pair capacity support variable; do python3 -B "$D/$x.py" || exit 1; done
python3 -B "$D/variable.py" --sep
for x in graph flex flexcheck combine combinecheck refine join joincheck strong mask reset all allcheck hard alias aliascheck inventory joint verify; do python3 -B "$D/$x.py" || exit 1; done
```

Elapsed seconds per successful pass are in the receipts, with at most two single-thread jobs overlapping. Primary 97.53, replay 14.81, trim 172.09, pair 133.66, capacity 24.80, support 2.70, variable 4.28 and 13.07, graph 27.20, flex 10.34, flexcheck 12.52, combine 6.58, combinecheck 8.53, refine 161.10, join 102.41, joincheck 210.69, strong 4.55, mask 28.79, all 109.08, allcheck 136.25, hard 7.09. An early replay finished before its reference existed and was rerun. A module collision with W602 was fixed before the pair scan. The first reset run agreed forward/backward but a final consistency check caught a bookkeeping error in the edit bound. The recurrence had allowed free restarts. It now charges the intervening position, with a full rerun under the same test.

## Results

### Every primary arm misses

The 1,027 body signs include nine heads. Payload lengths are 97, 101, 116, 100, 135, 122, 117, 118, 112. Each English stream contains 323,177 tokens and each Finnish stream 240,747. Each of four forms contributes 458,113 whole and 2,400,030 clipped placements in English, 170,139 whole and 1,946,134 clipped in Finnish. Across the 16 arms and nine panels this is **2,513,008 whole and 17,384,656 clipped**, all rejected. No arm triggers N or consistent-word shuffles. Both upper tails are one for every arm under C, including after Holm. There was no selected plaintext to read.

First bit means sorted pairs, second means center first. Columns below list longest consistent prefixes in natural panel order. All coordinates in receipts are zero-based except runo numbers (1–50). A primary witness is [length, runo, token start]. The runo starts at token zero after the heading. In hard.json, failures are [clipped, panel index, runo, token start, earlier position, first failure, same token]. For example, FI-00 on E4, runo 9 start 5,344, requires positions 0 and 24 to agree and they do not. FI-10 on W4, runo 29 start 2,727, fails at 7 and 24. These are first witnesses for the two 24-sign maxima.

| Form | Flagged tokens | Whole | Clipped |
|---|---:|---|---|
| EN-00 | 350 | 19 20 19 21 14 21 18 19 18 | 20 20 20 21 14 20 23 19 21 |
| EN-01 | 494 | 20 19 20 22 14 18 23 19 18 | 20 20 20 22 14 22 23 19 21 |
| EN-10 | 1,296 | 19 20 19 21 14 21 18 19 18 | 20 20 20 21 14 20 23 19 21 |
| EN-11 | 1,422 | 20 19 20 22 14 22 23 19 18 | 20 20 20 22 14 22 23 19 21 |
| FI-00 | 1,176 | 19 19 19 21 14 18 17 19 17 | 20 20 20 22 15 22 24 19 21 |
| FI-01 | 1,112 | 20 19 20 21 14 18 17 17 17 | 20 20 20 22 15 21 23 19 21 |
| FI-10 | 2,761 | 19 19 19 21 15 22 17 19 17 | 20 20 20 22 15 22 21 24 21 |
| FI-11 | 2,727 | 20 19 20 21 14 18 17 17 17 | 20 20 20 22 14 21 23 19 21 |

Zero denotes no previous occurrence in the window. At offset j any distance greater than j becomes zero. Matching these codes is equivalent to matching all pairs by induction on j. The second scan instead removed all starts violating any earlier pair with j using bitsets. It agreed on every prefix histogram and earliest maximum. Direct removal of outer letters agreed throughout K and on 3,279 ternary words × four forms plus join tests. All 24 first, last and interior plants and their final-position contradictions passed. Follow-up 12 added 144/144 accepted placements and 144/144 rejected legal exchanges. Half the plants start on a flag with its predecessor omitted, including 36 inside a word. Independent row consumption reconstructed every payload.

### Follow-up 1 — Trims and changes of direction

With any contiguous K and wire intervals, maxima across forms, editions and directions were as follows. None reaches even the shortest full payload. Consecutive copies of a symbol with unequal partners force a suffix to start after the earlier copy. The independent pass tested fresh intervals one longer than each maximum and skipped only starts containing a witnessed conflict. All 7,776 tiny decisions passed. trim.json indexes form, reversal, panel, implication, then [length, runo, source offset, offset in oriented payload, full hits].

| Required | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Same token ⇒ same sign | 68 | 70 | 70 | 67 | 68 | 70 | 68 | 68 | 68 |
| Same sign ⇒ same token | 36 | 31 | 37 | 32 | 40 | 38 | 37 | 37 | 36 |
| Both | 29 | 30 | 35 | 29 | 35 | 35 | 33 | 31 | 34 |

### Follow-ups 2–4 — Even the letters paired can vary

At fixed token counts there are 9,948,832 placements across both directions and books. The per-sign lower bounds below ignore competing demands on letters. Two implementations agreed by enumerating compatible subsets of copies and by counting candidate types. All 21,952 tiny checks and 24 plants passed.

| Book, wire | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN forward | 4 | 6 | 9 | 3 | 14 | 10 | 10 | 6 | 7 |
| EN reversed | 5 | 4 | 8 | 4 | 15 | 9 | 10 | 6 | 7 |
| FI forward | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| FI reversed | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 |

All 111 forward and 80 reverse zeroes were Finnish. Bitsets reproduced those starts. Of 191, **190 fail within a word**. A check by letter counts and another by disjoint physical slots agreed on the contradictions, with 78,050 tiny comparisons and 24 plants. The last placement is reversed W2, runo 50 start 1,128. Support removal yields this three-word proof, giving positions in the original forward payload.

* Word 337 RINNOILTANSA has ranks 34, 54, 49, 12, 21, 12 at positions 24 down through 19. All six must be pairs.
* Rank 34 also occurs in HELMASILLE (word 331, position 52). Ranks 54 and 49 also occur in HUULILLENSA (word 340, positions 3 and 1). None of these three ranks can carry R, O or T.
* R, O and T each occur just once in word 337, so rank 12, used twice there, cannot carry any of them either. That leaves rank 21 to carry three letters. A pair cannot do it.

The propagation replay agreed and accepted the folded plant at that location. Thus all nine panels fail individually even under arbitrary disjoint pairing at the specified counts.

### Follow-ups 5–9 and 11 — Word lengths can vary too

With outside-in or center-first chosen per word and optional odd centers, the longest surviving prefix from E3 offset 2 is 24 without and 33 with optional separators. The word search and independent token graph agreed across all 400 book, direction, runo and separator cases, with 8,192 exhaustive short tests and 24 plants per separator setting. With arbitrary order of the folded tokens, the same offset survives at most 38 signs. The longest surviving prefixes of the necessary oriented slices for E1 through E5 in panel order are **54, 47, 56, 56, 38, 51, 58, 49, 59**, versus required lengths 75, 77, 72, 76, 133, 95, 84, 84, 108. No suffix passed. Across the other eight panels the two searches visited 1,353,754,718 partial layouts and 2,806,148,262 independent branch checks. They agreed runo by runo. Each implementation also passed 11,907 tiny layouts and 24 plants. This test already permits arbitrary splitting of one token among many signs.

With **any disjoint pairing and optional leftovers** on all 135 E3 signs, the first filter traversed 34,160,826 partial layouts. Only Finnish runo 48 survived, with 10,721 forward and 6,382 reversed layouts. Independent enumeration by explicit pair sets reproduced every layout and longest prefix. All 17,103 failed local disjoint allocation, with 5,422 distinct packing checks replayed by physical masks. There were 5,488 tiny layout comparisons and 24 plants per traversal, plus 24 packing plants.

Adding optional separators, the first pass made 2,868,387,750 partial visits. It completed 197/200 cells with zero survivors. The other three reached the preliminary limit at 100,000 layouts in each direction of FI 48 and 100,000,001 partial visits in reversed FI 50. For all completed cells a second traversal made 4,618,028,232 branch checks and agreed on every maximum. For the other three, start over and require disjoint allocations already at intermediate boundaries. Rejection is permanent because later words can only remove possibilities. Letter-count recursion every 32 signs and physical-mask recursion every 40 signs both checked the end too. The first exhausted 7,092,264, 6,574,076 and 5,286,966 partial visits, the second 14,954,004, 12,306,645 and 16,220,300 branches. **Zero survivors, no unresolved cells.** Each pass had 3,969 tiny checks and 24 plants. A separator is represented here by a fresh one-letter word with optional emission. This preserves its dedicated type, including across empty emissions.

### Follow-up 10 — Localizing changes

The forward and backward traversals agreed on both counts for all 39,795,328 placements including reversals. There were 32,768 tiny dynamic-program checks. The corrected pass took 271.97 s. A segment is one continuous piece with a fresh equality rule. In the first two rows each panel keeps a single K placement, direction and form. In the third, each segment may independently change all three, even switching languages. The fourth row counts disjoint intervals with no compatible passage anywhere, a lower bound on individual errors under an otherwise continuous reading.

| Minimum or bound | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Segments, free cuts | 7 | 8 | 7 | 8 | 10 | 10 | 8 | 8 | 8 |
| Segments, word cuts | 7 | 8 | 8 | 8 | 10 | 10 | 8 | 8 | 8 |
| Segments, fresh passage each time | 5 | 5 | 6 | 5 | 7 | 6 | 5 | 5 | 5 |
| Disjoint forbidden stretches | 3 | 4 | 5 | 4 | 5 | 4 | 4 | 4 | 4 |

For a common edition, form and direction the first two totals are at least 74 and 77. With free passages the third row sums to 49. For the last row, extend each wire stretch to its first impossible endpoint, then begin after that endpoint. Earliest finish maximizes the number of disjoint obstructions. Hitting every impossible interval requires 37 positions overall. This does not claim that 37 edits give a consistent text. For example E3 has disjoint [0,16), [16,40), [40,67), [67,90), [90,112). reset.json stores the full intervals and segment witnesses, using a final direction bit for reversing the folded stream. A zero in the word-cut cost histogram means impossible.

### Follow-up 14 — Forget the order entirely

Fixed 2026-12-13T11:14:13Z before computing inventory compatibility.
For each primary placement, forget the wire positions and permit any transposition of all folded tokens of that placement after flags. Count starts with at most 83 distinct tokens, the exact panel type count and the exact sorted positive multiplicities (necessary and sufficient under an arbitrary permutation and bijection). Separate whole and clipped windows. If a panel is still missing, even arbitrary transposition cannot give a complete reading in that arm. Quantify the minimum number of sign replacements needed for inventory equality by half the L1 distance between descending multiplicities padded with zeroes, restricting source inventories to ≤83 types. Sorting minimizes this distance by exchanging inversions. Verify by a sliding frequency table and independent threshold counts of types occurring at least k times, tiny exhaustive permutations and literal witnesses. No p-values or credit for a compatible inventory. The target is the effect of this extra freedom on the family exclusion.

### Follow-up 15 — Do the inventory survivors share a sign chart?

Fixed 2026-12-13T11:18:19Z after seeing complete clipped inventory coverage in FI-10 and FI-11.
Retain arbitrary transposition, flags computed before it. Permit independent clipped or whole placements. For every pair of panels and every pair of surviving inventory starts in a common stream compare the multiset of nonzero two-panel count vectors, one vector per token versus one per sign. Equality is necessary and sufficient for a common bijection on those inventories. Also pool the two emission directions per edition and pair convention, and finally both books under a common pair convention. If a pair cannot share a chart, it must belong to different charts. Bound how many charts would be needed. Audit by literal sorting and maximum compatible matching of count classes on tiny examples, and by separate joint-intersection counts on real placements. Require a synthetic positive and joint-only contradiction for each panel pair. No mapping recovered and no inferential claim.

### Follow-up 13 — Compression to a smaller sign inventory

If a word contains two copies of a token, at least one must be unflagged. If a token occurs once and the preceding nonempty word lacks it, it cannot continue a run either. This remains true under arbitrary order within a word. Represent a separator by a distinct optional one-token word. For each token, the sets of ranks visible in all such full words must have nonempty intersection. Ignore the first touched word and any clipped final word. This relaxation permits collisions between token types and even ignores competition for positions.

Of 800 E3 runo × direction × form × book × separator cases, **zero** passed. The first implementation intersected rank bitsets at 8,884,736,741 partial layouts in 455.0 s. The second checked proposed ranks directly against linked earlier word ranges, building tokens independently from letter indices. The three key bits in alias.json are sorted pairs, reversed wire and optional separators. Each runo entry gives status, partial visits and depth. Zero status means exhausted with no hit. The independent pass took 660.7 s and agreed on every status, node count and depth. Each implementation uses 93,312 tiny decisions and 24 positive alias controls. These controls exercise a many-to-one implication and need not be no-double Eye packets. This result concerns a deterministic function of the flagged fold, separate from the sign-to-token test.

### Follow-ups 14–15 — What remains if every position can move?

inventory.py checked sorted counts directly and by counting how many types reach each frequency. The two distances agree because the columns and rows of the two left-aligned, descending count diagrams count the same cells in their symmetric difference. The pass took 71.57 s, including 7,776 tiny permutation comparisons. inventory.json records [windows, ≤83 types, correct number of types, exact inventory, least replacement count at ≤83, runo, start] per form, boundary class and panel. Order and no-double constraints on the changed signs are dropped.

| Pair convention | Placements | ≤83 types | Panel type count | Exact inventory |
|---|---:|---:|---:|---:|
| EN ordered | 5,716,286 | 5,144,001 | 73,078 | 10 |
| EN sorted | 5,716,286 | 5,637,976 | 209,658 | 45 |
| FI ordered | 4,232,546 | 3,316,379 | 20,711 | 45 |
| FI sorted | 4,232,546 | 4,193,459 | 148,527 | 274 |
| Total | 19,897,664 | 18,291,815 | 451,974 | 374 |

No whole arm covers all panels. Only clipped FI-10 and FI-11 do, with respectively 11,1,1,69,1,1,14,7,17 and 17,2,2,73,1,1,18,2,14 placements. These are counts after removing **all** order information. N preserves those counts identically. They offer no excess over N and no evidence of a reading.

joint.py regenerated all 374 starts via base-256 multiplicity counts (at most 135 types so no carries). For a single chart an occurrence count in one panel must travel with the same type's count in every other panel. Sorted two-panel vectors must therefore agree. Conversely equal multisets of vectors suffice when order is free. The independent check compared just shared types with both counts positive, since the separate marginal histograms already agree. All 4,832 finite comparisons and 36 positive and 36 joint-only negative plants passed. Runtime 42.85 s.

* Pooling whole and clipped windows, FI-10 has 5,437 cross-panel placement pairs and FI-11 has 6,681. Only 63 and 164 respectively even fit 83 types together. **None** has the required count vectors.
* Pooling both books and both emission orders per convention, all 755 ordered and 31,250 sorted pairs fail. Only 2 and 467 fit 83 types. These pooled counts include the narrower tests. In joint.json the asterisk denotes pooling. Each pair entry gives the two panel indices, tests, joint passes, and unions of ≤83 types.
* Consequently even two panels cannot share a chart in a fixed pair convention under this transposition model. Nine separate charts suffice for sorted pairs with clipping and arbitrary order. That freedom removes the remaining inventory constraint without supplying a rule for the order.

## Limits

These are deterministic tests of contiguous passages inside one runo per panel, in the specified editions and normalization. Even the strongest pairing result assumes that all letters except an optional odd leftover are consumed within each word. It requires the same sign to mean the same unordered pair, singleton or dedicated separator. The converse result assumes a deterministic mapping of the actual outer pairs after the specified flags. Neither implication covers arbitrary changes of state, simultaneous merging and splitting, cross-word pairing or a different text. The 37 error bound uses the fixed streams only. No fitted recovery, gate, blind claim or readable text.

## Next

No further W626 run proposed. Both implications, varying order, changing lengths and arbitrary transposition now have direct tests. Once order and independent chart choices are both free, the surviving inventory examples already realize the relaxed prediction. Further discrimination would need a specified mechanism for the order or a new source hypothesis.

WORK_SUMMARY id=W626 verdict=NOTHING readable=no gate=none eye_data=yes minutes=44
