# W620 — Use the Secrets Pillar as a fifteen-stop route (Codex worker, GPT-6, 2026-12-13 09:10:12–10:02:03 UTC)

## Result

None of the 60 Secrets Pillar routes gave readable English or Finnish. All nine panels re-encrypted exactly for every setting.
The printed order reached 11 consecutive letters or spaces. A one-place rotation reached 15, which 116 of 199 shuffled packets matched or beat.
Even reordering all 15 feats cannot give three panels 17 consecutive letters or spaces each under either original rule.
The run score also ties on clean planted verse. This screen closes the specified literal trial, leaving other encodings open.

## Test as fixed before running

Fixed 2026-12-13T09:11:14Z. W620 only, Batch 30 E/L, GATHER_2213 and CHECK_2213 F2213-40. They support the two repeated pairs and 15 feats. The association with an Eye key is speculative. Searches of notes/IDEAS.md and data/research-map.json for Secrets Pillar / Pillar of Secrets, EXPERIMENTALWAND, I2147-3 and ragged/15-column routes found the tally and an incomplete-rectangle suffix idea. W590 used different keys, dimensions and additive mask. No exact predecessor found.

Use W567.screen.load on data/derived/messages.json and trigrams.csv, checking corpus.triangles and rebuilding physical digits independently. Keep raw 0 and body 0 (66) intact. Ascending global body chart, W060 ALPHABET, mod 83 zero-based. E1 W1 E2 W2 E3 W3 E4 W4 E5, reset each payload. Use W372 audit_books for within-runo uppercase NFC letter streams from both K files.

GREED FRIENDSHIP FRIENDSHIP DARKCHEST CORALCHEST ENDOFEVERYTHING AVARICE SECRETFRUIT ALLESSENCES MEDITATION BURIEDEYE HOURGLASS EXPERIMENTALWAND EXPERIMENTALWAND NULLIFYINGALTAR

Use this list cyclically from index s=0..14 stepping d=+1 then −1. For each of length then A1Z26 sum as value, sort columns stably by value in the resulting list, ties left first. Fill row-major width 15 without padding, rotate each occupied column up by its own value modulo its height, read down in sorted order adding its word length at each emission. Subtract and scatter to invert. 60 settings. Independently invert and encrypt by direct cell addresses including frames. Check every ragged remainder, all ranks, marked repeated ties (also break each tie deliberately), EN/FI K plants at actual lengths, one-cell corruption against known input.

L score is longest contiguous letters (including lowercase, ÅÄÖ) or spaces inside one decoded payload. Compare maximum over all 60 with 199 N maxima, inclusive plus-one upper tail at .05 (one test). Random.Random seeded by big-endian SHA256(W620|N|i), i=0..198. Independently shuffle each original payload, rejecting adjacent equals including join to 66. Read all distinct actual packets and strongest N packet in full, ties first replicate then value, direction, start in loop order. Require strict printed (+1,0) win over all 29 other start/direction scores after maximizing over value, significant L, sustained English or Finnish clauses on two panels continuing on a third under that winning printed rule, exact replay and no similarly readable control. Otherwise NOTHING for the specified trial, failed checks UNCLEAR. No fitted keys or gate.

### Follow-up 1 — independent recount, conditional shuffle and sensitivity

Fixed 2026-12-13T09:13:00Z after reading the primary trial. Independently parse CSV, generate all N via index permutations, undo columns by queues, recount all 200 × 60 scores by regex, check literal digests. Repeat the score comparison descriptively on 999 packets holding body [0,24) fixed (tag prefix, i from zero), shuffling the remaining payload under N rejection to preserve shared openings. Read the highest control. No replacement pass rule.

Measure provenance sensitivity directly. For each language, runos 1..50 and both printed modes, use independent consecutive windows per panel from that runo, resampling to a legal wire (tags EN-len, EN-sum, FI-len, FI-sum, replicate runo number, 100000 tries per panel). Count exact winning ties at 135 and compare against a diagnostic of ordered language, number of overlapping 6-letter windows across the nine bodies present in the other 49 runos of that language, case folded, no bridging spaces, punctuation or panels. Positive if the true arm strictly wins. For the actual 60 packets report maximum such count against the full K per language and its fraction of all possible six-cell windows. This is a descriptive language check only.

### Follow-up 2 — can any ordering rescue an uninterrupted passage?

Fixed 2026-12-13T09:13:58Z. Keep all 15 printed entries with multiplicity and allow every permutation independently per panel. For length and sum separately, bound the longest possible within-panel L run under the stipulated rotations and stable ties. Also relax the rotation to an arbitrary cyclic shift per column, removing the ambiguity over what word value controls it. Test all window starts. Compute anonymous existence only, no fitted key, assignments or plaintext. Report the exact maximum where certified. A bound below k excludes a passage of k uninterrupted letters or spaces under those assumptions, with no readability inference for shorter windows.

Use subset DP processing sorted entries, respecting increasing column indices in equal-value blocks. The subset fixes the emitted length so far. Propagate bitsets of possible window starts, intersecting with allowed starts for each assignment. Independently audit extrema by a different DP or direct feasibility search at the maximum and one beyond. Exhaust tiny widths including ties, unequal heights and wraparound. Include planted full-length successes and guaranteed punctuation failures. No inferential test.

### Follow-up 1a — separate legality from language

Fixed 2026-12-13T09:15:27Z. The sensitivity arm exhausted 100000 window draws at EN length runo 1, W3. Keep it incomplete and UNKNOWN. Census all starts per required panel length in the 200 cases for legal windows, and preserve the seeded original draws up to failure for replay. For a complete language control take one uniform unconditioned window per panel (tag plain- plus original tag), then separately repair each equal wire adjacency in emission order by incrementing the corresponding source rank modulo 26 EN or 29 FI until different. Compare L ties and same leave-one-runo-out six-letter diagnostic for both. Report changed letters, no claim of natural sampling for the repair. Use independent checks for true-arm wins.

### Follow-up 3 — isolate the additive restriction

Fixed 2026-12-13T09:17:01Z. Keep row-major width 15 and the exact multiset of lengths as constant column additions. Now allow arbitrary emission order independent of the word order, arbitrary placement of the words, per-panel choices and either arbitrary column rotations or even arbitrary within-column permutations. Bound the longest clean interval as in Follow-up 2 without choosing a key. Also compute exact fewest nonletters/nonspaces, plus a lower bound allowing any length independently per cell. Compare with the printed settings. No null or significance claim, only deterministic limits. Check with exhaustive tiny instances and a second full-size algorithm. These limits test whether sorting and rotation are the only obstacles to ordinary prose.

For a proposed interval of length 15a+b, every column needs a clean cells and b columns need a+1. The required cells in each column are consecutive. The capacity of a wire segment is the longest cyclic clean run for rotations or total clean cells for free permutation. For a fixed number of tall columns receiving the extra cell, assign high-capacity segments of each height to those columns. Compute achievable counts by multiset DP for both heights and check all possible starts. Minimize total nontext by the same segmentation with additive costs. Include tie and ragged cases.

Follow-up 3 simplification before computation, 2026-12-13T09:17:53Z. For any split of b extras between heights within the available counts, put the extra tall columns last among tall columns and extra short ones first among short. Start the interval at r minus the number of extra tall columns, where r=n mod 15. It fits because it ends at 15a+r plus the extra short count (zero when a=q=floor(n/15)). Thus maximizing total extras suffices. For each segmentation, let a be minimum capacity. The exact longest run is 15a plus the number above that minimum. Maximize the pair lexicographically. At a prefix state a larger minimum dominates a smaller one even if a future smaller capacity resets both scores. For equal minimum, more extras dominates. The independent check will retain the split explicitly.

### Follow-up 4 — one shared order on three panels

Fixed 2026-12-13T09:19:29Z. An individual high ceiling could be irrelevant if the panels require different orders. Keep the two original rotation rules, allow every shared permutation of the exact 15 entries and require a common mode. Maximize the third largest within-panel L score, a necessary condition for three clean runs of a given length. Report only anonymous feasibility and bounds, never a choice of key or a decryption for any unprinted order. Prove the upper bound by incompatibility of simultaneous windows using subset states with individual suffix feasibility. Cross-check with the opposite direction and direct tiny enumeration. Cap each directional scan at 500 million visited search nodes per mode and k. Any incomplete decision is UNKNOWN. No new statistical claim.

### Follow-up 5 — ordinary punctuation and alternative meanings of value

Fixed 2026-12-13T09:21:38Z. Keep the 15 feats and modulo-83 word-length shifts. A clause could be interrupted by ordinary punctuation. In addition to L, permit period, comma, colon, semicolon, exclamation, question mark, hyphen, both straight quote marks and parentheses. No deletion. Derive the exact three-panel ceiling of Follow-up 4 for this repertoire. Include all four pairings of length/sum sorting with length/sum rotation for both repertoires, preserving stability by the sorting metric alone. This is a feasibility bound only. Do not recover keys, read unlisted settings as candidate decryptions or change the L grade. Use the same directional caps. Independently validate threshold and threshold+1 without the suffix search by intersecting sets of possible window triples through equal-sort groups. If a direction is capped, report the unresolved range. Also give exact minimum out-of-repertoire count over nine panels for a shared order for each sorting rule, independent of rotations. Cross-check through the dual tall-subset formulation. Check on tiny keys, with tied sort and unequal rotation values.

### Follow-up 6 — calibrate provenance under passage damage

Fixed 2026-12-13T09:26:40Z. E3 has 135 payload cells, nine complete rows. For a fixed sorting metric every permutation yields exactly the same emission shifts on E3, because equal sort values here have equal length. An all-letter E3 plant therefore forces at least a 30-way L tie at the maximum regardless of the other panels. Test whether a strict printed win is a useful diagnostic on partial passages. For each of the 200 original language/mode/runo combinations draw independent K windows per panel, tags damage-LANG-mode and replicate runo, then independent uniform priorities per cell and uniform marks from the W060 non-L ranks in panel order (priority then mark per cell). At fractions .02, .05, .10, .20, .40, replace cells below that priority threshold by the mark. Remove wire doubles by advancing the offending source in its own set (EN26 or FI29 or marks) cyclically by one. Verify status masks unchanged and wire legal. Report strict printed L wins (both printed metrics allowed), true arm L wins, and true-arm six-letter wins as in 1a, plus any per-arm aliasing. Independently recount the winners. Descriptive only, no tuning of Eye grade.

### Follow-up 7 — exact damaged-passage check

Fixed 2026-12-13T09:29:16Z. Keep the 60 literal outputs only. A scattered error breaks a clean run. For each panel, rule and language, find the maximum number of matching positions between any 24- or 40-cell window and any same-length window in K (case fold the output, no deletion, alphabetic K streams within each runo). Include all 50 runos for each language. Record global and shared-rule third-panel maxima, no fitted keys, no selected crib. A value below 18/24 or 30/40 excludes a passage at 75% identity at that length under these assumptions. Exact comparison only, no significance or positive grade. Verify by two independent exhaustive methods, including synthetic hits at first and last starts, substitution and seam traps. No bridging runos or panels.

### Follow-up 8 — complete the feasible part of the natural control

Fixed 2026-12-13T09:31:29Z. Keep the original cap recorded. From the exact census, for every fully eligible mode/language/runo use the original RNG and choose the first legal draw per panel with the original 100000-draw cap. Use a precomputed set of legal starts from direct early rejection and replay all accepted wires. Also draw 24 packets per language and mode by sampling uniformly among all legal starts across runos separately for each panel. Use tags pool-LANG-mode and zero-based replicate, candidates ordered by runo then start. No passage crosses a runo. Exclude all source runos used in a packet from its six-letter dictionary. Record eligibility, original cap outcomes, draw counts, score ties and diagnostic accuracy, independently recheck all winners. Pure calibration, no credit against the capped test.

Correction 2026-12-13T09:33:10Z. The independent C++ census caught an initialization error in the first Python legality count. It used one bit per start for the initial mask but one byte per start for the comparisons, so only the first eighth could survive. Discard those eligibility counts. The unconditioned and repaired draws never used them. Both downstream audits stopped at the mismatch before reporting results. Recompute with one high bit per byte, check the old counts against exactly the truncated ranges, verify all other plant outputs unchanged, and require equality to direct enumeration for all 1800 counts before interpretation. No change to tests, thresholds, or actual outputs.

### Follow-up 9 — exact rank among reorderings

Fixed 2026-12-13T09:35:54Z. Quantify whether the printed score is exceptional among all orders of the same entries, beyond the cyclic controls. Count the exact number of orders with menu maximum over panels at least k, separately per original sorting rule and k=11,12 (ties or strictly better than the best printed 11), plus length k=9,10 for its own printed score. Weigh distinct physical assignments equally, quotient directions/starts that represent the same assignment. Use the fixed coupled rotations. No alternate key, text, or optimization. The larger marginal fraction is a lower bound for beating the printed score when the two metrics are maximized on each single common order. Give bounds, no independence assumption or replacement significance criterion.

Partition by the set of physical columns occupied by the first sorted entries. Within each partition the wire cut on every panel is fixed. Count pairs whose two halves permit a common start in any panel, enforcing split ties. Use inverted bitsets and audit with direct Cartesian counting on small widths and sampled full-size partitions, plus a separate count implementation if practical. Cap each run at 1200 seconds for this extra diagnostic, partial totals UNKNOWN. No effect on the verdict.

### Follow-up 10 — joint order rank without assuming independence

Fixed 2026-12-13T09:39:17Z. Strengthen the two marginal bounds to the exact fraction of distinct word lists that tie or beat 11 after maximizing over the two metrics on the same list. The first eight sum-sorted words are exactly the first nine length-sorted words except HOURGLASS. Partition by their eight physical columns. For each of the seven possible HOURGLASS columns, cross-index the two length-sorted halves, respecting stable physical order, and OR the resulting pair indicators with the sum indicators before counting. Check both marginal counts exactly against Follow-up 9 and directly test 12 seeded full partitions at each threshold. Use both k=11 and 12. Cap 1200 seconds per count, incomplete estimates UNKNOWN. No new settings or statistical decision.

The first Follow-up 9 Cartesian audit stopped on a mismatch. Its test for a nonletter omitted the wrap from rank 0 minus 16 to 67. Include that residue and rerun all partitions from the beginning. The main implementation already used full modular arithmetic.

## What was run

From the repository root, `sh scripts/work/W620/reproduce.sh` builds the small C++17 helpers with the installed clang++ and runs Python 3 with bytecode disabled. This collects the commands run individually during development. The shell version runs serially. At most two heavy processes ran together. No package install. Test scripts, compact JSON and disposable files are confined respectively to `scripts/work/W620/`, `results/work/W620/` and `generated/work_W620/`. The summary gives hashes and byte counts of the reading sheets. The correction receipt pins the superseded census, which can be checked from the truncated start ranges without keeping the invalid file.

| Scripts under the item directory | Work and measured elapsed seconds |
|---|---|
| pillar.py, check.py | Literal trial and 199 N, 12.83 s including controls. CSV and queue replay, prefix control and primary score-array comparison, 60.25 s. |
| plants.py, census.cpp, audit_plants.py, check_correction.py, natural.py | Corrected eligibility and plaintext controls 50.49 s, independent replay 36.89 s, eligible cases and pooled cases 47.99 s. Rejected census 945.30 s. |
| damage.py, count6.cpp, audit_damage.py | 1,000 packets 73.51 s, all score pairs independently checked 7.58 s. |
| verse.py, diagonals.cpp, sparse.cpp | Full K window comparisons 21.32 s and 17.23 s. |
| bounds.py, verify_bounds.py, reverse.cpp | All-order single-panel ceilings 159.68 s, reverse audit 15.10 s. |
| free.py, split.py, split.cpp | Free segmentation 3.25 s, independent split checks 1.63 s. |
| joint.py, joint.cpp, prose.py, groups.py, groups.cpp, shared.py | Three-panel L decision 5.96 s. Eight repertoire/sort/rotation combinations 29.18 s, independent group DP 25.89 s. Joint out-of-set minima 20.28 s. |
| rank.py, rank.cpp, rank_replay.py, rank_replay.cpp, coincident.py, coincident.cpp | Order counts and checks below. |
| report.py | Cross-file checks and compact summary. |

Times are per successful stage unless labeled, from monotonic timers. They overlap and exclude build and reading time. The primary protocol used no language score to choose keys. For controls all replicate tags use the same SHA256 seed construction as N. Additional tiny-test tags are small, segment, joint, min, prose, verse and rank, indices from 0. No fitted recovery, gate, solver tuning or source collection.

## Results

### Literal trial and reading

The two printed maxima were **9** for length (`kUZbHAT l`, W3 payload [12,21)) and **11** for sum (`eQÖSATEJUQj`, W1 [40,51)). Maximizing over the two rules, six start/direction settings scored higher than the printed one and nine others tied it. The best setting was length, forward, s=1. Its W4 [42,57) was `PfmadlQGIÅMEHSÖ`. The best sum setting was reverse s=8, W2 [43,57), `QcHUjIoDDeÄÖ A`.

I read all 60 distinct actual nine-panel outputs and both highest controls in full. They mix letters with digits and punctuation throughout. No sustained English or Finnish clauses. The 60 packets all had distinct digests. The 60 position-and-addition plans were distinct even on each individual panel. Each of the 540 actual inversions agreed with the independent address computation and re-encrypted exactly, including the retained frame. The wire-side address for row r in column j is the total height of all smaller (value, j) pairs plus (r − value) modulo the column height. This replay never constructs rotated lists. The third implementation undoes the rotations with queues.

| Comparison | At least 15 | Inclusive tail | Highest control |
|---|---:|---:|---|
| N, full 60-setting maximum | 116/199 | 117/200 = .585 | 21, replicate 120, length forward 8, E2, `dBKkGdlKcCkÄPUiNÄViBj` |
| Hold first 24 body cells, descriptive | 636/999 | 637/1000 = .637 | 22, replicate 108, sum reverse 11, W3, `bUdAKCIcjM JIkÖGgYXoTA` |

The first row is the only formal test. The second cannot rescue a miss. All 12,000 primary packet-setting scores agreed between byte masks and a regex on rendered text. The 1,018 payload cells per packet exclude nine body heads. Controls passed 8,100 length/plan checks (1–135), 4,980 constant-rank trials, 1,080 separate deliberate tie reversals detected, 1,080 K panel round trips and 122,160 single-emission changes. Each change moved exactly the predicted cell by one modulo 83. See trial.json and checks.json.

### Follow-ups 1, 1a, 6 and 8 — why a printed win is hard to interpret

For E3, every column has height nine. In a fixed sorting mode the sorted sequence of additions is identical for all orders. Any inverse in that mode therefore just permutes the plant's E3 characters. On an E3 made entirely of letters or spaces the largest possible L score is 135 for **at least 30 settings**. Thus even a perfect printed plant cannot win strictly. The other metric often ties too.

| Language, mode | Legal windows over nine lengths | Runos eligible out of 50 | True six-letter wins among eligible | Pooled wins |
|---|---:|---:|---:|---:|
| EN length | 6,970 | 34 | 34 | 24/24 |
| EN sum | 7,584 | 38 | 38 | 24/24 |
| FI length | 2,131 | 9 | 9 | 24/24 |
| FI sum | 2,429 | 13 | 13 | 24/24 |

Both eligibility implementations agreed at all 1,800 counts, covering 10,358,864 EN and 8,012,546 FI start trials across panels and modes. The original EN length runo 1 had 15, 10, 2, 11, 1, **0**, 1, 0, 4 legal starts. Its first five panels accepted after 51, 68, 1,787, 575 and 17,718 draws, then W3 capped. The exact zero explains that cap. The prescribed complete 200-case rejection test remains incomplete. All 94 eligible combinations succeeded within the original cap, maximum 42,489 draws on one panel. The separate 96 pooled packets held out every contributing runo from the diagnostic. These tests are conditional on finding legal starts.

Each of the unconditioned and repaired series had 199/200 packets tying all 60 arms at 135 and one tying 30. The original six-letter diagnostic nevertheless selected the exact printed metric, direction and start in all 200 of each series. Repair changed 6,240 EN and 7,178 FI characters across 100 packets per language. The corrected census left these draws, counts and actual scores unchanged. See plants.json, correction.json and natural.json.

| Fraction replaced with marks | Strict printed L wins | Strict true-arm L wins | Tied L maxima | Strict true-arm six-letter wins |
|---|---:|---:|---:|---:|
| .02 | 4 | 3 | 150 | 200 |
| .05 | 5 | 3 | 96 | 200 |
| .10 | 10 | 7 | 48 | 200 |
| .20 | 2 | 1 | 67 | 200 |
| .40 | 7 | 4 | 67 | 200 |

Each row uses the same 200 sources and nested masks, so the 1,000 trials are dependent. Printed L wins allow either printed metric to win over every nonprinted order. Only 28/1,000 did. The six-letter score won even at .40 damage, minimum margin four. A separate rolling base-32 index and queue inversion reproduced all 60,000 paired scores. This is a within-book language control. It does not validate the diagnostic on unrelated prose. On the actual menu, at most **one** of 973 possible six-cell windows matched EN and zero matched FI. Neither printed output had a match. See damage.json. No secondary p-value or change to the original decision.

### Follow-up 7 — approximate source matches

Across the 60 supplied settings the scans covered 50,097,659,700 pairs of 24-cell windows and 41,138,358,900 pairs of 40-cell windows. The third column below permits a different location on each of three panels but requires one setting. The final column further restricts it to the printed order.

| Source and length | Best single panel | Best third panel | Printed third panel |
|---|---:|---:|---:|
| EN 24 | 9 | 8 | 7 |
| FI 24 | 10 | 8 | 7 |
| EN 40 | 11 | 9 | 9 |
| FI 40 | 10 | 9 | 9 |

One implementation maintains sliding sums on 16 simultaneous alignments and masks every invalid runo start. The other visits only equal letters, tracks their last 40 offsets on each diagonal and checks whether the overlap can hold a complete window. Any shorter suffix of hits can be extended to a legal window on that diagonal without losing hits. The methods agree on all 2,160 maxima. Twelve small books per method passed direct exhaustive comparison including first and last starts, 25% corruption and a false section join. No 75% match. See verse.json.

### Follow-up 10 independent check

Fixed 2026-12-13T09:43:15Z. Check the joint intersection by counting from length classes instead. Partition at nine length slots, distinguish the hourglass position within the three 9s, and test the sum criterion only for completions passing the length criterion. Recount each marginal from Follow-up 9 as an external check on denominators. A 1200-second cap per threshold applies to this extra verification. Keep the 12 direct partitions even on a full replay.

### Follow-ups 2–5 — exact limits on arbitrary reorderings

These are feasibility computations on character classes. No traceback, key selection or language fit. The same 15 entries admit 15!/(2! 2!) = 326,918,592,000 distinct word lists. Under length alone these collapse to 15!/(3! 4! 2! 2! 2!) = 1,135,134,000 distinct length lists. Equal sums in this list only occur on identical words.

For sorted entry t and already used physical columns S, the next wire offset in a panel of length n=15q+r is tq plus the number of columns in S below r. For each column j intersect the bitset of still possible window starts with those whose required rows map to letter/space cells of this segment. An arbitrary rotation takes the union over rotations **before** intersecting with other columns. Equal weights must use increasing j, so retain the previous column within a tie. Union over assignments with the same state. At the full set a nonempty result is necessary and sufficient. The opposite traversal removes whole tie groups from the wire end and agrees on all 72 sets of starts at the reported maxima and one higher. The tiny exhaustive test covered 876 window lengths across 24 packets and four cases, plus planted full-length and all-punctuation checks.

| Panel | n | Length | Sum | Length, free rotation | Sum, free rotation | Free order and rotation | Free order and row permutation | Minimum outside L, free order |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E1 | 97 | 14 | 14 | 28 | 28 | 42 | 57 | 33 |
| W1 | 101 | 14 | 20 | 29 | 29 | 43 | 58 | 36 |
| E2 | 116 | 14 | 20 | 41 | 41 | 44 | 69 | 44 |
| W2 | 100 | 17 | 23 | 39 | 40 | 41 | 56 | 41 |
| E3 | 135 | 13 | 12 | 29 | 29 | 29 | 59 | 55 |
| W3 | 122 | 20 | 20 | 29 | 29 | 42 | 70 | 45 |
| E4 | 117 | 13 | 13 | 28 | 28 | 41 | 57 | 52 |
| W4 | 118 | 23 | 23 | 29 | 29 | 43 | 44 | 44 |
| E5 | 112 | 19 | 18 | 29 | 29 | 29 | 44 | 45 |

The six run columns are independent per-panel optima. In the last three columns even the order of emitted segments is unconstrained. Each word length is still used for exactly one column. The multiset recurrence and independent distinguished-entry subset computation with separate tall and short counts agree at both thresholds on each panel. The latter enumerates the split required by every window start. All 24 tiny segment enumerations agree. At least **395/1,018** positions remain outside L even with free order. Allowing any of the seven shifts separately at each cell still forces 347 outside L. See bounds.json (length fixed/free, sum fixed/free) and free.json.

For one **common** order, a separate per-panel existence test would allow mutually incompatible choices. Instead, carry all nine start sets through each joint transition, pruning when fewer than three panels have any continuation. Suffix feasibility is a necessary filter. When sorting by length and rotating by sum, it can reuse tied rotations in the filter only. The final traversal spends each entry exactly once. Left and right traversals agreed. An independent algorithm processes an entire tie block at a time, retaining unions of Cartesian products of possible starts over triples. It checks both the maximum and its successor. At group boundaries the remaining state needs only the physical subset. Projecting each partial product onto the individually feasible starts for that subset is safe, since any joint completion must be feasible on each of its panels. See joint.json, prose.json and groups.json. The latter contains exact individual start counts, including the mixed case where prose.json records relaxed counts.

| Sort | Rotation | Maximum third panel, L | Maximum third panel, L plus common punctuation |
|---|---|---:|---:|
| Length | Length | 16 | 21 |
| Sum | Sum | 16 | 23 |
| Length | Sum | 17 | 24 |
| Sum | Length | 16 | 22 |

The largest directional search visited 1,332,200 nodes. The independent computation retained at most 715,139 products cumulatively per decision, under its four-million limit. Both algorithms completed. Small exhaustive tests include 24 ordinary and 24 mixed key sets. Thus three 17-cell letter/space passages cannot coexist for the two original rules even if the 15 feats are entirely reordered. The 16-cell ceiling is a statement about allowed characters only.

| Sort | Printed outside L | Minimum shared outside L | Printed outside expanded set | Minimum shared outside expanded set |
|---|---:|---:|---:|---:|
| Length | 460 | 458 | 336 | 328 |
| Sum | 459 | 457 | 334 | 326 |

These minimum totals are independent of within-column permutations. One recurrence minimizes additive costs over physical subsets. Its dual uses a nested chain of emission-slot sets assigned to the first r physical columns, one set per distinct remainder. These must be prefixes within every equal-sort group. Conversely any such chain is realizable by taking successive set differences in emission order, then appending unused slots. The two methods and 24 tiny exhaustive controls agree. With common punctuation and sum sorting the nine separate minima sum to 321, so enforcing one order costs at least five more positions. See shared.json.

### Follow-ups 9 and 10 — exact provenance comparison

For a fixed cut between unequal sorted weights, condition on which physical columns fall in the first part. This determines the wire boundary on every panel, so the two sides can be enumerated independently. Each side gives a set of (panel, window start) pairs where all cells on that side pass L. A pair of halves passes exactly when the two sets intersect. An inverted index records which halves permit each start. Bitwise union gives a count without double counting multiple passing windows. The length calculation splits at 9 and the sum calculation at 7. A second implementation dilates the nonletter masks, counts the full length Cartesian products directly, and splits the sum case at 8. Both agree on every count. Checks include 24 tiny enumerations and 12 directly counted partitions per threshold/mode using tags rank-lenK or rank-sumK with K the decimal threshold. Runtime 237.82 and 344.03 s respectively. See rank.json and rank_replay.json.

| Sort | Threshold | At least threshold | Fraction |
|---|---:|---:|---:|
| Length | 9 | 924,408,390 | .81436 |
| Length | 10 | 641,468,424 | .56510 |
| Length | 11 | 387,805,214 | .34164 |
| Length | 12 | 226,248,149 | .19931 |
| Sum | 11 | 92,693,664,628 | .28354 |
| Sum | 12 | 46,575,310,602 | .14247 |

Length uses the length-list denominator, sum uses the word-list denominator. Each length list has exactly 288 word-list preimages. These are ranks in a specified finite set, with no assertion that a puzzle designer selected a uniformly random order.

For the **joint** score, a single permutation must determine both sides. In sum order the first eight entries are GREED, AVARICE, DARKCHEST, BURIEDEYE, CORALCHEST, FRIENDSHIP twice and MEDITATION. Adding HOURGLASS gives the first nine entries by length. For each of 6,435 eight-column subsets, group the 2,520 possible suffix assignments by HOURGLASS site. A length prefix is constant under exchange of the first two 9-letter words and all arrangements of the four 10-letter words in the sum prefix. This lets one index its passing suffixes once for each class. Retain the same suffix numbering when evaluating each of the 20,160 sum prefixes. Count the union over modes by subtracting the intersection.

| Threshold | Length passes in word lists | Sum passes | Both | Either |
|---|---:|---:|---:|---:|
| ≥11 | 111,687,901,632 | 92,693,664,628 | 33,040,804,431 | 171,340,761,829 |
| ≥12 | 65,159,466,912 | 46,575,310,602 | 10,034,859,839 | 101,699,917,675 |

Thus **31.11% beat the printed score**, 21.30% tie and 47.59% score below. Both marginals match the separate counts. The index relations were checked on 4,096 seeded word orders (intersection, indices 0–4095) and the pair intersections counted directly on 12 of the 6,435 partitions per threshold (together, replicate k). This took 458.13 s. See coincident.json. The separate replay starts from 5,005 nine-column subsets in length order, expands each admitted length prefix using its three possible HOURGLASS choices, the remaining two 9s and 12 arrangements of the 10s, and intersects only with qualifying length suffixes. Each length suffix has four distinct word expansions. This checks the 72 × 4 multiplicity from the other direction.

The independent intersection.cpp / intersection.py replay agreed on both intersections and both length marginals in 1,026.19 s total (605.54 s for ≥11 and 420.64 s for ≥12). See intersection.json. The final cross-file check gives 155,577,830,171 below, 69,640,844,154 tied and 101,699,917,675 above. These compare a fixed order scored under two metrics against other orders scored the same way. They do not compare a maximum over 60 settings to single-order scores.

## Limits

The **NOTHING** verdict rests on reading the literal outputs, the failed printed-order prediction and the failed primary shuffle comparison. A high run score is neither necessary for selecting the right order on natural text nor sufficient for language. The low power shown by the plants makes the statistical miss weak evidence on its own. The conditional null preserves shared openings but need not preserve later repeats. The diagnostic K results apply only to the specified two books, uppercase alphabetic spelling and contiguous alignments. No conclusion about translations, gaps or other prose follows from the window bounds.

The exact order counts and ceilings apply only to the stated alphabet, frame, column geometry and word-length additions. Reordering cannot remove the large number of nontext characters, but other additions, other alphabets, nonliteral uses of the feats and other ciphers remain open. No part of the arbitrary-order calculations recovered a key or claimed readable text. No owner gate was run. The capped sampling arm was a supplemental positive control. Its failure did not leave any primary setting, null packet or exact bound untested.

The item ends here because all 60 literal settings were read and verified, both repeated ties were planted, every order was covered in the provenance count, and the more permissive order, rotation, punctuation and damaged-source checks are complete. Further key spellings or a new arithmetic rule would change the question.

## Next

No further trial of this printed route recommended. The reusable finding is that a full rectangular panel can force a tie even when the planted verse is recovered perfectly. Check that property before using longest-run scores to identify an order in another route test.

WORK_SUMMARY id=W620 verdict=NOTHING readable=no gate=none eye_data=yes minutes=52
