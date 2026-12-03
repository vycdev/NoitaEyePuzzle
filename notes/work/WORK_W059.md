# W059 — Test rotated equality patterns across registered windows (Codex worker, GPT-6.2 Sol, 2026-12-03 09:29:50–09:36:25 UTC)

## Result

Nine pairs of registered windows match after rotation and glyph relabelling, spanning six body pairs.
None of the 399 shifted controls reached nine, giving an inclusive p of .0025 and meeting the fixed SIGNAL rule.
Every gain reuses 27 cells of a known alignment and adds a single correspondence between two glyphs that occur only once in their windows.
The result describes the registered ciphertext windows. Any independent phase structure or plaintext interpretation remains unresolved.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:31:49Z before reading the trigram values or scoring rotations.

- **Scope and inputs.** W059 implements I2240-30 from [GATHER_2240](../gather/GATHER_2240.md), as narrowed by [CHECK_2240](../check/CHECK_2240.md). Use every endpoint of P01–P18 in the [passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md). Deduplicate by (body, start, width). The atlas indexes `values[1:]` from zero. Read the ciphertext only from `data/derived/trigrams.csv` in E1,W1,E2,W2,E3,W3,E4,W4,E5 order, dropping CSV index 0 from each body before applying atlas coordinates.
- **Historical overlap.** The targeted ledger and map searches locate I2240-30 as a proposal and the step 286 atlas as verification of the step 273 aligned catalogue and flanks. The checker distinguishes this test from the earlier diagonal and reversed comparisons. No completed scan of nonzero rotations for this endpoint panel surfaced. Use the existing first-occurrence signature routine in `scripts/tier1_numeric_isomorphs.py`, recomputed separately after each rotation. The scan uses the registered intervals without expanding the historical diagonal menu.
- **Menu.** Compare all unordered distinct endpoints of equal width from different bodies, ordered by natural body order and then by coordinate. Each side must have at least three extra occurrences beyond first occurrences (width minus distinct labels) and at least two labels of multiplicity two or more. Compute full first-occurrence signatures, including singleton positions. A pair with equal signatures at shift zero is ineligible, even if a nonzero shift also matches. This is the checker's criterion for a match gained from a different start. For every remaining pair of width *w*, test all left shifts of the second window from 1 through *w*−1. Count an endpoint pair once, retaining every matching shift and the induced forward and inverse glyph maps. Replay all positions for each map. Independently compare every eligible Eye shift and the zero-shift exclusions using forward and inverse map consistency directly.
- **Controls.** Use A = (0,1,0,2,1,3,0,4). The positive is a right shift by three followed by adding ten to every label. It must gain exactly left shift three with the intended bijection. The equal-histogram negative is (10,11,12,10,11,13,10,14). It must gain zero shifts. A relabelled A at zero phase must be excluded. Two tiny null fixtures check rejection at the unchanged prefix boundary and at a new internal suffix seam. Replay the full menu with exactly the same eligibility filters on each simulated packet.
- **Null.** Draw 399 packets with replacement using Python `random.Random(590224030)`. For each of the nine bodies independently, leave body positions 0–23 unchanged and circularly left-shift body positions 24 onward (CSV index 25 onward). Enumerate all offsets including zero and reject any offset creating an adjacent double anywhere in the resulting linear body, including across the unchanged prefix and the internal suffix wrap. Sample uniformly from the legal offsets. No across-message or end-to-start adjacency check. The original dropped frame and first 24 body glyphs remain unchanged. Extract the original atlas coordinates from every packet and recompute repeat and shift-zero eligibility there.
- **Decision.** Let T be the number of unique endpoint pairs gaining a match anywhere in the rotation menu. Use the inclusive upper tail p = (1 + number of null packets with T at least the Eye T) / 400. SIGNAL requires valid gains in at least two distinct unordered body pairs and p ≤ .05. Zero confirmed gains gives NOTHING for this menu. Any nonzero count missing either lead requirement gives UNCLEAR. A failed control or incomplete run leaves the corresponding claim unverified. Report the geometric menu, eligible pair and rotation counts, zero-shift removals, gains, body-pair diversity and null distribution. The coordinates were historically selected on the Eyes, so the null provides a conditional screen at those coordinates.

## What was run

Run `python3 -B scripts/work/W059/scan.py` from the repository root using Python 3.9.6. One process used the standard library and imported the repository’s corpus name order and first-occurrence signature routine. The first attempt at 09:33:17 UTC stopped before scoring because the input assertion expected the common 66 at raw index 0. The guard was corrected to require 66 at body index 0 (CSV index 1), as fixed in the protocol. Scoring began at 09:33:33 UTC and took 5.596 seconds. The replay at 09:35:00 UTC took 5.674 seconds and reproduced all original receipt fields except runtime.

The 18 registered rows replayed at zero rotation. Their 36 endpoint occurrences gave 29 distinct intervals. The run scored 399 legal shift packets using seed 590224030. All scored packets preserved the body prefix, the suffix multiset and the absence of adjacent doubles. The [compact receipt](../../results/work/W059/screen.json) contains the input digests, frozen protocol digest, legal shift sets, all draw offsets, menu counts and explicit forward and inverse bijections.

## Results

| Width | Unique endpoints | Cross-body pairs | Removed at shift zero | Eligible pairs | Nonzero rotations | Gains |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 25 | 6 | 11 | 5 | 6 | 144 | 0 |
| 26 | 2 | 1 | 1 | 0 | 0 | 0 |
| 27 | 2 | 1 | 1 | 0 | 0 | 0 |
| 28 | 9 | 33 | 10 | 23 | 621 | 9 |
| 30 | 2 | 1 | 1 | 0 | 0 | 0 |
| 33 | 6 | 11 | 3 | 8 | 256 | 0 |
| 34 | 2 | 1 | 1 | 0 | 0 | 0 |
| **Total** | **29** | **59** | **22** | **37** | **1,021** | **9** |

All 29 Eye endpoints passed the repeat floor. A direct bijection check agreed on all 59 zero-shift comparisons and all 1,021 scored rotations. Each gain had one matching shift and a 25-label map whose forward and inverse replay each covered all 28 positions.

| Null gains per packet | 0 | 1 | 2 | 4 |
| --- | ---: | ---: | ---: | ---: |
| Packets | 370 | 22 | 6 | 1 |

The null packets scored 428,002 rotations in all, ranging from 439 to 1,620 per packet with median 1,068. None reached the Eye count, so the inclusive tail was 1/400 = .0025. The synthetic positive recovered exactly left shift three and its known bijection. The equal-histogram negative had zero hits over seven shifts, the zero-phase control was excluded, and both adjacent-double guard controls passed.

All hits are listed below. Starts are zero-based in the framed body. The signed shift is applied to the second window, with positive denoting a left shift. The last column gives the single glyph correspondence outside the atlas’s linear position pairs. Atlas rows shown each cover 27 of the hit’s 28 positions.

| First window start | Second window start | Shift | Atlas rows covering 27 | Boundary glyphs |
| --- | --- | ---: | --- | --- |
| E3 62 | E4 70 | +1 | P06 | 22 → 56 |
| E3 62 | W4 73 | +1 | P07 | 22 → 19 |
| E3 62 | E5 71 | +1 | P08 | 22 → 5 |
| E4 70 | W4 74 | −1 | P09 | 56 → 29 |
| E4 70 | E5 72 | −1 | P13, P14 | 56 → 5 |
| E4 71 | W4 73 | +1 | P09 | 23 → 19 |
| E4 71 | E5 71 | +1 | P13, P14 | 23 → 5 |
| W4 73 | E5 72 | −1 | P16, P17 | 19 → 5 |
| W4 74 | E5 71 | +1 | P16, P17 | 29 → 5 |

The overlap check was performed after scoring, at the nine reported hits only. All 18 glyph occurrences in the boundary column have multiplicity one in their respective windows. The scan produced glyph correspondences only and made no readability calls.

## Limits

The inclusive tail measures enrichment at historically selected coordinates against independently shifted suffixes. The null shifts also displace the known linear matches, so it leaves open whether rotating the ends adds evidence beyond those matches. All nine gains come from neighbouring cuts in one four-body cluster. Their extra correspondences add zero repeated-label ties. Other widths, starts and explanations for the known alignments remain open beyond the declared menu. Plaintext and key recovery remain untested.

## Next

- In about 30 minutes, design a control that preserves the known linear overlap and look for boundary pairings that add a repeated-label tie at independently specified endpoints.

WORK_SUMMARY id=W059 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=7
