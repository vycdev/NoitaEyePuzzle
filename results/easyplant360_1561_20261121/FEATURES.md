# EASYPLANT360 feature freeze

Step 1561. The historical outcomes were already open. These definitions are frozen before launching the new 1558 background-only searches. The tests use one record per plant, 4 each from 1544, 1554 and 1558. The 1547 cohorts supply inventory and replay checks. A 1558 power stop leaves only completed 1558 searches in the comparison. No unknown result is imputed.

## Ciphertext features

Positions are zero-based within the nine bodies after the first glyph of each message. All class counts include singletons. Pair counts are the sum of s(s−1)/2 over class sizes s.

- **Fixed S3 free classes.** Join the measured shared openings, the step 1279 fixed S3 background, and the 18 fixed window alignments except at the two cells from the selected step 1279 branch. Count components across 1,027 positions. This is the exact fact 46 calculation. It gives 651 under the shared coordinate contract, including for every practice ciphertext by construction. Drop it from the rank tests and percentile screen.
- **Blind selected free classes.** Use the fact 46 branch-selection procedure with the step 1310 detector and minimum physical-cell repair. Score every listed minimum repair by fewest connected components after adding retained window ties to the fixed background, then by most distinct retained direct pairs, then by most retained window offsets, then by lexicographic edit coordinates. Measure the selected component count. This version lets the ciphertext change the detected windows and repairs.
- **Same-glyph returns.** For body j, let cⱼ be its longest shared ciphertext prefix with an earlier body, or zero. Count equal ciphertext glyphs at (j,t) and (j,t+d) for d=4,7,…,40 and max(0,cⱼ−d)≤t<len(j)−d. This is fact 61, with no inference about move counts.
- **Untrimmed blind-core pairs and classes.** Intersect the closed equality partitions over up to the first 5,000 enumerated minimum repairs from the step 1310 ciphertext-only detector/repair pipeline. Each branch retains the fixed background and window pairs whose endpoints avoid its edits. Record pair count and class count separately.
- **Trimmed blind-core pairs and classes.** Before closing each branch, discard a direct window pair if the minimum zero-based distance to a window end across any of its supports is ≤4, as in 1554. Then intersect and count as above.
- **Glyph-frequency flatness.** Use normalized Simpson diversity, (1−Σᵍ(cᵍ/1027)²)/(1−1/n), for n=29 or 83 possible glyphs and counts c over all nine full bodies. Include unseen glyphs at count zero. Higher values mean flatter frequencies.

Run each blind repair in a reaped child. Use a 5,000-repair cap and an awake timeout. Clearly mark listed-only cores when enumeration caps. If the repair minimum is unresolved, leave its features missing, report coverage, and withhold an Eye fact from that feature if fewer than 40 controls are measured at 83 cards.

## Prefix and planted-key features

- **Copy coverage of prefix.** Fraction of the 360 supplied positions that participate in at least one of the 18 nominal copy-window pairs retained by the plant's selected source branch. Use the fixed step 1279 punctures where the generator uses them.
- **Propagated letters.** Number of unsupplied positions in trimmed blind-core classes bearing exactly one distinct supplied prefix letter. A class with inconsistent supplied letters contributes zero. This is the step 1554 implication count and is diagnostic even when a blind tie is wrong.
- **Prefix letter variety and entropy.** Count distinct letter codes among all 360 supplied positions, and compute −Σₗpₗlog₂pₗ with pₗ=countₗ/360, including the space code.
- **Language.** English=0 and Finnish=1.
- **Planted moves.** Across all 27 rows, count permutations with 0, 3 and 4 moved sites separately. They correspond to identity, 3-cycle and double swap under the legal move rule and sum to 27.
- **Legal prefix keys.** Count distinct legal (reset deck, 27 move rows) assignments for all nine supplied prefixes using the prefix-only formula and exact blocking over the key variables. Cap at 32 or 15 awake seconds per plant, whichever comes first. Report a lower bound or missing value for incomplete counts and skip the feature as a predictor unless every cohort plant has an exact count. This is the first feature to drop for time.

Record observed constants and omit them from rank tests.

## Analysis and Eye comparison

- Analyse certificate present versus absent under the cap, then C1 read (≥1,007 correct, exact legal replay) versus unread only among certificate holders. Separate wrong picks and abstentions. Use Spearman rho with averaged ties and the exact two-sided fraction of all fixed-size binary label assignments with |rho| at least as large. Report sample sizes, the minimum attainable p and critical effect for each label split. Require |rho|>0.60 and exact p≤.05 for a candidate separator. Report Holm-adjusted p values within each outcome as a check on the feature menu.
- Leave out each cohort in turn. Fit the sign of training rho and choose the cut maximizing training balanced accuracy, over midpoints of adjacent observed feature values plus all-positive and all-negative cuts. Resolve ties by choosing the middle optimal cut in sorted order (lower middle if even). Report held-out accuracy, baseline majority accuracy, and balanced accuracy where both outcomes occur. With one training outcome or a constant feature, the fold is unevaluable.
- Use 40 paired source/branch draws at each size. Cycle the 12 opened works from 1544, 1554 and 1558 in ascending step order and en0, en1, fi1, fi0 within each step, for the first 36 draws. Use 1544 EN0, EN1, FI1 and FI0 for draws 36–39. Use the 1558 P projection and uniformly select among the existing 940 S3 minimum branches. For zero-based draw i use text seed 15610100000+i, key seed 15610200000+i, and branch seed 15610300000+i. Use L1249 with floor readers floor(n·x/27), x=0,…,26, for both sizes, after an independent 83-card round trip. Fact 61's pure-advance derivation used 3x readers. Here the same statistic is an empirical comparison for floor readers.
- Compute percentile as 100·(# below + half # equal)/m. Use linearly interpolated 2.5th and 97.5th percentiles and a strict outside test. Only the 83-card result can admit a new Eye fact. Report the 29-card controls alongside it. Intervals are marginal and conditional on the opened works and generator. Do not infer an Eye key, text, or probability of a read. For a qualifying ciphertext separator, give the direction of the full-sample threshold as a hint only.
