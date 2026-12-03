# W021 — Check the forward-triggered Lumikki walk (Codex worker, GPT-6.2 Sol, 2026-12-03T08:31:43Z–2026-12-03T08:35:55Z)

## Result

The fixed chart, the source's mapped-center rule, and W021's raw-center rule each found zero repeated 12-step strings between panels outside the masks.
The planted translated contour was recovered by both trigger rules. The full-search shuffle tail for the Eye result was 1.000.
The proposed excess of exact 12-step repeats did not appear under the tested framing. Contours of other lengths or with edits remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T08:33:33Z, before opening the Eye tapes or running the plant. Earlier screens tested fixed absolute directions and relative turtle commands for path geometry and whole-body closure. The ledger, map and checker report no completed screen of these triggered charts for masked cross-panel step repeats. [S03 and A87 ledger](../IDEAS.md#first-batch-user-starters), [turtle-path map](../../data/research-map.json), [I2159-5 check](../check/CHECK_2159.md).

- Use `data/derived/trigrams.csv` in canonical forward pupil order, with `data/derived/messages.json` and the pure triangle extractor from `scripts/corpus.py` as a read-only cross-check. Use E1,W1,E2,W2,E3,W3,E4,W4,E5 and the queue's body frame, omitting raw trigram index 0. Interpret each body's `digits_base5` in its stored order. Reset the chart and origin at the start of each body. Coordinates in the output use zero-based body trigram indices and corresponding flattened pupil offsets.
- Start from `0,1,2,3,4` for center, up, right, down, left, with center as zero displacement. Count two specified trigger arms and one constant-chart comparator. The pinned source checks whether the **currently mapped** pupil is center. After emitting that center, rotate the persistent lookup left once and apply the resulting lookup to the remaining **already mapped** pupils. Equivalently, start with lookup offset `r=0` and cumulative pupil offset `q=0`, emit `(raw+q) mod 5`, and on an emitted zero set `r=(r+1) mod 5` and then `q=(q+r) mod 5`. This transcribes the update with the queue's canonical input and per-panel resets. For the raw-center rule spelled out in W021, emit `(raw+q) mod 5` and advance `q` by one after each raw zero. Keep `q=0` under the fixed chart. Both trigger interpretations enter the full-search correction. [Queue](IDEA_QUEUE.md#w021--check-the-forward-triggered-lumikki-walk), [F2159-6](../gather/GATHER_2159.md), [pinned drawing loop](https://github.com/ThePhoenix78/Noita_Eyes_Tool/blob/7e4085a9308e701359fd3e7afb856bdaa2492966/graphical_approach.py#L22-L52), [pinned lookup functions](https://github.com/ThePhoenix78/Noita_Eyes_Tool/blob/7e4085a9308e701359fd3e7afb856bdaa2492966/lumikki.py#L151-L158).
- Mask body `[0,24)` in each panel and the union of both sides of all 18 **original** windows in the copy-core table. Multiply the half-open trigram bounds by three to obtain pupil bounds. Advance each chart through the masked pupils. Score all starts, including those within a trigram, whose complete 12-pupil window fits one unmasked run. Count unordered pairs of starts in different panels with exactly equal 12-step strings and nonzero net displacement. Equality permits free translation, with absolute step directions and zero steps preserved. A string at multiple starts contributes one count per eligible cross-panel pair. [Original windows](../COPY_CORES_20261105.md#one-diagnostic-eye-application).
- Before opening the tapes, check a planted translated walk with distinct entry states and a masked prefix. Both trigger arms must find the expected pair and the constant chart must miss it. Check an exactly closed motif, a motif cut by a mask, a same-panel duplicate, and an example where the two triggers differ. Independently replay the pinned recoding by rewriting the pupil string and cross-check the Eye pair count using direct enumeration.
- Generate 199 shuffles with Python `random.Random(20261203021)`. Within each replicate visit panels in natural order, gather the unmasked trigrams in increasing body index, shuffle each panel's list in place, and reinsert in the same index order. Keep the masked trigrams at their exact positions and replay all three charts from reset. This preserves the per-panel trigram multiset in the scored and masked regions separately.
- Let `D` be a trigger arm's count minus the fixed chart count on the same packet. The null reference per replicate is the maximum `D` over both trigger arms. For each Eye arm, use `(1 + number of null maxima >= its D) / 200`, with ties counted in the upper tail. The full-search Eye tail uses the larger Eye `D`. `SIGNAL` requires positive `D` and a full-search tail at most .05. A completed screen with passing controls and no qualifying arm is `NOTHING` for this prediction. Failed controls or incomplete scoring are `UNCLEAR`. There are two trigger arms, one comparator, one window length and one statistic, with a complete start-pair scan under every arm in every replicate.

## What was run

Ran `python3 -B scripts/work/W021/walk.py` with Python 3.9.6. A single process finished in 2.595 seconds. The read-only triangle extraction agreed with the CSV and JSON on all 1,036 input trigrams. Dropping raw index 0 from each panel left 1,027 body trigrams. The mask union left 448 trigrams and 1,147 eligible pupil starts, forming 548,333 cross-panel pairs of starts per chart per packet. The Eye packet and 199 seeded nulls gave 600 complete chart scans. The receipt includes input, script and protocol hashes, the mask intervals, and each replicate's counts in draw order. [Script](../../scripts/work/W021/walk.py), [receipt](../../results/work/W021/walk.json).

## Results

| Chart | Eye pairs | Eye gain over fixed | Null packets with 0 pairs | Null packets with 1 pair | Adjusted upper tail |
|---|---:|---:|---:|---:|---:|
| Fixed | 0 | — | 198 | 1 | — |
| Pinned mapped-center | 0 | 0 | 199 | 0 | 1.000 |
| W021 raw-center | 0 | 0 | 197 | 2 | 1.000 |

The null maximum gain was 0 on 198 packets and 1 on one packet. All 199 maxima tied or exceeded the Eye gain of 0, giving a full-search tail of 200/200. Null 93 had one raw-center pair. Null 157 had one fixed pair and one raw-center pair. There were no qualifying Eye strings to inspect.

The planted `232423224232` contour started at `(0,3)` and `(2,0)` and moved `(5,-3)` from both starts. Each trigger rule found the sole intended pair and the fixed chart found zero. The closed, masked, and same-panel exclusions and the inside-trigram start check passed. The pinned string-rewrite oracle agreed on all 1,800 panel traces. Direct enumeration independently agreed on all three Eye counts.

## Limits

The comparison covers exact 12-step equality with nonzero displacement, absolute directions, the recorded masks and per-body resets. The published drawing script carries its lookup and position across panels. This screen uses the queue's reset convention. Trigram shuffles preserve within-panel trigram counts and keep the masked positions intact. They can disrupt local order and glyph adjacency, so the tail is conditional on that shuffle design. The sparse null counts leave sensitivity to weaker contour effects unmeasured. Closed contours, rotated or reflected matches, and the original panel carry convention remain untested. This is a geometric screen with no plaintext or key recovery.

## Next

Synthetic only, 30 minutes. Test sensitivity to contours with one changed pupil using a fixed one-mismatch statistic and a block shuffle that preserves short-range trigram order. Establish separation on plants and controls before any further Eye run.

WORK_SUMMARY id=W021 verdict=NOTHING readable=no gate=none eye_data=yes minutes=4
