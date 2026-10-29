# Ciphertext-only differential crib rung — step 142, October 29, 2026

**Reading: FAIL at N=11. The literal “equal except for BE(3) blocks” premise is false for the pinned source, and all four unknown-text plants reach their 120-second cap without a complete witness.** This is a recovery failure, not a TC impossibility result. No Eye input is used. Anonymous synthetic tokens are not readable recovered text, and this task earns no owner recovery-gate credit.

Owner/orchestrator Tier 1, lane 5. Conservative start **2026-10-29T14:21:59Z**, cap **12,600 measured-awake seconds including closeout**. UTC elapsed is charged conservatively on the owner-described non-sleeping Mac; [CLOCK.jsonl](../results/differential_crib_solver_20261029/CLOCK.jsonl) records stage checks and checkpoints. One single-thread worker runs at a time, without subagents. Owned paths are this note, `results/differential_crib_solver_20261029/`, and `notes/pending/step142_IDEAS_ROWS.md`.

## What the source actually guarantees

Step 121's TB3 is **arm A plus BE(3)**. Arm A starts from a common book window, imposes the published opening tree, independently substitutes post-opening characters with probability .12, and overwrites selected spans with one common 24–30-character motif. It requires two copies in each of bodies 1 and 2, separated by 30 and 35 characters; other memberships are optional. BE then replaces three letters immediately after each of five forks, in one uniformly selected child, with another book fragment. Later blocks override earlier blocks; opening-tree violations reject the plan. The extra block does not remove the background substitutions or displaced motif copies.

Four fresh full-size packets were generated through the **unchanged step 121 packet function**, with trial IDs 142000000–142000003. No recovery search was applied to them. Their 4,108 characters round-trip under their supplied keys. Exact code/book pins are in [COUNT_INPUT_PINS.json](../results/differential_crib_solver_20261029/COUNT_INPUT_PINS.json).

| Trial | New block cells | Pair positions outside both bodies' new blocks | Unequal plaintext outside new blocks | Ciphertext returns / all 3,851 pairs |
|---|---:|---:|---:|---:|
| 142000000 | 30 | 3,638 | 2,170 | 289 |
| 142000001 | 30 | 3,638 | 2,052 | 290 |
| 142000002 | 27 | 3,653 | 1,740 | 299 |
| 142000003 | 36 | 3,599 | 2,192 | 301 |

These counts decisively invalidate a hard same-clock plaintext-equality mask outside BE blocks for this source. They do **not** invalidate TC+BE(3). The correct unknown-text model must account for latent background substitutions and shifted copied motifs. The structural support of a positive-probability Bernoulli substitution law has no hard edit-count limit. Its probability law could provide a soft prior; this task does not fit that prior or use a language scorer.

## Stage 1: constraints, nuisance variables, and heuristic balance

There are **3,851** aligned pair positions across all 36 pairs: **240** are forced opening agreements and **36** are the first distinct fork outputs. This leaves **3,575** post-fork return/non-return observations. The 240 opening pair equalities have only **109 independent position-identification edges** after quotienting their equality groups. The common pre-opening base also guarantees seven additional independent cross-branch equality edges: bodies 0,1,2 and 6,7,8 share base positions 13–19, beyond every possibly affecting BE block and before either group's private substitutions start. Thus **116** hard same-clock equality edges are available from these rules, not an almost-complete equality mask. Five fork nodes have 2, 3, 2, 3, 3 children. Their 11 child-pair disequalities alias the 36 original first-fork pair comparisons. Mandatory motif copies contribute nominally 3L=72–90 latent equality edges before BE overwrites; their starts and motif are unknown. At most three positions of one required copy can be overwritten by the final three-letter fork block, so these are existential displaced-copy constraints, never a supplied aligned mask.

For each pair, with site-to-label decks D and D′, readers r, and U_a=S T_a,

`Δ = D⁻¹D′;  return ⇔ Δ(r(b))=r(a);  Δ_next=U_a⁻¹ Δ U_b`.

Initial card naming cancels in this predicate, removing `log₂(83!)=413.8993` raw deck-label bits. Hidden letters, reader locations, common S, per-letter T, and TC class membership remain. Complete ciphertext replay also uses cross-clock label equalities, which the return-only count discards. The implementation enforces those complete labels, rather than claiming the differential predicate alone determines them.

Let M(N,m) be the number of distinct permutations expressible by exactly m transpositions. With unsigned Stirling numbers of the first kind,

`M(N,m) = Σ c(N,N−d), 0≤d≤m, d≡m (mod 2)`.

This counts final actions' support, not ordered swap histories or their induced probabilities. After setting D=identity by coordinate gauge and quotienting anonymous letter names by sorted readers, a useful **parameter-support upper count** is

`log₂(N!) + log₂ C(N,A) + A log₂ M(N,m) + log₂ C(N−A,⌊N/2⌋−A)`.

It overcounts shared-S decompositions, ignores the no-double rejection's reduction, and is not key entropy. At N=83, A=27, m=16 it is **4,321.196 bits**; each letter's unrestricted T support has **140.474 bits**. At one clock, all 36 pair-return bits describe a partition of at most nine messages and admit at most Bell(9)=21,147 patterns. Summing log₂ Bell(number of bodies still present) gives **1,571.252 bits** over the full packet, before subtracting forced openings. Neither the binary comparisons nor their empirical entropies are additive independent evidence. Comparing these two support counts is a heuristic pressure gauge, not a mutual-information calculation, posterior estimate, or impossibility theorem. In particular, full cross-clock ciphertext labels may carry additional information.

## A certified class ambiguity that persists with every plaintext known

TC level 3 has **0<c<1**. Consequently a class-crossing swap has small but positive probability. Class membership is a prior preference, not a hard prohibition on crossing.

Fix any legal reader/action/shuffle witness in D=identity coordinates. For **every** F of size floor(N/2) containing all A readers, let X be the F sites whose S-images leave F, and Y the complementary sites whose images enter F. Bijection gives |X|=|Y|. Pair X and Y and swap the corresponding S outputs to obtain a class-preserving S₀. The historical construction can generate S₀ and then exactly those disjoint cross swaps. Every original T transposition also has positive within/cross selection probability for this F. The no-double predicate depends only on U and readers, so remains legal. Assign the initial favorite labels to F. Thus every such F is a legal positive-support TC key with **identical U, readers, and ciphertext for every plaintext**.

There are exactly **C(N−A,floor(N/2)−A)** such F choices for a fixed reader bank. This is an exact class-partition fiber, not a count of all equivalent action tuples or an assertion of equal posterior mass. All seven choices at N=11 were explicitly reconstructed for three controls: **21/21** pass. Ordered transposition factorizations are never counted as additional recovered structures.

| N | A | m | Characters | Parameter-support bits, upper count | Return-partition capacity, upper bound | Class partitions per fixed physical key | Class bits |
|---|---:|---:|---:|---:|---:|---:|---:|
| 11 | 4 | 2 | 137 | 77.894 | 209.928 | 7 | 2.807 |
| 17 | 6 | 3 | 210 | 177.543 | 321.410 | 55 | 5.781 |
| 29 | 9 | 6 | 359 | 512.658 | 548.028 | 15,504 | 13.920 |
| 83 | 27 | 16 | 1,027 | 4,321.196 | 1,571.252 | 5,804,731,963,800 | 42.400 |

For Finnish A=30 the N=83 class fiber is C(53,11), **36.150 bits**. This exact mathematical ambiguity is separate from the forecast about computational recovery at 83 sites.

## Stage 2: binding controls before the pilot

The three requested controls were built and SHA-256 sealed before any solving: [CONTROL_PACKET_SEALS.json](../results/differential_crib_solver_20261029/CONTROL_PACKET_SEALS.json). The fully known case was added afterward. [CONTROLS_PASS.json](../results/differential_crib_solver_20261029/CONTROLS_PASS.json) was written before Stage 3 and says **implementation PASS**.

* **Same source, one wrong common key:** a genuine in-model alternative positive. The original key fails exact replay, while the alternative key re-encrypts all messages. Unknown-key feasibility cannot coherently require zero witnesses for this packet. Supplied-text/action CP verification finds it feasible in 0.195 seconds.
* **Shuffled pair alignment:** rotate each post-opening suffix independently, preserving complete label counts and recomputing all 36 physical return strings. This is a distortion control, not an assumed UNSAT packet. The pilot additionally preserves the original opening/fork prefix before shifting each suffix.
* **No added BE edit:** retain arm-A opening forks, background substitutions and required motif copies. This is a source degeneracy control. It has a legal structural BE witness because a replacement can equal the old token. Supplied-text/action CP verification finds it feasible in 0.202 seconds. Deleting required forks to manufacture an easy null would test the already supplied tree instead of actions.
* **Fully known recovery:** N=7, A=2, m=1, all 126 binary reset words of lengths 1–6, 642 emitted characters. Reader labels come from one-letter outputs. Comparing the last outputs for v and av exposes U_a at that site. All seven sites are covered for both actions: **14/14 exact action entries recovered without loading the key**. The common-S/swap CP representation then replays every output, OPTIMAL in 0.177 seconds. The development fixture was selected for full reachability (56 generation attempts); it is a deliberately strong known-text control, not a blind rung.

The physical Δ law independently passes **128/128** random explicit-deck checks. The no-edit and wrong-key source feasibility checks also exercise the unknown motif-start and hierarchical-block encoding. A repeated-solution block sanity check is performed with data-derived known actions fixed; it is **not** represented as an independent unknown-key uniqueness search.

## Stage 3: frozen reduced solver and scope

[PROTOCOL.json](../results/differential_crib_solver_20261029/PROTOCOL.json) and [SOLVER_COMMITMENT.json](../results/differential_crib_solver_20261029/SOLVER_COMMITMENT.json) precede generation of the pilot. The namespace is 142000000. Each rung has four plants and two matched distortions per plant: independent TC keys for individual bodies with the same source, and shuffled suffix alignment. A single alternative **shared** key is deliberately not mislabeled a null.

The CP-SAT solver has unknown plaintext, sorted distinct reader sites, common permutation S, exactly m endpoint swaps per letter, legal no-double actions, and every physical deck state. It enforces every ciphertext label. Source variables include the opening tree, unknown mandatory motif length/starts/tokens, unknown fork child choices, and unknown block tokens; no true equality mask or edited child is supplied. TC classes are eliminated analytically using the class certificate above, without dropping the transposition constraint.

The reduced source is an explicit **structural-support abstraction**, not a replay of the finite-book source prior: anonymous common base/motif/block tokens, .12 background substitutions, four mandatory motif copies, and the same hierarchical block structure. Optional copies may be absent. The solver's post-opening substitutions are existential with no hard cap, because .12 Bernoulli sampling supplies no deterministic count bound. Its pre-block model uses the opening tree and mandatory copies. At N=11 the strictly nested fork times occupy consecutive clocks 1–5, so no additional cross-branch, untouched pre-opening base equality survives beyond that tree. The seven extra full-size base edges above therefore do not get silently supplied to the reduced pilot; an 83-site model would need to add them explicitly. This distinction is essential: a failure of this rung does not exclude a finite-corpus or probabilistic source attack, and success would not establish named-language recovery.

N=11 uses A=4, m=2 and lengths 13,14,16,13,18,16,16,16,15. Proportional fork rounding would collapse nested splits, so fork depths are mapped monotonically to 1,2,3,4,5. Motifs have length 3–4, offsets 4/5; blocks have length 1. The corresponding N=17/29 parameters are frozen in the protocol. Feasible model construction, rather than a timing assertion, justifies trying N=11 first.

Each plant gets 120 solver seconds for a first solution, then 60 seconds for a different projected physical reader/action tuple if one is found. Nulls get 120 seconds each. No hint comes from the planted key or text. The conservative frozen recovery score requires the canonical physical tuple to match the plant; class partitions are allowed to vary. Any second observational physical tuple gives a lower bound, never an exhaustive count. Capped calls fail this recovery criterion and remain UNKNOWN for model exclusion.

Inputs and answers are in separate generated files; the solver process receives only input paths. Every output is sealed before the evaluator loads any pilot answers. This is dataflow answer withholding in a common owner workspace, **not a permissions-isolated blindness claim**.

### Pilot results

All four plant calls return UNKNOWN at their 120-second cap: **0/4 complete witnesses and 0/4 recovered action structures**. Each model has **3,661 variables / 4,301 constraints**. [N11_RESULT.json](../results/differential_crib_solver_20261029/N11_RESULT.json) contains every call, seal and status. **N=17 and N=29 are NOT RUN**, following the first-failing-rung stop rule. No timeout is converted into an equivalence-class count, and no incomplete plaintext is projected into readable output.

| Case | Plant, 120 seconds | Independent-body-key null | Shuffled-alignment null, 120 seconds |
|---|---|---|---|
| 142100000 | UNKNOWN, no witness | INFEASIBLE, 0.078 s | UNKNOWN, no witness |
| 142100001 | UNKNOWN, no witness | INFEASIBLE, 0.049 s | UNKNOWN, no witness |
| 142100002 | UNKNOWN, no witness | INFEASIBLE, 0.047 s | UNKNOWN, no witness |
| 142100003 | UNKNOWN, no witness | INFEASIBLE, 0.046 s | UNKNOWN, no witness |

There are **0/8 null witnesses**, but only **4/8 proved-infeasible nulls**. The independent-key packets violate the shared opening and are therefore shallow negative controls, rejected at the root. The four alignment controls remain UNKNOWN. Zero complete null outputs after caps cannot establish adequate false-positive discrimination. The final completed run used approximately 960 native solver seconds across the eight capped calls, plus root rejections and construction.

After all 12 pilot outputs were sealed, revealed supplied-text/action witness checks verified that each planted packet is feasible in the **unchanged** encoding. Those controls receive zero recovery credit and do not rerun or regrade an unknown-text case. [POSTSEAL_WITNESS_CONTROLS.json](../results/differential_crib_solver_20261029/POSTSEAL_WITNESS_CONTROLS.json).

## Stage 4: scaling, reading and limits

**FAIL** describes the requested recovery rung: the advertised near-total hard equality mask is unavailable under the pinned source, and the remaining structural CP solver supplies no complete key in four attempts at N=11. Whether the remaining ciphertext/source constraints identify a physical encoder after quotienting all legitimate equivalences remains **UNKNOWN**. The same-source wrong-key control proves that generic source compatibility cannot by itself validate the planted key. No model or family is excluded by these caps.

The table's class fibers scale from 2.807 to 42.400 bits independently of search. Their total physical-action equivalence classes may be larger and are unknown unless enumerated. **Forecast only:** this direct state-and-swap CP encoding is not ready for N=83 under the same 120-second budget; the next useful change is a better source/constraint representation rather than a larger rung. There is no empirical solve-rate fit from a single attempted rung, no numerical probability assigned to 83-site success, and no actual 83-site recovery run. Exact class-fiber formulas are mathematical results, separate from that computational forecast.

The post-seal audit gives a stronger, explicitly constructive lower bound for two reduced plants. Let R be the sites reachable from any reader under any word of the letter actions. For any permutation ρ fixing R pointwise, replace S by ρS and every U_a by ρU_a, retaining the same T factors. All outputs for **every plaintext** are unchanged, since no read path leaves R. This yields exactly (N−|R|)! distinct physical tuples in this constructed family, each with the class fiber above. It is a lower bound on the whole equivalence class, not an enumeration of every consistent hidden text or action.

| Revealed plant | Reader-reachable sites | Constructed action fiber | Class fiber per action | Certified total equivalent keys, lower bound | Lower-bound bits |
|---|---:|---:|---:|---:|---:|
| 142100000 | 11 | 1 | 7 | 7 | 2.807 |
| 142100001 | 11 | 1 | 7 | 7 | 2.807 |
| 142100002 | 5 | 720 | 7 | 5,040 | 12.299 |
| 142100003 | 5 | 720 | 7 | 5,040 | 12.299 |

**1,442/1,442** constructed physical keys re-encrypt the packet and preserve the all-plaintext reachable action graph; **10,094/10,094** class reconstructions pass. The revealed keys are used only after every unknown output is sealed; these certificates do not recover a key. The frozen tuple-equality score is conservative about unused action entries; a later recovered witness could instead be checked for this functional equivalence, but no witness existed here, so that distinction changes no result. Full equivalence-class sizes remain **UNKNOWN**. [AUDIT.json](../results/differential_crib_solver_20261029/AUDIT.json).

Independent JavaScript inverse-action, label-to-position replay checks **8 supplied-key packets / 4,656 characters**, with zero output or decode differences. All **12/12** pilot inputs regenerate byte-for-byte from their namespace and streams. Three separate exhaustive small transposition-product checks count 10, 36 and 176 distinct permutations, matching the Stirling formula. Historical dependency pins and frozen solver bytes remain unchanged. Exact commands and environment are in [REPRODUCE.md](../results/differential_crib_solver_20261029/REPRODUCE.md).

## Preservation and delivery

No Eye array, body, input hash, private fixture, scratch content, historical Eye answer, game/save/login, people contact, external research post, system/power setting, power/event log, or unrelated process was used. Public source books were read only through pinned historical factories; no download or installation was needed. Files in the lane 1 clone were read only at the pinned public-book/dependency paths, with no writes there. All task bulk/cache/tmp output is under the ignored task-local generated directory. Shared ledgers/maps and other pending files remain untouched.

Initial filename-only discovery was broader than the exact-path rule; no scratch/private/raw target content was opened or hashed. An overlap grep also surfaced a pre-existing known-plaintext ledger row; it was not used to design, tune, or grade this task, and no step 123 artifact was opened. The shell did not expose the advertised Python executable as `python`, so subsequent calls used `/Users/vycdev/eyeloop/venv/bin/python` explicitly. No scientific computation was credited to the failed shell call.

Initial task-local Python bytecode caches were outside `generated/`; they were moved into the ignored task cache, and subsequent calls disabled bytecode writes. Research and receipt closeout reached **1,941.662 conservative awake seconds** at **14:54:20 UTC**, with **960.448 native pilot solver seconds**; Git closeout remains charged to the same 12,600-second cap. The bulk manifest pins **50 ignored files / 494,963 bytes**, excluding transient caches. [SUMMARY.json](../results/differential_crib_solver_20261029/SUMMARY.json), [PROVENANCE.json](../results/differential_crib_solver_20261029/PROVENANCE.json), [GENERATED_MANIFEST.json](../results/differential_crib_solver_20261029/GENERATED_MANIFEST.json).

NEXT: Test a soft background-substitution and displaced-motif source prior on fresh small TC packets, comparing exact key-specific recovery against same-source wrong-key controls.
