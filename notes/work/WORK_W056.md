# W056 — Count reordered pairs and triples outside the shared windows (Codex worker, GPT-6.2 Sol, 2026-12-03T09:26:13Z–2026-12-03T09:31:03Z UTC)

## Result

Across the 448 unmasked body cells, the scan found 17 reordered pair witnesses and one reordered triple witness.
The matched shuffles reached or exceeded the combined score of 18 in 45 of 399 draws, giving an inclusive p-value of .115.
Both planted controls and the independent coordinate replay passed.
The result is UNCLEAR under the fixed rule. The observed recurrence is compatible with chance under this shuffle model.

## Test as fixed before running

Recorded at 2026-12-03T09:28:11Z before running the controls or reading the Eye sequences.

Use the canonical numeric labels from [trigrams.csv](../../data/derived/trigrams.csv), in natural order E1, W1, E2, W2, E3, W3, E4, W4, E5. Drop raw index 0 from every panel, so body index 0 is raw CSV index 1. Mask [0,24) and the union of both endpoints of every P01–P18 row in the [passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md#passage-table), using its zero-based half-open body coordinates. The published passage unions cover 363 cells beyond the 216 opening cells. Units must be contiguous in the original body and wholly outside this mask.

The widths are exactly 2 and 3. Require distinct labels within each unit. For each width, count a sorted label tuple once per unordered pair of different bodies if there exists an eligible occurrence in each body and their ordered tuples differ. Repeated occurrences contribute coordinate evidence but cannot multiply the witness. The sum of both width counts is the sole test statistic. Retain the component counts and all supporting start pairs, with no component tests or individual motif selection for inference. The menu is two widths, all eligible starts, all 36 unordered body pairs and one fixed mask, all aggregated into one score.

Use 399 independent accepted null packets. In each draw and in natural body order, start from that body's original unmasked cell values in ascending coordinate order. Uniformly shuffle this list, put it back into the same unmasked coordinates, and reject and redraw for that body if any adjacent labels anywhere in the reconstructed body are equal, including across mask edges. Shuffling reorders the entire free list, including across separate unmasked stretches. Hold every masked value fixed and verify the full body histogram and no-double constraint. Use Python's `random.Random(20261203056)` and one stream, processing draws 1 through 399 before computing the tail. Each proposed order starts from the original list. Allow up to 10,000 attempts for a given body and draw. A cap, incomplete null or failed control or replay is UNCLEAR.

The exact controls are three short bodies with masked cells 0 and 9:
- A = `80 1 2 3 7 1 2 3 8 81 9 5 9`
- B = `80 1 2 3 10 1 2 3 9 81 8 6 8`
- C = `80 1 2 3 12 1 2 3 13 81 14 15 14`

The ordered-only control must count (0,0). The reordered plant swaps B's cells 2 and 3, preserving each histogram. It must count (2,2), with pair (2,3) and triple (1,2,3) each qualifying for A–B and B–C. A and C each supply two matching starts, while B retains one occurrence in the common order. The reversed windows crossing the interior mask and the repeated-label triples must be excluded. Replay both controls and the Eye coordinates by direct cross-body comparison, using the merged interval endpoints and the physical row extraction in [messages.json](../../data/derived/messages.json) to check the Eye result independently of the CSV and grouped scoring path.

Compute the one-sided inclusive tail as (1 + number of null sums at least the Eye sum) / 400. With successful controls and all nulls complete, declare SIGNAL for a nonzero Eye sum and inclusive tail ≤ .05, NOTHING for zero, and UNCLEAR for a positive but unexceptional count. A SIGNAL would be limited to excess short-unit reorderings under this null.

The [I2256-14 checker](../check/CHECK_2256.md#ideas) distinguishes this claim from ordered repeats and relabelled windows. Targeted searches of [IDEAS.md](../IDEAS.md) and [the research map](../../data/research-map.json) found no exact prior test. The closest named test, 900-O07, counts exact reversed ordered triples with a start-separation rule. Earlier anagram-source variants concern encoder inputs. W056 includes unequal orders other than exact reversal, adds pairs, and uses the frozen atlas masks with a body-histogram and adjacency conditional null.

## What was run

Run `python3 -B scripts/work/W056/screen.py` from the repository root. The serial run used Python 3.9.6 and took 2.005 seconds, with UTC launch and completion logged at 2026-12-03T09:29:32Z and 2026-12-03T09:29:34Z. The [screen](../../scripts/work/W056/screen.py) reuses the W007 CSV loader and no-double check. The [replay](../../scripts/work/W056/replay.py) rebuilds the corpus from the physical rows using `corpus.triangles`, checks that the merged masks agree with the parsed atlas, and compares literal slices directly across panel pairs.

The [receipt](../../results/work/W056/reordered_units.json) records the input SHA-256 values, both controls, every Eye witness and its ordered coordinates, and both counts and nine proposal counts for all 399 null packets. All 3,591 accepted bodies preserved the full body histogram, every masked value and the absence of adjacent doubles. Of 6,599 proposals, 3,008 were rejected. The largest number of attempts for one body in a draw was 15.

## Results

The fixed masks covered 579 of 1,027 cells. The distinct-label filter retained all 429 eligible pair starts and 407 of 411 triple starts.

| Body | Unmasked cells | Eligible pair starts | Eligible triple starts | Distinct-label triple starts |
|---|---:|---:|---:|---:|
| E1 | 49 | 47 | 45 | 45 |
| W1 | 23 | 20 | 17 | 17 |
| E2 | 33 | 30 | 27 | 27 |
| W2 | 77 | 76 | 75 | 75 |
| E3 | 84 | 82 | 80 | 79 |
| W3 | 99 | 98 | 97 | 94 |
| E4 | 43 | 41 | 39 | 39 |
| W4 | 19 | 16 | 14 | 14 |
| E5 | 21 | 19 | 17 | 17 |

| Width | Ordered-only control | Reordered plant | Eyes | Null mean | Null median | Null range |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 0 | 2 | 17 | 12.416 | 12 | 4–25 |
| 3 | 0 | 2 | 1 | 0.722 | 0 | 0–4 |
| Sum | 0 | 4 | 18 | 13.138 | 13 | 4–27 |

Sixteen null scores tied the Eye sum and 29 exceeded it, so the inclusive tail was 46/400 = .115. The 17 pair witnesses span 14 body pairs. For example, W1[89,91) gives (2,11) and W3[107,109) gives (11,2). The lone triple is E3[114,117) (43,4,58) against W3[38,41) (58,4,43). That triple overlaps two counted pair witnesses. Each of the 18 Eye witnesses had one pair of supporting coordinates, and the direct replay agreed on all coordinates and witness keys. The plant's four witness keys each had two supporting coordinate pairs, which checked deduplication.

## Limits

The result covers literal identity of distinct-label, contiguous pairs and triples in these 448 unmasked cells. The null conditions on label counts, exact masked cells and no adjacent repeats. Other dependencies among free cells are free to change. Pair and triple witnesses can share cells, and the packet-level null accounts for their overlap in the combined statistic. The test leaves broader hypotheses about latent units, relabelling and longer or noncontiguous reorderings unresolved.

## Next

Estimate power on synthetic packets with a fixed number of reordered units planted in the same free stretches, checking how often the frozen test detects them. About 30 minutes.

WORK_SUMMARY id=W056 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=5
