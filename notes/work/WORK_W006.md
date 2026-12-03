# W006 — Order swaps and short gaps at opening forks (Codex worker, GPT-6.2 Sol, 2026-12-03 08:12:04–08:17:56 UTC)

## Result

The scan found zero block-order swaps, zero swaps with a one-glyph edge change, and zero flanked insertions at the recorded Eye forks.
The planted patterns all replayed, and all 399 matched nulls also scored zero.
This closes the specified literal signatures within the first 36 body cells.
Whether shared source blocks survive a stateful cipher as a different pattern remains unknown.

## Test as fixed before running

Fixed 2026-12-03T08:14:46Z. Use the canonical trigram values from
`data/derived/trigrams.csv`, cross-checked against the values in
`data/derived/messages.json`. Read bodies in E1,W1,E2,W2,E3,W3,E4,W4,E5 order.
Drop raw index 0 and use only body cells [0,36). Validate the first mismatch
for every pair against the five opening-tree nodes in
[Eye facts 43 and 154](../EYE_FACTS.md) and the
[published divergence profiles](../DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md).
The 36 unordered pairs are assigned to depths 2/5/9/20/24 with
18/9/3/3/3 pairs respectively. Anchor each test to that pair's first mismatch.

- Exact reversal. Enumerate ordered lengths 3–6 for each of two contiguous
  literal cores A and B. Require distinct glyph strings and a match of both
  cores in the order AB in the earlier panel and BA in the later panel.
- Edge-change reversal. Keep the same 3–6 conserved cells in each core. Allow
  one extra glyph immediately before or after either core in either panel, or
  one unequal glyph adjoining the same core edge in both panels. The latter is
  an edge substitution with a surviving contiguous core of 3–6 cells.
  Start both whole segments at the fork, including any leading edge glyph.
  Count an extra glyph at the join once, since either neighboring core can own
  it. Count distinct matched coordinates and edit coordinates once per pair.
- Insertion. Try k=1,2,3 in both directions. The short panel has exact flanks
  [d−4,d) and [d,d+4) at fork d. The long panel has the same flanks at
  [d−4,d) and [d+k,d+k+4), with k glyphs in between. Require every cell to
  fall in [0,36). Depth 2 has insufficient left flank. Group hits by the
  fork, both literal flank strings and the complete literal inserted string.
  A hit qualifies only if the group contains a second unordered panel pair.
  Pairs may share a panel, so recurrence here is evidence across pair
  comparisons whose dependence is retained in the null.

The menu is 576 exact reversal layouts, 3,438 added-edge layouts, 2,292
substituted-edge layouts and 108 directional gap layouts after the window
cut, per sheet. Report added and substituted edge counts as subtypes of a
single arm and raw gap hits alongside the replicated gap count. The three
scores are counts of exact reversal, edge-change reversal and qualifying
insertion witnesses respectively.

Replay deterministic glyph plants for exact reversal, reversal with an
extra edge glyph, reversal with a substituted edge glyph, and a replicated
insertion. Also check that removing the second insertion comparison leaves
only an unqualified gap and that depth 2 gives no gap trial. Verify score
counts with an independent remove-and-rotate / remove-and-align recount.
These controls test detection and indexing.

For the null use Python's `random.Random(20261203006)`. In each attempted sheet
visit clocks 0 through 35 in order. At each clock sort the distinct occupied
labels and sample equally many different images from the sorted full 83-label
body alphabet, assigning them in that order. Apply this one mapping to all
nine panels at that clock. Restart the entire draw upon any within-panel
adjacent double inside [0,36). Accept 399 sheets, with at most 50,000 total
attempts. Plants use no random draws. Validate all same-clock pair equality
bits and zero doubles in every accepted sheet and run the entire menu on each.

Per arm use the inclusive upper empirical tail (1 + number of accepted null
scores at least the Eye score)/400, with Holm correction across the three
arms. SIGNAL requires at least one qualifying Eye witness and adjusted
p ≤ .05 in its arm. NOTHING requires no raw Eye witnesses across the
completed menu. Raw witnesses without a qualifying statistical lead, a
failed control or an unfinished screen give UNCLEAR. The finite negative
addresses these literal glyph signatures in the stated window.

[CHECK_2266](../check/CHECK_2266.md) identifies the four ideas and their
overlaps. Targeted searches in `notes/IDEAS.md` and `data/research-map.json`
found no completed instance of this exact menu. The
[divergence profiles](../DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md) and
[POSTDIV1272](../POSTDIV_20261110.md) measured same-clock returns.
[Related-text models](../RELATED_TEXT_MODELS_20261025.md) tested broader
source indels and relabelled copy offsets. This screen asks for crossed
literal block identities or an exact offset right flank with recurring gap
content. It adapts the common per-clock permutation in
[`bf2107_pilot.py`](../../scripts/bf2107_pilot.py) to whole-sheet rejection.

## What was run

Ran `python3 -B scripts/work/W006/opening_forks.py --plants-only` before
opening the Eye inputs, then ran `python3 -B scripts/work/W006/opening_forks.py`
under Python 3.9.6. The main run began at 08:17:16 UTC and took 11.72 seconds
including controls. One process scored the Eye sheet and all 399 accepted
null sheets, each with 6,414 eligible layouts. The null sampler rejected
4,172 of 4,571 attempts for an adjacent double. All 399 accepted sheets
retained every within-clock panel equality and the archived fork depths.
The independent remove-and-rotate / remove-and-align recount matched all
406 scored sheets, including six plants. The full receipt records the input,
script and frozen protocol hashes, observed witness lists and every accepted
null score. [Script](../../scripts/work/W006/opening_forks.py) ·
[Receipt](../../results/work/W006/screen.json)

## Results

| Fork | Panel pairs | Exact layouts | Extra-edge layouts | Substituted-edge layouts | Gap layouts |
|---:|---:|---:|---:|---:|---:|
| 2 | 18 | 288 | 1,728 | 1,152 | 0 |
| 5 | 9 | 144 | 864 | 576 | 54 |
| 9 | 3 | 48 | 288 | 192 | 18 |
| 20 | 3 | 48 | 288 | 192 | 18 |
| 24 | 3 | 48 | 270 | 180 | 18 |
| **Total** | **36** | **576** | **3,438** | **2,292** | **108** |

| Arm | Eye witnesses | Null sheets with any | Null scores ≥ Eye | Upper p | Holm p |
|---|---:|---:|---:|---:|---:|
| Exact reversal | 0 | 0/399 | 399/399 | 1.000 | 1.000 |
| Edge-change reversal | 0 | 0/399 | 399/399 | 1.000 | 1.000 |
| Replicated insertion | 0 | 0/399 | 399/399 | 1.000 | 1.000 |

Both edge-change subtypes were zero. There were zero raw insertion hits
before the replication condition. The three reversal plants reproduced the
intended swapped cores and edge glyphs. The exact plant also matched some
extra-edge layouts because the allowed terminal edge can consume the next
glyph. For each gap length 1–3, the gap plant gave two qualifying panel
comparisons, and the isolated comparison gave one raw gap and zero qualified
hits. The depth-2 flank check passed. The Eye result yielded no witness
strings to inspect. This was a structural screen with no plaintext or key
recovery step.

## Limits

The result applies to the canonical framing, first mismatch of each pair,
declared core sizes, and the specified single edge change or single short
gap. Depth 2 has no four-cell left flank, and the 6+6 reversal with an edge
change exceeds the window at depth 24. A shared panel can contribute to
more than one candidate comparison. The null preserves that dependence and
conditions on all same-clock equalities, so the tail tests across-clock
structure. The literal plants establish that these patterns can be detected
when present. Sensitivity to reordering or insertion before a stateful or
position-dependent encoding remains unknown.

## Next

On synthetic sheets, measure how often a specified shared-reset encoder
preserves a repeated-label pattern across the two moved cores or across an
inserted gap. Freeze the matching rule and encoder before planting. Cost
about 45 minutes.

WORK_SUMMARY id=W006 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
