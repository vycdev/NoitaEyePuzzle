# Independent repeat-erased calibration, step 579

**ESTIMATOR_INVALID.** No unknown readable text appeared or was sought. The frozen pilot fails joint validity at 5%, 20% and 40%; main is NOT_RUN. The result is conditional on this synthetic source and key law and is not a distribution-free 95% guarantee or natural-source sensitivity result.

Fresh nearest rank 1,980/1,999: q all/post = [0, 0]. For zero-dose excess max(0, raw − TOTAL truth), all-domain excesses were all zero; post excess was zero in 1,989 and positive in 10: 44 (1), 48 (2), 50 (1), 52 (5), 58 (1). Nearest rank is the 1-based ceil(p*n) element, with p=1980/1999; medians, 90th, 95th and 99th quantiles all 0/0; maxima 0/58. Earlier continuation q=0/48 is a fixed diagnostic only.

| Dose | Joint valid / 8 (all/post) | Raw & corrected median all/post; rates | TOTAL median all/post; rates | Planted all/post | False aligned; endpoint sums all/post |
|---|---|---|---|---|---|
| 0% | 8 (8/8) | 0.0/0.0; 0.000%/0.000% | 151.0/0.0; 14.703%/0.000% | 0/0 | 0; 0/0 |
| 5% | 7 (8/7) | 54.0/54.0; 5.258%/6.228% | 208.0/56.5; 20.253%/6.517% | 52/52 | 10; 18/18 |
| 10% | 8 (8/8) | 107.0/107.0; 10.419%/12.341% | 272.5/121.5; 26.534%/14.014% | 104/104 | 16; 28/28 |
| 20% | 7 (8/7) | 212.0/212.0; 20.643%/24.452% | 380.0/229.0; 37.001%/26.413% | 206/206 | 46; 83/83 |
| 40% | 3 (8/3) | 441.5/441.5; 42.989%/50.923% | 588.0/436.5; 57.254%/50.346% | 410/410 | 134; 227/221 |

Raw and corrected values coincide because fresh q=0/0. These rates are ratios of median positions to domain size; planted counts are endpoint unions and need not equal TOTAL coverage. False aligned counts count assertions; false endpoint counts sum per-packet unions. Zero-dose corrected nearest-rank 95th percentile is 0/0; 10% and 20% medians exceed it in both domains, so power passes while validity fails.

The earlier 0/48 diagnostic has joint-valid counts [8, 8, 8, 8, 8]/8 and power True; it was never substituted for the fresh correction.

Language-specific raw medians all/post (4 EN, 4 FI each dose):
- 0%: EN [0.0, 0.0], FI [0.0, 0.0]; total EN [151.0, 0.0], FI [151.0, 0.0].
- 5%: EN [27.0, 27.0], FI [54.0, 54.0]; total EN [207.0, 56.0], FI [212.0, 60.5].
- 10%: EN [83.0, 83.0], FI [108.0, 108.0]; total EN [270.5, 119.0], FI [275.5, 124.5].
- 20%: EN [192.0, 192.0], FI [214.0, 214.0]; total EN [382.0, 231.0], FI [370.0, 219.0].
- 40%: EN [420.0, 420.0], FI [441.5, 441.5]; total EN [591.0, 439.5], FI [582.0, 431.0].

Per-book exploratory raw medians (all/post); book allocation is sparse and these are not causal comparisons:
- 0%: en/1342 n=1 0/0; en/1400 n=2 0.0/0.0; en/5186 n=1 0/0; fi/11940 n=1 0/0; fi/13691 n=1 0/0; fi/13920 n=1 0/0; fi/36190 n=1 0/0.
- 5%: en/1342 n=1 0/0; en/1400 n=2 27.0/27.0; en/5186 n=1 60/60; fi/11940 n=1 0/0; fi/13691 n=1 54/54; fi/13920 n=1 56/56; fi/36190 n=1 54/54.
- 10%: en/1342 n=1 112/112; en/1400 n=2 82.0/82.0; en/5186 n=1 60/60; fi/11940 n=1 108/108; fi/13691 n=1 106/106; fi/13920 n=1 108/108; fi/36190 n=1 116/116.
- 20%: en/1342 n=1 223/223; en/1400 n=2 164.0/164.0; en/5186 n=1 210/210; fi/11940 n=1 234/234; fi/13691 n=1 214/214; fi/13920 n=1 214/214; fi/36190 n=1 210/210.
- 40%: en/1342 n=1 442/442; en/1400 n=2 357.0/356.5; en/5186 n=1 442/442; fi/11940 n=1 442/442; fi/13691 n=1 432/427; fi/13920 n=1 444/443; fi/36190 n=1 441/441.

Independent discovery uses maximal aligned bijections, and its results agree with the continuation detector for all 2,039 finalized packets. The 0/0 versus 0/48 quantile shift is numerical drift in these fresh draws; no detector implementation disagreement was found on these packets. This does not establish why the rare zero-dose excess frequency differs.

Controls: 60 short-array literal oracle cases; overlaps, nesting, same-body overlapping repeats, protected and cross-boundary truth, zero, true copies with false flanks, both domains, hypothetical score 96/97, isolated 52-endpoint copy, zero copy and deliberate physical key fault. The nested fixture was corrected after its first version fell below cutoff, then passed; this did not affect scientific data. Legal score 97 is impossible because it is prime and length ≥24 and strength ≥3. Development sensitivity passed in both domains (8 zero, 8 positive); doubled 2,199-packet plus rebuild runtime forecast 2,252 seconds.

The serialized physical replay passed 1,999 calibration and 40 pilot packets, independently checking forward/inverse encryption, no doubles, opening trees and detector outputs. Regenerating the pinned source for all 2,039 packets independently confirmed opening-plus-fork characters and book/language allocation were preserved by erasure. Rebuilding all scientific tables from serialized packets into an empty directory gave canonical JSON equality. Original allocation, precise eligibility, dependency pins, cohorts and stopping rule are in SPEC.json; full pilot rows retain individual book IDs and source positions. The total-truth counter independently unions all repeated literal four-grams, including same-body overlaps and protected positions.

Start 07:47:15 UTC; comparison checkpoint 08:20:30 UTC, 1,995 awake seconds; the Mac is stated never to sleep. A short 0.4-second short-oracle control ran while the development worker was still active, briefly exceeding the requested one-worker limit; subsequent processing was serial. No Eye arrays, reference bands, fitted keys, forced-pair cribs, recovery credit or external posts were used.

Receipts and commands: results/repeat_erased_calibration_independent_20261030/.
