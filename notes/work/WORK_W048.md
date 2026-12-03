# W048 — Literal glyph agreement at endings and middles (Codex worker, GPT-6.2 Sol, 2026-12-03 09:15:56–09:21:12 UTC)

## Result

The final 12 cells had 6 literal glyph matches across the 36 Eye message pairs, and the centered 12 cells had 11.
The end-minus-middle difference was −5, with a one-sided shifted tail of .9500. The width-12 literal excess prediction failed.
The shared-ending control gave a large positive difference, the middle-only control gave a large negative difference, and independent replay agreed throughout.
Shorter, subgroup-specific or relabelled closings remain unresolved.

## Test as fixed before running

Protocol recorded on 2026-12-03 at 09:17:17 UTC before loading the Eye inputs. Use only `data/derived/trigrams.csv` for scoring and `data/derived/messages.json` for independent coordinate replay. Remove CSV index 0 from each message, as in ENDFIELD2, and use zero-based coordinates in the retained body. Process E1, W1, E2, W2, E3, W3, E4, W4, E5 in that order. The expected retained lengths are 98, 102, 117, 101, 136, 123, 118, 119 and 113.

At width `w`, count literal equality at each equal relative offset across every one of the 36 unordered body pairs. Sum separately over `[n−w,n)` and `[floor(n/2)−w/2,floor(n/2)+w/2)` in each body. Let `D` be the end count minus the middle count over the whole packet. The primary width is 12, with 432 comparisons per window. Compute widths 8 and 16 for diagnosis only. The Eye menu has three measured widths and one width eligible for grading. There is one anchor pair at each width.

Draw 399 null packets. Independently for each body, left-rotate the suffix `[24,n)` by a uniform offset, with replacement and with zero eligible. Keep `[0,24)` fixed. Reject offsets that make the fixed-prefix-to-suffix join an adjacent repeat or place the original suffix last-to-first join inside the rotated suffix as an adjacent repeat. Draw each accepted offset uniformly by rejection. Keep the two sampled windows at their original coordinates and use the same draw at every width. This keeps suffix labels, circular order and the within-body separation of the windows. The unit is a single packet difference. The one-sided inclusive tail is `(1 + number of null D ≥ observed D) / 400`.

Before opening the Eye CSV, generate nine independent repeat-free uniform 83-label synthetic bodies at the specified lengths. Draw one 12-distinct-label block first and use it in two paired arms based on the same bodies, overwriting either the last 12 cells in every body or the centered 12 cells in every body. Redraw base bodies if either arm creates an adjacent repeat or a repeated suffix last-to-first join, with at most 1,000 base draws. Python `random.Random` seeds are 48001 for the synthetic generation and 48002, 48003 and 48004 for the closing, middle-only and Eye shift banks. The closing control must give 432 end matches, positive `D` and tail ≤.05. The middle-only control must give 432 middle matches and negative `D`. Stop before Eye scoring if a control fails.

Record the observed match coordinates and replay them independently from physically rebuilt trigrams, using label groups at each relative offset. Grade Eye width 12 as SIGNAL if `D > 0` and the inclusive tail is ≤.05, NOTHING if `D ≤ 0`, and UNCLEAR otherwise. Widths 8 and 16 cannot change the verdict. The test measures literal displayed agreement and fits no cipher or key.

The targeted ledger and research-map search found ENDFIELD and ENDFIELD2 as the nearest prior work. I2266-8 also distinguishes their end-aligned repeat patterns under a partial bijection from direct equality. Neither prior screen uses the fixed equal-width literal end-minus-middle contrast. Their scoring and short noncircular shift menu differ from this test. [I2266-8 audit](../check/CHECK_2266.md) · [ENDFIELD](../ENDFIELD_20261126.md) · [ENDFIELD2](../ENDFIELD2_20261126.md)

## What was run

On 2026-12-03, the two commands ran serially from 09:19:51 to 09:19:53 UTC under Python 3.9.6. Scoring took 0.812 seconds and replay took 1.257 seconds. The paired controls passed before scoring the Eyes. The control generator accepted its first base draw. In total the run scored three observed packets and 399 shifted packets per case at each of three widths.

```sh
python3 -B scripts/work/W048/compare_windows.py
python3 -B scripts/work/W048/replay_windows.py
```

The compact receipt contains all observed hit coordinates, null offsets, scores and histograms. The replay reused the repository's triangle extractor on the physical rows and independently formed glyph groups at each relative window offset. Both receipts total 95,379 bytes. [Scoring script](../../scripts/work/W048/compare_windows.py) · [Replay script](../../scripts/work/W048/replay_windows.py) · [Scores](../../results/work/W048/windows.json) · [Replay receipt](../../results/work/W048/replay.json)

Input SHA-256 values were `5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466` for `trigrams.csv` and `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08` for `messages.json`.

## Results

| Eye width | Comparisons per window | End matches | Middle matches | Difference | Null ≥ observed | Inclusive upper tail |
|---|---:|---:|---:|---:|---:|---:|
| 8, diagnostic | 288 | 3 | 8 | −5 | 387/399 | .9700 |
| **12, primary** | **432** | **6** | **11** | **−5** | **379/399** | **.9500** |
| 16, diagnostic | 576 | 10 | 13 | −3 | 330/399 | .8275 |

| Width-12 control | End matches | Middle matches | Difference | Inclusive upper tail |
|---|---:|---:|---:|---:|
| Shared ending | 432 | 3 | +429 | .0025 |
| Middle only | 6 | 432 | −426 | 1.0000 |

The primary Eye null differences ranged from −13 to +10, with a mean of −0.013. All nine bodies had nonzero rotations available, with 74–110 legal offsets per body including zero. The Eye sampler rejected 40 offset draws. The replay matched all 51 Eye hit records across the three widths and all 1,197 Eye null differences. It also checked both controls' coordinates and null scores.

The six primary end hits were isolated. W1–E4 supplied two at zero-based window offsets 1 and 7. E2–W2, E2–W4, E2–E5 and W3–W4 each supplied one. The inspected outputs were glyph labels and coordinates, with zero plaintext candidates.

## Limits

The negative applies to the all-pair aggregate at the fixed 12-cell terminal and centered anchors. The shift null preserves each body's suffix order up to rotation and uses a packet-level contrast. The one full-length injection demonstrates detection of a strong all-nine literal closing. Sensitivity to short or variable-length closings, smaller message groups, and closings encoded under different states remains UNKNOWN.

## Next

Calibrate a maximum exact terminal-run statistic on shorter literal closings planted in two to four bodies, with the same pair selection repeated inside each shifted packet. Estimated cost 30 minutes.

WORK_SUMMARY id=W048 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
