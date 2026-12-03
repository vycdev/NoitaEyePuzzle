# W024 — Look for reserved save and restore glyphs (Codex worker, GPT-6.2 Sol, 2026-12-03T08:36:29Z–2026-12-03T08:42:44Z UTC)

## Result

The screen checked all 6,806 ordered pairs of body glyphs for reserved save and restore markers.
All 6,442 pairs with enough possible events failed the required alternation in at least one panel.
The exact-restore toy encoders produced the expected two-glyph headers, and no complete motif occurred in the Eyes or the 399 shuffled packets.
The result rules out the declared visible-marker model at its minimum of three events across two panels. Hidden operations and other marker conventions remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T08:38:33Z, before opening the Eye tables or running the controls. Targeted searches found the I2138-3 proposal and related internal checkpoint machines. Marathon 35 addressed adjacent-repeat legality for linked decks. W024 tests globally reserved visible glyphs and literal equality of following headers. No earlier execution of this exact screen was found. [I2138-3](../gather/GATHER_2138.md#ideas), [idea ledger](../IDEAS.md), [research map](../../data/research-map.json), [Marathon 35 restore question](../MARATHON35_20261030.md#unbuilt-queue-ranked-by-cheapness-times-plausibility).

- Use the orthodox numeric labels from `data/derived/trigrams.csv`, cross-check the full nine sequences against `data/derived/messages.json`, and work in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Remove only the frame at CSV index 0 from each panel. Keep all 1,027 body cells, including the common opening. Use the same one-based body positions as the corresponding CSV indices. The corpus generator documents the format and writes outside the work item's paths, so the run will use its read-only loader to check the companion table. No other data inputs.
- Test all 83 × 82 = 6,806 ordered distinct body-label pairs. Project each body to the two proposed markers. Each nonempty projection must be `(SR)*S?`. Reject physically adjacent markers anywhere, including before a trailing unmatched save. Pair each save with the next restore in that panel. Require at least three completed pairs across at least two panels containing completed pairs. A trailing unmatched save has no header obligation. After each member of each completed pair, require two immediately following cells in the same body, both ordinary. Require the two ordered glyphs to match literally within every pair. Headers may differ across events. No regrouping, wildcard, or trimming.
- Before reading the Eyes, generate three paired toy controls with seeds 24024010–24024012 using an eight-tick clock and a seven-state register. A marker writes its reserved glyph without advancing either state. Save records both states. Exact restore reinstates both, and clock-only restore reinstates the clock. Each matched pair uses the same two known header tokens. The selected markers have two events in one panel and one in another. Include a trailing unmatched save in the first panel and a marker-free third panel. Plant distinct headers across some events. The between-marker ordinary run advances the register by one mod 7, so clock-only restoration fails equality at every event even though the same marker grammar and support survive. Independently replay ordinary emissions from closed-form chunk updates and independently check the grammar using a direct projection and regular expression. Include hand-built boundary controls and compare both scans over the full Eye menu and the first and last null menus.
- Use 399 independent packets of within-body uniform multiset shuffles conditioned on no adjacent equal glyphs. Shuffle each entire body independently, including its opening, and reject proposals containing a double. Use Python `random.Random(24024013)` and the existing W007 rejection sampler with 100,000 proposals per body. Retain lengths and per-panel glyph counts. Run the entire 6,806-cell menu on each accepted packet. Report stage totals in order of possible event support from marker counts, exact alternating projection, nonabutting markers, actual event support, legal two-cell headers, and equality. Grade only the complete motif.
- Let T be the number of ordered pairs that pass every requirement in a packet. Compare Eye T with the same full-menu T on each null. Count equality in the conservative upper tail `(1 + number of null T >= Eye T) / 400`. A completed run with Eye T = 0 excludes this declared minimum-event model and is NOTHING. Eye T > 0 is a structural SIGNAL only at menu-wide p ≤ .05, otherwise UNCLEAR. A failed control blocks grading. Caps or incomplete nulls leave the uncompleted comparison UNKNOWN. This is a structural screen with no plaintext or key recovery.

## What was run

Ran `python3 -B scripts/work/W024/marker_screen.py` with Python 3.9.6 in one process. It verified all nine untrimmed CSV sequences against the JSON table, then excluded index 0 from each panel as fixed above. The Eye and null runs covered 2,722,400 ordered-pair trials. A separate direct-projection scan agreed pair by pair on the Eye, first null and last null menus, totaling 20,418 pair checks. The measured runtime was 42.20 s, including 1.09 s for Eye loading and scan and 41.08 s for the nulls. The null sampler completed 3,591 accepted body shuffles in 14,077 proposals, with a maximum of 30 proposals for one body draw. [Script](../../scripts/work/W024/marker_screen.py), [receipt, settings and input hashes](../../results/work/W024/marker_screen.json).

## Results

| Cumulative requirement | Eye pairs | Null packets with ≥1 pair | Maximum pairs in a null packet |
| --- | ---: | ---: | ---: |
| Marker counts allow three events across two panels | 6,442 | 399 | 6,442 |
| Alternating marker projection in every panel | 0 | 10 | 1 |
| Nonabutting markers | 0 | 10 | 1 |
| Enough completed events | 0 | 10 | 1 |
| Two ordinary cells after each matched marker | 0 | 7 | 1 |
| Identical ordered headers in every completed event | 0 | 0 | 0 |

The 364 remaining Eye pairs had insufficient potential support even before checking order. The full-menu score was zero for the Eyes and all 399 nulls, giving an upper-tail p of 1.000 under the fixed tie rule. The exclusion follows from the complete Eye enumeration, with failure already at the required ordering.

The independent encoder replay matched all 282 toy emissions. The two marker scans agreed on every toy-menu pair and all 11 boundary cases. The planted pair `(14, 15)` was the sole survivor in each of the three exact-restore packets. Clock-only restoration kept the markers legal and produced unequal headers in all nine completed events, with zero survivors in all three packets. For seed 24024010, the first exact-restore event gave `(13, 12)` after both markers. The corresponding clock-only event gave `(13, 12)` after save and `(1, 0)` after restore. The screen emitted no plaintext.

## Limits

The exclusion covers two distinct, globally reserved output labels in the orthodox body reading, with the frozen start, alternation, spacing, header and minimum-event requirements. Fewer events, nested checkpoints, hidden markers and other charts remain outside its scope. The null preserves each panel's glyph multiset and lack of adjacent doubles while randomizing the shared opening and the rest of the order. The screen gives no plaintext or key recovery evidence and earns no owner-gate credit.

## Next

None for the declared model.

WORK_SUMMARY id=W024 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
