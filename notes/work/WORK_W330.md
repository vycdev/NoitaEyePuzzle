# W330 — Check the reported second-row match in patterns 5 and 9 (Codex worker, GPT-6.2 Sol, 2026-12-05T00:23:45Z–2026-12-05T00:37:29Z UTC)

## Result

Patterns 5 and 9 are E3 and E5, and their second rows begin with the reported 15 digits.
The 16th digit breaks every possible fixed relabeling, so the 39-digit prediction fails.
The 15 matches consist of one frame digit and 14 digits from the nine already-shared opening glyphs.
Across 54,756 row-origin comparisons, the largest residual match was eight digits and fell inside both shuffled baselines.
The reported occurrence is confirmed in the derived record and adds no independent copy evidence.

## Test as fixed before running

Frozen at 2026-12-05T00:25:38Z, before opening either derived Eye file or scoring any candidates. F2248-27 lists 411 digits for pattern 5 and 342 for pattern 9. F2248-28 dates the claim to March 18, 2021, and the I2248-5 check nominates an exact 15-digit origin repeat. The preceding comment records the literal string `332041002222431`. Map counts to panels before consulting digit order. Freeze 411 to E3 and 342 to E5 provisionally and require a unique match to exactly those panels in each derived representation. Keep physical row 1 (the second row), increasing column, origin (0,0), and no row wrap. Compare the first 15 literally, also checking against the reported string, and the first 39 under one consistent, injective five-digit map. Report the two yes/no decisions separately or mark a short requested window unavailable. Report both leading lengths and the first conflict under the bijection, with a specific earlier digit pair that makes it impossible.

Allowlisted data are `data/derived/messages.json`, `data/derived/trigrams.csv`, and the P01–P18 registration table in `notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md`. The ranking, source, check, row-layout, research-state, rules and ledger reads establish scope. The ledger contains a different I2248-5 description about direction-number conventions. The check and queue govern this item. Step 1824 tests placement of canonical copy boundaries and opening forks relative to seams. The atlas tests canonical trigram isomorphs. Neither performs this fixed physical digit-origin test. The step-1824 geometry and `scripts/corpus.py` explain how to project the three ordered digits of each triangle onto the grid.

Keep the canonical body beginning at raw glyph 1 (66) for opening and atlas attribution. For each panel pair determine the shared literal prefix length from that existing body order and check that the set of pair depths is {2,5,9,20,24}. A digit pair is explained by that shared opening only when both sides use the same body index inside their pair prefix and the same digit slot. Report raw frame contributions separately, including literal equality or inequality. An atlas registration requires matching both aligned body indices and digit slot for the panel pair in one of the 18 half-open intervals. Also report overlap with either atlas side so an unregistered digit in a registered vicinity can be distinguished from an aligned registration. Retain all frame and canonical-prefix digits in the observation.

Named comparisons. Score all 36 panel pairs at column 0 and retain all left/right origins within row 1 for those same 36 unordered panel pairs in natural order. The latter menu includes column 0, with 36 × 39² = 54,756 entries if all rows have width 39. In each entry report the literal and bijective leading lengths bounded by 39 and both row ends. For residual scoring, freeze all row-1 cells from the frame and from each panel's deepest canonical opening shared with any other panel. Count positions in the uninterrupted bijective run where both cells are outside those frozen masks and the aligned digit pair has no atlas registration. The whole-menu test statistic is the maximum residual count. A longer link passes only when that count is at least six and its inclusive upper tail over the whole menu is at most .05. Report the nominated link's residual and its tail against the same whole-menu maxima. The exact 15- and 39-digit decisions are direct comparisons and carry no permutation-test condition.

Before interpreting the Eye output, test positives of length 39 holding the reported 15-digit prefix and extending under one fixed bijection, and single-digit conflicts at the first mutable digit and at the final digit. The reported prefix may force identity for all five labels. Include an additional nonidentity synthetic pair and a shortened positive to verify injectivity and the row boundary. For the primary null draw 399 nine-row packets. Independently shuffle the mutable cells of each row conditional on its observed histogram and frozen mask, using Python Random with string seeds `W330:digits:{draw}:{panel}`, draws 0–398. Reuse each shuffled row across its eight pairings in the same draw. This retains shared panel incidence in the menu. Use (1 + number of null maxima ≥ observed maximum)/400 and include ties. Also retain unadjusted nominated null lengths as descriptions. This null conditions on shared prefix values. It can accidentally produce a new shared first-fork digit and does not model whole-glyph or local digit dependencies.

For replay, reconstruct positions and digits from CSV digit strings using staggered-row triangle geometry and compare every cell against JSON, including x2 and trigrams' index, coordinate order and digits. Confirm the prefixes and the first bijection contradiction by comparing all pairs of positions for agreement of equality. Independently recalculate observed origin scores and the 399 null maxima by an equality-disagreement scan across each diagonal of aligned row origins. The exact claims require agreement of the two readers and two comparison routes. No cipher fit, plaintext inference, recovery gate, or reading-order search is part of this test.

### Follow-up 1 — Preserve complete trigrams in the row null

Fixed at 2026-12-05T00:29:23Z after the observed primary menu and before running this arm. Independently permute canonical trigrams within the first physical row pair in each panel. Permute up and down slots separately. Pin the frame, each panel's shared opening through its deepest depth, the exact fork glyph for every pair involving the panel, the last glyph of the row pair, and any atlas member in the row pair. Use uniform permutations conditional on no adjacent raw-glyph duplicates within the row pair. Reject up to 2,048 proposals per panel per draw, with an exhausted draw unresolved and no substitution for it. Keep the 399 draws, the original 54,756-origin menu, original residual score, tie-inclusive tail and original .05 / six-cell rule. Seeds use Python Random with strings `W330:triangles:{draw}:{panel}` for draws 0–398. Project each moved trigram's digits back onto row 1. This preserves orientation-specific glyph multisets, row digit histograms, actual opening and fork glyphs, and the next-row seam. Independently regenerate each shuffled packet and replay its maximum by pairwise equality. Check a small exact orientation-preserving shuffle census with an adjacency rejection and distinct glyph identities. This arm checks robustness to the known structure erased by a digit-only shuffle.

### Follow-up 2 — Bound a transcription-error explanation at the historical origin

Fixed at 2026-12-05T00:29:23Z after the 16th-cell conflict and before computing any distances. Keep E3 and E5, physical row 1, origin 0, 39 digits and direction. Compare all 120 global orientation relabellings by minimum Hamming distance and minimum unit-cost Levenshtein distance, additionally restricting to global maps that reproduce the first 15 literally and disallowing edits inside that prefix. Require a zero-, one- or two-edit witness to keep a small transcription-error explanation open in either menu. Two edits admit one dropped cell and one extra cell. Replay all 120 distances with an independent edit routine and provide an explicit script of edits for the best allowed map, breaking ties lexicographically by images of digits 0–4. Also give the suffix Hamming-distance lower bound from its digit histograms. Qualify against exact copies, nonidentity relabelling, one substitution, two substitutions, and an insertion/deletion pair, plus exhaustive binary rows of lengths 0–4 for the edit calculation. These are exact finite checks at the nominated coordinates, with no tail claim or new coordinate selection.

### Follow-up 3 — Check the earlier report that the exact string occurs twice

Fixed at 2026-12-05T00:29:44Z before opening the other physical rows for substring scoring. Test the one March 17 literal string `332041002222431` across every within-row origin in all nine panels, including short final rows when the string fits. Also test panelwise flattened row-major readings, joining adjacent rows without delimiters and counting any extra seam crossings. Keep all nine panel boundaries and forbid reversed or relabelled strings. Support the count under a reading convention only if exactly two hits occur at the historical E3/E5 origins. Name the menu sizes and report coordinates and frame/opening projection for every hit. Compare a direct window census over JSON rows with independent CSV geometry followed by repeated overlapping substring search. Qualify against a toy with a within-row hit, an extra hit spanning a seam, and a crossing split only by a panel boundary. This is an exact count of one published string, without a significance claim.

### Follow-up 4 — Attribute origin matches to triangle slots

Fixed at 2026-12-05T00:33:07Z before tabulating the complete attribution across all origins. At column zero, a shared canonical prefix of depth d covers d + ceil(d/2) bottom-row positions after the frame. Derive this using two bottom positions from each odd-indexed raw triangle and one from each even-indexed raw triangle. Check the projection against the coordinate replay for all 36 origins. At every origin, classify the compatible run by aligned same-slot opening, raw frame, another cell frozen by the opening mask, atlas registration, or two mutable cells. The first three categories may have different interpretations. A match involving a frozen cell at a different body clock is a geometrical overlap with a fixed cell, and only the aligned opening category is a predicted equality. Check the class counts sum to the run length and that the mutable count reproduces the primary residual score. This is a deterministic attribution and carries no p-value.

### Follow-up 5 — Check the current printed transcription

Fixed at 2026-12-05T00:34:18Z before fetching the public column. If the current body of F2248-27's Bilibili column is publicly readable, extract only the digit blocks under pattern headings 5 and 9. Strip typographic whitespace, retain digit order, require lengths 411 and 342, and compare the complete printed strings and the second 39-digit lines against the two frozen panels. Verify the isolated origin slices against the independent CSV reconstruction. Count any differences at their exact printed positions. Use the article's declared line width 39 for the second slice if line breaks are collapsed, and report which reading was possible. If the column or either isolated block is unavailable, the source comparison remains unresolved. Current printed text is evidence for the current edition. The dated comment decisions use the local source and checker records.

## What was run

All computations used standard-library Python 3.9.6. Run from the repository root in the table order to regenerate the five receipts. The scripts use only their declared inputs and explicitly named predecessor receipts.

| UTC run on 2026-12-05 | Python command after `python3 -B` | CPU / wall seconds | Receipt |
| --- | --- | ---: | --- |
| 00:27:06–00:28:30 | [scripts/work/W330/row_match.py](../../scripts/work/W330/row_match.py) | 82.416 / 83.391 | [Primary census and 399 draws](../../results/work/W330/primary.json) |
| 00:29:08–00:29:57 | [scripts/work/W330/replay.py](../../scripts/work/W330/replay.py) | 48.145 / 49.544 | [CSV and equality replay](../../results/work/W330/replay.json) |
| 00:32:05–00:32:05 | [scripts/work/W330/historical.py](../../scripts/work/W330/historical.py) | 0.754 / 0.830 | [Literal occurrence and edit censuses](../../results/work/W330/historical.json) |
| 00:32:05–00:34:21 | [scripts/work/W330/triangle_null.py](../../scripts/work/W330/triangle_null.py) | 132.533 / 136.629 | [Complete-trigram null and replay](../../results/work/W330/triangle_null.json) |
| 00:33:38–00:33:39 | [scripts/work/W330/projection.py](../../scripts/work/W330/projection.py) | 0.511 / 0.523 | [Physical attribution](../../results/work/W330/projection.json) |

The two data representations supplied 3,108 physical digit cells and 1,036 trigrams. Replay checked each cell, all 54,756 observed score triples, and every draw's maximum and nominated score. Each 399-draw arm evaluates 21,847,644 origins per implementation. The primary receipt's per-pair strings encode scores in its 40-character alphabet. Index `left_col * right_width + right_col` identifies an origin. The receipts pin input and script hashes.

An initial reader order check compared different container types and stopped before scoring. A replay draft exposed an empty-default atlas lookup that created nonexistent mask entries. The corrected replay compares filled registrations and agrees with the original census at every origin. The whole-trigram preflight also replaced an iterator unavailable in Python 3.9 before any draws. The frozen rules and accepted primary scores were retained.

## Results

### Historical origins

| Item | Exact decision | Detail |
| --- | --- | --- |
| Panel identifiers | Verified | 411 uniquely identifies E3 and 342 uniquely identifies E5 in both files. Both second rows are 39 cells wide. |
| First 15 digits | **Yes** | Both are `332041002222431`, the reported string. |
| Single bijection through 39 | **No** | The first contradiction is at column 15, with column 0 a witness. E3 has 3 at both positions, while E5 has 3 at column 0 and 2 at column 15. |
| Novel contiguous agreement | **0 digits** | Column 0 is the equal terminal digit of raw frame trigrams `223` and `113`. Columns 1–14 are the lower-row projection of raw trigrams 1–9, which are the nine known shared body glyphs. The next raw glyph is `303` versus `002`. |

Every digit 0–4 appears in the identical prefix, so it fixes the relabeling to identity. CSV triangle positions and an independent equality comparison reproduce the contradiction, with eight earlier positions witnessing it. The two full row strings are printed below for direct inspection. The atlas begins at body index 28, while all row-1 cells are at body index 24 or earlier, apart from the raw frame. The E3/E5 registration P08 begins at body indices 62 and 72. [Atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

| Panel | Row 1, columns 0–38 |
| --- | --- |
| E3 | `332041002222431341003242000010220042431` |
| E5 | `332041002222431212430430300110211112430` |

### Named row-1 comparison and matched nulls

Of the 36 pairs at column 0, four had nonzero literal prefixes. The row-1 projection gives the following lengths. A frame mismatch terminates the literal prefix immediately for the other 32. No column-0 pair had positive residual.

| Pair | Canonical shared opening, glyphs | Literal prefix predicted by its projection and frame digit | Observed literal / bijective prefix |
| --- | ---: | ---: | ---: |
| E1/W1 | 24 | 37 | 37 / 37 |
| E2/W2 | 2 | 4 | 6 / 6 |
| E3/E5 | 9 | 15 | 15 / 15 |
| E4/W4 | 20 | 31 | 31 / 31 |

E2/W2's two extra literal digits are the downward triangle's two bottom positions in the differing fork glyphs `143` and `144`. At all origins, the classification of every digit in every compatible run found 4,251 aligned opening comparisons, 2,772 comparisons involving the frame, 92,295 with at least one other fixed cell, 0 registered atlas comparisons and 10,606 comparisons between mutable cells. The counts include overlapping starts.

The unrestricted-origin maximum was **eight** residual digits, uniquely E3 column 19 versus W3 column 29, on `03242000` and `14202111`. The ninth comparison breaks the map before either row ends.

| Null, 399 packets each | Null maxima ≥ 8 | Inclusive tail | Null maxima range | Nominated prefix among draws |
| --- | ---: | ---: | ---: | --- |
| Mutable digits with fixed histograms and masks | 119 | 120/400 = .300 | 6–12 | 326 at 15, 67 at 16, 5 at 17, 1 at 20 |
| Whole triangles with fork and seam guards | 133 | 134/400 = .335 | 6–10 | All 399 at 15 |

The nominated residual was zero and its whole-menu tail was 400/400. Each null uses the observed residual of eight for the all-origins comparison. The first null confirms the exact reported prefix is inherited from conditioned coordinates. The second keeps the exact 16th-digit contradiction through its fork guards and retains 399 distinct full row packets. Each of the 3,591 panel draws succeeded within seven proposals. Whole-trigram moves were possible in six panels. Keeping the last trigram and fork leaves the 24-glyph opening group pinned in the first row pair. A six-glyph enumeration found one legal orientation-preserving proposal out of four, and all 32 sampled controls found that same legal proposal.

All 40 positive, altered, renamed and shortened comparison controls passed. The two-match positional census also passed its seam and panel-boundary controls, and both edit routines and the exhaustive edit oracle agreed on 961 binary-pair controls. Both routines passed five additional edit cases. The fixed-prefix map is identity. Among all 120 maps the full-row minimum Hamming distance is **16** and the minimum unit-cost edit distance is **13**. Identity achieves both, and remains the unique edit minimizer. The prefix-locked suffix has the same distances, and its histogram alone forces at least five substitutions. The edit receipt stores a traceback with eleven substitutions, one deletion and one insertion. [Edit receipt](../../results/work/W330/historical.json)

Across the 86 physical rows there are 1,911 in-row starts where the literal string fits and 2,982 starts with panelwise row joining. Exactly two hits occur under either convention, at E3 and E5 row 1 column 0, with no seam hits. All nine panels stay distinct.

The current-publication check at 00:34:33–00:35:12 UTC reached an article redirect to a verification challenge. The mobile article returned HTTP 404 and the public metadata endpoint returned code −352 with an empty result. The current printed digit blocks were unavailable, so the direct current-edition comparison remains unresolved. The dated provenance above is supported by the repository's source and checker records. [Column](https://www.bilibili.com/read/cv10245623) · [Gathered source](../gather/GATHER_2248.md) · [Checker](../check/CHECK_2248.md)

## Limits

These decisions concern the exact physical row, direction, fixed origin and 39-digit window. They bound one global relabeling and the stated small edit alternatives. The shuffles are conditional row comparisons. The digit null disrupts within-triangle relationships, and the triangle null still permits orderings that a real encoder might never emit. The historical phrase's count and coordinates are reproducible in the committed corpus, while the article's current printed rows and their full 2021 form remain unverified in this run.

No plaintext or decryption output was generated. The corpus, source dates and physical windows are used as supplied structural evidence.

## Next

If a publicly accessible dated copy of the column's two digit blocks becomes available, compare their complete 411- and 342-digit sequences using Follow-up 5. About 10 minutes.

The local positional work is exhausted. It covers the two historical decisions, their projection from the existing opening, every origin in the declared row, two matched nulls, the twice-occurrence claim and the small transcription-error alternatives. A different language, cipher, row or alignment premise would need its own prediction.

WORK_SUMMARY id=W330 verdict=NOTHING readable=no gate=none eye_data=yes minutes=14
