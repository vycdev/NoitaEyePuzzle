# W058 — Recurring short clause pointer (Codex worker, GPT-6.2 Sol, 2026-12-03 09:28:19–09:32:46 UTC)

## Result

Twelve exact short forms recurred in two or more Eye messages after the first 24 glyphs.
Zero had the same flanks around a longer gap in a third message, and all 399 shuffles also scored zero.
The exact contraction plant replayed, and a one-glyph change to its long flank removed the match.
The literal three-message signature is absent in this menu. Clause pointers that change under encipherment remain possible.

## Test as fixed before running

Protocol fixed 2026-12-03T09:30:07Z, before opening the two derived Eye inputs or
running either control. Use orthodox trigram values from
`data/derived/trigrams.csv` in E1,W1,E2,W2,E3,W3,E4,W4,E5 order.
Verify zero-based contiguous indices and compare all values with
`data/derived/messages.json` using the existing `scripts/corpus.py` read-only
loader. The analyzed suffix is raw half-open interval `[24,n)` for each message.
All windows, including both flanks, must lie wholly inside one suffix.

At every eligible start, use exact, ordered four-glyph left and right flanks.
Discard equal flanks. Short gaps are lengths 1, 2 and 3. Long gaps are lengths
8, 9, 10, 11 and 12. Count each distinct literal (left, pointer, right) triple
once if the same complete short window occurs in two distinct messages and
the same flanks in the same order surround a long gap in a third distinct
message. Starts can differ. The long gap content is unrestricted. The menu
covers eight gap lengths and all 252 assignments of unordered short-message
pair and distinct long message. At the published lengths this gives 2,217
short and 3,335 long window placements before the identical-flank exclusion.
Also record exclusions, shared four-glyph words and recurrent short triples
before imposing the long match as descriptive diagnostics.

The primary scan indexes complete short windows and ordered long flank pairs.
An independent literal-substring scan enumerates repeated short windows and
locates the same left flank directly in the other messages. Compare the full
key set and shortest witness for each triple on every scored packet. Choose
the shortest long gap for each key, breaking ties by short message/start pairs
in natural order, then by long message/start. Replay each selected record by
slicing its three windows.

Run one exact contraction plant at the published lengths. Each synthetic
message uses its own disjoint alternating pair of labels as background, with
pair `(2i,2i+1)` for natural message index `i` starting at zero. At starts
24 in E1 and 41 in W1 insert the same flanks (30,31,32,33) and (34,35,36,37)
around pointer (38,39), by overwriting ten cells in each. In E2 place the
same flanks around the ten glyphs 40 through 49, ending at the last cell.
The plant must recover exactly one triple at these coordinates. For the
wrong-flank control change the last glyph of the long right flank from 37
to 50 and require zero triples while the recurrent short window remains.
Verify both control packets have no adjacent doubles.

Use Python `random.Random(5802266)` to draw 399 null packets in sequence.
For each packet visit messages in natural order. Hold indices 0 through 23
fixed and independently shuffle each message's suffix uniformly by permuting
its cells. Reject a suffix draw on any adjacent double, including across
the prefix join. Verify every accepted draw keeps prefix, length, exact
per-message histogram and no doubles. Cap at 10,000 attempts per suffix
and report an unfinished score as UNKNOWN if capped. This adapts the
suffix rejection in [W019's screen](../../scripts/work/W019/screen.py).

Use the inclusive tail `(1 + count(null score >= Eye score)) / 400`.
The whole-menu count is the only statistic used for inference. SIGNAL requires
a positive Eye score, tail at most .05 and passing controls/replay. A complete
zero Eye score with passing checks gives NOTHING for this literal signature.
A positive count above .05, failed controls or incomplete search give UNCLEAR.

[CHECK_2266](../check/CHECK_2266.md) I2266-17 supplies the three-body
prediction. I2266-11 motivates taking the search beyond the head.
[GATHER_2266](../gather/GATHER_2266.md) F2266-66 records the historical
abbreviation example. Targeted searches of `notes/IDEAS.md` and
`data/research-map.json` found no completed instance of this exact menu.
[W006](WORK_W006.md) already tested zero-length versus 1–3 glyph insertions
anchored at the opening forks, with witnesses grouped by fork. W058 scans the
full post-frame suffix for a recurring nonempty short gap and a separate
third-body long gap. The [repeat map](../REPEAT_MAP_20261029.md) tests
longer windows up to relabelling.

Pre-Eye bookkeeping correction at 2026-12-03T09:31:54Z. The first control launch
stopped at a window-count assertion. The published 1,027 total is after dropping
cell zero. The raw lengths sum to 1,036, and the nine `[24,n)` suffixes sum
to 820 cells. Each gap of length `g` has `820 − 9 × (7 + g)` placements.
The control lengths and placement totals were corrected to match the
already-fixed raw cutoff. The Eye inputs were still unopened.

## What was run

Ran `python3 -B scripts/work/W058/clause_pointer.py` with Python 3.9.6 in
one process. The completed run started at 09:31:54 UTC, opened the derived
Eye inputs after the controls at 09:31:54 UTC, and ended at 09:32:01 UTC
after 7.28 seconds. All 1,036 CSV values agreed with the JSON.
The nine suffixes had 75, 79, 94, 78, 113, 100, 95, 96 and 90 cells.
The independent implementation agreed on the recurring short windows and
shortest witnesses in all 402 packets, including both controls, the Eye
packet and the 399 null packets. The null sampler accepted 3,591 suffixes
in 9,875 draws with a maximum of 20 draws for one suffix. Every accepted
suffix passed the histogram, prefix, length and no-double checks.
The receipt records the protocol and script hashes, placement counts and
per-packet null scores. [Script](../../scripts/work/W058/clause_pointer.py) · [Receipt](../../results/work/W058/screen.json)

## Results

| Packet | Recurrent exact short forms | Qualifying triples |
| --- | ---: | ---: |
| Contraction plant | 3 | 1 |
| Wrong-flank control | 3 | 0 |
| Eye messages | 12 | 0 |
| 399 histogram and no-double shuffles | | 0 in every packet |

The Eye scan found 11 distinct four-glyph words shared across messages
and searched all 5,552 placements. Zero placements had identical flanks.
The inclusive null tail was 400/400 = 1.000 because every null tied the
Eye score. The only selected output was the synthetic witness, read from
E1 index 24 and W1 index 41 with pointer `38 39`, and E2 index 100
with gap `40 41 42 43 44 45 46 47 48 49`. All three shared flanks
`30 31 32 33` and `34 35 36 37`. The control's substitution of 50
for 37 removed the long match. No Eye witness or plaintext was produced.

## Limits

This result applies to exact ordered four-glyph flanks, pointer lengths 1–3,
gaps of length 8–12 and three distinct post-frame messages. The shuffles
preserve per-message counts and the adjacency constraint while breaking
longer dependencies. The exact plant demonstrates detection at one set of
coordinates. Sensitivity to changed flanks, relabelling and other lengths
remains unknown. No unknown-key fit or recovery gate ran.

## Next

Allow one changed glyph in the long right flank while keeping two exact
short copies and the exact left flank. Freeze the test with a null that
keeps the short-copy locations fixed and shuffles the remaining suffix
cells. Estimated cost 30 minutes.

WORK_SUMMARY id=W058 verdict=NOTHING readable=no gate=none eye_data=yes minutes=4
