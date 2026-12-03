# W074 — Price conflicts in near-miss passage windows (Codex worker, GPT-6.2 Sol, 10:53:10–11:14:46 UTC, 2026-12-03)

## Result

The registered target-shift screen found zero one-cell near-matches in 72 eligible windows. All 72 already need at least three changes in the portion that overlaps the original exact target core.
An expanded sweep found zero one-cell near-matches in 1,031 eligible windows elsewhere in the same target bodies.
At the original alignment, two of 24 eligible eight-cell boundary windows extend their exact core after one incompatible cell is removed. They are P11 on E4/E5 and P18 on W4/E5.
The whole-menu tail was .030 against rotations that reproduced the original atlas catalogue and earlier-body cuts, and .0025 against catalogue-matched permutations preserving within-run equality patterns.
This is a conditional structural lead. The cipher, plaintext and cause of the two boundary defects remain unknown.

## Test as fixed before running

Primary protocol written at 2026-12-03T10:55:07Z, before reading the derived glyph streams or computing Eye or null distances.

- Use the published P01–P18 table in `notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md` and the numeric values in `data/derived/trigrams.csv`. Coordinates are zero-based, half-open in body `values[1:]`. Read the CSV in the natural order E1,W1,E2,W2,E3,W3,E4,W4,E5 and verify its values against the separate derived JSON. The atlas's 18 unshifted cores must all be exact in both directions. The read-only check replaces `scripts/corpus.py`'s normalizer, which writes shared derived files.
- Per row keep the source interval and width fixed. Test target starts displaced by −2, −1, +1 and +2 from the printed target start, a menu of 72 rows. Drop out-of-body rows first, then rows with fewer than two distinct labels occurring at least twice on either side, then cost-zero exact isomorphs. Count overlapping atlas IDs separately in the menu but count hit body pairs by their distinct natural-order endpoints.
- The integer cost is width minus the weight of a maximum-weight bipartite matching on observed source–target label-pair counts. Zero-weight or dummy edges only complete the square matrix. Matched positive edges must induce a partial bijection and reproduce the score on the original cell pairs. Independently enumerate cell pairs in ascending lexicographic order (first physical source index, then second; target indices have the same ordering). Accept a witness if exactly one side has equal labels and neither of its two positions is already used by an earlier witness. Every such disjoint conflict requires its own incompatible cell. Retain the witness coordinates and one optimal deletion set for each eligible Eye row.
- Before Eye scoring, compare weighted matching with exhaustive bijections over complete tiny alphabets, including exact relabelling, planted cost-one and unrelated examples and a complete alphabet-three no-double cross-product through length five. Independently replay the primary result as minimum vertex cover of the cell-conflict graph: a deletion set is sufficient iff it meets every conflict. Verify the Eye and null dispositions and distances by this second route. No matching-distance threshold other than cost one is used for the primary decision.
- For each of 399 packets, independently per body draw a left rotation uniformly from offsets for which rotating its zero-based suffix `body[24:]` preserves no adjacent equalities across the fixed-prefix join and within the rotated suffix. Offset zero is included if admissible. Use `random.Random(74012026)`, natural body order in each packet, and the same 72 coordinates, exclusions and score for every packet. Pre-enumerating the legal rotation offsets is equivalent to uniform rejection sampling and avoids retry limits. The rotations preserve body lengths, counts, the first 24 body cells and the suffix's circular order.
- Score the fraction of eligible menu rows with cost one, using zero for an empty menu. The whole-menu inclusive upper tail is (1 + number of null fractions at least the Eye fraction) / 400. A lead requires cost-one hits in at least two distinct body pairs and tail ≤ .05. Zero cost-one hits closes the stated near-miss signature. A positive hit count missing either lead condition is UNCLEAR. The fixed-atlas rotation comparison does not account for the original selection of exact cores.
- Prior overlap was checked with targeted terms in `notes/IDEAS.md` and `data/research-map.json`, with audit rows I2240-6 and I2240-19 in `notes/check/CHECK_2240.md`. The atlas tests exact cores and maximal flank extensions at the original alignment. The step 814 certificate uses absence of forward/inverse conflicts to reconstruct exact maximal intervals. The targeted checks found no prior run of best-bijection costs and disjoint lower bounds on this fixed neighboring menu.

### Follow-up 1 — Can the anchor itself forbid a hit?

Fixed at 2026-12-03T10:59:40Z, before running the overlap audit. The original exact target core fixes all but one or two of the cells in each shifted target window. For every in-body row in the same 72-row menu, drop the newly entering one or two aligned cells and compute the exact minimum cost on the remaining overlap. The overlap cost is a lower bound for every completion of the entering cells, even if those cells can use arbitrary glyphs. Audit it with both Hungarian assignment and conflict-graph cover. A floor of at least two certifies that a one-cell hit is impossible even if the entering glyphs and their repeat counts change. For floors zero or one, enumerate legal no-double completions of the entering cells from alphabet 0–82, keeping adjacent outside cells fixed. Count a row as capable only if some completion meets the original repeat filter and has full cost one. Test the completion route on tiny anchored cases that can and cannot reach cost one. The result is a feasibility calculation on the selected atlas.

### Follow-up 2 — Does an isolated defect end an exact core?

Fixed at 2026-12-03T11:01:48Z, after the primary and overlap results and before computing any fixed-core flank costs. Keep each original alignment and its partial bijection fixed. Consider the eight immediately adjacent aligned cells to the left and, separately, to the right for each atlas row, a 36-direction menu. Require both intervals in-body. The one-defect prediction holds for a flank if it costs exactly one to retain the whole core and as much of the flank as possible under one bijection. The first outward cell already conflicts with the atlas core by construction. Thus a hit means the next seven positions are all compatible after that known obstruction is deleted. Compute exact cost by removing conflicts forced by the core map, then assign surviving new-to-new labels. Replay by exhaustively checking deletion subsets of the eight flank cells under direct forward and inverse dictionaries. Use anchored clean, single-defect and multi-defect controls.

Freeze the first 24 body cells, the union of all atlas cores, and the first outward aligned position on both sides of each core wherever that aligned position exists on both sides. The last condition preserves the observed maximality conflicts. Randomize independently within each remaining contiguous free run, preserving its labelled histogram and rejecting adjacent doubles at both fixed joins and inside the run. Use two 399-packet references. The first chooses uniformly from legal circular left rotations of each run, including zero, with seed 74022026. The second rejection-samples uniform permutations of the run with seed 74032026, at most 10,000 attempts per run per draw. Use natural body order and ascending run starts. Unsuccessful reference generation stays UNKNOWN. A flank is eligible for tail grading when at least one of its cells can change under a legal run rotation. This fixes eligibility across the observed and null packets. Record costs of wholly invariant in-body flanks separately. Score numbers of cost-one hits in the entire eligible 36-direction menu, with inclusive add-one tails. A follow-up lead requires hits in at least two distinct body pairs and both tails ≤ .05. Zero hits closes this isolated-boundary hypothesis at eight cells. Other positive counts are UNCLEAR. Neither reference conditions on the full original atlas search.

### Follow-up 3 — Sweep the rest of each atlas row's target body

Fixed at 2026-12-03T11:04:36Z, before opening any candidate at a new target start. Follow-up 1 makes the original four phases incapable of detecting a one-cell approach even with arbitrary entering labels. Keep each atlas source span, target body and width fixed, and test every in-body target start at or beyond body cell 24. Exclude the atlas row's original target start and its four primary neighbors. Also exclude a candidate if it overlaps any atlas core on the same pair of bodies at the same offset; this removes known alignments and boundary variants of them. Deduplicate identical ordered source/target spans. For evidence require the target can change in at least one position under the legal free-run rotations of Follow-up 2. Report the structurally fixed menu separately. On every packet use the original two-repeated-label filter and exclude exact isomorphs.

An eligible row costs one iff it has a conflict and deleting one of the two cells in the first conflict leaves a bijection. Use that procedure for all rows, with an independent bitset implementation that intersects the permissible deletion cells across every conflict. On Eye rows also use exact assignment and conflict cover to check costs and record the histogram. Use fresh references with the same protected cells and run laws as Follow-up 2, 399 rotation packets at seed 74042026 and 399 permutation packets at seed 74052026. The whole-menu statistic is the cost-one fraction among eligible mutable rows, empty fraction zero. A lead needs any cost-one hits in at least two distinct body pairs and both inclusive add-one tails ≤ .05. Zero cost-one hits closes the wider fixed-source signature. A nonzero count missing a lead condition is UNCLEAR. Use labelled planted cost-one and exact controls and a small exhaustive cross-check of the two predicates.

### Follow-up 4 — Exact and shape-preserving checks on the flank lead

Fixed at 2026-12-03T11:07:28Z, with the two eight-cell hits and simulated tails already known. Use the same 24 eligible flank directions, score and frozen cells as Follow-up 2. First compute the inclusive upper tail under its original run-rotation law exactly. Identify the free runs that each flank uses, and connect runs that occur in the same flank. Enumerate all legal rotation offsets within each connected component and convolve the independent hit-count distributions with integer count weights. Include duplicate rotations at their original multiplicity. Omit unused runs, which cancel in the normalized law. Confirm the probability from the zero-hit and one-hit component cases, and check the factorization against a small exhaustive control with a shared run. Exact tail above .05 would make the Monte Carlo lead unstable. Cap component enumeration at one million assignments if needed and report UNKNOWN.

The original two references can change the equality patterns of each free run's local order. Test that weakness by independently permuting names among labels with the same multiplicity within each run. This preserves the complete within-run equality pattern at its physical positions, the labelled histogram, all frozen cells and the no-double constraint. Draw 2,047 packets with seed 74062026, rejecting boundary doubles with the same 10,000-try run cap. Use the same direction menu and two-body-pair condition. The inclusive add-one tail must be ≤ .05 to show that the flank result survives this stricter shape control. Neither check supplies a fresh Eye sample or changes the original Follow-up 2 threshold.

### Follow-up 5 — Condition on catalogue selection and inspect the two repairs

Fixed at 2026-12-03T11:10:39Z, after the flank and shape results. Test whether the same two-hit statistic stays unusual when the null must reproduce the historical search outcome. Reuse the step 273 detector's natural-order body pairs, adaptive earlier-body prefix cuts, every offset, maximal bijective windows of length at least 24, at least three repeats measured as width minus distinct labels, and at most one-quarter literal equalities. Require the complete canonical atlas endpoint list and the nine cuts to equal the full observed catalogue. Reuse the existing read-only JavaScript detector and replay the observed packet plus the first two proposals of each law with the historical independent brute detector.

Use the same frozen cells and legal free-run rotation and shape-preserving name-permutation laws as above. Independently sample with seeds 74072026 and 74082026, respectively. For each law keep the first 399 proposals meeting exact catalogue-and-cut equality, with a cap of 8,192 proposals. Score the same 24 directions. Both inclusive add-one tails must be ≤ .05 to show robustness to this conditioning, with the original two-body-pair condition unchanged. Fewer than 399 acceptances leaves that conditional check UNKNOWN. For both observed hits, independently list the dropped physical cell pair and its conflict with a retained core pair, verify the remaining flank against the core map in both directions, and count distinct core arrows reused versus free new arrows. This is diagnostic only and sets no extra lead threshold.

## What was run

Run from the repository root with the Python standard library. The final catalogue check uses Node to call the existing read-only detector and the historical Python brute detector as an oracle.

| Command | Main work | Wall seconds |
| --- | --- | ---: |
| `python3 -B scripts/work/W074/replay.py controls` | Four named controls and all 3,070 same-width ordered no-double pairs on three labels through width five | 0.411 |
| `python3 -B scripts/work/W074/screen.py` | 18 exact core checks and 400 × 72 rows, with assignment optimality checked by integer dual potentials | 82.240 |
| `python3 -B scripts/work/W074/replay.py primary` | Independent JSON parsing, graph costs for every eye and null disposition, 3,591 shift receipts | 7.108 |
| `python3 -B scripts/work/W074/overlap.py` | 72 overlap floors and four completion cases plus a boundary case | 0.225 |
| `python3 -B scripts/work/W074/flanks.py` | 36 flank directions, 24 eligible against two 399-packet references, four known-answer controls | 31.846 |
| `python3 -B scripts/work/W074/sweep.py` | 1,148 proposed starts, 392 mutable rows against two 399-packet references, exact observed costs and two predicates checked on 3,070 tiny pairs | 21.242 |
| `python3 -B scripts/work/W074/robust_flanks.py` | Exact phase probabilities from nine components, 2,047 shape-preserving draws and a shared-variable factorization control | 8.491 |
| `python3 -B scripts/work/W074/catalogue.py` | Atlas search on the observed packet and 813 null proposals, five independent catalogue replays and two physical repair witnesses | 63.199 |

The initial CSV run stopped before any distance calculation because the adapter checked glyph 66 at full value index 0. The independent JSON read confirmed that index 0 is the per-message indicator and 66 is at body index 0. I corrected that assertion at 10:58:22–10:59:01 UTC and ran the same frozen rule. The CSV and JSON subsequently agreed on all nine framed streams, with 1,027 post-indicator cells. All 18 original cores matched in both implementations.

## Results

### Registered target shifts

| Exact minimum cost | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eye windows | 1 | 1 | 4 | 30 | 15 | 8 | 7 | 2 | 3 | 1 |

All 72 Eye rows across eight body pairs were eligible. The 399 shifted packets yielded 25,366 eligible rows, 3,333 repeat-filter exclusions and 29 exact exclusions. The eligible count per null packet was 45–72. Cost one occurred in 29 null packets, including 21 with one hit, three with two and five with three. All 399 tied or exceeded the observed zero fraction, giving inclusive tail 1.000. The primary result is **NOTHING** for the registered target shifts.

The independent lexicographic conflict bound equalled the optimum in 48/72 Eye rows and fell short by at most three. The closest case was P01 at displacement −2. Its three disjoint conflicts, shown as source body cell pairs, are (67,74), (69,72) and (71,75). The optimum drops aligned cells at E1 69, 74 and 75. All retained arrows and tie handling were replayed on the underlying streams. [Primary receipt](../../results/work/W074/primary.json), [tiny controls](../../results/work/W074/controls.json), [independent replay](../../results/work/W074/replay.json).

On the shared-core overlap, the floors were 3–11. Dropping the entering cells changed nothing for 41 rows, reduced cost by one for 26 and by two for five. All 72 rows had a two- or three-edge certificate with no common endpoint, alongside the exact floor from both solvers. No full-size row entered the completion enumeration. Even arbitrary editing of the newly exposed cells leaves every shifted window above cost one. [Overlap receipt](../../results/work/W074/overlap.json).

The wider sweep removed 90 original or neighboring starts and four collinear atlas overlaps from 1,148 proposed starts. No spans were duplicates. The remaining windows divide into 392 mutable and 662 fixed for the reference laws. The repeat filter retained 382 and 649, respectively. All 1,031 eligible distances were above one, with minimum three in both groups. The two mutable-menu tails were both 1.000. [Sweep receipt](../../results/work/W074/sweep.json).

### Single-defect continuations at the original alignment

Of the 36 directions, 24 had an eight-cell flank with legal rotation support and 12 were invariant under run rotations. The invariant costs ranged from two to five. Both eligible hits are left flanks at the original offsets. The table uses zero-based coordinates, and arrows join anonymous ciphertext labels.

| Passage | Eligible flanks | Dropped cells | Dropped arrow | An obstructing core arrow | Distinct reused / new arrows in the seven retained cells |
| --- | --- | --- | --- | --- | ---: |
| P11 | E4 [48,56) / E5 [49,57) | E4 55 / E5 56 | 79 → 19 | 79 → 9 at E4 67 / E5 68 | 3 / 4 |
| P18 | W4 [25,33) / E5 [24,32) | W4 32 / E5 31 | 66 → 79 | 66 → 57 at W4 46 / E5 45 | 1 / 6 |

For each hit the deleted arrow conflicts with a core arrow. The seven other flank arrows and the complete core together satisfy a partial bijection in both directions. The hit flanks occupy disjoint physical cells in E5 and depend on separate free-run components under the rotation law. The atlas cores overlap in E5. Joint packet references and the catalogue recheck account for the shared geometry under the stated laws.

| Whole 24-direction reference | At least two hits | Inclusive upper tail |
| --- | ---: | ---: |
| Protected-run rotations | 14/399 | .0375 |
| Protected-run uniform permutations | 3/399 | .0100 |
| Exact protected-run rotation law | Exact count over 7,886,282,342,400,000 offset vectors | 4357/137200 = .031757 |
| Protected-run, within-run equality pattern fixed | 0/2,047 | .000488 |
| Exact atlas endpoints and cuts, run rotations | 11/399 | .0300 |
| Exact atlas endpoints and cuts, equality pattern fixed | 0/399 | .0025 |

The exact rotation calculation enumerated 1,073 assignments across nine components, with at most 528 assignments in a component, and checked the convolved tail via its zero- and one-hit complement. The catalogue-conditioned rotation reference retained 399 of 410 proposals, rejecting seven cut changes and four catalogue changes. The equality-pattern reference retained 399 of 403, rejecting four cut changes. The original detector and the brute implementation agreed on the observed catalogue and the first two proposals of each law. The two-body-pair criterion and every fixed flank reference passed. No readability grading or recovery gate ran. [Flank receipt](../../results/work/W074/flanks.json), [exact and shape checks](../../results/work/W074/robust_flanks.json), [catalogue checks and witnesses](../../results/work/W074/catalogue.json).

## Limits

- The primary negative covers the specified widths, sources and four shifted phases. The overlap certificates quantify over the one or two newly entering cells while the exact anchor remains fixed. The wider negative covers the stated post-opening starts in the same target bodies.
- The flank lead uses the full eight-cell menu on historically examined Eye data. The robustness checks condition on observed anchors, boundaries, and optionally the original catalogue and cuts. The tails are conditional on their respective randomization laws and account for the tested flank directions. Selection across the wider adaptive research program remains unaccounted for. The two repaired windows show ciphertext compatibility, and four P11 arrows and six P18 arrows can take new mappings. Plaintext identity, true edit count, copy provenance and cipher family remain UNKNOWN.
- The primary prediction was exhausted at more offsets and proved unattainable on its original anchor geometry. The fixed-alignment alternative received an independent deletion-subset replay, an exact rotation calculation, a shape-preserving reference, a full-catalogue reference and physical witnesses. Further validation of the structural lead would need a held-out source or a specified encoder to supply an independent population. Work stopped at that scope boundary.

## Next

- Test boundary-repair predictions with held-out exact cores from synthetic supplied-key encoders, comparing damaged-copy and no-copy carriers under the same atlas detector. Budget 60 minutes.

WORK_SUMMARY id=W074 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=22
