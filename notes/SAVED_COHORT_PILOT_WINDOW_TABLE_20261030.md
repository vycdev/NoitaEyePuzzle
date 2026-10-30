# Saved-cohort eight-group median window tables — step 422

These are empirical planning references conditional on three fixed saved synthetic cohorts, not universal bands, a fresh-key experiment, a dose replication, a new verdict, or a change to any running gate. TC4–TC7 are the LF4 core-strength variants, not the TC8 baseline. Ten study/arm rows remain separate; no families are ranked. No Eye input was read, hashed or fitted and no readable text appeared.

## Frozen method and results

The original main records comprise 32 groups per row in 370 and 381 (16 English and 16 Finnish), and 64 in 393 (32 per language). Trial-sorted strata, every ID, language, and book are in `receipts/identities.json`; frozen metadata and exact packet/score hashes are in `INPUT_PINS.json`. The 370 and 381 arms share their respective index draws, preserving dependence. Study 393 has an independent resampling stream; that does not establish an independent underlying population. Pilots, controls and other arms were excluded.

For each pair of ciphertext messages, count equalities at lags 1–64 after the first unequal symbol, only when the common prefix is positive and shorter than both messages. S2 is the sum over lags 1–32; E8 is the sum for 1–8 divided by S2. S2 zero is undefined. For each row, draw 50,000 samples of four English plus four Finnish groups with replacement; use the arithmetic mean of the middle two E8 values. Packet and median intervals below use linear (n−1)p quantiles. An undefined selected group makes the entire draw undefined, with the full denominator and unresolved bounds retained; there were no undefined groups or draws here. The [.38,.52] interval is inclusive. The table's outside count is descriptive and does not impose a gate.

| Study | Arm | Packet 95% | n=8 median 95% | Mean / median | Outside [.38,.52] | Validation below / inside / above |
|---|---|---|---|---|---|---|
| 370 | K0 | [0.273692, 0.669928] | [0.351351, 0.557116] | 0.449886 / 0.461546 | 12730 / 50000 | 1094 / 47766 / 1140 |
| 370 | LF4 | [0.100174, 0.524621] | [0.158929, 0.316151] | 0.236346 / 0.233062 | 49996 / 50000 | 1263 / 47612 / 1125 |
| 370 | TC4 | [0.067475, 0.316574] | [0.110390, 0.218364] | 0.142882 / 0.136186 | 50000 / 50000 | 1220 / 47636 / 1144 |
| 393 | K0 | [0.212845, 0.696974] | [0.338647, 0.539044] | 0.430727 / 0.426183 | 11022 / 50000 | 1262 / 47521 / 1217 |
| 381 | K0 | [0.235590, 0.679574] | [0.343207, 0.596726] | 0.452749 / 0.444444 | 13988 / 50000 | 1204 / 47778 / 1018 |
| 381 | LF4 | [0.043547, 0.535857] | [0.116279, 0.318826] | 0.228106 / 0.231630 | 49950 / 50000 | 1104 / 47668 / 1228 |
| 381 | TC4 | [0.046786, 0.353464] | [0.100388, 0.236559] | 0.157153 / 0.151786 | 50000 / 50000 | 1006 / 47716 / 1278 |
| 381 | TC5 | [0.057955, 0.418111] | [0.105897, 0.269733] | 0.176426 / 0.172809 | 49987 / 50000 | 1221 / 47502 / 1277 |
| 381 | TC6 | [0.053391, 0.473391] | [0.101972, 0.292328] | 0.189472 / 0.185185 | 49995 / 50000 | 1072 / 47692 / 1236 |
| 381 | TC7 | [0.054898, 0.456653] | [0.104691, 0.329167] | 0.203935 / 0.201852 | 49977 / 50000 | 1209 / 47597 / 1194 |

The last column gives counts below, inside, and above each row's fixed median interval on a second 50,000-draw stream. This validates the fixed empirical sampling distribution, not 95% coverage for a continuous population. Ties and discreteness can make coverage conservative. All event fractions, exact two-sided Clopper–Pearson 95% Monte Carlo intervals and separate lower/upper counts are recorded in `receipts/table.json`. For example, 370 K0 has 47,766/50,000 inside, 95.532% with MC interval [95.347%, 95.711%]; 393 K0 has 47,521/50,000 inside, 95.042% [94.848%, 95.231%]. The 370 K0 outside fraction is 25.460% [25.079%, 25.844%]. These intervals measure simulation error conditional on the fixed empirical law, not uncertainty about future cohorts or key populations. No endpoint was widened to improve validation.

Construction seeds are 422200370, 422200393 and 422200381; validation seeds are 422300370, 422300393 and 422300381. Python `random.Random` generates ordered trial-index draws; ignored draw files retain all indices, IDs and multiplicities. The original 412 compatibility replay remains separate: 370 rejected 59/200 (29.5%), 393 rejected 48/200 (24.0%); every recount, draw identity and summary matched the committed reference exactly.

## Checks and limitations

All 352 selected ciphertext groups were recounted using direct pair/lag and independent Boolean reducers, which agreed exactly. Own counts were serialized and sealed before opening producer scores. All comparable lag counts, S2 and E8 agreed; opportunities also agreed for 370 and 381, while 393's saved producer scores did not contain opportunities. The pilot used the two smallest trial IDs per language in each row; it agreed between reducers, and the separate full 412 compatibility replay passed before construction. No baseline outcome window was used.

Pre-pilot checks exercised short binary pairs and boundary lags, exactly 256 ordered balanced draws from a two-value-per-language pool, ties and even medians, inclusive endpoints, ratio-of-sums versus mean-of-ratios, replacement multiplicities, undefined and stop paths, and rehashed altered count and index inputs. A fixed synthetic shift in lag counts from E8 .4 to .3 at the same total produced a .1 median shift and corresponding numerical report values; this is measurement sensitivity, not natural-family power. The copied 412 test harness also checks serialized rebuilds and corrupted records. Independent sorting/interpolation and binomial-CDF inversion checked all published quantiles and MC limits.

An early engineering run exposed a producer-comparison omission: for 370 and 381 the `counts` field is a list while lag metrics are top-level. It was repaired, and a serialized artificial-report and rehashed index-fault audit was added; checks and pilot were repeated, code and selectors re-sealed, and the complete table rerun. Exposed outputs and reruns are not fresh evidence. The final empty-directory reconstruction independently recounts from saved packets and reproduces all 34 files byte-for-byte, including counts, indices and multiplicities, reference replay, medians, intervals, validation and numerical prose. The final main and rebuild took 28.657 and 27.359 seconds respectively; pilot 2.399 seconds. Start 02:00:22 UTC, main 02:05:41 UTC, rebuild 02:06:17 UTC on 2026-10-30; elapsed UTC conservatively charges awake time. Forecast reserved 1,200 seconds within the three-hour cap. One process and one numerical thread were used.

Reproduction commands and the ignored bulk-output manifest are in the result directory. No new packets, keys, nulls, gate settings, weights or source inputs were generated. The findings do not establish a source law, causal dose effect, family odds, or performance on fresh keys.
