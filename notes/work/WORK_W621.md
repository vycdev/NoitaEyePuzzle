# W621 — Link the wound and childbirth lock formulas (Codex worker, GPT-6, 2026-12-13T09:17:54Z–2026-12-13T09:57:57Z UTC)

## Result

Neither Finnish lock formula fits a complete Eye window in letters or word-internal pairs.
The joint search found **zero matches in 981,472 placements** across distinct panels.
In each tokenization just three required equalities outside the lock words contradict every placement.
Allowing gaps inside words produces scattered matches about as readily in shuffled controls.
This closes the stated shared-sign reading of the printed couplets. The cipher and source remain unknown.

## Test as fixed before running

Recorded 2026-12-13T09:18:37Z (clock check before writing). W621 only. Batch 30 E, C and Finnish K. G2253 F2253-10 supplies the link, CHECK_2253 corrects the ending. W120 tested syllables at endpoints for runos I and L. Searches for LUJA LUKKO, LUKOT LUOJAN, TUOTAISIHIN, childbirth and Kalevala lock/chest links in notes/IDEAS.md and data/research-map.json found no same test. Use W372 Finnish verse boundaries and verify one-based file lines 2989–90 and 20520–21 in data/reference_texts/kalevala_finnish_pg7000.txt.

- A (VIII) JOISTA SALPA SAATAISIHIN / LUJA LUKKO TUOTAISIHIN
- B (XLV) LUKOT LUOJAN LONKAHUTA / TAKASALVAT POIKKI TAITA
- Strip nonletters after NFC uppercase. Emit either letters or consecutive left-aligned two-letter tokens within words with odd final letter as ordinary singleton. Flag even copies of identical runs across word and line boundaries, reset at couplet. Require one equality partition over A then B. Count B positions with an identical flagged token anywhere in A. For the four-position threshold require a witness outside LUKKO and target outside LUKOT, excluding both inflected words entirely. Also report reverse transfers and raw transfers.
- Rebuild physical triangles, reconcile JSON, corpus.py and CSV per E. Scan every ordered pair of distinct panels at independent fully contained payload offsets, zero-based after raw indices 0 and 1. Compare first-occurrence codes and explicit equality/inequality constraints. Report longest prefixes in both reading orders and coordinates (representative plus tie counts). Verify cross transfers separately. Anonymous compatibility only, no fitted recovery.
- Per arm 24 legal injected pairs at first, interior and last offsets and 24 forced cross errors, preserving local patterns. Failure of validation or incomplete search means UNCLEAR. Zero full matches closes just these printed forms. Count all linked hits across both arms. Inclusive plus-one upper tails against 999 N (within-panel uniform permutations rejecting adjacent repeats including head) and 999 consistent within-word letter scrambles, rebuilding both arms each time. Use SHA256(W621|arm|replicate) big-endian, replicas 1..999. Both tails must pass Holm .05 across the two comparisons for a lead. Zero observed gives both tails one by definition. No readable text or gate credit follows from matching.

### Follow-up 1 — isolate the link (09:20:19 UTC)

Independently retokenize, read the CSV, compare prefixes for both orders over every ordered pair by pair constraints, cross-check with the main local histograms. Even if local contradictions are ignored, count all cross-equality demands and the subset outside both lock words. For each distinct-panel window pair, count fulfilled demands in both sets by literal edges and by label intersections. Test whether any pair retains every required equality even with inequalities dropped. Also test every cross inequality separately as a conjunction with those equalities. Check intact plants and break one transferred class. These are deterministic necessary conditions only. No credit for partial overlaps.

### Follow-up 2 — free word segmentation (09:20:19 UTC)

Allow every within-word tiling by singletons and adjacent ordered pairs, chosen independently at each occurrence, with the original continuous double flags. Require the exact joint equality partition, four outside predictions and the same placement rules, no fitted decoding. Exhaust via prefix pruning, independently check local survivors by a different representation and joint counts by direct replay where possible. Count full local and linked matches, with letter and left-paired lengths as endpoints of the token-count range. Use injected random tilings and tiny brute force. Zero excludes even this enlargement, survivors are descriptive compatibility only. No statistical promotion. If survivors exist distinguish those actually reusing a token between LUKKO and LUKOT.

### Follow-up 3 — line breaks with unknown space (09:22:16 UTC)

Test whether an omitted gap between the two lines explains the failure. Within each panel retain line order and require both lines whole, with any nonnegative number of intervening payload signs. Those signs are unconstrained. Keep flags continuous in the printed text and the two panels distinct. Test both original arms and the free within-word tilings. Compare all compatible local placements across panels, requiring one exact partition, then four outside transfers, then also a shared lock-word token. Count gap-zero separately for independent replay of Follow-up 2. Verify by a line-wise join and a sequential scan. Plant both intervening and zero-gap examples. A failure at an earlier stage is sufficient to stop that branch. Only exact absence has exclusion force, no inference from flexible hits.

### Follow-up 4 — arbitrary intervening signs (09:24:23 UTC)

Return to the two requested tokenizations. Permit unconstrained skipped signs between words, then between any tokens, preserving order in each of two distinct panels. Ignore token inequalities and singleton identities. Every repeated class must still occupy identical signs across both texts, with room for every other position. This relaxation contains all bijective placements. Test existence on all 72 assignments per arm by joining feasible occurrence lists with monotone skip offsets independently in each panel. Replay with a second method and check tiny exhaustive instances and 24 positive controls per arm. Zero relaxed survivors excludes the corresponding insertion model. If the arbitrary-skip test fails to reject, test the stricter word gaps separately. No statistical credit. Look for a small subset of classes certifying any impossibility.

### Follow-up 5 — exact insertion boundary (09:26:26 UTC)

For the 20 remaining ordered panel pairs in the left-paired arm, restore every inequality including singletons. Determine existence of a pair of increasing subsequences with the exact joint pattern. If possible minimize the maximum number of skipped signs in any one internal gap, ignoring unused panel prefixes and suffixes. Keep all four outside demands as before (seven available). Check positive coordinates directly against pair constraints. Independently audit rejections and the global lower bound. Tiny exhaustive subsequences and 24 positive controls. No claim of evidence from scattered hits, no extension to a decoder. Report panel-pair counts, optimal gap if finite, and the number of skipped interior signs on a representative witness.

### Follow-up 6 — calibrate scattered compatibility (09:29:26 UTC)

The observed minimum largest gap is eight. As a descriptive check only, count how often that minimum is ≤8 in the entire two-tokenization, 72-assignment menu, maintaining four outside transfers. For each of the same 999 N and 999 consistent word scrambles, test exact existence at eight. This is equivalent to recomputing the lower tail of the minimum over the whole search, so short-circuiting after the first success is exact. Add a third 999-control experiment permuting the five nonlock words in each spell independently, keeping the lock word at its own position and rebuilding flags. This preserves most of the token reuse that letter scrambles can destroy. Seed arm order, shuffle A then B in file order. Verify a sample with a separate occurrence search. No SIGNAL from retrospective scattered matches regardless of tails.

### Follow-up 7 — robustness to errors (09:31:05 UTC)

Return to fixed contiguous placements. Ignore any subset of individual sites after tokenization without changing alignment or flags. Find the exact fewest erasures needed for a consistent joint partition across both windows, separately requiring (i) no transfer quota, (ii) at least four distinct B positions outside LUKOT still predicted by surviving A sites outside LUKKO, (iii) additionally at least one surviving common token between the two lock words. For each placement the largest consistent subset is a maximum weight matching between equality classes and observed sign classes, weighted by cell multiplicity. For extra constraints branch over minimal sets of supporting shared edges, then check residual maximum weight. Retain anonymous masks and verify the lower bounds by dual certificates and quota feasibility independently by direct edge sets. Cross-check tiny cases by exhaustive subsets. A large minimum quantifies robustness only. No ranking or inference from a partially masked text.

### Follow-up 8 — abbreviations that preserve the lock words

At 09:35:01 UTC, before running, fix three nested abbreviations for each original tokenization. Retain LUKKO and LUKOT in full, in order. Allow (1) any contiguous crop by tokens, (2) arbitrary deletion of whole nonlock words, (3) arbitrary omission of nonlock tokens, with flags computed before omission. The two retained subsequences must occupy contiguous windows in distinct panels. Count only if every equality and inequality holds jointly, at least one actual transfer between lock words holds, and four distinct surviving B sites outside LUKOT are predicted by surviving A sites outside LUKKO. Determine exact smallest total omitted token count, or impossibility, over each menu. Use direct finite enumeration for the word and crop menus. For arbitrary omission anchor the lock windows and exhaust supporting transferred classes with their possible compressed offsets, then fill remaining sites exactly. Independently verify impossibility or minimality and check planted shortened forms. Descriptive only.

### Follow-up 9 — which shared classes actually agree? (09:39:08 UTC)

Keep the locally exact free tilings and line-gap results from Follow-ups 2–3. Test the strongest counterargument that only some classes retain their names across panels. Permit arbitrary differences between panels except at explicitly counted transfers. For each distinct-panel pair count B positions outside LUKOT that have a same-token, same-sign witness outside LUKKO. Separate any shared lock-word token with the same sign from exact spelling of the full LUK prefix (all three letters in identical complete tokens, no token straddling K and the next letter, and each aligned sign equal). Report maxima, quota counts and ties, separately at gap zero and allowing any line gap. Count also pairs with every shared token transferred, ignoring collisions between different tokens across panels. Verify by direct comparisons and a second enumeration of equal pairs. Use artificial positive and negative cross transfers. No statistical claim, shared classes selected after seeing the pair do not constitute withheld predictions.

### Follow-up 10 — minimal contradictions (09:40:56 UTC)

Find the minimum number of required equalities sufficient to reject every placement, with no inequalities. Do so locally for A and B, and separately for the joint test using only cross edges outside both lock words, insisting on distinct source and target indices and distinct token types there. Use all full-window starts. Exhaust smaller subsets and give a shortest witness with counts after deleting each requirement, verifying by a direct scan and postings. Also test those same witnesses on shortened windows covering just their endpoint ranges to see whether the contradiction depends on the panel edges. These are deterministic certificates, with no inference based on selecting the shortest.

### Follow-up 11 — unresolved word boundaries

At 09:43:02 UTC fix a final segmentation extension. At each word boundary independently allow an adjacent pair spanning it, ordinary separate tokens, or one ignored panel sign between words. Use every single/pair tiling, continuous flags on the emitted token sequence (the ignored sign is outside it), and no other omissions or insertions. Both printed strings remain complete. This tests whether enforcing word edges or stripping all separators created the failure. Require the exact joint partition on the retained signs. Any token touching either lock word is ineligible for outside counts in that phrase. Report joint matches before and after the four-position threshold. Separate the margins of no skipped signs and no crossing pairs. Reconcile local placements by sequential DFS and bitsets of equality offsets, cross-panel matches by mismatch postings and a distinct join. Verify gap-free within-word counts against Follow-up 2, include 24 synthetic placements mixing crossings and spacers and reversed transfer errors. Only zero excludes the extension. No inference from compatibility.

### Follow-up 6 audit — verify every control decision (09:49:24 UTC)

Independently verify the 2,997 gap-eight decisions by enumerating placements of repeated classes and filling remaining slots by ordered paths with collision branching. For any positive, test the exact panel and arm recorded. For any negative, test every eligible arm and ordered panel pair. Rebuild the text and shuffled inputs and check the outside quota. No threshold change or additional inferential comparison.

## What was run

Run `python3 -B scripts/work/W621/verify.py` from the repository root for the small receipt and certificate checks, or `sh scripts/work/W621/reproduce.sh` to build and run the complete sequence. Python 3.9.6 standard library and local clang++ with C++17 and -O3. All named programs below are under `scripts/work/W621/` unless stated. Receipts are in [results/work/W621](../../results/work/W621/). Temporary binaries were built under `generated/work_W621/` and removed after checking. Times are elapsed program seconds, including controls where applicable. Some programs overlapped.

| Step | Programs | Seconds |
|---|---|---:|
| Fixed C | link.py, reusing W615/crib.py physical reader, first-occurrence codes and conflict check | 15.30 |
| Independent CSV scan and transfer edges | replay.py | 35.00 |
| Free word tilings, then line gaps | tile.py, lines.py with lines.cpp, check_lines.py with cross.cpp | 4.92, 33.95, 12.60 |
| Arbitrary insertions, then exact gap bound | skip.py, exact.py, audit_skip.py and bisect_gap.py with audit_skip.cpp | 22.07, 16.28, 1.07, 3.02 |
| Scattered N, letter scramble, nonlock word order | null.py with null.cpp, check_null.py for replicate 1 of each | 263.53, 32.31, 224.89, 14.99 |
| Erasures and shortened forms | masks.py, shorten.py, short_check.py with masks.cpp and short_check.cpp | 43.34, 64.81, 11.33 |
| Partial sharing and certificates | transfer.py with transfer.cpp, cert.py | 164.26, 1.29 |
| Flexible boundaries | join.py with border_join.cpp in divide and packed modes, test_borders.py with borders.py and borders.cpp | 6.26, 23.25, 161.41 |

W615's reader uses `scripts/corpus.py` load and triangles on `data/derived/messages.json`, reconstructs both triangle orientations separately by row slices, and compares all fields of `data/derived/trigrams.csv` at each index. All 1,036 triangles agree. Removing the frame gives 1,027 signs and 83 ranks. Holding out each body's initial 66 gives lengths 97, 101, 116, 100, 135, 122, 117, 118, 112. All panel offsets below count from raw index 2. Source spelling and runo numbers were asserted, with the book hash in link.json. No historical answers, fitted Eye recovery or gate run.

Seeds use Python Random with the Batch 30 big-endian digest. N shuffles each panel in natural order until legal. Text scrambles visit distinct words in first occurrence order in A then B. The arms share each surrogate. Control streams, draw order and source masks are in the scripts. A search by a faster order still has to find a valid witness or finish exhaustively. Early slow development traversals of exact insertions and controls were interrupted and replaced, without grading partial work. An import collision with W615's replay module was corrected by putting its directory last. The primary rerun matched all non-timing fields.

## Results

### Fixed test

| Unit, spell | Tokens | Local starts | Longest prefix | First example | Tied starts |
|---|---:|---:|---:|---|---:|
| Letters A | 42 | 649 | 7 | E1 +37 | 3 |
| Letters B | 41 | 658 | 6 | W1 +52 | 7 |
| Pairs A | 23 | 820 | 8 | E1 +37 | 7 |
| Pairs B | 22 | 829 | 13 | E3 +101 | 1 |

Every first spell failed before reaching the second, so these are also the longest joint prefixes for the respective reading orders. In each row the number of full local fits is zero. Summing the products of start counts across 72 ordered distinct panels gives **0/378,408** joint letter placements and **0/603,064** joint paired placements. No passage was selected for reading. The 24 intact injections per arm passed at their assigned coordinates. All 24 single-class cross errors per arm failed there while preserving each local pattern, the 83-rank inventory and no adjacent repeats. Both full-menu control histograms are 999 zeros, both inclusive tails 1, unchanged by Holm. The deterministic contradictions do the work here.

| Unit | A predicts B, all / outside | Outside types | B predicts A, all / outside | Best cross edges, all | Best outside edges |
|---|---:|---:|---:|---:|---:|
| Letters | 40 / 31 | 11 | 41 / 36 | 12 of 160 | 11 of 134 |
| Pairs | 8 / 7 | 5 | 7 / 6 | 4 of 11 | 4 of 8 |

A position counts once even with multiple possible sources. An edge counts every source–target pair separately. The maxima in the last columns ignore all local constraints and are taken separately. Paired B outside positions are 3, 10, 11, 13, 15, 19, 21, spelling LU, A, TA, SA, AT, TA, A in tokens. The LU witness comes from LUJA. Pairing never crosses a word in the fixed test. Full coordinates and edge counts are in link.json and replay.json.

### Short proof from outside the lock words (Follow-ups 1 and 10)

Use zero-based token indices. Each entry below demands equal observed signs at the two listed offsets from the respective candidate starts. In each row **no placement satisfies all three**.

| Unit | A → B demands | Surviving placements when dropping demand 1, 2 or 3 |
|---|---|---|
| Letters | J 0→8, O 1→7, I 2→32 | 72, 66, 48 |
| Pairs | TA 2→11, SA 3→13, AT 7→15 | 91, 88, 101 |

Even the cropped spans from first to last required site fail at every start. Every allowed pair of different-type outside demands has a witness (6,504 and 25 combinations). Thus three is minimal for this restricted proof. Locally two equalities suffice in each case. Letters A requires 0=24 and 1=30, B requires 0=5 and 0=11. Pairs A requires 3=6 and 8=19, B requires 0=3 and 10=21. Every single equality occurs somewhere among the full starts. No inequalities or key assumptions beyond repeated tokens retaining their signs are needed for these contradictions.

### Flexible parsing (Follow-ups 2, 3, 9 and 11)

| Full text retained | A local fits | B local fits | Distinct-panel combinations after local checks | Joint fits |
|---|---:|---:|---:|---:|
| Any within-word singles and pairs | 668 | 214 | 112,460 | 0 |
| Same, any gap between lines including zero | 74,452 | 16,284 | 1,022,264,240 | 0 |
| Any singles and pairs, including across boundaries, or one spacer per boundary | 586,643 | 574,618 | 266,720,312,741 | 0 |

Counts include different parses at the same starts. In row one, 86,261,760 and 52,944,320 possible parses leave fits at only 35 and 16 distinct starts. Matching previous-occurrence distances over start bitsets was checked against direct traversal and all 32 five-letter binary texts split 2+3 against 243 ternary rows. All 24 random planted parses passed. The line-gap scan joined the two lines separately, accounting for a possible TA repeat across B's seam. A sequential scan recovered exactly the same placements. All 24 paired controls passed. Neither original tokenization fits even locally with an arbitrary line gap.

With local bijections but relaxed cross-panel agreement, no pair in the first two rows preserves every common token, even allowing different tokens to collide across panels. In the first row at most two outside B positions agree (436 combinations), or one with a shared lock token (217). No exact LUK spelling survives. With a line gap the maximum rises to six (124 ties), with 45,878 combinations reaching four. Requiring a shared lock token leaves 246 reaching four, none above four. Requiring the whole LUK spelling leaves at most three (14 ties). Direct comparisons and independent posting counts agree, including same and shifted artificial assignments. This shows why merely finding four agreeing positions after choosing which other equalities to ignore is weak.

The last row allows 6,599,788,372 and 4,066,583,990 parses including spacer choices. The raw ordered placement product summed across distinct panels is 12,834,006,362,810,822,474,657,120. No-crossing local totals are 28,065 and 8,309. No-spacer totals are 53,492 and 133,265. Both restrictions together reproduce the first row. The line-gap and boundary extensions are separate. Bitsets of prior equal offsets and sequential traversal agreed on every local tuple. One joint test recursively grouped by shared class and rejected incompatible signs, leaving 10,000,489 leaf comparisons including same-panel candidates. The other intersected packed sets of nonconflicting right placements. Each returned zero even before imposing four predictions. All 24 exact mixed crossing/spacer injections and 24 corrupted transfers passed their expected checks.

### Extra signs and scattered matches (Follow-ups 4–6)

Even if distinct tokens may collide, the repeated unflagged I alone defeats all 72 ordered panel assignments for the letter arm with arbitrarily many intervening signs. In the paired arm 20/72 survive this relaxation with unrestricted skips, **0/72** if skips are only between words. AI, SI, HI already suffice for the latter rejection. Those three successive tokens occur in both SAATAISIHIN and TUOTAISIHIN. The two methods for testing this relaxation compared nondecreasing skip offsets with greedy earliest legal placements of partially constrained blocks. They agreed on the relaxed tests, 150 tiny exhaustive examples in both modes and 24 positive controls per arm.

Restoring all inequalities and allowing gaps inside words leaves 17/72 paired assignments. The smallest possible maximum internal gap is eight, uniquely at A in E4 and B in E3. One witness uses E4 payload [15,97) and E3 [5,116), skipping 59 and 89 signs respectively. The 45 retained indices are in exact.json. This is a scattered selection, far from the two uninterrupted couplets. The occurrence-based method passed 150 small exhaustive examples and 24 injection checks. A separate position-and-label propagation search checked all assignments independently, including failure one below each finite optimum. See gaps.json and audit_skip.json.

| Gap ≤8 somewhere in the full menu | Hits / 999 | Inclusive lower tail of the minimum gap | Independently checked assignment decisions |
|---|---:|---:|---:|
| N | 548 | .549 | 65,492 |
| Consistent within-word scrambles | 462 | .463 | 39,126 |
| Nonlock word permutations | 670 | .671 | 48,046 |

The gap bound is an observed statistic for this follow-up. Every scramble retaining four possible outside predictions for the paired arm passed, all 462 of them. The other 537 could only qualify through letters. No tail approaches .05 even before correction. The full audit in paths.py and paths.cpp took 108.98 s and reproduced all 2,997 outcomes across 152,664 assignment decisions. It independently rebuilt the three packet families, sought an actual pair of exact paths for each recorded hit, and exhausted every eligible assignment on each miss. The scramble search defers branches after 400 nodes, returning to them without a cap if still needed. The path replay rotates the traversal order on positive checks with an unrestricted fallback. No deferred branch was counted as a rejection.

### Erasures versus omissions (Follow-ups 7–8)

Erasing a site leaves the other sites aligned. The exact maxima below count retained consistent sites. The constrained columns give the number of placements admitting the stated quota before maximizing.

| Tokens | No quota | Four outside | Four outside and a lock-word transfer |
|---|---:|---:|---:|
| 83 letters | 27 | 11,505 placements, best 27 | 460 placements, best 27 |
| 45 paired tokens | 34 | 1 placement, best 32 | 0 placements |

Thus even unrestricted masks must erase at least 56 or 11 sites. The only paired four-outside placement is W2 +62 with W1 +63. It cannot also preserve a lock transfer even after arbitrary masking. The matching routine checked a feasible dual with equal value on every residual instance. Independent edge subsets confirmed both quota counts and 150 tiny exhaustive mask cases passed.

Omissions instead close the gaps. A correction to the Follow-up 8 wording above is that the crop and whole-word menus are both subsets of arbitrary omission, but neither contains the other. The actual tests used the three rules as specified. There is no joint five-letter LUKKO/LUKOT anchor anywhere. Paired tokens admit 10,454 joint lock anchors. Only 37 have room for four outside transfers even before filling the intervening positions. No token crop or whole-word deletion passes. Arbitrary individual omissions yield 13,652 compatible shortened placements, best 25/45 retained (80 ties). This requires deleting at least 20 tokens. One example begins at W3 +0 and E5 +24 with retained indices in shorten.json. Direct reverse traversal of the A prefix, then B, then the A suffix independently reproduced the entire length histogram, with 35,154,460 prefix cases. The shortcut is valid because the tokens after LUKKO have no overlap with B's nonlock tokens. All 24 shortened planted checks passed.

## Limits

This tests the corrected Finnish words under one common, position-independent equality rule for the declared units. It does not exclude other Finnish text, a different spelling, homophonic or state-dependent encipherment, or a thematic connection between the spells and the game. A flexible match after discarding signs is compatibility only. The Eye material was already public in all nine panels. No readable output was produced, no recovered substitution was applied, and there is no gate credit.

## Next

No further W621 run recommended. The fixed prediction fails on three outside transfers alone. The tests exhausted the printed placements, flexible segmentations, separation of lines, bounded word-boundary changes, and specified error models. Loosening the rules enough to admit scattered matches also admits them routinely in controls. I stopped before the hour because more variants would need an independent reason to choose a different source or encoding.

WORK_SUMMARY id=W621 verdict=NOTHING readable=no gate=none eye_data=yes minutes=40
