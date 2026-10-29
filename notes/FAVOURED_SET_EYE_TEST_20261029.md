# Frozen favoured-label Eye test — October 29, 2026

**NO FLAG. No readable text appeared; no decryption was attempted.** The sole authorized Eye measurement is **T = 0.048794263813243866**, below the frozen strict cutoff **0.08167097614201096**. Its empirical NO-FLAG likelihood ratio is **0.5862 for TC+BE(3)** against the pooled uniform controls, **0.9741 for Hb**, and **1.0948 for O3**. This is modest, source-dependent discrimination, not an exclusion of keyed label preference or evidence about plaintext, key bits or physical sites. Tier1 reading: **UNCLEAR** for the broad preference hypothesis.

Step149, lane4, owner/orchestrator direction. Conservative UTC start **2026-10-29 14:41:38**; hard cap10,800 measured awake seconds including closeout. The owner states this Mac never sleeps, so all UTC elapsed time is charged. Stage4 finished **14:49:19.540542 UTC**, at **461.541 charged seconds**. Before/after stage checkpoints are in [CLOCK.jsonl](../results/favoured_set_eye_test_20261029/CLOCK.jsonl). Computation was sequential, with one active worker and numerical/runtime pools1; no subagents or detached helpers.

## Stage0: binding saved-packet precheck

Selection was fixed before fresh packets: first8 uniform and first8 TC validation packets in step127 file order, read only through exact lane6 paths. All four source/estimate files authenticated against step127's committed size/SHA manifest. The unchanged imported step127 `calc` reproduced **16/16 complete saved estimates exactly**, including masks, selections, held-out counts, T and historical random-subset p. Maximum T difference0, within1e-12; old calibrated decisions matched16/16.

The new frozen rule averages over every top41 selection at a tied count boundary. Labels above the boundary have weight1, labels below weight0, and each tied label has weight `(41-number_above)/number_tied`. Held-out hits are summed as exact rational numbers before the final float conversion. This is permutation-equivariant, including ties, and retains the original packet, mask and four numeric folds.

At the old tau0.04940309181933217, **1/16 flags flips**: uniform ordinal7, trial127020007, changes from T0.056252406887825346/FLAG to T0.04763887430168995/NO FLAG. The selected16 have4 old versus3 new flags. Fixed affine label renamings preserve all16 new scores exactly. [PRECHECK.json](../results/favoured_set_eye_test_20261029/PRECHECK.json) hashes the old/new code, tau and tie rule; combined seal `e2a5e106a9906a8ee77780851bf5019ad5f60aae108ca86108d5f20cfbf7c1d6`.

## Stage1: source-mix threshold, sealed before pilot

The full synthetic protocol and all job IDs/code/book pins were sealed at **14:45:53.993 UTC**, before fresh packets; SHA256 `5d0eb2a5063c29c1b1a961f7059a9bc0d8e3e0b0658de6b8d3352c8469668f9f`. The tie-rule flip required recalibration. Fresh256 uniform-m16 packets use85 default armA,85 BE(3),86 maximum-agreement armE. Exact three-way equality is impossible for256; the single extra packet was assigned to E before generation. The total allocation is128EN/128FI across all9 pinned books. This named-arm mix brackets repetition; no new Eye-based source matching or tuning occurred.

The **5% upper-tail** rule is ascending order statistic244=`ceil(.95*256)`, with **strict T>tau**. It gives tau **0.08167097614201096**,12/256 training flags. Calibration T ranges −0.0621507367721677 to0.13415817691688298, median0.012478714826461956. This is a newly specified5% cutoff, not step127's older255th-order cutoff. [THRESHOLD.json](../results/favoured_set_eye_test_20261029/THRESHOLD.json) and its seal were written at14:46:04.134 UTC, before pilot generation.

Source armA is the unchanged step109/121 source, shared across all current families. BE(3) overwrites3 letters immediately after each fork2,5,9,20,24 in a uniformly chosen child, using an inclusive same-book fragment start; later descendant blocks overwrite earlier blocks. Only complete plans violating the required opening tree are rejected. ArmE retains maximum agreement except mandatory fork differences. No score-based source rejection, reweighting or replacement occurred. Uniform uses the historical K m16 factory; TC uses step109 m16/L3/c0.015673386; Hb uses step119 m20/strength1.6; O3 uses step124 cross_mean0.854198803. Historical RNG domains remain part of these laws; fresh disjoint trial IDs and BE edit namespace are149,000,000-based. These are supplied-key synthetic studies, not unknown-key recovery.

## Stage2: binding power pilot

Fresh independent32 TC-m16-L3+BE(3) and32 uniform-m16+BE(3) packets,16EN/16FI per arm, passed all required conditions:

| Binding requirement | Observed | Pass |
| --- | --- | --- |
| TC flags≥12/32 | **15/32** | Yes |
| Uniform flags≤4/32 | **0/32** | Yes |
| One-sided Fisher exact p<.01 | **0.0000035464284535814147** | Yes |

The table is `[[15,17],[0,32]]`, alternative greater. Packet estimates were sealed before the count comparison. No cutoff or solver adjustment followed this pilot. [PILOT.json](../results/favoured_set_eye_test_20261029/PILOT.json).

## Stage3: fresh family calibration and pre-registered reading

Each cohort has128 fresh packets,64EN/64FI, disjoint seeds and all9 books. Exact two-sided Clopper–Pearson95 intervals are per-packet, conditional on these source/key priors and allocations.

| Family/source | Flags/128 | Rate | CP95 |
| --- | ---: | ---: | --- |
| TC+BE(3) | **60** | **46.875%** |38.003–55.895%|
| Uniform+BE(3) | **0** | **0%** |0–2.841%|
| Hb+BE(3) | **15** | **11.719%** |6.709–18.591%|
| O3+BE(3) | **1** | **0.781%** |0.020–4.276%|
| Uniform armE | **24** | **18.750%** |12.398–26.602%|

**O3 is itself a preference construction**: all readers occupy a keyed41-site class initially holding41 favourite labels, with sparse cross-class transfers. Pooling it as a non-preference control would misdescribe its code. The pre-draw protocol therefore defines the non-preference pool as **uniform+BE(3) plus uniformE**,24/256=9.375%, CP95[6.0994%,13.6278%]. Both uniform cohorts have equal weight. The elevated E flag rate shows source agreement can trigger this statistic; the low O3/Hb rates show it is not sensitive to every preference mechanism.

The empirical reading table, fixed before Eye access, is `P(outcome|family)/P(outcome|pooled uniform)`, with unsmoothed finite-cohort frequencies. Zero observed flags do not prove a population probability of zero. These are conditional frequency ratios, not posterior family odds, and their estimation uncertainty is material.

| Family/source | LR(FLAG) | LR(NO FLAG) |
| --- | ---: | ---: |
| TC+BE(3) |5.000000|**0.586207**|
| Uniform+BE(3) |0.000000|**1.103448**|
| Hb+BE(3) |1.250000|**0.974138**|
| O3+BE(3) |0.083333|**1.094828**|
| UniformE |2.000000|**0.896552**|

[FAMILY.json](../results/favoured_set_eye_test_20261029/FAMILY.json) and all640 estimates were sealed before the reading table. Stage3's frozen completion gate was legal, complete, scored packets; no additional family-rate criterion was invented after calibration.

A separate scalar counter recounted **all960 fresh synthetic scores and rational held-out hits exactly**, with0 score error and identical flags. Forty-eight additional fixed renamings pass. Separate inverse/scatter state checks recover24 supplied-key packets/24,648 characters,4 per family/source combination including default uniform. Hb uses step119's unchanged causal transition/RNG and an additional scatter implementation. This is a second implementation by the same executor, not a second-agent review. [AUDIT.json](../results/favoured_set_eye_test_20261029/AUDIT.json).

## Stage4: one frozen Eye reading

[PREREG.json](../results/favoured_set_eye_test_20261029/PREREG.json), final SHA256 **`7a1780bf86f22ba61014d20973f6c0db2140773f163add7ef1d48eee265df31b`**, was sealed at **14:49:14.380 UTC**, before the only raw access at14:49:19.526 UTC. It includes both numeric LR columns, all prerequisite passes, masks, folds, runner hash and the exact packet mapping.

The one packet takes `messages[name].values[1:]` from the published c1 data, in raw-key order **east1,west1,east2,west2,east3,west3,east4,west4,east5**. Lengths are98,102,117,101,136,123,118,119,113. The opening mask is24,24,24,5,9,5,20,20,20, retaining876 positions including repeat endpoints. Numeric held-out folds remain **[0,1,2], [3,4], [5], [6,7,8]**; masks are not recomputed after exclusion.

An I/O metadata error in the initial controller used display shorthands as raw JSON dictionary keys and transposed the third-pair display aliases. The final preregistration expands the raw keys explicitly, and labels the canonical display order E1,W1,E2,W2,E3,W3,E4,W4,E5. **No packet order, numeric fold, statistic, threshold, seed or reading-table value changed.** This correction was made without opening the ciphertext; the published `related_text_models` name constant determines it. The original preregistration/seal are preserved under ignored generated storage and hash-listed. The original controller was not edited; [eye_once.py](../results/favoured_set_eye_test_20261029/eye_once.py) is the pinned runner. No failed raw read occurred.

Held-out hits are exactly **7132/15**, giving **T0.048794263813243866**, **NO FLAG**. The atomic attempt marker prevents a second invocation. Exactly one raw packet read and one statistic invocation occurred; no Eye decoder, secondary statistic, label-set optimization or rethresholding was run.

| Family/source | Synthetic T below Eye /128 | Equal | Above | Eye empirical percentile |
| --- | ---: | ---: | ---: | ---: |
| TC+BE(3) |54|0|74|42.1875%|
| Uniform+BE(3) |128|0|0|100%|
| Hb+BE(3) |58|0|70|45.3125%|
| O3+BE(3) |103|0|25|80.46875%|
| UniformE |52|0|76|40.625%|

These authorized ranks describe the same single statistic and do not add a new significance test. The Eye is above this finite uniform+BE(3) cohort despite NO FLAG under the source-mix cutoff. This underscores the dependence on the assumed source mixture; it cannot be turned into a post-result alternate cutoff or a new SIGNAL. Weighted favoured-label memberships are not interpreted as key bits, sites or plaintext. No selected label set is used for inference. [EYE.json](../results/favoured_set_eye_test_20261029/EYE.json).

## Preservation and delivery

The owner's **98% plus proven ciphertext equivalence** recovery gate remains unchanged and unattempted. No fitted cipher/key search or recovery credit is claimed. Published all-nine geometry, repetition and older scalar/calibration facts were prior information; this measurement is not an independent held-out Eye discovery.

All writes, temporary files and caches are confined to this task's repository paths. Lane6 saved synthetic packets, lane9 Hb code and lane1 public books were read through exact paths; no other clone was modified. No private fixture, scratch traversal, historical Eye plaintext answer, game/save/login access, download/install, contact, external research post, other-process intervention, system/power-setting change or event-log audit occurred. Shared ledgers/maps/README/AGENTS and other pending files remain untouched. The shell's bare `python` alias was absent; all actual Python stages used the provided venv's absolute interpreter.

Compact reproducibility, pins and ignored-bulk hashes: [REPRODUCE.md](../results/favoured_set_eye_test_20261029/REPRODUCE.md), [PROTOCOL.json](../results/favoured_set_eye_test_20261029/PROTOCOL.json), [GENERATED_MANIFEST.json](../results/favoured_set_eye_test_20261029/GENERATED_MANIFEST.json). Lane1 handoff: [step149_IDEAS_ROWS.md](pending/step149_IDEAS_ROWS.md). Staged artifact-budget and delivery checks are recorded in CHECKS.json; no research-map build was run.

NEXT: Develop a favoured-label score conditioned on cross-body agreement, then gate it on fresh uniform armE and TC+BE(3) packets.
