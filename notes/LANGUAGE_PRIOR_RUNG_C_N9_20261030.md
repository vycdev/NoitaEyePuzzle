# Language-prior rung (c), N9 — step 436

**Verdict: ORACLE_CANNOT_SEPARATE.** No human-readable text appeared: all experimental plaintexts use three anonymous letter classes. Synthetic data only; no Eye input read, hashed or fitted, no owner recovery-gate credit.

Owner/orchestrator Tier 1, lane 3. Start **2026-10-30T02:21:43Z**; four-hour measured monotonic cap. One computational worker with numerical thread pools set to 1. All new task/temp/cache/compiler/bulk writes remain in this task’s directory. Stage clocks and checkpoints are in [CLOCK.jsonl](../results/language_prior_rung_c_n9_20261030/CLOCK.jsonl).

## Frozen kernel and source

All 349 V4_FREEZE pins were checked, using lane 5 read-only for its ignored executable. The C++ source was copied byte-for-byte, rebuilt locally, and the selected class of development packet 349200000 was reproduced. Its archived input/output seals were checked. No 418 or 425 paths, seeds or outputs were accessed.

N=9, A=3, two swap factors per letter; nine resets, 476 characters. The 349 packet lengths, TC key prior, opening tree, 12% substitution edits, motif geometry and BE construction remain fixed. Only the background/motif/BE token source changes from uniform independent draws to contiguous mapped book windows. Fork letters remain uniformly distinct. Maximum fork arity 3 equals the alphabet size, so 402 fallback framing is unnecessary.

Fixed map: **0 = AEIOUYÄÖÅ; 1 = BCDFGHJKLMNPQRSTVWXZ; 2 = SPACE**. Strip recognized Gutenberg wrappers, uppercase NFC, replace other runs by one space. Nine historically pinned books: 1400,1342,5186,11940,13691,13920,36190,7000,45046. Each book’s first 60% trains the models,60–75% validates them,80–100% supplies plants; 75–80% is unused. No cross-book/split windows. Each packet selects one book uniformly. Plants retain manufactured shared openings and copies, so this is a language-like toy source, not nine independently natural passages.

## Heldout language precheck

| Order | Heldout bits/character |
|---:|---:|
|1|1.464846257|
|2|1.274567646|
|3|1.164227089|
|4|1.140929162|
|5|1.127957368|
|v4 exact body 0 marginal|1.584962501|

Best model: **1.127957368 bits/character**, versus **1.584962501**. Order selection uses only heldout text. Add 1/2 smoothing; contexts reset at each 52-character validation window.

The v4 comparison is its exact **single-body marginal**, uniform iid 3 for body 0, which has no repeated motif. It is not the full coupled packet likelihood. Therefore this precheck proves a marginal language gain and does not establish that the replacement prior improves the full packet posterior.

## Arms and controls

A is unchanged 349: min 2/max 4 independent 60-second native seeds, 420-second whole-case cap, exact Fraction 98% ball selection, bootstrap stop at 0.8. B uses the same pooled catalogue at A’s stopping point, replacing its synthetic source likelihood with the book Markov prior and retaining estimated conditional key-class masses. The prior sums over all six global symbol namings. Hard equality cribs require t<LCP to agree. B uses Float64 log scores/ball sums and lexicographic exact-tie selection; its posterior is conditional on discovered classes. C is omitted to isolate rescoring; no guided-search result is claimed.

O is a pilot control only, using add 1/2 n-grams trained on its own planted text. A/B outputs are sealed before O receives the oracle model. It is a favorable empirical control, not a theorem bounding every possible language prior. The null has no plant and uses the ordinary model.

Readability requires the selected decrypt’s book score to exceed the 99th percentile under 200 random legal TC keys of the same ciphertext. Incomplete decryption scores−infinity. If all 200 keys fail complete decoding, the threshold is−infinity; this degeneracy is reported and is not a calibrated natural-language test. No selected complete witness means not readable. Matched nulls retain the first 7 labels and draw the rest uniformly without adjacent repeats, exactly as 349.

Physical grading is 349’s global symbol alignment and 98% bar. Every returned key is legal and independently re-encrypts all nine messages. The planted and returned full witnesses plus changed coordinates certify every residual difference is ciphertext-equivalent. Key identity is not required.

Identical reset ciphertext prefixes already force identical plaintext prefixes with injective readers and deterministic updates. Thus these opening cribs can be redundant; removed-class counts below make that explicit. They are not extra secret plaintext information.

## Pilot

Status: **ORACLE_CANNOT_SEPARATE**. Oracle-separating plants: 0/2. Successes: {'A': 2, 'B': 2, 'O': 2}; readable nulls: {'A': 0, 'B': 0, 'O': 0}.


| Plant | A/B/O correct characters | Exact planted rank A → B → O | Entropy A−B | B truth posterior gain |
|---:|---|---|---:|---:|
|436100000|100.0000%/98.1092%/98.1092%|4 → 4 → 1|3.023493 bits|-12.572602 bits|
|436100001|98.1092%/98.1092%/98.1092%|2 → 2 → 2|0.890423 bits|-16.431212 bits|

Both planted classes were discovered. The catalogues contain 648 and 2 classes. A, B and O each pass the 98% physical/certificate test on both plants; only A on the first plant selects the exact planted class. B and O each return nine certified residual differences per plant. B removes **zero** classes through opening cribs, as the reset argument predicts. There are no pilot misses at the 98% bar to classify as DISCOVERY or POSTERIOR.

Mean pilot entropy reduction is **1.956958 bits**. This is not a development result. B’s planted posterior falls from 0.149974 to 0.000024620 on the first plant and from 0.307692 to 0.000003482 on the second. The prior becomes more concentrated while ranking truth no better.

The mandatory oracle check fails **0/2** under its frozen definition: exact planted centre selected, or exact-class rank raised by at least ten places. O raises the first planted class from rank 4 to rank 1, a gain of three places, and leaves the second at rank 2. Neither exact planted centre is selected. Since the starting ranks are 4 and 2, a ten-place improvement is impossible in these pilot catalogues.

The post-seal diagnosis distinguishes the objectives. On the first plant O gives the planted class posterior 0.629191, versus 0.370685 for the selected centre, but the selected centre covers slightly more 98% ball mass: **0.999918290 versus 0.999890121**. On the second plant the two balls have identical catalogue membership and the lexicographic rule chooses the alternative. Consequently **ORACLE_CANNOT_SEPARATE is a procedural pilot stop, not evidence that every prior is powerless or that the texts are universally too short**. No selection rule was changed and no new trial was run after this diagnosis.

The null yields no complete catalogue class after four seeds and is unreadable in A/B/O: **0/1**. All 200 random-key baseline decodes on that null are incomplete, so its threshold is −infinity. The two plant baselines also have 0/200 complete decodes. This readability rule is therefore only a complete-witness screen in this pilot, not calibrated natural-language discrimination.

Pilot compute takes 482.649 seconds, including the paired rescoring and controls. Outputs for all three cases were sealed before grading. [Post-seal diagnosis](../results/language_prior_rung_c_n9_20261030/PILOT_DIAGNOSIS.json).

## Development

**NOT RUN.** No development plants were generated. The binding Stage 2 oracle-power stop forbids Stage 3 even though ample time remains. Development A/B x/8 and development posterior bits gained are **unmeasured**, not 0/8. C was omitted.

A zero/absent planted-class mass means DISCOVERY, not zero true posterior. A discovered planted class with a failed B selection is a POSTERIOR error in this finite catalogue. Entropy reductions can be negative and are descriptive, not unicity or crib-bit laws.

## Fresh rung

**NOT RUN.** No fresh plants or nulls were generated; rung plants x/4 and nulls y/4 are unmeasured. Development never passed because the pilot stopped first.

## Receipts and limits

Compact receipts: [FREEZE](../results/language_prior_rung_c_n9_20261030/FREEZE.json), [LM_ENTROPY](../results/language_prior_rung_c_n9_20261030/LM_ENTROPY.json), [PILOT](../results/language_prior_rung_c_n9_20261030/PILOT.json), [DEVELOPMENT](../results/language_prior_rung_c_n9_20261030/DEVELOPMENT.json), [RUNG](../results/language_prior_rung_c_n9_20261030/RUNG.json). Bulk catalogues, inputs, answers and certificates remain ignored with sizes/hashes in GENERATED_MANIFEST.json. REPRODUCE.md gives exact commands.

The four-hour cap includes setup and closeout. No unicity/crib-bit calculation, Eye data, private fixture, historical Eye answer, game/save/login, external post/contact, system/power setting, event log, other-process intervention or global installation was used. Shared README, IDEAS, AGENTS and research-map files are untouched. This toy rung cannot authorize an Eye run.

Independent JavaScript replay passes 9 certificates / 8568 emitted characters across planted and returned witnesses, including the pre-pilot positive/negative rehearsals. All frozen and stage-output hashes remain intact. All 18 complete pilot plaintext bodies were checked against every training and validation book span: **zero exact substring leaks**. The conditional LM tables normalize within 1.1102230246251565e-16.

The final pre-pilot seal followed an earlier pre-pilot seal after correcting only a report factor-count typo and adding explicit residual/below-98% certificate rehearsals. No pilot existed at either revision; the model, source, solver, arms, budget and success rule were unchanged. Both freeze timestamps remain in CLOCK; only the final seal is operative. The frozen report renderer is preserved; this factual supplement was added after the sealed pilot.

Research stopped at **1035.015 charged seconds**; report/audit closeout checkpoint **1334.575 seconds**, UTC **2026-10-30T02:43:57.576890+00:00**. No helper process remains. Artifact-budget validation, commit and push remain charged to the same four-hour cap.

NEXT: Freeze a fresh N9 language pilot with a class-MAP oracle power check, retaining the same 98% ball recovery grading and physical equivalence certificates.
