# LF3 and TB3 finite isomorph-survival oracle — step 369

**FINITE_AGREEMENT** on the specified 24 synthetic toy keys, six cells, two models, all ordered length-two prefix pairs and common words through length six. No readable text was sought or appeared. This is not a decoder test, floor-frequency estimate, production TC16 prior, Eye-key result, or infinite-horizon claim.

The gather and independently implemented inverse-location machines agree on every emission, complete next state, guarded bank, and decode/re-emission. Direct equality-kernel first conflict agrees with the distinct forward killed partial-injection reducer on all 2,171,232 tree edges. There are 2,328 prefix pairs and 2,173,560 words including empty words. Each prefix starts from reset; the common-word map starts empty. LF3 has 34 prefix-pair/key cells with zero survivors at length six; TB3 has none. Zero is retained in the [per-prefix curves](../results/isomorph_survival_lf3_tb3_finite_redteam_20261030/prefix_curves.csv).

Complete-state label equivariance passes 253,120 output/transition checks, including 99,216 active guards. All 120/720 permutations at N5/N6 and the fixed 64 permutations at N7 were used for every reached prefix and next letter. All 6,600 persistent common-right-action full label-map checks pass; they are separate from ephemeral guarded emissions. The relation must include the previous face under the same label permutation and equal plaintext history; a recorded and inverse-engine-replayed counterexample shows deck mapping alone fails. These are conditional related-state guarantees, not synchronization or settling for arbitrary paired starts.

198’s finite-word kernel and killed-transfer statements agree with the sealed census, as does its complete-state sufficient equivariance premise. The common-right-action identity applies to persistent decks; ephemeral guarding requires the transformed previous face. No unconditional history-settling claim is tested or inferred. The 34 zero-survival results are exact only within this selected key and prefix universe.

## Cell totals

Numerators below sum over the four keys and all ordered prefixes in the cell, for r=0 through 6. The denominator for each entry is P × A^r, with P=64 for A=2 and P=324 for A=3. The linked CSV contains every key and prefix pair, individual numerators and denominators.

| N | A | Model | P | Numerators r=0…6 |
|---:|---:|:---|---:|:---|
| 5 | 2 | LF3 | 64 | 64, 128, 256, 348, 438, 678, 1210 |
| 5 | 2 | TB3 | 64 | 64, 128, 256, 470, 890, 1748, 3476 |
| 5 | 3 | LF3 | 324 | 324, 972, 2916, 5684, 8186, 15074, 35468 |
| 5 | 3 | TB3 | 324 | 324, 972, 2916, 8004, 22344, 64424, 189720 |
| 6 | 2 | LF3 | 64 | 64, 128, 256, 398, 500, 738, 1258 |
| 6 | 2 | TB3 | 64 | 64, 128, 256, 506, 1006, 1994, 3952 |
| 6 | 3 | LF3 | 324 | 324, 972, 2916, 6272, 10162, 19166, 43042 |
| 6 | 3 | TB3 | 324 | 324, 972, 2916, 8116, 22444, 64532, 188796 |
| 7 | 2 | LF3 | 64 | 64, 128, 256, 410, 592, 878, 1430 |
| 7 | 2 | TB3 | 64 | 64, 128, 256, 480, 936, 1784, 3496 |
| 7 | 3 | LF3 | 324 | 324, 972, 2916, 6820, 12156, 23276, 52480 |
| 7 | 3 | TB3 | 324 | 324, 972, 2916, 8072, 22452, 64856, 189340 |

## Conventions, controls and reproducibility

LF3 uses reader (h0+h1−current) mod A, zero-padded history, ephemeral previous-face swap with the lowest nonreader site, then a persistent common right action. TB3 uses the same key and fixed readers with the same guard and reset. Two disjoint toy transpositions compose with a single-cycle shuffle; N=5,6,7 and A=2,3 are not production TC16 plants. The full [protocol](../results/isomorph_survival_lf3_tb3_finite_redteam_20261030/PROTOCOL.md) pins coordinates, ordering, seeds and dependencies. Each key’s raw random draws, rejection counts and arrays are preserved in generated data and reproduced from its seed.

The pilot exhausts N5/A2 prefixes and words through four on two development keys. Both pilot runs produced the same hash. Serialized controls cover a globally relabelled complete state, incompatible forward/reverse arrows, first unequal output versus first conflict, the empty word, reset, active guard, missing and duplicate rows, and rehashed altered history; a post-seal replay also rejects a rehashed changed deck. The positive and incompatible fixtures go through serialization, reload and the same transfer reducer. The recorded guard witness was replayed by the inverse-location engine. These controls establish instrument behavior, not family-discrimination power.

Two development full-horizon N7/A3 key benchmarks took 12.071 and 13.196 seconds; the frozen conservative forecast for both full passes and delivery was 1,833.4 seconds. Main enumeration took 145.681 seconds and regeneration 128.621 seconds. The sealed main and fresh-directory regeneration match byte-for-byte; report products also match. The [manifest](../results/isomorph_survival_lf3_tb3_finite_redteam_20261030/MANIFEST.md) records hashes, sizes and commands. Start 2026-10-29 23:34:04 UTC; checkpoints and frozen hashes are retained in the results directory. One serial worker and numerical pools one; no Eye data, source corpus, private fixture, or external research posting was used. No recovery-gate credit is claimed.
