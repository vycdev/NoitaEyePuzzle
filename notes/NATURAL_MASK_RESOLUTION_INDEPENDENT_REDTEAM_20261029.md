# Independent natural-source mask resolution, including LF4 — 29 October 2026

**Complete synthetic study; no Eye input or readable Eye plaintext.** The fixed first-mismatch mask appeared in 0/128 packets in each of the nine source cells and each of TB3, FA16, SR12 and LF4. This leaves rare mask probabilities unresolved below the finite study's conditional resolution; it is not an obstruction, an Eye probability, a cipher identification or recovery-gate credit. Long-return counts vary markedly across the controlled source cells. All 4,608 main packets passed independent physical replay, both pair counters agreed, and a fresh clean reconstruction passed.

The first delivery of this step was explicitly incomplete: it contained only counters and a small nonphysical smoke test. At the owner's direction the same step continued under the original three-hour deadline; the missing source, physical, validation and reduction machinery was built and the full experiment completed. Initial fixture IDs accidentally selected two Finnish books; that diagnostic run was retained, and the complete barrier was repeated with a balanced English/Finnish fixture after the separately written reducer was strengthened. No pilot or main outcome was regraded or used to alter the scientific code.

## Source, coupling and freeze

The nine cells retain 306's L=8/24/48 fork-copy length and 0/1/2 additional copy events, protected openings, fork order, nested same-book draws, overwrites, base Q.source(trial,A), underlying factory salts and source-law salt 306000000. The pilot uses the first four English and four Finnish eligible IDs from 321010000; the main uses the first 64 of each from 321100000, interleaved and disjoint. Each underlying source/base key is reused across all nine cells and four arms. The exact conversion was pinned before pilot ciphertext in [pilot seal](../results/natural_mask_resolution_independent_redteam_20261029/PILOT_SEAL.json); all final code, inputs, selectors and endpoint conventions were frozen after pilot and before main in [main freeze](../results/natural_mask_resolution_independent_redteam_20261029/MAIN_FREEZE.json). Public-book allocation and prior hashes are recorded in [selectors](../results/natural_mask_resolution_independent_redteam_20261029/PLANNED_RESOLUTION.json) and [inputs](../results/natural_mask_resolution_independent_redteam_20261029/INPUTS.json).

TB3, FA16 and SR12 use the published 271 keys/engines. LF4 uses the published 304 TC8 action core and updated Latin reader, with three zero-padded prior symbols and the same previous-output exclusion. The LF4 versus TC16 TB3 comparison changes more than the reader. No parameter or family was selected from these results.

Independent source replay checked the deterministic fork and extra RNG draws against all nine pinned normalized books, each token, overwrite and protected position, final opening tree, realized sharing and inherited-copy damage before ciphertext. There were no source replacements, output-dependent rejections or geometry failures. Nominal fork length does not guarantee surviving sharing, as later overwrites can damage inherited copies:

|Cell|Mean realized fork prefix|Inherited copies damaged / total|Fork assignments overwritten|
|---|---:|---:|---:|
|L8Q0|3.63|162 / 1039|1920|
|L8Q1|3.48|302 / 1039|2074|
|L8Q2|3.36|424 / 1039|2175|
|L24Q0|10.03|437 / 1039|21632|
|L24Q1|8.65|529 / 1039|22941|
|L24Q2|7.73|609 / 1039|23793|
|L48Q0|19.63|822 / 1039|70784|
|L48Q1|14.30|847 / 1039|74815|
|L48Q2|11.42|868 / 1039|77975|

Full per-operation and inherited-copy counts are under ignored generated storage; compact source totals are in [audit](../results/natural_mask_resolution_independent_redteam_20261029/AUDIT.json). Each cell has 128 source groups and 640 fork events. These are fragment-splice source laws, not uninterrupted natural texts or estimates of Eye source probability.

## Rehearsal, pilot and resolution

The direct equality-string and streaming-state counters agreed on all 8,191 binary strings through length 12 and boundary fixtures: 13/17 masks, 50 single-position breaks, d=0/24, no divergence, short suffix, late-only patterns, unequal lengths and body/window censoring. Altered ciphertext fixtures are **nonphysical instruments**. A balanced 72-packet physical rehearsal and fresh reconstruction exercised the actual JSON route, 36 cell/arm rows, language intervals, book and paired tables, both counters, independent inverse-location physical replay, source accounting, report and seed regeneration. The production report route distinguished 0/2 from 2/2 nonphysical mask instruments in every cell; missing, duplicate, truncated and rehashed semantic faults failed for their intended checks. These controls establish instrumentation, not physical rare-mask power. Details and corrections are retained in [bulk manifest](../results/natural_mask_resolution_independent_redteam_20261029/GENERATED_MANIFEST.json).

The disjoint 288-packet pilot passed source, physical, counter, report and clean-rebuild checks. At L48Q0, SR12 had any ≥13 in 8/8 groups versus TB3 0/8, a difference of 1.0, above the predeclared 0.5 capability threshold. This is sensitivity to a large long-run contrast, not evidence of rare-mask detection power. Main production took 352.75 seconds; the pre-main conservative two-times forecast was 2,431 seconds plus the 1,200-second delivery reserve, within the deadline. Original start was 21:35:03 UTC and clean replay and seed regeneration finished by 21:54:43 UTC; [clock checkpoints](../results/natural_mask_resolution_independent_redteam_20261029/CLOCK.jsonl) retain stage times.

Conditional independent-binomial detection probabilities for per-packet probability p=1%, 2.5%, 5% are 72.37%, 96.09%, 99.86% for n=128 and 47.44%, 80.22%, 96.25% for n=64. These assumptions are planning references, not a description of an Eye probability.

## Main results

Each row below is a matched group count, with 128 eligible packets (64 EN and 64 FI). All masks are zero; each 0/128 two-sided 95% Clopper–Pearson upper bound is 2.8408%, and each language's 0/64 bound is 5.6009%. The corresponding one-sided 95% zero bounds are 2.3132% and 4.5730%. Balanced-mixture binomial intervals are conditional references, not proof of common EN/FI probabilities. Do not pool dependent pairs, groups reused across cells and arms, books, or historical studies. Two-sided intervals for both endpoints and each language are retained in [tables](../results/natural_mask_resolution_independent_redteam_20261029/TABLES.json).

|Cell|Arm|Eligible packets|Mask|Any >=13|Mask two-sided 95% CI|EN mask/any13|FI mask/any13|
|---|---|---:|---:|---:|---|---|---|
|L24Q0|FA16|128|0|59|[0.000000, 0.028408]|0/33 of 64|0/26 of 64|
|L24Q0|LF4|128|0|15|[0.000000, 0.028408]|0/8 of 64|0/7 of 64|
|L24Q0|SR12|128|0|119|[0.000000, 0.028408]|0/60 of 64|0/59 of 64|
|L24Q0|TB3|128|0|1|[0.000000, 0.028408]|0/1 of 64|0/0 of 64|
|L24Q1|FA16|128|0|71|[0.000000, 0.028408]|0/39 of 64|0/32 of 64|
|L24Q1|LF4|128|0|16|[0.000000, 0.028408]|0/10 of 64|0/6 of 64|
|L24Q1|SR12|128|0|124|[0.000000, 0.028408]|0/63 of 64|0/61 of 64|
|L24Q1|TB3|128|0|2|[0.000000, 0.028408]|0/1 of 64|0/1 of 64|
|L24Q2|FA16|128|0|68|[0.000000, 0.028408]|0/38 of 64|0/30 of 64|
|L24Q2|LF4|128|0|15|[0.000000, 0.028408]|0/9 of 64|0/6 of 64|
|L24Q2|SR12|128|0|123|[0.000000, 0.028408]|0/62 of 64|0/61 of 64|
|L24Q2|TB3|128|0|2|[0.000000, 0.028408]|0/1 of 64|0/1 of 64|
|L48Q0|FA16|128|0|128|[0.000000, 0.028408]|0/64 of 64|0/64 of 64|
|L48Q0|LF4|128|0|54|[0.000000, 0.028408]|0/27 of 64|0/27 of 64|
|L48Q0|SR12|128|0|128|[0.000000, 0.028408]|0/64 of 64|0/64 of 64|
|L48Q0|TB3|128|0|1|[0.000000, 0.028408]|0/1 of 64|0/0 of 64|
|L48Q1|FA16|128|0|128|[0.000000, 0.028408]|0/64 of 64|0/64 of 64|
|L48Q1|LF4|128|0|44|[0.000000, 0.028408]|0/23 of 64|0/21 of 64|
|L48Q1|SR12|128|0|128|[0.000000, 0.028408]|0/64 of 64|0/64 of 64|
|L48Q1|TB3|128|0|3|[0.000000, 0.028408]|0/2 of 64|0/1 of 64|
|L48Q2|FA16|128|0|127|[0.000000, 0.028408]|0/63 of 64|0/64 of 64|
|L48Q2|LF4|128|0|35|[0.000000, 0.028408]|0/17 of 64|0/18 of 64|
|L48Q2|SR12|128|0|127|[0.000000, 0.028408]|0/63 of 64|0/64 of 64|
|L48Q2|TB3|128|0|3|[0.000000, 0.028408]|0/2 of 64|0/1 of 64|
|L8Q0|FA16|128|0|24|[0.000000, 0.028408]|0/12 of 64|0/12 of 64|
|L8Q0|LF4|128|0|0|[0.000000, 0.028408]|0/0 of 64|0/0 of 64|
|L8Q0|SR12|128|0|38|[0.000000, 0.028408]|0/18 of 64|0/20 of 64|
|L8Q0|TB3|128|0|0|[0.000000, 0.028408]|0/0 of 64|0/0 of 64|
|L8Q1|FA16|128|0|39|[0.000000, 0.028408]|0/21 of 64|0/18 of 64|
|L8Q1|LF4|128|0|0|[0.000000, 0.028408]|0/0 of 64|0/0 of 64|
|L8Q1|SR12|128|0|64|[0.000000, 0.028408]|0/32 of 64|0/32 of 64|
|L8Q1|TB3|128|0|0|[0.000000, 0.028408]|0/0 of 64|0/0 of 64|
|L8Q2|FA16|128|0|38|[0.000000, 0.028408]|0/20 of 64|0/18 of 64|
|L8Q2|LF4|128|0|0|[0.000000, 0.028408]|0/0 of 64|0/0 of 64|
|L8Q2|SR12|128|0|73|[0.000000, 0.028408]|0/37 of 64|0/36 of 64|
|L8Q2|TB3|128|0|0|[0.000000, 0.028408]|0/0 of 64|0/0 of 64|


The primary event tests only d..d+24 at the first ciphertext mismatch d>0: 4 unequal, 4 equal, 4 unequal, then at least 13 equal. It does not slide and the last block need not be maximal. Every cell/arm has 4,608 eligible and mask-eligible pairs, including 384 d=24 pairs; every pair has 64 return opportunities. The d=24 mask count is also zero in every cell/arm. Maximal runs are censored at the first body or lag-64 boundary. Per-lag opportunities and equality counts, N4/N8, RF with undefined fractions left undefined, censoring and language intervals are in TABLES; [run histograms](../results/natural_mask_resolution_independent_redteam_20261029/HISTOGRAM.json), [book counts](../results/natural_mask_resolution_independent_redteam_20261029/BOOKS.json) and all [paired discordances](../results/natural_mask_resolution_independent_redteam_20261029/PAIRED.json) are separate. Books and pairs are descriptive, not independent-binomial replicates.

## Physical audit and reconstruction

All original packet, source-accounting, physical witness and both counter streams were closed and hashed before aggregation. Every one of 4,608 packets independently decoded and re-encrypted all 1,027 characters, with previous-output guards checked. The separate inverse-location implementation recorded plaintext, outputs, previous outputs, guard events and equality of provisional and retained state at each audited tick. There were 6,299 ≥13 runs: 12 TB3, 2,598 FA16, 3,481 SR12, 208 LF4. All 6,299 had identical supplied plaintext throughout. At onset the provisional decks/charts were equal in 0/12, 2,564/2,598, 3,373/3,481 and 0/208 respectively; complete retained state was unequal at onset in all 6,299. Within the finite observed span complete retained state became equal in 0/12, 2,598/2,598, 3,481/3,481 and 0/208 respectively. This is a finite state observation, not proof of permanent merger in other circumstances. There were no positive mask spans. All 72 preselected pair (0,1) audits were present, 64 negative for both endpoints; all 6,286 pairs with a positive long run were audited.

The clean owned destination repeated source accounting, physical replay, both counters, summary/report and all scientific-field comparisons; the independently written reducer matched 108 overall/language rows, 4,608 group records, 324 book rows, all run histograms and 1,890 paired comparisons. First EN and first FI sources, keys and ciphertexts regenerated exactly in all nine cells and four arms: 18 sources and 72 packets. Discrepancies in the final full barrier, pilot and main: zero. Code and named input pins rechecked without mismatch. [Audit and seal](../results/natural_mask_resolution_independent_redteam_20261029/AUDIT.json), [pin recheck](../results/natural_mask_resolution_independent_redteam_20261029/PIN_RECHECK.json), [bulk manifest](../results/natural_mask_resolution_independent_redteam_20261029/GENERATED_MANIFEST.json) and [reproduction instructions](../results/natural_mask_resolution_independent_redteam_20261029/REPRODUCE.md) retain the evidence.

Step 306 saw 0/32 masks in each of its 27 three-arm cells, with a 10.8881% two-sided zero upper bound. This fresh independent count likewise observes none, now including LF4 and 128 balanced groups per cell; comparison is descriptive, without pooling or treating absence as impossibility. No Eye input/read/hash/fit, private fixture, historical Eye answer, unknown-key solver, block-null study, game, login, installation, contact, external research post, other-process intervention or system/power change was used. All temporary and bulk writes stayed repository-local; shared ledgers and map were left to lane 1.
