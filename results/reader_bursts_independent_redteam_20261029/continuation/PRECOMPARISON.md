# Step 339 fresh-cohort pre-comparison report

No readable Eye text was sought or appeared. The pilot had 128 matched replicates (2,688 physical pairs), the main 2,000 (42,000 pairs), 1,000 per language. Every tick passed the exact guarded equality check and every body was independently decoded and re-emitted with an inverse-location representation. The shared source/key factory limits implementation independence; the historical producer had already been opened in the earlier phase, so this cohort is fresh but not producer-blind.

The frozen LF4–LF3 length-four contrast used whole-replicate language-stratified resampling and a two-sided paired sign-randomization test: 1000/1000 resamples passed, estimated power 1.0, Monte Carlo interval [0.9963179161031344, 1]. Each test used 1,999 null sign samples, plus-one p with resolution .0005 and ties counted as extreme; alpha .01. Tied observed bootstrap statistics: 0; equal-to-observed null statistics across all resamples: 0. Pilot k0 was exact. Power depends on pilot representativeness and conditional reader-label exchangeability.

| Reader | Cell | Exact mask | Any13 | Return13 |
|---|---|---:|---:|---:|
| LF4 | k0 | 0 | 2000 | 0 |
| LF4 | k1 | 0 | 1013 | 10 |
| LF4 | k2 | 0 | 461 | 3 |
| LF4 | k3 | 0 | 187 | 1 |
| LF4 | k4 | 0 | 86 | 0 |
| LF4 | fixed2 | 0 | 0 | 0 |
| LF4 | free_text | 0 | 0 | 0 |
| LF3 | k0 | 0 | 2000 | 0 |
| LF3 | k1 | 0 | 1019 | 16 |
| LF3 | k2 | 0 | 462 | 4 |
| LF3 | k3 | 0 | 186 | 0 |
| LF3 | k4 | 0 | 86 | 0 |
| LF3 | fixed2 | 0 | 1 | 1 |
| LF3 | free_text | 0 | 0 | 0 |
| K0 | k0 | 0 | 2000 | 0 |
| K0 | k1 | 0 | 1019 | 16 |
| K0 | k2 | 0 | 461 | 3 |
| K0 | k3 | 0 | 189 | 3 |
| K0 | k4 | 0 | 87 | 1 |
| K0 | fixed2 | 0 | 0 | 0 |
| K0 | free_text | 0 | 0 | 0 |

Each row has n=2,000; the 24-character opening precedes the any13 window, and return13 starts after the first output difference. k0 has any13=2000, return13=0 and no complete inequality bursts. LF4 k2 any13 is 461/2000, balanced 95% conservative interval [0.2012058185564951, 0.2618201801909672]. LF4 k2 exact mask is 0/2000, balanced 95% conservative interval [0.0, 0.004372439564671273]. Per-language counts and complete burst spectra are in FRESH_MAIN_TABLE.json; pointwise whole-replicate bootstrap uncertainty and event intervals are in INTERVALS.json. Zero masks at 2,000 cannot validate the historical 20,000-sample resolution.

The initial wrong-prior records, late statistics freeze and historical-code exposure remain preserved. This fresh run supplies no Eye likelihood, classifier, cipher exclusion, recovery-gate credit or family promotion.
