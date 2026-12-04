# W287 — Try four literal rings set by each panel's frame glyph (Codex worker, GPT-6.2 Sol, 2026-12-04T20:01:42Z–2026-12-04T20:28:27Z UTC)

## Result

The eight prescribed ring settings gave zero coherent Eye bodies or sustained passages. Stationary and physical row-pair clocks also gave zero.
All selected nulls were unreadable. Every Eye candidate independently re-encrypted to all original glyphs and orientations, including the separate supplied frame.
With the sorted wire chart, arbitrary per-panel ring order, directions, start and constant clock speed still required at least 42 different plaintext symbols in every panel.
With a free common wire chart and the eight literal schedules, every pair of bodies needed characters outside letters, spaces, periods and commas. Five cases remained unresolved with the fixed 40-symbol palette.
These results close the literal recipe and the stated palette restrictions. Other ring layouts and clock laws remain open.

## Test as fixed before running

Fixed at 2026-12-04T20:03:01Z from [W287 and the queue conventions](IDEA_QUEUE.md#W287), [F2260-33](../gather/GATHER_2260.md), [F2213-38](../gather/GATHER_2213.md) and [W004](WORK_W004.md). The checked postal example supplies a separate heading character and eight sectors of a four-ring disk. The checked Music Machine clues supply the four English words. The 83-site ring layouts, signs and progression are the W287 adaptation. I2244-1 supplies the fixed-driver motivation.

Use the [trigram CSV](../../data/derived/trigrams.csv) for numeric inputs and the [rendered rows](../../data/derived/messages.json) for independent physical replay. Use E1,W1,E2,W2,E3,W3,E4,W4,E5 in that order. The raw first trigram is frame `f`, and the rest of the panel is the body, including body cell 0 with glyph 66. Rank the canonical body inventory ascending, once for every panel and control. Both the ring labels and the final plaintext chart use W004's alphabet A–Z, Å, Ä, Ö, space, then unused printable ASCII by increasing code point through 83 entries. Its first 30 characters form the palette used to select nulls.

Make the POND, TREE, LEDGE and SUN rings by stable deduplication of keyword plus W004 alphabet. Each ring rotation maps a label to the label `d` positions ahead in its own ring, with clockwise increasing the ring index. For position `t` from zero, the encryption rotation distance on ring `j` is sign `s[j]` times `(t + q) mod 83`. Set `q = f // 8` or zero. In the direct convention, bits 0, 1, 2 of `f mod 8` control the signs of POND, TREE, LEDGE in that order. Bit value 0 means clockwise and bit value 1 means counterclockwise. In the comparison convention, complement those three bits. SUN is clockwise in both conventions. Bit identities follow the rings when the application order reverses. Try all 2 orders × 2 phase rules × 2 sign conventions, eight settings. Apply encryption in the specified order and decryption in the opposite order with inverse steps. There is no padding, symbol deletion, context stitching, or key fit.

For each setting, compare the actual frame driver and a wrong driver consisting of the next panel's frame in natural order, wrapping E5 to E1. Replay the original physical marker separately from the intentionally substituted driver. A panel whose effective driver is identical under the shift is an explicit alias, not a successful challenge. Use 16 full supplied-key packets, each with nine authored English/Finnish passages. For control ticket `i=0..15` and panel `j=0..8`, set the sector to `(i+j) mod 8` and the quotient to `(3i+7j) mod 10`; use alternating languages by `(i//8+j) mod 2` so both languages occupy each sector. Run every setting on each positive, using the independent forward engine to plant. Require exact recovery in every supplied-key case. Compare wrong-frame recoveries and explicitly count unchanged transforms. In addition, compare forward engines and their inverses over all 83 ranks, 83 clock values, eight sectors, two orders and both sign conventions before the Eye decode.

Generate 39 prefix-24 matched null packets. Keep the raw frame and body cells 0–23. Shuffle only the remaining per-panel multiset with the existing no-double rejection shuffle and reject packets with any double at cell 23/24. Start a Python `random.Random` stream with seed 20261203287, take consecutive 64-bit draws as packet-attempt seeds, and use the canonical panel order for every attempt. Allow 100 attempts per packet and the shuffle helper's 10,000 attempts per tail. Verify every retained length, histogram, frame, prefix and no-double constraint. Apply all eight settings under both frame assignments. For each of these 16 setting/assignment pairs, select the complete null packet with the most first-30 palette cells across its nine decoded bodies. Break ties by earliest draw. Read all nine selected null bodies in full.

Read all 144 full Eye outputs, including all wrong-frame comparisons, with their actual filler, spacing and accents. The proposed rule qualifies with two coherent complete English or Finnish bodies and coherent continuation of at least one full sentence or multi-clause passage in a third, exact independent physical re-encryption across all nine panels, and loss of that joint readability under the wrong-frame assignment. Check that the selected null does not meet the same criterion. Inspect coherent text across the full output under one rule. Isolated words, reversible garbage and palette counts alone receive no credit. If credible readable text appears, stop widening and verify it. Zero qualifying Eye settings with completed controls is NOTHING for this recipe. A failed implementation control blocks interpretation. No p-value or recovery-gate credit is claimed.

Targeted searches of [IDEAS.md](../IDEAS.md) and [research-map.json](../../data/research-map.json) found keyword-mixed Chaocipher, the plaintext-driven M62 staircase rings, and I2244-1's proposed supplied-driver screen. The exact four-word composition with modulo-eight frame signs did not appear. The nearest queued uses of the same words apply a blockwise additive stream, paired digraph strips (W156), and unequal band widths (W182). W287 composes four full rank permutations at every cell under a separate raw-frame driver.

## Follow-up 1 as fixed before running

Fixed at 2026-12-04T20:07:48Z after inspecting the literal outputs. Test the counter-hypothesis that the same four rings and unit-step clock could work with a different frame interpretation or a different final naming of the 83 recovered ranks. Keep the four literal rings, numeric wire chart, body framing and single reset clock. As a relaxation, permit each panel its own order of the four rings, sign for each ring including SUN, and common initial clock from 0 to 82. The menu is 24 × 16 × 83 = 31,872 schedules per panel. A clock running backwards is equivalent to complementing all four signs and negating the phase. The relaxation covers both W287 orders, both phase rules and both bit conventions.

Compute support size and the minimum number of cells outside any fixed set of 30 output ranks, under each schedule. A bijective final renaming preserves both quantities. For frequency counts sorted largest first, even the best choice of 30 names covers only the sum of the first 30 counts. Report the same bound at 40 ranks as a wider allowance for punctuation or other symbols. Compute per-panel lower bounds across the full menu and counts of zero-outside schedules for each allowance. A positive lower bound excludes every complete body within that allowance, regardless of how its frame selects the schedule. A zero lower bound passes only this necessary condition. Output aggregated counts, never a recovered rank sequence, naming or selected schedule. This is a finite necessary-condition check with no key fit or significance test.

Independently replay every schedule histogram from the physical orientation rows using explicit forward cycle powers, while the primary routine applies inverse rotations in reverse order. Stop on any mismatch. Before opening the Eye rows for this follow-up, test 32 supplied-key no-double controls, one for each of the 16 signs in each of two languages. Use the existing authored passages, filtering to the first-30 palette, and a nonidentity synthetic wire chart. Start an independent random stream at 20261203287 + 1 and draw order and phase in sequence until the fixed-sign ciphertext has no doubles, up to 10,000 attempts per control. At 2026-12-04T20:09:25Z, before running the follow-up, fixed passage index to `(sign mask + attempt - 1) mod 8` so attempts rotate through the eight authored passages in that language. Verify recovery with the known recipe and zero outside counts. Test six additional supplied-key controls using exactly 29, 30, 31, 40, 41, and 83 ranks, with two occurrences of each rank, to bracket the cutoff and test renaming into arbitrary slots. The expected outside count in these fixtures is twice the excess over the palette size. Give the primary Eye run no additional language credit from this check.

## Follow-up 2 as fixed before running

Fixed at 2026-12-04T20:11:40Z, after the unit-step bound excluded support through 40 in every panel. Retain the same framing, alphabet charts, 24 ring orders, all 16 sign tuples and all 83 origins from Follow-up 1. Replace the clock by `(q + d*t) mod 83`. Exhaust `d=1..41` for each panel. The remaining nonzero steps are covered by `(q,d,signs) -> (-q,-d,complement signs)`, which leaves every individual rotation distance unchanged. Treat `d=0` analytically. Every stationary composition is a bijection of a panel's cipher labels, so its support is exactly the observed glyph support, whatever its origin and directions. The positive-step menu has 1,306,752 schedules per panel and 11,760,768 in all. It relaxes frame attribution completely and permits different constant speeds in different panels.

Use the count of distinct output ranks as the necessary condition. Every complete body with up to 30 (or 40) plaintext symbols under any final bijective naming has support at most 30 (or 40). Report minima and counts at or under both limits for every panel and speed, without retaining rank sequences, names or selected settings. Compute the 83 origins in parallel with integer bit masks, one lane per origin and one bit per observed rank. Independently count the actual rank preimage set for every origin via forward compositions and physical trigrams. Explicitly replay the stationary count by different routes and verify sign/speed reflection in controls.

Before the new Eye scan, test all byte-lane logic on a complete five-site multiplication/translation control with lengths crossing a clock wrap. Test 32 full-size supplied-chart plants covering two languages and all 16 sign patterns, deterministic order/origin/speed draws from seed 20261203287 + 2, and all 83 symbols in a separate planted sequence at speeds 0, 1, 41, 42 and 82. The reflected schedule must generate the same output exactly. Require agreement at all 83 origins on these controls. A lower bound above 40 is a scoped exclusion. A survivor is only a passing necessary condition. Use one process and an 1,800-second calculation cap after loading inputs. If the replay and scan do not finish, mark incomplete parts UNKNOWN. There is no plaintext recovery or statistical significance test.

## Follow-up 3 as fixed before running

Fixed at 2026-12-04T20:13:23Z. The previous bounds assume the sorted ciphertext chart. Check the opposite naming question by fixing the literal W004 plaintext alphabet and the W287 clocks, while removing the sorted-wire-chart assumption. Use the same eight recipes with own and next-panel drivers. Each raw body glyph may correspond to any wire rank, but a given glyph must have one common rank wherever it occurs in the tested scope. Scope the test to each of nine individual bodies, each of 36 unordered body pairs and all nine jointly. Keep body cell 0 and extract the original frames exactly as before. Treat three fixed plaintext palettes, first-30, first-30 plus period and comma, and first-30 plus the ten characters `.,!?-'":;/`.

For a position and palette, compose the forward ring maps on each allowed plaintext rank to obtain the set of allowable wire ranks. For any one raw glyph, count the palette misses its occurrences would incur at each possible wire rank. Its best possible miss count is a lower bound even when the global chart must be a bijection. Sum those best counts over raw glyphs, relaxing competition for the same wire rank. A positive sum excludes zero-miss text on that scope under any shared bijective wire chart. A zero sum gives only local feasibility. Report totals, number of glyphs with unavoidable misses, and physical occurrence coordinates for one fixed first unavoidable glyph on each rejected pair. Retain neither minimizing ranks nor a chart, key or decoded text. This is a lower-bound test, with no search for a chart assignment.

Independently reproduce the per-glyph costs from the physical rows by evaluating the inverse direction at every wire rank and comparing exact counts. Before loading the Eye files for this follow-up, use 16 bilingual full supplied-key packets under shuffled wire charts, two per recipe, selected by seed 20261203287 + 3. Use palette-only authored prose in one packet and the authored punctuation in the second. Verify the known ranks directly and require zero misses at the corresponding palette, without running a rank-chart estimator. Use an alternating synthetic two-glyph body of 166 cells with all four rings clockwise, listed order and phase zero, as an unavoidable-miss control. Both labels occur at every clock. Also replay a five-rank foil where two different ciphertext labels require the same sole wire rank. It must give zero local misses while all 120 bijections fail the palette condition. If any declared check fails, no interpretation for the affected follow-up. No p-values.

## Follow-up 4 as fixed before running

Fixed at 2026-12-04T20:16:01Z after Follow-up 3 left some two-body scopes with zero local misses. Test whether those scopes can still fail through competition for wire ranks. Keep its three palettes, all 16 rule/driver comparisons and 36 body pairs. Independently reconstruct the previous local minima from the two input files. For a pair already excluded by positive local misses, retain that certificate. For the zero-local cases, use the following necessary count, with no wire-chart assignment.

At integer threshold `h=1..max(cost)`, each observed glyph has a domain of ranks costing strictly less than `h`. If a glyph group has more glyphs than the union of its domains, the excess must each cost at least `h` under any bijection. Test all prefixes in ascending domain-size order (ties by numeric glyph), all groups contained in each single observed domain, and all groups with identical domains. Use the maximum deficiency at each threshold with floor zero. Sum across thresholds because a cost of `c` contributes once at each threshold 1 through `c`. These sums are lower bounds on unavoidable out-of-palette cells. Retain the winning subsets only as impossibility certificates, with raw glyph labels and cardinalities. Return no rank assignments. Zero remaining means unknown for that scope.

Use bit masks for the scan and sets from the independent physical/inverse route to reproduce every prior local bound and every tested deficiency maximum. Before the new Eye access, run 128 arbitrary five-rank cost matrices with explicit all-120-bijections checks on exact optima, generated by seed 20261203287 + 4 and costs uniformly in 0 through 3. Include the shared-singleton negative, a repeated two-slot bottleneck whose lower bound is two because the same deficit persists at two thresholds, and a distinct-singletons positive. Use one process, no statistical test.

## Follow-up 5 as fixed before running

Fixed at 2026-12-04T20:18:27Z after the wire capacity check. Drop both literal chart namings and the palette assumption. Ask instead whether the ring laws can encode actual copies at the registered [atlas positions](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) P01–P18. Use their printed body coordinates, including only the complete half-open aligned spans specified there. Use all eight W287 settings and both driver assignments. Score each row, and separately the joint atlas allowing all omissions of zero, one or two entire rows. A position pair in multiple retained rows counts once. Treat exact source copying as a conditional assumption.

Each compared position has its own known forward ring permutation. If the two plaintext ranks are equal, composing one forward permutation with the inverse of the other gives a rank-pair relation between the two ciphertext glyphs. When the observed glyphs are the same, their ranks must be equal, and when they differ their ranks must be distinct. For each unordered raw glyph pair, maximize the number of registered relations that any single ordered rank pair could satisfy, relaxing compatibility with other glyph pairs. Sum unavoidable mismatches over raw glyph pairs. A positive sum refutes the exact-copy requirement for that fixed scope and any common bijective wire chart. A zero sum is only a necessary-condition pass. Compare the literal sorted-chart disagreement count separately. Do not retain rank pairs, infer charts, change alignments or fit plaintext.

Independently form rank-pair relations by taking the two forward images of every possible plaintext rank directly from the physical positions. Verify every grouped bound with bitset intersections by minimum satisfied count, rather than frequency counts over allowed pairs. Before opening the Eye rows, test 16 full supplied-chart plants, two per recipe, in which every atlas link joins identical latent source ranks. Assign ranks to connected source-coordinate components, draw a fresh bijective wire chart, and use the exact body lengths already recorded by the primary trial. Use seed 20261203287 + 5. Also test 128 tiny overlap fixtures against explicit rank-pair enumeration and a same-glyph edge between identity and a one-step cyclic permutation with no fixed point. No p-values or claims about how the atlas windows were selected.

## Follow-up 6 as fixed before running

Fixed at 2026-12-04T20:20:33Z. Test the closest stationary counterpart to F2260-33's header-selected disk. Keep W287's quotient phase, sign conventions, both ring orders and all framing. Hold the clock at `f // 8` throughout the body. The four settings act on the literal W004 full alphabet, including filler. Apply own and next-panel drivers, for eight comparisons. The zero-phase stationary rule is the identity regardless of signs or order, so include it once as a framing control and inspect all nine bodies. Require the same coherent-text and wrong-frame criteria as the primary run. The affine support result already covers strictly limited palettes at zero speed. Here inspect the full alphabet.

Use a distinct control for both the eight stationary comparisons and all 16 primary comparisons. Preserve the entire equality pattern across panels and positions, including distant repeats, by applying one common relabeling to the body glyphs. Fix all raw frames and all labels occurring in any body's first 24 cells. Among movable labels, shuffle only within groups of equal total body frequency across the nine panels. This also preserves the exact pooled histogram, each body's frequency spectrum and the no-double rule. It keeps numeric per-body histograms only up to the common relabeling. Produce 39 packets using 64-bit draws from `Random(20261203287 + 6)` in order, shuffling groups by increasing frequency and original labels ascending. Record the mobility and distinct draws and independently verify the complete equality pattern by first-occurrence indices. A lack of mobility makes this control unpowered. Choose one full null per comparison by the original first-30 palette count with earliest ties. Read all selected complete nulls and all nine-body stationary Eye candidates. This is a readability control, with palette counts used only for selection.

Before starting the script, clarified the control counts and redraw wording at 2026-12-04T20:20:57Z. Plant 16 bilingual full supplied-key packets under each of the four stationary rules using the synthetic chart from the primary trial. In control ticket `i=0..15`, set the panel `j` frame and passage as in the primary trial, including language by `(i//8+j) mod 2`. Reject identity null draws with at most 100 total attempts per packet. Compose the stationary forward columns independently and physically regenerate all glyphs and frames of both inputs to the stationary comparisons. For the progressive comparison reuse the independent replay from the primary test. No fitting or p-values.

## Follow-up 7 as fixed before running

Fixed at 2026-12-04T20:23:26Z after the constant-speed and stationary checks. Test one physical restart rule outside the affine menu. Reset the position clock at each rendered upper/lower row pair, assigning ordinal zero to the first body trigram in that row pair and increasing by one per retained trigram. The raw frame is outside the clock and cell 0 remains data. Keep the eight W287 settings, the quotient or zero phase at every restart, the sorted body chart and the wrong next-panel drivers. Retain all tail cells. No other traversal or restart is tried.

Generate 39 controls with a finer null than the first test. Keep frames, the first 24 body cells, and each physical row pair's histogram. Shuffle only the remaining cells independently within each row pair, using the existing no-double helper, and reject any resulting double across retained boundaries or between paired rows. Use natural panel and row-pair order, 64-bit draws from `Random(20261203287 + 7)`, 100 packet attempts and 10,000 attempts per shuffled segment. Read one full maximum-palette packet per setting and assignment, ties by draw order, and all 144 complete Eye decodes. Use the same readability requirement and full re-encryption as the primary menu.

Compute the primary clock from the CSV row-pair column and the independent forward clock from the physical triangle anchors reconstructed from JSON rows. Use 16 bilingual full supplied-key packets per recipe with the same frame and passage assignments as the primary trial. Generate rectangular synthetic paired rows in order with up to `7 + (ticket + panel + paired_row) mod 7` complete triangle columns, dropping unused positions at each body's end. Independently plant into physical rows, re-extract the full glyph list, and require exact text and glyph replay. Replay every target and matched null with the forward map and every physical eye orientation. Stop after this check if the literal and conditional evidence remains negative. No statistical claim.

## What was run

Run each command as `python3 -B scripts/work/W287/<file>.py` from the repository root in the table order. Python 3.9.6 and the standard library were sufficient. Each run used one process. The affine run overlapped the wire and capacity checks at separate times, with at most two processes active. Each receipt records the protocol digest, exact input hashes and counts. The replay engine builds forward permutations independently and recovers the trigram order from rendered orientations. Bulk output is under the ignored `generated/work_W287/scratch/` path, with sizes and hashes in the corresponding compact receipts. [Independent forward and physical replay](../../scripts/work/W287/replay.py) · [Authored controls](../../scripts/work/W287/passages.py)

| Test | Launch UTC, 2026-12-04 | Seconds | Script and compact receipt |
|---|---|---:|---|
| Literal progressive recipe | 20:06:10 | 9.903 | [trial.py](../../scripts/work/W287/trial.py) · [trial.json](../../results/work/W287/trial.json) |
| Unit-step support | 20:09:45 | 43.598 | [support.py](../../scripts/work/W287/support.py) · [support.json](../../results/work/W287/support.json) |
| Affine clock support | 20:12:53 | 337.611 | [affine.py](../../scripts/work/W287/affine.py) · [affine.json](../../results/work/W287/affine.json) |
| Unknown wire chart | 20:14:49 | 19.779 | [wire.py](../../scripts/work/W287/wire.py) · [wire.json](../../results/work/W287/wire.json) |
| Wire-rank capacity | 20:17:14 | 30.321 | [capacity.py](../../scripts/work/W287/capacity.py) · [capacity.json](../../results/work/W287/capacity.json) |
| Registered copy bounds | 20:19:44 | 12.266 | [copies.py](../../scripts/work/W287/copies.py) · [copies.json](../../results/work/W287/copies.json) |
| Stationary clock and common relabelings | 20:22:04 | 8.875 | [stationary.py](../../scripts/work/W287/stationary.py) · [stationary.json](../../results/work/W287/stationary.json) |
| Physical row-pair reset | 20:25:26 | 9.745 | [row_reset.py](../../scripts/work/W287/row_reset.py) · [row_reset.json](../../results/work/W287/row_reset.json) |

The first row-pair run at 20:24:39 UTC decoded the Eye candidates in memory and stopped on the null prefix assertion before writing or showing outputs. The guard compared a list to a tuple. At 20:25:20 UTC I corrected the representation check and ran the same recipes, null seed and inspection rule again. All original and null prefix checks then passed. After inspection I moved the six bulk files to the repository's existing ignored `scratch/` convention inside the owned generated directory and verified every retained digest.

## Results

### Literal trial and controls

The raw frames in natural order were 50, 80, 36, 76, 63, 34, 27, 77 and 33. All nine bodies started with glyph 66, which was decoded as data. The sorted body chart was exactly 0–82. The bodies had lengths 98, 102, 117, 101, 136, 123, 118, 119 and 113, totaling 1,027. The frame control aliases E2 at phase zero because the E2 and W2 frames have sector 4. In all four quotient-phase comparisons every driver changed.

The direct and independent engines agreed on 220,448 exhaustive rank cases, checking both forward and inverse actions. The 16 bilingual supplied-key packets under each of the eight recipes recovered 1,152/1,152 complete bodies and 145,512/145,512 characters. The shifted frame left 64 identical effective drivers across the controls. All other 1,088 wrong-driver bodies differed from their planted text. Seventy planted ciphertext bodies had no doubles before conditioning.

I inspected all 144 complete Eye decodes and 144 complete decodes from the 16 selected null packets. Zero yielded sustained English or Finnish. The independent physical comparison replayed 49,728 Eye orientations and 1,939,392 shuffled orientations over 5,616 null decodes. The 39 nulls retained their exact frames, first 24 body cells, body counts and no-double constraint. Thirteen packet attempts were rejected at the prefix boundary, and accepted packets changed 783–802 body cells.

| Rule | Own frame palette cells | Own frame selected-null cells | Next frame palette cells | Next frame selected-null cells |
|---|---:|---:|---:|---:|
| Listed, zero, direct | 371 | 374 | 363 | 390 |
| Listed, zero, complement | 363 | 406 | 365 | 400 |
| Listed, quotient, direct | 363 | 386 | 345 | 375 |
| Listed, quotient, complement | 370 | 389 | 369 | 388 |
| Reverse, zero, direct | 360 | 379 | 375 | 390 |
| Reverse, zero, complement | 348 | 390 | 359 | 402 |
| Reverse, quotient, direct | 348 | 379 | 340 | 386 |
| Reverse, quotient, complement | 378 | 394 | 375 | 410 |

Each palette count uses all 1,027 decoded cells. The table records the selection measure and gives no significance claim.

### Fixed wire chart with arbitrary final naming

The unit-step calculation covered 31,872 schedules per panel and independently reproduced all 286,848 histograms, covering 32,732,544 body-cell assignments. All 32 no-double supplied-key positives passed in 1–5,364 attempts, and all six boundary fixtures hit their expected counts. The affine calculation independently replayed every one of the 11,760,768 positive-step cases, and all 2,000 tiny and 3,071 full-size origin checks passed. The clock-reflection identity covers the opposite speeds. Stationary composition preserves distinct wire-label support.

| Panel | Minimum support, unit step | Cells outside any 30 ranks, at least | Cells outside any 40 ranks, at least | Minimum support, any nonzero speed | Stationary support |
|---|---:|---:|---:|---:|---:|
| E1 | 47 | 17 | 7 | 42 | 56 |
| W1 | 48 | 18 | 8 | 45 | 56 |
| E2 | 51 | 23 | 11 | 49 | 61 |
| W2 | 49 | 19 | 9 | 46 | 61 |
| E3 | 55 | 34 | 18 | 54 | 67 |
| W3 | 52 | 26 | 12 | 51 | 65 |
| E4 | 51 | 25 | 11 | 50 | 61 |
| W4 | 52 | 24 | 12 | 49 | 68 |
| E5 | 51 | 22 | 11 | 48 | 63 |

No schedule had support at most 40. Keeping the same raw frame, treating the leading 66 as another marker and starting the affine clock one cell later would lower support by at most one because the origin is already free. Even that change leaves every panel above 40. These are literal-ring results with the sorted wire chart and any bijective plaintext naming.

### Free common wire chart with fixed plaintext palettes

All 16 shuffled-wire packets recovered their exact supplied text under the known chart. The alternating negative forced at least 90, 86 and 66 outside cells for the 30-, 32- and 40-symbol palettes. The five-rank foil passed the local bound and failed all 120 bijections. The capacity audit rechecked all 1,728 prior pair counts by the inverse route and verified all 128 tiny matrices against their exhaustive optima. Its finite certificate menu attained those optima in 69/128 tiny cases.

| Palette | Own-frame pairs surviving local test, of 288 | Own-frame pairs surviving capacity | Least forced misses over all own-frame pairs | Next-frame pairs surviving capacity, of 288 |
|---|---:|---:|---:|---:|
| 30 symbols | 44 | 0 | 14 | 0 |
| 32 symbols | 44 | 0 | 6 | 0 |
| 40 symbols | 50 | 5 | 0 | 4 |

Each pair is one setting and two bodies. The joint local bound over all nine bodies under the eight actual-frame settings was 179–335, 150–291 or 86–186 misses, respectively. A zero capacity bound leaves the 40-symbol pair unresolved. No chart assignment was fitted or reported.

### Registered copies under arbitrary common charts

The 18 rows contained 515 position pairs counting overlap and 365 distinct comparisons. Sixteen supplied-chart packets passed on all 365 links, as did the tiny relation controls. The sorted chart disagreed with 353–365 registered pairs across actual-frame recipes. Under any common wire chart and any common bijective plaintext naming, those recipes still needed at least 36–43 disagreements across the full atlas. The next-panel comparison needed at least 22–38. Every actual-frame recipe still needed at least 26 disagreements after any two atlas rows were deleted. All 2,752 rule/driver/omission scopes were replayed. Each literal recipe kept 1–3 of 18 individual rows locally compatible with free naming. Those conditional necessary bounds leave the atlas's interpretation as actual plaintext copies open.

### Stationary and paired-row decodes

I inspected 72 stationary Eye outputs, nine identity-control outputs and 216 outputs from selected common-relabeling nulls. None was readable. All 576 supplied-key stationary bodies recovered exactly. The topology null fixed 60 body labels and had 103,680 possible relabelings including identity. All 39 accepted packets were distinct and changed 61–154 cells, while keeping the entire cross-panel equality pattern. Exact physical replay passed for all 8,424 null decodes.

The row-pair restart yielded 4–6 clock runs per body, with 43 shuffle segments after the retained prefixes. All 1,152 supplied-key bodies and every real and null glyph replayed. The 39 accepted nulls changed 744–772 cells after 13 rejected draws. I inspected 144 complete Eye decodes and 144 selected null decodes. None had coherent text. The 16 Eye palette counts ranged from 351 to 388. Every selected complete null tied or exceeded its corresponding count.

## Limits

The readability verdict covers the literal four keyword rings, W004's alphabet, the sorted body chart, the tested drivers and the three explicit restart conventions. The affine proof only bounds alphabet capacity under one common clock within each body. Its exact coverage does not extend to independently moving ring clocks or different wire charts. The wire-capacity test holds the eight original recipe clocks and the specified plaintext palettes fixed. The atlas checks are conditional on exact source equality at the printed positions.

All W287 work stayed within its owned paths. The two derived files and the printed atlas coordinates were the only Eye inputs. No fitted Eye key recovery, recovery gate, external access, game action or commit was performed.

## Next

There is no further literal variant grounded by the cited indicator and four place words. Another Eye trial would need a sourced alternative ring layout or advance rule, with an independently demonstrated supplied-key encoder first. Estimate 45–60 minutes for such a separately specified trial.

WORK_SUMMARY id=W287 verdict=NOTHING readable=no gate=none eye_data=yes minutes=27
