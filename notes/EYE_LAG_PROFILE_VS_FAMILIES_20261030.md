# Eye post-fork lag profile versus K0 and LF4-TC6 — step 572

**EYE_LAGS_FIT_NEITHER under the frozen independent-tick bootstrap; this is not a family exclusion.** Leave-one-group-out balanced accuracy was 0.89453 (K0 0.85156; LF4-TC6 0.93750), passing 0.70. No readable text appeared or was sought.

Each row is recurrent hits / opportunities in the Eye; family entries give the pooled rate and nearest-rank 2.5 / 50 / 97.5% individual-group rates. Rates use equal EN/FI weight, and all saved groups have identical lag exposures. Bands describe the saved groups, not confidence intervals.

| Lag | Eye | K0 pooled; group band | LF4-TC6 pooled; group band |
|---|---:|---:|---:|
| 1 | 1/36 | 0.1140; 0.0000 / 0.0833 / 0.5556 | 0.0069; 0.0000 / 0.0000 / 0.1111 |
| 2 | 0/36 | 0.1113; 0.0000 / 0.0833 / 0.5278 | 0.0330; 0.0000 / 0.0000 / 0.5000 |
| 3 | 1/36 | 0.1011; 0.0000 / 0.0833 / 0.3611 | 0.0469; 0.0000 / 0.0000 / 0.3333 |
| 4 | 2/36 | 0.1455; 0.0000 / 0.0833 / 0.5556 | 0.0304; 0.0000 / 0.0000 / 0.3611 |
| 5-8 | 11/144 | 0.1258; 0.0208 / 0.1111 / 0.2778 | 0.0640; 0.0069 / 0.0556 / 0.1667 |
| 9-16 | 17/288 | 0.0926; 0.0243 / 0.0833 / 0.2014 | 0.1070; 0.0243 / 0.0903 / 0.3021 |
| 17-32 | 34/576 | 0.0375; 0.0139 / 0.0347 / 0.0764 | 0.0409; 0.0156 / 0.0365 / 0.0816 |
| 33-64 | 17/1152 | 0.0173; 0.0078 / 0.0165 / 0.0295 | 0.0206; 0.0069 / 0.0191 / 0.0417 |

The eight-bin D is the sum of fixed-exposure two-cell multinomial (binomial) deviances, including both hits and non-hits. This choice preserves each bin’s observed opportunity denominator; it is not a multinomial over hits conditional on their total. Bootstrap draws use independent binomial counts with the Eye exposures, pooled rates and 2,000 draws (seed 57220261030); p uses the plus-one upper-tail correction. Full specification and threshold-gap rule were frozen in [SPEC.json](../results/eye_lag_profile_vs_families_20261030/SPEC.json) before analysis.

| Eye row | Family | D | Bootstrap p | Empirical group upper-tail rank | Largest reduction from deleting one bin |
|---|---|---:|---:|---:|---|
| Full | K0 | 32.8773 | 0.0005 (0/2000) | 0.4909 (188/384) | 2 (8.4921) |
| Full | LF4-TC6 | 19.5835 | 0.0065 (12/2000) | 0.6970 (22/32) | 9–16 (8.1338) |
| Drop E1/W1 pair | K0 | 38.8060 | 0.0005 (0/2000) | 0.3818 (146/384) | 9–16 (10.1195) |
| Drop E1/W1 pair | LF4-TC6 | 21.9996 | 0.0030 (5/2000) | 0.5455 (17/32) | 9–16 (15.2167) |

The full Eye signed Pearson residuals, in table order, are:
- K0: -1.63, -2.12, -1.46, -1.53, -1.79, -1.97, +2.73, -0.66.
- LF4-TC6: +1.51, -1.11, -0.54, +0.88, +0.61, -2.63, +2.20, -1.40.

The lag 2 Eye deficit contributes most of K0 D; the lag 9–16 deficit contributes most of LF4-TC6 D. Dropping the E1/W1 pair changes the Eye’s eight counts to 1/35, 0/35, 1/35, 1/35, 8/140, 12/280, 25/560, 16/1120; the same frozen rule gives EYE_LAGS_FIT_NEITHER, with lag 9–16 the largest contributor against both families. Family rates and empirical distributions remain based on complete groups; the deleted-pair row has 35 rather than 36 pairs, so its empirical ranks are only a sensitivity reference.

The striking difference between parametric and empirical placements limits interpretation: empirical group D upper-tail ranks are 0.491 (K0) and 0.697 (LF4), whereas independent-tick bootstrap p values are 0.00050 and 0.00650. Shared bodies, repeated returns and common source structure violate or undermine the bootstrap independence assumption; estimated family rates, only 32 LF4 groups, reused books, and different source allocations further restrict generalization. Thus the frozen verdict is a result against that simplified reference, not evidence that the Eye is outside either actual group distribution. Classification is held out by group but not by book or independent source. No key fitting, recovery-gate credit, cipher signal or family exclusion is claimed.

The independent counter uses the original nonempty common prefix, skips its mismatching position, and counts every existing lag up to 64. First-return risk includes the first event and ends thereafter. Before running, [EXPECTED.json](../results/eye_lag_profile_vs_families_20261030/EXPECTED.json) specified two hand-computed toys, Eye bins and hazards, the five K0 totals, and all 64 LF4 count/opportunity vectors. All passed: Eye 4/144, 11/144, 17/288, 34/576, 17/1,152; E8 15/66; first events/risk 4/140 and 5/124; all 384 K0 and 32 LF4 groups match saved 64-lag vectors. No harness fixes were needed. See [CONTROLS.json](../results/eye_lag_profile_vs_families_20261030/CONTROLS.json), [POWER.json](../results/eye_lag_profile_vs_families_20261030/POWER.json), [BANDS.json](../results/eye_lag_profile_vs_families_20261030/BANDS.json), and [EYE_PLACEMENT.json](../results/eye_lag_profile_vs_families_20261030/EYE_PLACEMENT.json).

An initially empty rebuild independently recounted the full and pair-deleted Eye and 16 K0 plus 8 LF4 groups, and their canonical sorted JSON matched the first run ([REBUILD.json](../results/eye_lag_profile_vs_families_20261030/REBUILD.json)). Source streams were read in their own lanes; the step 570 groups were not touched. Start 07:22:17 UTC on 30 October 2026, with stage checkpoints in [CLOCK.jsonl](../results/eye_lag_profile_vs_families_20261030/CLOCK.jsonl); one worker and one numerical thread.

NEXT: Measure calibration of this fixed lag deviance using held-out whole groups from matched-book K0 and LF4-TC6 streams, preserving within-group dependence.
