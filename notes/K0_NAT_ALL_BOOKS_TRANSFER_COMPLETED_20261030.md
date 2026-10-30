# K0 NAT all-nine-book transfer — step 515

**Completed: 384 supplied-key synthetic groups, with full regeneration and numerical replay. No unknown readable text appeared or was sought.** This is a calibration of a fixed source and key law, not recovery, Eye fitting, a family-weight update, recovered bits, or recovery-gate credit. Step 502's excluded pilot results were not used; its stopped study and step 493's failed recount remain unchanged.

The predeclared allocation has 48 eight-group cohorts, paired into 24 disjoint sixteen-group unions: 192 English and 192 Finnish groups. In canonical order EN 1400/1342/5186 have 64 groups each and FI 11940/13691/13920/36190/7000/45046 have 32 each. The new excluded pilot contains 24 groups, four per English and two per Finnish book. Book order, hashes and paths, residues, IDs, key/source closure, windows and rules were pinned before draws in [FREEZE.json](../results/k0_nat_all_books_transfer_completed_20261030/FREEZE.json). NAT TB3/m16/level3/c=.015673386, TC.makeKey, RA12/K0, edit namespace 271000000 and inherited salts and framing were unchanged.

| Size | Cohorts | S2 nearest-rank 2.5%, 50%, 97.5% | E8 nearest-rank 2.5%, 50%, 97.5% |
|---|---:|---|---|
| 8 | 48 | 64, 80, 109 | .328274, .412554, .511795 |
| 16 | 24 | 68, 78.5, 98.5 | .366995, .403159, .456916 |

Inclusive fixed-window misses, with descriptive exact binomial 95% intervals, were:

| Window | 8-group misses (interval) | 16-group misses (interval) |
|---|---|---|
| S2 [50, 85] | 15/48 (18.66–46.25%) | 5/24 (7.13–42.15%) |
| S2 reference [45, 95] | 4/48 (2.32–19.98%) | 2/24 (1.03–27.00%) |
| E8 [.33, .60] | 2/48 (0.51–14.25%) | 0/24 (0–14.25%) |
| E8 calibrated [.3344155844155844, .5120736237757514] | 3/48 (1.31–17.20%) | 0/24 (0–14.25%) |

For the six floors 18/13/4/69/119/25, the pass counts were 359/377/369/347/366/192; 179 groups passed jointly, with zero joint UNKNOWN, zero undefined E8, and zero triangle conflicts. Closure statuses were 347 AT_LEAST and 37 EXACT. UNKNOWN never passes. S2 sums lags 1–32, and E8 divides the first eight by S2; lags 33–64 do not enter the denominator. The tables, ECDFs, all cohort and union medians and joint rates, per-language scalar distributions, floor and missing counts are in [SUMMARY.json](../results/k0_nat_all_books_transfer_completed_20261030/SUMMARY.json) and [TABLES.md](../results/k0_nat_all_books_transfer_completed_20261030/TABLES.md). Per-book statistics and conditional bootstrap endpoint/miss-rate uncertainty are in [SUPPLEMENT.json](../results/k0_nat_all_books_transfer_completed_20261030/SUPPLEMENT.json). Bootstrap resamples 24 whole paired sixteen-group blocks 4,000 times, keeping their two eight-group cohorts together; seed 515009000. It does not make the nested size tables independent.

Step 471's different fixed allocation reported eight-group S2 59/76/100 and E8 .334416/.419414/.512074, and sixteen-group S2 61.5/77.5/91 and E8 .348429/.425711/.495765. Its S2 [50,85] miss rates were 19/64 and 8/32, respectively. These comparisons describe different fixed schedules, not a causal book effect. Books are repeatedly reused, and source, key law and graph machinery are shared. Exact binomial intervals and empirical bands are descriptive under this allocation, not guaranteed population coverage; no window is automatically replaced and step 484 is not regraded.

The actual step 502 failure was `KeyError: 'book'`: serialized scores contain `book.id`, while its reporter indexed `book.book`. The new reporter uses and validates `book.id`, language and position metadata throughout the quota and book routes. Before freeze, the actual exporter supplied the nested schema for a 384-row coherent lag fixture with the exact unequal quotas; both aggregators found the known shifted misses (24/48 and 12/24) and endpoints, and the real 4,000-draw bootstrap and numerical renderer ran. Controls covered lags 8/9/32/33/64, tail-only and zero denominator, ties, median-of-medians, UNKNOWN/conflicts, missing/duplicate IDs, wrong metadata and book swaps, rehashed count/bootstrap/prose mutations, and serialized double/guard/opening/map/pull/action/reset faults. The complete instrument, renderer and bootstrap were reconstructed and exercised in empty owned storage, with identical numerical outputs. Details and code are in [INSTRUMENT.json](../results/k0_nat_all_books_transfer_completed_20261030/INSTRUMENT.json).

Both fixed pilot passes matched byte for byte, with 24,648 character checks, 864 opening relationships, 24/24/24/24/24/9 floor passes, nine joint passes, zero UNKNOWN and undefined E8; no containment requirement was applied. Pilot forecast for twice the complete generation, aggregation, bootstrap and rebuild was 683.52 seconds plus the 1,200-second reserve. Main generation and empty-destination regeneration took 124.28 and 124.40 seconds. All jobs, raw sources, keys, ciphertexts, scores, seals, summaries, bootstrap and numerical rendering matched byte for byte. Each main pass checked 394,368 characters and 13,824 opening relationships, independent physical encode/decode, guards and doubles, H witnesses, and two lag counters against the pinned counter. Graph scoring and discovery remain shared, not independently validated detectors. The rows were sealed before main aggregation. [Checkpoints](../results/k0_nat_all_books_transfer_completed_20261030/REPLAY_CHECKPOINT.json) and [reproduction instructions](../results/k0_nat_all_books_transfer_completed_20261030/REPRODUCE.md) retain the receipts.

No Eye input, Eye cache, historical evaluator answer, private fixture, game or save was read. One worker and single-threaded numerical pools were used. All bulk and temporary output stayed in the owned ignored generated directory.

NEXT: Test the same fixed all-book allocation on a fresh independently pinned source corpus, preserving paired-block resampling and the existing windows without Eye fitting.
