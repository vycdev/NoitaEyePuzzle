# Discriminator ceiling v2 — step 326

**Stage 1: NOISE. The frozen main is incomplete because the unchanged learners hit their iteration limits. Stage 4 was not run. No Eye input was opened or hashed, and no readable Eye plaintext appeared.** There is no Stage 4 scientific verdict.

## What the negative-control failure means

The predeclared all-block logistic null mean is **0.496167 at 32 groups** and **0.491528 at 64 groups**. Their 95th percentiles are **0.652441** and **0.600317**. Step 320’s exact AUC, 0.6357421875, lies inside the fresh 32-group central 95% interval **[0.341602, 0.710010]**, at the **92.5% empirical percentile**; upper-rank p is 0.097561. Both size means are below .55. Thus the owner’s frozen classification is **NOISE**, without ambiguity.

The observed 32-group null SD is 0.098558, compared with 0.073973 at 64 groups. The old .60 stop threshold rejects 5/40 fresh 32-group nulls. This empirical distribution explains why the old negative control could fail without a mean discrimination artefact; it does not establish a universal sampling law.

Factor means are 0.489819 with the source fixed and 0.468823 with the key fixed. Neither shows the declared mean excess, and **no driving artefact is identified**. Exact source/key hashes verify both splits. The 500 label-swap permutations have primary mean 0.506596, central 95% [0.330542, 0.689502], and old-score upper-rank p 0.083832. Every permutation reran the full nested selection pipeline.

|Fresh cohort|Block|Learner|N|Mean AUC|95th percentile|Central 95%|
|---|---|---|---|---|---|---|
|independent32|out|logistic|40|0.494336|0.646143|0.323120–0.659497|
|independent32|out|knn|40|0.496472|0.615063|0.358850–0.630554|
|independent32|all|logistic|40|0.496167|0.652441|0.341602–0.710010|
|independent32|all|knn|40|0.476843|0.607080|0.302039–0.619592|
|independent64|out|logistic|40|0.495544|0.609937|0.343951–0.616931|
|independent64|out|knn|40|0.497455|0.581659|0.429990–0.584613|
|independent64|all|logistic|40|0.491528|0.600317|0.335870–0.614404|
|independent64|all|knn|40|0.498642|0.577197|0.426041–0.580548|
|same_source32|out|logistic|40|0.495825|0.628955|0.314404–0.630200|
|same_source32|out|knn|40|0.504163|0.615991|0.412402–0.658704|
|same_source32|all|logistic|40|0.489819|0.614355|0.315015–0.616406|
|same_source32|all|knn|40|0.494751|0.616577|0.377405–0.661792|
|same_key32|out|logistic|40|0.473218|0.561816|0.333960–0.586084|
|same_key32|out|knn|40|0.482446|0.601343|0.376965–0.616138|
|same_key32|all|logistic|40|0.468823|0.557813|0.353003–0.563135|
|same_key32|all|knn|40|0.484155|0.558154|0.396948–0.578003|

## Replay, v2 freeze and rehearsal

All 20 step 320 pilot AUCs reproduce exactly under namespace 320000000, including .6357421875. The regenerated 7,270,258-byte packet stream is byte-identical. The feature seal, 189 features (P54/T58/S50/C27), feature functions, learners, grids, arm recipes and original worker are unchanged. The copied common clock helper changes only the cap from 14400 to 12600 seconds. INPUT_CLOSURE pins all declared dependencies, including step 320’s formerly unclosed lazy dependency, before fresh null generation.

The NOISE rule passes: 64-group mean ≤ .55, 95th percentile ≤ .65, and positive-control AUC 1.000000 ≥ .90. PROTOCOL_V2 was sealed before main generation. Persistent-pair inference requires primary out-of-card logistic AUC above the size-matched null’s 99th percentile plus empirical upper-rank p with Holm correction over six pairs at .05. The planned null count is 127 so minimum p=1/128 can resolve that correction. No generation factor was changed.

The full serialized four-group rehearsal passed all verdict branches, exclusive second-read rejection and nine omissions. Its initial balanced four-group fixture populated only two fixed folds, exposing an empty-fold kNN indexing error. That failed fixture is retained. Four English training groups populate all four frozen folds; the successful test dummy remains balanced. This changes the dummy only.

## Frozen-main execution blocker

The 128 balanced training groups were generated and physically verified, with all nine omission feature arrays. The original controller aborts at K0/LF4’s S-only ablation, penalty .01, fold 0: 300 iterations and max gradient .007218462, above its .001 acceptance threshold. A training-only error-handling continuation attempted every pair-model cell without changing any learner, grid, tolerance or iteration limit. It preserved **237/264 converged fits and 27 explicit failures**. Its successful dummy model weights and CV results match the original exactly. No failed iterate or shortened parameter grid was accepted.

Required failures include TB3/TB3-S90 out/all logistic and K0/K0-independent out logistic. Multinomial fitting then fails at out-of-card penalty .01, fold 0: **400 iterations, max gradient 0.202167471**. The separate size-matched null fails in replicate 0, out logistic penalty .01, fold 1: **300 iterations, max gradient 0.001530388**. There are **0/127 completed size-matched null replicates**, below the required minimum 40. The 64-group Stage 1 nested-CV null cannot replace a 128-training/64-test held-out null.

The precise blocker is the owner’s requirement to keep step 320’s code/learners unchanged, with only the null-calibration redesign allowed. Increasing the caps, changing optimizer/tolerances, accepting rejected iterates, removing failed grid points, or substituting a different learner would change the frozen pipeline. This is a rule-constrained numerical failure, not missing public input, insufficient implementation effort, statistical evidence against a cipher family, or a time-limit stop.

## Partial held-out endpoints

To finish estimable work, all converged prespecified models and every failure status were sealed before generating the fixed 64-group test packet. This explicitly relaxes the continuation’s conservative test-generation stop for **partial reporting only**; it does not relax scientific success or Eye access. No model, feature, source, hyperparameter choice or namespace was changed. Every converged model receives its held-out AUC, and failed cells remain unavailable. No models were selected on test results.

|Persistent pair|Block|Primary AUC|Group-bootstrap 95%|Null-rank p|SEPARABLE|
|---|---|---|---|---|---|
|K0/LF4|out|0.944824|0.906488–0.976080|UNAVAILABLE|NOT ESTIMABLE|
|K0/LF4|all|0.950439|0.915527–0.979248|UNAVAILABLE|NOT ESTIMABLE|
|K0/LF3|out|0.901855|0.856201–0.943848|UNAVAILABLE|NOT ESTIMABLE|
|K0/LF3|all|0.913330|0.870117–0.953369|UNAVAILABLE|NOT ESTIMABLE|
|K0/TB3|out|0.928467|0.877197–0.968506|UNAVAILABLE|NOT ESTIMABLE|
|K0/TB3|all|0.932129|0.883533–0.970709|UNAVAILABLE|NOT ESTIMABLE|
|LF4/LF3|out|0.628662|0.560779–0.698248|UNAVAILABLE|NOT ESTIMABLE|
|LF4/LF3|all|0.637207|0.569330–0.705078|UNAVAILABLE|NOT ESTIMABLE|
|LF4/TB3|out|0.885010|0.834460–0.930664|UNAVAILABLE|NOT ESTIMABLE|
|LF4/TB3|all|0.932617|0.891595–0.966064|UNAVAILABLE|NOT ESTIMABLE|
|LF3/TB3|out|0.864502|0.806390–0.917249|UNAVAILABLE|NOT ESTIMABLE|
|LF3/TB3|all|0.892578|0.843994–0.935565|UNAVAILABLE|NOT ESTIMABLE|

Intervals use 2000 matched-group bootstrap draws, stratified by language, seed 326500000. Main namespaces remain 326100000/326200000. All 237 estimable model AUCs have independent midrank verification. Their confidence intervals are descriptive marginal intervals under the frozen synthetic prior; they cannot replace missing null calibration.

|Pair|P|T|S|C|minus P|minus T|minus S|minus C|
|---|---|---|---|---|---|---|---|---|
|K0/LF4|0.952393|0.888672|FAILED (frozen optimizer)|0.960693|0.944824|0.965088|0.943604|0.944824|
|K0/LF3|0.894043|0.797363|FAILED (frozen optimizer)|0.888916|0.890625|0.905518|0.901367|0.901855|
|K0/TB3|0.953369|0.816895|FAILED (frozen optimizer)|0.965332|0.916748|0.956299|0.929443|0.928467|
|LF4/LF3|0.688721|0.536377|FAILED (frozen optimizer)|0.649902|FAILED (frozen optimizer)|FAILED (frozen optimizer)|FAILED (frozen optimizer)|0.628662|
|LF4/TB3|0.927734|0.769775|FAILED (frozen optimizer)|0.923096|0.895996|0.927979|0.930420|0.885010|
|LF3/TB3|0.904785|0.709717|FAILED (frozen optimizer)|0.905762|0.865234|0.903320|0.883789|0.864502|

All other pair/learner tables and failure statuses are in MAIN.json and TRAINING_FAILURES.json. Seven-arm calibrated probabilities and reliability are **unavailable** because the frozen multinomial selection cannot complete. Per-arm training Mahalanobis models and sealed-test reference summaries, using the unchanged .5 empirical + .5 identity shrinkage, are in MAIN.json; these are synthetic references, not Eye typicality.

|Arm|Out reference mean distance|Out ref 5th percentile|Out ref median|Out ref 95th percentile|
|---|---|---|---|---|
|K0|145.209031|71.604873|112.425813|378.136999|
|LF4|152.857234|65.140890|111.105051|314.520006|
|LF3|166.789645|72.539258|130.777245|367.464753|
|TB3|181.305469|65.749769|116.393173|435.967748|
|FA16|699.879785|58.426693|98.818093|494.300241|
|SR12|167.173194|68.724996|117.856063|309.003961|
|TB3-S90|166.729620|67.292331|112.769929|517.242401|

## Eye stage and scope

FINAL_SEAL.json is explicitly a **NOT_SEALED** status receipt and EYE_READ.json is explicitly **NOT_READ**, with zero input reads and no input hash. No complete final model exists; the single Eye read, probabilities, typicality ranks, omission spreads and all four Stage 4 scientific verdicts are **NOT RUN**. The frozen main cannot authorize them. Published all-nine lengths/openings and prior summaries were already known; no new Eye data was accessed.

The puzzle remains unsolved. No cipher SIGNAL, Tier 2 promotion, decoder, plaintext recovery or recovery-gate credit is claimed. These finite classifiers and nine-book/source/key mixture cannot bound arbitrary discriminators or prove an information-theoretic ceiling. Any solver repair must be validated on fresh cohorts; the exposed partial test set must not become a fresh validation set.

Independent physical checks cover 15,072 packets and 15,478,944 characters. Canonical card counters and detector spot checks run in every extraction. The feature/learner bytes and historical step 320 receipts stay unchanged. One serial worker and numerical pools 1 were used; the launcher records inherited below-normal priority 10. Additional nice+10 was sandbox-denied. No installation or network fetch occurred.

Start 2026-10-29T21:37:17+00:00; research/report checkpoint 2026-10-29T22:30:58.216534+00:00, charged 3221.217 seconds of the 12600-second cap. Charge is max UTC/monotonic elapsed; legacy replay lines retain step 320 stage names and map to step 326 Stage 0. No sleep or power/event logs were inspected.

All task/temp/cache writes are repository-local. No private fixture, scratch content, historical Eye answer, game/save/login, external post/contact, unrelated-process intervention, persistent setting change, or prohibited running-step path was accessed. Shared IDEAS/README/AGENTS/map paths were not edited. Generated synthetic streams, models and logs are ignored and manifested after all helper processes stop.

NEXT: Benchmark a convergence-safe implementation of the same logistic objectives on fresh 128-group synthetic cohorts before a new sealed main.
