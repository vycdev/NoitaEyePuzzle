# W007 — Exhaust the delayed parity-marker model (Codex worker, GPT-6.2 Sol, 2026-12-03 08:16:52–08:21:28 UTC)

## Result

The best of 21,248 marker and reset settings left 77 glyph labels shared between phases, above the model's limit of 11.  
Both synthetic plants reached 11, and independent scoring agreed on every setting for both plants and the Eyes.  
Sixty of 199 matched shuffles tied or beat the Eye minimum (Monte Carlo p = .305).  
The result closes the stated one-marker, two-cell-delay rule on these bodies. Other delay rules and framing remain open.

## Test as fixed before running

Use only the published `data/derived/trigrams.csv` as ciphertext input. Read its numeric `value` column in consecutive zero-based `index` order within each panel and drop CSV index 0. Use the nine forward bodies E1,W1,E2,W2,E3,W3,E4,W4,E5, with lengths 98, 102, 117, 101, 136, 123, 118, 119, 113 and 83 observed labels. These lengths and the absence of within-body adjacent repeats are recorded in [Eye facts](../EYE_FACTS.md). No held-out status is claimed for any panel.

Pre-score input correction. The first attempt stopped at an erroneous assertion that the discarded CSV index 0 equals 66. The nine index-0 glyphs vary and 66 is at CSV index 1 in every panel. The corrected check requires 66 at index 1. The planned index-0 removal, body lengths, search, null and decision rule are unchanged. The aborted attempt computed no Eye or null score.

For a proposed common marker `m`, within body `b` with reset `s_b`, the corrected phase at zero-based cell `t` is `(s_b + t + count of m at positions j with j+2 <= t) mod 2`. Each occurrence toggles from exactly two cells later through the rest of that body, including a toggle that comes due on another marker cell. Scheduled events beyond the body are discarded. Include the marker wherever it occurs in the pooled label sets. Score the number of distinct labels present in both pooled phase sets. Try every observed marker in numeric order and all 256 relative reset assignments per marker. Fix E1 to 0 since complementing all resets swaps the two pooled sets and preserves their intersection. Bits 0 through 7 of the assignment number give W1 through E5 in natural order. The statistic is the minimum over all 21,248 settings.

Before opening the CSV, independently emit two nine-body synthetic controls with the published lengths, on labels 0–82. Split 72 exclusive labels equally between the phases and allow 11 in either phase, including marker 82. In the delayed plant, schedule marker emissions at `b mod 2`, `7+b`, `9+b`, and `length-1-(b mod 2)` for zero-based body ordinal `b`. In the fixed-parity plant, emit the marker only at the last cell of each body so its delayed event is inert. Use starts `0,1,1,0,1,0,1,0,1` and Python Random seeds 7007001 and 7007002, respectively. Draw ordinary glyphs from the current phase's allowed pool, excluding the previous glyph and reserved marker. The emitter applies scheduled events online. Require both controls to use all 83 labels, with no doubles, exactly 11 phase-shared labels at the supplied setting, and an exhaustive score at most 11. Check every score in both control grids and the subsequent Eye grid with a second implementation using direct prefix counts and set unions. Check a hand-calculated timing witness and verify that the supplied delayed-plant setting exceeds 11 under the one- and three-cell delay faults. Any failed validation blocks interpretation.

Generate 199 independent matched nulls using Python Random seed 7007003. For each replicate and each body, shuffle the observed multiset uniformly with `random.shuffle` and redraw that body's permutation if any equal neighbors occur. Abort the null comparison as incomplete if a body reaches 100,000 rejected proposals. This preserves each body's length, histogram and no-double constraint. Apply the same complete menu to all nulls and compare minima, counting ties in the lower tail. Report `B/199`, with `B = count(null minimum <= Eye minimum)`, and the plus-one Monte Carlo tail `(B+1)/200`.

**Decision rule.** A verified exhaustive Eye minimum above 11 fails the stated model and yields NOTHING regardless of the null tail. A minimum at most 11 is a SIGNAL only if at most 5% of the nulls beat or tie it (equivalently, the plus-one tail is at most .05 for 199 replicates). A survivor above that tail cutoff is UNCLEAR. A failed input or control check or incomplete Eye menu blocks the test. An incomplete null comparison leaves a survivor UNCLEAR and leaves an independently verified minimum above 11 decisive. This is a structural screen without a plaintext decoder or fitted recovery run.

**Prior overlap.** The targeted ledger and research-map check located I2138-2 as gathered and located the fixed-parity antecedent in step 662. That test used a common phase and a graph odd-cycle deletion bound. Its adjacency obstruction does not cover edges crossing a delayed toggle, so this test directly counts shared labels after cumulative output-triggered corrections and permits independent body starts. No earlier exhaustive test of this predicate was found. [IDEAS ledger](../IDEAS.md), [I2138-2](../gather/GATHER_2138.md#ideas), [audit](../check/CHECK_2138.md), [step 662](../DICE_PARITY_LOCK_20261030.md#single-eye-graph-reading).

## What was run

Ran `python3 -B scripts/work/W007/delayed_parity.py` with preinstalled Python 3.9.6, using one process and only the standard library. The completed run started at 08:20:42 UTC and finished at 08:21:03 UTC. The script measured 20.943 seconds, including 1.749 for controls, 0.834 for Eye scoring and replay, and 18.359 for nulls. The full menu ran on 202 packets (two plants, one Eye packet, and 199 nulls), for 4,292,096 scores. The independent implementation checked all 63,744 scores on the plants and the Eyes. The null sampler took 7,232 proposals for 1,791 accepted body shuffles. The most proposals needed for one body was 27. All accepted bodies matched their originals' histograms and had zero adjacent repeats.

The script writes one JSON receipt with per-marker Eye minima, the complete Eye score histogram, the minimizer and its shared labels, all 199 null minima, and the control results. [Script](../../scripts/work/W007/delayed_parity.py), [receipt](../../results/work/W007/parity_screen.json).

## Results

| Packet | Supplied setting | Exhaustive minimum |
| --- | ---: | ---: |
| Delayed-marker plant | 11 | 11 |
| Fixed-parity plant | 11 | 11 |
| Eyes | | 77 |

Both plants had all 83 labels and zero doubles. At the delayed plant's supplied marker and resets, applying each toggle one or three cells later instead gave 29 or 25 shared labels, respectively. The hand-calculated timing witness passed, including a marker emitted on the same cell where a previous toggle was due.

The unique Eye minimizer used marker 4 and reset mask 226, giving phases `0,0,1,0,0,0,1,1,1` in natural order. The only phase-exclusive labels there were 27, 33, 35, 38, 39 and 52. This leaves 77 shared labels, and zero settings reached 11.

| Shared labels | 77 | 78 | 79 | 80 | 81 | 82 | 83 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eye settings | 1 | 24 | 174 | 1,137 | 4,335 | 9,614 | 5,963 |

| Null minimum | 76 | 77 | 78 | 79 |
| --- | ---: | ---: | ---: | ---: |
| Replicates | 7 | 53 | 124 | 15 |

The raw beat-or-tie share was 60/199 (30.15%). The plus-one lower tail was 61/200 = .305. The selected Eye output was a marker, reset assignment and label partition. No plaintext was produced.

## Limits

The exhaustive result applies to one observed marker, forward body order within each panel, the stated frame removal, two-cell timing and inclusion of the marker in the phase sets. Different marker counts, timing, traversal or framing remain untested. The null preserves within-body histograms and no doubles, while the shared opening tree and longer repeat geometry are free to change. The deterministic threshold failure does not depend on the null. No unknown-key recovery gate was run.

## Next

An exact delay-sensitivity screen could test one- and three-cell delays with the same framing and 11-label limit in about 20 minutes. If either survives, compare the best score across both delays with the same combined menu on each null.

WORK_SUMMARY id=W007 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
