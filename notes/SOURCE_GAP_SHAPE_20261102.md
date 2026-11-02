# Source and message-free walk gap shape — step872, lane3

No readable unknown text appeared or was sought. The fixed I_ARC source study gives **SOURCE_CANNOT**, and the separately scored message-free walk gives **WALK_MISSES**. These are conditional synthetic menu results, not a cipher exclusion or a recovered message.

Start **2026-11-02T01:21:13Z**; elapsed UTC is charged as awake time under the owner’s never-sleeps contract. The hard cap is 10,800 seconds, with at most two numerical workers. All new files belong to this task; the shared ledger, map, README and AGENTS.md are unchanged. Only the four permitted committed Eye receipts supply Eye values. Public books are read from the lane1 cache without writing there. No raw Eye input read/hash, fitted Eye key, private fixture, recovery-gate credit, external post, installation or system/process intervention occurred. The 98% plus proven-equivalence recovery gate is unchanged.

## What iid real text breaks

For a fixed text every card-location map remains a bijection. An independently selected uniform card therefore keeps a uniform position marginal. The failed iid step is the **uniform product distribution of the two reader indices conditional on transport**. Independence alone is insufficient without those uniform marginals. Correlated text also changes transport frequencies, but the bank-visit lower bound holds path by path, so it survives that change.

Let P pull a final slot back to its starting slot, R be the actual FIFO reader index, and h(P) count bank-site pairs connected by P. The exact quantity is E[1{P(B[R_future])=B[R_now]}]; the iid replacement is E[h(P)]/A². We measure C=(2G2+G3)−(2Σh2+Σh3)/A². This signed alignment correction includes reader marginal bias; it is not a Pearson correlation coefficient. See the exact [derivation](../results/source_gap_shape_20261102/THEORY.md).

|Alphabet|iid lower bound|Correction needed even at lower bound|Measured correction ± SE|Actual source-path benchmark|Correction needed at that benchmark|
|---|---:|---:|---:|---:|---:|
|27|34.293553|−3.293553|+0.270898 ± 1.376846|46.104102|-15.104102|
|30|41.111111|−10.111111|+1.622040 ± 1.222950|45.737335|-14.737335|

Reaching 31 requires at least a 0.003294/.010111 weighted probability reduction, or 9.604%/24.595% of the A27/A30 lower bounds. The measured correction has the opposite sign. The 256 fresh SB3L packets are 128 EN / 128 FI on eight fixed keys; every encoded return count agrees with a separate direct slot-transport count. The exact finite-reset 869 kernel is also evaluated on those keys, including startup; [STAGE1](../results/source_gap_shape_20261102/STAGE1.json) and [iid/transport/alignment split](../results/source_gap_shape_20261102/STAGE1_IID_SUPPLEMENT.json) retain the numbers. The transport/alignment decomposition applies to gaps 2/3; gap 4 exceeds FIFO3 and its extra uniform-reader benchmark also contains intrinsic iid reader/transport dependence, as clarified in [GAP4_SCOPE](../results/source_gap_shape_20261102/STAGE1_GAP4_SCOPE.json). These standard errors condition on the chosen fixed keys/books, rather than proving a universal source bound.

## Sources, language cost and selection

C2 adds a factor 1−rho to within-word lag 2 letter matches and an optional factor 2 to within-word lag 4 matches in the existing 32-sweep SB3L Gibbs score. A space anywhere in the interval exempts the factor. The supplied copy classes, fork inequalities and no24 clauses stay intact, so accepted copied phrases are identical at every placement. Whole texts are sampled before encoding; the machine is held fixed within each paired comparison. This is the inherited public order 3 language prior, not a claim of equilibrated Gibbs sampling or fully coherent human prose.

NO_TEXT uses both complete-packet failures and the predeclared counterfactual language-model literal-admission rejection threshold 2%. The latter is a per-letter conditional rejection estimate, not a whole-phrase failure probability. No strength crosses either threshold. Language cost is the paired increase in public-model cross entropy, bits/character; it is not an exact KL divergence or a proof of readability. Fresh synthetic samples rotate the same public book editions as 759; the editions themselves are not held out.

|Natural language|Books / characters|lag 2 all / within-word conditional|lag 4 all / within-word conditional|
|---|---|---|---|
|en|3 / 2430156|0.030487 / 0.031060|0.085275 / 0.055759|
|fi|6 / 3684765|0.040065 / 0.058607|0.061470 / 0.069056|

All strengths below have 128 paired pilot trials; each alphabet has 64. Unselected strengths retain pilot evidence only.

|rho / four-back factor|EN cost ± SE|FI cost ± SE|EN W|FI W|Max language admission rejection|
|---|---:|---:|---:|---:|---:|
|0.5 / 1|-0.003562 ± 0.009738|+0.012877 ± 0.011075|48.859|49.125|1.3091%|
|0.5 / 2|+0.006585 ± 0.010498|+0.027055 ± 0.010432|45.609|50.922|1.3011%|
|0.9 / 1|+0.004069 ± 0.011723|+0.028342 ± 0.012068|46.562|49.562|0.9974%|
|0.9 / 2|+0.018985 ± 0.011458|+0.033745 ± 0.011995|44.594|49.266|0.9593%|
|1 / 1|-0.012392 ± 0.012998|+0.041152 ± 0.013449|48.922|49.328|0.7314%|
|1 / 2|-0.005662 ± 0.012809|+0.055846 ± 0.013771|45.531|50.703|0.7481%|

Selected **rho=.9, four-back factor 2**; its main language cost is **+0.008115 ± 0.003094 bits/character**. Selection minimizes declared squared distance to the box, not W alone. The selected walk is **degree 4 / 80 accepted edge switches**, versus the same degree after 2,000 switches. The six C2 strengths and six walk dials were declared before development draws. Pilot draw IDs never enter main. Whole-rule plug-in power at 1,024 trials is 0.988281 for SOURCE_CANNOT and 1.000000 for WALK_MISSES; 256 Monte Carlo replicates resample complete paired pilot vectors and alphabet strata, including stage1 correlation uncertainty. This is design power at measured rates, not a guaranteed lower confidence bound. [Selection](../results/source_gap_shape_20261102/SELECTION.json), [power](../results/source_gap_shape_20261102/POWER.json), [language receipts](../results/source_gap_shape_20261102/LANGUAGE_SUMMARY.json).

## Main results

Each selected original and anchor has 1,024 fresh paired trials; each text cell is 512 EN / 512 FI. Each selected I_ARC/walk own null has 512 trials. Texts use identical keys across C2/SB3L; the walk/reference share charts and prefix generation. No-source walk language splits are not applicable.

|Cell|n|gaps2,3,4|W=2gap2+gap3|region|region and LATE5|
|---|---:|---|---:|---:|---:|
|C3_I_ARC|1024|19.0791, 9.0254, 13.9404|47.1836|7/1024|3/1024|
|C3_I_ARC_NULL|512|15.8770, 10.6816, 13.0918|42.4355|5/512|0/512|
|C3_K0P|1024|9.2793, 9.7373, 10.9707|28.2959|46/1024|0/1024|
|SB3L_I_ARC|1024|18.6123, 8.6094, 13.5156|45.8340|15/1024|5/1024|
|SB3L_K0P|1024|8.8125, 9.9932, 10.5518|27.6182|48/1024|0/1024|
|S2|1024|2.1152, 15.6260, 10.8633|19.8564|23/1024|0/1024|
|S2_NULL|512|8.3984, 13.7559, 12.0371|30.5527|28/512|0/512|
|S2_REF|1024|2.1387, 9.9824, 9.4023|14.2598|25/1024|0/1024|

Eye receipt: gaps 5/9/26, W19; fixed region2..8 /3..15 /18..34. Internal C3 denotes the selected C2 strength, and internal S2 denotes the selected walk dial; S2 as a statistic is the post-fork first 32-clock agreement count.

|Cell|S2 median|bins median|E8 median|Omega mean / two-sided placement|R/J/M/largest medians|passages / raw closures means|CMm / CMm5 / CM5F / LATE4 / LATE5|
|---|---:|---|---:|---|---|---|---|
|C3_I_ARC|76.0|[4.0, 13.0, 21.0, 33.0, 17.0]|0.254545|0.400264 / 0.611328|382.0/114.0/11.0/5.0|15.620 / 42.982|131/56/12/524/306|
|C3_I_ARC_NULL|21.0|[1.0, 1.0, 4.0, 11.0, 15.0]|0.172414|0.427057 / 0.710938|395.0/118.0/11.0/7.0|18.482 / 81.932|0/0/0/2/0|
|C3_K0P|71.0|[14.0, 15.0, 17.5, 21.0, 17.0]|0.440422|0.443321 / 0.928711|412.0/114.0/13.0/12.0|18.810 / 59.626|1/0/0/167/3|
|SB3L_I_ARC|75.5|[4.0, 13.0, 22.0, 33.0, 17.0]|0.252874|0.401049 / 0.601562|374.0/114.0/11.0/5.0|15.087 / 39.465|114/39/9/516/310|
|SB3L_K0P|70.0|[14.0, 15.0, 17.0, 21.0, 18.0]|0.430902|0.450113 / 0.969727|413.0/114.0/13.0/12.0|18.935 / 61.109|0/0/0/156/1|
|S2|13.0|[0.0, 1.0, 3.0, 7.0, 14.0]|0.166667|0.512893 / 0.528320|374.0/106.0/10.0/22.0|18.934 / 118.426|0/0/0/0/0|
|S2_NULL|13.0|[0.0, 1.0, 3.0, 7.0, 14.0]|0.176471|0.474456 / 0.804688|384.5/109.0/11.0/22.0|21.299 / 151.164|0/0/0/0/0|
|S2_REF|13.0|[0.0, 1.0, 2.0, 7.0, 14.0]|0.173913|0.493137 / 0.704102|368.5/106.0/10.0/19.0|17.691 / 89.770|0/0/0/0/0|

Counts in the final event column use the cell denominator shown above. Complete gaps 2..12, all means/medians, exact event intervals, Omega placement, occupancy and language splits are in [MAIN_C](../results/source_gap_shape_20261102/MAIN_C.json), [MAIN_S](../results/source_gap_shape_20261102/MAIN_S.json), and [FINAL_VERDICT](../results/source_gap_shape_20261102/FINAL_VERDICT.json). Closures are exact counts without a 69 or 100,000 count ceiling; raw/merged traversal counts the inherited simple-body-cycle lengths 2..8, with no truncation of the number of occurrences.

|Comparison|CMm5 wins:losses / exact p|LATE5 wins:losses / exact p|gap2-lower p|gap4-higher p|
|---|---|---|---:|---:|
|C3_I_ARC:C3_I_ARC_NULL|28:0 / 3.72529e-09|155:0 / 2.18953e-47|1|2.93152e-05|
|C3_I_ARC:SB3L_I_ARC|54:37 / 0.0464735|203:207 / 0.597501|0.97993|0.138102|
|C3_K0P:SB3L_K0P|0:0 / 1|3:1 / 0.3125|0.847942|0.182707|
|S2:S2_NULL|0:0 / 1|0:0 / 1|7.45834e-155|1|
|S2:S2_REF|0:0 / 1|0:0 / 1|0.260778|1.39985e-06|

All p values above are predeclared one-sided paired exact sign/McNemar tails, with null pairs restricted to their 512 matched parents; they are synthetic comparison tests, not fresh Eye p values. Every own null uses 759’s feasible shared block permutation plus residual-position shuffle, preserving each body histogram, exact openings/forks, detected isomorphs and no doubles. Parent identities are checked in the real reducer.

|Text cell / language|gaps2,3,4|W|CMm5|LATE5|
|---|---|---:|---:|---:|
|C3_I_ARC/en|18.195, 9.641, 13.752|46.031|24/512|135/512|
|C3_I_ARC/fi|19.963, 8.410, 14.129|48.336|32/512|171/512|
|C3_I_ARC_NULL/en|15.734, 11.109, 13.266|42.578|0/256|0/256|
|C3_I_ARC_NULL/fi|16.020, 10.254, 12.918|42.293|0/256|0/256|
|C3_K0P/en|9.838, 10.537, 11.295|30.213|0/512|1/512|
|C3_K0P/fi|8.721, 8.938, 10.646|26.379|0/512|2/512|
|SB3L_I_ARC/en|18.133, 9.410, 13.189|45.676|19/512|155/512|
|SB3L_I_ARC/fi|19.092, 7.809, 13.842|45.992|20/512|155/512|
|SB3L_K0P/en|9.596, 10.215, 11.229|29.406|0/512|0/512|
|SB3L_K0P/fi|8.029, 9.771, 9.875|25.830|0/512|1/512|

The report-only W = 19 placement in fresh I_ARC is {"all":{"equal":4,"less":20,"mid_percentile":2.1484375,"n":1024,"post_hoc":true},"en":{"equal":2,"less":11,"mid_percentile":2.34375,"n":512,"post_hoc":true},"fi":{"equal":2,"less":9,"mid_percentile":1.953125,"n":512,"post_hoc":true}}. **W was chosen after seeing the Eye**; these empirical percentiles are descriptive, not independent evidence or a model-exclusion p value.

## Walk conditioning and scope

This generator carries no plaintext and is not a cipher. Its graph has 83 vertices and is regular, connected and nonbipartite; the initialized circulant is enriched in squares, then degree-preserving switches dilute that structure. The supplied passage quotient and independent body charts are inputs, not predictions. Non-backtracking and 1% restart flags are enforced on the abstract paths, with separately colored openings. The completed sampler is randomized constrained completion, not an unbiased Markov bridge or equilibrium sampler.

The quotient contains a required triangle. Two interrupted development pilots exposed graph incompatibility; they are excluded and preserved. The repair seeds that triangle into a random graph triangle/orientation and rejects/redraws incompatible graphs. Thus the reference is conditional on supporting the supplied quotient. All final rehearsal/controls/pilot rows are fresh after the repair. {"S2":{"attempts":1024,"mean_restart_fraction":0.010021694320032574,"mean_squares":11.4462890625,"n":1024,"rejected_codes":{}},"S2_REF":{"attempts":1034,"mean_restart_fraction":0.010040780232084691,"mean_squares":10.34765625,"n":1024,"rejected_codes":{"-6":10}}}. [Repair record](../results/source_gap_shape_20261102/REPAIRS.json).

Flat occupancy uses the frozen descriptive max/min ratio≤1.25 and nominal multinomial chi-square p≥.002 after ordered opening cuts. Copy correlations mean this nominal p is a benchmark, not an exact independent-position test; no authenticated Eye occupancy target is available from the permitted receipts. The walk misses independently on gaps and median S2, regardless of that benchmark.

**SOURCE_CANNOT** is earned only for the declared source menu and supplied map/site prior in the studied FIFO3 I_ARC machine. Every non-NO_TEXT strength has pilot mean W>31 on both alphabets, and the selected strength is confirmed in main. It is not a theorem excluding arbitrary correlated text or other FIFO depths. The inherited iid lower bound applies to FIFO ≥3; FIFO 0..2 remain open, including the separately reported K0P anchor. **WALK_MISSES** moves no walk score. Planner review alone may apply the prescribed SOURCE_CANNOT Context −1 / Unknown +1; no shared score was edited. All claims remain conditional on map/sites being plaintext equalities.

## Controls, recount and time

Before the final main, six functional faults reached FAILED_CONTROL through real observation, reduction, finalization and report generation: wrong source lag, FIFO depth off by one, gap counter off by one, wrong-machine null, capped closures, and region changes after the pilot. The known source-correlation control is physically realized by FIFO3 reset windows and recovered by the direct source-conditioned measure; all 304 final rehearsal rows pass the independent decoder/observer path. The merged 4,864-row pilot report also replays its failed-control branch. [Controls](../results/source_gap_shape_20261102/CONTROLS.json), [final path](../results/source_gap_shape_20261102/FINAL_PATH_CONTROL.json).

At close, the separate inverse-location decoder, maximal-window detector, BFS and uncapped cycle traversal recount 16 balanced blocks per cell and every fresh CMm5 corner; all eight-packet rehearsal cells are recounted in full. Walk chart inversion independently verifies graph degree, connectivity, nonbipartiteness, edge legality, restart and no-reversal constraints. The source transport correction is also checked. The verdict is rebuilt from serialized rows with identical output, and all scientific pre-main pins remain intact. [Text recount](../results/source_gap_shape_20261102/RECOUNT_C.json), [walk recount](../results/source_gap_shape_20261102/RECOUNT_S.json), [rebuild](../results/source_gap_shape_20261102/EMPTY_REBUILD.json).

Clocks and stage checkpoints are retained in [CLOCK](../results/source_gap_shape_20261102/CLOCK.jsonl); both main timings and the total charged awake time are in [DELIVERY_CHECKS](../results/source_gap_shape_20261102/DELIVERY_CHECKS.json). Every interrupted run is charged to the same cap. Bulk, temporary files, caches, failed cohorts and libraries stay in ignored generated storage with a committed hash/size manifest; no helper is left running.

## Post hoc choices and unbuilt follow-ups

The Eye gap targets, box, W statistic, copied geometry, tie-site assumptions, C2/S2 mechanisms and all late/corner gates were exposed/post hoc. Pilot selection of strength/dial is explicitly adaptive within the declared menus. The graph-compatibility repair used development data and required fresh walk draws. The final main rules, nulls, settings and code were pinned before main, without stage sealing commits. No main result changed a threshold or selected another setting.

1. Derive an exact or rigorous expected-S2/median ceiling for independent body charts on this supplied quotient, before another message-free graph search. This is the best next task.
2. Build a nonbipartite square-rich graph prior that suppresses triangles, with an explicitly declared restart across the quotient’s forced triangle, and test it on fresh synthetic controls.
3. Measure source-conditioned transport with verbatim held-out public phrase admission, rather than a Gibbs character prior, retaining the same copy/inequality/no24 obligations.

All three are unbuilt follow-ups; none starts here.
