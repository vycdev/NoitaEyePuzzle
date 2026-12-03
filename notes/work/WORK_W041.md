# W041 — Restore terminal matches omitted by the historical scanner (Codex worker, GPT-6.2 Sol, 2026-12-03T09:06:57Z–2026-12-03T09:13:42Z UTC)

## Result

Correcting the two historical range errors added 663 legal window checks across the 18 registered anchors.
Both scans recovered the same 30 physical occurrences, with zero gains across all 12 distinct signatures.
The planted endpoint and longer-panel matches passed, and an independent scan agreed on every Eye match.
This closes the range audit for those signatures and anchors. Other signatures and cipher mechanisms remain open.

## Test as fixed before running

Protocol recorded 2026-12-03T09:09:30Z. Read only the public `data/derived/trigrams.csv` for Eye values. Take the 18 ordered rows from the [passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md). For each row, use the first interval as the fixed anchor and the second as a registered occurrence to verify. Use each interval's stated width and translate the atlas's zero-based body index by `+1` to the zero-based CSV index. Scan full panels including value index 0, as in the pinned historical code, in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. For both arms start at the anchor start in its own panel and at zero in each later panel.

Compare legal slices from `range(lower, len(anchor_panel) - width)` with `range(lower, len(candidate_panel) - width + 1)`. Hold each row's anchor, width, search order, and matcher fixed. Give repeated labels distinct letters in order of first appearance and singleton labels dots. Compare the entire signature, including the dot positions. The 18 registered windows supply the signatures, so historical anchor discovery filters, signature-selection order and nested-pattern pruning are outside this comparison in both arms. Check the two arms independently by walking every legal start, comparing all pairs of positions for identical equality and inequality, and marking it historical only if the anchor-panel bound admits it. Verify matches by replaying the bidirectional glyph map.

Count the legal starts in each arm over the full 18-row menu. Report row-level changes and distinct signatures. For the physical count, key each interval by `(panel, CSV start, width)` and subtract the union of historical matches from the corrected union. Also identify any per-row gain already reachable from another registered anchor, and separate restored registered intervals from gains absent from the atlas. A single physical interval has a single signature at its width.

Before opening the CSV, the `AB.AB` controls will use an eight-cell anchor panel with the registered pattern at start 1. Plant the relabelled pattern at the legal start 3 of another eight-cell panel and at nonterminal start 4 of a ten-cell panel, beyond the shorter anchor's historical cutoff of 3. Include a same-width terminal copy with one repeated value broken, a six-cell candidate to exercise the legal-slice guard, and a separate control where the anchor itself is at its panel's last legal start. Both implementations must recover the specified positives, reject the broken repeat, and agree on the legal menus and full matches.

For a descriptive matched null, use 199 samples with Python `random.Random(4102159)`. Freeze index 0 and all registered intervals, and independently permute the other values within each panel, preserving each panel histogram. Reject draws with any adjacent double, at most 1,000 draws per panel per sample. Score the entire same menu on every sample, using the number of distinct, atlas-new, fully bijective physical gains with at least two repeated labels. Report the inclusive add-one upper tail over the complete menu if all samples finish. A cap leaves the null comparison UNKNOWN.

A net, atlas-new, independently replayed full bijection with at least two repeated labels is a structural lead (**SIGNAL**). A structural lead records an exact occurrence. Any inference of excess over the matched null additionally requires the full-menu inclusive tail at most .05. A gain explained only by dot matching without a full bijection, or an unfinished Eye scan, is **UNCLEAR**. Zero gains closes the fixed-list audit (**NOTHING**). A restoration already in the atlas is counted and reported without claiming a new lead. If controls prevent the Eye scan from running, report **BLOCKED**.

The [I2159-4 ledger entry](../IDEAS.md), the [F2159-7 gathering note](../gather/GATHER_2159.md#information) and the [independent check](../check/CHECK_2159.md) document the range defects from the [pinned scanner](https://github.com/ToboterXP/EyeGlyphs/blob/ef689ec79aea9bd490718fd0eb71e90dd7c3a52c/isomorphs.py#L29-L97). The research-map entry `isomorph-selection-matched` points to an earlier inclusive search for maximal cross-panel windows after opening cuts, and the atlas replayed the 18 pairs and their flanks. Neither compared the two bound rules at the fixed registry starts before pruning. This audits the historical occurrence loop's losses on that registry.

## What was run

`python3 -B scripts/work/W041/screen.py --controls-only` passed before the Eye run. A separate transcription check matched all 18 starts and widths to the atlas. The two positive plants changed one historical hit to three corrected hits across 13 versus 19 legal starts. The broken-repeat control was rejected, and an anchor at its own panel end was recovered only by the corrected scan.

`python3 -B scripts/work/W041/screen.py > results/work/W041/audit.json` ran serially from 2026-12-03T09:12:23Z to 2026-12-03T09:12:38Z, taking 15.14 seconds. It checked the CSV indices and base-5 values, verified the registered pairs, ran both scans and the 199 matched shuffles, and recorded the exact hit lists. A second execution reproduced the receipt byte for byte. [Script](../../scripts/work/W041/screen.py) · [Receipt](../../results/work/W041/audit.json)

## Results

| Measure | Historical bounds | Corrected bounds | Added |
| --- | ---: | ---: | ---: |
| Legal windows across all 18 anchor rows | 5,739 | 6,402 | 663 |
| Matches counted separately per anchor row | 48 | 48 | 0 |
| Unique physical intervals | 30 | 30 | 0 |
| Distinct registered signatures with any gain | — | — | 0 of 12 |

The added windows comprised 56 terminal starts and 607 nonterminal starts that exceeded the historical range. The independent direct loop agreed on the complete hit list for every row and replayed the forward and inverse glyph maps. The 36 registered endpoint references comprise 29 unique intervals, all present in both scans.

The remaining physical hit was W4 `[71,101)` in zero-based CSV coordinates, found from P12's E4 `[68,98)` anchor in both arms. These 30 positions are the aligned prefix of P09's E4 `[68,102)` and W4 `[71,105)` pair. That hit adds no new copy alignment.

All 199 matched shuffles had a gain count of zero over the complete menu. The inclusive upper tail at the observed zero was `200/200 = 1.0`. No shuffle capped. The outputs were ciphertext signatures and glyph maps. No plaintext was produced.

## Limits

The result covers the 18 supplied first anchors, their 12 signatures and the declared forward scan. The null conditions on all registered intervals, so it addresses potential gains around the fixed registry. A discovery scan over other anchors, the downstream historical pruning behavior and any cipher-family inference remain outside this audit. No key was fitted and no recovery gate was run.

## Next

If the broader historical catalogue needs auditing, compare the bounds at all anchors admitted by the pinned driver's discovery filters and count exact gains before pruning. Estimated cost 30–45 minutes.

WORK_SUMMARY id=W041 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
