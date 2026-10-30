# Ordered adjacent-label coverage — step 714

**Completed descriptive screen; no readable text appeared or was sought.** The one authorized c1 reading gives T=1018, D=843, C=301 and X=175. Within-body collisions contribute 9 and cross-body collisions 292; 104 directed types repeat, maximum multiplicity is 9, and the diagonal edge count is 0. The large cross-body contribution includes effects of shared openings. It is not evidence of a recovered source or cipher.

Start 2026-10-30 13:04:28 UTC; three-hour awake cap and 20-minute delivery reserve. UTC elapsed is the stated never-sleeping Mac's awake proxy. One numerical worker/thread was used. Stage checkpoints are in [CLOCK](../results/ordered_digraph_coverage_screen_20261030/CLOCK.jsonl); some substage start times were not separately recorded. No model, source, null chain, decoder, key fit, weight change or recovery-gate credit was added.

## Measurement and scope

For each of nine separately reset c1 bodies, exclude the first marker and count ordered adjacent pairs only inside that body. With multiplicity n(u,v), T is the total edge count, D the number of nonzero types, C the sum of n(n−1)/2 and X=T−D. The within-body C values sum to 9; subtracting that from pooled C gives 292 cross-body collision pairs. D is the union of types across bodies, not a sum of body D values. Direction is preserved. The per-body D/C/X and sufficient directed tables are in [target receipt](../results/ordered_digraph_coverage_screen_20261030/TARGET_RECEIPT.json) and [count tables](../results/ordered_digraph_coverage_screen_20261030/TARGET_COUNTS.json).

The prior canonical-lzw-pair-exclusion node and [actual certificate](../results/lzw_pair_root_v1/ACTUAL_RESULT.json) exposed seven repeated pair types within four of eight bodies. Exact canonical names and lengths were reconciled individually: those eight bodies agree, including seven excess occurrences. The ninth body adds two within-body collisions. That historical result did not give pooled cross-body multiplicities; this screen is exposed and is not a new holdout or a reopening of LZW.

## Reference and target placements

Completed cohorts: 644 has 4,096 blocks each of R_6_3, R_6_3_NULL and K0; 662 has 1,024 blocks each of DP24, DP24_NULL and K0. Each role has equal EN/FI allocation. All 15,360 roles completed, with no missing roles: 10,240 original groups and 5,120 nulls. The two K0 ensembles are not pooled as independent source/key replications. The corner is the inherited five-floor, S2 and occupancy selection, recomputed from saved primitive fields and lag arrays; it is not an independent entire-cohort discovery.

Each cell below gives the empirical nearest-rank 2.5%–97.5% band, counts below/equal/above the target, and the mid-quantile. Brackets after D and C give 95% nearest-rank intervals from 2,000 deterministic whole-source-block resamples within each cohort's language/book strata, carrying roles and parents together. Empty draws are undefined and counted in [placements](../results/ordered_digraph_coverage_screen_20261030/PLACEMENTS.json); full reference band uncertainty, sums, conditional denominators and contextual distributions are in [reference tables](../results/ordered_digraph_coverage_screen_20261030/REFERENCE_TABLES.json). These are correlated descriptive predictive placements, not family probabilities, joint p values or independent evidence. Nulls are structure-matched randomized controls with their actual parent allocation and finite proposal/rejection limits, not asserted legal encryptions. The resampling does not infer a population of books, and the 662 prototype pool remains finite.

| Cohort / role / language / scope | n | D: band; below/equal/above; mid [bootstrap 95%] | C: band; below/equal/above; mid [bootstrap 95%] | within C: band; below/equal/above; mid | cross C: band; below/equal/above; mid |
|---|---:|---|---|---|---|
| 644/K0/all/all | 4096 | 708–860; 2896/82/1118; 0.7170 [0.7034,0.7307] | 277–523; 825/40/3231; 0.2063 [0.1943,0.2186] | 5–41; 480/154/3462; 0.1360 | 268–489; 998/39/3059; 0.2484 |
| 644/K0/all/corner | 128 | 725–862; 67/2/59; 0.5312 [0.4439,0.6169] | 275–489; 46/5/77; 0.3789 [0.2963,0.4609] | 5–38; 19/6/103; 0.1719 | 263–461; 56/2/70; 0.4453 |
| 644/K0/en/all | 2048 | 707–860; 1463/37/548; 0.7234 [0.7043,0.7437] | 278–524; 411/21/1616; 0.2058 [0.1885,0.2231] | 5–41; 230/72/1746; 0.1299 | 268–489; 498/21/1529; 0.2483 |
| 644/K0/en/corner | 63 | 725–862; 34/1/28; 0.5476 [0.4154,0.6739] | 275–494; 22/3/38; 0.3730 [0.2583,0.4919] | 5–41; 10/3/50; 0.1825 | 263–461; 28/1/34; 0.4524 |
| 644/K0/fi/all | 2048 | 709–861; 1433/45/570; 0.7107 [0.6919,0.7310] | 277–523; 414/19/1615; 0.2068 [0.1897,0.2241] | 5–41; 250/82/1716; 0.1421 | 269–486; 500/18/1530; 0.2485 |
| 644/K0/fi/corner | 65 | 718–862; 33/1/31; 0.5154 [0.3983,0.6364] | 274–489; 24/2/39; 0.3846 [0.2742,0.5000] | 5–38; 9/3/53; 0.1615 | 262–467; 28/1/36; 0.4385 |
| 644/R_6_3/all/all | 4096 | 832–865; 827/130/3139; 0.2178 [0.2051,0.2299] | 269–334; 2567/106/1423; 0.6396 [0.6252,0.6543] | 4–21; 1298/457/2341; 0.3727 | 260–321; 2783/86/1227; 0.6899 |
| 644/R_6_3/all/corner | 758 | 830–864; 204/23/531; 0.2843 [0.2538,0.3170] | 270–335; 426/16/316; 0.5726 [0.5364,0.6068] | 4–21; 235/77/446; 0.3608 | 263–323; 465/17/276; 0.6247 |
| 644/R_6_3/en/all | 2048 | 831–865; 424/66/1558; 0.2231 [0.2058,0.2402] | 269–335; 1288/52/708; 0.6416 [0.6208,0.6616] | 4–21; 630/233/1185; 0.3645 | 260–322; 1392/41/615; 0.6897 |
| 644/R_6_3/en/corner | 365 | 828–863; 102/12/251; 0.2959 [0.2514,0.3431] | 270–335; 199/4/162; 0.5507 [0.5014,0.6009] | 4–21; 113/46/206; 0.3726 | 262–321; 217/8/140; 0.6055 |
| 644/R_6_3/fi/all | 2048 | 833–865; 403/64/1581; 0.2124 [0.1953,0.2297] | 269–333; 1279/54/715; 0.6377 [0.6162,0.6587] | 4–20; 668/224/1156; 0.3809 | 260–319; 1391/45/612; 0.6902 |
| 644/R_6_3/fi/corner | 393 | 830–864; 102/11/280; 0.2735 [0.2333,0.3177] | 270–335; 227/12/154; 0.5929 [0.5421,0.6388] | 4–20; 122/31/240; 0.3499 | 264–323; 248/9/136; 0.6425 |
| 644/R_6_3_NULL/all/all | 4096 | 841–870; 145/47/3904; 0.0411 [0.0353,0.0471] | 261–316; 3603/52/441; 0.8860 [0.8761,0.8951] | 3–18; 2044/454/1598; 0.5544 | 254–304; 3688/45/363; 0.9059 |
| 644/R_6_3_NULL/all/corner | 36 | 838–871; 4/0/32; 0.1111 [0.0238,0.2286] | 274–329; 24/0/12; 0.6667 [0.5000,0.8182] | 3–27; 14/6/16; 0.4722 | 268–321; 27/1/8; 0.7639 |
| 644/R_6_3_NULL/en/all | 2048 | 841–870; 77/25/1946; 0.0437 [0.0356,0.0520] | 261–316; 1802/23/223; 0.8855 [0.8716,0.8987] | 3–18; 991/214/843; 0.5361 | 253–304; 1849/22/177; 0.9082 |
| 644/R_6_3_NULL/en/corner | 16 | 838–862; 2/0/14; 0.1250 [0.0000,0.3125] | 277–329; 9/0/7; 0.5625 [0.3077,0.8000] | 4–27; 5/3/8; 0.4062 | 268–321; 11/0/5; 0.6875 |
| 644/R_6_3_NULL/fi/all | 2048 | 842–871; 68/22/1958; 0.0386 [0.0308,0.0469] | 261–315; 1801/29/218; 0.8865 [0.8730,0.8999] | 3–17; 1053/240/755; 0.5728 | 254–303; 1839/23/186; 0.9036 |
| 644/R_6_3_NULL/fi/corner | 20 | 839–871; 2/0/18; 0.1000 [0.0000,0.2632] | 274–316; 15/0/5; 0.7500 [0.5385,0.9310] | 3–19; 9/3/8; 0.5250 | 268–306; 16/1/3; 0.8250 |
| 662/DP24/all/all | 1024 | 766–840; 1006/6/12; 0.9854 [0.9785,0.9917] | 304–461; 17/4/1003; 0.0186 [0.0107,0.0269] | 6–30; 122/62/840; 0.1494 | 294–436; 17/3/1004; 0.0181 |
| 662/DP24/all/corner | 57 | 780–842; 56/0/1; 0.9825 [0.9412,1.0000] | 309–433; 1/0/56; 0.0175 [0.0000,0.0588] | 5–27; 7/5/45; 0.1667 | 300–412; 1/0/56; 0.0175 |
| 662/DP24/en/all | 512 | 757–837; 506/1/5; 0.9893 [0.9795,0.9971] | 308–497; 5/0/507; 0.0098 [0.0020,0.0195] | 7–33; 39/31/442; 0.1064 | 298–462; 4/0/508; 0.0078 |
| 662/DP24/en/corner | 29 | 757–839; 29/0/0; 1.0000 [1.0000,1.0000] | 309–480; 0/0/29; 0.0000 [0.0000,0.0000] | 7–32; 3/4/22; 0.1724 | 300–448; 0/0/29; 0.0000 |
| 662/DP24/fi/all | 512 | 781–842; 500/5/7; 0.9814 [0.9697,0.9912] | 301–423; 12/4/496; 0.0273 [0.0146,0.0410] | 5–26; 83/31/398; 0.1924 | 289–402; 13/3/496; 0.0283 |
| 662/DP24/fi/corner | 28 | 787–844; 27/0/1; 0.9643 [0.8788,1.0000] | 295–404; 1/0/27; 0.0357 [0.0000,0.1212] | 4–27; 4/1/23; 0.1607 | 285–390; 1/0/27; 0.0357 |
| 662/DP24_NULL/all/all | 1024 | 799–861; 685/37/302; 0.6870 [0.6621,0.7129] | 271–381; 325/16/683; 0.3252 [0.2974,0.3506] | 4–25; 273/105/646; 0.3179 | 264–362; 336/15/673; 0.3354 |
| 662/DP24_NULL/all/corner | 5 | 823–842; 5/0/0; 1.0000 [1.0000,1.0000] | 312–344; 0/0/5; 0.0000 [0.0000,0.0000] | 5–19; 2/1/2; 0.5000 | 303–325; 0/0/5; 0.0000 |
| 662/DP24_NULL/en/all | 512 | 792–854; 432/17/63; 0.8604 [0.8291,0.8877] | 283–392; 87/5/420; 0.1748 [0.1426,0.2080] | 5–26; 93/48/371; 0.2285 | 276–371; 92/5/415; 0.1846 |
| 662/DP24_NULL/en/corner | 1 | 823–823; 1/0/0; 1.0000 [1.0000,1.0000] | 337–337; 0/0/1; 0.0000 [0.0000,0.0000] | 13–13; 0/0/1; 0.0000 | 324–324; 0/0/1; 0.0000 |
| 662/DP24_NULL/fi/all | 512 | 815–864; 253/20/239; 0.5137 [0.4727,0.5576] | 268–352; 238/11/263; 0.4756 [0.4316,0.5186] | 4–22; 180/57/275; 0.4072 | 261–338; 244/10/258; 0.4863 |
| 662/DP24_NULL/fi/corner | 4 | 825–842; 4/0/0; 1.0000 [1.0000,1.0000] | 312–344; 0/0/4; 0.0000 [0.0000,0.0000] | 5–19; 2/1/1; 0.6250 | 303–325; 0/0/4; 0.0000 |
| 662/K0/all/all | 1024 | 708–860; 736/13/275; 0.7251 [0.6982,0.7520] | 277–517; 188/8/828; 0.1875 [0.1641,0.2109] | 6–41; 91/43/890; 0.1099 | 266–488; 224/7/793; 0.2222 |
| 662/K0/all/corner | 39 | 738–866; 18/2/19; 0.4872 [0.3333,0.6447] | 270–485; 12/0/27; 0.3077 [0.1628,0.4545] | 4–34; 2/1/36; 0.0641 | 258–454; 16/0/23; 0.4103 |
| 662/K0/en/all | 512 | 703–861; 381/5/126; 0.7490 [0.7129,0.7871] | 275–530; 84/3/425; 0.1670 [0.1338,0.1973] | 6–42; 44/20/448; 0.1055 | 265–491; 93/3/416; 0.1846 |
| 662/K0/en/corner | 23 | 738–866; 9/1/13; 0.4130 [0.2174,0.6190] | 270–485; 8/0/15; 0.3478 [0.1579,0.5500] | 8–31; 1/0/22; 0.0435 | 258–454; 10/0/13; 0.4348 |
| 662/K0/fi/all | 512 | 711–860; 355/8/149; 0.7012 [0.6611,0.7393] | 279–508; 104/5/403; 0.2080 [0.1748,0.2451] | 6–40; 47/23/442; 0.1143 | 268–479; 131/4/377; 0.2598 |
| 662/K0/fi/corner | 16 | 739–854; 9/1/6; 0.5938 [0.3333,0.8235] | 283–462; 4/0/12; 0.2500 [0.0625,0.5000] | 4–34; 1/1/14; 0.0938 | 274–428; 6/0/10; 0.3750 |

## Controls, authentication and closure

The hand fixture [0,1,0,1] / [0,1] gives T=4, D=2, C=3, X=2, one repeated type, within C=1 and cross C=2. Empty/unequal/singleton bodies, loops, reversed orientation, a forbidden boundary edge, unique and concentrated edges, and a shared edge without an internal duplicate were checked. Relabelling, whole-body reversal and body-order invariance pass. Dense 83×83 and independently structured literal dictionary routes agree on every role. [Controls](../results/ordered_digraph_coverage_screen_20261030/COUNTER_CONTROLS.json), [faults](../results/ordered_digraph_coverage_screen_20261030/FAULT_CONTROLS.json).

The actual 15,360-role consumer was rehearsed on tied, zero and strict-shift fixtures, unequal and empty corners, language reversal, missing parent, role swap and reversed storage. Faulty boundary insertion, undirected counting, summed body D, C-as-X, zero imputation and trial-only joins were detected. Independent placement and Markdown consumers matched exactly, as did all 2,000 paired-block bootstrap draws, with zero numerical tolerance. The 16-distinct-block pilot per cohort covered all nine books; 96 roles passed both counters, the third literal recount, 64 physical checks and 32 parent-null checks. Two-times projected completion plus the delivery reserve passed [the pilot gate](../results/ordered_digraph_coverage_screen_20261030/PILOT_GATE.json). The first census worker was voluntarily interrupted after a memory-retention issue was noticed; its incomplete rows are retained in ignored storage, and the complete streaming rerun is the only census used.

All 10,240 originals independently re-encrypt and decode under their supplied keys, and all 5,120 nulls pass parent histogram, protected-block, opening and no-double checks. Every packet's source/key hash, role, trial, language, book and body lengths were checked; 662 DP24 keys match their assigned prototype. Pinned input files and source/dependency closure are in [input pins](../results/ordered_digraph_coverage_screen_20261030/INPUT_PINS.json) and [dependency pins](../results/ordered_digraph_coverage_screen_20261030/DEPENDENCY_PINS.json). Sixteen balanced blocks in each cohort (96 roles) passed an independent interval-sweep passage discovery, separate literal floor/lag reduction, corner membership and third adjacency recount; exact IDs are in [validation](../results/ordered_digraph_coverage_screen_20261030/VALIDATION.json). Eight balanced blocks per cohort regenerated from the historical namespaces into empty owned storage and all 48 complete objects matched; [replay](../results/ordered_digraph_coverage_screen_20261030/REPLAY.json). These checks share the historical factory and independent discovery ancestry; they are reproducibility closure, not an independent new source replication.

All 36 reference tables and all 2,000 resample draws reconstruct from serialized sufficient rows through the separately structured consumer. The [reference seal](../results/ordered_digraph_coverage_screen_20261030/REFERENCE_SEAL.json) preceded an exclusive persisted [EYE_STARTED](../results/ordered_digraph_coverage_screen_20261030/EYE_STARTED.json) marker. One loader read `data/derived/messages.json` once, removed the first marker from each explicitly named c1 body and passed the in-memory bodies to both counters. No raw hash, raw array, second load or fitting occurred. A separate count-table reconstruction matches all target scalars, placements and draws, without raw access; [target rebuild](../results/ordered_digraph_coverage_screen_20261030/TARGET_REBUILD.json) and [decomposition](../results/ordered_digraph_coverage_screen_20261030/DECOMPOSITION_REBUILD.json).

The target's 662 DP24 full-scope D and C mid-quantiles are 0.9854 and 0.0186, respectively (n=1,024); the analogous 644 R_6_3 figures are 0.2178 and 0.6396 (n=4,096). The small DP24_NULL corner has only five groups. A tail position can reflect occupancy and duplicated edges, including shared openings, and does not establish a cipher-family exclusion or source cause.

## Reproduction

All new temporary, synthetic-packet, draw and replay data are ignored under this task's `generated/`; sizes and SHA-256 values are recorded in [bulk manifest](../results/ordered_digraph_coverage_screen_20261030/GENERATED_MANIFEST.json). Set `PYTHONDONTWRITEBYTECODE=1`, all numerical thread limits to 1, and invoke `/Users/vycdev/eyeloop/venv/bin/python`. Run the following from repository root, using fresh owned destinations for exclusive-output stages; the historical physical validators and source/key factories are shared dependencies. Never rerun the target loader after its marker exists.

```text
python results/ordered_digraph_coverage_screen_20261030/inventory714.py
python results/ordered_digraph_coverage_screen_20261030/instrument714.py
python results/ordered_digraph_coverage_screen_20261030/report_controls714.py
python results/ordered_digraph_coverage_screen_20261030/fault_controls714.py
python results/ordered_digraph_coverage_screen_20261030/pilot714.py
python results/ordered_digraph_coverage_screen_20261030/replay714.py
python results/ordered_digraph_coverage_screen_20261030/independent_controls714.py
python results/ordered_digraph_coverage_screen_20261030/pilot_report714.py
python results/ordered_digraph_coverage_screen_20261030/census714.py
python results/ordered_digraph_coverage_screen_20261030/audit_prepare714.py
node --single-threaded --v8-pool-size=1 /Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/discover646.cjs results/ordered_digraph_coverage_screen_20261030/generated/audit_input.json results/ordered_digraph_coverage_screen_20261030/generated/audit_discovery.json
python results/ordered_digraph_coverage_screen_20261030/audit714.py
python results/ordered_digraph_coverage_screen_20261030/dependencies714.py
python results/ordered_digraph_coverage_screen_20261030/reference714.py
python results/ordered_digraph_coverage_screen_20261030/reference_rebuild714.py
python results/ordered_digraph_coverage_screen_20261030/seal714.py
# target714.py was run exactly once after sealing; do not rerun it
python results/ordered_digraph_coverage_screen_20261030/place714.py
python results/ordered_digraph_coverage_screen_20261030/decomposition714.py
python results/ordered_digraph_coverage_screen_20261030/manifest714.py
```

`python` in this command list denotes the absolute interpreter above. The archived corpus and prototype pins were verified; their inventory was finalized after the first pilot rather than before every dependency read, a sequencing deviation from the requested pre-inventory. No Eye or private fixture was opened during that work. No unrelated process, game, save, login, external contact, system setting or power setting was touched.
