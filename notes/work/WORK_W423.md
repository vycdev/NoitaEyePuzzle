# W423 — Compare the Chinese digit rows with the Korean carrier (Codex worker, GPT-6.2 Sol, 2026-12-05 13:02:29–13:24:28 UTC)

## Result

The nine Chinese panels match the pinned Korean carrier and the two local files at all 3,108 pupils and 1,036 raw trigrams.
Both full sources retain the two E1 trigrams omitted from the 97-byte Korean ASCII quotation. The fixed omission reproduces every retained byte.
The Chinese article's worked E5 example disagrees with its own digit rows at two of its three trigrams. The published rows match throughout E5.
The result establishes agreement among the checked carriers. The source lineage, cause of the quotation gap and plaintext remain unknown.

## Test as fixed before running

Registered at 2026-12-05T13:03:31Z before opening either derived Eye input or the standalone Chinese and Korean payloads.

- Use the exact S2248-24 column `cv10245623` (current edited body), S2248-2 log at `1339bb57abf0` §1 and any carrier file explicitly linked by that snapshot, W406's archived DCinside quotation and fixed witness, and `data/derived/messages.json` and `data/derived/trigrams.csv`. The two gathering/check notes and exact fetch manifest identify the blocks and sizes, but the prior generated fetch directories are absent from this checkout. Recover only the specifically cited public text if the local blocks are absent. Source labels and lengths alone establish the comparison scope before the Eye data are opened. If Korean §1 supplies sizes or a prefix for a panel but no full public sequence, record each as its own evidence level.
- The prior ledger I2248-10 proposes this comparison. CHECK_2248 distinguishes it from earlier native and English checks. W406 tested the local ASCII carriers and the Korean census and fixed the quotation's deletion pair. W423 adds the full Chinese physical witness and the maximum public S2248-2 positional comparison. The census, range-cardinality selection and the search for possible deletion mechanisms are outside this run.
- Use the common direction numbering centre/up/right/down/left = 0/1/2/3/4. The Chinese patterns are identified by their source pattern numbers and the two sources' uniquely sized panels. Map 1–9 to E1,W1,E2,W2,E3,W3,E4,W4,E5 by the reported 297/309/354/306/411/372/357/360/342 pupils and the Korean E1–E5/W1–W4 size labels. Preserve printed row breaks where available. Where Chinese digits form one continuous block, split at the stated width of 39 with a short last row and advance pairs from row zero. Treat spaces, including ideographic spaces, as separators only within the source-labeled digit blocks. No padding or per-panel offset search.
- In each staggered row pair, visit tile columns 0,3,6,... and read up (upper-left, upper-next, lower-left), then down (lower-right, lower-middle, upper-right), discarding only wholly absent triangles. Use `25a+5b+c` and untrimmed raw framing. Keep first trigram 50 in E1 because the Korean printed opening explicitly includes it, and keep the following shared 66. Convert raw E1 to bytes by +32 for W406. Compare the archived quote literally, then compare exactly once after deleting offsets 61 and 62 (hex `5c 35`) after `AQI`. Fix physical zero-based coordinates from W406 as (5,14),(5,13),(4,14) for offset 61 and (4,15),(4,16),(5,15) for offset 62. Record source-side and reference-side first differences in natural panel, row and column order, including EOF where relevant. Check the entire retained prefix and suffix with no further edit.
- Independently verify Chinese physical digits by a source block parser and a flat digit scanner with per-row counts. Compare those rows to JSON and their forward-packed trigram values and per-triangle details to CSV. Independently invert the CSV digits into physical rows and compare against Chinese digits and JSON. Compare every coordinate if the Korean source supplies physical rows, every trigram if it supplies sequences, and every position of the stated prefix if that is all that is exposed. Source versions and extraction bytes will be pinned for the run. No deduced full sequence will be credited to a source that printed only counts or a prefix.
- Run three deterministic single-E1 perturbations against the same rule: exchange physical rows 0 and 1, transpose direction labels 1 and 2, and remove cell (0,0) from its row while keeping the original following row breaks. Require rejection or an exact mismatch for all three and independent confirmation of the mismatch or geometry defect. Include the unchanged source panel as the positive control. The conclusion requires exact coverage in the one declared panel mapping and framing, with the two E1 trigrams intact in the Chinese physical witness and the exact fixed omission only in the quote among the comparable witnesses. Report the first remaining discrepancy and give the maximum exact matched scope when Korean evidence stops at sizes or the opening. This deterministic identity test has no statistical significance claim.

Source preflight at 2026-12-05T13:07:39Z, still before opening either derived Eye input. The original gather lane retained the S2248-24 HTML under its recorded `generated/gather2248/` directory, which the worker checkout lacks. The exact archived article `bili_cv.html` has nine separate labeled blocks with paragraph-delimited individual rows and its short terminal rows, so no rechunking is called for. Use those HTML paragraphs as the primary route and character-by-character scans of the public Markdown renderings at the `cv` and redirected `opus` addresses for the flat route. The column's worked pattern-9 trigram prefix supplies a separate source-derived check on the convention. The Korean log's cited `noita/data/seq.json` exists at the same commit, has a full integer array for each of the nine panel names, and can be verified against the Git tree blob ID. The log describes upper/lower ordering and the two triangle vertex orders explicitly. The current DCinside post is available as raw HTML. W406 remains the frozen quote input. Comparing two HTML serialization paths with that quote is a corroboration and uses only the exact F2248-3 post. None of these discoveries changes the preregistered decision rule.

### Follow-up 1 — Compare the Korean intermediate coordinates

Fixed at 2026-12-05T13:11:56Z after the main full sequences matched. Read only the pinned log's textual intermediate artifacts `noita/data/eyes.json` and `noita/data/tri.json`, as identified by its extraction section and the same public Git tree. Pin each to its Git blob. Use read-only text from the named extraction stages only if needed to interpret their schema. Compare published coordinates and pupil directions to the independently parsed Chinese rows wherever available. For pixel coordinates, predeclare a per-panel origin at the topmost row's leftmost pupil, with 12 px horizontal and vertical steps and a 6 px lower-row shift if the source confirms these units. For grid coordinates, use the source's row and column fields directly. Retain the origin and use the same transform for all cells of that panel. Where a triangle exposes explicit digits and/or coordinates, verify the supplied sequence order and value and, where possible, the original pupil directions. Use independent order-invariant coordinate comparison and a raw-order packing comparison. Record every mismatch, missing panel, or unconfirmed axis separately. This tests whether the published intermediate data themselves corroborate the complete sequences and the two gap sites. It leaves independence of image acquisition and the 2021 post's own input open.

Schema preflight at 2026-12-05T13:13:19Z. The Korean `eyes.json` supplies sorted row lists and a row's horizontal pixel offset `x0` from the panel's leftmost pupil. Its published `grid.py` confirms 12 px between cells within a row and drops absolute vertical positions. Compare row ordinals with `x2 = x0/6 + 2c`, check the top-row origin is 0, and leave vertical pixel spacing untested. The published `tri.py` labels two-upper triangles D and two-lower triangles U and stores the lower digits left then right. The published `seq.py` reverses those first two U digits to form the clockwise read. Verify both steps with our own code, using the checked artifacts as read-only data.

### Follow-up 2 — Localize the Chinese worked-example conflict

Fixed at 2026-12-05T13:11:56Z after the forward audit showed a discrepancy in the article's three example trigrams for pattern 9. Compare the three printed groups with the published E5 first three triangles and locate each mismatch by physical coordinate. Check all 72 settings from independent up/down vertex permutations (6 each) and up-first versus down-first within each existing tile, keeping coordinates and row order fixed. Separately test digit-multiset conservation over the canonical nine-pupil footprint, which is necessary even for unrestricted rearrangement of those pupils. Find every exact match to the printed three-label run among the 1,018 consecutive raw trigram windows of length three in the nine complete panels, without crossing boundaries. Check the article's unnumbered worked digit rows against the numbered panel of the same pupil count with both parsers as a positive source-local example. Treat these menus as deterministic localization checks. Only an exact full-example match could establish an alternate reading within a menu, and no diagnostic can change the original panel comparison.

### Follow-up 3 — Test another physical partition or a jump within the first E5 row pair

Fixed at 2026-12-05T13:16:59Z after the 72 same-tile variants failed. Allow every elementary triangle within each already paired row. An elementary triangle has three consecutive staggered half-column positions occupied by two pupils in one row and one in the other. Count exact covers of the occupied positions, allowing each position once and preserving original pair boundaries. Compute all 43 row-pair cover counts via a minimum-uncovered-coordinate recurrence. Independently prove the forced-leftmost rule and verify its predictions over every one of the 4,096 occupancy masks on 12 positions, using a distinct subset-sum dynamic program over candidate triangles. On E5's first pair, test the most permissive within-pair sampling of three elementary triangles, with independent vertex orders for each and no coordinate reuse. The first group is anchored at the left edge, and the next two may skip or jump over arbitrary positions. Report both the possible sites for each printed digit multiset and all disjoint left-anchored witnesses. Use the actual canonical prefix as a positive control on the same enumeration. This bounds alternatives to the printed example while preserving geometry and published digits. It leaves routes across row pairs and unpublished source versions outside scope.

### Follow-up 4 — Bound the Korean files' public revision scope

Fixed at 2026-12-05T13:19:27Z after confirming the three Korean artifacts agree. Use the pinned Korean GitHub repository only. Starting at the S2248-2 commit, traverse its public commit ancestry and examine tree entries for exactly `noita/data/eyes.json`, `noita/data/tri.json` and `noita/data/seq.json`. Set a cap of 16 ancestor commits and report any truncation. Independently compare the enumeration against the public path-history endpoint for each artifact. Exact identity of Git blobs extends the comparison to every verified identical revision. If two committed blobs differ, allowlist only those alternate texts, compare them under the same schema and report the first difference. Commit metadata dates the recorded versions in that repository. Earlier image acquisition and the state of the 2021 ASCII quotation on its first publication remain unknown from this test.

## What was run

The source-only check saw nine Chinese blocks, nine Korean arrays, an explicit ten-trigram Korean prefix and a 97-byte archived quotation. The forward and independent inverse comparisons were scheduled at 2026-12-05T13:11:27Z. The five stages ran in Python 3.9.6 with standard-library dependencies. The final replay took about 0.99 seconds including interpreter launches, with 0.381 seconds measured inside the scripts.

~~~sh
python3 -B scripts/work/W423/audit.py
python3 -B scripts/work/W423/replay.py
python3 -B scripts/work/W423/follow_up.py
python3 -B scripts/work/W423/paired_cover.py
python3 -B scripts/work/W423/history.py
~~~

The scripts use the preserved text inputs in `generated/work_W423/`. The primary Chinese copy, `archived-bilibili.html`, is the exact read-only copy of `../NoitaEyePuzzle-lane3/generated/gather2248/bili_cv.html`. The direct article route returned a verification page during W423. The two public Markdown renderings at the `cv` and `opus` addresses match the archived HTML's digit paragraphs and row breaks. The independent replay also extracts the rows from the archived page's embedded JSON. The page labels the body as edited on July 6, 2025. Its embedded publication timestamp is 2021-03-12T05:46:41Z, one second later than the author API timestamp in CHECK_2248. Neither timestamp dates the exact current digit text. [Bilibili column](https://www.bilibili.com/read/cv10245623) · [Redirected article](https://www.bilibili.com/opus/501178020081150100)

The Korean log and data are from commit `1339bb57abf03f5ec88d58bdcc433aea6eac61e6`. The script checks the Git blob IDs from the public tree and computes SHA-256 for the local copies. The ASCII quote uses W406's frozen bytes and was also read from both the displayed post HTML and the same page's structured `articleBody`. The five compact receipts total 39,693 bytes and preserve the declared settings, input digests, controls and disagreements. The primary receipt's row digests use numeric pupil bytes joined by a single newline byte per row boundary, and its trigram digests use numeric label bytes in raw order. All temporary source copies stay under the ignored W423 directory. [Pinned Korean log](https://github.com/Neontree0720/lumencrypt-research/blob/1339bb57abf0/noita/RESEARCH.md) · [Pinned arrays](https://github.com/Neontree0720/lumencrypt-research/blob/1339bb57abf0/noita/data/seq.json) · [DCinside post](https://gall.dcinside.com/mgallery/board/view/?id=aoegame&no=17338062)

Receipts cover the [forward audit](../../results/work/W423/audit.json), [inverse replay](../../results/work/W423/replay.json), [physical intermediates and E5 example](../../results/work/W423/follow_up.json), [triangle covers](../../results/work/W423/paired_cover.json) and [Korean revision history](../../results/work/W423/history.json). A final cross-receipt check verified all totals, the three exact E1 gap coordinate witnesses, the independent control results, the input pins and the artifact budget.

## Results

### Complete carriers

The one registered panel mapping and raw framing matched every physical coordinate and every trigram. The table gives all printed row counts in compressed form. For example, `39 × 6, 32, 31` means six rows of 39 pupils followed by rows of 32 and 31 pupils. The Korean log's ten-number E1 opening matched the first ten Chinese trigrams, including raw index 0.

| Chinese pattern | Panel | Row counts | Pupils matched | Trigrams matched |
|---:|:---|:---|---:|---:|
| 1 | E1 | 39 × 6, 32, 31 | 297 | 99 |
| 2 | W1 | 39 × 6, 38, 37 | 309 | 103 |
| 3 | E2 | 39 × 8, 21, 21 | 354 | 118 |
| 4 | W2 | 39 × 6, 36, 36 | 306 | 102 |
| 5 | E3 | 39 × 10, 11, 10 | 411 | 137 |
| 6 | W3 | 39 × 8, 30, 30 | 372 | 124 |
| 7 | E4 | 39 × 8, 23, 22 | 357 | 119 |
| 8 | W4 | 39 × 8, 24, 24 | 360 | 120 |
| 9 | E5 | 39 × 8, 15, 15 | 342 | 114 |
| | **Total** | **86 rows, 43 pairs** | **3,108** | **1,036** |

The full Korean `eyes.json` supplied every row and direction. Its horizontal origins alternate between 0 and 6 pixels in all 43 row pairs, with 12 pixels per column. `tri.json` agreed on all 1,036 face labels and triples after the declared U-vertex reversal. Converting the triples independently reproduced every value of `seq.json`. This directly attests the coordinates in the Korean row artifact in addition to the inverse projection from its numeric carrier.

| E1 control | Changed physical cells | Outcome at the trigram level |
|:---|---:|:---|
| Unchanged | 0 | All 99 match |
| Swap rows 0 and 1 | 60 | 25 trigrams differ, starting at raw index 0 (`17` versus `50`) |
| Transpose directions 1 and 2 | 131 | 83 trigrams differ, starting at raw index 0 (`25` versus `50`) |
| Delete pupil (0,0) and close that row's gap | 31 | Incomplete pair-0 triangle at tile column 36, with its vertex at (0,38) absent |

### E1 quotation

The literal mismatch starts at zero-based offset 61, just after `AQI`. The 99-byte raw carrier has hex `5c 35 3a` there and the 97-byte quotation has `3a`. Deleting exactly offsets 61 and 62 gives a 61-byte prefix and then a 36-byte suffix that both agree exactly. Independent inversion confirms the following physical coordinates. Both published full sources preserve the six pupils.

| Raw offset | ASCII+32 byte | Trigram value | Clockwise digits | Zero-based (row, column) in digit order |
|---:|:---|---:|:---|:---|
| 61 | `5c` (backslash) | 60 | `220` | (5,14), (5,13), (4,14) |
| 62 | `35` (`5`) | 21 | `041` | (4,15), (4,16), (5,15) |

I read both complete ASCII renderings as ciphertext and checked their byte alignment. The displayed and structured post text carry the same omission. The fixed alignment gives the same-carrier verdict for the published versions compared here.

### Chinese E5 worked example

The prose example gives `113 031 142` (decimal `33 16 47`). The article's E5 rows and both complete carriers give `113 231 010` (decimal `33 66 5`). The first conflicting digit is at raw trigram 1, vertex 0, physical row 1 and column 2 (`x2=5`). The rows there give `2` and the printed example gives `0` under the declared convention. All three digits of raw trigram 2 differ under that convention, at (0,3), (0,4) and (1,3).

The first nine pupils include two zeroes and zero fours. The example has one zero and one four, so merely reordering those nine pupils cannot reproduce it. Zero of 72 fixed-tile order settings and zero of 1,018 consecutive raw trigram windows returned the printed example. The actual row-derived prefix returned at E5 raw index 0 as the positive window control. The separate unnumbered 372-pupil sample in the article reproduced all ten W3 rows.

All 43 row pairs have exactly one elementary triangle cover. Within a consecutive occupied run, the leftmost remaining pupil can only start a triangle at its own position, which then consumes the next two positions. A run can therefore be covered if its length is divisible by three, and its cover is forced. The independent subset dynamic program and the recurrence agreed on all 4,096 tiny occupancy masks, with 60 coverable and 4,036 unfillable. In E5 pair 0, arbitrary skips and independent vertex permutations can reproduce the written triples at 35 disjoint triples of sites among 76 elementary triangles. The nearest starts are 0, 11 and 23 by half-column, compared with 0, 3 and 6 for the canonical prefix. The skips demonstrate that a match to those three groups alone does not identify a traversal.

### Korean version bound

The pinned commit has four ancestors. Each of the three carrier files is absent at the root and has one identical blob ID across the four revisions where it exists. The three independent path-history responses name the same introduction commit, `685fcac8ced88bd559f938d7074cc4127905b833`, timestamped 2026-11-30T13:11:35Z. The verdict consequently covers the available Git revisions of these carrier files through the pinned S2248-2 snapshot. [Introduction commit](https://github.com/Neontree0720/lumencrypt-research/commit/685fcac8ced88bd559f938d7074cc4127905b833)

## Limits

Exact identity applies to the edited Chinese source body, the specified Korean Git files and the local corpus. The 2021 Korean post's original submission bytes, underlying source panel and possible text processing before the stored HTML remain unknown. The two HTML renderings are serializations of one post. Artifact agreement leaves common-source lineage and acquisition independence open. The Korean row artifact specifies vertical order and horizontal offsets, with no vertical pixel coordinates.

The E5 comparison fixes the printed panel label, pupil numbering and paired rows. The difference is in the worked example under those rules. The article's intended reading across row pairs and the reason for the example discrepancy remain unknown. The elementary-cover argument applies within a row pair. Exact equality and deterministic controls provide a provenance finding, with the cipher mechanism and plaintext still unknown.

The available text is exhausted within the item's scope after the independent coordinate checks, the exhaustive paired-row alternative and the public Git version check. The exact Wayback lookup returned no capture for the Korean post or the Chinese column URL, and the linked Chinese diagrams were unavailable through the public browsing tool. Further work on cause or dating requires an earlier source artifact or the diagram itself. The item ended before the hour to avoid repeating the same comparison.

## Next

- If an early public copy of the exact DCinside post becomes available, compare its stored quote bytes and date with W406 and W423. Allow 20–30 minutes.
- If the column's exact ordering diagram becomes viewable, transcribe its first three triangles by hand and test that declared route once against the nine archived row blocks. Allow 15–25 minutes.

WORK_SUMMARY id=W423 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=22
