# Fresh fixed-arm long-return census — 29 October 2026

**COMPLETE. No readable Eye text was sought or recovered.** In 64 fresh paired synthetic groups, any-pair runs of at least 13 occurred in TB3/RP16/FA16/SR12 = 0/18/14/21; no group matched the fixed post-opening 4/4/4/13 mask. The results are conditional on the frozen source, key and generator law; they are not Eye probabilities or evidence of state merger.

The initial attempt launched the main producer before all end-to-end controls were frozen. It was interrupted with a zero-byte packet file, before any main output or result was observed; the original attempted seal is invalid and is retained as history. The owner directed continuation. The missing controls were built and passed, the same preselected main IDs and corrected code were sealed anew, and the main producer was restarted. The elapsed UTC clock is conservatively charged as awake from 20:04:15 UTC; [continuation checkpoints](../results/fixed_arm_long_return_census_20261029/CONTINUATION_CLOCK.jsonl) record the later stages. One worker, numerical pools one.

## Main group events

Exact two-sided Clopper–Pearson 95% intervals use 64 groups per arm and 32 per language stratum. The fixed 32 EN/32 FI allocation defines the all-group estimand; language intervals have separate stratum estimands. Pairs and arms within each group are dependent.

| Arm | Stratum | Any run ≥13 / groups (95% CI) | Exactly 13 / longer groups | Mask groups (95% CI) | Max | Eligible / mask-eligible pairs |
| --- | --- | --- | --- | --- | --- | --- |
| TB3 | all | 0/64 [0.0000, 0.0560] | 0/0 | 0/64 [0.0000, 0.0560] | 6 | 2304/2304 |
| TB3 | en | 0/32 [0.0000, 0.1089] | 0/0 | 0/32 [0.0000, 0.1089] | 5 | 1152/1152 |
| TB3 | fi | 0/32 [0.0000, 0.1089] | 0/0 | 0/32 [0.0000, 0.1089] | 6 | 1152/1152 |
| RP16 | all | 18/64 [0.1760, 0.4076] | 1/17 | 0/64 [0.0000, 0.0560] | 35 | 2304/2304 |
| RP16 | en | 8/32 [0.1146, 0.4340] | 0/8 | 0/32 [0.0000, 0.1089] | 29 | 1152/1152 |
| RP16 | fi | 10/32 [0.1612, 0.5001] | 1/9 | 0/32 [0.0000, 0.1089] | 35 | 1152/1152 |
| FA16 | all | 14/64 [0.1251, 0.3397] | 2/12 | 0/64 [0.0000, 0.0560] | 30 | 2304/2304 |
| FA16 | en | 8/32 [0.1146, 0.4340] | 1/7 | 0/32 [0.0000, 0.1089] | 26 | 1152/1152 |
| FA16 | fi | 6/32 [0.0721, 0.3644] | 1/5 | 0/32 [0.0000, 0.1089] | 30 | 1152/1152 |
| SR12 | all | 21/64 [0.2159, 0.4569] | 2/19 | 0/64 [0.0000, 0.0560] | 34 | 2304/2304 |
| SR12 | en | 11/32 [0.1857, 0.5319] | 2/9 | 0/32 [0.0000, 0.1089] | 30 | 1152/1152 |
| SR12 | fi | 10/32 [0.1612, 0.5001] | 0/10 | 0/32 [0.0000, 0.1089] | 34 | 1152/1152 |

The mask is evaluated once per eligible pair at its first mismatch d: four unequal, four equal, four unequal, then 13 equal positions; the last block need not be maximal. Every arm had 0 mask pairs, 0 groups and pairs in the stricter d=24 subset, and 0 runs extending the template. All 2,304 pairs per arm had positive shared openings and 25 available positions. No offset scan or output-based rejection was used.

| Arm | Maximal runs ≥4 | Maximal runs ≥8 | RF | 271 any-13 /16 |
| --- | --- | --- | --- | --- |
| TB3 | 6 | 0 | 0.1112 | 0/16 |
| RP16 | 112 | 39 | 0.3147 | 3/16 |
| FA16 | 72 | 35 | 0.3269 | 2/16 |
| SR12 | 241 | 78 | 0.4352 | 4/16 |

RF is the pooled number of equalities belonging to runs of length at least two divided by all return equalities at lags 1–64; N4 and N8 count maximal runs. The complete run-length histograms, Lmax/N4/N8 group distributions, group RF values, pair/group mask counts and EN/FI summaries are in [main aggregate](../results/fixed_arm_long_return_census_20261029/MAIN_AGGREGATE.json) and [independent aggregate](../results/fixed_arm_long_return_census_20261029/MAIN_INDEPENDENT_AGGREGATE.json). All maximal runs are clipped by available positions and lag 64; missing opportunities break runs. The historical 271 counts are descriptive only and are not pooled into intervals.

Paired event tables (candidate only / control only / both / neither) are RP16 18/0/0/46, FA16 14/0/0/50, SR12 21/0/0/43 for long runs; for masks each arm is 0/0/0/64. All four endpoints are retained in [discordance](../results/fixed_arm_long_return_census_20261029/MAIN_DISCORDANCE.json); no selected significance claim is made.

## Controls, replay and interpretation

The frozen 271 dependency seal had 55 matching size/hash pins; [pins](../results/fixed_arm_long_return_census_20261029/PINS.json) and [continuation seal](../results/fixed_arm_long_return_census_20261029/CONTINUATION_SEAL.json) record inputs and code. The owned adapter calls the original pure source and generator functions, preserving historical 271 chart salt, history sentinel/action/guard rules and base-key law; fresh BE3 uses namespace 285000000. The selector takes trial IDs from 285100000, skips excess language strata using trial%9<3 for EN, and freezes 32 per language without looking at outcomes. Pilot, fixture and eight fixed main replay IDs are in [selectors](../results/fixed_arm_long_return_census_20261029/SELECTORS.json). All four arms share the realized source and inherited base key.

Direct and streaming counters agreed on 4,094 exhaustive short binary masks, boundary and clipping cases. The full exporter/finalizer/report path detected altered-ciphertext 13- and 17-run instrument plants and rejected broken-equality variants; these are not legal family draws. Missing, duplicated, truncated and valid-hash scientifically corrupted packets were rejected. Thirty-two legal fixture and 32 pilot packets passed physical verification; the pilot was regenerated exactly, included noncommuting actions in all packets and 12,135 guard activations. The frozen twice-pilot forecast, including 256 main packets and validation, was 217.7 seconds. See [controls](../results/fixed_arm_long_return_census_20261029/CONTINUATION_CONTROLS.json).

All 256 packets / 262,912 characters independently scatter-decode and re-encrypt, with no adjacent doubles; 64 direct source/base-key comparisons passed. Both counters agree on 9,216 pair records; identity and full packet/record files were sealed before aggregate calculations. Eight fixed main groups / 32 packets regenerated exactly in a clean destination. An independently written aggregate rebuilt the closed records and matched the reported core tables; 32 fixed negative pairs received direct slice and state checks. [Closure](../results/fixed_arm_long_return_census_20261029/MAIN_CLOSED_SEAL.json), [validation](../results/fixed_arm_long_return_census_20261029/MAIN_VALIDATION.json), and [post-seal audit](../results/fixed_arm_long_return_census_20261029/POSTSEAL_AUDIT.json) record scope. Post-seal audit code did not change the frozen model, selector, counters or outcomes.

Independent scatter-state replay audited all 71 maximal runs ≥13: RP16 23, FA16 18, SR12 30. Every run had matching paired plaintext throughout its finite span. At run start matching FIFO histories occurred in 10/23, 18/18 and 30/30 respectively; previous outputs matched in 0/71, and guard operations matched in 11/23, 10/18 and 16/30. Per-witness FIFO histories, guard and previous-output states and first alignment times are retained in [witnesses](../results/fixed_arm_long_return_census_20261029/MAIN_WITNESSES.json). A finite output run and matching FIFO or guard observations do not establish full-state merger.

Fixed books, source conditioning and the balanced language allocation limit population interpretation. No Eye input was read or fitted; no family exclusion, likelihood, weight change, recovery-gate credit or readable decryption follows. No excluded concurrent output, private fixture, historical answer, game data, external contact or settings was used. Bulk files and exact reproduction commands are in [manifest](../results/fixed_arm_long_return_census_20261029/GENERATED_MANIFEST.json).

NEXT: Independently test the fixed first-mismatch mask under a predeclared natural-source model with controlled source variation, retaining paired finite-memory controls and no Eye fit.
