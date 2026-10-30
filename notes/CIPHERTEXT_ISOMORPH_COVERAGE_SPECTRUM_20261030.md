# Ciphertext isomorph coverage spectrum — step 574

**REFERENCE_UNDERSHARES** for both K0 and LF4-TC6 at the gate-selected length 24. No readable unknown text appeared or was sought. This is a fixed descriptive comparison, not an Eye key fit, family exclusion, recovery-gate attempt, or evidence that the Eye's plaintext necessarily shares passages.

The statistic takes every pair of bodies, removes the pair's planned common opening from both starts as in step 567, and unions the positions in pattern-equivalent windows of length at least L. A window permits any consistent bijection, including the case where all symbols are distinct; there is no literal-equality or minimum-repeat requirement. The numerator intersects that union with the 867 positions after each body's opening **and fork** (protected lengths 25/25/25/6/10/6/21/21/21); the denominator is 867. Every length-L window belongs to a maximal equivalent window, and every position in a maximal window of length at least L belongs to a length-L subwindow, so unioning fixed-length windows computes the requested maximal-window coverage exactly. The pair-specific mask and body-specific numerator restriction are distinct: a window may start before a body's own protected boundary if it is outside that pair's shorter planned shared opening, but protected positions do not enter the numerator.

The frozen proxy gate passes: Spearman between independently recomputed masked plaintext exact-run ≥16 coverage and ciphertext C16/C24 is **0.1253/0.3822** for 384 K0 groups and **0.2406/0.5304** for 32 LF4-TC6 groups. The higher K0 correlation selects C24. K0 English/Finnish plaintext medians are **33.301%/34.275%**; LF4 all 40 pilot+main English/Finnish medians are **33.885%/35.443%**, matching step 567's 33.30/34.27 and 33.89/35.44 within 0.5 percentage points. LF4 bands and correlations below use only the 32 main groups. The gate is an association under these saved source and key laws, not proof of a plaintext-sharing interpretation in other models.

Percentages below are empirical interpolated 2.5th / median / 97.5th group bands; the Eye percentile uses half credit for ties. Both family verdicts use C24 only.

| Family | L | Eye C_L | Band | Eye percentile | rho(C_L, S2) | rho(C_L, E8) |
|---|---:|---:|---:|---:|---:|---:|
| K0 | 16 | 98.385% | 78.599 / 90.427 / 97.742% | 98.83 | -0.044 | -0.072 |
| K0 | 24 | 69.666% | 25.672 / 42.215 / 64.011% | 98.96 | 0.038 | 0.024 |
| K0 | 32 | 20.877% | 0 / 22.549 / 40.533% | 47.79 | 0.060 | -0.049 |
| LF4-TC6 | 16 | 98.385% | 74.648 / 85.467 / 94.204% | 100 | -0.112 | -0.465 |
| LF4-TC6 | 24 | 69.666% | 16.903 / 28.893 / 41.009% | 100 | -0.178 | -0.132 |
| LF4-TC6 | 32 | 20.877% | 0 / 0 / 15.715% | 100 | -0.260 | -0.049 |

The predeclared matching half-width, half the K0 C24 interquartile range, is **6.127 percentage points**; the inclusive target interval is 63.538–75.793%. Only **10 K0 groups** match (minimum 20): S2 33.225 / 71 / 129.2 and E8 .250 / .3513 / .5267. These descriptive bands are **too few**. **Zero LF4-TC6 groups** match (minimum 6), so S2 and E8 bands are unavailable and also **too few**. The sparse selection prevents a reliable coverage-matched comparison. Families reuse source books and are conditional on their factory laws; these are descriptive empirical bands, not population confidence intervals.

The SPEC and expected control values were written before analysis. Identical bodies gave 100%; the single isolated 24-symbol planted isomorph gave 48/160 at L16 and L24 and zero at L32; independently shuffled repeated-alphabet controls and a pair-masked common opening gave zero. Independent CSV and pinned 487 cache routes give the same Eye bodies and C values. All controls pass; no harness correction was needed. The control fixture uses repeated alphabets because permutations of entirely distinct labels have the same isomorph pattern by definition. Full source hashes were checked against saved records; the K0 stream SHA-256 is `98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5`, and the Eye cache is `f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d`. The independent invocation into an initially absent directory reproduced the Eye, all controls, 32 evenly spaced K0 and 8 LF4 rows as canonical JSON.

Start 07:22:39 UTC; stage 1 checkpoint 07:23:48, stage 2 07:24:09, stage 3 07:24:09, and rebuild 07:24:11, 30 October 2026; 92.2 seconds conservatively charged. One worker and single-thread numerical libraries were used; no step 569 paths were accessed. Compact receipts and own counter are in [results](../results/ciphertext_isomorph_coverage_spectrum_20261030/); bulk rows remain ignored. Read-only sources were in the specified sibling clones. The repository's standing recovery and preservation rules remain unchanged.

NEXT: Test repeat-conditioned ciphertext isomorph coverage on fresh factory groups and matched independent-prose controls, freezing the statistic before measuring the Eye.
