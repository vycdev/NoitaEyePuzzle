# W050 — Look for the bird-language insertion in shared passages (Codex worker, GPT-6.2 Sol, 2026-12-03 09:19:07–09:24:56 UTC)

## Result

The screen looked for the same three-glyph middle between three distinct pairs of equal flanks, with one occurrence replayed in a companion passage.
Across 775 Eye windows, 21 hits met the five-cell shape. Each middle occurred only once in its body, and no hit had its flank equal to the center.
The insertion plant passed both replay cases. The Eyes and all 399 matched shuffles scored zero qualifying groups.
This closes the literal short-vowel signature under the fixed chart and body cut. Other encodings and language-game variants remain open.

## Test as fixed before running

Protocol written 2026-12-03 09:20:46 UTC, before loading either canonical glyph file. Read only the named CSV and JSON as Eye inputs and the 18 coordinate pairs in the published passage atlas. Verify that both glyph files agree and that the registered endpoints have matching full equality patterns in the canonical data. Use the normal body order E1, W1, E2, W2, E3, W3, E4, W4, E5. Body coordinates start at zero in `values[1:]`. Scan five-cell windows wholly in `body[24:]`, with forward order, no reversal, no wrap and no crossings between bodies.

For each window `X A B C X`, require distinct `A,B,C` and `X != A,C`. Group hits by body and ordered unrenamed middle `(A,B,C)`. A group counts once if there is a registered source endpoint containing an entire hit, and two other hits in the same body whose windows are disjoint from that same endpoint interval. The three source starts must be distinct and their X labels must be distinct, with one X equal to B. The two outside hits can intersect other registered intervals. Replay the inside hit at the aligned offset of the paired endpoint, using both directions of all 18 pairs. Require the exact five-cell equality partition, so the companion must preserve both endpoint equality and whether X equals B. The companion may use different labels. Multiple atlas pairs can replay the same source start. They supply multiple witnesses for that start and do not inflate the group count. A copy can count as a separate body group if it has its own outside support. Groups and hits are not assumed independent.

Check a short-vowel `tiv` insertion plant under a fixed source chart and a bijectively relabelled companion. The plant must qualify once and replay both `X=B` and `X!=B` inside the passage. Check controls with the same recurring middle and left/right vowel labels drawn independently and uniformly from `a,i,o` at each planted offset, with 64 packets and seed 5002137. Report their group counts as a specificity check, with no second decision threshold. Test a targeted companion corruption and repeated endpoint coverage on the plant. Independently check the recognizer against five-position equality partitions and verify the scored groups by enumerating triples of starts.

Generate 399 null packets with Python `random.Random(5000050)`. For each body draw uniform permutations of `body[24:]` by shuffle and rejection, retaining its exact histogram and rejecting adjacent doubles within the suffix or at the boundary with body cell 23. The first 24 body cells stay fixed. Stop on 10,000 unsuccessful draws for any body and mark the comparison UNKNOWN. Shuffle values at registered endpoints like other suffix cells. Keep both intervals and the alignment offsets fixed, and require the identical five-cell replay in every permutation.

The menu is one statistic and one chart/cut/width/support setting across all nine bodies and all 18 fixed pairs in both directions. The statistic is the total number of qualifying body-middle groups. A positive Eye count with inclusive upper tail `(1 + #null >= Eye)/400 <= .05` is SIGNAL against this reference. Zero is NOTHING for the literal signature. A positive count above .05 is UNCLEAR. Validation failure blocks the corresponding result. The atlas locations were selected historically from these messages. A shuffle comparison at those locations is a reference for this fixed screen and does not correct for that earlier selection.

The targeted ledger search found I2137-4 marked gathered and untested. The closest earlier screen in the research map is the conditioned lag-four count, which did not group by middle or require companion replay. The atlas supplies geometry and existing relabellings. Its report does not apply the three-flank support rule. Step 2134 treated a different kontinkieli marker. The short-vowel `tiv` case from F2137-24 motivates this one signature. The truncation and onset-swap facts F2137-23 and F2137-25 do not change its menu. See [gather step 2137](../gather/GATHER_2137.md), [check step 2137](../check/CHECK_2137.md), and the [passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md).

## What was run

`python3 -B scripts/work/W050/screen.py > results/work/W050/screen.json` ran serially on Python 3.9.6 from 09:23:50 to 09:23:52 UTC. Total measured time was 2.64 seconds, including 0.04 seconds for synthetic checks and 0.03 seconds for Eye input verification and scoring. The screen covered 775 windows from the nine body suffixes and checked 18 registered pairs in 36 directions. It completed all 399 shuffles. Sampling required 10,004 draws for 3,591 accepted body shuffles. The maximum was 16 draws for one body.

The `python` alias was unavailable. The first `python3` attempt stopped at an input assertion before scoring any Eye window. Glyph 66 is at full-message index 1, the first body position after the frame, so I corrected the assertion from index 0 to 1. The declared cut, charts, controls and decision rule stayed as written.

The CSV and JSON agreed on all 1,036 glyphs, including nine frames. Pairwise equality checks confirmed all 18 atlas alignments. Exhaustive comparison covered all 1,024 width-five words over four labels. A separate enumerator checked hit offsets, passage replays and group counts on the Eyes and on every control and shuffle. The receipt contains per-packet counts, all Eye hit coordinates, plant witnesses and checksums for the inputs, script and protocol. [Screen script](../../scripts/work/W050/screen.py) · [Compact receipt](../../results/work/W050/screen.json)

## Results

| Body | Windows | Equal-flank hits | Hits with X = B | Distinct hit offsets replayed | Qualifying groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 | 70 | 2 | 0 | 1 | 0 |
| W1 | 74 | 2 | 0 | 2 | 0 |
| E2 | 89 | 2 | 0 | 2 | 0 |
| W2 | 73 | 2 | 0 | 0 | 0 |
| E3 | 108 | 2 | 0 | 2 | 0 |
| W3 | 95 | 2 | 0 | 0 | 0 |
| E4 | 90 | 3 | 0 | 2 | 0 |
| W4 | 91 | 3 | 0 | 3 | 0 |
| E5 | 85 | 3 | 0 | 3 | 0 |
| **Total** | **775** | **21** | **0** | **15** | **0** |

All 15 hit offsets contained in a registered passage replayed. The 56 directed atlas references represent 36 distinct directed offset pairs after overlap is removed. For example, P01 maps E1[71:76] `4 74 19 71 4` to E2[83:88] `23 57 65 41 23`. Each has the required flank equality without an X = B match. No middle recurred among hits in any one body, so the Eyes had zero three-flank groups before the placement and replay requirements.

The `tiv` plant, built from short-vowel examples from `talo`, `kivi` and `koti`, gave one qualifying group. The passage replayed both `o t i v o` and `i t i v i` under a different label chart. An overlapping registration doubled the witness records and left the count at one. Changing the first companion hit to the wrong flank case and breaking flank equality in the second reduced the count to zero. The 64 independently drawn flank controls had 0–8 hits per packet and zero qualifying groups in all 64.

The shuffles had 3–19 raw hits per packet (mean 8.96), zero three-flank groups and zero qualifying groups in all 399. All 399 tied the Eye score, giving an inclusive upper tail of 1.000. The raw-hit count is descriptive. The fixed rule grades the repeated-middle group count. There was no plaintext output.

## Limits

The negative applies to forward width-five windows in the canonical suffixes, under one chart per body that preserves equality and places at least three distinct flank labels, including the central label, around the same ordered middle. It leaves UNKNOWN the corresponding source under changing charts, wider insertions, diphthongs, sparse examples and occurrences outside the scanned region. The plant checks detection of a directly inserted pattern. Its power for natural text after encipherment remains unmeasured.

Atlas selection used the Eyes. The shuffle reference fixes its coordinates while breaking the historical passage equalities, so the raw hit and replay subtotals cannot establish an independent anomaly. No unknown-key fit or recovery gate was run.

## Next

- For the documented `tivi` variant, freeze a six-cell `X t i v i X` screen for non-`i` short vowels. Require a positive plant and use a null that preserves registered passage equalities if testing replay excess. About 60–90 minutes.

WORK_SUMMARY id=W050 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
