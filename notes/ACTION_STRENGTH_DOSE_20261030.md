# Action-strength dose — step621, lane1

**UNPOWERED under the binding full-rule power gate.** No readable unknown text appeared or was sought. The31-cell grid, exact mechanics and pilot instruments passed after one disclosed harness repair. Selection and confirmation were not run: at the specified planted corner rate7/64, the CANDIDATE count requirement alone has only52–53% power at either allowed sample size. This is a rule-imposed stop, not a runtime shortage, a rejected cipher family, or evidence that no eligible strength exists.

Started **2026-10-30 09:14:57 UTC**; three-hour cap including25-minute delivery reserve. Authentication completed before reuse, Stage1 checkpoint09:21:54, Stage2 binding stop09:23:23.805, validation checkpoint09:25:19.286 (622.286 charged awake seconds). All UTC elapsed seconds are conservatively charged as awake. One numerical worker and one numerical thread; absolute `/Users/vycdev/eyeloop/venv/bin/python`. An own-process nice request was denied; inherited priority already satisfied the below-normal priority check. No other process or system setting was touched.

## Frozen experiment and prediction

[Protocol](../results/action_strength_dose_20261030/PROTOCOL.json), [pre-group theory and predictions](../results/action_strength_dose_20261030/THEORY.md), [authenticated611 closure](../results/action_strength_dose_20261030/AUTHENTICATION_611.json), [public inputs and fixture authentication](../results/action_strength_dose_20261030/AUTHENTICATION_PUBLIC_FIXTURE.json), [freeze](../results/action_strength_dose_20261030/FREEZE.json).

The grid has27 rail cells, k=2,4,6,8,12,16,24,32,41 crossed with d=0,2,3, and four guarded K0-reader extensions at k16,24,32,41. The same source, initial deck and per-letter maximal matching/order are reused across k,d. A prefix has round(20k/41) X-rail pairs and the remaining Y-rail pairs. G preserves K0's original eight ordered swaps exactly, then adds pairs mutually disjoint and disjoint from all original endpoints. The original eight can share endpoints; they are not retroactively replaced by a matching. K0, LF4_TC6 and QT_TC6_3 are paired references. Every original has its own unchanged protected-block null.

For a one-letter fork, V=T_a^-1 T_b moves exactly the sites where T_a and T_b differ and at most4k sites. Under the formal independent uniform-matching prior, expected moved support is the sum of4j−4j²/(m−1) over the two rails (m41/42 and j=round(20k/41)/remaining). This is an idealized matching-prior expectation, not a claim that the finite32-bit deterministic sampler gives perfectly independent uniform keys.

For iid common letters, queue delay d forces aligned returns to zero at lags1..d. Thereafter the exact conditional one-fork occupancy law is `w_d^T M^(ell-d-1) v`, with v indicating fixed sites of V, M the common-action transport matrix, and w_d the queue-sum reader distribution. The frozen theory extends490's return law and applies504's transported-reader conveyor condition. Moved support alone does not prove a rising onset. Increasing k was predicted to lower S2 and both occupancy bins, allowing local reversals. A stationary iid proxy enters45–95 at grid dose32 and falls below45 at41, for every d; the theory explicitly **cannot locate the edited-prose crossing**.

**Measured crossing of95 /45:** d0 unestimated; d2 unestimated; d3 unestimated. The d0 pilot instrument supports the predicted direction. The crossing proxy and d2/d3 dose curves were not tested after the binding stop, and no bootstrap crossing interval is available.

## Controls and the single repair

[Mechanical controls](../results/action_strength_dose_20261030/MECHANICAL_CONTROLS.json), [repair receipt](../results/action_strength_dose_20261030/REPAIR.json), [all controls](../results/action_strength_dose_20261030/CONTROLS.json), [finalizer fixtures](../results/action_strength_dose_20261030/FINALIZER_FIXTURES.json).

The first physical-control request used n1 with an inherited routine selecting n//2 groups per language. It produced an empty job list and failed the finalizer-base lookup, before any pilot or statistical result. The allowed logic repair changed this to two full groups, one per language, and reran all controls. Synthetic finalizer counts were also spread across available lags rather than placing more hits in one lag than its opportunities. Exactly one logic/numerical repair and zero formatting repairs were used; the failed log is preserved. No second fault occurred.

Controls passed1539 bank-action checks,1368 nested-prefix comparisons and720 post-flush covariance ticks at k2/8/41 and d0/2/3 across EN27/FI30. R_41_0 reproduces authenticated611 SND_0 ciphertext byte for byte; G_8 likewise reproduces K0, each on1027 characters. Independent inverse-location encoding/decoding agrees, and wrong rail allocation, an unshifted queue and update-before-emission mutations are each caught.

Two full groups for each of34 original cells/references, and their nulls, give136 physical packets and69,836 independently encoded/decoded original characters. Both detectors agree and every packet has zero doubles. The actual finalizer and actual fixed-list Markdown renderer pass279 serialized fixtures (31 actual cell names ×9 branches). These include all verdicts and the zero-corner tie, which correctly becomes FLOORS_KEPT_NO_ONSET rather than NULL_REACHES. Sorted/reversed dictionary order does not affect rendering. Numerical summaries are written/sealed before placement of the frozen published thresholds.

## Binding pilot and exact power

Sixteen fresh paired groups per cell,8 EN and8 FI, produced1088 packets. [Instruments](../results/action_strength_dose_20261030/PILOT_INSTRUMENTS.json), [power](../results/action_strength_dose_20261030/POWER.json), [runtime](../results/action_strength_dose_20261030/RUNTIME.json), [binding gate](../results/action_strength_dose_20261030/PILOT_GATE.json).

|Instrument|Mean paired difference|Exact two-sided sign-flip p|Result|
|---|---:|---:|---|
|R_2_0 minus R_41_0, S2|+300.9375|0.000030517578125|PASS|
|K0 minus own null, noncommutation|−371.875|0.000030517578125|PASS|

Both tests are the requested two-sided instruments. Noncommutation is lower in K0 than its null in all16 groups; no positive-direction effect is claimed. No pilot floor was aggregated and no cell was killed from16 groups.

The power computation conditions on the shared arm corner count A. For each baseline, simultaneous hits X among A arm-corner groups and baseline-only hits Y among n−A groups are independent binomials. McNemar wins=A−X and losses=Y. Exact integer binomial-tail cutoffs enforce p≤.05; the two conditional baseline acceptance probabilities are multiplied conditional on A, then summed over A≥ceil(7n/64). This retains the dependence from both comparisons sharing the same arm. Joint floors are assumed certain, producing an optimistic upper bound for the complete rule under any unspecified floor dependence.

|n|Required arm corners|Power of count + both exact paired tests, certain floors|Exact count-only power ceiling|≥.80?|
|---:|---:|---:|---:|---|
|256|28|0.529530264614|0.529530351178|No|
|512|56|0.520885315661|0.520885315661|No|

The count-only ceilings are retained as exact rational fractions in POWER.json; probability sums for the conjunction use double precision and exact rejection cutoffs. Any uncertain floor gate can only reduce these values. Hence neither permitted n can meet the80% requirement, regardless of how floor outcomes correlate with corners. The true arm rate specified for planning lies exactly on the observed-count threshold. More groups at that same boundary do not provide the requested power.

Pilot runtime32.114s gives doubled selection-plus-confirmation forecasts634.72s and755.61s for256/512, comfortably within8793 remaining research seconds. These deliberately overcount confirmation nulls. No d3 or dose cells were dropped. The power rule, not runtime, forbids continuation.

## Unrun comparisons and verdict

[Selection status](../results/action_strength_dose_20261030/SELECTION.json), [confirmation status](../results/action_strength_dose_20261030/CONFIRMATION.json), [verdict](../results/action_strength_dose_20261030/VERDICT.json).

There is no selected or best eligible cell. Its floors, joints, corners, exact corner interval, S2, E8, five occupancy bins, rise, first-event H, flatness, shape, support, passage loss and report-only masks cannot be estimated from an unrun selection cohort. Corresponding comparisons against K0, its own null, LF4_TC6 and QT_TC6_3 are unavailable. No128-group dose curves, eligibility frontier, paired crossing intervals or confirmatory McNemar tests are claimed. Pilot scores remain sealed bulk receipts, without post-stop floor aggregation or report-only continuation.

**UNPOWERED; all family weights unchanged.** No cipher SIGNAL, Tier2 promotion, plaintext-recovery credit or Eye-input run. The98% plus proven-equivalence gate is unchanged.

## Validation, preservation and reproduction

[Replay/recount receipt](../results/action_strength_dose_20261030/REPLAY.json), [bulk manifest](../results/action_strength_dose_20261030/GENERATED_MANIFEST.json), [reproduction instructions](../results/action_strength_dose_20261030/REPRODUCE.md), [clock](../results/action_strength_dose_20261030/CLOCK.jsonl).

All1224 physical/pilot original+null packets regenerate byte for byte. Independent inverse-location physical encoding and decoding checks every612 originals,628,524 characters; all612 nulls pass independent histogram/opening/block/no-double constraints and deterministic null-transform replay. Protected-block randomized nulls are not asserted to be ciphertexts under the parent's cipher key. A slow independent detector/graph/lag implementation agrees on all floors and all occupancy bins for16 original/null blocks spanning references, delays and both families. All279 real finalizer tables rebuild from serialized rows into an empty directory with canonical JSON equality; exact power and tiny exact McNemar thresholds also replay.

611 sources were hashed before reading/reuse, authenticated against final commitc7a567c1, and copied into the owned tree.611 INPUTS records some pre-adapter599 hashes; final611 sources were checked against the final committed source rather than treating those pre-patch copy hashes as current. Historical611/599 receipts remain untouched. Public corpora and the physical fixture were separately hashed before content use. Only490 theory and504 conveyor material supplement the authorized611 context. Steps601/602/606–610/612–620 and later research results were not used. Pending handoffs are folded administratively only after research is sealed, without using their research content.

No Eye arrays, Eye hashes, fitted keys, private fixture, historical answer, game/saves/login, download/install, contact, external research post, unrelated-process action, power/event log or persistent setting change. Early Python imports wrote ignored bytecode caches inside the owned task tree; delivery relocated them under generated and subsequent commands disable bytecode writes. All bulk, temporary and cache artifacts remain repository-local in ignored generated storage. Delivery updates the existing map node and ledger, adds no AGENTS completed section, and runs the required artifact/map checks before commit/push.

NEXT: Repair the prospective power design by planning at an arm rate strictly above7/64, then freeze a fresh dose study; retain the current CANDIDATE success threshold and spent pilot unchanged.
