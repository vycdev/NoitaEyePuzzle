# Short-gap miss red-team — step873, lane3

No readable unknown Eye text appeared or was sought. **FAILED_CONTROL** under the frozen first-match rule. This is a synthetic forward study; no Eye key was fitted and no raw Eye input was read or hashed. The owner’s 98% plus proven-equivalence recovery gate is unchanged and unused.

The independent rebuild agrees after resolving a historical closure cap. The mean inequality survives; it is an expectation bound and supplies no bound on one observed packet’s tail probability. This task pays for selecting among eleven short gaps, subject to the predeclared one-observation power gate.

## Rebuild and clean-room limits

Fresh rebuild: 1,024 packets, 512 per alphabet, rotating the books as in 759: three English/six Finnish public books. Against 866’s 4,096 I_ARC rows and 872’s 1,024 SB3L_I_ARC rows, all 38 pooled two-sample tests on gaps 2–12, S2, R, J, M, raw/merged closures, CMm5 and LATE5 pass the Holm .002 rule after matching definitions (minimum adjusted p=1). Continuous/count distributions use two-sided KS; events use two-sided Fisher. Split summaries are descriptive. No key or source was selected by a gap result. [REBUILD_COMPARISON.json](../results/gap_miss_redteam_20261102/REBUILD_COMPARISON.json).

|Metric (means or event share)|Fresh 1,024|866 I_ARC 4,096|872 SB3L_I_ARC 1,024|
|---|---:|---:|---:|
|gap2|18.846680|18.759033|18.612305|
|gap3|8.847656|8.918945|8.609375|
|gap4|13.669922|13.393066|13.515625|
|S2|76.424805|75.961182|76.810547|
|R|357.733398|356.319580|356.476562|
|closures|40.821289|40.777588|39.464844|
|CMm5|0.043945|0.047607|0.038086|
|LATE5|0.262695|0.291016|0.302734|

The initial raw-closure comparison with 866 disagreed (adjusted p=3.38725e-14): the historical helper explicitly returned min(exact,69). Redetecting and recounting all 4,096 synthetic 866 packets found 634 above 69; every saved value equals min(our exact value,69). The uncapped historical mean is 40.7776. Merged closures were already uncapped, so CMm5 is unaffected. The task’s exact uncapped convention is used here and in 872; no historical file is changed. Committed passage geometry independently gives 69 raw / 7 merged cycles. Four full above-cap window witnesses are saved in [CLOSURE_RESOLUTION.json](../results/gap_miss_redteam_20261102/CLOSURE_RESOLUTION.json).

The encoder, separate push-card decoder, gap counter and structural observer were written to disk and produced four rows before older machine/detector code was opened. This was not a perfectly isolated clean room: the allowed source868 helper and its common868 housekeeping file were read first; the latter exposes clocks, lengths, union-find and prefix-tree extraction, not an encoder/detector. The task context already exposed the bound, gap2/4 means, W and box tails. An early bulk read also requested the full 869 note and returned truncated output before the independent derivation was written, so the proof derivation is not claimed blind. [CLEAN_ROOM.json](../results/gap_miss_redteam_20261102/CLEAN_ROOM.json).

The first four development rows used sorted reader order plus an extra starting rotation and provisional LATE5/algebra interpretations. They are retired. Consultation established circular bank order, zero initial rotation, the pinned LATE5 bins and positional triangle definition. The replacement 1,024 rows use fresh IDs after these fixes. A hand example with bank [7,10,13,16], source 0/1/2/3 has FIFO residue 6 before the fourth read, hence reader index 1 / site 10; its first three updates are C and fourth is C P_0. Sixteen stored 872 packets exactly reproduce every checked metric and window. [HANDCHECKS.json](../results/gap_miss_redteam_20261102/HANDCHECKS.json), [SAVED_REPLAY.json](../results/gap_miss_redteam_20261102/SAVED_REPLAY.json), [REPAIRS.json](../results/gap_miss_redteam_20261102/REPAIRS.json).

## Bound and source correction

For an independent A-site bank B and legal pull actions U=C P preserving the bank before the cycle step, B,U(B),UV(B),UVT(B) have disjoint adjacent sets and empty triple intersections. Their three nonadjacent overlaps therefore sum to at least 4A−83. Uniform iid current/future letters give jointly uniform reader indices conditional on transport at gaps≤FIFO depth. This needs FIFO≥3, correct delayed commits, the same independent bank for every action, uniform iid letters, injective readers and independent reset bodies; it does not assert a correlated-text result. Summing four-clock windows uses each internal gap2 pair twice and endpoints once. Nonnegative omitted endpoints preserve the inequality through empty-FIFO startup. The nine lengths sum 1,027 and give Σ(L−3)=1000 windows. Thus E[2G2+G3]≥25000/729=34.293553 at A27, and 37000/900=41.111111 at A30. [BOUND_DERIVATION_BEFORE_PROOF.md](../results/gap_miss_redteam_20261102/BOUND_DERIVATION_BEFORE_PROOF.md).

Exact word enumeration covers 1,504 complete tiny key/depth cases at N4/A2 and N5/A2, FIFO3/4, all independent banks, all bank/complement-preserving per-letter permutations, length 9 including startup. There are no violations. The exact word oracle caught a startup matrix-order error in our helper before any full-size bound draws; its correction is logged. A non-independent bank [0,1] at N5/A2 has exact and simulated W=0 against bound 4.5 and is rejected by the lawful-bank checker. This proves the search/observer can expose a genuine premise violation. [BOUND_EXHAUSTIVE.json](../results/gap_miss_redteam_20261102/BOUND_EXHAUSTIVE.json).

Another 12,000 adversarial full-side-permutation keys at N11/17/23/41, FIFO3/4, show no violation; this is a finite random search retaining the lowest expectation, not a global optimiser. Sixty-four fresh full-size keys pass the exact finite-reset mean bound, and each has 256 literal iid simulation packets (16,384 packets total). Python source-path compositions and a separate native card/transport count agree on all 256 public-SB3L packets (four per key), including 514,304 return indicators. [BOUND_ADVERSARIAL.json](../results/gap_miss_redteam_20261102/BOUND_ADVERSARIAL.json), [BOUND_64KEYS.json](../results/gap_miss_redteam_20261102/BOUND_64KEYS.json).

|Alphabet|Keys / SB3L packets|Correction W−H ± key-cluster SE|Observed W|Transport H|Exact iid W / simulation mean|Bound|
|---|---:|---:|---:|---:|---:|---:|
|27|32/128|+1.239198 ± 1.159912|46.320312|45.081115|45.030329/45.264404|34.293553|
|30|32/128|+0.021693 ± 1.355432|46.554688|46.532995|46.507296/46.603271|41.111111|

H is the actual source-path bank-overlap benchmark, not a stationary approximation. Standard errors use the 32 independent four-packet key means per alphabet and include key variation. Books are rotated but their editions are inherited, not held out. The correction needed even at the lower bound is at most −3.293553/−10.111111 to reach W = 31; the measured correction is not of that scale. This observation still does not turn the iid mean bound into an Eye tail test.

## Frozen statistics, controls and one-observation power

PROTOCOL was written before pilot and before any Eye placement. T_max is the most extreme two-sided per-gap rank tail across gaps 2–12, calibrated again on independent test-half rows. Integer ties use deterministic frozen randomized ranks. T_maha uses sqrt(count+3/8) and calibration-half mean/covariance, with test-half distance ranks. The two halves have disjoint trial IDs. Both unconditional and LATE5-conditional placements would gate the label; CMm5 is report only. The pooled reference is half A27/half A30 within each condition by deterministic hash balancing; alphabet splits also report. W, box and Gaussian log likelihood carry no family verdict. [PROTOCOL.json](../results/gap_miss_redteam_20261102/PROTOCOL.json).

All seven required faults reach FAILED_CONTROL through real packet observation, separate recount, reference/input validation, label selection and serialization: shifted gap counter, closure cap, altered frozen Eye gap object, overlapping calibration/test IDs, wrong machine reference, cross-bank encoder mutation and a non-lawful bound bank. The baseline passes. [CONTROLS.json](../results/gap_miss_redteam_20261102/CONTROLS.json).

The independent 1,024-packet held-out pilot tests KS uniformity and one-observation rejection at .05. The planted gap2 count is binomial-thinned by 5/18.8; gap4 is multiplied by 26/13.4 with independent stochastic integer rounding. These are synthetic effects on a single packet vector, not power for estimating a mean from many packets.

|Statistic|Held-out KS D / p|Held-out rejection share|Planted one-observation power|
|---|---:|---:|---:|
|T_max|0.051771/0.007966|0.056641|0.396484|
|T_maha|0.061582/0.000809|0.041992|0.493164|

|Existing effect rows vs rebuilt pilot reference|n|T_max rejection|T_maha rejection|
|---|---:|---:|---:|
|866/K0P_F1L|4096|0.380127|0.447754|
|866/K0P_FSL|4096|0.381592|0.459473|
|868A/QUARANTINE|256|0.738281|0.851562|

[PILOT_POWER.json](../results/gap_miss_redteam_20261102/PILOT_POWER.json).

The nominal KS check for T_maha fails the frozen .002 threshold; T_max passes it. FAILED_CONTROL has priority over UNPOWERED, so it is the final label even though both planted powers independently fail. The held-out placements share a finite common reference; the usual iid-uniform KS p therefore has a finite-reference dependence limitation and is not proof of a universal calibration defect. No rule or statistic was changed after this result to obtain a pass.

## Main and Eye placements

**Main NOT_RUN_BY_FAILED_CONTROL.** The protocol requires at least one statistic to reach .80 planted power. No main packets were generated, and no Eye T_max, T_maha, per-gap or Gaussian placement was computed. The unconditional and LATE5-conditional Eye placements are NOT_RUN for rebuilt I_ARC and every other family. This is the mandated stop, not a missing-data or implementation blocker. It does not establish MISS_WEAK or MISS_REAL; it says this frozen test has insufficient one-observation power to carry that distinction.

Available historical row families are 866 K0P_F1L/FSL and I_ARC, 872 SB3L_K0P/SB3L_I_ARC/C3_I_ARC plus its own null (C3 is 872’s internal alias for selected C2), 868 QUARANTINE/POTTS and I_ARC own nulls, 788 I_SCAT and I_ARC_RB_NULL. All remain unscored against the Eye under the stop. None was regenerated. No unavailable family was silently replaced.

[VERDICT.json](../results/gap_miss_redteam_20261102/VERDICT.json) contains all statuses and any language/conditional placements. No score is changed in this lane. The planner’s rule applies only after review; this label moves no weights unless it is one of the specifically authorised bound/miss labels.

## Recount, preservation and timing

A separately written previous-occurrence detector, push-card decoder, BFS graph, merged interval traversal, exact oriented cycle enumerator and algebra/return observer recount 16 balanced blocks and every fresh CMm5 corner in each generated cohort, including the 256 bound-source packets. Every physical cohort packet also passes the separate decoder, and every fresh gap vector passes a separate literal recount before serialization. The verdict tables are rebuilt twice from rows with canonical equality. [EMPTY_REBUILD.json](../results/gap_miss_redteam_20261102/EMPTY_REBUILD.json).

Start 2026-11-02T02:22:49Z; elapsed UTC is charged as awake on the never-sleeping Mac. Before-stage and after-stage checkpoints, progress and delivery time appear in [CLOCK.jsonl](../results/gap_miss_redteam_20261102/CLOCK.jsonl). Main was constrained to 60 minutes and the whole run to 3 hours. Two single-thread numerical workers at most; all own workers finish. Absolute owner Python uses unchanged boot754. No subagents, installs, raw Eye read/hash, private fixture, historical answer, game/saves/login, external research posting/contact, unrelated-process inspection/intervention, system/power change or power/event logs. All task/temp/cache/bulk writes remain under this repository. Other-clone public books and synthetic cohorts are read only. Shared ledgers/maps/AGENTS/README and other pending files are untouched.

The numerical study used two single-thread workers. During closeout, a report-only Python row reader overlapped both recount workers for 10.740 seconds, so a strict global two-Python-process bound was not maintained. This deviation is logged in [RESOURCES.json](../results/gap_miss_redteam_20261102/RESOURCES.json); it changed no values or rules. All own jobs then completed, and remaining delivery is serial.

## Post hoc choices and unbuilt follow-ups

The statistics were designed with the Eye’s gap spectrum already exposed; this task exists because earlier rows showed nonzero single-packet tails. Calibration pays for choosing among the eleven declared gaps, not for the entire research history, source/machine menus, copied-map prior, LATE5/CMm5 choices or choosing these two test statistics. The W statistic and box were also selected after exposure. Every conclusion remains conditional on the map and sites being plaintext equalities.

1. Derive a selection-aware likelihood-ratio test for the joint low-gap2/high-gap4 effect, with finite-reference-aware calibration and independent synthetic training/one-observation validation before any Eye placement.
2. Quantify one-observation power across a predeclared source/key-prior mixture and report detectable effect sizes instead of comparing one packet with mean bounds.
3. Audit and replace capped descriptive closure exports in historical analysis adapters, preserving old receipts and keeping floor-based events separate from exact counts.

All three follow-ups are unbuilt and none starts here.

NEXT: Validate a selection-aware joint-gap test with finite-reference calibration on held-out synthetic single packets.
