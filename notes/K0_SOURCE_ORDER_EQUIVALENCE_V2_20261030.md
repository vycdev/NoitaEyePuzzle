# K0 source-order equivalence v2 — step 569

**S2: ORDER_IRRELEVANT under the frozen TOST rule**, with an underpowered word-shuffle planning estimate. E8, early occupancy and late-minus-early are UNRESOLVED; occupancy 5–8 is ORDER_IRRELEVANT. The inheritance verdict is UNRESOLVED: NAT−INDEP is statistically strong but its mean is below the frozen 15-count threshold. No readable text appeared or was sought. These are synthetic model findings, not Eye fits or recovery-gate credit.

The 192 paired groups include 96 English and 96 Finnish cases. Each group shares its pinned book, trial and key across arms; NAT retains step 515’s TB3 source, WSH permutes normalized words and LSH permutes characters including spaces in both factory caches. Factory structural rejection can change the accepted plan between arms. INDEP retains factory positions 0–24 and replaces each later body independently with a random window in the same book; it breaks inherited post-opening edits, motifs and shared source. Therefore INDEP tests the combined factory inheritance mechanism, not copying alone in isolation. The opening remains shared.

## Arm summaries

Each interval below is a 95% percentile bootstrap interval for the median across groups, with 2,000 fixed-seed resamples. Occupancy rates use the actual opportunities in each lag band. Joint-floor counts use the six frozen floors. None of the median late-minus-early differences reaches the predeclared .03 rise criterion.

| Arm | S2 median [95% band] | E8 | Occupancy 1–4 | Occupancy 5–8 | Late − early | Joint floors |
|---|---:|---:|---:|---:|---:|---:|
| NAT | 77.5 [71.0, 86.0] | 0.4167 [0.3960, 0.4461] | 0.0972 [0.0903, 0.1042] | 0.1111 [0.1042, 0.1285] | 0.0243 [0.0104, 0.0417] | 92/192 |
| WSH | 80.0 [76.0, 86.0] | 0.4305 [0.3982, 0.4540] | 0.0972 [0.0868, 0.1146] | 0.1250 [0.1181, 0.1389] | 0.0139 [0.0000, 0.0278] | 84/192 |
| LSH | 80.5 [76.0, 85.5] | 0.4081 [0.3851, 0.4348] | 0.1042 [0.0903, 0.1111] | 0.1181 [0.0972, 0.1319] | 0.0069 [-0.0069, 0.0208] | 90/192 |
| INDEP | 63.5 [58.5, 70.5] | 0.4386 [0.4156, 0.4746] | 0.0903 [0.0764, 0.0972] | 0.0903 [0.0799, 0.1043] | 0.0069 [0.0000, 0.0208] | 0/192 |

The six per-floor counts and every median band are in [TABLES.json](../results/k0_source_order_equivalence_v2_20261030/TABLES.json); no joint status was unknown. The exact paired floor differences and their t and sign tests are supplemental, with no predeclared equivalence margin: [FLOOR_CONTRASTS.json](../results/k0_source_order_equivalence_v2_20261030/FLOOR_CONTRASTS.json).

## Paired comparisons

Entries give the NAT-minus-arm mean and its two-sided 95% paired t interval; p is the two-sided paired t test, sign is the exact two-sided sign test excluding ties, and TOST is the larger one-sided p. The TOST alpha is .05, corresponding to a 90% equivalence interval, so an ordinary 95% interval may slightly cross a margin while TOST passes. S2 uses ±8, E8 ±.03, and both individual occupancy rates and their difference use ±.015 (the latter choice was fixed before generation).

**S2: ORDER_IRRELEVANT**

| Contrast | Mean [95% CI] | t p | sign p | TOST p |
|---|---:|---:|---:|---:|
| NAT−WSH | -3.31250 [-8.22301, 1.59801] | 0.1849 | 0.6643 | 0.03062 |
| NAT−LSH | -2.57812 [-7.68918, 2.53293] | 0.321 | 0.4671 | 0.01886 |
| NAT−INDEP | 14.36458 [12.97753, 15.75164] | 6.299e-50 | 9.263e-44 | 1 |

**E8: UNRESOLVED**

| Contrast | Mean [95% CI] | t p | sign p | TOST p |
|---|---:|---:|---:|---:|
| NAT−WSH | 0.00248 [-0.01890, 0.02387] | 0.8192 | 0.3482 | 0.005975 |
| NAT−LSH | 0.01279 [-0.00874, 0.03432] | 0.2427 | 0.4274 | 0.05823 |
| NAT−INDEP | -0.01462 [-0.02309, -0.00615] | 0.0008077 | 0.02502 | 0.0002155 |

**occupancy 1–4: UNRESOLVED**

| Contrast | Mean [95% CI] | t p | sign p | TOST p |
|---|---:|---:|---:|---:|
| NAT−WSH | -0.00962 [-0.02150, 0.00226] | 0.1118 | 0.1391 | 0.1865 |
| NAT−LSH | -0.00557 [-0.01832, 0.00718] | 0.39 | 0.2954 | 0.07315 |
| NAT−INDEP | 0.01089 [0.00906, 0.01271] | 2.473e-24 | 9.596e-23 | 7.657e-06 |

**occupancy 5–8: ORDER_IRRELEVANT**

| Contrast | Mean [95% CI] | t p | sign p | TOST p |
|---|---:|---:|---:|---:|
| NAT−WSH | -0.00181 [-0.01529, 0.01167] | 0.7916 | 1 | 0.02755 |
| NAT−LSH | 0.00394 [-0.00924, 0.01712] | 0.5559 | 0.6609 | 0.04982 |
| NAT−INDEP | 0.02318 [0.02065, 0.02572] | 3.845e-43 | 1.167e-40 | 1 |

**late − early: UNRESOLVED**

| Contrast | Mean [95% CI] | t p | sign p | TOST p |
|---|---:|---:|---:|---:|
| NAT−WSH | 0.00781 [-0.00758, 0.02321] | 0.318 | 0.1903 | 0.1791 |
| NAT−LSH | 0.00951 [-0.00728, 0.02630] | 0.2651 | 0.2198 | 0.2599 |
| NAT−INDEP | 0.01230 [0.00934, 0.01526] | 3.429e-14 | 1.565e-10 | 0.03654 |

The INDEP S2 mean is 14.36 [12.98, 15.75], p = 6.30×10⁻⁵⁰, but does not reach the ≥15 threshold; its TOST also fails, so neither inheritance verdict applies. The retained opening and independently sampled suffixes constrain interpretation.

## Power, controls and replay

The first 16 pairs were included in the main cohort. Their paired S2 SDs were 38.54 (WSH), 30.52 (LSH), and 10.69 (INDEP). Zero-effect TOST power at n=96 was .292, .635, and effectively 1.000; the frozen rule raised n to 192. At n=192 the corresponding powers were .778, .952, and effectively 1.000; WSH is **UNPOWERED** by the planned .8 criterion, with an estimated 80%-power margin of ±8.17 rather than changing the frozen ±8 margin. This planning caveat coexists with the observed TOST pass. See [POWER.json](../results/k0_source_order_equivalence_v2_20261030/POWER.json).

The independent scorer matched the first eight step 515 groups exactly; identity matched NAT after arm/seed metadata removal, and shuffled word and character multisets were exact. INDEP preserved all first 25 positions. Across all INDEP cases, exact cross-body runs of at least 16 characters covered 243 of 590,016 directional body-pair positions (.0412%); sampled same-book intervals had 41 overlapping positions. Thus zero inherited post-opening copying is enforced by construction, while chance text matches and accidental window overlap are small but nonzero. The run coverage includes all pairwise positions and can count a body position in multiple pairs. The single initial control had zero coverage and interval overlap. See [CONTROL.json](../results/k0_source_order_equivalence_v2_20261030/CONTROL.json).

The protocol was frozen at 07:17:29 UTC, before new generation. Controls, power, main and rebuild checkpoints completed at 07:18:30, 07:19:18, 07:25:44 and 07:32:25 UTC, respectively, on October 30, 2026. The rebuild used a previously empty directory and reproduced all 768 canonical score rows and frozen tables; supplemental floor contrasts also match. [FREEZE.json](../results/k0_source_order_equivalence_v2_20261030/FREEZE.json), [CHECKPOINT.json](../results/k0_source_order_equivalence_v2_20261030/CHECKPOINT.json), and [REPLAY.json](../results/k0_source_order_equivalence_v2_20261030/REPLAY.json) preserve the protocol and receipts. The run used one computational worker; temp, cache and bulk packets remain ignored in this repository. No private fixture, Eye input/hash/fit, game, saves, contact or external post was used.

NEXT: On fresh synthetic groups, isolate shared source from fork edits and motifs using a factorial intervention, with a prepowered inheritance threshold and matched opening geometry.
