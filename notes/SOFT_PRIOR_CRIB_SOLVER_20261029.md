# Soft source-prior ciphertext-only rung: calibration stops at N=11

Step 157, lane 5, owner/orchestrator Tier 1. **TOO WEAK under the requested strict key-ranking calibration: 2/8, requiring 7/8.** No readable text appeared. The binding stop was followed: **no recovery plants or nulls were generated or searched**, and N=17 was not attempted. This is not a failure of the owner’s 98%-plus-proven-equivalence plaintext gate, which was never run.

The main reason is identifiable: 114 wrong-physical-key control outputs decode to exactly the planted plaintext and therefore tie every source-only score. Of those, 111 have a stronger all-plaintext action-graph equivalence certificate. All six positive-source control outputs with different plaintext score below the truth. Thus the strict physical-key comparison fails without establishing that the soft source law fails to identify plaintext. No cipher-family exclusion, Eye claim, SIGNAL, or Tier 2 promotion follows.

## Precheck, scope and freezing

The conservative start is **2026-10-29 15:02:59 UTC**. CLOCK.jsonl uses a persisted monotonic baseline, including setup time, against the 12,600-second cap. The Mac never sleeps according to the task environment; no power/event logs were consulted. Checkpoints precede and follow every stage and each calibration case.

The unchanged step-142 generator regenerates **4/4 N=11 packets and all four full keys exactly**, matching historical ciphertext-packet hashes and the complete historical answer-file hash. Its reset-word fixture regenerates exactly, and data-only action propagation again recovers **14/14 entries**. No historical script or receipt was written. [PRECHECK.json](../results/soft_prior_crib_solver_20261029/PRECHECK.json), [MODULE_PINS.json](../results/soft_prior_crib_solver_20261029/MODULE_PINS.json).

N=11 uses A=4, two transposition factors per letter, nine bodies of lengths 13,14,16,13,18,16,16,16,15: **137 characters per plant**. The unchanged reduced generator samples an anonymous uniform common base, not a natural-book window. Its mandatory motif is scaled to 3–4 symbols, offsets 4/5; BE(3) is scaled to one-symbol blocks. Consequently a book-trained order-2 language term would be mismatched and was omitted. This experiment is not a new natural-source or full-size TC result.

The original protocol and implementation were sealed at 15:12:14 UTC, before the first fresh draw:

`893c38310e2ec263a4aab90d695c65ec68c41e7605a3217f3c02deab5d89da4d`.

That attempt stopped during control construction on excluded development case **157000000**, before completing any calibration case. At t=6, 20,000 draws found no legal one-factor physical alternative preserving every body prefix; 12,207 legal draws were examined. This is a bounded sampler exhaustion, not a proof that no such key exists. Earlier prefix controls had been constructed but no 64-control case was evaluated. The failed implementation attempt and original seals are preserved in [CALIBRATION_CONSTRUCTION_FAILURE.json](../results/soft_prior_crib_solver_20261029/CALIBRATION_CONSTRUCTION_FAILURE.json).

The replacement control protocol changed only prefix lengths to t=1,2 and excluded that development case. It retained the exact score, hill climb, success rule, search and budget. It was sealed at **15:13:35.925 UTC**, before drawing eight new tags **157000100–157000107**:

`e24a188e3f0cb9d42cb36f26d0e6cdeb88fd5e17f197b9ed7d9838d62818bb99`.

This construction repair is explicitly disclosed; the first attempt is not silently treated as the frozen replacement suite. [PROTOCOL.json](../results/soft_prior_crib_solver_20261029/PROTOCOL.json), [PROTOCOL_SEAL.json](../results/soft_prior_crib_solver_20261029/PROTOCOL_SEAL.json), [PROTOCOL_V2.json](../results/soft_prior_crib_solver_20261029/PROTOCOL_V2.json), [PROTOCOL_V2_SEAL.json](../results/soft_prior_crib_solver_20261029/PROTOCOL_V2_SEAL.json).

## The one score

For a legal key K and full ciphertext C, the score is

`log π(K | C) = constant + log P_source(decode_K(C))`.

An incomplete physical decode, illegal action tuple, wrong opening tree, or zero-probability source text scores minus infinity. Readers are injective; every action has the required common-S/two-transposition representation and obeys universal no-double. Every ciphertext label is replayed, including all cross-clock equalities. This uses a uniform prior on legal factorized keys; it is **not** the original nonuniform TC key-sampler posterior.

The implementation marginalizes the common base, .12 replacement indicators and replacement letters, uniformly distinct fork-child letters, motif length/starts/shared tokens, and BE child/token choices. For fixed motif assignments, independent column factors can be multiplied; summing assignments and placements gives the exact reduced-source likelihood. No true base, edited child, motif, copy placement or equality mask enters the score. The generator’s final opening-tree rejection normalizer is the same for every candidate key at fixed N and can be omitted from ranking. At N=11 the one-symbol BE clocks are distinct, and required motif copies do not overlap.

Before any fresh draw, 160 independently enumerated column-probability checks agree within **2.78e-17**. Five exhaustive toy-column normalization checks sum to one within 1.4e-15. The four historical source likelihoods are finite and invariant under a global letter permutation. [VALIDATION.json](../results/soft_prior_crib_solver_20261029/VALIDATION.json).

## Binding wrong-key calibration

Each fresh plant has **64 distinct starting physical keys**: 16 prefix controls, eight each at t=1,2, plus 48 short steepest-ascent hill climbs, sixteen each starting with 1,2,4 corrupted transposition-factor entries. A factor entry is one endpoint pair; changing just one cell of a permutation cannot preserve legality. Actual terminal action-cell Hamming ranges are reported below. Readers and S remain at their true values for these calibration probes; they are not ciphertext-only recovery trials.

Hill climbs scan every legal single-factor replacement, accept only strict improvements, allow at most three moves, and perform a final full scan. The exact true physical tuple is blocked, so “local optimum” means no improving single-factor neighbor in that wrong-key domain. **384/384** terminal hill-climb outputs have that certificate, across **124,713 score/decode evaluations** and 484 neighborhood scans. Repeated terminal optima are allowed: there are **467 distinct terminal physical keys across the separate case sets**, rather than 512 distinct terminal keys. No independence or population error-rate claim is made.

| Fresh case | True log score | Complete wrong decodes /64 | Positive-source controls | Same-text ties | True strictly best |
|---|---:|---:|---:|---:|---|
| 157000100 | −94.378263 | 27 | 26 | 25 | No |
| 157000101 | −103.726202 | 27 | 26 | 24 | No |
| 157000102 | −91.242907 | 0 | 0 | 0 | Yes |
| 157000103 | −79.837298 | 3 | 3 | 3 | No |
| 157000104 | −73.086095 | 23 | 21 | 21 | No |
| 157000105 | −73.711598 | 0 | 0 | 0 | Yes |
| 157000106 | −92.245092 | 18 | 16 | 16 | No |
| 157000107 | −79.528103 | 28 | 28 | 25 | No |

Of 512 control outputs, **386 fail complete hard decoding**, six complete decodes have zero source probability, 114 are identical-plaintext ties, and six produce source-positive different text. **Zero wrong-key outputs beat the truth.** The two strict-win cases have no complete wrong decode at all, so they supply no soft-score discrimination evidence. [CALIBRATION.json](../results/soft_prior_crib_solver_20261029/CALIBRATION.json), [CALIBRATION_CONTROLS.json](../results/soft_prior_crib_solver_20261029/CALIBRATION_CONTROLS.json).

| Initial corrupted factors | Hill-climb controls | Full decodes | Positive source | Same-text ties | Pooled median gap, true minus wrong | Median among finite gaps | Terminal changed action cells |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 128 | 69 | 69 | 66 | 0 | 0 | 3–4 |
| 2 | 128 | 34 | 33 | 32 | +∞ | 0 | 3–8 |
| 4 | 128 | 5 | 5 | 4 | +∞ | 0 | 7–16 |

The frozen extended-real gap-growth rule passes: 0,+∞,+∞ is nondecreasing with a strict 1-to-4 increase. This growth is driven by hard decoding failures; **finite-gap medians remain zero at all three levels**, and initial pre-hill-climb medians are +∞ at all levels. It does not show progressively stronger finite source separation. The separate mandatory 7/8 strict-best rule fails at **2/8**, so the combined calibration is **TOO WEAK**.

## What fails to separate, and what remains unknown

For the 114 identical-plaintext outputs, every opening, substitution, motif-copy and BE contribution is identical. No source-only term can break those ties. A planted action graph has reader-reachable set R obtained by closing all reader sites under every action. If a candidate has the same readers and agrees with every planted action on R, then every possible read path stays in R and its outputs agree for every plaintext. **111/114 tied outputs** satisfy this stronger certificate. The other three are certified only for the observed packet by exact full re-encryption; no all-plaintext equivalence claim is made for them.

The six source-positive different-text controls are lower by **12.313–35.523 nats**, with anonymous character accuracy **70.80–93.43%**. They are oracle-initialized calibration controls, not recovered plaintexts. They are too few and too locally selected to establish general plaintext identifiability. The requested strict physical-key test therefore stops the task, while the owner’s equivalence-aware plaintext question remains open. [AUDIT.json](../results/soft_prior_crib_solver_20261029/AUDIT.json).

Independent JavaScript label-to-position replay verifies **512 legal control keys**, 126 complete wrong-key re-encryptions, all eight true packets, and **18,358 physically re-encrypted characters**, with no differences from Python decoding. All seven positive-support class-partition reconstructions pass for each complete alternative: **882/882** checks. These are certificates for constructed equivalences, not full equivalence-class counts. [INDEPENDENT_REPLAY.json](../results/soft_prior_crib_solver_20261029/INDEPENDENT_REPLAY.json).

## Recovery and null disposition

| Rung | Plants searched | Recoveries / accuracy | Nulls searched | Reading |
|---|---:|---|---:|---|
| N=11 | 0 | Not measured | 0 | NOT RUN: binding calibration TOO WEAK |
| N=17 | 0 | Not measured | 0 | NOT RUN |

The protocol froze a one-thread CP hard-core witness enumeration with posterior beam width eight, 900 seconds per case, at most 64 distinct physical witnesses, and four opening/isomorphism-preserving body-specific label-shuffle nulls. None ran. The threshold formula was frozen before calibration; its computed value is −104.726202 nats, explicitly **unusable because calibration failed**. There is no null readability/false-positive result and no search-versus-true score gap to report. Zero attempted trials must not be described as zero null witnesses out of four. [RECOVERY.json](../results/soft_prior_crib_solver_20261029/RECOVERY.json).

## Preservation and delivery

Only the named step-142 synthetic artifacts, this task’s new generated files, repository instructions, and the exact prior-task ledger/map match were read. No step-123 or step-147 output informed the work. No Eye data was read, hashed or fitted; no scratch/private fixture, historical Eye answer, game/save/login, download, install, contact, external post, other-process intervention, system/power setting or event log was used. Numeric work used one process and one thread. Both task child processes exited; no helper remains.

Shared README, IDEAS, AGENTS and research-map files remain untouched. The lane-1 handoff is [step157_IDEAS_ROWS.md](pending/step157_IDEAS_ROWS.md). Compact code/seals/tables are committed; bulk keys and packets stay under ignored task-local generated storage with [GENERATED_MANIFEST.json](../results/soft_prior_crib_solver_20261029/GENERATED_MANIFEST.json). Exact commands are in [REPRODUCE.md](../results/soft_prior_crib_solver_20261029/REPRODUCE.md). Historical module and both implementation seals still match after auditing.

Calibration stopped at **651.357 awake seconds**, 15:13:50 UTC. Post-calibration audit, documentation, artifact-budget validation, commit and push remain charged to the same 3.5-hour cap; final closeout timing is recorded in SUMMARY.json and CLOCK.jsonl.

NEXT: Calibrate this frozen source posterior on distinct plaintext equivalence classes using complete-decoding wrong-key controls at N=11; retain exact re-encryption and fresh matched nulls before any recovery rung.
