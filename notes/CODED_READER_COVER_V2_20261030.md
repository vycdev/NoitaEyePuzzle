# Reader-covering digit decks, constructor repair and late-onset test — step 726, lane 1

**FAILED_CONTROL. No readable unknown text appeared or was sought.** All four corrected factories pass. The validated 256-block pilot measures the post hoc mechanism: every arm reduces early occupancy versus P5_BASE at exact paired p<.01, but both COVERL arms fail the S2 band. COVER1 and onset-2 TOWER survive; neither has the requested rising early-to-later occupancy curve. The fresh main stops at a provably impossible protected null before any main scoring. **No main rates, weight change, cipher SIGNAL, family exclusion, ciphertext-only rung or recovery-gate credit follow.**

UTC start **2026-10-30 13:43:12**; 12,600-second measured-awake cap, one numerical worker/thread, absolute owner-venv Python, and 1,500 seconds reserved for delivery. UTC elapsed is conservatively charged on the owner-described nonsleeping Mac. Stage 1 ends13:49:35, Stage 2 ends13:59:04, Stage 3 ends14:05:07, and the control stop is recorded14:13:56, after1,844.030 charged seconds. All stages stay within their individual limits. [Clock](../results/coded_reader_cover_v2_20261030/CLOCK.jsonl), [status](../results/coded_reader_cover_v2_20261030/STAGE_STATUS.json).

The machine choice is **post hoc**. Before freezing, the supplied T=(363,111,252), opening tree, nine lengths, S2=66/1152 on lags1–32 only, E8=.227, all five occupancy bins, exact E1/W1 mask, and the committed gap2–12 table were exposed. So were705's 2048-block P5/K0 corners0/64, E0/2, J82/61, S280/78, early.265734/.118679, P5-null J92 and nearby K0-null J65, and717's completed source audit and constructor failure. There is no new Eye holdout. Only the supplied constants and a hash-pinned copy of717 EYE_GAPS are Eye inputs here; **zero raw Eye reads or hashes** occur. The copied gap receipt retains its own historical provenance without replaying any raw loader.

705's audit stands: no rework of its cohort, source rescale, new source, or fixed-width arm. The unchanged P5 code-aware framing/source is paired across all four coded arms and P5_BASE at each fresh trial; K0 and R_6_3 retain the inherited unencoded source. Public books are copied read-only from705's lane3 bulk and authenticated against705 hashes. Reused code is copied and pinned, with the local read guard restricted to this owned directory. No705,717 or710 directory is written. No prohibited running-step research content is read; pending ledger handoffs are folded opaquely as administration only. [Inputs](../results/coded_reader_cover_v2_20261030/INPUTS.json), [protocol](../results/coded_reader_cover_v2_20261030/PROTOCOL.json).

## Constructor audit and the single correction

The unchanged717 machine source is retained as original_machines717.cjs. A separate executable instrumentation adds deterministic counters and failure returns without changing RNG draws, candidates, rejection gates, ranking or cap. It runs the failing717020000 seed and16 fresh726000000–726000015 seeds for all four original arms. Rejection counts below are the original short-circuit first reason; the complete receipt also records overlapping failures.

|Seed group /arm|Attempts|Valid candidates|Bad|No-double|Cover1|Orbit|Gap witness|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|failing seed /C1_A5_m8|23|1|0|11|0|11|0|
|failing seed /CL_A5_m8|20000|0|0|10040|0|9960|0|
|failing seed /CL_A5_m12|20000|8|0|9995|0|9997|0|
|failing seed /TW_A5_m8_L2|192|1|0|0|0|177|14|
|16 fresh seeds /C1_A5_m8|1118|16|0|509|0|593|0|
|16 fresh seeds /CL_A5_m8|188029|291|0|89032|0|98706|0|
|16 fresh seeds /CL_A5_m12|155481|336|0|73600|0|81545|0|
|16 fresh seeds /TW_A5_m8_L2|3028|16|0|0|0|2944|68|

At the failing COVERL m8 seed, **all20,000 candidates lack transitivity**;10,040 first fail no-double and9,960 first fail orbit. No candidate loses cover1, and no reader image changes during free swaps, on any audited seed. The lead's image-overwrite explanation is false: a free transposition exchanges domain entries T[x],T[y] with x,y outside R, so T(r) is unchanged for every reader r. Frontier-only first endpoints concentrate swaps near the reader-image region and fail to connect untouched action components. This is a sampling failure, not a proof of COVERL infeasibility. The original m12 failing-seed call returns a best-of8 result at the20,000 cap rather than its nominal32 candidates; the corrected law requires all32.

The **one constructor correction** is orbit-bridging free swaps. Build all forced reader assignments first. At each free swap, compute the current joint action orbits; when disconnected, choose reader-exterior endpoints in different orbits, favouring COVERL's frontier for the first endpoint and the old class preference for the second when possible. Once connected, use the old free-pair sampler. Swapping outgoing images between separate permutation components merges the components without splitting an old one; reader values stay fixed. Every final key still passes no-double, cover1,83-site transitivity and, for TOWER, an actual gap2 witness. Exactly m transpositions per action and COVERL's best-of32 coverage rule remain.

This explicitly changes the key law: bridge swaps override the old near-class/frontier preference. It is a biased constructive subset, **not uniform conditioning of K0**. The paired comparison tests the bundled reader/connection law and does not isolate reader coverage alone. Strict towers with onset>=3 remain proof-killed by the five published gap2 pairs; only onset2 is used.

|Arm|Full keys|Attempts per full key|Factory keys/minute|Rejection share|Q2 /Q3 /Q4 median minimum coverage|
|---|---:|---:|---:|---:|---|
|C1_A5_m8|256|1.844|170762|0.4576|0.3750/0.3514/0.3409|
|CL_A5_m12|256|60.242|3616|0.4688|0.8095/0.5750/0.5250|
|CL_A5_m8|256|60.305|6336|0.4694|0.6522/0.4651/0.4186|
|TW_A5_m8_L2|256|5.719|37872|0.8251|0.5000/0.3571/0.2963|

All four arms are kept by the factory gate; **none is FACTORY_LIMITED**. Each has256 full-size keys, against256 K0 and256 P5_BASE keys. All1536 keys receive a separate coverage/transitivity recount, and all1024 corrected-arm keys are transitive and cover the readers. The full six-arm census, including source/core generation, reaches its final checkpoint in13.691 seconds, exceeding200 full keys/minute per arm even when the whole-menu wall time is charged to each arm. Factory-only rates above exclude source/core cost. [Counts](../results/coded_reader_cover_v2_20261030/CONSTRUCTOR_ORIGINAL_AUDIT.json), [correction/proof](../results/coded_reader_cover_v2_20261030/CONSTRUCTOR_CORRECTION.json), [census with moved sites, relative-to-S movement, Q sizes, coverage and rejection shares](../results/coded_reader_cover_v2_20261030/KEY_CENSUS.json).

Nominal descriptions are log2(83!)+5m log2(binomial(83,2)), plus common-shuffle, reader and code descriptions. These correlated, conditioned constructions do not establish that many independent key bits, infer an Eye key, or remove any Eye key bits.

## Controls before the pilot

CONTROL_CHECKLIST.json is written before execution. All18 requested actual wrong-code consumers are rejected, including the combined corner and E conjunction consumers omitted in710. Their receipt hashes are marked DONE before the first full-size rehearsal and before the pilot. Exact paired-tail boundaries cover8384 cases; production nearest-rank quantiles cover24,576 boundaries through n8192;6561 even-median patterns pass. The actual aggregate/finalize/Markdown functions run serialized logical rows through all ten verdict branches in one frozen order.

Prime7/11 controls cover12 keys,28,080 physical code/deck frames,480 legal parser-fork tests including336 inside-codeword and240 unequal-resulting-parser cases, plus the inherited exhaustive word/support tests. These are finite checks, not a global optimality or long-onset proof. The real validation adapters then run on16 excluded full-size paired blocks,8EN/8FI, with every arm/reference/null;8 blocks truly regenerate with complete packet identity; all four tables rebuild byte-for-byte in an empty directory. Extra independent routines recount gap counts, run positions, the exact mask and early equal/different-digit categories.

One wrong-value repair is consumed before pilot: a textual instrumentation insertion attached the accepted counter to another counter's suffix. The corrected audit assigns accepted from the original final valid count and reruns the entire audit; candidate generation and rejection reasons never change. The discarded output is preserved under generated/. No post-pilot repair is applied. [Repairs](../results/coded_reader_cover_v2_20261030/REPAIRS.json), [checklist](../results/coded_reader_cover_v2_20261030/CONTROL_CHECKLIST.json), [rehearsal validation](../results/coded_reader_cover_v2_20261030/PHYSICAL_VALIDATION.json), [seal](../results/coded_reader_cover_v2_20261030/PRE_PILOT_SEAL.json).

## Validated pilot, descriptive

There are256 fresh paired blocks,128EN/128FI with books balanced within language; each coded arm has64 matching protected nulls. Extra64 K0/P5 nulls are generated and physically verified as well. Quantile medians in the tables use the pinned nearest-rank convention; kill rules and J-minus-null use arithmetic medians. All intervals are exact two-sided95% Clopper–Pearson count intervals under the declared synthetic sampling model. **Zero events give bounds, not zero population rates.**

|Arm|n|Early occupancy|S2|Median J|J minus own null|J5|Corners, exact 95% rate|E, exact 95% rate|
|---|---:|---:|---:|---:|---:|---:|---|---|
|K0|256|0.111003|78|59|-1.0|127|9/256 [1.6199%, 6.5686%]|0/256 [0.0000%, 1.4306%]|
|P5_BASE|256|0.277507|79|82|-4.5|98|0/256 [0.0000%, 1.4306%]|0/256 [0.0000%, 1.4306%]|
|P5_BASE_NULL|64|0.110894|35|87|—|32|0/64 [0.0000%, 5.6009%]|0/64 [0.0000%, 5.6009%]|
|C1_A5_m8|256|0.119439|46|81|0.5|131|2/256 [0.0948%, 2.7935%]|0/256 [0.0000%, 1.4306%]|
|C1_A5_m8_NULL|64|0.029839|18|80|—|40|0/64 [0.0000%, 5.6009%]|0/64 [0.0000%, 5.6009%]|
|CL_A5_m8|256|0.087538|42|79|-2.5|146|5/256 [0.6371%, 4.4988%]|0/256 [0.0000%, 1.4306%]|
|CL_A5_m8_NULL|64|0.025608|19|81|—|45|1/64 [0.0396%, 8.4010%]|0/64 [0.0000%, 5.6009%]|
|CL_A5_m12|256|0.061334|33|80|-5.0|143|1/256 [0.0099%, 2.1571%]|0/256 [0.0000%, 1.4306%]|
|CL_A5_m12_NULL|64|0.023329|17|85|—|42|0/64 [0.0000%, 5.6009%]|0/64 [0.0000%, 5.6009%]|
|TW_A5_m8_L2|256|0.200548|70|83|-6.0|129|0/256 [0.0000%, 1.4306%]|0/256 [0.0000%, 1.4306%]|
|TW_A5_m8_L2_NULL|64|0.074110|29|88|—|38|1/64 [0.0396%, 8.4010%]|0/64 [0.0000%, 5.6009%]|
|R_6_3|256|0.029460|59|38|—|134|49/256 [14.5087%, 24.5027%]|0/256 [0.0000%, 1.4306%]|

Every arm has a paired early-occupancy decrease versus P5_BASE: COVER1 p=1.7480e-52; COVERL m8 p=7.0822e-63; COVERL m12 p=2.4292e-65; TOWER p=9.2697e-11. Both COVERL arms are BAND_KILL (arithmetic median S2=42/33). COVER1 S2=46 and TOWER70 survive; the frozen corners-then-J5 rule selects those two. R_6_3 passes the instrument gate with49 corners versus K0's9. None of the four has pooled occupancy5–8 above occupancy1–4. The pilot does not show the proposed late onset or a corner advantage over K0.

The language split remains descriptive: COVER1 has EN/FI S244/48, J85/75 and corners1/1; COVERL m8 has S241/43 and corners3/2; COVERL m12 has S233/33 and corners1/0; TOWER has S268/72 and corners0/0. Every original/null pilot arm in both languages has E=0. English-only null corners account for the provisional NULL_REACHES labels of COVERL m8 and TOWER; these preliminary pilot labels do not replace the authoritative FAILED_CONTROL verdict. [Full language tables and every requested statistic](../results/coded_reader_cover_v2_20261030/PILOT_TABLE.md), [summary](../results/coded_reader_cover_v2_20261030/PILOT_SUMMARY.json), [gap2–12 comparison](../results/coded_reader_cover_v2_20261030/PILOT_GAPS.md), [selection](../results/coded_reader_cover_v2_20261030/SELECTION.json).

The summary retains joints/corners/E with intervals, E with E8<=.227, R/J/M quantiles within corners, all five occupancy bins, H, b, passage-length spectra, gap counts/opportunities, complete13-run pair/position records, the published49-tick exact-mask count (report-only), measured coverage, and early-return decomposition. Equal-digit hits are certified fixed sites of the current relative decks; the common-continuation subset separately passes the original-fork support formula. Different-digit hits are reported as chance matches; unequal intervening digit histories are kept separate rather than silently applying the common-word theorem. S2 never includes lags33–64.

All1,840,384 pilot original characters re-encrypt and decode independently; all384 completed pilot nulls pass. Sixteen distinct balanced blocks are independently slow-recounted for detector/floors/R/J/M/coverage, eight truly regenerate, and canonical tables/selection/gaps rebuild in empty directories. Their IDs are listed in the validation receipts. [Pilot validation](../results/coded_reader_cover_v2_20261030/PILOT_VALIDATION.json), [extra recount](../results/coded_reader_cover_v2_20261030/PILOT_EXTRA_VALIDATION.json), [table rebuild](../results/coded_reader_cover_v2_20261030/PILOT_DECISION_REBUILD.json).

## Planning and the binding main control stop

The eight-block excluded timing profile reproduces every complete packet identically. Generation is forecast by source/core, coded source, each key factory, physical codec, baseline packet, detector, protected null and residual components; scoring originals/nulls and independent validation/rebuild are separate. Doubling all components gives1153.3 seconds for2048,1900.6 for4096 and3395.2 for8192. Thus4096 is the largest fitting n within the40-minute main stage; no arm or512-null allocation is trimmed.

Power uses the real production classifier from finalize(), every discordant-total rejection boundary0–8192, independent integer boundary checks, and the pre-pilot actual finalizer/renderer/quantile rehearsals. At the stipulated corners.08/.03 and E.0025/.0015 planning point,20,000 replicates per size/coupling use independent, nested and disjoint arm-versus-baseline/null corner couplings. E is nested within each model's corner. Map/S2/rise nuisance gates are assumed to pass, so this is conditional planning power, not a prose-source guarantee. The minimum lower95% whole-rule power bound at4096 is **.7373876**; the planned main is therefore **UNPOWERED_COHORT**, with earlier first-match control/null verdicts taking precedence. No positive branch requires both selected arms to exceed a rare count. [Profile/forecast](../results/coded_reader_cover_v2_20261030/FORECAST.json), [power](../results/coded_reader_cover_v2_20261030/POWER.json).

Fresh main generation starts14:06:06 with4096 planned paired blocks, selected COVER1/TOWER plus P5_BASE/K0, and512 matched nulls for all four. At trial726200115, TOWER's body1 has exactly one free null position25 and one residual label18. Fixed position26 already contains18. Therefore **every residual shuffle creates an adjacent double**. The frozen permutation sampler checks histogram feasibility and already-fixed adjacency, but misses this residual completion obstruction. Increasing its100,000-attempt cap cannot help.

This is a genuine rule blocker for continuation under the frozen null law. Rejecting/rolling back that permutation, substituting identity, resampling or dropping the block changes frozen nulls/inputs; it is not one of the allowed values-unchanged crash repairs. The supplied repair allowance does not authorize silently changing that law. No such repair is made and no later cohort work occurs. FAILED_CONTROL is the first-match verdict. [One-position impossibility certificate](../results/coded_reader_cover_v2_20261030/NULL_INFEASIBILITY_CERTIFICATE.json), [failure/repair assessment](../results/coded_reader_cover_v2_20261030/CONTROL_FAILURE.json), [authoritative verdict](../results/coded_reader_cover_v2_20261030/VERDICT.json).

The unscored prefix contains616 originals and615 completed nulls:153 complete paired blocks and one partial block. Mechanical preservation independently re-encrypts/decodes all632,632 original characters and checks every completed null; it computes no main detector/floor/R/J/M/occupancy/corner/E statistics. **Main estimates, main language results and main K0:arm E ratios are NOT_MEASURED_CONTROL_STOP, not zeros.** The expected full-cohort validations cannot be claimed on an unfinished cohort. The validated pilot remains descriptive and cannot be substituted for a fresh main.

## Delivery and scope

All task/temp/cache/bulk writes stay in this repository; no package install, network research fetch, game/save/Steam login, private fixture/historical answer, contact/external research post, other-process intervention, power/settings change or event-log access occurs. The98%-plus-proven-equivalence recovery gate is unchanged and untested. No helper remains. Bulk is ignored with hashes and exact reproduction commands. Lane1 administratively folds all pending idea handoffs present at delivery, updates its own Tier1 rows and five-sentence summary plus README, rebuilds/tests the research map, checks the staged artifact budget, commits and pushes. AGENTS.md is unchanged.

NEXT: Repair protected-null proposal feasibility with an exact residual no-double completion check, using the726200115 one-position witness, before any further cohort.
