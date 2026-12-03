# W011 — Recount the two orientation alphabets (Codex worker, GPT-6.2 Sol, 2026-12-03T08:20:03Z–2026-12-03T08:26:28Z UTC)

## Result

The saved geometry and CSV agree on all 1,036 trigrams. The 520 down-tip and 516 up-tip occurrences each cover 83 literal types.
Under the Part 18 replication recipe, the two supports cover all 125 values and share 41. The canonical supports both equal 0–82.
The expansion comes from assigning different numbers by orientation. The intended cipher alphabet and plaintext remain unresolved.

## Test as fixed before running

Frozen at 2026-12-03T08:23:04Z before opening the two derived Eye inputs.

- **Inputs and scope.** Use only `data/derived/trigrams.csv` and `data/derived/messages.json` for the Eye count. Include the first trigram and every final partial row pair, for all 1,036 trigrams in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use the repository digit labels center/up/right/down/left = 0/1/2/3/4. The geometry replay will sort the saved glyphs by `x2` within each row pair, group consecutive triples and identify the tip from the point whose row differs from the base's row. Require adjacent horizontal positions, a centered tip, full one-use glyph coverage and exact agreement with every CSV row and saved JSON trigram. Use the read-only row-weave helper in `scripts/corpus.py` as a reference. [Data conventions](../../data/README.md)
- **Orientation names and canonical map.** Report shapes by tip location. Ciderhelm calls the first, top-base triangle downwards and gives its orthodox order as 021. That is repository `up`. Ciderhelm's upwards triangle has a bottom base and is repository `down`. Index each physical triple left/middle/right as 0/1/2. Count literal left/middle/right triples by shape. For the canonical joint map use 021 for down-tip and 201 for up-tip, evaluated as `25a+5b+c`. Tabulate both orientation counts at each canonical label and its two conversions to the alternate labels.
- **Part 18 recipe.** Use the explicit replication steps because they specify both the pupil swaps and the positional orders and agree with the heading. The intervening sentence gives 012 for upwards, in conflict with those steps. Down-tip swaps left and right pupils (4↔2), then reads 120. Up-tip swaps up and down pupils (1↔3), then reads 102. Evaluate those triples as `25a+5b+c`. The unmodified Egg Order uses the same positional permutations. Its right-to-left digit reversal converts 120/102 to the canonical 021/201. A common digit reversal would just rename values in the Master Rules result. The menu is one canonical map and one fixed Part 18 map. Keep the source's 1,035 count as a discrepancy to report. [Ciderhelm, Part 18](https://docs.google.com/document/d/1EwnCgP4eq1g_M2iZObSDZdhV3fFoZ0RXRBXWrUm-hw0/edit) · [F2251-28 and F2251-29](../gather/GATHER_2251.md#information) · [CHECK_2251](../check/CHECK_2251.md)
- **Controls.** Use a planted strip with top row `421` and bottom row `032`. In geometric order its literal triples are `402` and `312`, canonical labels 110 and 66, and Part 18 labels 22 and 82. In each representation apply one common bijection of pupil names, `(0,2,3,4,1)`, to the resulting triples of both orientations. Check that the counts and the union/intersection sets are transported exactly by the same label map, including the per-type frequencies. Check that reversing the unmodified Egg digits gives the canonical value at every position. These are exact checks. The protocol makes no statistical claim.
- **Decision.** Grade the pooled literal support for each shape against 83. Grade the Part 18 union against the complete range 0–124 and the intersection against 41, only if the recipe is source-pinned and the controls and replay pass. A missing type or different count falsifies that specific count under the pinned reading. Per-message counts are descriptive. A source ambiguity that prevents pinning the recipe leaves the alternate overlap UNKNOWN and the overall result UNCLEAR. A failed corpus integrity check blocks grading. Confirmation or refutation of a representational count alone is NOTHING for a cipher lead. The screen does not fit any key or attempt decryption.
- **Prior overlap.** The targeted ledger entry I2251-7 is unrun. The source checker confirmed that Ciderhelm printed the two 83s and the 125, with 41 following by inclusion-exclusion. Toboter's earlier shared pupil-renaming sweep measured small combined supports. Lymm discussed parity-wise renamings, and the Egg Order check overlaps that work. This recount tests the full saved geometry and the specific orientation-dependent pupil swaps, and retains the exact type counts and conversion map. [IDEAS](../IDEAS.md) · [CHECK_2251](../check/CHECK_2251.md) · [F2157-36 and S2157-40](../gather/GATHER_2157.md) · [F2248-15](../gather/GATHER_2248.md#information)

## What was run

Ran `python3 -B scripts/work/W011/recount.py` with Python 3.9.6 at 2026-12-03T08:25:03Z. The single process took 0.25 seconds wall time. It checked the planted strip before opening the Eye inputs, then replayed 3,108 saved pupil coordinates and all 1,036 trigrams. A preflight stopped at the planted strip because the pupil lookup used its arguments in the wrong order. The correction preceded Eye input access and left the protocol intact. A second run reproduced both output files byte for byte.

An independent recount from CSV recovered all 750 type-count cells and 250 canonical-to-alternate mapping cells. The script and compact receipts are [recount.py](../../scripts/work/W011/recount.py), [recount.json](../../results/work/W011/recount.json), and [type_counts.csv](../../results/work/W011/type_counts.csv). The receipt pins the two Eye inputs. The 257,308-byte [public source export](https://docs.google.com/document/d/1EwnCgP4eq1g_M2iZObSDZdhV3fFoZ0RXRBXWrUm-hw0/export?format=txt) had SHA-256 `1e556776ec5caa2d1b5477d08aea90b35da0b5f64a3c89071d203531b22954d6`. The frozen test section had SHA-256 `3a9870672594e4644ffd58b4e4996546b016c0c9c41a57cdd792a5da1ecb51aa`.

## Results

| Representation | Down-tip types | Up-tip types | Union | Intersection | Exclusive per shape |
| --- | ---: | ---: | ---: | ---: | ---: |
| Literal left/middle/right | 83 | 83 | 105 | 61 | 22 |
| Canonical | 83 | 83 | 83 | 83 | 0 |
| Part 18 Master Rules | 83 | 83 | 125 | 41 | 42 |

Every canonical value from 0 to 82 occurs in each shape. Every Master Rules value from 0 to 124 occurs in the pooled corpus. Exactly 41 of the 125 Master Rules values occur in both shapes (32.8%). The common pupil relabel transported the full frequency tables, unions and intersections in all three representations. Reversing the unmodified Egg digits recovered the exact canonical value at every position.

| Message | Down-tip occurrences | Up-tip occurrences | Down-tip types | Up-tip types |
| --- | ---: | ---: | ---: | ---: |
| E1 | 50 | 49 | 38 | 37 |
| W1 | 52 | 51 | 39 | 37 |
| E2 | 59 | 59 | 45 | 43 |
| W2 | 51 | 51 | 34 | 39 |
| E3 | 69 | 68 | 46 | 48 |
| W3 | 62 | 62 | 41 | 45 |
| E4 | 60 | 59 | 44 | 40 |
| W4 | 60 | 60 | 46 | 45 |
| E5 | 57 | 57 | 43 | 40 |

The type-count table uses one row per base-5 value from 000 to 444. Its six frequency columns tabulate the literal, canonical and Master Rules readings by shape. Its last two columns map that row's canonical value to the Master Rules value for each shape. The outputs inspected were counts and label maps. This screen generated no plaintext candidates.

## Limits

The overlap is a property of the specified numbering on the saved corpus. For either fixed shape, reverse the digits and undo that shape's pupil swap to recover the canonical value exactly. Whether a cipher treats the two orientations as different symbol classes remains open. The source's 1,035 total is still one below the reproducible 1,036, and the reason for the discrepancy is unknown.

## Next

- If the author's exported table is still public, compare its row lengths with the saved geometry to locate the one-trigram discrepancy. About 20 minutes.

WORK_SUMMARY id=W011 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
