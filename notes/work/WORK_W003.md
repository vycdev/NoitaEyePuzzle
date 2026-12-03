# W003 — Screen the five-card reading for repeated cards (Codex worker, GPT-6.2 Sol, 08:10:24–08:16:58 UTC)

## Result

E3 and W3 had a repeated glyph at every start offset, so the literal five-distinct-card reading fails even with a separate start for each body.
Thirteen phases in the other seven bodies passed distinctness. The sorted chart identified zero of their 282 revealed fifth cards.
The duplicate witnesses survive any one-to-one relabelling of the glyphs.
The result is limited to the declared framing and does not resolve other card-based encodings.

## Test as fixed before running

Protocol recorded on 2026-12-03 at 08:12:10 UTC, before loading either Eye data file.

- Use `data/derived/trigrams.csv` in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Remove raw cell 0 in each message to make the nine bodies totalling 1,027 cells in the recorded framing. Audit the CSV body and frame counts with the independently parsed values in `data/derived/messages.json`. The only Eye inputs are those two paths.
- For each body and each start offset 0–4, test all disjoint complete five-cell frames starting at that offset and advancing by five. Ignore cells before the start and any incomplete tail. Count frames with fewer than five distinct glyphs and retain the first failing frame and its lexicographically first equal pair, indexed from zero. The menu is 45 body-phase checks, equivalent to testing every independent choice of one phase per body. One body with no surviving phase falsifies the literal one-card-per-label frame reading for the full packet regardless of the numbering. This condition is exact and has no significance threshold.
- For each surviving phase only, rank the 83 observed glyph values in ascending numerical order starting at zero. For each unordered first-four set, list all other chart ranks `h` in increasing order for which `h`'s zero-based ordinal in the five-set equals the sum of the five ranks modulo five. The zero-based lexicographic permutation rank of the displayed four must index `h` in this list. An out-of-range rank fails. The fixed-chart version survives only if all nine bodies have a phase passing every frame. No phase is changed between stages. [Queue item](IDEA_QUEUE.md#w003--screen-the-five-card-reading-for-repeated-cards) · [F2136-22](../gather/GATHER_2136.md#information) · [Kleber, pp. 4–5](https://courses.csail.mit.edu/6.042/pub/Kleber-cardTrick.pdf#page=4)
- Control each phase with eight encoded five-card hands from a shuffled 83-card deck, a prefix of exactly that phase and a four-card partial tail, using `random.Random(2136003)`. Require all 40 frames to pass distinctness and the chart, and an injected copy of the first frame's first card over its third to produce exactly one duplicate frame at each intended phase without introducing adjacent equality. Independently replay the forward selector with the toy hand `(11, 15, 20, 24, 29)` on `range(30)` and require the expected display and reveal `(11, 24, 20, 15, 29)`.
- Use 199 order-shuffle replicates on the 40 plant frames and 199 per surviving Eye phase if any, with `random.Random(21360199)` for the plant cohort and `random.Random(21360199 + 1 + 5*body_index + phase)` for Eye phases. Independently shuffle each frame's first four uniformly over the 24 orders. Keep the phase, displayed set and revealed fifth fixed. Record hit counts and the plus-one upper tail descriptively. For an all-frame Eye pass, the exact conditional order tail is `24**(-frame_count)` under this fixed-phase null. Multiply by 45 and cap at one for the menu. Call SIGNAL only if every body retains an all-frame chart pass with an adjusted tail at most .05. A failed necessary condition yields NOTHING for its scope. A control or execution failure prevents a verdict for the affected stage.

The targeted checks in `notes/IDEAS.md` and `data/research-map.json` found I2136-4 still listed as untested. FRAMESUM1833 tested whole-body endpoints. 1865-SHORT tested whether small deck moves could emit one published equality pattern. W003 tests within-frame distinctness at every legal body offset and conditionally checks the fixed chart. No exact earlier screen or reusable implementation of this test was identified. [Ideas ledger](../IDEAS.md) · [Endpoint screen](../FRAMESUM2_20261126.md) · [I2136-4 audit](../check/CHECK_2136.md)

Preflight correction at 08:14:06 UTC. The initial text called the dropped raw header 66, and an assertion stopped the run before any frame was scored. A check of raw indices 0 and 1 in both inputs found nine different headers at index 0 and the common 66 at index 1. Dropping raw cell 0 gives the published body lengths in both inputs. The slice, phase menu and decision rule were used as specified. [Documented body lengths](../EYE_FACTS.md#existing-record-collected-before-the-new-eye-measurements)

## What was run

Ran `python3 -B scripts/work/W003/frame_screen.py` with Python 3.9.6. After the header preflight correction, the first scored run took 0.551 seconds. A 0.591-second replay added the candidate lists and an independent chart check. It reproduced every original score, witness and shuffle count. The JSON input independently reproduced all 1,027 body values, every phase count and each first duplicate witness by pairwise comparison. The second chart implementation used factorial permutation ranks and indexed the chart with the four visible ranks removed. The 253,307-byte receipt includes the full phase table, 256 candidate lists, all chart predictions and the shuffle counts. [Script](../../scripts/work/W003/frame_screen.py) · [Receipt](../../results/work/W003/frame_screen.json)

## Results

The 45 phase checks covered 991 complete-frame instances. There were 59 duplicate-frame instances and 32 failing phases. Frames from different phases can overlap.

| Body | Offset 0 | Offset 1 | Offset 2 | Offset 3 | Offset 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 | 1/19 | 2/19 | 0/19 | 2/19 | 1/18 |
| W1 | 3/20 | 2/20 | 0/20 | 2/19 | 0/19 |
| E2 | 2/23 | 2/23 | 0/23 | 2/22 | 0/22 |
| W2 | 3/20 | 0/20 | 1/19 | 1/19 | 2/19 |
| E3 | 2/27 | 3/27 | 1/26 | 1/26 | 1/26 |
| W3 | 2/24 | 1/24 | 3/24 | 4/24 | 3/23 |
| E4 | 1/23 | 0/23 | 1/23 | 0/23 | 2/22 |
| W4 | 3/23 | 0/23 | 1/23 | 0/23 | 0/23 |
| E5 | 2/22 | 0/22 | 0/22 | 1/22 | 1/21 |

Each entry gives duplicate frames over complete frames. The first equal pairs in the two decisive bodies are indexed in the trimmed body below. Add one to get CSV indices.

| Offset | E3 equal cells | E3 glyph | W3 equal cells | W3 glyph |
| ---: | --- | ---: | --- | ---: |
| 0 | 26, 28 | 13 | 25, 27 | 19 |
| 1 | 11, 15 | 60 | 93, 95 | 11 |
| 2 | 102, 105 | 17 | 77, 81 | 37 |
| 3 | 63, 67 | 58 | 25, 27 | 19 |
| 4 | 26, 28 | 13 | 25, 27 | 19 |

The observed sorted chart was exactly 0–82. Of the 282 frame instances in the 13 surviving phases, 57 fifth cards were in the selector's candidate list and zero were identified by the displayed order. For example, E1 at offset 2 begins with display `[48, 62, 13, 75]` and reveal 29. The display has permutation rank 8 and predicts 43. The 199 shuffles per phase produced 0–3 hits per replicate across phases. Every phase had a plus-one upper tail of 1. No chart predictions yielded plaintext.

The toy hand replay selected 29 at display permutation rank 5. All 40 plant frames passed both conditions. All five injected non-adjacent duplicates were caught at their intended phases, with one flagged frame each. The 199 shuffles of the 40 plant frames produced 0–8 matches per replicate versus 40 observed. The plus-one upper tail was .005 for this synthetic control.

## Limits

The deterministic contradiction applies to consecutive, nonoverlapping five-cell frames with a constant phase within each body and one distinct glyph per distinct card. It leaves variable frame sizes, internal restarts, omissions and many-to-one glyph encodings untested. The shuffled phase scores are conditional on fixed visible sets and reveals. Overlapping phase instances do not supply independent evidence. No unknown numbering was fitted and no planted recovery gate was run.

## Next

Follow up only if independent evidence specifies internal reset points. Testing one fixed restart rule for repeated cards would take about 30 minutes.

WORK_SUMMARY id=W003 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
