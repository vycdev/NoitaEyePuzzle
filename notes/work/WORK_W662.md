# W662 — Gate chained two-letter shears (Codex worker, GPT-6, 2026-12-14T05:12:28Z–2026-12-14T06:10:28Z UTC)

## Result

W662 recovered all four fresh synthetic packets exactly, including the shared initial and every odd ending.
Every selected key re-encrypted all nine panels. None of the eight matched controls sustained a reading.
Even the controls selected their parent's key, so matching the key alone would be misleading.
The cipher discards the first letter. The score missed it on two development texts.
The synthetic gate passed. No Eye data were read or fitted.

## Test as fixed before running

Synthetic only, Batch 32 G and K. The current assignment authorizes the gate. Searches in notes/IDEAS.md and data/research-map.json for shear, block or pair chaining and predecessor deletion found related modular keyword shears and pair matrices. W574 has independent pairs, W623 splits a rank. Here both outputs feed the next pair, including the odd tail. Reuse W594 protocol, generator, grade, scoring and independent checks with W662 namespace and replacement transform and menu. No Eye input or historical answer.

- W372 NFC uppercase alphabetic within runos of Gutenberg 5186 EN and 7000 FI. Train separately I–XVI. Development XVII–XX and XXI–XXV per language, salt development. Fresh XXVI–XXXVII and XXXVIII–L per language once with new secret 256-bit salt after freeze. Draw independent uniform a,b in 1..8 per packet. Common h from eligible length-136 starts weighted by frequency. Hold through 256 proposals, sample disjoint windows starting at h by uniform rejection in natural body order, 10,000 attempts per body. First full-support packet. Two distinct uniform directed Euler twins per parent on [24,end) fixing both endpoints in each panel and preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed per packet, ≤256 proposals per twin. Exhaustion fails without replacement.
- Lengths 98,102,117,101,136,123,118,119,113. No raw frame. Require union 0..82, no within-panel doubles. Alphabet A–ZÅÄÖ, space, then remaining printable ASCII ascending to total 82. Initial h in 0..28 emits 66. Reset u,v=0 and t=1 at each suffix. For pairs x,y emit internal r=x+u+a(y+v), s=y+v+br mod 82, replace u,v by r,s. Singleton x emits x+u+av mod 82. For each internal z emit (z+17t) mod 82 as index in ascending 0..82 excluding previous wire symbol and increment t. Internal 66 ordinary. Undo deletion and clock, recover y=s−br−v and x=r−a(s−br)−u, subtract u+av on singleton. All 29 h give the same wire for fixed suffix. Plaintext never unique by cipher legality.
- Exhaust 1,856 (a,b,h) even with nonletters. Mean of 1,000 within-body conditional add-one tetragram log probabilities by math.fsum with log(1e-9) outside alphabet. Maximize over EN26 and FI29, EN first for a language tie. Abstain on distinct-text best ties, lexicographically first key for duplicate best text, no threshold. Limit 180 CPU seconds per ticket. Any cap fails qualification and leaves the search UNKNOWN.
- Before freeze exhaust pairs at carries (0,0) and (81,41), tails over all carries, deletion and clock separately, internal corruption and framing controls. Compare direct cancellation with explicit matrix inverse. Test full support, ties and development recovery. Pin protocol, input rules, counts, code and budget before drawing. Hold answers in evaluator memory, commit by hash, shuffle 12 anonymous wires, send only one wire and training counts per isolated child. Seal all outputs and read every selection before answer reveal. Readable requires sustained English or Finnish in two bodies with coherent continuation through at least a sentence or several clauses in a third. Fragments or preserved starts alone fail.
- Require complete tickets and independent replay, ≥3/4 plants with ≥1,007/1,027 correct, exact for unique plaintexts, every difference certified by both legal keys re-encrypting both respective texts exactly on all nine bodies and no readable twin. Independently recount training and repeat matrix wire replay and rational likelihood audit. Report aliases and head errors separately. Stop at synthetic grade. Summary readability concerns an Eye reading.

### Follow-up A — What information survives chaining?

Before freeze sweep all 64 pairs on the four development texts. Count incomplete support separately. Compare the full selector and independent replay, suffix ambiguity, alphabet violations on the whole and on first 12 pairs, and best h with true suffix supplied. Record nearest wrong coefficient score. Check if a wrong coefficient can stay alphabetic through all fixed prefixes. No change to G.

### Follow-up B — Exact ambiguity with a known suffix

Before freeze derive the full coefficient equivalence criterion for any supplied suffix, including singleton effects. Compare predicted classes to direct inversion for all 64 development encodings per source and full-support constructed packets varying zero, 41 and unit witnesses for r, s−br and last v before tails. Report the number of prefix pairs sufficient for unique known-suffix identification on the development grid and whether odd endings alone can break a tie. These diagnostics cannot select a gate output.

### Follow-up C — Could a different Euler draw stay entirely alphabetic?

Before freeze search the full directed trail space on all full-support development encodings in A. Try every coefficient surviving [0,25), including the start vertex at 24. For each panel and coefficient enumerate trails from that vertex to the fixed end with identical directed multiplicities. Count distinct wires by number of changed cells, checking decoded suffix letters <29. Repeat from the opposite end with explicit deletion charts and matrix inverses, and compare to tiny permutation oracles. Limit 2 million nodes per panel and direction. Any cap leaves that count unknown. Maximize total distance across panels for one coefficient at a time. A maximum ≥199 witnesses an admissible letter-only twin. This is stronger than random sampling for the alphabet condition but says nothing definitive about readability.

### Follow-up D — A worst-case coefficient certificate

Before freeze, take every overlapping length-98 start within every development runo, allowing any initial, no support condition, no disjointness. For each of 4,032 ordered distinct coefficient settings count invalid tetragrams (at least one value ≥29) ending at ticks 3 through 96, ignoring any singleton. Also find longest wholly alphabetic initial run in complete pairs. Compare full histograms and extremal witnesses between a direct sequential decoder and a bit-parallel inverse matrix calculation. Verify witnesses in Python. Use the minimum invalid count per band as a lower bound for every length. Bound the true text cost independently for every panel length by the maximum sum of integer upper bounds on negative log2 probabilities in that band. If the wrong minimum times 29 exceeds the true upper bound, this certifies a strict mathematical likelihood lead regardless of the initial chosen by the rival. Sum bounds over panels, also report robustness to wire substitutions by bounding how many tetragrams one change can affect. Negative margins are inconclusive. CPU cap 900 seconds per implementation. These corpus guarantees do not apply to arbitrary letters.

### Follow-up E — How much can deletion hide after one letter changes?

Forward propagation is different from internal corruption during decoding. Before freeze compute exact minimum wire Hamming distances on individual panels for every menu key after changing only tick 1 or 2 by each nonzero residue. Full 82-symbol source alphabet, common head, all other letters identical, no union constraint on a single panel. Include all nine lengths. Propagate the pair difference through the linear recurrence. At each tick all 82 base clocked ranks are legal by invertibility. Minimize over prior wire pairs from (66,66) by dynamic programming. Compare with a separately coded lower bound that relaxes the state to the signed predecessor gap, and replay extremal paths by actual emission. If the bound is loose, report that and check by independent reverse costs. Verify any claimed period by matrix powers and orbit traversal. This investigates the counter-hypothesis that deletion could hide most of the feedback. It does not test Eye data or multiple edits.

### Follow-up F — Would the accuracy threshold detect missing carries?

Before freeze ablate neither, either or both carry components on the last singleton only, separately from removal on every complete pair including the independent W574 case. Hold the true key and plaintext initial fixed on the A grid. Compare accuracy credit alone to exact re-encryption under the prescribed model. Separately let each rival whole-panel model (u only, v only, neither) refit both coefficients to minimize nonletters <29 violations. Also run the converse, encoding with each rival and trying the full chain. Count incomplete support and separately report the smallest violation count and closest Hamming alternative. Replay by independent matrix formulas with explicit deletion, and compare the no-feedback arm to W574 by its published equations. This is diagnostic only.

### Follow-up G — Unknown carry at a natural fragment

A natural remainder after an arbitrary opening need not start with carry zero. Before freeze search every contiguous run of ≥20 complete pairs within each development runo, both parities, all 64 generating and 63 distinct trial pairs, and all 6,724 incoming internal carries. Require both trial letters <29 throughout. Report the exact longest such run per band if any, otherwise bound it below 20 pairs. Recover a witness with runo position, generating and trial coefficients, and incoming carry. Any 20-pair interval contains a 16-pair seed starting on a 5-pair grid. Filter those seeds by the necessary single-coordinate alphabet condition, reconstruct the full state, and maximize by extending both ways. Compare with a separately implemented search going backwards using a different grid, and check extremal witnesses directly. Cap each at 1,200 CPU seconds. If the bound is below 36, even the shortest panel with arbitrary first 25 letters and a natural continuation suffices to rule out other coefficients by alphabet alone. This is a feasibility claim, separate from G's unfiltered scorer.

### Follow-up H — Nearest alphabetic explanation under a wrong pair

Before freeze, take the four development packets with their sampled keys. Minimize wire substitutions to any alphabetic decode (all suffix letters <29, arbitrary common initial) under each of 64 trial pairs per packet. Require the frame, length and no doubles, relaxing full support for the lower bound. Use an exact shortest path with state (r,s,last wire symbol) and independent reverse costs. Check tiny answers by brute force, true-key zero and each nearest wrong witness by actual physical replay. An optimum retaining full support certifies equality under full framing. Without such a witness report a bound. Also report the sufficient nearest-codeword correction radius under the letter-only assumption. This does not change G's selector. Cap each traversal at 1,200 CPU seconds.

### Follow-up I — Could the Euler controls preserve long interior passages?

W574 checked openings. The chain resynchronizes after a corrupted pair, so long letter-only passages could also start inside a shuffled panel. Before freeze use each original development parent and the exact directed Euler proposal. Bound the probability that any common trial coefficient among all 64 produces ≥48 consecutive suffix letters <29 somewhere in at least three panels. This is a fixed diagnostic proxy, not the reading rule. Such a run contains ≥23 aligned full pairs. Enumerate all permitted 23-pair paths by panel, key and location, including two preceding carry edges for free interior starts. Count prefix completions exactly and upper-bound interior placements by contracting the path to one distinguished directed edge anywhere in the trail. Use directed tree counts with multiplicity correction, independent determinant and tiny exhaustive checks. Combine by independent panels then union over keys. Check path counts by reverse traversal. Use a bound on rejection by counting endpoint-matched walks with ≤198 changes, relaxing edge multiplicities. If vacuous, report the pre-rejection bound and a separate acceptance estimate from 1,024 iid proposals per parent with a simultaneous 99% lower confidence bound for acceptance (zero observed rejections case only, Bonferroni four parents). Include the excluded previous twin in conditioning. Any cap of 900 CPU seconds per path traversal leaves the corresponding bound unknown.

### Follow-up J — Can the unfiltered score be certified after arbitrary openings?

The alphabet certificate in G does not by itself imply a likelihood win. Before freeze allow any first 25 source letters from the generating language in each panel and any contiguous natural remainder from the same development band. Relax disjointness, initial equality and support. Keep the same generating and trial keys across panels. For wrong b project onto the second letter error (b−b′)r. Otherwise project onto the first letter error (a−a′)(s−br). Scan every incoming carry. In the natural full pairs count consecutive pair boundaries where either projected output is ≥29. Each forces two distinct tetragram penalties except possibly the last boundary on the second rail. Lower-bound this count for lengths 36,38,44,46,47,49,55 by screening aligned 28,36,44-boundary cores every eight boundaries, collecting counts ≤10,14,18 respectively, then checking unaligned starts exactly for those candidates. Use 28 for 36/38, 36 for 44/46/47/49, 44 for 55. All others receive the corresponding threshold plus one. Cap minima there. Compare separate forward and backward traversals, toy orbits and explicit witnesses. Precompute true cost ceilings with upward-rounded sixteenth-bit weights by maximum path over 25 arbitrary tetragrams and worst natural remainders for each length. Combine per projected key class before minimizing. Positive gap certifies a likelihood lead over all wrong coefficients, any nonpositive gap or unresolved scan stays unknown. Limit 1,800 CPU seconds per direction. No inference for other opening lengths beyond logical inclusion, and no score or gate changes.

### Follow-up K — Cipher equivalence versus the text source

Before freeze ask if the free initial also survives a restriction to exact windows of the development books. For each of the nine lengths, group starts by their full suffix, measure collisions with a different preceding letter and intersect possible letter pairs across lengths. Test both within-band and across-band matches. Independently scan lexicographically adjacent suffixes for the longest conflicting match and compare the groups using a second index. If a pair survives all lengths, search disjoint schedules under both initials and check full support under every generating pair, capping at one million assignments per band pair. Report the four sampled parents' possible source initials separately. The K restriction is diagnostic and cannot override cipher legality or G.

### Follow-up L — Is chaining distinguishable from either single carry or W574?

Attempt the J likelihood certificate in both directions between W662 and the three reduced whole-panel masks in F, allowing all 64 choices on each side and arbitrary first 25 source letters. When W662 generates, dropping v forces the rival y′=w+(b−b′)r where w=s−br. Keeping v but dropping u allows J's existing y projection for wrong b, and otherwise x′=r−a′w. Use J's two traversals and capped boundary thresholds on these linear forms. For the converse drop the first two natural pairs, take every reachable reduced carry, and count bad boundaries on the y projection for masks without v or for wrong b, otherwise the x projection. Use the same caps and budget. Independently replay from the opposite direction and check witness paths. Nonpositive gaps are inconclusive. This compares hypothetical fits on development texts only. The gate remains the original 64-pair model.

For the singular cases of L check image stabilization of each active carry on Z/82 by direct finite enumeration. Compare both converse programs to brute-force incoming states on short adversarial streams with nonzero context. Audit matching states after two pairs at every possible start in those streams. These are implementation controls, with no change to the likelihood bound or gate.

## What was run

All scripts are in `scripts/work/W662/`, all compact receipts in `results/work/W662/`. From the repository root use `python3 -B scripts/work/W662/gate.py verify` for the published synthetic experiment. This checks frozen inputs and code, re-creates the same secret-salt draws after reveal, matches commitments, independently re-scores every candidate and checks the published grade. Use `inspect` for all 108 selected panels. Never repeat `fresh`. The one-shot sequence was `freeze`, `fresh`, `inspect` from a second shell, then input the reading flags in the waiting evaluator, then `verify`.

`sh scripts/work/W662/reproduce.sh` documents exact development regeneration in a clean checkout without receipts. The commands use Python 3 standard library and Apple Clang C++17 on arm64, including NEON for the opening bounds. Generated files stay in `generated/work_W662/`. The original run used at most two single-thread jobs together. Durations below are CPU seconds rounded from successful runs, excluding compilation and some controller overhead.

| Checks | Scripts or binary stems | CPU seconds |
|---|---|---:|
| Controls, A | develop.py, gate.py rehearse | 53.28 + 319.99 for develop |
| B, C | aliases.py, trails.py | 46.74 + 23.24 |
| D | worst.py and worst.cpp | 596.68 + 53.76 + 2.90 |
| E | propagate.cpp and propagate.py | 65.33 + 15.34 |
| F | ablate.py | 355.51 |
| G | fragment.py, fragment and fragment_back | 92.13 + 60.65 plus 1.89 toy |
| H | nearest.py, nearest and nearest_back | 204.18 + 169.48 + 3.63 |
| I | segments.py, interior.cpp and interior.py | 3.85 + 3.76 + 122.87 |
| J | openscan.py, open and open_back, price.py, opentest.py | 222.64 + 129.62 + 52.51 + 20.28 |
| K | initials.py | 23.06 |
| L | openscan.py with REDUCED, compare.py, converse.cpp, images.py | 369.38 + 213.15 + 1145.79 + 56.02 + 12.20 + 17.80 |

The diagnostics used no gate cases. In development the forward and reverse scripts share the same source boundaries. The solver receives training counts and one wire through stdin in a new isolated-mode interpreter, working inside generated storage. The evaluator kept answers in memory before reveal. This separates the data flow without claiming adversarial OS isolation. No Eye data, private fixture or historical answer was read.

## Results

### Fresh gate — 4/4 exact

The protocol and pins were frozen at 06:08:28 UTC. The evaluator started at 06:08:30, committed at 06:08:31 and sealed at 06:08:44. I read all 108 selected panels in full and submitted `NNNYNYNNYYNN` before reveal. The evaluator wrote the reading and then the salt at 06:09:03, in the same recorded second. All four parents and eight controls qualified on the first proposal. The salt is in reveal.json, the source intervals in grade.json, the complete selections in sealed.json and the pre-draw note in protocol.md.

| Ticket | Band | Planted and selected (a,b,h) | Correct | Nearest wrong pair errors | Twin tickets and minimum nonletters |
|---|---|---|---:|---:|---|
| 9 | EN XXVI | 6,5,S | 1027 | 498 | 1 (503), 5 (520) |
| 10 | EN XXXVIII | 5,3,D | 1027 | 502 | 3 (500), 7 (518) |
| 6 | FI XXVI | 8,3,H | 1027 | 498 | 8 (491), 12 (489) |
| 4 | FI XXXVIII | 5,3,I | 1027 | 501 | 2 (507), 11 (494) |

Ticket 4 contains sustained Finnish dialogue and the lost kantele. Ticket 6 includes Lemminkäinen's mother advising her son and a passage on hiding for years. Ticket 9 continues from a mother questioning her son to other coherent passages including instructions to frost. Ticket 10 has instructions for bathing, a journey and a plea for protection. The eight other selections retain recognizable beginnings and sometimes isolated endings. All break down into mixed punctuation and characters without sustained continuation. Wire changes on the controls ranged from 734 to 773. Every twin selected its parent's full key, demonstrating why seeing a plausible opening or matching coefficients cannot establish a reading.

The 12 searches scored 22,272 key triples and 44,544 key/language combinations in 5.350321 solver CPU seconds (0.418–0.455 per ticket), with zero caps or abstentions. Each ticket had 1,856 distinct texts, no duplicate key outputs and one best key. The 28 alternatives changing only h differ in nine cells, and all 29 heads are legal for the planted suffix. On each plant only those 29 texts are entirely FI29, and on the English plants 26 are entirely EN26. No control had any entirely FI29 candidate. All four planted keys, 4,072 suffix letters including 16 singletons and 36 initials were exact. No residual equivalence credit was needed.

The independent count and matrix replay reproduced every winner and the runner-pair score. A separate complete pair lookup with translation, physical re-emission and integer likelihood products agreed on all 12 selections. The grade includes panel hashes and error histograms. Verification from the revealed salt reproduced the input commitment, output checks and entire grade.

### Development and controls

The pair map has matrix [[1,a],[b,1+ab]] over Z/82, determinant 1, inverse [[1+ab,−a],[−b,1]]. Apply that inverse to the observed pair, then subtract the preceding **observed** pair. Clock removal uses the observed predecessor too. Four suffixes have singletons (panels 1, 2, 5, 7). The alphabet chart is the literal 82-character prefix in running.ABC. The 1,027 cells include nine heads and 1,018 suffix cells.

The two carries × all 64 settings × 6,724 pairs gave 860,672 distinct-within-table round trips. The singleton depends on a alone. Tested all 4,410,944 (a,u,v,x), using b=1 forward and 8 backward. All 6,806 predecessor/index pairs and 11,070 clock/tick inputs passed separately and jointly (918,810 checks). Inverting a 66-start cyclic walk through all 83 ranks and emitting it again passed 64 times. Wrong start, length, double, range and missing rank were rejected. A 29-text tie abstained and a 64-key duplicate chose (1,1,2). Grading rejected digest corruption, missing output, wrong key, cap and a forced readable control.

All 430,272 nonzero internal pair differences over the keys passed. If the error is (d,e), the affected plaintext changes by the inverse matrix times (d,e), the next complete pair changes by (−d,−e), then nothing. If followed instead by a singleton, it changes by −d−ae, possibly zero. This statement concerns the unclocked pair. One raw wire change can affect two successive internal ranks, hence at most three consecutive plaintext pairs and nine tetragrams.

### Follow-ups A and B

All four packets retained full support under every generating pair. Both implementations selected a unique key on each of 256 encodings, recovered all 1,018 suffix letters, and agreed with the true-suffix head oracle. Each wire admitted 64 distinct suffix packets. Each line below reuses one development text 64 times. Prefix and full columns are minima of the count outside FI29 under wrong pairs. Score lead is the smallest mean log score difference from the best wrong coefficient pair.

| Source | Sampled a,b | h true → selected | Prefix | Full | Lead |
|---|---|---|---:|---:|---:|
| EN XVII | 2,7 | S → S | 56 | 294 | 15.2994 |
| EN XXI | 3,1 | Y → E | 55 | 303 | 15.5211 |
| FI XVII | 4,4 | I → I | 53 | 298 | 15.4891 |
| FI XXI | 8,3 | U → A | 53 | 291 | 15.0652 |

All eight development twins were solved and independently rescored. They chose the parent coefficients with 444–525 minimum nonletters and had 731–762 changes to the wire. They supply no gate credit.

For a fixed suffix let w=s−br. Equality under a′,b′ is equivalent to (b′−b)r=0 and (a′−a)w=0 on every pair and (a′−a)v=0 at each tail. Equality of y forces the former, leaving w unchanged and giving the latter by equality of x. The converses follow by substitution. For each coefficient the difference must be a multiple of 82 divided by the gcd of 82 with the corresponding list. Just the first complete pair from each of the nine panels fixed both coefficients in all 256 known-suffix checks. The gcd test agreed with direct inversion with and without tails on those and 36 full-support constructed packets. In five constructions tails reduced the number of aliases, including 8 → 1. Zero internal ranks give all 64 aliases even with full support.

### Follow-ups C and I — What remains readable by accident?

Every wrong pair already fails the alphabet condition in cells 0 through 24 on all 256 wires. For the sole surviving pair, forward and reverse directed-edge depletion agreed on complete distance histograms including identity. No cap in 1,097,373 combined visits. Of 240 tiny permutation checks, 63 admitted a changed trail. The maximum alphabetic change count was zero on 219 encodings and 2–74 on 37. The maximum 74 was EN XXI at (3,1). None reaches 199. This cannot exclude partly intelligible controls.

For the four original parents, any 48-letter suffix run contains 23 complete aligned pairs. Enumerated all offsets and all 64 coefficients, accounting for the two carry edges before an interior run. Opposite traversals (65,471,542 and 72,834,686 nodes) gave identical sets of 5,330 segments. Count completions after consuming a prefix or replacing a free segment by one marked edge. The latter counts occurrences anywhere and can overcount a specified offset. Count directed trees toward the terminal times the product of (outdegree−1+terminal indicator)! over vertices, divided by parallel-edge factorials excluding the mark. Bareiss and modular determinants agree, as do 438 tiny path checks including marked loops.

For each panel sum segment counts and clip to its total. Combine independent panels by multiplying success-count polynomials, independently by first three successes, then sum over keys. Only the parent pair has nonzero three-panel bound. Count all endpoint-matched walks with ≤198 total changes, permitting edge reuse, by forward and reverse position DP and convolution. These upper bounds on distance rejection are at most 7.65×10⁻¹¹. Subtract those counts and one previous twin from the proposal denominator for a conditional upper bound. The sampling fallback was unnecessary.

| Development parent | Upper probability per accepted twin, rounded up |
|---|---:|
| EN XVII | 4.149×10⁻⁹ |
| EN XXI | 2.072×10⁻¹⁰ |
| FI XVII | 1.292×10⁻¹⁰ |
| FI XXI | 5.192×10⁻¹⁰ |

These bounds concern long uninterrupted letter runs on development only. Fluency is a separate reading judgement. The calculation does not treat the preserved openings as independent evidence.

### Follow-ups D and E — Reset and propagation

In D the scalar solver inverts each ordered trial. Its independent replay evaluates the explicit matrix on 64 trials in parallel, carrying binary counters across masks. The two histograms and maximizing or minimizing witnesses match, with direct Python witness replay. There are 1,005,572,736 comparisons. These runs score the first 96 suffix cells from reset and charge the planted key its entire full-length cost.

| Source | Starts | Longest letter prefix in pairs under a rival | Minimum invalid tetragrams | Lower lead in bits per packet | Guaranteed edits for coefficient lead |
|---|---:|---:|---:|---:|---:|
| EN XVII | 63,874 | 20 | 40 | 6,166 | 11 |
| EN XXI | 76,765 | 15 | 36 | 5,077 | 9 |
| FI XVII | 48,567 | 16 | 42 | 6,452 | 11 |
| FI XXI | 60,192 | 18 | 40 | 5,882 | 10 |

Each invalid tetragram costs >29 bits under either model. Use zero for all other rival costs and upward-rounded integer true costs, maximizing each panel independently. One wire substitution in a still well-framed input affects at most nine terms per key. All term costs are between 0 and 30 bits including the nonletter penalty. Thus fewer than lead/540 changes preserve the strict coefficient lead. This gives no guarantee on head selection or text repair.

E changes one of the first two source letters after the head. For fixed later letters the difference advances by the same invertible matrix on each pair, so it never vanishes before a tail. Both basis orbits and explicit matrix powers give orders from 5 to 120 across the keys. For a fixed difference trajectory, any base rank sequence can be realized by choice of the common later text. Minimize over all 82 base ranks at each tick for each reachable pair of preceding wire symbols. A relaxation remembering only the signed gap and unioning transitions over predecessor pairs attained the same minima in all 47,232 checks (64 keys × 2 coordinates × 41 differences up to sign × 9 lengths). Reversing the texts covers the other signs. Minima in panel order are 48,50,58,50,67,61,58,59,56 changed symbols. These equal the numbers of complete pairs, as a total bound. All nine minimizing paths re-emit correctly. They use difference 41, which is outside the source-letter difference range.

### Follow-ups F and H — Ablations and substitution distances

All 768 singleton-only omissions passed the numerical accuracy threshold with the true initial. Dropping both carry components on the four singletons gave 3–4 errors, dropping one gave 2–4. None re-encrypted correctly under W662. For omission throughout, every same-key attempt failed even on accuracy. The whole-model cross-checks each tested 256 full-support encodings × 64 trial pairs per direction. Each table entry gives minimum nonletters / minimum errors against the original text, independently minimized.

| Active components of reduced model | W662 wire → reduced | Reduced wire → W662 |
|---|---:|---:|
| Neither (W574) | 592 / 978 | 527 / 959 |
| u alone | 287 / 489 | 295 / 488 |
| v alone | 292 / 490 | 287 / 486 |

H calculates distance to an entirely letter-only decode, allowing the wire itself to change. Write X=r−a(s−br), Y=s−br. Previous u and v must be in cyclic intervals X−[0,28], Y−[0,28]. The last wire symbol is the clocked v or its successor, except for the reset. Forward minima over u followed by v split at the deletion threshold. Reverse costs attach the two observation losses before taking interval minima in the other direction. The last singleton is evaluated separately. All 96 tiny brute-force tests and 2,304 full-panel costs agreed. All 256 minimizing packets retained full support, the true keys costing zero.

| Parent | Nearest wrong a,b | Wire edits | Guaranteed nearest-coefficient radius |
|---|---|---:|---:|
| EN XVII | 5,7 | 195 | 97 |
| EN XXI | 8,1 | 236 | 117 |
| FI XVII | 8,4 | 190 | 94 |
| FI XXI | 7,3 | 194 | 96 |

The radius is floor((distance−1)/2) by triangle inequality for a separate nearest-codeword rule. G does no wire repair. These individual witnesses do not estimate a population error rate.

### Follow-ups G and J — Unknown carry at the start of natural text

If a trial has b′≠b, its second letter is y+(b−b′)r. With b′=b, the first is x+(a−a′)w. Thus only 896 projected classes (64 × 14) are needed to bound 4,032 rivals. For G, propagate (r,w) affinely on the source. The forward filter fixes one state coordinate and intersects sets for the other. The reverse filter uses the second-order recurrence from the determinant 1 and trace 2+ab, allowing arbitrary first two projected values. It reconstructs a legal state and verifies both letters before counting. A 20-pair run contains a forward 16-pair seed on the 5-grid and a reverse 15-pair seed on the 6-grid. Extend in both directions. The longest wrong but letter-only fragments matched in both searches.

| Source | Pairs | Runo, zero-based initial x index | True → trial | Incoming u,v |
|---|---:|---|---|---|
| EN XVII | 25 | 19,8090 | 5,6 → 7,6 | 36,22 |
| EN XXI | 24 | 23,2433 | 5,3 → 2,3 | 60,53 |
| FI XVII | 23 | 17,4007 | 4,7 → 5,7 | 37,46 |
| FI XXI | 23 | 23,3400 | 1,1 → 2,1 | 71,55 |

The four toy probes reached 21–26 pairs. Direct cancellation and independent forward matrix replay verified the extrema. Any 26 complete natural pairs on these sources suffice for alphabetic identification regardless of the incoming carry.

J establishes a stronger score result. For a fixed projection the homogeneous differences obey the same trace recurrence. Group all 6,724 incoming states by the first two projected differences. Every member then gives the same entire projected sequence. The transition is invertible, so starting at either end of the runo with every state covers every subwindow. Each window contains a core on the 8-grid of its assigned size. Omitted windows exceed the stated threshold because the boundary cost is nonnegative. Forward byte-vector counters and reverse bit-plane counters agreed on all 25,088 capped minima (896 × 4 × 7). Replayed 694 example paths. All 896 toy comparisons agreed, including seven classes independently checked over all carries in both parities.

On the first rail a bad adjacent boundary forces the two tetragrams ending at the next x and y. On the second rail take the next y and the following x, losing at most one term for an ending without a singleton. Each penalty costs at least 478/16 bits. For the planted text charge the 25 tetragrams involving the arbitrary opening their largest possible total cost on a trigram path, then charge each remaining natural stretch its own worst cost. Integer powers round each true term up to the nearest sixteenth of a bit. The first cost script had an incorrect stride in the forward DP, interrupted before it returned any bound. After correction both directions agree at every depth. No search data changed.

| Band | Forced penalty terms | Upper true cost, bits | Lower lead, bits |
|---|---:|---:|---:|
| EN XVII | 203 | 4612.375 | 1452.25 |
| EN XXI | 220 | 4634.4375 | 1938.0625 |
| FI XVII | 208 | 4765.5 | 1448.5 |
| FI XXI | 204 | 4813.5 | 1281 |

These are inequalities for exact conditional probabilities before dividing log scores by 1,000. They force coefficient dominance, leaving ties in the initial possible.

### Follow-up K — What the books identify

The longest identical suffix preceded by different letters is 234 letters (FI runo XX, head offsets 5255 and 3918, U and O). Grouping raw substrings and sorting suffixes agreed. At length 98 there are 10 conflicting groups, shrinking to four at length 136. All conflicts were within-band. Four initial pairs survive all lengths separately. Searching the two simultaneous disjoint schedules eliminated them in 2–3 calls per pair. All four sampled parents have one possible corpus initial. The corpus restriction would remove this ambiguity on development packets. The actual solver uses the training scores and the cipher permits all 29 choices.

### Follow-up L — Likelihood contrast with reduced masks

With a missing v the trial second letter is w+(b−b′)r. This treats W574 and the u-only decoder together. With only v the trial first letter is r−a′w when b is correct. For wrong b the second letter follows J. The corresponding 4,096 new band/class rows matched in both traversals. Replayed 1,109 witnesses. For reduced generators, disregard the first two natural pairs, track all possible incoming active values and count adjacent failures on the rest. The two programs agreed on 7,936 rows and each supplied 114 checked examples.

Why this covers every interior start even for singular updates follows from the one active state. For u alone the update is translation. For v alone it is v′=bx+(1+ab)(y+v). Write c=1+ab. Because 82 is squarefree, c²Z/82=cZ/82. A first natural pair sends any translated image of c to the same set as unrestricted v. After the second pair both previous outputs are covered. The independent model needs no incoming state. The image sizes for v were 82, 41 and 2 for 46, 16 and 2 keys respectively. Direct checks at 14,464 toy positions plus 21 brute-force incoming-state examples passed.

| Band | W662 to u only or neither | W662 to v only | W574 to W662 | u only to W662 | v only to W662 |
|---|---:|---:|---:|---:|---:|
| EN XVII | 1930 | 1452 | 1930 | 2527 | 2527 |
| EN XXI | 1848 | 2206 | 2027 | 2565 | 2027 |
| FI XVII | 2016 | 1926 | 582 | 2553 | 2314 |
| FI XXI | 1968 | 1729 | 1310 | 1729 | 2237 |

These are lower bounds in bits rounded down, under the same arbitrary 25-letter opening allowance as J. They distinguish the model classes on these development sources. They give no evidence that any of these classes generated the Eyes.

## Limits

The pass concerns synthetic natural windows, the specified clock and predecessor deletion, and a 64-pair coefficient menu. There were four fresh packets. The pair (5,3) occurred twice with different initials. The development bounds depend on the exact books, alphabet restriction and alignment. The free initial is a real cipher ambiguity even though the score picked it correctly on this draw. None of these results establishes the Eye cipher, its language or a readable Eye solution.

## Next

One separately authorized frozen Eye run, about 10–15 minutes including framing and reading. Check the freeze pins and independently reconstruct E under the queue convention. Use `running.solve(wire, running.tables_for(counts))` with `counts` from `draws.sources()`, the unchanged 180 CPU second budget and the frozen selector once. Read the full selection and replay with `replay662`. No development filters or source lookup. No such run was made here.

WORK_SUMMARY id=W662 verdict=TOOL readable=no gate=passed eye_data=no minutes=58
