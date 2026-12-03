# W070 — Whole-line variation around a Finnish speech formula (Codex worker, GPT-6.2 Sol, 2026-12-03T10:25:45Z–2026-12-03T10:44:58Z UTC)

## Result

The first three runo-3 occurrences gave zero 25–34-letter whole-line island matches in either comparison. No signed shift was available to replay.
The four eligible Eye atlas pairs change offset by +5 or −1 glyphs. The shortest normalized line in this edition has 10 letters.
The complete edition supplied zero exact source placements for all 75 length-feasible atlas shapes, even after allowing both ends of each island to be trimmed and the printed source spans to overlap.
The edition supplies hundreds of strict whole-line edits when islands can be any one or two lines. The fixed result is limited to the exact normalized verse geometry and the one-letter-per-glyph assumption. The Eye cipher and plaintext remain unknown.

## Test as fixed before running

Frozen 2026-12-03T10:26:42Z, before extracting the formula neighborhoods or comparing changes with the atlas. The work item supplies one hypothesis and one edition. F2134-2 through F2134-4 describe recurrent formulas, stable line clusters and whole-line repeats. F2253-4 points to the exact speech formula in runo 3. The first three exact standalone occurrences are the only primary source menu. Use the local Project Gutenberg 7000 Finnish snapshot and up to six verse lines each way. Drop nonverse section material and blank lines. NFC-normalize, uppercase, and retain only A–Z, Ä and Ö within each complete line. Match the normalized formula exactly. Use the formula start as coordinate zero separately in each window.

For each of 1 versus 2 (training) and 1 versus 3 (held out), enumerate all starts and ends of consecutive complete lines with 25–34 normalized letters, inclusive. An island matches when its tuple of normalized lines is identical, including internal boundaries. For every ordered pair of matched islands, require the early end to be at or before the late start in both windows. Each island's displacement is its start in the second window minus its start in occurrence 1. The signed change is late displacement minus early displacement. Require a nonzero change and a contiguous block of one or two complete intervening lines on the side with the longer gap whose normalized length is the absolute change. This is a length witness. The other gap may differ in wording. Count each positional island pair once, retaining all qualifying intervening blocks.

Extract only the first two neighborhoods for training. Seal their positional witnesses and unique signed changes in a timestamped, hashed receipt before extracting or scoring occurrence 3. Held-out replay requires a qualifying 1-versus-3 pair at a signed change sealed from 1 versus 2. Island identity beyond the shared formula is free in the held-out comparison. Keep overlap between printed windows visible. This is a prediction across occurrences in one edition.

Use only the 18 published atlas interval rows for the Eye comparison. Orient each body pair in natural order. Require the same two bodies and two nonoverlapping intervals in the same forward order on both sides. Compute their signed offset change by the same start-coordinate subtraction. The statistic is the number of these eligible atlas pairs whose signed change belongs to both observed source menus. Zero held-out replays closes the fixed pilot. A source-geometry lead requires at least one held-out replay, at least one matching atlas transition and an inclusive Monte Carlo upper tail at or below .05. Otherwise a replay without the required atlas evidence remains source-only.

Run one hand-planted two-island case containing a complete inserted verse line, and 199 seeded null triples (Python Random seed 700003070). Independently permute lines before and after the anchored formula in each window, retaining each line multiset, the formula and its index. Relearn changes on shuffled windows 1/2, score shuffled 1/3, and apply the same atlas statistic. Include ties and the observed statistic using (1 + null scores at least observed) / 200. This is one joint-menu statistic, with no separate p-value selected by delta, direction or width. Report source and atlas candidate counts, and whether the planted control actually exercises both signs through swapping the windows.

Targeted searches found I2134-1 still marked untested. The closest prior work is the fixed Kalevala opening-tree and word-start crib screens, and the edited character/word templates and offset inference in RELATED_TEXT_MODELS_20261025.md. Those did not measure complete verse-line islands around the first three occurrences of one formula with a sealed offset-change prediction. The atlas already independently establishes its input intervals. The single printed illustrative offset in its prose was visible during input discovery. No test used raw glyphs, plaintext assignments or a fitted key.

Read allowlist for the primary test includes the work/rules/state/data documentation, IDEAS and research map for targeted overlap, GATHER_2134, GATHER_2253 F2253-4, CHECK_2134, the fixed local Finnish snapshot and the published atlas note. W070 writes are restricted to this note and its assigned script and result directories.

### Follow-up 1 — Independent replay, order-free control and gap capacity

Frozen 2026-12-03T10:29:46Z after the primary receipt. Independently parse the verse and atlas using separate algorithms. Recompute island matches with character boundaries and internal line breaks. Recompute offsets by subtracting gap widths. Recompute the published coordinates against the two named derived Eye files, omitting cell 0 in atlas coordinates, and verify all 18 row cores with full equality relations. Recalculate transition counts and the 199 primary null scores. A disagreement suspends the affected conclusion. Check the positional witness comparison on synthetic windows including insertion, deletion, two-line blocks and repeated lines before using it on the real inputs.

For a second, more permissive control, forget order and anchor position altogether. Enumerate subsets of the shared line multiset (including shared multiplicities) for each primary comparison. If no subset sums to 25–34, no ordering of those particular lines could supply even one matching island. This is a finite support check and has no p-value.

Separately test the complete normalized verse in this edition, keeping runo boundaries, for lengths of single lines and consecutive two-line blocks. Check if these lengths can realize the magnitude of either published transition. As an alternative, allow a different block of one or two whole lines on each side and use exact gap lengths on both sides. Check full atlas intervals first, then all paired inward trims of core endpoints that preserve at least 25 matched characters per core. The two sides of each island are trimmed by the same amount at its edge facing the gap. If any trim admits both gap lengths, report a length-only possibility. If none does, close that replacement geometry for the checked edition and atlas menu. These capacity tests assume one normalized letter per glyph and that both inter-island gaps are entirely whole-line material.

### Follow-up 2 — Same formula across the edition, with runos held out

Frozen 2026-12-03T10:33:02Z before counting or scoring whole-edition formula occurrences. Keep the same normalization, exact formula, radius six and 25–34 width menu. Enumerate all anchors in odd-numbered runos for training, seal, then enumerate even-numbered runos for testing. Compare every source-ordered pair within each split, including pairs in one runo and pairs in different runos. The primary three neighborhoods are already exposed and the two splits do not share physical lines. The split supports an edition-level source comparison.

Keep two explicit edit types. For a strict insertion or omission, require that deleting one or two consecutive full lines from the longer inter-island gap leaves exactly the other gap, including line boundaries. For replacement, require the entire gap on each side to be one or two full lines, and the lengths to differ. For each type, train all signed changes and score the number of held-out occurrence pairs with at least one witness of that type and signed change. Count a held-out pair at most once in the union statistic. Report original arithmetic witnesses as a descriptive comparison. A source generalization lead in this expanded screen requires a nonzero replay count at inclusive upper tail at or below .05. It cannot change the primary W070 decision.

Use 199 matched real-context nulls (seed 700003072). In each runo replace each observed anchor with a new center whose line has the same normalized length and the same before/after clipping. Draw without replacement within strata, preserving the number of anchors per runo. Eligible null windows cannot intersect any real formula window. Replace only the center line with the normalized formula. This preserves substantial natural line order around a forced center. Recompute the complete train/test statistic for every null. If an observed stratum lacks enough eligible centers, record the missing design rather than substitute another null. Separately report any strict replacement witness that equals the four-dimensional length geometry of a feasible trimmed atlas pair (early width, gaps on each side, late width). Keep atlas matches descriptive in this follow-up.

### Follow-up 3 — Test the surviving replacement geometry and the radius limit

Frozen 2026-12-03T10:35:59Z. The full-edition gap test leaves some trimmed W4/E5 settings length-compatible. Test whether any actual pair of complete-line source passages anywhere in this edition has two verbatim, boundary-preserving islands of those exact widths separated by one or two consecutive lines on each side at the exact required gap lengths. Drop the formula anchor as a permissive control. Keep each span inside its runo, require the two source spans to be physically disjoint, and allow either physical ordering in the edition since the atlas fixes only within-body order. Join by both full island tuples and by shape. Replay the search by enumerating the islands before the gaps. A zero closes this specific normalized-edition replacement construction even with the formula restriction removed. A hit would certify only a source pattern that fits those lengths.

Independently replay the whole-edition formula experiment at radius six for all unordered occurrence pairs, including previously ungraded odd/even crossings as a descriptive diagnostic. Then test the largest radius once at 24 lines on either side of the same formula. Index matching islands and find the minimum radius of each qualifying strict insertion or replacement, with full positional witnesses. Require disjoint printed source spans and separately count witnesses enclosing the formula on both sides, so overlapping neighborhoods cannot supply duplicated print as corroboration. Record the exposure-aware radius distribution and independently replay the first witness of each edit type per radius, if present. This is a finite sensitivity and capacity check with no new significance decision.

### Follow-up 4 — Natural benchmark separating formula location from island widths

Frozen 2026-12-03T10:38:26Z. Look for strict whole-line edits in the same edition even when they do not have the atlas geometry. Enumerate each exact pair of whole-line islands in the original 25–34 band and, as a second fixed source-only menu, any one- or two-line islands regardless of their width. Compare nonoverlapping physical source spans with verbatim island tuples. Keep the two-sided replacement rule from Follow-up 2. For strict one-sided insertion or omission, allow up to six unchanged gap lines on the shorter side and one or two consecutive inserted lines on the longer side. Menu enumeration therefore visits gaps of zero through eight lines. Count a witness once per edit type, source-position pair and width menu. Report separately the subset that can be covered by distinct exact formula occurrences of radius 24, plus their minimum radius and whether the formulas are inside both witnessed spans. This separates failure of the fixed width band from failure of the formula neighborhoods to supply any natural full-line edits. Test the indexed join on planted exact replacements, true repeated gaps, same-length false insertions and shared physical spans. The extra menu changes only the source benchmark, with no new atlas statistic or Eye lead.

The benchmark audit was fixed at 2026-12-03T10:40:49Z. Independently index repeated late islands, find earlier islands by end boundary, and join strict insertions by exact shortened gap tuples. Recount replacements, distinct printed spans, signed changes and formula-radius counts. Replay all reported benchmark totals before interpreting the width comparison.

### Follow-up 5 — All aligned subintervals, including overlapping printed spans

Frozen 2026-12-03T10:42:33Z. Close the remaining endpoint case in Follow-up 3 by trimming either end of either aligned island symmetrically across its two bodies, retaining width 25–34. Use only the four qualifying atlas pairs already enumerated. Remove the disjoint-printed-source-span condition for this upper bound. Recount each geometry by independent trim-budget and start/end enumerations. Search every shape that has admissible whole-line gap lengths for two exact source islands anywhere in the edition. For each atlas pair also bound the maximum possible gap and hence the number of complete gap lines. Exclude only the resulting one-letter-per-glyph, whole-line geometry if every allowed shape lacks a printed match. Preserve the primary decision.

## What was run

Python 3.9.6 with its standard library, serially from the repository root. The source is the local Finnish 1849 edition in `data/reference_texts/kalevala_finnish_pg7000.txt`. Published atlas coordinates are in `values[1:]`. The only raw Eye access was the independent recount of the two allowed derived files. No key search or decryption ran.

| Stage | Script under `scripts/work/W070/` | Receipt under `results/work/W070/` | Elapsed compute |
| --- | --- | --- | ---: |
| Fixed pilot, train and score | `verse_islands.py` | `TRAIN_SEAL.json`, `PRIMARY.json` | 0.008 s + 0.057 s |
| Character-cut and physical replay, exact order-free control | `independent.py` | `INDEPENDENT.json` | 0.442 s |
| Whole-edition formula, odd-train and even-score | `edition_formula.py` | `EDITION_TRAIN_SEAL.json`, `EDITION_HOLDOUT.json` | 0.516 s + 0.511 s |
| Exact source placement, six-line replay, radius 24 | `placement.py` | `PLACEMENT.json` | 0.537 s |
| Whole-line source benchmark and independent replay | `natural_benchmark.py`, `benchmark_replay.py` | `NATURAL_BENCHMARK.json`, `BENCHMARK_REPLAY.json` | 0.933 s + 1.339 s |
| All aligned atlas trims | `all_trims.py` | `ALL_TRIMS.json` | 0.913 s |

To regenerate in a fresh W070 output directory, run the scripts in table order with `python3 -B` and `--utc "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"`. For the two staged scripts place `train` and then `score` before `--utc` in separate commands. Each run creates a new receipt and refuses to replace one. All nine fresh replay receipts agreed field for field after removing clocks, runtimes and the hashes of timestamped training receipts. The training-receipt hashes verified independently in each run.

## Results

### Fixed pilot

| Comparison | Formula file rows | Eligible full-line windows on each side | Matched islands | Ordered island pairs | Qualifying changes |
| --- | --- | --- | ---: | ---: | --- |
| 1 vs 2, training | 943, 955 | 2, 0 | 0 | 0 | ∅ |
| 1 vs 3, held out | 943, 969 | 2, 0 | 0 | 0 | ∅ |

Read all three formula contexts. The first two share one physical printed row at their edges, row 949. The third shares no file rows with either. The first two introduce Joukahainen and the third introduces Väinämöinen. The training receipt was written at 2026-12-03T10:28:57Z with SHA-256 `2a34b0d94b2c4ea4715c6569f2f6d271395434291780f6aeea5d779fbdb32a99`. Held-out scoring began at 2026-12-03T10:29:01Z.

The hand-placed 18-letter verse insertion was recovered as +18 and as −18 with the sides reversed. Changing one letter in a copied island removed the witness. The independent character-cut route agreed on 400 synthetic position menus, including one- and two-line insertions and omissions and repeated-line cases. It verified all 18 published cores and their immediate maximality using 515 aligned core cells and cross-checked all 1,027 post-marker glyphs between the derived files.

| Eye pair and cores | Offsets | Inter-island gaps | Signed change |
| --- | --- | --- | ---: |
| W1/E2 P03 → P04 | +5 → +10 | 3, 8 | +5 |
| W4/E5 P18 → P15 | −1 → −2 | 1, 0 | −1 |
| W4/E5 P18 → P16 | −1 → −2 | 7, 6 | −1 |
| W4/E5 P18 → P17 | −1 → −2 | 8, 7 | −1 |

These are four catalogue placements over two body pairs. The last three are overlapping alternatives for the same late core. The observed joint score was 0. All 199 primary nulls also scored 0, for an inclusive tail of 200/200 = 1.00. The independent scorer recounted the same null scores. The order-free control explains the degeneracy. Shared line lengths were 19/22/23 in training and 20/22 in holdout. No subset of the shared lines has a total length in the 25–34 band.

### Follow-ups

**Gap capacity.** The 50-runos inventory contained 22,795 normalized verse lines, with minima of 10 letters for a line and 22 for two consecutive lines. Neither absolute atlas change can be the length of one or two whole lines. No complete atlas interval pair has two admissible nonempty gap lengths. Allowing inward trims on the gap-facing edge added 55 length-feasible settings across the three W4/E5 alternatives. Two enumeration orders found zero edition-wide source placements even on a single side of those settings.

**Held-out runos and radius.** The odd split had 95 anchors and 4,465 pairs, giving four matching island positions and three ordered pairs. The even split had 91 anchors and 4,095 pairs, giving one matching position and zero ordered pairs. Neither split supplied a signed whole-line edit under any of the fixed criteria. The other 8,645 cross-split pairs had zero matching islands at radius six. The matched natural-context null did not run. Runo 38 needed 12 equal-length centers with windows disjoint from the real formula windows and supplied eight, so there is no expanded-test p-value. Increasing the radius once to 24 and indexing all 17,205 unordered formula pairs yielded 119 matching island positions and 60 ordered pairs, with zero strict edit witnesses.

**Natural benchmark.** The two join implementations agreed on the inventory, positional counts, signed changes and minimum radii.

| Source width menu | Disjoint equal-island pair candidates | Strict insertion/omission witnesses | Strict replacement witnesses | Within 24 lines of distinct formula anchors, insertion/replacement |
| --- | ---: | ---: | ---: | ---: |
| 25–34 letters | 13 | 0 | 2 | 0 / 0 |
| One or two complete lines at any width | 12,978 | 434 | 586 | 148 / 124 |

Read the two 25–34-letter witnesses in runo 46. They reuse the same couplet as both islands with different two-line gaps and signed changes −2 and +2. The high counts in the wider menu are positional witnesses and can share verse material. One source example read in runos 3 and 7 repeats `Vaka vanha Väinämöinen` and the speech formula, with a 19-letter line inserted before the formula in runo 7. These islands are 20 and 22 letters. The strict replay verified both this length-sensitive source example and the complete benchmark.

**All aligned trims.** Two trim enumerations agreed across 400 synthetic geometry comparisons and all four actual atlas pairs. They produced 2,985 paired trim settings in all. W1/E2 retains a maximum first-side gap of eight glyphs, below one normalized line. The W4/E5 sides admit at most one full line each because every possible gap is at most 19 glyphs. There were 75 distinct shapes with admissible lengths across the three W4/E5 alternatives. Both source placement implementations found zero complete placements for either side of any shape, hence zero paired matches even when the printed spans were allowed to overlap.

## Limits

The fixed pilot covers one prepared edition, one normalized formula, the first three occurrences in runo 3, radius six and the published 25–34-cell atlas. The broader finite checks still use that edition and exact whole-line equality. Exact atlas translation also requires one normalized letter per glyph and whole-line inter-island gaps. Other editions, independently performed variants, partial-line copies and different source-to-glyph units remain open. No Eye plaintext was assigned, and the unknown-key gate was untouched.

The within-edition question was exhausted before an hour. It had been tested at all formula occurrences, with wider natural source units, and with every aligned atlas trim including overlapping printed spans. A useful extension now requires either a new attested source or a different mapping from verse to glyphs.

## Next

- Use two or more independent singers of one predeclared SKVR type. Freeze one normalization and hold out singers while comparing the exact line-edit geometry against matched unrelated-song windows. Allow 2–4 hours, chiefly for source curation.

WORK_SUMMARY id=W070 verdict=NOTHING readable=no gate=none eye_data=yes minutes=19
