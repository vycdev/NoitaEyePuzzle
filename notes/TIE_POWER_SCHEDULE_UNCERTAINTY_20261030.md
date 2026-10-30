# Tie-power schedule and win-rate uncertainty — step 578

**Verdict: SCHEDULE_SENSITIVE and WIN_RATE_UNCERTAINTY_DOMINATES.** No unknown readable text appeared; all new inputs were synthetic. No Eye inputs were read, hashed or fitted, and this gives no solver, source-law, signal, or recovery-gate credit. Start 2026-10-30 07:47:17 UTC; three-hour measured-awake cap. The Mac is specified as never sleeping; checkpoint elapsed times use monotonic clocks, independently per stage. One worker and numerical thread. The main and rebuild took 50.8 and 51.9 seconds respectively; 96 simulation settings took 1.35 seconds. Closeout follows within the cap.

## Scope, model and provenance

From step 549's `RECORDS.json` use only material indicators, widths and wins, in original order: 36 twos, four threes, 26/40 wins; 40/88 material ties. The retained widths in recorded order, repeated cyclically, reproduce the earlier critical values and all five quoted n* values, 561/182/90/52/33. The data are correlated with the earlier study; this checks calculation and schedule, not independent scientific replication. The only fitted object is the simple beta model applied to the 26/14 summary, not the Eyes. No catalogues, evaluator answers, model/dictionary, fresh enumeration, or step 547 results were accessed.

Under null, independent wins have probability 1/w and the inclusive tail is P(X≥k); critical k is the first with tail strictly below .01. Under fixed alternatives, independent wins have common p, X~Bin(n,p). For the two priors Beta(1,1) and Beta(1/2,1/2), posterior p is Beta(27,15) and Beta(26.5,14.5), respectively. Each future cohort has **one shared p** drawn from that posterior, then conditionally independent wins: P(X≥k)=sum_{x=k}^n C(n,x) B(x+a,n-x+b)/B(a,b). This assumes a common win probability across widths and future cases; the data do not establish that relationship. These are posterior-averaged power, not guaranteed power for an unknown true p.

256 independent 1,500-tie schedules use iid widths P(2)=.9, P(3)=.1, tags 578010000–578010255; stresses and original order are separate. First n with power ≥.8 is reported, even if power later falls. A dash would indicate right-censoring above 1,500; none occurred. Fixed .55 versus .75 moves the fresh median from 570 to 36, while changing the width schedule at fixed .65 moves it from 69 to 109; both matter and win-rate uncertainty dominates this comparison. Width stresses are sensitivity examples, not estimates of their likelihood.

| Assumption | Fresh first n, min / median / max | Censored | Original | All 2 / all 3 / alternating |
|---|---:|---:|---:|---:|
| p55 | 448 / 570 / 655 | 0/256 | 561 | 1007 / 52 / 139 |
| p60 | 151 / 187 / 218 | 0/256 | 182 | 252 / 35 / 77 |
| p65 | 69 / 90 / 109 | 0/256 | 90 | 112 / 26 / 45 |
| p70 | 40 / 52 / 64 | 0/256 | 52 | 64 / 19 / 31 |
| p75 | 26 / 36 / 40 | 0/256 | 33 | 40 / 15 / 22 |
| beta_uniform | 132 / 170 / 206 | 0/256 | 163 | 237 / 32 / 65 |
| beta_jeffreys | 128 / 157 / 193 | 0/256 | 157 | 224 / 30 / 61 |

At the observed tie rate 40/88, expected draws for n ties are 2.2n; e.g. fresh median n* at p=.65 is 198 expected draws, and uniform / Jeffreys posterior means of power cross .8 at medians 374 / 345.4 expected draws. The 95% Clopper–Pearson interval for the tie rate is [.347998, .564239]; conditional on a fixed n, dividing by its endpoints gives n*1.7723–n*2.8736, reflecting tie-rate estimation uncertainty only. It is not a prediction interval for actual draws and says nothing about N9 time. Independence, stationary tie rate and unchanged collection conditions are assumptions.

## Prefix results

Each cell is mean analytic power across the 256 fresh schedules / fraction whose **first** crossing has occurred by n. The latter need not equal the fraction currently above .8, because critical counts create nonmonotone power. Min/max per-prefix power, all stress values, critical counts and every per-schedule first crossing are in `SUMMARY.json`; full per-prefix values are in ignored `generated/main/prefixes.json`.

| Assumption | n=40 | 60 | 90 | 182 | 561 |
|---|---:|---:|---:|---:|---:|
| p55 | 0.052 / 0.000 | 0.078 / 0.000 | 0.126 / 0.000 | 0.282 / 0.000 | 0.789 / 0.477 |
| p60 | 0.159 / 0.000 | 0.261 / 0.000 | 0.423 / 0.000 | 0.783 / 0.453 | 0.999 / 1.000 |
| p65 | 0.361 / 0.000 | 0.562 / 0.000 | 0.783 / 0.531 | 0.985 / 1.000 | 1.000 / 1.000 |
| p70 | 0.624 / 0.004 | 0.839 / 0.988 | 0.965 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| p75 | 0.849 / 1.000 | 0.970 / 1.000 | 0.998 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| beta_uniform | 0.382 / 0.000 | 0.520 / 0.000 | 0.650 / 0.000 | 0.810 / 0.953 | 0.921 / 1.000 |
| beta_jeffreys | 0.395 / 0.000 | 0.535 / 0.000 | 0.664 / 0.000 | 0.819 / 0.980 | 0.925 / 1.000 |

All power values use floating-point SciPy calculations and are numerical approximations. For the null, a nonnegative recurrence computes the full Poisson-binomial distribution, followed by inclusive reverse cumulative sums. A conservative 1e-9 decision envelope around .01 is over 1,000 times a standard gamma-bound for 1,500 nonnegative recurrence steps, their additions and the tail sum (including 1/3 input rounding); any critical-boundary tail inside that envelope is resolved by integer coefficients and exact rational comparison. No boundary fell inside the envelope in the main or rebuild. The method checks both the selected threshold and its predecessor. Explicit integer formula: denominator 2^(n-m)3^m and coefficient at i+j is C(n-m,i) C(m,j) 2^(m-j), where m widths are three.

## Controls, validation and reproducibility

Before main: literal Bernoulli enumeration for short all-two, all-three and mixed schedules matched integer null sums, including 1/4, 1/9 and 1/6 hand tails. The exact equality example at alpha=1/4 demonstrates inclusive tail and strict exclusion. At n=40 k=28, .65 power is .314313740409; p=0 and 1 give powers 0 and 1. Beta-binomial tails at three sizes agree with direct finite summation and independent numerical quadrature to 1e-11. On n=112 all-two, 20,000 cohorts per p gave null .0087 vs .008883 and p=.75 .9992 vs .999397, well inside max(.02, five SE) and separated by .9905. Seed 578000000. Eight independently tagged pilot schedules used the actual main prefix engine; measured 6.16 seconds and conservatively forecast 246.4 seconds. **Protocol deviation:** the pilot did not exercise the complete summary and rebuild before main. That check was completed afterward on the same eight schedules and passed; the main result is therefore reported with this chronology limitation, not as a fully prevalidated pipeline.

After main, 20,000 independent cohorts for each of 96 combinations (one fresh and three stress schedules, n=40/90/561; null, five fixed p, two beta priors) passed |observed−analytic| ≤ five SE + .005. Null critical tails were separately checked by exact integer arithmetic to be strictly below .01; empirical sizes may exceed .01 by sampling noise. Seeds are 578100000 + 1000*schedule-index + n, with sequential disjoint draws per setting. `SIMULATIONS.json` contains every analytic value, empirical value and tolerance. The maximum absolute error was 0.005912 and the maximum tolerance ratio was 0.280.

`REBUILD.json` records a fresh empty-directory rebuild from saved schedules: all per-prefix critical counts and power, and every canonical summary table, match byte-for-byte. `GENERATED_MANIFEST.json` pins bulk output hashes; `REPRODUCE.md` supplies exact commands, RNG tags, dependencies and assumptions. Results depend on the fixed empirical width law and common-p model and do not establish future B2 performance.
