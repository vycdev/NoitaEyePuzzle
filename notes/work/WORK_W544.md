# W544 — Screen vowel escapes and explicit double marks (Codex worker, GPT-6, 2026-12-12 12:21:54–13:04:05 UTC)

## Result

Neither escape rule fits even one panel at any of the 1,031,843 verse starts.
The longest match was 15 signs. The shortest payload requires 97.
A single escape sign would have to appear at least 20 times in a complete verse window. No sign occurs more than six times in a panel.
Even allowing separate pools of escape signs for each panel and arbitrary choices of what to escape, no tagged verse reaches 44 retained letters.
These are conditional contradictions, not a decryption or an exclusion of other variable-length codes.

## Test as fixed before running

Registered 2026-12-12 12:22:47 UTC. Batch 26 conditional crib only. Cross-check E by physical triangle reconstruction, scripts/corpus.py and CSV against JSON in natural order. Exclude raw 0 and body 0 (66). No decoding, label assignment or key completion. Check available tagged types plus two controls vs each payload's distinct values before scanning, without pruning.

K means the 50 runos in each of data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt. Exclude headings, English subtitle lines, BOOK II and epilogue, and Gutenberg matter. NFC uppercase, maximal alphabetic runs as words. Keep original word offsets mod 4 even on entry inside a word. Concatenate within runo. At every letter start reset pairing, replace second of each greedy identical pair by D alone (including across word boundaries). Otherwise emit the tagged letter preceded by V iff in AEIOUYÄÖ (arm V) or outside it (arm C). D and V distinct from all tags and each other.

Compare equality in both directions up to first contradictory pair, runo end or payload end. Report longest compatible sign prefixes, with dangling escape distinguished from complete token boundaries. Save first contradiction per failed placement. Check by independent first-occurrence patterns and pretokenized brute force on first 100 starts per runo. Require correct triples, quadruples, partial escapes and 24 positive / 24 forced-error placements (six per language and arm, SHA256 big-endian W544|arm|case seeds, legal 66 seam and no doubles). Any control failure unresolved means UNCLEAR.

Count all complete boundary matches and check joint consistency across nine for each of four settings. Zero matches excludes this finite menu. Only if survivors occur, compare maximum number of complete panels per setting over the four to 999 N1 packets (fix 66, uniform within-panel multiset shuffles rejected for any doubles, repeat full menu, inclusive plus-one tail ≤.05 for the single maximum). Compatibility alone cannot establish plaintext.

Overlap search in notes/IDEAS.md and data/research-map.json covered vowel escapes/prefixes, double marks and repetition signs. I2295-3 and I2304-1 motivate repeat controls and a frequency budget, M43-03 proposes variable length. W238 uses telegraph keys. No prior exact K scan with both escape arms, D and original word tags located.

## Follow-up 1 — Can a larger escape alphabet rescue the rule?

Fixed 2026-12-12 12:26:37 UTC after the primary scan. Forget verse, tags and repeat pairing. Permit arbitrary homophones, but the roles prefix, escaped value and other (including D) remain disjoint and global. Test for even one escape anywhere. For every internal adjacency a,b impose L(a)=R(b), where L denotes prefix and R denotes escaped value. Pin first R and last L false in each payload, and forbid L(x) and R(x) simultaneously. A nonempty solution exists iff some edge component has no pin and contains no label on both sides. Check all 511 nonempty panel subsets to locate minimal obstructions, independently replay by closure of individual forced prefix seeds. This is a feasibility certificate, no statistical attribution. Validate by exhaustive tiny assignments and 24 positive / 24 negative legal wires. If a global escape is impossible, check whether a no-escape K window can even reach the shortest payload.

## Follow-up 2 — Drop even the escaped-value distinction

Fixed at the same point. For every original K placement count exact boundary windows and minimum and maximum prefix demand. A dedicated prefix must fit the largest glyph multiplicity. For unrestricted prefix pools, demand only that a repeated glyph cannot both be a prefix and not be one, even locally. Allow all nonprefix meanings to mix. Count boundary survivors and minimum number of positions violating this binary distinction (sum of minority counts per glyph, no key output). Zero survivors excludes this relaxation for K. Independently check boundary counts, extrema and minimum errors. Use the same synthetic windows with a forced prefix/nonprefix clash and verify against direct pair comparisons. No significance claim for near misses or relaxed survivors.

## Follow-up 3 — How many escape positions can a global pool supply?

Fixed 2026-12-12 12:28:54 UTC. Ignore all verse order and identities. A fixed exclusive pool of prefix glyphs cannot contain both endpoints of any adjacency or any payload-final glyph. Enumerate independent subsets on the undirected adjacency graph, with and without the end restriction (the latter also bounds suffix markers or external continuation). Record maximum size, total occurrence capacity, and number of subsets meeting the nine per-panel lower bounds simultaneously for each arm from Follow-up 2. Compare against packet demand and independently replay by inclusion/exclusion branching. A capacity failure is necessary-condition exclusion only. Verify against exhaustive tiny subsets and 24 positive / 24 impossible cases. No pools or keys selected for decoding.

## Follow-up 4 — Could escaping a different class work?

Fixed after the two literal arms failed. Permit any choice of letters to escape, even changing by occurrence, with a single dedicated prefix glyph or none. D is either as prescribed or absent throughout a placement. This contains arbitrary rare-letter escape classes, mixed vowel conventions, and plain tagged letters. For each panel strip all instances of one occurring glyph except a final one (also try no stripping). No adjacent doubles ensure isolated escapes. The remaining sign sequence must have the equality pattern of one output per source letter, with D substituted when enabled. No follower restriction is imposed. Test all K starts and all these patterns by a trie of previous-occurrence distances, independently verify by canonical patterns. Count complete hits, maximum compatible reduced length and first failures, check 24 positive / 24 damaged placements, including no escape. Zero excludes even this occurrence-dependent relaxation under a single exclusive marker. A hit is compatibility only.

## Follow-up 5 — Pooled markers at arbitrary sites

Fixed 2026-12-12 12:32:34 UTC. Combine the two relaxations. Ignore which letters take an escape and allow an arbitrary globally exclusive pool. Require only that every removed glyph is always a prefix (independent in the full packet adjacency graph and never terminal). Retained glyphs follow the same tagged-letter equality rule as Follow-up 4, D either enabled or disabled. Each panel must supply at least 49 retained signs by nonadjacency. Enumerate projected removal patterns through the first 44 retained signs of each panel, intersect their equality patterns with all 44-letter K starts. Independently test via 40 retained signs and a second enumeration, extending through 44 for any surviving starts. Validate on 24 positive / 24 damaged synthetic projections. Zero intersections exclude the global model. Any intersections need extension to the panel end before counting as complete. No significance claims.

Follow-up 5 control correction before intersection. A single substitution in synthetic case 10 did not force a negative. Independent exhaustive subsets found that removing classes 0 and 2 instead of the two planted markers still gives the 44-position pattern. Keep this as an extra compatibility positive. Force negatives by corrupting the three retained classes 2,3,4 throughout to 0,1,0 respectively. This leaves fewer than eight available symbols for a pattern requiring eight. This changes only the synthetic check.

## Follow-up 6 — Permit a separate pool in every panel

Fixed before running. Remove all cross-panel constraints from Follow-up 5. Even the choice between D and no D can now vary by panel. Keep the 44-retained-letter test. At intermediate lengths prune only when no K pattern has that prefix. Replay independently by enumerating projected subsets until no eligible prefix remains with canonical first occurrences instead of previous distances. Check the same controls and require both implementations to agree on all final intersections. A zero excludes that panel even with a local pool. A positive must extend to the payload end. This is the last marker relaxation retaining exclusive signs, nonadjacency and exact tagged-letter equality.

Correction to Follow-ups 5–6. On comparing the 44-letter source pattern counts between implementations the initial Finnish counts differed. The C++ pattern table allowed 512 entries but tagged Ä and Ö exceed that. Discard both initial pool runs in full. Enlarge the table, check the index before access and require identical counts for each implementation at the same width. This affects neither the Python primary nor the separate roles code. No change to the test.

## Follow-up 7 — A demand bound independent of pairing policy

Fixed before running. Compare capacity with a lower bound that requires no tag identity or even a fixed vowel convention. Treat AEIOU as obligatory in V, letters outside AEIOUYÄÖÈÉ as obligatory in C. The other potentially escaped letters can vary by occurrence. Every source letter still gets one base sign. Allow D to suppress the prefix on ANY repeat after the first in a run (even overlapping pairs), and allow the first letter to inherit an earlier double. At payload length n and k prefixes, n−k letters are consumed. Count only compulsory class changes into a new untagged letter after the first letter in those n−k letters. If that count exceeds k the placement is impossible. Take the smallest k satisfying this at each start with enough source, then minimize per panel. Verify via a sliding-window minimum at the threshold and its predecessor. Test against the global capacity and single-sign multiplicities, with no inference if the lower bound is inside capacity. This is a conservative conditional bound, no search for new spellings or keys.

## Follow-up 8 — Is the apparent capacity tie attainable?

Fixed after the conservative EN vowel lower bound summed to 192, equal to the closed packet maximum from the first enumeration. Ignore all order beyond pool eligibility. For each of the four vectors in Follow-up 7, and their componentwise minimum (even allowing mixed languages and arms), minimize the sum of positive per-panel deficits over closed pools. Zero leaves capacity open. Positive is an exclusion because spare signs on another panel cannot pay a deficit here. Independently replay the minimum by a second exact search. Require agreement with brute force on small synthetic graphs. No assignment output or interpretation of any glyph.

## Follow-up 9 — Resolve Finnish vowel order under optional marks

Fixed after the conservative FI vowel count survived. Discard word tags and all nonprefix meanings. Each A,E,I,O,U takes a prefix except that a repeated letter (also the first letter) can skip it. Each Y,Ä,Ö can take or skip a prefix independently. Other letters never take a prefix. Every letter still supplies a base sign. D has no other constraint. Test every global closed independent pool meeting the nine FI minima. In each panel strip its prefix positions to get a binary vector on source letters. For every within-runo K FI window of that length, require all mandatory bits present and all forbidden bits absent. Intersect feasibility across panels, allowing unrelated starts. Check by two independent implementations and 24 positive / 24 forced-error controls. Zero packet survivors exclude this relaxation only, and any survivors are at most a necessary condition.

## Follow-up verification — late conflicts and independent source counts

Before closing, feed the actual streaming loop a further 24 positive controls spanning all nine payload lengths, 24 histogram-preserving late transpositions that contradict equality, and 24 truncated escapes. Require correct classification and witness by direct pair comparison. Cross-check all headline counts against saved per-placement records, reconstruct the best contradiction at each panel, and re-count distinct 40/44-letter source patterns in Python independently of the corrected C++ tables. These are implementation checks only.

## What was run

Reproduce from repository root with `sh scripts/work/W544/reproduce.sh` (Python 3.9.6 standard library and C++17 with unsigned 128-bit integers, assertions enabled). This runs serially. The original run used at most two single-thread jobs. Seeds are big-endian SHA-256 of `W544|arm|case`, zero-based cases. The primary control arms are ENV, ENC, FIV, FIC. See each script for the deterministic follow-up names and draw order. The search has no random choices.

| Step under scripts/work/W544/ | Measured seconds |
|---|---:|
| screen.py and full independent replay.py | 130.04 + 63.93 |
| graph.py and roles.py with roles.cpp | 16.77 + 20.09 |
| capacity.py | 2,043.37 |
| classfree.py | 57.68 |
| pool.py with pool.cpp and local.cpp, corrected runs | 19.09 + 35.21 |
| demand.py, deficit.py and optional.py with their C++ checks where applicable | 59.01 + 8.56 + 20.77 |
| verify.py | 65.26 |

Timings exclude compilation. The original bulk folder was visible to Git, so a local wildcard ignore inside generated/work_W544/ keeps the eight witness files out of staging. Compiled intermediates were removed. The first replay attempt caught up with the producer before FIV.json existed. The complete replay ran from the beginning once the files were present. Nothing was inferred from the partial attempt.

## Results

### Primary test

Physical row digits, direction, row pair, index and numeric trigram agree with the CSV and JSON, including partial last row pairs. Dropping c0 and then 66 leaves 1,018 signs with 83 distinct values. The verse parser retained English È and É as letters outside the specified vowel list. English has 581,096 starts and 105 observed letter/tag pairs, Finnish 450,747 and 80. Including both controls gives 107 and 82 types respectively. Both clear every individual support requirement. The Finnish inventory already falls one short of the global support under a common bijection. No placement was pruned on this basis.

All four rows below give longest compatible prefixes in **signs** for each panel. Payload offsets are zero-based. Only E3 in ENV ends at a dangling prefix at its maximum of 11. Its longest closed prefix is 10.

| Measure | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Payload length |97|101|116|100|135|122|117|118|112|
| Support |56|56|61|61|67|65|61|68|63|
| Largest multiplicity |4|5|4|4|6|6|5|5|5|
| EN vowels |11|11|11|12|11|12|15|15|15|
| EN consonants |9|9|9|9|9|9|11|11|11|
| FI vowels |7|7|7|7|7|7|7|7|7|
| FI consonants |10|10|10|10|10|10|13|13|13|

There are 18,573,174 placements (two arms × nine panels × all starts). **Zero complete fits** in every cell, hence zero settings cover nine. No N1 packets were called for. No readable output was selected or decoded. At the earliest maximum for E4, English runo 22, letter start 3,145, V appears at payload offsets 4, 8 and 15. The corresponding signs are 2, 2 and 3. Offset 15 contradicts offset 8. The same witness applies to W4 and E5.

| Arm | Token repeats but glyph changes | Glyph repeats but token changes | Source exhausted first | Boundary windows before checking equality |
|---|---:|---:|---:|---:|
| ENV |5,180,962|47,408|1,494|3,786,156|
| ENC |5,228,724|69|1,071|3,259,061|
| FIV |4,055,490|0|1,233|2,757,790|
| FIC |4,054,848|516|1,359|2,721,133|

When both have different previous occurrences, the later conflicting partner determines the column. The last column comes from full tokenization, independent of how early the contradiction occurred.

The brute-force pair check matched all 180,000 first-100 comparisons. The canonical first-occurrence replay validated every recorded mismatch or short source. All 24 original legal positives and 24 forced errors were correctly classified. All 24 partial escapes failed. Triples and quadruples restart correctly at the third letter. Another 24 full-length cases passed the streaming loop, their histogram-preserving corruptions failed at offsets 95 or later and 24 partials failed. Both positive suites cover runo-local entry and the later suite covers all nine payload lengths.

### Why the escape model fails

1. **Global role graph.** All nine give one edge component, pinned and containing a label on both sides. A prefix forces the preceding sign to be a prefix wherever its follower recurs, eventually contradicting role separation. Even E2 and W2 alone suffice. Across 511 subsets, 60 admit some escape, with 9, 26, 18, 6, 1 for sizes one through five. There are 10 minimal obstructing pairs and 18 minimal triples. The component and seed-closure routes agree, including 3,276 tiny strings against exhaustive role assignments and 24/24 positive and 24/24 negative packets. A no-escape start can supply at most 7, 5, 3, 6 signs in the four arms respectively.

2. **Local binary roles only.** All 12,524,140 full boundary windows fail even if the only invariant is that a sign cannot be both prefix and nonprefix. Each error count below is the sum of minority-role frequencies within a panel, minimized over boundary windows. The two encoders (forward and backward) agree, as do the incremental and grouped costs. The 24 prefix-role controls and their forced clashes passed.

| Arm | Minimum prefix counts by panel | Sum | Minimum role errors by panel |
|---|---|---:|---|
| ENV |20 21 24 20 29 25 24 24 23|210|4 4 6 3 9 7 6 5 6|
| ENC |30 31 36 31 43 38 37 37 35|318|5 7 9 4 14 10 10 6 8|
| FIV |26 27 31 27 36 33 31 32 30|273|4 5 8 5 11 8 8 6 7|
| FIC |24 25 30 25 34 31 30 30 28|257|4 6 7 4 12 8 7 7 7|

3. **Capacity.** The 783 distinct undirected adjacency edges and nine different final signs leave 101,582,004 eligible closed pools including the empty set. At most 18 labels or 192 occurrences can be prefixes. Even the smallest packet demand exceeds this by 18. Lifting the terminal restriction permits 234,696,349 pools but leaves both maxima unchanged. The two exact enumerations agreed at every size and on zero feasible pools in each arm, with 24 small positive and 24 impossible controls against brute force.

4. **Arbitrary single marker.** The 558 panel/stripping options including no stripping give 1,151,536,788 conceptual comparisons with both D policies. A trie shares their work. The best retained prefixes were 27 English and 26 Finnish with either policy. The minimum required was 93. No hits. The canonical check and 24 positive / 24 damaged trials agreed.

5–6. **Arbitrary pools.** Global adjacency permits 246,725 projected choices through 40 retained letters and 440,682 through 44 across the nine panels. Neither intersects K. Under local pools only, stop a branch at 16, 24 or 32 retained letters if its prefix occurs nowhere in K. Only W4 even reaches the 44-letter comparison, with 23,746 projected choices after those filters. None matches. Each panel needs at least 49 retained letters because markers cannot be adjacent or terminal. The independent enumeration adds removed classes in first appearance order. After a mismatch only a deletion inside that prefix can change it. Both local counts agree exactly. Python independently reproduced all distinct source counts. In order EN plain, EN D, FI plain, FI D they are 574,275 / 574,292 / 439,187 / 439,158 at 40 and 574,946 / 574,954 / 441,428 / 441,413 at 44. The revised 24 positives, extra alias positive and 24 forced negatives passed.

7–9. **Optional double marks and flexible vowel membership.** Each obligatory new letter after the first consumes an extra sign. The minimum possible demand from this bound is monotone as the source window grows. A second implementation checked the optimal length and one letter longer by sliding windows. The relaxed demands sum to 192, 315, 114 and 253 in arm order. On 188,144 maximal closed pools and independently on all 101,582,004 closed pools, the smallest uncompensated deficits were 12, 123, 0 and 61 positions. Every pool can be extended to a maximal pool without decreasing supply. Tiny subset controls agreed. The componentwise mixed minimum equals FIV and also survives counts alone.

For FIV the liberal bound can exploit an unusual concentration of Y, Ä and Ö in runo 48. Exactly 214,602 closed pools meet all nine count floors. For each, test panels in increasing number of count-compatible windows. None passes even its first such panel. Both bit masks and direct token parsing reject all 1,596,673 candidate comparisons and agree on the 24 positive and 24 forced-error checks. This closes the stated Finnish relaxation for one global pool. The mixed-language count relaxation alone is inconclusive.

### Receipts

All compact JSON is under `results/work/W544/`. inputs pins the four files and runo lengths. ENV, ENC, FIV and FIC contain the histograms, earliest maxima, empty fit lists and byte counts and SHA-256 for the corresponding ignored `generated/work_W544/*.bin`. Records are two unsigned bytes in runo, letter-start, panel order. First byte j counts compatible signs. Second byte k is the earlier conflicting offset, 255 for source exhaustion, 254 for a partial escape or 253 for success. Runos are one-based, starts zero-based. Recreate with `python3 -B scripts/work/W544/screen.py`. audit, controls and verification hold independent counts and control coordinates.

graph indexes subsets by natural-order bit masks, recording permitted seed count, components, pinned components and self-overlapping components. roles lists valid, short, cut, minimum and maximum demand, minimum errors, fits and the earliest minimizing runo/start. classfree pins each ignored .trie file (regenerate with classfree.py). Each start stores a little-endian two-byte trie node and the first missing distance or 255 on exhaustion. Paths recover the matched prefix shared by all descendant patterns. pool and local group source counts and nine rows of width, projected choices and four hit counts for each implementation. demand records the bound, runo, start and two sliding checks. deficit gives maximal and total pool counts, capacity and five deficits. optional records eligible pools, cumulative survivors through nine tests and windows checked.

## Limits

The primary result covers exact forward payloads, the two named verse editions, the stated normalization, disjoint pairing from entry and the four specified settings. Unmodified English accents outside the vowel list count in arm C. Pairing can cross a word boundary. The graph result needs a fixed disjoint follower class. The pooled deletion tests relax that, but retain exclusive prefix signs and exact letter/tag equality after stripping. The optional-mark tests drop letter identity but keep a global prefix pool and the specified compulsory classes. Do not combine assumptions dropped in different tests into one larger exclusion. These checks say nothing decisive about context-dependent sign meanings, arbitrary source texts under other models or actual Eye plaintext. No unknown-key recovery, gate, fitted mapping or statistical significance claim.

## Next

None within W544. Both literal arms failed every panel, and the checks separately removed dependence on verse identity, exact marker choice, a common panel pool and strict double pairing. Further widening would change the control-sign or letter-equality premise. All declared runs finished without caps, so I stopped before the hour.

WORK_SUMMARY id=W544 verdict=NOTHING readable=no gate=none eye_data=yes minutes=42
