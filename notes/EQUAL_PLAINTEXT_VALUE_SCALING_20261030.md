# What equal-plaintext passages buy — step391, October30,2026

**FAILED_CONTROL. No readable text appeared or was sought.** Both counters agreed on all **12 synthetic fibres / 132 complete class sets**, but the full production rehearsal failed before the required capped/UNSAT/report branches. The owner rule, “any failure → FAILED_CONTROL, stop,” prohibits the pilot, main and scaling-law stages in this run. This is a sampler failure, not a counter mismatch, a cipher exclusion, ciphertext uniqueness verdict, or evidence about Eye plaintext.

Start **2026-10-30T00:30:00Z**, four-hour measured-awake cap. Stage0 finished at00:30:37 UTC. Stage1 enumeration/rehearsal started at00:33:36 UTC and failed at00:33:41 UTC; the stop was recorded at00:34:35 UTC. Preparation, saved-output audit and Git closeout remain charged to the same cap. The owner specifies a never-sleeping Mac, so conservative UTC elapsed measures awake time. [Clock](../results/equal_plaintext_value_scaling_20261030/CLOCK.jsonl).

## Stage0: ledger delivery

Five waiting handoffs (325,381,383,385,387) were folded into IDEAS, README and the research map with their qualifications, then removed from pending in commit57036dda (original pre-rebase129daadc). Only the administrative385 handoff was read; no excluded live research paths were opened. An initially misplaced map node caused three map tests to fail; its parent was repaired within the existing stateful route in commit8ead4ad8 (original pre-rebase986f2729), after which all11 tests passed. Neither administrative commit added an AGENTS Completed section. [Handoff hashes](../results/equal_plaintext_value_scaling_20261030/STAGE0.json).

Four further published handoffs (373,386,389,390) arrived during the delivery rebase and were folded with all qualifications preserved. Only the administrative373 row was read; its live research paths remain excluded. Nine administrative handoffs in total were integrated. [Delivery hashes](../results/equal_plaintext_value_scaling_20261030/REBASE_HANDOFFS.json).

## Model, framing and counts

The unchanged copied step332 CNF/blocker and step331 physical enumerator define the finite support: a uniformly shuffled deck, supplied +1 gather shuffle, fixed named read bank, and independent named actions selected from identity/oriented three-cycles satisfying the universal direct-reader ejection condition. The guard for K0 is therefore always zero. LF4 retains its preceding-three-input Latin reader and physical fallback. Each body resets deck, history and previous output. Keys/classes retain observed-card initial positions, all named action maps and complete named plaintexts; **only absent card names are quotiented**. Letter names, unused named actions and physical coordinates are retained. Counts are support sizes, not entropies under a corpus prior.

For requested dense cells where 0,2,... would exceed the deck, the planned bank was floor(N*a/A), retaining 0,2,... when N>=2A. This convention was implemented but no dense-cell pilot/main count was run. All reached controls use exactly step331's bank[0,2].

Three body lengths are N+4,N+5,N+6. The opening tree copies a prefix of length floor(N/3) from body0 to1 and half that (minimum1) from0 to2. Three post-divergence passages each have length max(1,floor(N/3)); their explicit toy coordinates are in `shape()` and saved packets. Copied prefixes diverge immediately afterward, and every declared isomorph passage must have unequal ciphertext blocks. Inputs are iid uniform symbols before those copies and conditioning. E_open adds the two copied prefixes. E_iso adds individual equality positions in a fixed nested order, giving e1..3 at N5 and e1..6 at N6. False positions have unequal planted inputs and are nested on the same ciphertext. They are mechanical negative controls, not natural-language nulls. The partial sampler's conditioning defect below prevents treating this as a finished source law.

The physical oracle visited **4,866,480 complete legal keys** across12 fibres (three fresh seeds for each N5/N6 × K0/LF4). Every one of the132 class sets matched independent SAT exhaustion, with **zero set differences**. All true sets contain their planted class; every next exact set is a subset of its predecessor. Every false level strictly shrinks C0 and excludes the planted class. Solver exhaustion has no independently checked UNSAT proof certificate; the separate physical enumeration supplies the finite oracle here. The12 positive disk routes sealed packets/outputs before reload, regenerated seeds and rebuilt tables. A saved-output closeout audit reconstructed canonical absent-card completions and independently re-encrypted all36 C0 classes / **1107 symbols**, with zero residuals. [Full counts](../results/equal_plaintext_value_scaling_20261030/CONTROL_TABLE.md), [comparison receipt](../results/equal_plaintext_value_scaling_20261030/CONTROLS_CHECKPOINT.json), [assessment](../results/equal_plaintext_value_scaling_20261030/ASSESSMENT.json).

These are **development controls, not the planned eight-plant main cells**:

|Control cell (A2)|C0 class counts; bits|Largest e|True class counts|Mean true bits/equality|False class counts|
|---|---|---|---|---|---|
|N5 K0|4/3/16; 2.000000/1.584963/4.000000|3|4/3/4|0.222222|0/0/0|
|N5 LF4|2/1/1; 1.000000/0.000000/0.000000|3|2/1/1|0.000000|0/0/0|
|N6 K0|2/1/2; 1.000000/0.000000/1.000000|6|2/1/2|0.000000|0/0/0|
|N6 LF4|1/1/2; 0.000000/0.000000/1.000000|6|1/1/2|0.000000|0/0/0|

At the largest nested level every false set is empty, so log2(C0/0) is infinite: there is **no finite false bits-per-equality estimate**. This means rejection of an inconsistent assumption, not information supplied by a valid crib. One N5/K0 control loses2bits (16→4 classes) from the true equalities; its other two controls lose0. Other reached control cells lose0bits. E_open buys exactly **0bits in12/12** cases, as deterministic decoding under a common reset predicts. Per-level counts and distinct named-plaintext counts, which need not equal joint classes, are retained in CONTROL_COUNTS.json. These tiny exposed controls do not estimate an N/A scaling law.

## Failure and mandatory stop

Rehearsal seed391999000 selects the same action `[0,4,2,1,3]` for both letters. Its complete gather map is `[1,0,3,2,4]`, an involution. Consequently the reset deck state depends only on tick parity, regardless of the word. The second copied edge, body0 offset3 versus body2 offset5, has equal inputs at identical deck states, so its ciphertexts must be equal. The source generator simultaneously demands unequal ciphertext on this edge. **No source draw for this selected key can pass.** It tried its declared10,000 draws and raised `RuntimeError('source conditioning exhausted')`. This is an exact cause, not a claim that a larger attempt budget would fix it. [Failure receipt](../results/equal_plaintext_value_scaling_20261030/FAILED_CONTROL.json), [algebraic diagnosis](../results/equal_plaintext_value_scaling_20261030/FAILURE_DIAGNOSIS.json).

The positive counter controls passed, but **the Stage1 gate did not pass**. The capped and UNSAT serialized branches and full report rehearsal were not reached. No repair/restart was made after the failure. Building missing reporting and completing administrative delivery do not authorize further research. The precise blocker to Stages2–4 is the owner's mandatory stop rule following this sampler failure; neither unavailable data nor missing solver implementation blocks them.

## Requested later stages

Power pilot N6/A4: **not run,0/2**. Main N5/N6/N7 × A2/A3/A4, optional N8 and LF4 comparison: **not run,0 plants**. Main C0 bits, censor rates, per-equality means and distinct named plaintexts: **not measured**. The planned law ΔB(e)=min(c·e·log2(A),B0) was written in the driver, but **no main protocol was frozen, no c was fitted and no held-out acceptance test was performed**. A planned rule in an unexecuted function is not preregistered main evidence.

**Eye extrapolation: not available; no low/high bit range is justified.** The published363 positions in111 repeat classes give252 equality positions as allowed context only. Frozen18-passage lengths, N83 EN27/FI alphabet extrapolations and comparison with414 plus144–240 per-letter deduced key bits were not evaluated because the scaling gate was never reached. No step388 result was read or combined. A possible improvement to a plant sampler is a new task, not a result of this one.

## Preservation and reproduction

One serial solver worker at a time; numerical pools1; no subagents. Step332's worker attempts nice+10 and handles sandbox refusal. No Eye symbols/read/hash/fit, private fixture, historical answer, prohibited live paths388/349/385/373, other clone, game/save/login, external contact/research post, installation, system/power setting, unrelated-process intervention or event log access occurred. Only administrative handoffs for excluded steps385 and373 were folded as required by housekeeping. All task/cache/temp/bulk writes are repository-local. Historical sources/receipts and the owner's98%-plus-proven-equivalence recovery gate are unchanged. No readable language, cipher SIGNAL, family-weight change, Tier2 promotion or recovery-gate credit.

Sources copied verbatim from331/332 and their hashes are pinned in [SCOPE](../results/equal_plaintext_value_scaling_20261030/SCOPE.json). [Reproduction](../results/equal_plaintext_value_scaling_20261030/REPRODUCE.md) explains how to regenerate the same stopped controls in a fresh directory; [manifest](../results/equal_plaintext_value_scaling_20261030/GENERATED_MANIFEST.json) pins ignored sets, packets, seals, tables and logs. The preserved failed driver must not be used as a successful main pipeline.

NEXT: Build a total, explicitly conditioned plant sampler for diverged unequal-cipher passages, then repeat the nested-count Stage1 rehearsal.
