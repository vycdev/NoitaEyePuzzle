**PRIOR_NO_GAIN. No readable message was recovered; no GROW2, P1, owner-gate or Eye call ran.** On the corrected fresh sentence-start test, P_WORD improves English by **0.221965 bits/character** and Finnish by **0.050263** over the first 12 characters. Both alphabets must improve by at least 0.15; Finnish fails. The instructed plants-only stop applies. No growth or cipher-family exclusion is inferred.

Owner/orchestrator step 1040, lane 3; UTC start **2026-11-05 00:32:09**. Stage 0 finishes at 00:43:55; the corrected prior test at 01:00:39; corrected plants seal at 01:02:20. These are within the 20/60/95-minute stage limits. Every elapsed UTC second is charged, plus 60 seconds conservatively covering short metadata/compile/IO overlaps. The ceiling is 200 machine minutes including 20 for closeout, inside four awake hours. [CLOCK1040](../results/grow_prior_1040_20261105/CLOCK1040.jsonl), [ACCOUNTING1040](../results/grow_prior_1040_20261105/ACCOUNTING1040.json) and [RESOURCE1040](../results/grow_prior_1040_20261105/RESOURCE1040.json) retain the timing and owned-helper history. All model fits, evaluations and physical checks are serial; all helpers finish.

[PINS1040](../results/grow_prior_1040_20261105/PINS1040.json) authenticates GROW2, Arm B's unchanged 8192 frontier/ranking code, MODELS1013 order 5 assets, the 1023 grader, 1019 P1 binary, 959 framing metadata, 947/759 null kernels with 1025 E1/W1 mask predicate, and old sealed plants/nulls, arm selection and truth ranks. The expected Eye hash comes only from committed metadata; no Eye payload is opened or hashed. Supplementary wrapper/oracle hashes are recorded at close and checked against their stage 0 revision, with timing explicit in [SUPPLEMENTARY_PINS1040](../results/grow_prior_1040_20261105/SUPPLEMENTARY_PINS1040.json).

The corrected 1035 filter excludes protected namespaces before content discovery. The completed initial freshness audit contains 390 metadata records, 99 unique blobs and 247 explicit ID fields, covering 1004 and every requested 1006–1039 step except 1009, which has no manifest. An initially broader protected-filtered metadata scan was stopped through its own exec session and replaced by the finite requested-step scan. A final delta also checks current 1041–1050 metadata where present and finds no foreign training/heldout source descriptor. Exact IDs, source hashes, roles and snapshots are in [RESERVATIONS1040](../results/grow_prior_1040_20261105/RESERVATIONS1040.json) and [FRESHNESS_DELTA1040](../results/grow_prior_1040_20261105/FRESHNESS_DELTA1040.json). Training and valid heldout books are disjoint from plants, old heldout books, 1013/1025/1029 and all audited prior source/reservation IDs and hashes. PG56900/56902/56903/56904 are unused; protected jobs, copies and aliases are untouched.

The first source extractor had a real implementation error: it admitted paragraph headings/table-of-contents fragments as clause starts and used clause/paragraph starts where the heldout test required sentence starts. The initial gains, EN 0.138318/FI 0.187521, are preserved as **invalid development measurements**, not valid sentence-start gate evidence. The first plant/key/null seals and all outputs are preserved. [SOURCE_QUALITY_CORRECTION1040](../results/grow_prior_1040_20261105/SOURCE_QUALITY_CORRECTION1040.json) records the correction before fresh testing; every *_V1 receipt remains committed and every v1 bulk asset remains ignored and hashed.

The correction filters punctuation boundaries, rejects abbreviation/Roman-heading/frontmatter starts, and requires a substantial following paragraph. Heldout starts additionally follow sentence-ending punctuation and begin with an uppercase letter. Four entirely fresh heldout books replace the exposed invalid sample. The same eight training books per alphabet are refitted under the corrected clause/sentence classifier; both model definitions and all hyperparameters remain fixed, with no score-guided mixture or source-subset tuning. Finnish plant sources change from the short medical/poetry pair to the other two explicitly unplanted preferred Finnish books because the corrected first pool has no complete fork skeleton. This source-availability change uses no language score. The correction is checkpointed and pushed before the new model calls.

P_LONG is an order 9 character model with contexts 0–8, absolute discount 0.75, suffix interpolation and an explicit sentence/clause-start token. P_WORD is 70% P_LONG plus 30% word-prefix completion, smoothed through unigram then preceding-word counts with concentration 10. Both are normalized next-character distributions. At most 2000 training starts per book contribute their own following 160 normalized characters. Corrected training contains 2,534,080 English and 1,177,440 Finnish characters. The prospective GROW2 score keeps the 1029 convention of counting each opening character once per body. The score-only engine copy compiles but is never executed, so no new engine-equivalence or recovery-power claim is made.

First 12 heldout log loss in bits per character:

|Alphabet|Fresh heldout PG books|Starts|Order 5|P_LONG|P_WORD|Best gain|Gain>=0.15|
|---|---|---:|---:|---:|---:|---:|---|
|A27 English|61290, 68569|1512|2.493558|2.491878|2.271593|0.221965|Pass|
|A30 Finnish|61648, 71723|1227|2.733619|2.943711|2.683356|0.050263|Fail|

Full cumulative first 1–32 tables are in [PRIORS1040](../results/grow_prior_1040_20261105/PRIORS1040.json); selected checkpoints are:

|Alphabet|First characters|Order 5|P_LONG|P_WORD|
|---|---:|---:|---:|---:|
|A27|1|4.575767|3.891858|3.891789|
|A27|4|2.957383|2.313221|2.301845|
|A27|8|2.644048|2.387503|2.278303|
|A27|12|2.493558|2.491878|2.271593|
|A27|16|2.419754|2.550617|2.271455|
|A27|24|2.338573|2.604424|2.252160|
|A27|32|2.284188|2.607394|2.225635|
|A30|1|4.700211|3.971185|3.971171|
|A30|4|3.311727|2.899446|2.867401|
|A30|8|2.891464|2.831395|2.706000|
|A30|12|2.733619|2.943711|2.683356|
|A30|16|2.651555|3.001775|2.672163|
|A30|24|2.575679|3.044863|2.650386|
|A30|32|2.523331|3.064573|2.644146|

An independent scalar Python reader recomputes every target-character probability from the serialized counts and every cumulative row, including the exact frozen order 5 baseline. All **87,648** corrected heldout characters agree within **4.97e-14 bits**. [PRIOR_VERIFICATION1040](../results/grow_prior_1040_20261105/PRIOR_VERIFICATION1040.json) reproduces the stop. Another 128,000 characters from the invalid development sample were independently verified earlier and retain no sentence-start gate credit. All used heldout books are now exposed and cannot validate a model tuned after seeing these results.

Four corrected exposed plants and four matched nulls are sealed in [PLANTS1040](../results/grow_prior_1040_20261105/PLANTS1040.json). Body lengths are 98/102/117/101/136/123/118/119/113, and all 36 pairwise forks have the 959 2/5/9/20/24 topology. The builder first searches genuine source prefixes and then minimizes permitted joins across the full topology. Every corrected plant needs six joins: bodies 0/1/2 at 24 and 6/7/8 at 20; each affected body has one join at a word boundary followed by another recorded clause/sentence start. Bodies 3/4/5 have none. **No join occurs before 20**, including the required first 12 letters. Every continuation follows its own book text exactly. Both plants of a language share a two-book pool, so these are correlated exposed controls, not independent-book gate plants.

|Plant|Alphabet|Actual source books|Eligible starts|Joins|Null changed characters|Discovered isomorph blocks|
|---:|---|---|---:|---:|---:|---:|
|0|A27|56602, 56603|7019|6|845|0|
|1|A27|56602, 56603|7019|6|845|0|
|2|A30|53293, 70141|4989|6|730|1|
|3|A30|53293, 70141|4989|6|853|0|

No later copied-passage joins are added. One naturally occurring detector-eligible isomorph block exists in plant 2 and is preserved; the other three block checks are vacuous. The pinned null builder preserves histograms, all 36 forks, fixed borders, no doubles and the exact E1/W1 mask. Independent checks pass every change floor and block certificate. These certify matched construction; null readability and growth extinction are unmeasured.

The independent origin-to-site consumer reconstructs a legal naming and exactly re-encrypts all **4108 corrected plant characters** under supplied legal A4 keywords; the separate original full keys also re-encrypt exactly. Every body is reconstructed from its public-book offsets and declared join. [RECOUNT1040](../results/grow_prior_1040_20261105/RECOUNT1040.json) authenticates eight physical native calls—four corrected and four preserved development controls—four prior-training calls, four heldout evaluations, eight null-construction calls and eight isomorph-discovery calls across both source versions. The initial zero-prefix checker runs and failed precheck before any new physical call are not search calls. There are **zero growth calls, zero emitted prefixes and zero prefix re-encryption obligations**; the empty prefix audit earns no decoder credit.

|Planned measurement|Plant 0|Plant 1|Plant 2|Plant 3|
|---|---|---|---|---|
|Order 5 on new plants: true depths|Not run|Not run|Not run|Not run|
|New prior on new plants: true depths|Not run|Not run|Not run|Not run|
|New prior on sealed 1029 plants: true depths|Not run|Not run|Not run|Not run|
|New prior on new nulls: end depths|Not run|Not run|Not run|Not run|

The 16-call replay is **NOT_ADMITTED**, with empty output seals and explicitly unmeasured ranks at 8/12/16/20/24. No first-loss event, true-letter rank, body-group anatomy or competing grown prefix exists for this step. [REPLAY_PROTOCOL1040](../results/grow_prior_1040_20261105/REPLAY_PROTOCOL1040.json), [GRADES1040](../results/grow_prior_1040_20261105/GRADES1040.json) and [STOP_ANATOMY1040](../results/grow_prior_1040_20261105/STOP_ANATOMY1040.json) record the stop, not a depth 0 failure. Neither JOINS_WERE_WALL nor PRIOR_HELPS nor SAME_WALL is established. [PILOT1040](../results/grow_prior_1040_20261105/PILOT1040.json) is unadmitted; no pilot books are planted, no owner-gate protocol is frozen and no Eye task is admitted. The remaining preferred English reservations stay unused; any future pilot would need fresh Finnish books. The owner 98%-plus-certified-equivalence/exact-reencryption/readable-null rule remains unchanged.

All bulk public texts, counts, inputs, keys, certificates, binaries, caches and retained earlier versions stay ignored and hashed in [GENERATED_MANIFEST1040](../results/grow_prior_1040_20261105/GENERATED_MANIFEST1040.json). [CHECKS1040](../results/grow_prior_1040_20261105/CHECKS1040.json) records syntax, pins, manifest, likelihood, null and physical checks. Stage checkpoints and closeout are committed and pushed after staged artifact-budget checks. Only owned task files and [step 1040 handoff](pending/step1040_IDEAS_ROWS.md) are edited; shared ledgers, README, AGENTS and research map are unchanged, and no map build runs. No private fixture, Eye payload, protected job, game/save/login, installation, contact, external research post, system/power change or event-log access occurs.

NEXT: Develop a Finnish subword opening prior on disjoint development books and validate it on fresh sentence-start books before resuming GROW2.
