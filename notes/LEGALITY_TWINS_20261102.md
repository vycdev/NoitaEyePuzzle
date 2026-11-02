# Legality twins — step887, lane3

No readable unknown text appeared or was sought. **SEPARATES_OPEN** under the frozen source/key laws and battery. This measures ciphertext distributions of the two legality routes; no Eye key fit, plaintext recovery, recovery-gate credit, cipher-family posterior odds or automatic family weight change is claimed.

Start **2026-11-02T07:59:25Z**, hard awake cap12600s. Combined training/held-out generation mains **1475.561s**; sum of two single-thread worker elapsed times **2931.567s**. At most two numerical workers. All UTC elapsed is charged awake on this never-sleeping Mac. Stage checkpoints are in [CLOCK.jsonl](../results/legality_twins_20261102/CLOCK.jsonl).

## Frozen experiment

NAT uses natural independent A27/A30 banks, +1 frame, G(3,3), K-N1 versus W-N1, equivalent to882 Part A F1 in law. DOOR uses886 frozen A23 EN/A22 FI gap multisets/folds and G(0,3), AK03 versus AW03. The original eight-swap K0P action prior/support, bank naming, live K guard, reset convention, source texts and759 own-null channel are unchanged. K excludes the matching letter reader from U[a][R]; W excludes all reader sites from S[R] and every U[a][R]. Source and bank draws are independent across arms from the same laws, preserving the two-sample/packet-bootstrap unit. Pilot/main source draws are shared across settings for efficiency; both arms remain independent within every setting. No paired observations are treated as independent.

Read-only886 encoder/sampler/decoder and881 observer are reused in an owned namespace, with886 exact uncapped nine-body cycles. Every encoded synthetic parent packet is independently decoded for all1027 characters; own nulls are validated by their preserved histograms/protected structure and no-doubles channel; W has no active or selected guards.32 packet relabellings cover all60 battery features. The earlier346/394 classifier was fragile to dropping its triple block and lacked Eye per-message vectors; no old fitted classifier, scores or cohorts are pooled.

The pre-packet prediction was a small shortest-return or transition-concentration change from K guard redirects and its less restricted action prior. Six guard-focused features, long-gap bins, sorted frequency statistics and the canonical flatness/transitions/East-West counters augment the known card. Features without committed Eye scalars can separate synthetic laws but cannot place the Eye. Full definitions: [BATTERY.md](../results/legality_twins_20261102/BATTERY.md).

Fixed classifier: train-only scaling, binary logistic regression, summed loss plus slope L2 penalty10; no tuning or held-out selection. Constant pilot features alone are dropped. A separate classifier uses only frozen placeable features.2000 arm-stratified packet bootstraps give AUC intervals. All60 features times pooled/SB3L/FSL tests are Holm-corrected together within each setting; tie-corrected two-sided Mann–Whitney tests use only the held-out half.

## Controls

|Control|Pooled AUC|SB3L AUC|FSL AUC|
|---|---:|---:|---:|
|REF natural W versus DOOR AW03|0.977642|0.971970|0.983231|
|null_W/DOOR|0.512057|0.531246|0.494747|
|null_W/NAT|0.508703|0.513863|0.501945|
|null_K/DOOR|0.508973|0.493046|0.524307|
|null_K/NAT|0.494736|0.477974|0.513458|

Positive power gate passes .80 on both texts. All independent same-route null AUCs are within [.44,.56]; minimum Holm p across720 null feature tests is0.331871. Positive uses512/arm/text split256/256; each same-route null uses768/arm/setting/text split256/512. All five operational faults reach FAILED_CONTROL at the actual production final-label wrapper: a numeric-label feature, noncommitted Eye receipt, training-row contamination, treating a shared-reference placement as iid uniform, and a whole-bank-W sampler silently tagged K. [CONTROLS.json](../results/legality_twins_20261102/CONTROLS.json).

Pilot256 per arm/text/setting is fresh and never pooled into main. It decides only pooled constants, not whether main runs. Freeze and main seals precede placement. [PILOT_TABLES.json](../results/legality_twins_20261102/PILOT_TABLES.json), [FREEZE.json](../results/legality_twins_20261102/FREEZE.json), [MAIN_SEAL.json](../results/legality_twins_20261102/MAIN_SEAL.json).

## Fresh held-out results

Training1024 and held-out1024 per arm/text/setting;8192 packets in each half.4096 own nulls,512 per cell, traverse the same observer.

|Setting/text|All-battery AUC [95% CI]|Placeable-only AUC [95% CI]|
|---|---:|---:|
|DOOR/pooled|0.519667 [0.502561, 0.536913]|0.528947 [0.511528, 0.547216]|
|DOOR/SB3L|0.510416 [0.485374, 0.535300]|0.521843 [0.495613, 0.547371]|
|DOOR/FSL|0.529019 [0.504374, 0.554507]|0.535385 [0.510535, 0.559915]|
|NAT/pooled|0.520957 [0.503657, 0.537743]|0.528176 [0.510283, 0.546130]|
|NAT/SB3L|0.526897 [0.501946, 0.550658]|0.541880 [0.517777, 0.566871]|
|NAT/FSL|0.514905 [0.489350, 0.539238]|0.514067 [0.489469, 0.537720]|

|Setting/text feature|K mean−W mean|Cohen d|Holm p|Committed Eye value?|
|---|---:|---:|---:|---|
|NAT/SB3L G2|-1.33008|-0.180680|0.00513508|yes|

Every feature effect, raw p, adjusted p, null classifier AUC and text split is retained in [MAIN_TABLES.json](../results/legality_twins_20261102/MAIN_TABLES.json). No failed build or omitted draw is filled with zero. AUC intervals and feature p values are measurements of these synthetic distributions; a capped or insensitive battery would not exclude the full families.

## Eye placement after sealing

|Setting/text|Eye classifier logit|log2 density LR K/W [95% CI]|Outside both held-out score ranges?|
|---|---:|---:|---|
|DOOR/FSL|0.313659|+0.198022 [+0.054123, +0.337324]|False|
|DOOR/SB3L|0.313659|+0.204345 [+0.051194, +0.355958]|False|
|DOOR/pooled|0.313659|+0.201165 [+0.099504, +0.308318]|False|
|NAT/FSL|0.096686|-0.041117 [-0.120785, +0.046669]|False|
|NAT/SB3L|0.096686|+0.057488 [-0.031936, +0.146343]|False|
|NAT/pooled|0.096686|+0.007584 [-0.053945, +0.071137]|False|

The LR is the ratio of held-out K/W score densities for the frozen placeable-only classifier, with common-bandwidth Gaussian kernels and2000 held-out packet bootstraps at fixed model/bandwidth. It is conditional on these source/key laws and equal comparison priors. Tail extrapolation is flagged in the table; these numbers are not calibrated cipher-origin odds. Per-feature two-sample placements under each arm use disjoint held-out reference/calibration groups. Calibration scores and the Eye share a reference; only empirical calibration ranks/typicalities are reported, never iid-uniform p values. An independent direct-arithmetic replay from the saved scalar vector matches all six logits/LRs within1e-10 without reopening either Eye receipt. [PLACEMENT_REPLAY.json](../results/legality_twins_20261102/PLACEMENT_REPLAY.json). Exact placements and receipt provenance: [PLACEMENT.json](../results/legality_twins_20261102/PLACEMENT.json), [EYE_RECEIPT_LOAD.json](../results/legality_twins_20261102/EYE_RECEIPT_LOAD.json).

Only authenticated committed scalar values from marathon51/EYE_COMPARATOR.json and discriminator_ceiling_v3/EYE_READ.json enter the placement classifier. The placement list was fixed before main; no raw Eye labels, ciphertext file, label inventories or per-message vectors were read or reconstructed. Missing committed map-algebra/CMm5 values are excluded, not inferred.

## Recount, protocol deviation and scope

A separately written position-list/flatness/midrank counter plus the existing independent BFS/span/uncapped-cycle recount checks16 balanced packets per cell in each main half and own-null cell, and every held-out packet contributing to every Holm-significant feature:2,400 packets/25,056 numeric comparisons, including384 full-battery packets and all2,048 NAT/SB3L gap2 contributors. This is one-author separate implementation, not blind independent authorship.32 original packets also replay with identical source/key/cipher after masking the unused reporting import. [RECOUNT.json](../results/legality_twins_20261102/RECOUNT.json), [PREPILOT_REPLAY.json](../results/legality_twins_20261102/PREPILOT_REPLAY.json).

**Protocol deviation:** the historical source stack automatically loaded the committed Eye gap receipt into unused reporting globals during the initial invariance and positive-control imports, before this dependency was discovered. It never enters source generation, features, fitting or selection. Subsequent source imports substitute a synthetic all12 reporting vector, and seeded replay confirms unchanged synthetic outputs. Thus the literal “Eye receipt values enter exactly once” access condition was not met; the completed placement uses the frozen33-feature vector after main sealing. The first placement loader stopped before scoring because the committed vector is nested at `full.features`; a separate parser copy resolved the same frozen feature names and reloaded the committed metadata. [PLACEMENT_SCHEMA_REPAIR.json](../results/legality_twins_20261102/PLACEMENT_SCHEMA_REPAIR.json) records this additional access deviation. The original frozen code remains byte-preserved. The scientific synthetic comparison is retained, while no pristine single-access claim is made. [SCHEMA_ADDENDUM.md](../results/legality_twins_20261102/SCHEMA_ADDENDUM.md).

All writes/temp/cache/bulk are task-owned in this repository. Historical files, shared ledger, map, README and AGENTS are untouched. No private fixture/historical answer, game/saves, login, installation/download, external post/contact, other-process intervention, settings or power/event logs were accessed. The owner98% plus proven-equivalence recovery gate is unchanged and unused. The combined-main budget is elapsed awake wall time across the two main generation stages, as clarified before pilot; summed worker elapsed time is separately disclosed. Reproduction and ignored-bulk hashes: [README_REPRODUCE.md](../results/legality_twins_20261102/README_REPRODUCE.md), [GENERATED_MANIFEST.json](../results/legality_twins_20261102/GENERATED_MANIFEST.json).

NEXT: Test an independently frozen key-only return-spectrum prediction for K versus W on fresh sources, using a source adapter with no Eye-reporting imports.
