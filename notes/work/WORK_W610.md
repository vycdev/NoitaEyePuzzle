# W610 — Test alternating word direction in continuous verse (Codex worker, GPT-6, 2026-12-13T06:27:12Z–2026-12-13T07:39:32Z UTC)

## Result

None of the six reversal rules matched even one full panel in the English or Finnish Kalevala. Forward spelling and all 198 shuffled controls also gave zero matches.
Allowing every letter to take either its forward or its mirrored value still requires at least 199 aligned changes in English or 181 in Finnish across the nine panels.
Every panel needs at least seven edits in either book, even allowing insertions and deletions after the words are spelled.
These results concern continuous verse with stable repeated-rank meanings. They give no reading and leave changing alphabets and other sources open.

## Test as fixed before running

Frozen 2026-12-13T06:28:04Z. Batch 29 E, K, C, N with W610 overrides. Reuse W532's triangle/CSV and corpus.py reconciliation of derived messages.json, remove external c0, retain 66 outside payload, rank by ascending body values. E1 W1 E2 W2 E3 W3 E4 W4 E5. Known all-nine data, no holdout, key fit or decoding. I2228-2 discusses pattern dictionaries. Targeted ledger and map searches for word reversal and Kalevala patterns found reverse word order (743-PALINDROME_QUOTE) and short pattern tests, no identical sweep. W532 uses vowel clocks. W372 via W214 supplies runo boundaries (including BOOK II, excluding EPILOGUE), NFC uppercase alphabetic runs from PG5186 and PG7000. Also check W532 boundaries separately as sensitivity only.

Use nonempty verse lines and words numbered from one. Reverse letters inside words at even or odd (a) runo word number, (b) line-local word number, (c) line number. No reordering. Also forward. Join within runo. For exact equality patterns compare (letter,even-copy flag), computed over the runo or restarting at each word, including context before the window. Index canonical first-occurrence patterns and check full equivalence. For disjoint homophones ignore flags and require only matching letters for matching ranks by intersection of offset bitsets. All complete letter starts including clipped words, separate placements, reuse allowed. 36 reversal settings plus 6 baseline settings across two editions. Count raw and forward-shared full hits by identical edition, mode, panel, runo and zero-based start. Log coordinates and first contradiction on longest prefix among full-length starts for each observed cell, break ties by earliest runo/start then earlier member of pair.

Use maximum total new placements across reversal settings, requiring all nine panels in a setting for its score to count (else zero). Repeat entire selection for 99 N packets (independent uniform payload multiset shuffles conditioned on no adjacent doubles including fixed head) and 99 book pairs with word occurrences independently shuffled inside each line before all transformations. SHA256 big-endian W610|N|i and W610|line|i, Python Random i=1..99. Inclusive plus-one upper tails with Holm .05 over both, require nine new panels and both significant for a lead. Zero raw hits closes that convention on those texts only. Hits alone are compatibility. Check 24 planted natural windows across reversals, books and flags including runo edges and clipped words, 24 legal forced unequal-letter collisions and independent backward source indexing. Replay by pair constraints. Disagreement or cap leaves affected inference unresolved.

### Follow-up 1 — Can a different direction schedule or small spelling errors repair a miss?

Fixed 2026-12-13T06:30:54Z after seeing some alternate-boundary misses. Use the same primary complete windows and the weaker unflagged rank condition. In addition to the seven fixed readings, give each position **either** its forward or its mirror letter independently (even within one word). Then allow *any* letter of its containing word independently, covering every within-word anagram. For each rank with k occurrences subtract from k the largest number of its positions admitting any one common letter. Sum over ranks and minimize over full starts per panel and setting. These are necessary erasures or aligned output changes, exact for the relaxed sets. Positive minima reject the whole covered direction family even with independent panel choices. For actual edited source letters the bound applies when word lengths, boundaries and alignment stay fixed and the operation remains a permutation. No inferred charts or orientation sequences. Replay minima by a second set-count method and test tiny cases by exhaustive erasures. Descriptive only.

### Follow-up 2 — Allow lost and extra letters

Fixed 2026-12-13T06:33:05Z after seeing no primary hits. Keep W372 boundaries. On the forward/mirror union of Follow-up 1, allow insertions and deletions as well as substitutions *after* spelling. Bound the total edit count from below, with no inference of word directions. For g total unit gaps, the drift between source and payload has range at most g. Therefore for some base a every aligned position j reads inside [a+j,a+j+g]. Give it the union of those letter sets, clipped to the runo. Empty sets cost one erasure. Enumerate every base from −g through runo length − payload length + g (including the possibilities of leading and trailing deletions). Score each by the rank deficit of Follow-up 1. At most one deficit per substitution or unmatched payload cell is repairable, and gaps alone cost g. Thus minimize max(g, deficit) for each g and then over g. Stop when g reaches a known bound from a previous g, so larger g cannot improve it. Verify independently with per-letter counts and exhaustive small alignments. Positive values are guaranteed lower bounds only. No statistical claim.

### Follow-up 3 — Does alternation at least reduce spelling errors?

Fixed 2026-12-13T06:35:04Z after the zero-hit nulls, before inspecting any distances. Descriptive calibration only. For each of the 12 reversal readings under the homophone relaxation sum the nine minimum aligned deficits in Follow-up 1, subtract from the same edition's forward total, and maximize this saving. Also tabulate the minimum absolute sum over the 12. Repeat both selections on the same 99 N and 99 line permutations. Report inclusive reference counts and ranges only. No statistical promotion, partial-text reading or change to the full-hit rule. Use a separate packed implementation based on pairwise equalities and check the full primary minima against Follow-up 1. Audit null samples by scalar position counts.

### Follow-up 4 — Do the surviving word bags have enough copies?

Fixed 2026-12-13T06:37:09Z after seeing the bag minima. Give every word an arbitrary internal permutation, still without word reordering. For every zero-deficit bag placement intersect per-rank allowed letters, now requiring enough copies in each touched word to supply the rank's multiplicity there. For each word, including clipped words with their full inventories, require a matching of repeated-rank positions into distinct letter occurrences from those domains. Propagate unsupported edges away by forcing each letter in turn and repeating to stability. Singletons can use any leftovers. Verify eliminations independently by an exhaustive Hall subset check over constrained positions or a second exact capacity algorithm. Reject a placement only on a proved contradiction. Record survivor counts by stage and verify with natural planted permutations. No branching to complete a rank chart. Any survivors remain undecided. This tests a strict enlargement of word reversal, without assigning significance to partial fits.

### Follow-up 5 — Bound edits by preserving their order

Fixed 2026-12-13T06:39:10Z. The independent drift bands gave only two edits per panel. Use a second relaxation with real monotone paths from any source boundary to any later boundary in the same runo. Require that within each uninterrupted aligned stretch the allowed letters of every rank have a common intersection. Permit a fresh chart after each unit edit (extra payload cell, extra source letter or unrestricted substitution). Because every true path is included, the minimum cost lower-bounds the edits under the original condition. Evaluate all seven fixed readings and the independent forward/mirror union. Minimize for each panel then sum at a common setting. Verify by reverse DP and brute force on short data. These are deterministic certificates, no new statistical claim.

### Follow-up 6 — How sensitive is the exclusion to word and line conventions?

Fixed 2026-12-13T06:40:48Z before the added boundary tests. Retain the unflagged necessary condition. Cover arbitrary decisions on whether to join adjacent alphabetic runs inside a non-whitespace token (hyphens, apostrophes, etc.) by unioning every possible contiguous group mirror plus forward. Separately allow the *order* of words on any line to run backwards as well as independent word directions by unioning the masks at line-reflected offsets. Test each and their combination on K. Also allow clipping **before** reversal by dropping constraints on both endpoint words (whole whitespace tokens for optional joins, and the union of both possible endpoint supports for either line direction). To avoid ambiguity for partial lines in the order variant, reverse line order of words before cropping, then choose word directions on the retained fragments. All unions relax even within-word consistency. Count full zero-deficit windows and minimum aligned deficits, independently replay by an alternative grouping and counting method. Check the same variants under W372's restricted A–Z / A–ZÅÄÖ alphabet by deleting out-of-palette characters before tokenization and preserving line breaks. Any zeros in these relaxations remain undecided. No significance claims.

### Follow-up 7 — Could a few changed words or lines account for all contradictions?

Fixed 2026-12-13T06:42:35Z. Keep primary letter lengths and word and line boundaries. Under the forward/mirror union of Follow-up 1, erase whole words or whole printed lines, allowing arbitrary letters in erased units. A subset of positions of one rank whose letter sets have empty intersection requires an erasure in at least one of their units. Enumerate these constraints (minimal conflicts have size at most three because each set has size at most two). Determine the minimum number of units to erase over every placement by exact hitting sets, with incumbent pruning. Verify independently by searching opposite branches, checking retained intersections at best coordinates and brute force on tiny cases. Report minima per panel and sum. The relaxed minima lower-bound the number of whole replacements even with arbitrary word directions. No inference of charts or settings.

### Follow-up 8 — Separate the two recognition rules on positive data

Fixed 2026-12-13T06:44:01Z. The original bijective plants also obey the homophone constraint. Stress the converse on both K books, all seven directions, all nine lengths, starts 0, 1, 62–65, 126–129 and last legal start in a runo. For each, split repeated tokens among distinct ranks so the placement must pass only the homophone test. Also create one legal unequal-letter collision and an exact global-flag positive. Check both recognition engines on every start in the selected runo against a direct scan (all positives at the planted start, damage rejected there). Draws are for implementation checks, never gate cases.

### Follow-up 9 — Keep rank constraints across small alignment errors

Fixed 2026-12-13T06:45:21Z after seeing English order-only bounds. Test the primary forward/mirror union for feasibility within five unit edits per panel. Traverse monotone alignments, intersecting allowed sets for equal ranks over all retained positions including across gaps. An empty intersection rejects a branch. Use the fresh-chart suffix DP from Follow-up 5 as an admissible pruning bound. Count only feasibility, without resolving any letters, orientations or keys. Reverse both sequences and repeat, compare with exhaustive tiny alignments and synthetic positive and damaged controls. Search cap 1 billion recursive calls per panel, language and direction, total elapsed cap 1,200 seconds for this follow-up. If every five-edit case finishes negative, test six under the same aggregate time cap with new per-panel call caps of the same size. A capped search supplies no additional exclusion, and relaxed feasibility supplies no reading.

### Follow-up 10 — Check the clipping relaxation's open windows

Fixed 2026-12-13T06:46:43Z. The most permissive K variant in Follow-up 6 (optional joins, either line order, crop first) left three Finnish E1 windows after endpoint erasure. Enumerate these zero-deficit starts again by independent per-rank bitset intersections over the book. Restore one order per touched line, every legal punctuation segmentation, crop each endpoint word at the actual boundary, then allow either direction for each retained piece independently per letter. Reject if a rank has no common letter under any of those readings. Replay with a second method that only fixes line order, keeping the coarser endpoint erasures and all joins possible. Require agreement for exclusion or verify the stronger test directly by enumerating the clipped source offsets. Include positive controls made from clipped readings. No key completion or inference from a survivor. Apply to both alphabets if any restricted-palette zeros.

### Follow-up 11 — Resolve caps with a conditional suffix bound

Fixed 2026-12-13T06:51:49Z after FI E1's forward five-edit cap. Keep the Follow-up 9 record intact. Independently search each five-edit case that capped in either direction. At each gap or substitution, bound the remaining rank conflicts under all possible future drift intervals. With b edits left and d extra source letters, a retained position can move between −(b−d) and d, and at most b−d remaining payload positions may be erased. Reject an interval if more than b−d future occurrences cannot match the previously retained letters of their ranks. Require some interval to survive. Adjacent opposing gaps can be replaced by a single substitution. Use the same exact relaxed goal and replay in both directions. Check the pruning against brute force on short paths. If every five-edit case is then excluded, apply the new method at six for all panels. Stop at six, or on any unresolved five-edit case after completing the other fives. Use at most 2 billion search nodes per direction and panel per radius, 1,650 elapsed seconds aggregate in the new executable. Caps stay UNKNOWN. No chart extraction.

### Follow-up 12 — Independent suffix replay on the expensive short panels

Fixed 2026-12-13T06:55:55Z while the first six-edit check was pending. E1 and W2 had the two highest five-edit node totals in each book in the original search. On these four only, independently check six-edit feasibility with memoized necessary suffix tests. For any proposed next edit, its suffix must itself be feasible with a fresh chart and the remaining budget. Reject it if that **exact relaxed suffix** fails, even though a prefix-consistent search can be more restrictive. Cache by source boundary, payload boundary and budget. Test the actual retained rank intersections across edits too. Compare on tiny arbitrary masks and the earlier full-size controls, run forward then backwards on each case. No extra radius, settings or key selection. Give this separate check 1,650 elapsed seconds aggregate, FI E1 then EN E1, FI W2 then EN W2. A completed negative is a necessary-condition proof in its own right. Keep any earlier cap as recorded, and label partial or unreplicated checks.

### Follow-up 13 — Cover the unvisited end of the six-edit menu

Fixed 2026-12-13T07:12:17Z. Follow-up 11 has spent over 1,050 of 1,650 s on the first six English panels. Follow-up 12 independently covers the two expensive short panels of each book. Use the slot it frees to cover the otherwise at-risk Finnish tail, still only at six edits. Use the same proved conditional bound in descending panel order, omitting E1 and W2 and any FI panel already attempted by Follow-up 11 when this pass starts. No regrading, new spelling or new radius. Give each direction up to the same 2 billion nodes, with a separate 900 s total elapsed cap. Retain the distinct coverage receipts. Require both directions complete before counting a panel here. Any remaining open cases stay UNKNOWN.

### Follow-up 14 — Recover coverage interrupted by session loss

Fixed 2026-12-13T07:28:10Z. On return both original elapsed limits had passed. No final exit reports were available. Keep the two partial files unchanged and count only flushed complete directions. Separate from Follow-up 13, run just the absent six-edit directions for English E4, W4 and E5 with the conditional search, then Finnish W2 reverse with the memo search. No extra EN W2 replay is needed because both directions already finished in Follow-up 11. Same controls, same node cap where applicable, new 900 s elapsed limit in total for this recovery pass. A missing direction stays UNKNOWN. No additional settings.

## What was run

From the repository root, with the installed Python 3.9.6 standard library and Apple Clang C++17 at -O3, assertions enabled, arm64 NEON for calibration. No installation. Script names below are relative to `scripts/work/W610/` unless indicated. Use `bash scripts/work/W610/all.sh` to regenerate the scans. The two interrupted search receipts contain only completed directions. A fresh run may continue further before the time limits. The partial script explicitly repeats the recovery subsets from this run. In this run I overlapped at most two single-thread jobs. Timings are elapsed seconds per program, including overlap where applicable.

- `prepare610.py` imports the checked reader from `scripts/work/W532/prepare.py`, verifies the Gutenberg manifest and compares a line parse against W532 after accounting for BOOK II and EPILOGUE. K includes 581,102 English letters in 129,261 words on 22,255 nonempty lines and 450,747 Finnish letters in 68,189 words on 22,795 lines. The 100 runos remain separate. Initial uniform word-reset plant proposals exhausted 1,000 attempts for a legal window before any target scan. I used global flags for runo-edge plants and sampled word-reset windows among legal starts clipped at both ends. This changes only control placement. Plant seeds use arm plant and cases 0–23. All target starts were retained.
- `scan.cpp` uses an index of the first six previous-occurrence distances with first appearances coded zero, then verifies remaining distances relative to the window. This code determines the first-occurrence partition exactly. Five bit planes encode unflagged letters. At each repeated rank intersect 64 candidate starts with the letters-equal mask for its preceding occurrence. Transitivity supplies every required equality. Replay compares all pairs directly for K and W532 boundaries. The scan including both 99-draw ensembles took 243.19 s. `audit.py` re-addressed original letters by offsets, checked all 21,668,829 K transformed cells, both transcripts and 756 first-conflict records, and aggregated the nulls. Nothing was selected for reading.
- `distance.cpp` evaluated 82,671,669 placements in 92.28 s. Bit masks of letters present at least k times agreed with explicit counts at every placement and exhaustive deletions in 10,000 tiny tests. `drift.cpp` checked 26,986,121 placements in 130.61 s, with 128,256 tiny alignment checks. `calibrate.cpp` used 16 parallel byte lanes and maximum later matching partners per rank, 12,795,737,213 full-window scores in 207.98 s. It checked the first, middle and last start of each cell and all observed minima. `capacity.cpp` used 395,108 paired matching and Hall tests in 3.16 s, including 900 positive control placements. Tiny and capacity controls use MT19937 seed 610.

## Results

### Main screen

For each spelling mode there were 5,179,468 English and 4,006,273 Finnish panel/start pairs. All counts below include placements through the final letter of each runo. No cap.

| Search | Placement tests | Full hits |
|---|---:|---:|
| Six reversals × three comparison modes | 165,343,338 | 0 |
| Forward × three modes | 27,557,223 | 0 |
| All 198 control scans including forward | 38,194,311,078 | 0 |
| W532 boundary sensitivity including forward | 193,369,659 | 0 |

Reversal raw, forward-shared and new counts were each zero in every setting. Best new coverage was 0/9. Both inclusive tails were 100/100, with neither passing Holm. All 24 plants passed their designated flag mode (12 each) and the homophone screen. All 24 collisions failed both applicable checks. No plaintext candidate, reading or re-encryption claim.

Longest reversal misses below use payload indices and zero-based normalized offsets. A matched prefix of length j fails at position j.

| Rule | Prefix | Placement | First conflict |
|---|---:|---|---|
| Joined flags | 20 | EN W2, runo 17 start 12365, even lines | positions 6,20 both O, ranks 32,21 |
| Word-reset flags | 19 | EN W2, runo 26 start 16894, odd line-local words | 3,19 both T, ranks 54,12 |
| Homophones | 38 | EN W4, runo 44 start 4742, even line-local words | 34,38 rank 39, letters R,O |

Forward maxima were 18,18,39. Full per-cell records with source offsets are in `results/work/W610/miss.tsv`. Direction IDs in these files are 0 forward, 1/2 runo word odd/even, 3/4 line-local word odd/even, 5/6 line odd/even, 7 unrestricted mirror union and 8 word bag. Comparison modes 0/1/2 mean joined flags, word-reset flags and homophones. Numeric languages 0/1 are EN/FI and panel indices 0–8 follow E order. Runo IDs start at one. See `inputs.json`, `summary.json` and `bulk.json` for normalization, draws, and ignored data sizes and hashes.

### How far from compatibility?

Each entry sums minima from independent complete placements of each panel, with no cross-panel consistency required. A smaller value is more permissive.

| Minimum aligned erasures | Forward | Odd words | Even words | Line-local odd | Line-local even | Odd lines | Even lines | Either letter at each site |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| EN | 316 | 312 | 316 | 311 | 314 | 317 | 309 | 199 |
| FI | 303 | 306 | 306 | 309 | 308 | 304 | 307 | 181 |

The best saving against forward was seven (EN even lines). At least seven occurred in 16/99 N and 27/99 line draws, with respective ranges 0–11 and −1–10. The best reversal total of 304 (FI odd lines) was equalled or improved in 97/99 N and 98/99 line draws. Both medians were 301. These descriptive comparisons give no reason to favor an approximate reversal. See `distance.tsv`, `calibrate.tsv` and `reference.json`.

Each rank with k occurrences can retain at most the maximum number admitting one common letter. This proves the aligned bound without inferring any letter identities. The mirror-union minima in panel order were EN 16,17,23,15,34,26,26,21,21 and FI 15,17,21,14,29,24,23,20,18. The first drift relaxation lowered these to just two necessary edits per panel in both books (`drift.tsv`).

### Even arbitrary permutations inside words

| Independent placements surviving | Any letter from word | Multiplicity | Per-word matching | After propagation |
|---|---:|---:|---:|---:|
| EN | 240 | 63 | 0 | 0 |
| FI | 76,705 | 30,762 | 605 | 253 |

The matching tests only demand enough distinct slots for constrained positions. A true anagram would supply those slots even at clipped endpoints. Removing a letter when forcing it makes a word impossible is therefore safe. No English panel survives. Finnish E2, E3, W3 and E4 have zero survivors, enough to reject all-nine coverage. The remaining FI counts are E1 48, W1 19, W2 146, W4 21 and E5 19. These are unresolved necessary conditions, not hits. See `capacity.tsv`.

### Word boundaries, clipping and line direction

`boundary.py` enumerated actual split patterns inside whitespace tokens. `boundary.cpp` used every interval between permitted word cuts instead. They agreed per position on both letter sets and endpoint extents. A second deficit calculation dropped the endpoint positions and checked the result against universal sets. There were 4,678 optional joins in English and 901 in Finnish. Across both alphabets the check covered 146,971,568 placements in 410.42 s plus source preparation. The W372 restricted palette removed four English characters and no Finnish characters. It gave the same minima. Each total below uses a separate placement per panel.

| Relaxation | EN | FI | EN dropping endpoints | FI dropping endpoints |
|---|---:|---:|---:|---:|
| Independent mirror | 199 | 181 | 160 | 127 |
| Also optional joins | 192 | 175 | 148 | 120 |
| Also either line order, fixed splits | 43 | 46 | 30 | 22 |
| Both allowances | 40 | 45 | 28 | 17 |

The only open panel under endpoint erasure was Finnish E1, in the either-order arms. The two fixed-split starts are included in the three optional-join starts. `crop.py` independently recovered those three by per-letter start bitsets. With one order per line, even still ignoring endpoint letters, minimum deficits were 10, 13 and 13. For every order and split the scanner restored the clipped pieces and checked each mirror by direct interval indexing. All 608 positive controls per palette passed. The same text is used twice here. Runtime 23.33 s. See `boundary.tsv` and `crop.tsv`.

| FI runo | Offset | Order/split combinations | Minimum clipped deficit |
|---|---:|---:|---:|
| 9 | 8900 | 64 | 19 |
| 10 | 4399 | 512 | 22 |
| 21 | 7039 | 32 | 17 |

This closes the stated enlarged crop convention on individual panels. The split choices are internal to whitespace tokens. No words move across printed lines.

### Concentration of errors and recognition checks

`units.cpp` tested 18,371,482 placements in 40.96 s. An empty rank intersection is witnessed by a first set and at most one other set excluding each of its at most two letters. This gives conflicts touching at most three units. Search on the shortest conflict and a separate include/exclude search both certified the minima. The tests also compared all removal masks on 10,000 tiny cases. `report.py` checks the saved masks on independently addressed letters. In `units.tsv` bit zero denotes the first touched unit. A whole erased unit can change arbitrarily at fixed length.

| Minimum erased units | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Sum |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN words | 6 | 6 | 8 | 6 | 11 | 9 | 9 | 7 | 7 | 69 |
| FI words | 4 | 5 | 5 | 4 | 7 | 6 | 5 | 5 | 5 | 46 |
| EN lines | 2 | 2 | 3 | 2 | 3 | 3 | 3 | 3 | 3 | 24 |
| FI lines | 2 | 3 | 3 | 3 | 4 | 4 | 4 | 4 | 3 | 30 |

`stress.cpp` tested 1,386 triples across runo edges and machine-word boundaries. Each included an exact joined-flag match, a split-rank case passing only homophones, and a forced unequal-letter collision failing all three modes. Indexed and direct scans agreed on all 125,205,201 comparisons in 6.15 s (`stress.tsv`). Separately, the vectorized calibration found a minimum of 20 aligned deficits over every individual panel, fixed spelling and packet, including forward and both null ensembles. A full exact or homophone hit would require zero. This independently checks the zero null counts.

### Insertions and deletions

`path.cpp` used a diagonal sliding minimum over possible last edits. Each new empty rank intersection advances the earliest permissible start of the final clean stretch. Any source prefix and suffix can be discarded free. Across 8,477,671,384 source/payload cells in each direction the two orders agreed for every runo. Explicit enumeration of final stretches matched on runo 1 for every setting and 10,000 tiny cases. Runtime 591.73 s. The independent-mirror bound was 28 EN and 26 FI. For fixed reversals the smallest sum was 39 in each language (`path.tsv`). These totals allow ranks to change meaning after every edit.

`align.cpp` required consistency across all retained positions. One direction incrementally intersected masks, the other visited prior occurrences directly. It tested every possible next step including substitutions on compatible positions. Five edits were excluded in both directions for 17 of 18 language/panel cases. FI E1 reached the billion-call cap in each direction after 39 and 43 complete runos. No six-edit run in this pass. The original 5,862,781,693 calls including cap checks took 235.73 s (`align.tsv`). This cap remains recorded.


`conditional.cpp` resolved FI E1 at radius five in 49.41 s, excluding all 50 runos in both directions. The two searches visited 140,238,862 and 99,927,176 nodes respectively. At one to four remaining edits the implementation checks the allowed bands against ranks crossing the current boundary. With more edits left it omits that pruning step. Omitting it only costs time. These certificates and the 17 original completions together exclude five or fewer edits for each of the 18 language/panel cases.

`memo.cpp` independently tests the suffix after each proposed edit. A negative suffix result with past constraints forgotten rules out that branch. A positive suffix result still has to work with the retained prefix. This search and the conditional search use the same cheap fresh-chart DP for initial lower bounds. All three edit engines checked 1,000 tiny instances by exhaustively enumerating short alignments and nine planted lengths with a deletion, an insertion and three changes. All nine passed at five and failed at four, both ways. These test cases use periodic labels, without any Eye key fit.

The session was interrupted during radius six. At the last checkpoint (2026-12-13T07:12:36Z), `conditional.tsv` had 13 complete radius-six directions and `memo.tsv` had five. The last logged elapsed times for completed direction pairs in those jobs were 1,056.16 s and 727.82 s respectively. On return at 2026-12-13T07:28:06Z the files were unchanged. Exact stop times and unfinished search states are unknown. All statements use complete rows only. EN E1 was independently excluded by both methods, forward and reverse. The planned second EN W2 memo replay was lost, while both conditional passes on EN W2 completed.

`partial.sh` compiled the same two engines via `partial.cpp` to check the missing subsets. It retained the original incomplete receipts. `tail.tsv` covers the separate Finnish tail, `resume.tsv` the remaining English directions, and `replay.tsv` the separate Finnish W2 reverse. In these files 0 means exhausted with no compatible alignment, 1 compatible, 2 node cap and 3 time cap. `coverage.tsv` gives the panel-by-panel accounting. A dash means no receipt for that route. No incomplete search has been counted as a negative.

The Finnish tail finished 14 directions in 614.16 s. The English recovery took 165.99 s and FI W2 reverse took 251.61 s, overlapping the tail. All 36 distinct language, panel and direction combinations now have an exhausted six-edit search over all 50 runos. **Every panel requires at least seven edits in either book** under the primary independent-mirror relaxation. This gives a lower bound of 63 across the nine panels when edits are counted separately for each occurrence. Whether seven suffices anywhere is unknown.

## Limits

The main result closes the requested continuous readings in these two editions. It assumes a repeated rank always denotes the same unflagged letter within a panel. It cannot reject a stateful cipher that changes that meaning, a different text, or a mixture of noncontiguous passages. The additional relaxations were tested separately. In particular, the edit bound applies after spelling with K word boundaries and does not cover simultaneous changes in segmentation, line order and alignment. The controls measure how often this screen admits matches. They do not identify a source. No named key, recovery gate, readable text or cipher signal resulted.

## Next

No further change of word parity or flag restart is needed under the stated assumptions. If a specific alternative edition is identified, run the same unflagged mirror and word-capacity checks on it first (about 10–20 minutes including source normalization).

WORK_SUMMARY id=W610 verdict=NOTHING readable=no gate=none eye_data=yes minutes=72
