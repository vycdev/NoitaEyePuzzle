# Mask rare-event likelihood — step 600, October 30, 2026

**FAILED_CONTROL. No readable unknown text appeared or was sought.** The frozen independent physical-key T1 control had **32/32 extinct SMC systems**, each with 4,096 particles. Its estimated mean is 0; the specified iid benchmark is **2.1818392473424674e−33**, log10 **−32.661177**. Zero has no finite log10 and fails the required 0.5-decade agreement. The binding control rule therefore prohibits the power pilot and every family cell. No likelihood ratio, family probability, evidence weight, cipher exclusion, SIGNAL, or recovery-gate credit is claimed.

This is a completed control-gated stop, not a missing implementation, timeout, or external-data failure. All nine pinned books were available in the main checkout and authenticated. The fixed-effort estimator, all automata, source, paired-key factory, independent encoder, serialized finalizer, pilot gates, main runner and replay were implemented. The source-rate controls passed, so this is **not** the specified order-3 source-effect stop. No scientific control threshold, particle allocation or source law was changed after seeing this failure; no fix-and-rerun exception was invoked.

## Frozen model and theory

Start **2026-10-30T08:27:52Z**; protocol and theory sealed **2026-10-30T08:33:11.970198Z** before any sampling. Theory used 319.97 seconds of the 2,700-second cap. The final binding control finished 08:39:55.791931Z, 403.82 seconds after freezing, within the 3,600-second control cap. Validation finished 08:42:00.134684Z. CLOCK records stage boundaries and the conservative UTC elapsed charge on the owner-described never-sleeping Mac; the whole run remains inside the 14,400-second awake cap. One computational worker, numerical pools of one, own-process priority reduced by 10, and absolute `/Users/vycdev/eyeloop/venv/bin/python` were used. Node ran serially only for reference replay; no helper remains.

Outer units are a fresh key and a 24-letter same-book opening. The main source would use all nine books round-robin within language with paired openings and core keys across families. Continuations follow the empirical order-3 character model of that book, backing off for unseen contexts and for a forced-unequal distribution with zero allowed mass. Shared ticks copy the left token; edited ticks sample the right context conditional on inequality. S1 edits four, shares four, edits four, shares 13. S2 starts edited, ends an edit with probability 1/3 and starts an edit from shared with probability 1/12. The report-only 1/6 and 1/24 sensitivities were not run after the stop.

T1 is the exact 25-tick ciphertext pattern 4≠4=4≠13= from the fork. T2 is the primary union: unequal burst 1–6, equal gap 1–8, unequal burst 1–6, then 13 equal ticks, accepting by tick 33. T3 asks for 18 equal positions among lags 1–32. Same-key identical opening states and injective banks guarantee the first forced edit emits the fork in all three main families. The independent-key control does not have this guarantee; it applies the first unequal potential too. Its unconditioned iid benchmark differs by only 82/83 from the supplied conditional-fork benchmark, immaterial to the complete extinction.

For E=DΔ, an update gives Δ′=U_a⁻¹ΔU_b. Common committed actions conjugate the difference and preserve cycle type and moved-set size. K0 has an inactive guard under its accepted CORE8 law; its exact common-tick equality probability is the source-weighted reader mass outside the current moved set. LF4 needs three common inputs to align histories; QT needs three to flush its queue. The latter families retain the physical transient guard, so their exact equality predicate also carries both raw readers and previous faces. There is no exact family probability depending only on moved-set cardinality. Under iid uniform 83-site readers, the reference 13-run probability is (1−m/83)^13. A different CORE8/TC6 committed action can change support by at most 32/24 sites respectively, can cancel, and need not do so; four edited ticks can already spread disagreement over the full deck. Hence S1 plaintext alignment does not enforce the ciphertext mask. [THEORY.md](../results/mask_rare_event_likelihood_20261030/THEORY.md) gives the per-tick formula.

## Completed controls

Finite cases use exact integer transfer arithmetic and 16 independent 4,096-particle systems. Both the factor of 1.2 and three-inner-standard-error tests pass. The 319 and 327 N6 headlines are **the same numerical fixture**, not two independent validations.

|Finite control|Exact probability|SMC mean|Inner SE of mean|Result|
|---|---:|---:|---:|---|
|LF4|0.0016276041|0.0016563948|3.3518378e-05|PASS|
|CG8|0.33692012|0.33696837|0.0023335627|PASS|

The N6 exact numerator/denominator is 916259635200/562949953421312. The N9/A4 CG8 exact reduced fraction is 23152974019/68719476736. The finite source conventions, guard and emission-before-update semantics are explicit in `controls600.py`; neither finite probability is presented as an N83 natural-source prediction.

Analytic controls use 16 independent 16,384-particle systems and exact known probabilities. They pass both numerical tests, including a tail below 1e−15. With iid state-independent readers, resampling leaves their law unchanged; the binomial survival-fraction product is exactly the same fixed-effort normalizing-constant estimator. The independent uniform key-stream control passes, while the physical persistent-key version below fails.

|Analytic control|Exact log10P|Estimated log10P|Mean/exact|Result|
|---|---:|---:|---:|---|
|16|-1.209043|-1.209043|1.000001|PASS|
|32|-2.749603|-2.751993|0.994512|PASS|
|64|-8.324218|-8.330739|0.985099|PASS|
|80|-18.745439|-18.772494|0.939604|PASS|
|independent_uniform_key_streams|-32.661177|-32.688803|0.938371|PASS|

The independently written face-to-location encoder matches the pull-deck implementation for **1,023 binary words of lengths 0–9 / 8,194 characters per family** at a specified N7 toy key. This exhausts words for those keys, not the complete N7 key space. Each family also matches its copied reference byte for byte over **10,000 full-size steps**, with independent decode and **zero doubles**; K0/LF4 additionally match the copied 570 engine. This validates 30,000 full-size reference steps, with no main-family cell generated.

Reachable-rate controls compare order-3 continuation against both the historical exact 95% interval expanded multiplicatively by 1.25 and a fresh direct interval with the same expansion. All pass:

|Control|Fresh direct hits|SMC mean|Expanded historical band|Result|
|---|---:|---:|---:|---|
|K0_en|54/512|11.882325%|[7.529187%, 19.067015%]|PASS|
|K0_fi|55/512|11.541348%|[5.731344%, 15.568579%]|PASS|
|LF4_CORE8|426/2000|22.352176%|[17.286518%, 31.712504%]|PASS|

K0 uses 16 outer keys per language, two independent 4,096-particle systems each; its 512 direct pairs per language use fresh keys and independent paths. LF4 uses 32 outer keys/two systems each and 2,000 fresh direct pairs. The LF4 control is **CORE8**, matching 378’s 469/2000 k2/any13 definition, not the TC6 main arm. Its two uniformly chosen edit positions can fall after a predivergence 13-run; this is not a return13 statistic. It uses the two historical books; K0 uses all nine. Edits match the historical single-character replacement laws for this control only; main S1/S2 would use the frozen contextual unequal coupling.

The actual disk finalizer processed **768 serialized rows for each of seven verdict branches** (5,376 rows), producing the correct decision and weights in every case. It rejects missing replicate, duplicate and invalid-estimate mutations. The production failed-control finalizer also accepts the correctly empty family-row stream and emits an empty table, empty ratios and no weights. No arithmetic fixture is claimed as a physical carrier or power result.

## Binding failure and unavailable results

The independent physical-key control uses 16 fresh outer units, two independent 4,096-particle systems each, source S1 and two independent K0 keys. All 32 estimate 0. **29 extinctions occur in the first four-equality gap** (zero-based ticks 5:3, 6:16, 7:10); **three occur in the final 13-run** (ticks 14:2, 15:1). Thus most observed loss occurs before a complete gap, while no physical control survives the full run. Finite pre-extinction stage bits are retained in the raw rows; extinction has infinite total conditioning cost and is not replaced by a finite pseudocount.

This failure is compatible with particle genealogical depletion under a sparse context model or with key/source heterogeneity; the run does not distinguish those explanations. Passing iid deep tails establishes arithmetic correctness for independent innovations, not power for persistent physical machines. The physical reference is an approximate iid benchmark, not an exact theorem for the declared source. Calling the result FAILED_CONTROL enforces the task’s requested acceptance rule; it does not prove a defective encoder or a zero physical event probability. The 8-unit replay reproduces the extinction trajectories exactly.

|Family|T1/S1 EN,FI|T1/S2 EN,FI|T2/S2 EN,FI|T3/S2 EN,FI|
|---|---|---|---|---|
|K0|not run|not run|not run|not run|
|LF4-TC6|not run|not run|not run|not run|
|QT_TC6_3|not run|not run|not run|not run|

For all 24 family/language/cell combinations, log10 mean, 95% key-bootstrap interval, median-unit log10, extinction count, top-three share, stage cost and survivor mechanism are **unmeasured**, not zero. No family T2 survivors exist to classify as reader avoidance or state merger. Pilot gates (a) replicate agreement, (b) extinction, (c) ratio precision/planted direction and (d) runtime are all **NOT_ASSESSED_BINDING_CONTROL_STOP**. No outer-unit or particle requirement for those unrun gates can be estimated from this control alone. Extinction of correlated SMC genealogies supplies no nontrivial distribution-free upper probability bound: the exact information bound remains 0≤P≤1. No bootstrap interval or likelihood ratio is fabricated from these zeros.

## Validation and delivery

An initially empty task-owned directory replays **eight completed control outer units / 16 inner systems**. Full scientific rows, including survival fractions and extinction tick, compare as canonical JSON after excluding measured runtime. Finite, analytic and all finalizer tables are rebuilt with unchanged seeds and compare canonically. Direct SMC means are separately reduced from serialized compact rows; the actual empty family table and failed-control decision rebuild exactly. The requested 8-unit replay across main families/cells is prohibited by the binding control stop and is explicitly marked unavailable.

Receipts: [protocol](../results/mask_rare_event_likelihood_20261030/PROTOCOL.json), [protocol seal](../results/mask_rare_event_likelihood_20261030/PROTOCOL_SEAL.json), [input/reference pins](../results/mask_rare_event_likelihood_20261030/INPUTS.json), [book audit](../results/mask_rare_event_likelihood_20261030/BOOK_AUDIT.json), [control table](../results/mask_rare_event_likelihood_20261030/CONTROL_TABLE.json), [independent-key failure](../results/mask_rare_event_likelihood_20261030/CONTROL_INDEPENDENT_KEYS.json), [replay](../results/mask_rare_event_likelihood_20261030/REPLAY.json), [verdict](../results/mask_rare_event_likelihood_20261030/VERDICT.json), [availability](../results/mask_rare_event_likelihood_20261030/FAMILY_AVAILABILITY.json), [bulk manifest](../results/mask_rare_event_likelihood_20261030/GENERATED_MANIFEST.json), and [regeneration](../results/mask_rare_event_likelihood_20261030/REPRODUCE.md).

Only this task’s result path, this report and its own pending handoff are changed. No shared ledger/map/README/AGENTS or other pending file is edited. No Eye body is read, hashed or fitted; only the permitted published mask and 18/32 return count motivate the targets. No private fixture, historical answer, prohibited running-step output, game/save/login, external post/contact, package install, other-process intervention, system/power setting or event log is accessed. The 98%-plus-proven-equivalence recovery gate is unchanged and untested.

NEXT: Validate conditional-reader or look-ahead particle proposals on independent physical-key deep tails, retaining exact importance weights, before retrying any family likelihood cells.
