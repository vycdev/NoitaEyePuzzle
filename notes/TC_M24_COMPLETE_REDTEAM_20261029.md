# Step 175: informed m24-L3 reconstruction and fresh synthetic cohort

The fresh synthetic TC cohort reached the ordinary-core numerical thresholds: 100/256 corners and 71/256 triples, with one onset corner and zero onset corners inside the D66 shape region. **The requested binding preparation was incomplete**, however. The timestamped `PRECHECK_PASS` verifies the stated packet/score component checks, but the pre-draw rehearsal did not exercise the exact complete pilot, main sealing, eight-pair replay and final-delivery commands end to end. A supplemental transcript validator was also implemented after the scientific run. The user explicitly disallowed a complete-freeze claim after late scientific implementation changes. The cohort is therefore descriptive, not a fully binding fresh confirmation. Its sealed data and original receipts are retained without regrading. No readable Eye text appeared; only synthetic data were processed.

## Setup and independence

Started 2026-10-29 15:49:02 UTC; clock checkpoints in `CLOCK.jsonl`, using UTC elapsed as the awake-time proxy on the specified never-sleeping Mac. Pools were limited to one; no Eye arrays, maps, caches or pair tables were read, and no unknown-key fit or recovery gate was attempted. The ledger/map overlap check identified the prior selected screen and the incomplete step143 attempt; the shared ledger and map were not edited.

[FACTORY_SPEC.md](../results/tc_m24_complete_redteam_20261029/FACTORY_SPEC.md) specifies RNG salts and ordering, the reader/base cycle and discarded draws, region and deck construction, 24-transposition rejection, composition, framing, and paired control. This is an **informed** reconstruction after reading historical code. It implements the full factory and physical codec in task-owned code without calling producer `makeKey` or codec. The shared RNG, public arm-A source, C6 measurement, detector, and card remain dependencies; scatter decoding and return counters are separate implementations. This is not blind or fully independent source/detector validation.

All 118 recorded producer dependency entries and 17 producer bulk manifest entries matched their size and SHA256; producer protocol hash matched. The first eight saved TC m24-L3 and eight uniform m24 pilot packets matched in full, including source, key, transcript, ciphertext and scalar fields. Saved card values and structure statuses matched; independent physical scatter decoding, 64-lag recount, and D66 fixtures passed. The runtime-read inventory and hashes are in `RUNTIME_PINS.json`; worker file-read capture includes the two lazily loaded producer protocols and all nine public books. Replayed source and scoring used the original producer adapters, without mixing the later source namespaces.

The original component receipt is `PRECHECK.json`. `GATE_AUDIT.json` corrects its scope: the component tests do not establish the requested complete rehearsal. No scientific mismatch was observed. The original protocol, pilot, sealed outputs and validation receipt are preserved as executed.

## Frozen pilot and fresh cohort

Before fresh draws the model, code, namespace 175000000, balanced book/trial lists, thresholds, sign seed and budgets were pinned in `PROTOCOL.json`. The prewritten capability calculation used **selected-screen planning rates**, not unbiased population estimates: P(corner count ≥64) = 0.99999999928 and P(triple count ≥40) = 0.99999999694; the conservative joint union-bound lower bound is 0.99999999622. The paired sign test's minimum attainable p is 0.0001.

The 64 paired pilot comprised 32 English and 32 Finnish trials. Both upward paired tests passed (b p=0.0001, C6 p=0.0001, 9,999 fixed sign vectors with inclusive add-one). Each of the six structure hits exceeded 7 in each arm; no guards or doubles occurred. These tests address bias/structure and throughput, not E8 success or equality with step134's selected rates. Main packets and scores were sealed at 15:52:44 UTC before aggregation; the SHA256 and sizes are in `SEAL.json` and the generated manifest.

| Arm and language | n | corner | triple | onset corner ≤.227 | onset + D66 |
|---|---:|---:|---:|---:|---:|
| TC all | 256 | 100 | 71 | 1 | 0 |
| TC English | 128 | 47 | 33 | 1 | 0 |
| TC Finnish | 128 | 53 | 38 | 0 | 0 |
| Uniform all | 256 | 4 | 2 | 0 | 0 |
| Uniform English | 128 | 3 | 2 | 0 | 0 |
| Uniform Finnish | 128 | 1 | 0 | 0 | 0 |

For TC, exact 95% binomial intervals for the proportions are corner [0.3305, 0.4533], triple [0.2234, 0.3365], onset [0.000099, 0.02157], and onset+D66 [0, 0.01431]. The paired uniform intervals are [0.00427, 0.03952], [0.000948, 0.02793], [0, 0.01431], and [0, 0.01431]. All count intervals, including language strata, are in `CONFIRM.json`; exact structure intervals and book counts are in the explicitly late `POSTHOC_AUDIT.json`. The nine-book counts were 43,43,42 for the three English books and 21–22 per Finnish book in each arm.

The six TC scalar central-95 intervals and S2 interval contain the published targets, all six structure counts exceed 26, and doubles/guards are zero. Thus **ordinary core is met descriptively**. S2 median is 62, central 95% [25,114]; E8 median is 0.6296, central 95% [0.3043,0.8533], excluding .227. Current v3 consequently fails E8 containment; v4 is not reachable under its full cohort requirements, with 0/256 onset+D66 versus the required five. The sole onset case, trial 175200084, has E8=7/36, D66=8.37777 (cutoff 7.814727903251179), and does not satisfy the C6 triple cutoff. The exact 15/66 onset sensitivity gives the same 1/256 and no flip identities. Undefined E8 count was zero.

The five pooled TC lag rates are 0.193115, 0.076470, 0.043416, 0.018921, 0.013794; uniform rates are 0.200629, 0.080729, 0.043104, 0.015374, 0.012414. Provisional v5 is **cohort containment only**, with step155's count fractions and bin-centre slope; all four published marginal constants fall outside the TC central-95 intervals. No packet-level v5 rule is asserted. Complete distributions, central intervals, structure counts, language tables and control results are in `CONFIRM.json`. Neither improved m16 performance nor equal rates to step134 is claimed; a selected-cell result and its planning rates remain conditional on the fixed source and prior.

## Validation, limitations and reproduction

The frozen validator checked 32 predetermined main records (16 per law) for physical scatter decode, action permutations, reader/no-double legality, six scalar values, C6, S2/E8, all 64 lag counts/opportunities and D66. Eight paired seeds (16 records) replayed exactly. The pre-draw pinned code and runtime hashes matched after the scientific commands. A *late supplemental* audit reconstructed all 24 accepted transpositions in each of 16 TC validation keys and checked U=S∘T, regional partition and deck placement. This is useful evidence, but it does not repair the missed pre-draw full rehearsal or the complete-freeze requirement. `GATE_AUDIT.json` gives the binding status. No cipher-family exclusion, new cipher signal, actual-input run, or owner-gate credit follows.

See `REPRODUCE.md`, compact JSON receipts, task-owned helpers and `GENERATED_MANIFEST.json` under `results/tc_m24_complete_redteam_20261029/`. Bulk synthetic files remain ignored. The selected screen's historical 55/40/0 of 128 is context only and is not pooled with this cohort.
