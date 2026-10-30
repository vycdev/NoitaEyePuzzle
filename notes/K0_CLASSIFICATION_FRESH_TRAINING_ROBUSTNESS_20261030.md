# K0 classification: fresh-training robustness — step384

No readable Eye plaintext appeared. This is synthetic family classification using 346’s already saved full feature vector, with no raw Eye input read, hash, feature recomputation, key fit or recovery-gate credit.

Completed 3/3 main cohorts; 3/3 favour K0 under the unchanged conditional verdict. K0 out probability 0.978514740–0.995632112, all probability 0.962480180–0.991045957; out typicality 0.069230769–0.130769231, all typicality 0.007692308–0.069230769. No majority vote replaces 346’s result or changes any mixture weight.

|Cohort|Frozen conditional verdict|K0 out p|K0 all p|K0 ratio|LF pooled|K0 out typicality|K0 all typicality|
|---|---|---|---|---|---|---|---|
|c0|SEPARABLE-FAVOURS K0|0.978514740|0.962480180|39.596196082|False|0.069230769|0.069230769|
|c1|SEPARABLE-FAVOURS K0|0.995632112|0.991045957|169.984575147|False|0.069230769|0.007692308|
|c2|SEPARABLE-FAVOURS K0|0.989187505|0.978575971|78.305658388|False|0.130769231|0.007692308|

## Frozen scope and controls

The pinned completed lane2 PROTOCOL_V3 and referenced V2 preserve 189 features (P54/T58/S50/C27), seven arms plus K0-independent control, all ten feature sets, logistic and unchanged rank-kNN companions, five penalties, four kNN neighbours, four language-stratified grouped folds, train-only standardization, summed loss, slope ridge, OOF temperature calibration, .5 covariance shrinkage and verdict precedence. Only the prescribed source/key group selectors and bootstrap namespaces change. The independent-arm +9000000 offset, EDIT_NAMESPACE271000000, internal factory seeds and every source rejection rule are retained by byte-identical owned worker code and pinned completed factories.

Old saved-vector replay: probability/distance differences 0.0/0.0; independent arithmetic maximum probability difference 2.22044604925e-16, distance difference 8.18545231596e-12, identical ranks/verdict. No old model supplies a new training fit.

Prepilot fixtures cover all four verdict branches, pooled/unpooled LF, exact equal-distance midranks, canonicalization of reordered features, rejection of missing/nonfinite/duplicate feature keys and missing/duplicate group-arm IDs. Actual serialized exporter/model/reload/table/final-prose products reconstruct in empty directories. Artificial K0/FA16 shifts give AUC 1 and identical-law paired labels give AUC .5 on out/all. These are instrument sensitivity checks, not power against small physical differences. The first one-feature artificial shift failed its sensitivity assertion; it was revised to a deliberately large all-feature shift before freeze and before any scientific draws. No scientific tuning followed.

## Excluded pilot and runtime gate

Pilot original complete cohort: 322.906s; full empty-directory regeneration: 323.796s. Budget required 5680.211s = twice the projected three original-plus-regenerated cohorts plus 1800s delivery; 13430.656s remained. Gate: **PASS**. This uses a stricter sum-of-both-passes forecast than CODE_FREEZE’s maximum-pass shorthand. The pilot’s saved-vector outcome is excluded/descriptive and never counted among the three main results.

## Main probabilities, controls and calibration

### c0

Training/test bases 384100000/384105000; bootstrap 384200000. 128 balanced training groups and 64 fresh balanced test groups. Models serialize before the test draw; test-based references, separability flags and controls freeze before saved-vector application. Original/regeneration runtime 317.872/320.847s.

|Arm|Out probability|All probability|Out typicality|All typicality|
|---|---|---|---|---|
|K0|0.978514740|0.962480180|0.069230769|0.069230769|
|LF4|0.002883925|0.011049629|0.053846154|0.007692308|
|LF3|0.016743502|0.024307390|0.038461538|0.038461538|
|TB3|0.000656144|0.000614058|0.023076923|0.023076923|
|FA16|0.000346106|0.000672898|0.007692308|0.007692308|
|SR12|0.000025212|0.000054367|0.007692308|0.007692308|
|TB3-S90|0.000830372|0.000821478|0.023076923|0.023076923|

Instrument PASS: K0/K0-independent out/all AUC 0.550048828/0.538818359; fixed all/logistic null95 0.584643555. K0/FA16 out/all AUC 1.000000000/1.000000000 (required all>=.90).

|Feature set|Heldout accuracy|Heldout ECE|Training crosscalibrated ECE|Temperature|
|---|---|---|---|---|
|out|0.654017857|0.040483352|0.031408825|0.649649060|
|all|0.669642857|0.044800535|0.028173902|0.671345771|

|Persistent pair|Out logistic AUC|Bootstrap95|Fixed-null rank p|Holm6 reference p|SEPARABLE|
|---|---|---|---|---|---|
|K0/LF4|0.924804688|0.881591797–0.964355469|0.007812500|0.046875000|True|
|K0/LF3|0.904785156|0.855950928–0.951416016|0.007812500|0.046875000|True|
|K0/TB3|0.924560547|0.877435303–0.964843750|0.007812500|0.046875000|True|
|LF4/LF3|0.731201172|0.648925781–0.807873535|0.007812500|0.046875000|True|
|LF4/TB3|0.911621094|0.868646240–0.952636719|0.007812500|0.046875000|True|
|LF3/TB3|0.917480469|0.870599365–0.958740234|0.007812500|0.046875000|True|

Fits: 4662/4662 complete, 0 failed; 264 final pair models plus 2 multinomials, every grid retained. Every numerical call independently audited: maximum full-gradient 9.91887666327e-09, maximum objective discrepancy 1.13686837722e-13; required<=1e-8. 264 heldout AUCs independently checked by rank sums. Saved-vector independent arithmetic: max probability 2.22044604925e-16, distance 5.45696821064e-12.

Reconstruction: source/key packets and full/omission feature arrays exact; all typicality parameters exact; maximum all-model heldout prediction difference 0, coefficient difference 0. Deterministic JSON tables and final prose are byte-identical. Byte differences occur in generated/models_frozen.pkl, generated/final_models.pkl because model certificates contain measured fit times; no byte-identical-model claim is made.

### c1

Training/test bases 384110000/384115000; bootstrap 384210000. 128 balanced training groups and 64 fresh balanced test groups. Models serialize before the test draw; test-based references, separability flags and controls freeze before saved-vector application. Original/regeneration runtime 336.609/327.348s.

|Arm|Out probability|All probability|Out typicality|All typicality|
|---|---|---|---|---|
|K0|0.995632112|0.991045957|0.069230769|0.007692308|
|LF4|0.000406550|0.001631951|0.023076923|0.023076923|
|LF3|0.002892595|0.005830211|0.007692308|0.007692308|
|TB3|0.000525007|0.000626331|0.023076923|0.023076923|
|FA16|0.000244665|0.000453468|0.023076923|0.023076923|
|SR12|0.000020358|0.000045212|0.007692308|0.007692308|
|TB3-S90|0.000278714|0.000366870|0.023076923|0.023076923|

Instrument PASS: K0/K0-independent out/all AUC 0.490722656/0.485351562; fixed all/logistic null95 0.584643555. K0/FA16 out/all AUC 1.000000000/1.000000000 (required all>=.90).

|Feature set|Heldout accuracy|Heldout ECE|Training crosscalibrated ECE|Temperature|
|---|---|---|---|---|
|out|0.665178571|0.034354534|0.031296966|0.694714920|
|all|0.669642857|0.027074274|0.033349877|0.736219386|

|Persistent pair|Out logistic AUC|Bootstrap95|Fixed-null rank p|Holm6 reference p|SEPARABLE|
|---|---|---|---|---|---|
|K0/LF4|0.948486328|0.914300537–0.977783203|0.007812500|0.046875000|True|
|K0/LF3|0.941650391|0.907226562–0.972656250|0.007812500|0.046875000|True|
|K0/TB3|0.954589844|0.920404053–0.983398438|0.007812500|0.046875000|True|
|LF4/LF3|0.718505859|0.651116943–0.789794922|0.007812500|0.046875000|True|
|LF4/TB3|0.836425781|0.773919678–0.890386963|0.007812500|0.046875000|True|
|LF3/TB3|0.884277344|0.833728027–0.932373047|0.007812500|0.046875000|True|

Fits: 4662/4662 complete, 0 failed; 264 final pair models plus 2 multinomials, every grid retained. Every numerical call independently audited: maximum full-gradient 9.94444347702e-09, maximum objective discrepancy 1.13686837722e-13; required<=1e-8. 264 heldout AUCs independently checked by rank sums. Saved-vector independent arithmetic: max probability 3.33066907388e-16, distance 8.64019966684e-12.

Reconstruction: source/key packets and full/omission feature arrays exact; all typicality parameters exact; maximum all-model heldout prediction difference 0, coefficient difference 0. Deterministic JSON tables and final prose are byte-identical. Byte differences occur in generated/models_frozen.pkl, generated/final_models.pkl because model certificates contain measured fit times; no byte-identical-model claim is made.

### c2

Training/test bases 384120000/384125000; bootstrap 384220000. 128 balanced training groups and 64 fresh balanced test groups. Models serialize before the test draw; test-based references, separability flags and controls freeze before saved-vector application. Original/regeneration runtime 328.151/350.970s.

|Arm|Out probability|All probability|Out typicality|All typicality|
|---|---|---|---|---|
|K0|0.989187505|0.978575971|0.130769231|0.007692308|
|LF4|0.001798504|0.004910557|0.100000000|0.084615385|
|LF3|0.005213433|0.012496874|0.115384615|0.084615385|
|TB3|0.001874343|0.001702621|0.069230769|0.069230769|
|FA16|0.001454974|0.001796536|0.007692308|0.007692308|
|SR12|0.000082079|0.000171942|0.007692308|0.007692308|
|TB3-S90|0.000389163|0.000345499|0.053846154|0.038461538|

Instrument PASS: K0/K0-independent out/all AUC 0.448242188/0.450683594; fixed all/logistic null95 0.584643555. K0/FA16 out/all AUC 1.000000000/1.000000000 (required all>=.90).

|Feature set|Heldout accuracy|Heldout ECE|Training crosscalibrated ECE|Temperature|
|---|---|---|---|---|
|out|0.622767857|0.065855895|0.051041288|0.677053976|
|all|0.618303571|0.054290933|0.034082849|0.710330356|

|Persistent pair|Out logistic AUC|Bootstrap95|Fixed-null rank p|Holm6 reference p|SEPARABLE|
|---|---|---|---|---|---|
|K0/LF4|0.913330078|0.870605469–0.954107666|0.007812500|0.046875000|True|
|K0/LF3|0.864013672|0.817864990–0.912115479|0.007812500|0.046875000|True|
|K0/TB3|0.933349609|0.892572021–0.968511963|0.007812500|0.046875000|True|
|LF4/LF3|0.701171875|0.608874512–0.786627197|0.007812500|0.046875000|True|
|LF4/TB3|0.854248047|0.785388184–0.916760254|0.007812500|0.046875000|True|
|LF3/TB3|0.860595703|0.798071289–0.912109375|0.007812500|0.046875000|True|

Fits: 4662/4662 complete, 0 failed; 264 final pair models plus 2 multinomials, every grid retained. Every numerical call independently audited: maximum full-gradient 9.98755300685e-09, maximum objective discrepancy 2.27373675443e-13; required<=1e-8. 264 heldout AUCs independently checked by rank sums. Saved-vector independent arithmetic: max probability 4.4408920985e-16, distance 2.27373675443e-12.

Reconstruction: source/key packets and full/omission feature arrays exact; all typicality parameters exact; maximum all-model heldout prediction difference 0, coefficient difference 0. Deterministic JSON tables and final prose are byte-identical. Byte differences occur in generated/models_frozen.pkl, generated/final_models.pkl because model certificates contain measured fit times; no byte-identical-model claim is made.

## Eye omissions: unavailable fresh predictions

EYE_READ.json contains `full.features` and nine historical omission scores; finalizer_v3.evaluate only saves features when drop<0. No authorized cached omission feature vectors exist. New Eye LOMO cannot be computed without forbidden raw-feature recomputation; no old probabilities are treated as predictions of a fresh model. This task does not complete that queue component. Each cohort RESULT/REPORT contains its own nine-row availability table, and the combined table below keeps historical scores in labelled columns.

|Omitted message|Fresh c0|Fresh c1|Fresh c2|Historical346 verdict|Historical346 out/all K0 probability|Historical346 out/all K0 typicality|
|---|---|---|---|---|---|---|
|east1|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-FAVOURS K0|0.865833733/0.767163914|0.392307692/0.407692308|
|west1|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-FAVOURS K0|0.821127651/0.723634936|0.269230769/0.330769231|
|east2|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-FAVOURS K0|0.987845288/0.965583537|0.084615385/0.023076923|
|west2|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-UNDECIDED|0.997961872/0.989385153|0.038461538/0.007692308|
|east3|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-UNDECIDED|0.997483521/0.988286425|0.038461538/0.007692308|
|west3|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-FAVOURS K0|0.998079855/0.992163280|0.069230769/0.007692308|
|east4|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-UNDECIDED|0.999604741/0.997227101|0.038461538/0.007692308|
|west4|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-UNDECIDED|0.999772907/0.998348769|0.038461538/0.023076923|
|east5|UNAVAILABLE|UNAVAILABLE|UNAVAILABLE|SEPARABLE-UNDECIDED|0.999347009/0.995181973|0.038461538/0.038461538|

Synthetic matched-omission calibration is complete for every cohort. Softmax uses the same frozen full-data learner with each omitted packet vector; typicality uses the matched omission-specific training covariance and 64 heldout-arm distances. The following calibration summaries use seven-arm heldout reliability. Reference-rank tail summaries are empirical ranks of the reference itself, not independent coverage validation; their tie counts and tail fractions are retained in every RESULT.

|Cohort|Omitted message|Out accuracy|Out ECE|All accuracy|All ECE|
|---|---|---|---|---|---|
|c0|east1|0.589285714|0.105624663|0.602678571|0.096429873|
|c0|west1|0.584821429|0.093325249|0.602678571|0.082411972|
|c0|east2|0.578125000|0.097164038|0.591517857|0.091917834|
|c0|west2|0.629464286|0.052926849|0.642857143|0.044908449|
|c0|east3|0.645089286|0.035771314|0.658482143|0.042165944|
|c0|west3|0.649553571|0.043190608|0.654017857|0.050556513|
|c0|east4|0.613839286|0.066889941|0.636160714|0.059644261|
|c0|west4|0.602678571|0.079011607|0.633928571|0.065917656|
|c0|east5|0.611607143|0.066164618|0.642857143|0.062091684|
|c1|east1|0.575892857|0.128278487|0.602678571|0.095048602|
|c1|west1|0.589285714|0.105164930|0.607142857|0.082274140|
|c1|east2|0.584821429|0.096806793|0.602678571|0.089102582|
|c1|west2|0.640625000|0.029125479|0.629464286|0.042317163|
|c1|east3|0.658482143|0.042030343|0.658482143|0.027496416|
|c1|west3|0.638392857|0.034279643|0.638392857|0.033461733|
|c1|east4|0.537946429|0.163289082|0.569196429|0.124682698|
|c1|west4|0.535714286|0.169175318|0.558035714|0.130581786|
|c1|east5|0.522321429|0.179827017|0.562500000|0.134651719|
|c2|east1|0.609375000|0.060007756|0.613839286|0.069424775|
|c2|west1|0.609375000|0.057273451|0.633928571|0.045826045|
|c2|east2|0.622767857|0.045083619|0.633928571|0.040514272|
|c2|west2|0.598214286|0.059271602|0.613839286|0.060176414|
|c2|east3|0.611607143|0.057218240|0.616071429|0.068424334|
|c2|west3|0.602678571|0.057364877|0.616071429|0.062911409|
|c2|east4|0.500000000|0.238068821|0.537946429|0.185603401|
|c2|west4|0.504464286|0.242881501|0.520089286|0.213381972|
|c2|east5|0.517857143|0.228067504|0.540178571|0.197574838|

## Independent reconstruction, timing and limits

Independent final rule replay agrees for every completed cohort. Across all original pilot/main training/test splits, actual source and key hashes are disjoint (28 split comparisons), beyond distinct base integers. Physical forward/inverse witness replay covers 12,288 original-plus-regenerated packets / 12,619,776 characters. Every complete regeneration rebuilds public-source witnesses, keys, full/nine-omission arrays, all fitted models, reference parameters and deterministic tables/final prose in a fresh owned directory.

The fixed 346 127-replicate MAIN_NULL is reused as declared. Pairwise rank p-values and Holm6 flags are reference-based diagnostics under that same calibration; these are not three newly independently calibrated p-values, multiple-testing-adjusted new Eye evidence, or source-independent conclusions. The Eye vector and 346 outcome were already exposed. Source/book/key/feature dependence, finite samples, selection of the original frozen classifier and the missing Eye omissions remain essential limits. A conditional high arm probability is not a cipher-family posterior or a plaintext recovery. No weights, feature choices, thresholds or verdicts are changed automatically.

Start 2026-10-30T00:19:26+00:00; four-hour maximum UTC/monotonic clock, reserve 1800s. Stage clocks are CLOCK.jsonl. Sandbox denied lowering own-process priority; all scientific workers and numerical/Node pools remain 1. No other process was touched, no package installed, no external posting/contact/login/game/save/power/event-log access occurred. All changed paths are task-owned results, this note and step 384 pending rows; shared ledger/map/README/AGENTS were not edited; AGENTS was read for the standing instructions, and steps 379/380 were not read. The 98% plus proven-equivalence recovery gate is unchanged and inapplicable. Private fixture and scratch were not accessed.

Input pins, exact commands, path/namespace adaptations and environmental versions are in INPUT_PINS.json, ADAPTATIONS.json, CODE_FREEZE.json, STAGE_ROUTING.json, ENVIRONMENT.json and REPRODUCE.md. Ignored bulk/model bytes and SHA-256 are in GENERATED_MANIFEST.json. Accepted controls, pilot gate, three full result receipts, reconstruction receipts and final independent audit are compact committed records.

The excluded pilot’s descriptive saved-vector verdict was SEPARABLE-UNDECIDED; its K0 out/all probabilities were 0.990677421/0.984502181, and out/all typicalities 0.023076923/0.023076923. It remains excluded from every main range and count. A supplementary runtime audit includes all pilot coordination/comparison gaps: the complete span was 718.902s; twice the three-cohort projection plus delivery was 6113.411s, still below 13430.656s available at the gate.

Across original and regenerated pilot/main runs, 37,296 numerical fits passed, with zero failures; the maximum independently checked gradient was 9.98755300685e-09 and maximum objective discrepancy 2.27373675443e-13. NUMERICAL_TOTALS.json records every complete-cohort runtime.

The frozen scientific adapter, per-cohort table/prose renderer and pilot selectors were sealed before pilot draws. The three main selectors were sealed after the pilot gate and before any main draw. Additive coordination and aggregate delivery assembly were sealed during the excluded pilot, before its saved-vector output and all main draws; FREEZE_TIMELINE.json records this distinction. The present aggregate note has deterministic editorial spacing and scope corrections through editorial_delivery.py; no scientific table, prediction, threshold, verdict or per-cohort reconstruction product changes. To reproduce final delivery, run deliver.py followed by editorial_delivery.py in a fresh delivery directory.

NEXT: Document the exact cached-feature export needed for a separately authorized future Eye-LOMO replay, without reading or recomputing Eye data.
