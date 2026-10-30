# Fresh K0 six-floor calibration — step 424

No unknown readable text was sought or appeared. This is a synthetic baseline rate for the fixed 406 pipeline, not an Eye fit, family comparison, hypothesis test, or recovery-gate attempt.

The observed main joint rate is **30/64 (46.875%)**, marginal two-sided 95% Clopper–Pearson interval [0.3428, 0.5977]. All 64 closure results resolved (60 sufficient certificates, four exact below threshold); there were zero triangle conflicts and zero adjacent doubles.

| Stratum | Joint | Passages | Extras | Offsets | Closure | Noncommuting | Triangle |
|---|---:|---:|---:|---:|---:|---:|---:|
|overall|30/64|61/64|63/64|63/64|60/64|61/64|31/64|
|en|13/32|30/32|32/32|32/32|29/32|30/32|14/32|
|fi|17/32|31/32|31/32|31/32|31/32|31/32|17/32|
|book:11940|4/6|6/6|6/6|6/6|6/6|6/6|4/6|
|book:1342|2/10|8/10|10/10|10/10|8/10|8/10|2/10|
|book:13691|1/6|6/6|6/6|6/6|6/6|6/6|1/6|
|book:13920|3/5|4/5|4/5|4/5|4/5|4/5|3/5|
|book:1400|6/11|11/11|11/11|11/11|10/11|11/11|7/11|
|book:36190|5/5|5/5|5/5|5/5|5/5|5/5|5/5|
|book:45046|2/5|5/5|5/5|5/5|5/5|5/5|2/5|
|book:5186|5/11|11/11|11/11|11/11|11/11|11/11|5/11|
|book:7000|2/5|5/5|5/5|5/5|5/5|5/5|2/5|

Marginal overall floor 95% CP intervals, in the table order: joint [0.3428, 0.5977]; passages [0.8691, 0.9902]; extras [0.9160, 0.9996]; max_offsets [0.9160, 0.9996]; closures [0.8476, 0.9827]; noncommuting [0.8691, 0.9902]; triangle_agreements [0.3575, 0.6127]. The full per-language and per-book floor intervals and book-stratum simultaneous intervals are in MAIN_SUMMARY.json. Six marginal intervals do not form a 95% joint certificate.

These are exact binomial working-model intervals conditional on independence and exchangeability; fixed book and language quotas can make the pooled observations heterogeneous, so pooled coverage is not unconditionally exact. Bonferroni over nine observed book strata gives quota-weighted simultaneous fixed-mixture bounds [0.0880, 0.8719] under within-book exchangeability. Individual book bounds are in the receipt.

For a prospective 4-English/4-Finnish group, convolving Binomial(4,pEN) and Binomial(4,pFI) at observed language rates gives probabilities 0.006000, 0.049624, 0.950376 for 0, at most 1, and at least 2 passes, respectively. Propagating simultaneous Bonferroni language bounds gives [0.0001, 0.0779], [0.0021, 0.3143], [0.6857, 0.9979] in the same order. This assumes independent within-language exchangeable Bernoulli trials; fixed-book mixtures and future independence are approximations, with no guaranteed future coverage or mandatory cutoff. E8 median 0.4187878787878788 and S2 median 79.5 are descriptive only.

## Protocol and verification

Frozen A+BE3, edit namespace 271000000, TB3 m16 parent and RA12 ordered TC8 K0; nine lengths and opening tree, EN27/FI30, reset/read/update, source and key rejections were preserved. Eight excluded pilot IDs start from 424010000; 64 main IDs start from 424100000, selected by the balanced trial modulo 9 rule before any main outcomes. No nulls or conditioning on outcomes. Pilot forecast was 79.9 seconds for doubled full-size processing plus 1,200 seconds reserve; pilot floor or E8 results did not decide advancement.

The packet and measurement products were sealed before main aggregation. The inverse-location physical replay, independent Boolean lag counts, geometric distinct-label triangle audit, and independent detector agreed on all 72 originals; full empty-directory regeneration reproduced pilot and main jobs, packets, measurements, detectors and aggregated intervals/planning values byte for byte (excluding clocks). The 64 main rows retain source/key hashes, exact books, rejections, counts, status and flags. Closure certificates at least 69 count as passes; no unknowns were observed.

**Pre-pilot ordering deviation:** The first preflight tested all 18 floor boundaries, unknown and conflict flags, CDF inversions, 64-versus-50 abstract carrier rates, identity tampering, and a legal physical rehearsal with a byte-matched empty rebuild. The separate abstract record containing both a qualifying triangle and a conflicting triangle, and the serialized 64-row report/prose round-trip, were completed only after the pilot. They pass, but the requested complete pre-pilot control sequence was not met. Treat these exposed results as exploratory calibration, not as a fully compliant pre-registered run. Abstract carriers are not legal physical fixtures.

All data are synthetic; no Eye input, Eye hash, key fit, historical answer or private fixture was read. The 98%-plus-proven-equivalence recovery gate is unchanged. The one-worker limit and numerical thread limits applied. UTC elapsed, conservatively charged as awake, is logged in CLOCK.jsonl.

Reproduction instructions, fixed input pins, code seals, detailed counts and bulk hashes are in the task results directory. This run gives no conclusion about 398/406/419 or any lateness law.
