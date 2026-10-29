# Discriminator ceiling v3 — step 346

No readable Eye plaintext appeared. **SEPARABLE-FAVOURS K0** under the frozen conditional classifier. This experiment classifies synthetic cipher families and describes the Eye ciphertext after its gates pass; it performs no key recovery.

Start **2026-10-29T22:36:07+00:00**; report checkpoint **2026-10-29T23:53:28.181318+00:00**, charged **4641.183 / 12600 seconds**. One serial worker and all numerical/Node pools set to one. Charge is the maximum of UTC and monotonic elapsed; no sleep/power/event-log access.

## Stage 0: unchanged scientific protocol

INPUT_PIN.json hashes step 326’s feature code, PROTOCOL_V2, all 128 training groups and its exposed 64-group test packet, feature arrays and partial models. PROTOCOL_V3 was written before any new fit. The 189 features (P54/T58/S50/C27), seven arms, controls, five penalties, kNN grid, four grouped folds, blocks, source/key recipes, regularization, temperature calibration, shrinkage typicality and scientific thresholds are unchanged. Only the numerical optimizer changes. The old test is used solely for the required equivalence check; all main validation uses a fresh 64-group packet.

The frozen primary inference remains out-of-card logistic AUC strictly above the size-matched null99 plus empirical upper-rank p with Holm6 at .05. The empirical rule is `(1 + count(null >= observed))/(N + 1)` with NumPy linear quantiles. The preregistered Stage 4 ratio pools LF4 and LF3 as LF when their primary pair is not SEPARABLE. Seven raw probabilities remain reported; pooled LF compatibility uses the maximum of the two original typicalities, with the original .05 threshold. The .01 ALL MISFIT rule and 3:1 ratio threshold are unchanged.

Namespaces: pilot null346000000 and346001000; main null346100000+r*1000, r=0..126, test offset500; fresh main test346250000; bootstrap346260000. The original128-group training cohort326100000 is refit. Independent-arm source/key namespace offsets remain exactly as in the pinned factory. All new scientific draws fall within the requested base namespace interval.

## Stage 1: solver equivalence and convergence

**237/237 previously accepted cells pass**: 193 logistic and44 unchanged kNN. Maximum relative L2 coefficient discrepancy **0.000133071772078**, below1e-3; every accepted heldout AUC difference is exactly0, below1e-6, and selected penalties/neighbours agree. **27/27** previously failed cells now complete their full grids. The seven-arm multinomial grid completes **42/42** fits (two feature sets ×20 CV fits plus two final fits). SOLVER_EQUIVALENCE.json retains every cell, including all27 repairs.

Both learners minimize the original **summed** cross-entropy plus `lambda/2 * ||slopes||²`; intercepts are unpenalized and standardization uses training rows only. Binary Newton uses the exact positive definite Hessian and Cholesky solve. Multinomial Newton uses deterministic preconditioned CG Hessian products and fixes only the irrelevant common-intercept gauge. Armijo line search has a machine-rounding plateau allowance; no fit is accepted until its full original-objective maximum gradient is at most1e-8, stricter than the required1e-6. Outer cap5000; inner CG cap5000. Convexity and the positive slope ridge establish the shared minimizer (modulo the stated softmax gauge). Every numerical fit has an individual certificate in generated/fit_certificates.jsonl.

The two excluded runtime pilot replicates complete in 33.787 and 34.255 seconds. The conservative forecast for127 is **4350.346s**, against **9877.669s** available after reserving40 minutes. **127** fresh main replicates were chosen and recorded before any main draw. Pilot AUCs are not reused in the null.

Independent probability-form replay checks all **222** serialized logistic/multinomial models, using row-wise gradient accumulation. Maximum independent gradient **9.67523430036e-09**; each objective matches its certificate and no new fit is worse than its accepted legacy counterpart. The old-minus-new objective range across193 legacy logistic models is [8.041893539978417e-12, 7.618758957050886e-08].

## Stage 2: fresh frozen main and matched null

The full grid is refit without dropping cells: **264/264** pair models, including all22 pairs ×10 sets with the fixed companion fits on out/all. The multinomial has both feature sets. Classifiers are serialized before the fresh balanced64-group test packet is generated. All **127** independent size-matched null replicates use128 fresh training and64 fresh test groups, with full train-only tuning. Actual null runtime totals **3955.048s**, averaging **31.142s** per replicate. The minimum resolvable p is1/128=.0078125. Group bootstrap intervals use2000 language-stratified group resamples, with identical group weights for both arms.

|Pair|Primary AUC|Group-bootstrap95%|Null99|Upper-rank p|Holm p|Decision|
|---|---:|---|---:|---:|---:|---|
|K0/LF4|0.941162109|0.899658–0.975098|0.603066406|0.0078125|0.0468750|SEPARABLE|
|K0/LF3|0.894531250|0.840088–0.944843|0.603066406|0.0078125|0.0468750|SEPARABLE|
|K0/TB3|0.933593750|0.891357–0.967780|0.603066406|0.0078125|0.0468750|SEPARABLE|
|K0/FA16|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|K0/SR12|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|K0/TB3-S90|0.931884766|0.889142–0.966064|0.603066406|0.0078125|—|descriptive|
|LF4/LF3|0.636962891|0.551257–0.718030|0.603066406|0.0078125|0.0468750|SEPARABLE|
|LF4/TB3|0.923339844|0.879388–0.963873|0.603066406|0.0078125|0.0468750|SEPARABLE|
|LF4/FA16|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|LF4/SR12|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|LF4/TB3-S90|0.911132812|0.860840–0.953619|0.603066406|0.0078125|—|descriptive|
|LF3/TB3|0.868652344|0.814209–0.918219|0.603066406|0.0078125|0.0468750|SEPARABLE|
|LF3/FA16|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|LF3/SR12|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|LF3/TB3-S90|0.882324219|0.829346–0.929449|0.603066406|0.0078125|—|descriptive|
|TB3/FA16|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|TB3/SR12|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|TB3/TB3-S90|0.499023438|0.443356–0.557986|0.603066406|0.5156250|—|descriptive|
|FA16/SR12|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|FA16/TB3-S90|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|SR12/TB3-S90|1.000000000|1.000000–1.000000|0.603066406|0.0078125|—|descriptive|
|K0/K0-independent|0.481933594|0.379388–0.582281|0.603066406|0.6718750|—|descriptive|

The six persistent pairs are the only Holm family. Other pairs and all-block/ablation/kNN tables remain descriptive. MAIN.json includes every prespecified cell and interval, both null calibrations, raw calibrated probabilities, per-arm references and training CV. No block/learner winner was selected.

|Null feature set/learner|Mean|SD|95th percentile|99th percentile|
|---|---:|---:|---:|---:|
|out/logistic|0.499985|0.051564|0.584839|0.603066|
|out/knn|0.504294|0.055237|0.586462|0.642744|
|all/logistic|0.499962|0.052007|0.584644|0.606772|
|all/knn|0.504973|0.053012|0.598230|0.636438|

## Calibrated probabilities, reliability and typicality references

|Feature set|Heldout accuracy|Heldout ECE|Crosscalibrated training ECE|Temperature|
|---|---:|---:|---:|---:|
|out|0.660714|0.044749|0.041048|0.651581|
|all|0.665179|0.044365|0.034655|0.696561|

Mean seven-arm calibrated probabilities on fresh test packets (all features); these are conditional synthetic-mixture probabilities, not cipher-family posterior probabilities.

|True arm|K0|LF4|LF3|TB3|FA16|SR12|TB3-S90|
|---|---:|---:|---:|---:|---:|---:|---:|
|K0|0.65105|0.05622|0.13511|0.07594|0.00084|0.00411|0.07674|
|LF4|0.09894|0.43058|0.28250|0.08748|0.00446|0.00751|0.08852|
|LF3|0.13841|0.29911|0.32690|0.12134|0.00334|0.00498|0.10593|
|TB3|0.09217|0.11584|0.08225|0.33043|0.00982|0.00123|0.36825|
|FA16|0.00036|0.00622|0.00127|0.00852|0.97476|0.00135|0.00753|
|SR12|0.00189|0.00483|0.00454|0.00148|0.00187|0.98427|0.00111|
|TB3-S90|0.09591|0.12949|0.08070|0.32023|0.01389|0.00136|0.35843|
|K0-independent|0.70812|0.06431|0.09437|0.06750|0.00417|0.00202|0.05951|

Training-only covariance is .5 empirical +.5 identity after per-arm standardization. The64 fresh test distances per arm supply out-of-card typicality references; omission references are matched to each of the nine omissions.

|Arm|Reference mean distance|Reference median|Reference95|Reference99|
|---|---:|---:|---:|---:|
|K0|133.049086|118.778781|240.193970|307.164211|
|LF4|324.879444|110.531184|495.593323|4660.757113|
|LF3|144.829909|114.727045|303.698806|488.255185|
|TB3|130.180846|105.223166|281.557447|406.665579|
|FA16|204.924519|108.426836|567.134920|1649.085646|
|SR12|140.350153|109.763907|305.081584|399.919271|
|TB3-S90|188.067321|111.362154|356.548994|1565.500999|

The serialized finalizer rehearsal passes **6 branch fixtures** through the real consume_once path, covering all four verdicts, LF pooling and unpooled LF, nine omissions per fixture, JSON roundtrips and exclusive second-read rejection. An unmodified serialized final model also classifies a synthetic stand-in. Fixture probabilities, references and flags are explicitly injected for branch testing and earn no scientific credit.

## Stage 3: controls and final seal

Fresh negative control K0/K0-independent: all/logistic **0.494628906**, required ≤ matched null95 **0.584643555**. Fresh positive K0/FA16: all/logistic **1.000000000**, required ≥.90. Out-of-card controls are 0.481933594 negative and 1.000000000 positive. Instrument **PASS**.

FINAL_AUDIT checks **264** independent rank AUCs, **384** shared-core comparisons, **192** source/key independence checks, disjoint training/test groups, symbol-bijection feature invariance and unchanged code/input pins. Across all **14742** numerical fits the largest logged gradient is **9.99254314016e-09**. FINAL_SEAL is written after controls and rehearsal, before Eye access.

## Stage 4: one descriptive Eye read

**SEPARABLE-FAVOURS K0**.

One open/read of data/derived/messages.json occurs under exclusive create+flock after verifying every sealed hash. The full vector and nine leave-one-message-out results derive from those same bytes. Framing removes c0 only and retains1027 c1 symbols. No key, source, feature, probability calibration or threshold is fitted to the eyes.

|Arm|Out probability|All probability|Out distance rank|Out typicality|Out distance|All typicality|LOMO all probability range|LOMO out typicality range|
|---|---:|---:|---:|---:|---:|---:|---|---|
|K0|0.99516266|0.97939390|0.946153846|0.053846154|261.123463|0.023076923|0.723635–0.998349|0.038462–0.392308|
|LF4|0.00114839|0.00801361|0.946153846|0.053846154|525.631220|0.038461538|0.000751795–0.0652888|0.023077–0.130769|
|LF3|0.00294283|0.01148950|0.976923077|0.023076923|447.105637|0.007692308|0.000861914–0.0574484|0.007692–0.207692|
|TB3|0.00031822|0.00036148|0.992307692|0.007692308|741.948386|0.007692308|1.02114e-05–0.0977062|0.007692–0.100000|
|FA16|0.00022318|0.00049037|0.976923077|0.023076923|2150.798256|0.023076923|1.72741e-05–0.00673497|0.007692–0.023077|
|SR12|0.00001454|0.00004917|0.992307692|0.007692308|2037.636499|0.007692308|7.47591e-06–0.000154366|0.007692–0.023077|
|TB3-S90|0.00019018|0.00020197|0.976923077|0.023076923|801.671640|0.023076923|2.56055e-06–0.0558036|0.007692–0.084615|

Ratio probabilities (LF pooling applied: false): {"K0": 0.979393896614593, "LF4": 0.008013614914177876, "LF3": 0.011489499721595308, "TB3": 0.0003614828740281811, "FA16": 0.0004903650789631951, "SR12": 4.917309109978515e-05, "TB3-S90": 0.00020196770554259215}; ratio 85.242518852.

Leave-one-message-out verdicts: east1=SEPARABLE-FAVOURS K0, west1=SEPARABLE-FAVOURS K0, east2=SEPARABLE-FAVOURS K0, west2=SEPARABLE-UNDECIDED, east3=SEPARABLE-UNDECIDED, west3=SEPARABLE-FAVOURS K0, east4=SEPARABLE-UNDECIDED, west4=SEPARABLE-UNDECIDED, east5=SEPARABLE-UNDECIDED.

The favourable classification has limited compatibility margin: K0 out-of-card typicality is only0.053846, just above the frozen0.05 requirement; all-feature typicality is0.023077. K0 stays the highest-probability arm in every omission, but five omission verdicts become SEPARABLE-UNDECIDED. These diagnostics limit the robustness of the full-packet verdict; no threshold or verdict is changed after this read.

## Scope and preservation

No readable Eye text, decoder, plaintext/key recovery, recovery-gate credit, cipher SIGNAL or Tier2 promotion is claimed. The source/book/key mixture and finite feature bank limit these discrimination results; they do not establish a ceiling for arbitrary discriminators or exclude arbitrary encoders. All-nine lengths, openings and prior published structural summaries were already known; this is fresh heldout synthetic evaluation, not fresh heldout ciphertext.

Only task-owned new paths were modified: results/discriminator_ceiling_v3_20261029/, notes/DISCRIMINATOR_CEILING_V3_20261029.md and notes/pending/step346_IDEAS_ROWS.md. Shared ledger/map/README/AGENTS and the prohibited running-step paths were untouched. Exact read-only factory/corpus dependencies in lane1 were used as pinned; no other clone was written. No private fixture, scratch content, historical answer, game/save/login, network fetch/install, external post/contact, unrelated-process intervention, persistent setting change or power/event logs were accessed. Temporary/cache/bulk writes stay under this task’s ignored generated/. The required 98% plus certified equivalence recovery gate remains unchanged and is inapplicable to descriptive classification.

Independent forward/inverse physical checks cover50,048 new synthetic packets /51,399,296 characters across130 extractions;1,040 detector spot checks and300,288 scalar checks pass. ENVIRONMENT.json records Python/NumPy/SciPy/Node versions and verifies the pinned baseline files against commit ebdbc4995e4f707cd8f77daf66b9da3d4651bafb. Scientific numerical pools are fixed to1 before imports; optional threadpoolctl is absent and was not installed.

Compact receipts and code are in this results directory. GENERATED_MANIFEST.json records ignored bulk sizes/hashes; REPRODUCE.md gives exact regeneration order. Stage clocks and receipts preserve all gates and checkpoints. The login-shell PATH did not expose the venv interpreter, so every Python invocation used its absolute path.

NEXT: Derive a source-independent K0 repeated-action constraint and validate it on fresh synthetic packets.
