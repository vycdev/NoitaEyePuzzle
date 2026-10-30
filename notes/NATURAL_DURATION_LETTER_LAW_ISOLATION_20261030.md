# Fixed natural-duration letter-law isolation, step 509

**Verdict: NO_DETECTED_LETTER_LAW_EFFECT at this instrument's sensitivity.** Six prespecified paired contrasts produced no Holm rejection. This does not exclude a family or show that prose is unnecessary. No unknown readable text appeared; no Eye input, cache, fit, calibration, block-null test, recovery gate or automatic weight change was used. The 98%-plus-equivalence gate remains untouched. The experiment uses independent order-0 letter ticks, not natural prose.

Started 2026-10-30 05:24:05 UTC; main measurements sealed 05:37:13 UTC and rebuild passed 05:41:40 UTC. The previously committed partial-preflight report is superseded by this complete run. `CLOCK.jsonl` retains the chronological checkpoints, including repeated development checks and a separately identified fresh-anchor replay; UTC is authoritative for the original task clock. No extra key, source family, width, candidate, or pilot sample was added after the freeze.

## Frozen construction and controls

The six original 490 key arrays, including WF11's affine label deck, were retained, as were the independent empirical `NATURAL_K.json` mixtures. Key seeds 490100000/001 are inherited, not new groups. All nine book paths matched the 490 catalogue and closure commit `2f2c5f41`. Each book was normalized with 490's rules; the 27/30-letter alphabets include space. Book frequency vectors were averaged equally within language. `INPUTS.json` records counts, vectors and pins.

At an active tick with g prefix classes, an ordered distinct tuple has probability product(p)/(g! e_g(p)); the suffix subset DP samples a product-weighted g-subset and uniformly assigns it to class order. At an inactive tick one shared letter has law p. For a specified class, the marginal is p[a] e_(g-1)(p excluding a)/(g e_g(p)). For two distinct classes the joint is p[a] p[b] e_(g-2)(p excluding a,b)/(g(g-1)e_g(p)), with zero diagonal; two positions in the same class share the one-class law. This is not an independent p⊗p law. Source ticks are independent conditional on duration plans. Identical SHA-256 tagged random values couple the laws, and each group has the same five duration draws and unioned active intervals across both laws and all three families. This is a deliberately simplified frequency surrogate.

Before the pilot, 500 small positive rational cases and all their class counts covered 20,780 tuples; normalization, marginals and uniform reduction passed. An independent two-physical-deck enumeration passed 504 three-site cases against N² occupancy moments and killed first-event/risk propagation. The compiled weighted recurrence also matched a rational physical control, and the uniform full-size recurrence agreed with 490 within 1e-10. Instrument checks covered illegal tuples, changed key, wrong time and fork direction, lags 4/5/32/64, the 32-lag S2 denominator, zero hazard, rehashed report/prose, all declared verdict branches and an empty-output reconstruction. `CONTROLS.json` gives the receipts and limits.

The predeclared physical positive control uses two actual five-site source laws, (0.01, 0.99) and (0.99, 0.01), whose exact occupancy changes by 0.98. For 16 independent paired groups, the exact probability of Holm-threshold detection is 0.9999999999948417; the physical seeded suite detected it. This establishes sensitivity to that control, not universal power or discrimination of one Eye group.

The excluded pilot used four paired groups, 2 EN and 2 FI, in 24 carriers. All 36 pairwise paths at all 64 lags matched physical replay; inverse decoding, no doubles, exact prefixes and common-input relabelling covariance passed. Pilot time was 69.80 seconds; the frozen conservative gate estimated 418.82 seconds for one main, with 2,456.46 seconds required for three estimates plus the 1,200-second reserve and 10,258.79 seconds available. The gate passed.

## Main result

Sixteen paired groups per family, 8 EN and 8 FI, yielded 96 main carriers. Forecasts were sealed before physical generation; carrier and measurement seals preceded comparison. All 221,184 pair-lag cells in the main physical replay matched the sealed pathwise occupancy, risk and first-event forecasts. Fixed seeds, pins, all seals, exact per-lag measurements, and per-group results are retained in the compact receipts and ignored generated manifest. Per-group and pooled E8 and H are separately reported in `MAIN_REPORT.json`.

The primary shape contrast is weighted minus uniform in (occupancy 5–8 minus occupancy 1–4); S2 is the sum of all recurrent hits over lags 1–32 and 36 pairs. The following 95% intervals use 4,000 shared, language-stratified whole-group bootstrap resamples; no primary contrast resamples were undefined. Raw p-values use the frozen two-sided 2^16 group-swap test, whose sign-symmetry/exchangeability null is an assumption; Holm correction covers all six, with no rejection.

| Family | Δ shape | 95% bootstrap interval | Δ S2 | 95% bootstrap interval | raw p, shape / S2 |
| --- | ---: | --- | ---: | --- | --- |
| K0 | +0.0230035 | −0.0204102 to +0.0729167 | +0.5625 | −6.8125 to +8.7500 | 0.4408 / 0.9103 |
| WF11 | +0.0147569 | −0.0138889 to +0.0503472 | +0.9375 | −11.6250 to +12.5016 | 0.4846 / 0.8942 |
| COR38 | +0.0069444 | −0.0121528 to +0.0264757 | −2.6250 | −8.1875 to +2.9375 | 0.5894 / 0.4078 |

Pooled observations and exact duration-conditioned occupancy expectations are as follows. Expectations are finite N² moment sums using the weighted g-dependent marginal, evaluated in floating point; pathwise forecasts for risk and first events condition additionally on the actual sampled source and are not analytic marginal expectations for H.

| Family / law | Occupancy 1–4, 5–8, 9–16, 17–32, 33–64 | Observed / expected S2 per group | Pooled E8 | Pooled H |
| --- | --- | --- | ---: | ---: |
| K0 uniform | .06380, .03516, .03364, .02550, .02333 | 38.625 / 36.738 | .3689 | .7545 |
| K0 weighted | .05556, .04991, .03559, .02387, .02007 | 39.188 / 36.541 | .3876 | .7788 |
| WF11 uniform | .03646, .02604, .03516, .03353, .03049 | 38.438 / 45.489 | .2341 | .5953 |
| WF11 weighted | .02561, .02995, .03646, .03624, .03874 | 39.375 / 44.922 | .2032 | .9310 |
| COR38 uniform | .03516, .02865, .02474, .01736, .01725 | 26.313 / 24.369 | .3492 | .7764 |
| COR38 weighted | .02300, .02344, .02214, .01845, .01557 | 23.688 / 24.388 | .2823 | 1.0950 |

The five pooled first-event/risk counts by bin, in that same order, are: K0 uniform 86/2120, 58/1895, 97/3034, 77/4749, 83/6687; K0 weighted 93/2105, 64/1860, 60/3114, 71/5098, 88/7659; WF11 uniform 75/2191, 40/1963, 79/3368, 113/5210, 96/7024; WF11 weighted 47/2236, 40/2044, 81/3551, 114/5521, 125/7209; COR38 uniform 78/2204, 53/1929, 81/3186, 71/5278, 51/8453; COR38 weighted 50/2257, 49/2020, 81/3514, 84/5606, 63/8777. Occupancy denominators are 2,304, 2,304, 4,608, 9,216 and 18,432 respectively per cell. Bin expectations, group-specific ratios and undefined bootstrap counts are in `MAIN_REPORT.json`.

Frozen generated comparison prose, verified verbatim by empty rebuild:

```text
K0: shape=0.0230034722222; S2=0.5625
WF11: shape=0.0147569444444; S2=0.9375
COR38: shape=0.00694444444444; S2=-2.625
```

The empty source/seed-to-prose reconstruction matched 323 scientific files byte for byte and reproduced the comparison and prose. Timing was excluded. A second fresh-anchor reconstruction also matched the 323 retained hashes and the comparison and prose; its redundant output was removed after verification. A subsequent separate raw-book recount reproduced all nine frequency vectors; the replay verifier now performs that check before reconstruction. `REBUILD.json`, `FREEZE.json`, `REPRODUCE.md`, and `GENERATED_MANIFEST.json` record exact commands, SHA-256 and size pins. The 778 generated files total 9,169,686 bytes and remain ignored. No external research post, game or process intervention was performed.
