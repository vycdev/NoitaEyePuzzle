# Weighted alignment — October 29, 2026

**No readable Eye text appeared. The weighted scorer passes passage retention but fails the fresh synthetic power gate, so the held-out main study and Eye read are not run.** The 16–23-character repeat recall is 0.00%, below the required 80%. The matched-control discovery fraction is 43.45%. At the single frozen edge threshold **tau = 0.8**, cycle3 precision/recall are **92.38%/53.15%** and full-XGAK **91.23%/59.38%**. Equal-detector-recall precisions are 91.55%/90.68%, compared with the exposed historical 90.3% direct-edge baseline and the fresh baselines below. No recovery gate, cipher exclusion, readable candidate, new cipher SIGNAL or Tier 2 promotion follows.

Owner/orchestrator Tier 1. UTC start **2026-10-29T03:37:43Z**, hard limit 10,800 measured awake seconds including delivery. This checkpoint charges 846.79 seconds. The never-sleep Mac uses monotonic elapsed plus conservatively charged initial UTC time; all waits and checks count. [Clock baseline](../results/weighted_alignment_20261029/CLOCK_BASE.json), [stage checkpoints](../results/weighted_alignment_20261029/CLOCK.jsonl).

## Freeze and input boundary

[PROTOCOL.json](../results/weighted_alignment_20261029/PROTOCOL.json) froze at **2026-10-29T03:41:00.421543+00:00**, SHA-256 **`582a9d38af96ca7d3ad10119fb94f12a07c29abeb474e02088a7b11540340c84`**, before any new synthetic result and before any Eye message/map data packet was opened. Named method notes and their already-published window/count summaries were read during setup; the task itself exposes E1 lag 28 and the earlier precision results. This is not a pristine target holdout. No Eye message or map JSON was opened at any stage of this run. The old ciphertext, private fixture and historical answers were not read or hashed.

The source is unchanged step-68 eye-matched R1 p=.6: one public-source motif, capped at 30 characters, copied at lags 30/35 in bodies 1/2, with remaining R1 memberships retained. The short variant adds two to four independent phrase pairs of lengths 12–23, across or within bodies, reserving all openings and existing copies. Whole-plan geometry selection precedes encryption; it never conditions on detector output. **Both variants fit 200/200 plans**, each on the first extra-plan attempt, so no shrink rule is used. [Packing](../results/weighted_alignment_20261029/PACKING.json).

Fresh IDs are 12,100,000–12,100,015 for training, 12,200,000–12,200,015 and 12,201,000–12,201,015 for planted power trials, and 12,202,000–12,202,015 and 12,203,000–12,203,015 for controls. They are disjoint from steps 66–68. Sixteen training plants contain eight cases per mechanism; power uses **16 fresh plants and 16 fresh controls per mechanism**, 64 packets total. Controls have the same source tree and cipher law with no inserted motif or short repeats; natural accidental repeats remain. Every generated packet passes supplied-key decode, lengths, exact opening relationships, copy integrity and no-adjacent-double checks. Training/power cover 16,432/65,728 artificial characters. This is known-source validation rather than a blind plaintext-recovery campaign.

The production generator's read guard rejects Eye/private paths and records the actual named source/code reads. It was added after packing; the historical synthetic adapter's existing audit independently documents its input boundary. [Training reads](../results/weighted_alignment_20261029/IO_training.json), [power reads](../results/weighted_alignment_20261029/IO_pilot.json), [historical adapter audit](../results/repeat_map_redteam_20261029/SYNTHETIC_IO_AUDIT.json). No broad results/raw/truth/scratch search occurred. The stated Python executable was absent from the shell PATH; the installed venv Python was used by absolute path, with no package installation or download.

## Scorer and training

For every pair/offset, including self-lags at least eight, compare aligned ciphertext position-pairs separated by 2–31 columns. Four outcomes distinguish neither side repeating, both repeating, left-only and right-only. Training estimates their probabilities under explicitly planted repeats versus unrelated windows separately for cycle3 and full-XGAK, with Jeffreys half-count smoothing. The latter permits contradictions rather than asserting perfect bijectivity. The two mechanism log-likelihood ratios are averaged for the mechanism-unknown scorer. Distance one is omitted because both laws already forbid adjacent doubles. All scoring is invariant under a common ciphertext-label permutation.

The compiled scanner maximizes the sum of internal position-pair log-likelihood ratios over **every ungapped interval of length 12–64**, at every eligible diagonal. It retains positive intervals optimal for both their start and end; inverses are represented once. Each physical edge uses its highest-scoring covering interval. The implementation scores one canonical orientation of each pair and positive self-lags, rather than separately rescoring inverses. Learned left-only/right-only probabilities are not forced equal, so inverse scoring would not be numerically identical. This is a scope limitation relative to the task’s literal all-ordered-pair menu; the measurements describe the frozen canonical scorer, not an exhaustive two-direction scan. A ridge logistic model converts window score, score density, incident column score, length, literal equality rate and consistency/contradiction density into an edge probability. Coefficients, standardization and thresholds use training only. These are empirical candidate-domain probabilities conditional on the source prior, not universally calibrated beliefs about Eye plaintext.

The first attempt re-finds **515/526 = 97.91%** historical-detector passages on the 16 training plants. A re-find is a same-offset candidate covering at least 95% of the detector span and no more than twice its length; this test is before posterior filtering, not a claim of 95% recall above the discovery line. The frozen one-repair rule is unused. [Stage 1](../results/weighted_alignment_20261029/STAGE1.json), [likelihoods](../results/weighted_alignment_20261029/LIKELIHOOD.json), [calibration](../results/weighted_alignment_20261029/CALIBRATION.json).

The training-only rule selects **tau = 0.8** and an alignment mean-posterior discovery line of **0.975**. No grid threshold attains the preferred 92% precision at 50% recall in both mechanisms; the predeclared fallback selects the best minimum precision among thresholds retaining 50% recall in both. Alignment scores are means of their constituent edge probabilities; these means are not themselves calibrated alignment probabilities. The line reaches 169/185 = 91.35% intended-alignment precision in training. [Selection](../results/weighted_alignment_20261029/TRAINING_SELECTION.json), sealed SHA-256 **`3ec5ae865f86a544ca133736a3afb4250dd198815aacfdba0b6010ba01430361`**, before any power plant generation. Neither model nor threshold is changed on power outcomes.

## Stage 2: power gate

| Mechanism | Correct / selected at tau | Precision | True-reference recovered | Recall | Detector precision / recall | Weighted precision at detector recall |
| --- | --- | --- | --- | --- | --- | --- |
| cycle3 | 10057/10886 | 92.38% | 8990/16915 | 53.15% | 91.32% / 70.50% | 91.55% |
| full-XGAK | 8283/9079 | 91.23% | 8244/13883 | 59.38% | 89.78% / 80.52% | 90.68% |

Edge precision counts all unique predicted physical pairs. Recall is over true character equalities in the union of the frozen detector's direct edges and the explicitly planted copy pairs, beyond the opening cuts. This denominator is stated because recall over every accidental equal letter in unrelated text would answer a different question. False detector edges are not counted as recall targets. Equal-recall precision is a ranked diagnostic evaluated on the fresh cohort at the detector's recovered-true-edge count; it does not retune tau. The same-cohort detector and historical 90.3% are both shown to avoid attributing source/cohort differences to the scorer.

Short-copy detection requires the right pair/offset, at least 80% of the target span covered, and at least 80% of the selected candidate inside that identical span. Candidates at the same pair/offset with intersection-over-union at least .5 are de-duplicated. The discovery line is fixed before these data.

| Planted length | Detected / planted | Recall |
| --- | --- | --- |
| 12-15 | 0/33 | 0.00% |
| 16-19 | 0/28 | 0.00% |
| 20-23 | 0/35 | 0.00% |

For the primary 16–23 bin the result is **0/63 = 0.00%**. The control-based false-discovery fraction is **43.45%**, computed as selected controls divided by selected plants plus controls after per-packet normalization. Every control selection is conservatively counted false, even if the public source has an accidental genuine copy. This is distinct from within-planted-sample alignment FDR, **11.59%** (206/233 selected plant alignments satisfy the intended-copy criterion). Mean selections per plant/control packet are 7.2812/5.5938. This control metric does not make all selected plant alignments true.

Gate A (short recall and control FDR): **FAIL**. Gate B (90% precision and 50% recall separately at one tau): **PASS**. Gate C (improve on 90.3% and the fresh detector at equal recall in each mechanism): **PASS**. Overall **STOP**. [All 64 power rows and metrics](../results/weighted_alignment_20261029/PILOT.json).

The attempted relaxation does not establish that 24 characters is a fundamental information floor. It establishes that this frozen pattern-likelihood scorer does not meet the required short-copy operating point. Sparse repeated symbols, uncertainty at passage boundaries, the 80% localization requirement and the very high training-selected discovery line all remain possible limitations. No short planted copy passed the discovery line. A different scorer or auxiliary information would need a newly frozen synthetic evaluation. Averaging calibrated per-character probabilities does not calibrate the probability that an entire passage is a repeat; the failed control FDR shows why this distinction matters.

## Reliability and components: power diagnostics only

The following curve uses all candidate edges from the **64 fresh power packets**, including controls. It is reported to explain failure, not substituted for the unrun 64-per-mechanism Stage-3 validation. Intervals use 2,000 whole-trial bootstrap resamples, never independent-edge binomial errors. The 0.9–1.0 bin predicts 97.25% and observes 89.80%; its 95% cluster interval is 88.55%–91.09%.

| Predicted range | Edges | Mean prediction | Observed precision | 95% trial-cluster interval |
| --- | --- | --- | --- | --- |
| 0.0–0.1 | 15574442 | 7.04% | 7.02% | 6.85%–7.19% |
| 0.1–0.2 | 299560 | 12.37% | 13.39% | 12.44%–14.31% |
| 0.2–0.3 | 50047 | 24.14% | 32.55% | 28.48%–36.72% |
| 0.3–0.4 | 13883 | 34.00% | 53.50% | 48.15%–58.14% |
| 0.4–0.5 | 7415 | 44.61% | 76.53% | 71.99%–80.15% |
| 0.5–0.6 | 5151 | 54.94% | 80.02% | 77.35%–82.39% |
| 0.6–0.7 | 8505 | 65.01% | 87.94% | 84.41%–90.31% |
| 0.7–0.8 | 6288 | 74.64% | 86.24% | 84.42%–88.13% |
| 0.8–0.9 | 9658 | 84.83% | 88.17% | 86.12%–90.07% |
| 0.9–1.0 | 26577 | 97.25% | 89.80% | 88.55%–91.09% |

Components below use only edges at least tau, on the 32 planted power packets. Class purity means every member has the same known planted character. Transitive precision is separately reported because precise direct edges do not guarantee a correct whole class. These are descriptive power-sample measurements, not a passed main-study class-size result.

| Mechanism | Class size | Entirely correct / classes | Class purity | Correct / transitive pairs | Transitive precision |
| --- | --- | --- | --- | --- | --- |
| cycle3 | 2 | 576/697 | 82.64% | 576/697 | 82.64% |
| cycle3 | 3 | 228/312 | 73.08% | 755/936 | 80.66% |
| cycle3 | 4 | 54/74 | 72.97% | 371/444 | 83.56% |
| cycle3 | 5 | 3/4 | 75.00% | 32/40 | 80.00% |
| cycle3 | 6 | 27/33 | 81.82% | 416/495 | 84.04% |
| cycle3 | 7 | 24/26 | 92.31% | 506/546 | 92.67% |
| cycle3 | 8 | 124/128 | 96.88% | 3524/3584 | 98.33% |
| cycle3 | 9 | 59/68 | 86.76% | 2276/2448 | 92.97% |
| cycle3 | 10 | 25/42 | 59.52% | 1509/1890 | 79.84% |
| cycle3 | 11 | 4/11 | 36.36% | 436/605 | 72.07% |
| cycle3 | 12 | 0/3 | 0.00% | 94/198 | 47.47% |
| cycle3 | 13 | 1/5 | 20.00% | 263/390 | 67.44% |
| cycle3 | 15 | 0/1 | 0.00% | 36/105 | 34.29% |
| cycle3 | 16 | 0/2 | 0.00% | 87/240 | 36.25% |
| cycle3 | 19 | 0/2 | 0.00% | 95/342 | 27.78% |
| cycle3 | 20 | 0/1 | 0.00% | 43/190 | 22.63% |
| cycle3 | 21 | 0/3 | 0.00% | 213/630 | 33.81% |
| full-XGAK | 2 | 272/367 | 74.11% | 272/367 | 74.11% |
| full-XGAK | 3 | 54/76 | 71.05% | 173/228 | 75.88% |
| full-XGAK | 4 | 2/15 | 13.33% | 28/90 | 31.11% |
| full-XGAK | 5 | 18/21 | 85.71% | 182/210 | 86.67% |
| full-XGAK | 6 | 47/48 | 97.92% | 706/720 | 98.06% |
| full-XGAK | 7 | 62/65 | 95.38% | 1305/1365 | 95.60% |
| full-XGAK | 8 | 121/125 | 96.80% | 3451/3500 | 98.60% |
| full-XGAK | 9 | 3/11 | 27.27% | 269/396 | 67.93% |
| full-XGAK | 10 | 30/33 | 90.91% | 1396/1485 | 94.01% |
| full-XGAK | 11 | 0/7 | 0.00% | 263/385 | 68.31% |
| full-XGAK | 12 | 0/6 | 0.00% | 183/396 | 46.21% |
| full-XGAK | 13 | 0/1 | 0.00% | 45/78 | 57.69% |
| full-XGAK | 14 | 0/8 | 0.00% | 281/728 | 38.60% |
| full-XGAK | 15 | 0/3 | 0.00% | 96/315 | 30.48% |
| full-XGAK | 16 | 0/4 | 0.00% | 166/480 | 34.58% |
| full-XGAK | 19 | 0/1 | 0.00% | 46/171 | 26.90% |

## Stages 3–4: deliberately not run

The owner's explicit failed-power stop rule applies. There are **no Stage-3 main plants, no Stage-4 Eye message/map read, no soft Eye skeleton, no NEW-alignment count and no new block-null p-value**. Soft-skeleton edges above tau are **unavailable, not zero**. E1 lag-28 score/edges, E1–W1/E2 matches outside the shared opening, and a partner-copy search are all **not evaluated**. The historical E1 finding is not re-used as evidence for this untested score. No null packets are loaded or resampled; there is no attained Monte Carlo resolution for this run. The protocol's fallback 8,192-draw minimum would have floor 1/8,193 if that stage had run, while the earlier 32,768-draw traces alone cannot score a new endpoint. [Explicit unavailable-result receipt](../results/weighted_alignment_20261029/NOT_RUN.json).

## Correctness, preservation and delivery

An independently enumerated finite-window oracle agrees with the native scanner for **12 cases and 2,323 candidate windows** across both candidate modes. Common-label renaming leaves all windows and edge bytes unchanged. Every selected column's incident likelihood sum is independently checked, and 567 training copy-pair targets plus all training cuts are verified. [Audit](../results/weighted_alignment_20261029/AUDIT.json). These are numerical controls, not additional power cases.

At most a single Node generator or a Python/native scorer pair computes at a time; the brief finite audit overlaps the power controller, still below six total workers/threads with BLAS/OMP one and Node pool one. No busy waits, subagents, unrelated-process intervention, system/power changes, power/event logs, external research post, game/save/login, private fixture or historical-answer access occurs. No helper remains after completion. All delivered artifacts and generated bulk for this task stay repository-local; Python bytecode writes are disabled. AGENTS.md receives no Completed section; its 98%-plus-proven-equivalence recovery gate is unchanged.

Pending idea rows are folded/deleted if present, the Tier-1 ledger and five-sentence daily summary are updated, and the existing research-map node is extended. [Reproduction](../results/weighted_alignment_20261029/REPRODUCE.md), [preservation and input/code pins](../results/weighted_alignment_20261029/PRESERVATION.json), [generated manifest](../results/weighted_alignment_20261029/GENERATED_MANIFEST.json), [delivery checks](../results/weighted_alignment_20261029/CHECKS.json).

NEXT: Calibrate a separate alignment-level repeat probability against no-copy controls, then test short-copy localization on fresh synthetic plants.
