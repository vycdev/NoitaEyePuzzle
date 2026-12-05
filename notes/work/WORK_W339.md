# W339 — Test the reported East 5 and East 4 stereo pairing (Codex worker, GPT-6.2 Sol, 2026-12-05 01:17:05–01:38:30 UTC)

## Result

E5 and E4 have zero eligible four-row bands after masking the frame, opening and registered atlas passages. E5 alone has no four consecutive rows sharing even one unmasked column.
A shorter eight-pupil test had two possible disjoint band pairs and recovered 24/24 matched one-error plants. E5/E4 yielded zero regions with a consistent nonzero shift. An early same-origin strip agreed at 14/16 pupils, with 13 of those agreements inside whole trigrams that agree literally.
Keeping that early strip fixed, the best two-depth candidate missed the threshold. In the late region, none of 440 placements at any physically possible horizontal shift reached two-thirds agreement in each row, even with the shift supplied.
These are limits on horizontal pupil-orientation agreement under the declared masks. The original prediction had no exposure, and the shorter tests found no qualifying evidence or readable text.

## Test as fixed before running

Fixed 2026-12-05 01:18:22 UTC, before loading either derived Eye input. The source claim is Tailor’s report of apparent depth when combining E5 and E4. `GATHER_2140.md` and `CHECK_2140.md` record the claim and distinguish it from the historical A62 single-sheet disparity screen (p = .335), A28 aligned East/West overlays (p = .290) and A82 mirrored position and gaze (p = .600). Targeted searches for stereo, disparity, overlay and these screen identifiers in `notes/IDEAS.md` and `data/research-map.json` found no earlier test of this two-panel held-out prediction. The direct Bluesky link was unavailable to the browser. The prior checks supply the source description. [I2140-1 check](../check/CHECK_2140.md#ideas) · [Source thread](https://bsky.app/profile/tailor.is-grow.ing/post/3mtvo4fcxl22a)

- **Inputs and masks.** Use `data/derived/messages.json` and `data/derived/trigrams.csv` in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5, with the orthodox mapping in `scripts/corpus.py` and the 18 Passage-table cores in `notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md`. The registered intervals are half-open in `values[1:]`. Mask trigram 0 (frame), body indices 0 through 23 inclusive, and the union of both endpoints of all 18 registered cores, even if a core pairs the panel with one outside the East menu. Mask all three physical pupils per covered trigram. Use native zero-based row and column origins, with no interpolation, padding, label recoding, reflection, or image-origin search. An offset `d` maps a pupil at column `c` in the later-numbered East panel to column `c+d` in the earlier panel. At equal native rows, this is a physical shift of `2d` in `x2`.
- **Band search and training.** Enumerate every four consecutive native rows and every native column start for an identical contiguous 12-pupil run on each row. The first two rows train and the next two rows are held out. An offset in −6 through +6 is eligible at a band only when the full source band and all three destination runs `c+d`, `c`, `c−d` are unmasked and present on every row. At each band maximize exact pupil agreements on the 24 training sites over eligible offsets. Break ties by smaller `|d|`, then smaller signed `d`. The held-out geometry can determine eligibility. Held-out pupil orientations cannot choose `d`.
- **Best-two rule.** A continuation with learned `d != 0` has margin `min(M−16, M−Z−4, M−R−4)`, where `M`, `Z`, and `R` are the 24 held-out agreements at the learned, zero and reversed offset. Enumerate all pairs of continuations with distinct nonzero learned offsets, disjoint in the held-out source footprints and in the held-out destination footprints at the learned offsets. The panel-pair score is the largest smaller margin across these pairs. If tied, display the pair with the larger second margin, then the greater total `M`, then the lexicographically first `(row, column, d)` pair. Empty scores are below all finite scores. An eligible call needs score ≥0. Report exact band counts, per-offset geometry, and the count of disjoint band pairs admitting distinct nonzero offsets before looking at pupils, as well as the count after training.
- **Null and decision.** Screen all ten unordered East pairs with the fixed direction above, including the nominated E5→E4 pair. For each of 399 joint replicates (`random.Random(339120501)`), independently permute eligible pupils within each native row of each East panel, keep masks fixed, retrain all shifts, and retain the maximum of the ten panel-pair scores. The inclusive Monte Carlo tail for the nominated score is `(1 + number of null maxima ≥ nominated score)/400`. Record the same menu-inclusive tails for the other pairs as comparators. A W339 SIGNAL needs an E5→E4 call, tail ≤.05, passing controls, and independent agreement. If geometry cannot support two held-out regions, report the exact opportunity and scope. No fitted key, plaintext claim or recovery-gate credit enters this test.
- **Qualification.** Use 24 supplied two-disparity pairs on ragged synthetic pupil grids with two four-row zones, separate across rows, and distinct nonzero shifts from the same menu. Use uniform five-orientation background under seed `339120502`. Vary the left edges and truth offsets. Add exactly 0, 2, 4 or 6 substitutions among each zone’s 24 held-out truth cells, six cases at each dose. Recovery requires a call whose two selected shifts match the two planted shifts in their respective zones, covering at least nine of 12 truth columns on both held-out rows. Also run 24 zero-offset single-image twins, 24 independently within-row shuffled twins from the stereo carriers, and 24 constant nonzero-disparity twins matched by carrier shape. Require ≥18/24 correct two-offset recoveries and ≤2/24 calls in each null family. Record all predetermined cases. No eye-based tuning.
- **Independent replay.** Reconstruct a separate physical lattice from CSV digits and up/down coordinates, validate JSON rows, glyphs, trigram coordinates and ownership, and replay opportunities, learned shifts, held-out counts, pairs and the complete shuffled maxima by direct coordinate enumeration. Independently parse the published atlas by its per-panel registered coverage in `ATLAS.json` if directly serialized, otherwise by its 18 body interval endpoints. Only open that exact historical public ciphertext-statistics path. `scripts/corpus.py` is read for its documented mapping and normalization constants. Its command-line normalization writes outside W339 and will be replaced by read-only cross-validation of the derived files.

## Follow-up — Two-row reciprocal holdout

Fixed 2026-12-05 01:22:55 UTC after the primary replay showed zero four-row opportunities across all ten pairs. The follow-up retains the masks, registration, offsets and ten-pair comparison. It asks whether two shorter regions still show locally persistent disparities. It cannot satisfy the original four-row prediction.

- **Geometry first.** For each East panel list its maximal unmasked same-column run in each four-row window. For each East pair report the exact two-region eligibility frontier for widths 1–12, for four consecutive rows with the original split and for each two-row native triangle pair `(2k, 2k+1)`. Compare the width-12 strict result to the original census. Use the largest width between 6 and 12 that admits two disjoint regions with distinct nonzero shifts in the nominated pair under the two-row design. If none exists, end the follow-up at geometry. A row is eligible only when its entire source strip and all three destination strips at `d`, `0` and `−d` are present and unmasked, in each of the two rows. In this design the entire strips in both views must be disjoint across the two regions.
- **Reciprocal holdout.** For each band independently select the exact-agreement maximizing shift in each row with the original tie-break. A region enters the best-two statistic only if both rows select the same nonzero offset. Each row serves as held-out for the other. The regional margin is the minimum over both rows of `M−ceil(2w/3)`, `M−Z−ceil(w/6)`, and `M−R−ceil(w/6)`, for width `w`. Use the original largest-smaller-margin statistic, secondary margin, total held-out agreements and lexical tie-break, with the two-row footprints and all ten East pairs. Show all target band selections including rejected reciprocals. Call the weaker prediction only with margin ≥0 and both menu-inclusive tails ≤.05 following qualification and independent replay.
- **Second null and power.** Use 999 joint within-row pupil shuffles (seed `339120503`) and 999 joint shuffles of complete eligible base-5 triangles within each panel, native row pair and up/down direction separately (seed `339120504`). The latter retains masks, every row’s orientation histogram, within-triangle pupil relationships, and each row pair’s triangle multiset by direction. It does not impose across-triangle ordering. Compare the nominated score to each draw’s maximum across ten East pairs. Select the width from masks alone and apply that width to the observed pairs and every draw.
- **Matched controls.** Use the exact target masks without target orientations. Draw 24 fresh independent backgrounds for each per-row substitution dose 0, 1, 2, and 3 (seed `339120505`), and plant a uniformly chosen legal two-region placement/offset assignment into each. A recovery needs a score ≥0 and the selected two shifts on the respective planted row pairs, overlapping at least `w−1` planted columns. Qualify at ≥18/24 exact two-shift recoveries at each of doses 0 and 1. Doses 2 and 3 measure sensitivity only. For the 24 dose-zero carriers, run three matched sets of twins with a single global nonzero shift when available in both truth regions (otherwise use +1), shuffled pupils, and shuffled triangles. Require ≤2/24 calls for each set, even before the menu-inclusive tails. Independently reconstruct the geometry, test statistics and both sets of null draws on the doubled-x lattice.

## Follow-up — Can the same-origin strip anchor a second depth?

Fixed 2026-12-05 01:27:57 UTC, after the two-row screen found strong zero-shift agreement at rows 2–3 and zero reciprocal nonzero regions in E5/E4. The observed early strip is treated as supplied evidence in this follow-up. Neither a low tail conditional on that strip nor a geometry count would independently test whether the strip itself is unusual.

- **Relax the registration comparison.** Keep the same protected cells and native origins. Consider 6–12 pupil widths and all ten East pairs (70 pair-by-width settings). Choose two different native triangle row pairs, and any contiguous source strip at the same width in each. The two bands share the same candidate offset menu, the intersection of shifts −6 through +6 with physically complete source and destination strips in both rows and both bands. Retain the band pair if at least two shifts are eligible. Use each upper row to learn its own shift with the original tie-break. Permit zero as one of two different learned shifts. Each lower row must achieve `ceil(2w/3)` agreements at its learned shift and beat the other band’s learned shift by `ceil(w/6)` agreements at the same source sites. Compare the larger smaller threshold slack across qualifying geometries, with the original secondary slack, total-match and lexical tie-break, then smaller width if still tied. Record the complete 70-setting menu and the best eligible target across widths. Also record every target band’s highest lower-row agreement at a nonzero offset in rows 8–9, without training or contrast, as an upper-bound diagnostic.
- **Condition on the early agreement.** Jointly permute the eligible pupils of the five East panels in 399 draws, freezing E4 and E5 rows 2–3 in all draws. Repeat with 399 complete-triangle permutations within native row pair and up/down orientation, also freezing these exact rows. Use seeds `339120506` (pupils) and `339120507` (triangles) and the maximum over the entire 70-setting menu per draw. Require score ≥0, both menu-inclusive tails ≤.05, calibrated controls and independent replay for a conditional association. Keep a finite negative scoped to the candidates scanned. Independently trace the 16 previously scored early cells to their physical trigram owners and count agreements on equal whole trigrams and on unequal ones. This trace is descriptive.
- **Controls.** Use the target’s exact masks and hold the actual E4/E5 rows 2–3 fixed, with all other eligible pupils synthetic. At width 8 enumerate legal early/late strip placements in rows 2–3 and 8–9 whose common menu includes zero and a nonzero offset, whose early upper row learns zero, and whose early lower row scores at least six at zero and beats that nonzero offset by two or more. Sample uniformly among these placements with replacement (`random.Random(339120508)`). Add exact positive plants in the late strip, with one lower-row substitution, in 24 draws. Compare to 24 matched twins with a single global zero disparity (zero copy in the same late strip, with one substitution) and 24 twins with the early strip preserved and no late copy. Run the entire seven-width target menu on each. Qualify at ≥18/24 correct calls with zero early and the planted nonzero late shift, overlapping at least six truth columns in the late region, and ≤2/24 false calls per twin class. Independently replay the orientations, learned shifts, null maxima and the control calls.

## Follow-up — How much protection blocks the original geometry?

Fixed 2026-12-05 01:32:04 UTC. Compute a geometry-only lower bound on how much of the atlas would have to be exposed even to obtain a four-row physical test. Taken as a counterfactual, keep absent pupils and the frame/opening mask unavailable. Assign unit cost to restoring an entire atlas-masked trigram in either E5 or E4. For the original width, offsets, and three-comparison support, enumerate all admissible single-region placements and all disjoint two-region placements with distinct nonzero shifts. Find the exact minimum count of individual panel/trigram restorations in the union of each placement’s required supports. Report exact menu sizes and a lexically first minimizing witness for both one and two regions. The zero-cost control must reproduce the primary zero-opportunity result. The atlas-ignored control must agree with the menu before any restoration costs. Replay using independent CSV physical ownership, set unions, and footprint intersections. This calculation never scores pupil orientations from a protected trigram.

## Follow-up — Give the second depth its best possible horizontal shift

Fixed 2026-12-05 01:33:42 UTC. The conditional test found no qualifying result in its declared ±6 menu. To see whether that result depends on the ±6 cap, training, or choice of held-out row, compute an exact upper bound. In the nominated pair enumerate both local row-pair regions and every contiguous pupil width from six through the longest supported width, with every physically possible horizontal shift including zero. Use no contrast and no training rule. For each width and region report the maximal agreement in either row and the maximal smaller agreement across the two rows over the same offset and strip. Compare the latter with `ceil(2w/3)` and count threshold hits, separately within ±6 and outside it. A two-region claim under this 2/3 local agreement rule needs at least one qualifying band in each region. Verify the maxima and counts independently on the CSV lattice. This exhaustive bound is descriptive. Any newly favorable setting outside the earlier menu would need its own held-out evaluation and null.

## What was run

Python 3.9.6 standard library from the repository root, one process per stage and at most two heavy processes at once. The seed values, masks, selection and thresholds appear in the protocols above. Python’s `-B` kept bytecode out of the worktree. No package installation was needed.

| Stage | Reproduce in this order with `python3 -B` | Recorded runtime |
| --- | --- | ---: |
| Original | `scripts/work/W339/stereo.py controls`, `scripts/work/W339/replay.py controls`, `scripts/work/W339/stereo.py eye`, `scripts/work/W339/replay.py eye` | 0.59, 1.75, 0.75, 1.65 s |
| Two-row | `scripts/work/W339/two_rows.py geometry`, `scripts/work/W339/two_rows.py controls`, `scripts/work/W339/two_rows.py eye`, `scripts/work/W339/replay_two.py geometry`, `scripts/work/W339/replay_two.py controls`, `scripts/work/W339/replay_two.py eye` | 0.42, 0.43, 43.49, 3.36, 0.62, 88.24 s |
| Conditional depth | `scripts/work/W339/anchored.py controls`, `scripts/work/W339/anchored.py eye`, `scripts/work/W339/replay_anchored.py controls`, `scripts/work/W339/replay_anchored.py eye` | 0.37, 133.55, 0.85, 245.37 s |
| Atlas cost | `scripts/work/W339/mask_bound.py estimate`, `scripts/work/W339/mask_bound.py replay` | 1.33, 1.53 s |
| Every horizontal shift | `scripts/work/W339/oracle.py` | 0.31 s |

Before replaying, create `results/work/W339/` and `generated/work_W339/` if absent. Generate each control or null input anew with the listed command before its replay. The integrity receipt records input and script checksums and the commands that regenerate larger intermediate packets. Those packets were removed after verification because this worktree does not ignore their path. The 18 compact results total 992,780 bytes, with a largest file of 509,426 bytes. The first conditional replay stopped at argument parsing because of a missing import. Adding the import allowed the independent checks to run against the same settings and outputs. [Integrity receipt](../../results/work/W339/integrity.json)

## Results

### Original four-row test

| Measure | E5 → E4 | All ten East pairs |
| --- | ---: | ---: |
| Eligible 12-pupil bands | 0 | 0 |
| Eligible nonzero band/shift settings | 0 | 0 |
| Disjoint band pairs admitting distinct nonzero shifts | 0 | 0 |
| Trained two-region scores | 0 | 0 |

The E5 unmasked pupil counts by native row were `1, 2, 11, 10, 0, 0, 4, 5, 15, 15`. No four-row window in E5 shares a single unmasked column. The original 399 null runs retain the same zero opportunities, so the inclusive tail is mechanically 1 and gives no discrimination. CSV replay verified 1,036 triangles, 3,108 physical pupils, the masks of all nine panels, all ten observed pair menus and 3,990 shuffled pair scores. [Eye receipt](../../results/work/W339/eye.json) · [Independent replay](../../results/work/W339/replay_eye.json)

Original qualification recovered both regional shifts in 24/24 supplied cases, including all six cases at each of the four substitution doses. The single-image, within-row shuffled and constant-nonzero controls each gave 0/24 calls. The independent replay verified all 96 control outputs. [Control cases](../../results/work/W339/controls.json) · [Control replay](../../results/work/W339/replay_controls.json)

### Reciprocal two-row test

The geometry-only rule selected width eight. E5/E4 had five bands, three admitting nonzero shifts, and two disjoint band pairs supporting eight distinct shift assignments. Width nine admitted no two-region placement. The ten-pair width-eight menu contained 179 bands and 1,232 disjoint geometrically admissible band pairs, but no observed pair selected two disjoint reciprocal nonzero regions. Both 999-draw menu tails were 1 for the nominated pair because its score was empty. Across the two null families, 839 and 807 draws respectively produced finite menu maxima and zero reached the call threshold. The independent replay checked 240 frontier entries and 19,980 null pair scores. [Frontier](../../results/work/W339/frontier.json) · [Eye receipt](../../results/work/W339/two_row_eye.json) · [Independent replay](../../results/work/W339/replay_two_eye.json)

| Target band, zero-based | Learned shifts on the two rows | Agreements at zero |
| --- | --- | --- |
| Rows 2–3, start column 0 | 0, 0 | 6/8, 8/8 |
| Rows 2–3, start column 1 | 0, 0 | 6/8, 8/8 |
| Rows 2–3, start column 2 | 0, 0 | 5/8, 7/8 |
| Rows 8–9, start column 6 | 0, 0 | 2/8, 1/8 |
| Rows 8–9, start column 7 | 0, −1 | 2/8, 1/8 |

On the exact target masks, 24/24, 24/24, 23/24 and 0/24 cases recovered the two shifts at doses zero, one, two and three substitutions per row. All three groups of 24 null twins made zero calls. Dose three puts a width-eight planted band’s true overlap below the six-match threshold. [Control cases](../../results/work/W339/two_row_controls.json) · [Control replay](../../results/work/W339/replay_two_controls.json)

### Conditional depth and the early agreement

The 16 pupils at rows 2–3 and columns 0–7 belong to six physical trigrams. Five of those trigrams have identical values at the same indices in both panels. They account for 13 of the 14 matching pupils. The remaining trigram supplies one match and both mismatches. The conditional shuffles preserve those entire native rows in both views. [Trigram trace](../../results/work/W339/anchored_eye.json)

| Conditional-depth measure | Result |
| --- | --- |
| Geometry | 115 target band-pair/width placements and 5,733 over all 70 settings |
| Best target | Width 6 at `(row, column, shift)` of `(2, 4, +6)` and `(8, 4, +2)` |
| Held-out matches | 3/6 and 3/6, compared with 0/6 and 1/6 at the competing shifts |
| Call and menu tails | Best margin −1. No target or East comparator call. Row p = 383/400 = .9575, triangle p = 393/400 = .9825 |
| Calibration | 24/24 correct plants, 0/24 single-depth calls, 0/24 early-only calls |

There were 56/399 and 107/399 null menus with a qualifying pair respectively. The independent physical replay matched all 55,860 null setting scores, the 70 observed settings, the early pupil trace and the 49 late-band bounds in the ±6 menu. [Eye receipt](../../results/work/W339/anchored_eye.json) · [Control cases](../../results/work/W339/anchored_controls.json) · [Eye replay](../../results/work/W339/replay_anchored_eye.json) · [Control replay](../../results/work/W339/replay_anchored_controls.json)

### Exact geometry checks

| Original geometry with a counterfactual atlas relaxation | One shifted region | Two disjoint regions with distinct nonzero shifts |
| --- | ---: | ---: |
| Placements with frame and opening still masked and atlas ignored | 780 | 103,944 |
| Placements needing zero restorations | 0 | 0 |
| Minimum atlas trigrams needed | 16 | 35 |
| E5 and E4 contribution in the displayed minimum | 11 + 5 | 20 + 15 |
| Placements attaining the minimum | 2 | 6 |

The lexically first two-region geometry has starts `(2, 1)` and `(4, 1)` and shifts −1 and +1. This minimum uses coordinates and ownership only. A second enumeration reconstructed whole-trigram ownership from the CSV and matched the full restoration-cost histograms. [Cost receipt](../../results/work/W339/mask_bound_estimate.json) · [Cost replay](../../results/work/W339/mask_bound_replay.json)

The shift ceiling enumerated 930 placements, 490 at rows 2–3 and 440 at rows 8–9. The 13 early placements meeting the two-thirds threshold in both rows all used zero shift. All late placements had at most three matches in their worse row, including those outside ±6, and every tested width requires at least four. The late result holds with arbitrary choice of shift and with no requirement to beat a comparator. Both counts and every agreement tuple matched independent enumeration on the doubled-x lattice. [Exhaustive shift receipt](../../results/work/W339/oracle.json)

## Limits

The original negative is about geometry and leaves the four-row pupil prediction unmeasured on E5/E4. The weaker measurements cover exact five-orientation agreement on registered native row pairs under the declared masks. Smoothly changing disparities within a band, vertical misalignment, another representation of the pupils, protected cells and visual depth based on the carrier shape remain outside scope. Neither the atlas nor the early exact trigram equality identifies plaintext. No decryption, fitted unknown key, readable output, or recovery gate was run.

## Next

No additional W339 run. The atlas prevents a four-row placement even in E5 alone. Relaxing to two rows, allowing one depth at zero, and exhausting every physical horizontal shift left no late patch meeting the declared agreement rule. Further runs would require a new premise about the masks, registration, or visual features.

WORK_SUMMARY id=W339 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
