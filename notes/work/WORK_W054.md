# W054 — Separate continuous and blockwise short relabelled periods (Codex worker, GPT-6.2 Sol, 2026-12-03T09:22:02Z–2026-12-03T09:27:14Z UTC)

## Result

No Eye suffix qualified under either short-period rule.
All 36 continuous settings contradicted a fixed lookup within the first 19 suffix cells. The 21 full blockwise matches had all-distinct templates and supplied no repeated-label evidence.
All 399 shuffled packets also scored zero. The test closes the declared shared-period signature from body cell 24 and leaves the cipher and plaintext unknown.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:23:28Z before opening corpus values or generating controls. Read only the `message`, `index` and `value` columns of `data/derived/trigrams.csv` for the experiment. Keep canonical forward order E1, W1, E2, W2, E3, W3, E4, W4, E5. Drop raw glyph index 0 as specified by the queue, then score each body's suffix `[24,n)` beginning at CSV index 25. Keep bodies separate. The first 24 body cells set the frame and are outside the comparison menu.

- **Continuous arm, p = 1–4.** Require one injective partial lookup per body and p, consistent over every pair `(x[t], x[t+p])`. Iterate in increasing t and enforce both the forward and inverse constraints. Qualify only a full suffix with at least eight source repeat occurrences (source cells minus distinct source labels).
- **Blockwise arm, p = 3–24.** Partition from the suffix start. Compare the first-occurrence equality fingerprint of each later complete block with the first block, allowing each block its own label mapping. Compare a final partial block of length r with the first r cells of the first block. Qualify only a full match with at least one repeated label in the first block and at least three complete blocks.
- **Diagnostics.** For every body and setting record the first contradictory cell in zero-based body coordinates and the longest consistent prefix length in suffix cells. In the continuous arm the contradiction is recorded at the target cell. For each conflict save the two earlier/current pairs of body coordinates that disagree in equality. A full but ineligible match remains a diagnostic. Check reaches, first conflicts and guards against direct equality-pair comparisons.
- **Packet score and decision.** At each p in 1–24 count the union of bodies qualifying at that p in either arm, counting a body once. The score is the largest count over all p. The menu comprises 26 arm/period settings and 234 body/setting checks per packet. Require a score of at least three and an inclusive upper tail `(1 + number of shuffle scores >= Eye score) / 400` of at most .05 for SIGNAL. A score below three yields NOTHING for the shared full-suffix signature. A score of at least three without the tail criterion, or a failed or capped control, yields UNCLEAR.
- **Plants and forced violations.** Use `random.Random(20261203054)`. In ascending continuous p, then ascending block size, generate one exact nine-body packet per setting with the published body lengths 98, 102, 117, 101, 136, 123, 118, 119 and 113. Traverse bodies in canonical order. For each continuous body sample `8*p` distinct labels from `range(83)` and give each phase its own eight-cycle in sampled order. For each blockwise body sample `p-1` distinct labels per block and use pattern `0,1,0,2,...,p-2`, rejecting a draw if the next block would start with the previous block's final label. Emit the same template prefix for the tail. Each planted packet must qualify in all nine bodies at its true arm and p. On E1 copies, change the last target of the continuous p = 4 plant, the third cell of the second complete block of the p = 7 plant, and the third cell of its partial tail, each to the fresh raw label 124. Require the exact forced conflict in each copy. Use small controls for forward and inverse contradictions and for the three evidence guards (continuous repeat count, repeat in first block, and three complete blocks).
- **Null.** Restart `random.Random(20261203054)` separately from the plants. Draw 399 64-bit child seeds with `getrandbits(64)` in replicate order. For each, use the child seed to draw independent uniform shuffles of the suffix multiset in canonical body order, rejecting any internal adjacent double or double against body cell 23. Keep the 24-cell prefix fixed. Cap rejection draws at 10,000 per suffix and record attempts. Score each accepted packet with the entire menu. Prefix reaches are descriptive and have no decision threshold.

The checker identifies the exact short-period profile and the whole-body block test as new relative to the all-offset repeat census and local diagonal matching. It also corrects the gather note's tail endpoint to the first r template cells. Targeted ledger and research-map searches found prior lag-four coincidence tests, repeat maps and local equal-pattern windows, with no matching dual-arm, full-suffix test. W054 splits the two equality constraints at one fixed cutoff and requires repeated-label evidence and support across bodies. [Gathered ideas](../gather/GATHER_2240.md#ideas) · [Checker](../check/CHECK_2240.md#ideas) · [Earlier repeat map](../REPEAT_MAP_20261029.md) · [Earlier lag-four screen](../LAG4_AND_ISOMORPH_PRECISION_20261024.md)

## What was run

Ran `python3 -B scripts/work/W054/screen.py` from the repository root with Python 3.9.6. Controls took 0.677 seconds and the Eye and null screens took 7.781 seconds. The script reuses the W007 corpus loader, the first-occurrence fingerprints from the numeric isomorph screen, and the W019 rejection sampler. [Screen](../../scripts/work/W054/screen.py)

Scored 26 exact nine-body plant packets, the Eye packet and 399 shuffled Eye packets across all 26 settings. That is 99,684 body/setting checks plus eight individual forced-violation and guard checks. The Eye suffixes covered 811 cells. All 3,591 null suffixes were accepted in 10,340 total draws, with 1–22 draws per suffix and no caps. Direct pairwise equality comparisons checked every reported reach and qualification. A second execution from 09:26:51 to 09:27:00 UTC reproduced both receipts apart from timings and replayed the 213 saved Eye conflicts against CSV values. [Control receipt](../../results/work/W054/controls.json) · [Eye and null receipt](../../results/work/W054/screen.json)

## Results

The Eye packet score was 0, with zero qualifying bodies at every period. All 399 null packet scores were 0, giving an inclusive upper tail of 400/400 = 1.00.

| Arm | Eye body/settings | Contradictions | Full suffix matches | Qualifiers |
| --- | ---: | ---: | ---: | ---: |
| Continuous, p = 1–4 | 36 | 36 | 0 | 0 |
| Blockwise, p = 3–24 | 198 | 177 | 21 | 0 |

All continuous settings had at least 21 repeat occurrences among the full source cells. All 114 blockwise settings with a repeated label in the first block contradicted the template. The 21 full blockwise matches all had distinct labels in the first block. The table gives the longest consistent prefix in suffix cells per body, restricting the blockwise column to first blocks with a repeat.

| Body | Suffix length | Longest continuous prefix | Longest blockwise prefix with a template repeat |
| --- | ---: | ---: | ---: |
| E1 | 74 | 12 | 32 |
| W1 | 78 | 13 | 34 |
| E2 | 93 | 18 | 28 |
| W2 | 77 | 13 | 35 |
| E3 | 112 | 8 | 28 |
| W3 | 99 | 7 | 27 |
| E4 | 94 | 14 | 34 |
| W4 | 95 | 15 | 36 |
| E5 | 89 | 14 | 35 |

For example, the E1 lag-one lookup would send different labels 82 and 0 at body cells 25 and 31 to label 40 at both cells 26 and 32. In blockwise p = 3 on E1, all 24 full blocks and the two-cell tail match, with no repeat in the template. The outputs inspected were glyph equality witnesses and run lengths. Plaintext was outside the test.

All 234 planted body/true-setting pairs qualified, nine per packet. The three forced edits were caught at E1 body cells 97, 33 and 96 for the continuous final target, complete block and partial tail respectively. All five small checks passed. [Individual reaches and witness pairs](../../results/work/W054/screen.json) · [Plant and guard details](../../results/work/W054/controls.json)

## Limits

The result covers uninterrupted continuous constraints at lags 1–4 and blockwise constraints at sizes 3–24 anchored at body cell 24, with the frozen repeat guards. Local recurrence, phase offsets, internal resets, edits, larger periods and all-distinct block templates remain outside that result. The shuffles preserve each suffix's histogram and adjacent inequalities while scrambling shared passages. Exact plants exercise the declared laws and guards. Their success does not estimate sensitivity to approximate versions of either law.

## Next

If an independently motivated layout predicts a different block start, fix that start before testing and compare against a null that also preserves registered copy windows. Budget 30 minutes.

WORK_SUMMARY id=W054 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
