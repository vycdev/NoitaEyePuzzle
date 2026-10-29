# Known-text fixed-action deck rung — October 29, 2026 (step 123, lane 3)

**No readable text was recovered. The binding pilot produced 0/4 legal exact training witnesses; the two shuffled-plaintext nulls produced 0 witnesses and 2/2 UNSAT proofs.** Main status: `NOT_RUN_BINDING_PILOT_FAILURE`. A capped solver is UNKNOWN for family exclusion and does not establish identifiability. The supplied public-source plaintext is not recovered text. No Eye input was read, hashed or fitted; this known-text study earns zero owner recovery-gate credit.

**Separately, complete letter actions are not uniquely identifiable in any of the 12 frozen full training plants:** each has a certified different legal action tuple with identical nine-body ciphertext. The selected alternatives change the held-out prediction in 8/12 cases and fall below 98% in 7/12. This disproves unique action/prediction identification in those individual cases; it does not prove a 98% recovery method impossible under source/key priors or estimate a population failure rate.

Owner/orchestrator Tier 1 direction. Conservative UTC start `2026-10-29T14:00:34+00:00`; hard 12600-second measured-awake cap including closeout. Protocol frozen `2026-10-29T14:07:20.808231+00:00`, SHA256 `6be203f9f9cadb810fa1414f4023afcacc310d1706cc44624241a45d694118a9`, before any plant. Latest receipt checkpoint uses 5563.576 charged seconds; CLOCK.jsonl also includes before/after checks for every stage and fit. The Mac never sleeps per owner; charge is max(UTC elapsed, monotonic elapsed).

## Model, inputs and separation

83 sites, 27 English or 30 Finnish symbols. Emit `D[r[a]]`, then `D←D∘S∘T_a`, with an exact product of m transpositions fixed for each named letter. Uniform cells use m8/m16 and one 83-cycle S with an independent reader bank; TC-m16-L3 uses the unchanged step 109 two-class factory with c=.015673386. All actions satisfy universal no-double legality. Same-key reset for every body. The only scientific factory change is a fresh 123000000 namespace; post-seal reference-copy controls match all 16 plant key tuples exactly.

All nine lengths are 98/102/117/101/136/123/118/119/113 (1027 total), with the published shared-opening tree. Arm-A is unchanged: public natural background, 12% substitutions, manufactured opening tree and optional/forced motif copies. Each model has four fresh plants, balanced 2 EN/2 FI. The pilot has four additional m8 plants using only its first three bodies (317 raw characters). The hidden tenth body is a fresh 256-character same-book natural window, encrypted from reset. JOBS.json records all trials; source loaders verify all nine public-book pins. Solver packets contain neither held-out body nor planted key.

`D0=id` fixes only the 83! coordinate gauge. Readers, S and actions remain unknown. TC's c lies strictly between 0 and 1, so its legal support permits every S and every transposition endpoint pair; its nonuniform prior is not a hard constraint. LAW.md proves this and states the gauge, exact transposition-support count and oracle residual certificate.

The solver reads one explicit packet in generated/solver_worktree; answers stay in generated/evaluator. Every primary stage output was SHA-sealed before the evaluator opened a hidden key. This is process-interface separation, not an OS-enforced security boundary; the controller/evaluator is not blind. No key initialization, corpus lookup or language scorer enters the primary solver.

## Stage 1: information and expected slack

The 1027 observations reduce to 918 distinct plaintext-prefix/current-letter observations; 109 shared-prefix copies add no new observation. These are distinct histories, not proved distinct hidden physical states. The output ceiling is 918·log2(83)=5852.286 bits. It is not an independent-information estimate. INFORMATION.json gives every letter's occurrence count, distinct clock positions and distinct prefix/read constraints for every full plant.

|Cell|Language|Requested 414+A·12m recipe bits|Output ceiling minus recipe|Gauge-fixed support upper bits including readers|
|---|---|---:|---:|---:|
|uniform-m8|en|3005.899|+2846.387|2682.083|
|uniform-m8|fi|3293.899|+2558.387|2933.086|
|uniform-m16|en|5597.899|+254.387|4371.933|
|uniform-m16|fi|6173.899|-321.613|4810.697|
|TC-m16-L3|en|5597.899|+254.387|4371.933|
|TC-m16-L3|fi|6173.899|-321.613|4810.697|

The requested recipe count overcounts ordered swap transcripts. Exact distinct T support has 77.886539 bits at m8 and 140.473571 at m16, before no-double conditioning. Even adding an unknown shuffle and injective readers gives at most 2682.083–2933.086 bits for m8 and 4371.933–4810.697 for m16. These are conservative support upper counts, not key entropy or observable-behavior lower counts. In particular, the nominal Finnish m16 deficit is insufficient to invoke the information-shortage bypass. The binding m8 pilot therefore ran. Some rare letters occur only once or are absent entirely; their future-output effects require the post-seal dependency audit rather than treating current-letter output counts as action information.

## Stage 2: binding pilot

The exact Z3 array/bitvector solver enforces permutation S, the uniform single-cycle orbit, injective readers, exact m swap-store layers, inverse actions and universal no-double. A complete plaintext-prefix trie shares opening paths; each observed card is propagated through its last observation. No supplied component, shortened crib, answer hint or incomplete suffix is used. One solver thread, one numerical worker, fixed seed and 1200-second solver budget per fit; 1202-second own-child wall guard includes output overhead. All four plants and two nulls were run with unchanged settings.

|Case|Status|Process seconds|Legal exact training witness|Held-out accuracy from solver|
|---|---|---:|---:|---:|
|pilot_0|unknown|1200.357|0|N/A|
|pilot_1|unknown|1200.402|0|N/A|
|pilot_2|unknown|1200.378|0|N/A|
|pilot_3|unknown|1200.308|0|N/A|
|pilot_0.null|unsat|0.663|0|N/A|
|pilot_1.null|unsat|0.698|0|N/A|

Pilot gate: at least 3/4 exact training witnesses plus both nulls proved UNSAT. Result: **FAIL**. A missing witness after timeout is not an UNSAT result. OUTPUT_SEALS.jsonl commits every primary output; raw search counters, build time and cap reasons are in the manifested outputs. Wrong-plaintext nulls independently shuffle complete bodies, so they can violate reset/shared-opening reader constraints; their rejection does not measure tree-preserving false-crib rejection.

The measured failure point is constraint search: primary model builds took 0.338–0.368 seconds, and the four fits accumulated 71,394,802 conflicts without an accepted witness. SEARCH_SUMMARY.json retains compact build/path/assertion/search counters. No case was rerun or retuned.

## Stage 3: full main

uniform-m8: 0/4 attempted; uniform-m16: 0/4 attempted; TC-m16-L3: 0/4 attempted. Main status is `NOT_RUN_BINDING_PILOT_FAILURE`. No full-cell RUNG PASS or PARTIAL is claimed without an actual recovered key. Full nine-body solver successes, solver held-out accuracy and main null witnesses are unmeasured when the binding pilot stops the run. The 12 full plants were generated before the pilot for Stage 1 counts and the requested post-seal freedom measurement; oracle replays below are not main solver attempts.

The frozen main upper cap is 25 minutes per fit. Because18 such fits plus the pilot cannot all consume that maximum within 3.5 hours, the protocol would divide the remaining research budget equally across all 18 fits and reserve900 seconds for closeout. No budget extension or case rerun occurred.
All 16 planted keys become exposed development data during the oracle audit; the 12 unrun full plants must not be reused as fresh blind tests.

## Constructive residual freedom after sealing

With the planted coordinates/key supplied only to the evaluator, walk every output dependency backwards through all earlier actions. A generating transposition is free only when both endpoints are outside every query at its layer, across all repeated letter occurrences. Enumerate one selected free layer per letter, filter universal legality, and multiply the independent per-letter distinct-action counts. Permutations of unqueried initial-deck labels add a factorial factor. LAW.md gives the proof; RESIDUAL.json gives every per-letter queried-site count, free layer index and exact selected-family count. This reports a lower bound, not all feasible keys or independent freedom for every displayed free layer.

|Packet|Cell|Bodies|Free generating layers|Unresolved initial labels with other components fixed|Certified log2 training-key-class lower bound|Oracle alternative held-out accuracy|
|---|---|---:|---:|---:|---:|---:|
|pilot_0|uniform-m8|3|43|7|87.494|72.2656%|
|pilot_1|uniform-m8|3|67|3|134.300|58.2031%|
|pilot_2|uniform-m8|3|34|0|61.288|91.0156%|
|pilot_3|uniform-m8|3|69|2|136.096|88.2812%|
|main_0_0|uniform-m8|9|4|0|10.520|85.1562%|
|main_0_1|uniform-m8|9|13|0|28.978|100.0000%|
|main_0_2|uniform-m8|9|10|0|28.675|91.4062%|
|main_0_3|uniform-m8|9|10|0|25.731|96.0938%|
|main_1_0|uniform-m16|9|1|0|5.492|99.6094%|
|main_1_1|uniform-m16|9|6|0|24.144|100.0000%|
|main_1_2|uniform-m16|9|6|0|32.698|95.7031%|
|main_1_3|uniform-m16|9|20|0|37.116|100.0000%|
|main_2_0|TC-m16-L3|9|37|7|115.821|65.6250%|
|main_2_1|TC-m16-L3|9|28|0|48.795|100.0000%|
|main_2_2|TC-m16-L3|9|3|0|16.717|96.0938%|
|main_2_3|TC-m16-L3|9|87|18|197.919|87.1094%|

Among 12 full plants, 12 have a nontrivial action/deck alternative in this restricted constructive family; 7 selected alternatives predict below 98%. Every representative re-encrypts every supplied body exactly under a legal exact-m key. Alternative choice is lexicographic, without held-out selection; the representative swaps the first two unqueried initial-deck labels when at least two exist. One unqueried label is forced by permutation completion and is not reported as unresolved freedom. Its accuracy is an oracle identifiability diagnostic, never recovered-key accuracy or gate credit. A matching held-out prediction or a zero log2 lower bound does not prove uniqueness. The independent83! coordinate gauge contributes413.899301 bits of naming ambiguity but no prediction freedom.

CERTIFICATES.json pins the complete alternative keys and held-out difference positions under ignored generated/certificates. A separate export pass reconstructs each key from the compact displayed layer/deck changes, checks its exact-m factorization/legality, and independently physically re-encrypts every training body before sealing it. These finite legal-key witnesses make each non-identifiability claim directly reproducible.

Primary success requires a legal exact training fit and at least 98% held-out ciphertext prediction. Any nonexact residual must have the exact all-word functional-equivalence certificate (synchronized-site BFS, at most 83² pairs); this entails identical predictions for the deterministic model. Merely sharing the training-fit set is not this certificate. Exact held-out prediction is accepted as specified, without claiming universal identification from one finite held-out body.

## Validation, limits and delivery

The independent physical-card encoder/inverse-position decoder verifies 16 supplied-key cases and 17688 characters, with legal keys and exact held-out replay. All 16 random coordinate conjugations also pass the all-word equivalence certificate and physical training replay. 8 tiny full-known-ciphertext SAT comparisons match exhaustive complete-key enumeration, using 15360 legal N5/A 2/m1 gauge tuples. These validate the new encoding; they do not repeat or depend on step 118's audit of step 104 split-and-rejoin counts. All output seals and frozen code pins are checked. FACTORY_CONTROL.json separately verifies the copied step 109 factory.

Four full-size nine-body SMT controls with every key component supplied pass in 2.034–2.508 seconds, covering all three cells and both alphabet sizes. A fifth supplied-key control changes the final ciphertext symbol and is UNSAT in 1.542 seconds. These use an explicitly marked diagnostic copy that additionally fixes swap endpoints; the primary solver and frozen worktree copy remain byte-identical. Both pilot nulls also have independent reset-prefix impossibility certificates (plaintext pair prefix0 versus ciphertext prefix24). VALIDATION.json records these checks.

Search failure and oracle alternative keys do not recover unknown plaintext, supply a new cipher SIGNAL, promote Tier 2, exclude a family or change the owner's98%+proven-equivalence gate. Frozen null rejection is limited to independently shuffled plaintexts. The main cohort is not a passed recovery campaign. Future work needs a stronger constraint search and separate evidence for prediction identifiability.

Every task output, explicit cache and temporary path is repository-local. No package installation, game/saves/login, contact, external research posting, system/power change, power/event-log audit or other-process intervention occurred. macOS refused nice -n10; lower scheduling priority is unconfirmed, while one-worker/one-thread limits were maintained. Initial filename-only results discovery was broader than the exact-path rule; no restricted contents were exposed. DEVIATIONS.json records both limits and the conservative null/equivalence readings. Historical receipts and all shared ledger/map files remain unchanged. Only this report, task receipts/code and step 123 pending rows are owned writes.

Reproduction: results/known_text_deck_rung_20261029/REPRODUCE.md. Compact evidence: protocol.json/.sha256, CLOCK.jsonl, INFORMATION.json, PILOT.json, MAIN.json, RESIDUAL.json, VALIDATION.json, FACTORY_CONTROL.json, SUMMARY.json, PROVENANCE.json and GENERATED_MANIFEST.json. Bulk stays ignored.

NEXT: Benchmark full-size m8 action recovery with S and the reader map supplied.
