# Equality-crib SAT rung — October 29, 2026, step 322

**INVALID for K0 and LF4: mandatory stage-1 stop; no pilot or main.** No readable text appeared or was sought. The unknown-plaintext encoding passed all36 exact brute-force fibre comparisons, and24 saved throwaway outputs passed seed replay and physical witness checks. An extra full-size supplied-key control then failed an incorrect assertion I added: it demanded a positive number of guarded K0 outputs. Under this model's legal action condition, K0's previous output always leaves the entire read bank, so that demand is impossible. The task explicitly says any failed rehearsal branch must STOP and report INVALID. I preserved the failure and did not repair or restart it. This is an internal test-harness error, not a SAT/physical correspondence failure or evidence about the cipher.

Start **2026-10-29 21:34:47 UTC**; research stopped **21:39:47.213398 UTC**,300.213398 measured awake seconds on the never-sleeping Mac, within the four-hour cap. The [clock](../results/equality_crib_sat_rung_20261029/CLOCK.jsonl), [raw failure](../results/equality_crib_sat_rung_20261029/FAILURE.txt) and [assessment](../results/equality_crib_sat_rung_20261029/ASSESSMENT.json) preserve the chronology. The initial lane-1 ledger fold was committed and pushed before closeout; a second administrative commit folds four final handoffs received in that push rebase. No successful rehearsal receipt, pilot, freeze, twelve-pair main, size/length selection or main verdict exists. The exact external rule forbidding the next stages is the owner's stage-1 instruction: “Any mismatch or branch that does not run: STOP, report INVALID.” There was no external data blocker.

## Encoder and prospective design

The [pre-draw rule](../results/equality_crib_sat_rung_20261029/PROTOCOL_DEVELOPMENT.md) declares all generation, source, null, crib, class and verdict settings. The [CNF](../results/equality_crib_sat_rung_20261029/cnf.py) extends step318's legal identity/oriented-three-cycle action lists. Each plaintext position is one-hot over A symbols. Global action-map rows select inverse position updates; each unknown letter selects its tick's map. Initial card positions form a permutation. Every observed card gets the necessary chronological path, including its next guard query. K0 requests2a; LF4 requests2((sum of up to three prior inputs−a) mod A), with one-hot modular adders. Both reset deck/history/previous output at each body, emit before updating, use the first non-bank site for ephemeral previous-output exclusion, and gather D′[x]=D[(T_a[x]+1) mod N]. No plaintext source probability, inequalities, alphabet-coverage constraint, or language score enters SAT.

The prospective main menu was N12/A4, N10/A3, N8/A3 and total lengths144/108/72. Uniform symbols in three equal-length bodies receive shared prefixes of floor(l/5) and floor(l/10), plus a copied floor(l/4)-symbol passage. Declared repeat-class coverage is46/144,35/108,22/72, respectively. C0 supplies ciphertext only; C1 adds these equality relations; C2 adds the actual four-symbol prefix of one body. Matched nulls use an independent legal deck/action key and uniform texts conditioned on each declared whole copied segment being unequal; the original map and original prefix are applied unchanged. The paired readers share text/key within each plant and null. This source is a deliberately small uniform-symbol toy, not natural language or the actual Eye repeat map.

Classes distinguish **(observed-label initial positions, complete named action maps, complete named plaintext)**. Unobserved card names alone are quotiented, using step318's projection. Full projections are blocked after each witness. Letter-renaming counts separately canonicalize the valid tuples under simultaneous input/action renaming; no arbitrary renaming symmetry is imposed on the fixed readers. Cap32 means count≥32, bits≥5 and full-set minimum accuracy UNKNOWN. Solver-exhaustive UNSAT is reported without an independent proof certificate. No frozen main was run.

## Exact correspondence

[All36 comparisons](../results/equality_crib_sat_rung_20261029/CORRESPONDENCE.json) enumerate every legal key, physically decode the ciphertext without known letters, apply each crib level, and compare the complete projected set against SAT. Each reader has two fibres per N4/N5/N6, at total lengths12/18,18/24,24/30. Legal-key spaces are600,27,000,784,080 per fibre. There are **zero set/count mismatches**.

|Reader|Level|Exact counts in the six ordered fibres|
|---|---|---|
|K0|C0|16,18,16,4,2,2|
|K0|C1|12,10,16,4,2,2|
|K0|C2|2,3,2,2,1,1|
|LF4|C0|19,6,3,2,1,1|
|LF4|C1|9,4,3,2,1,1|
|LF4|C2|1,2,2,2,1,1|

Renaming counts equal the named projected counts on these fibres; no classes were silently merged. This proves counter correspondence on the declared finite cases, not a general complexity or identifiability theorem.

## Throwaway rehearsal results only

Two N8/A3 pairs, body lengths8/8/8 (**24 symbols total**), run all three levels and both matched-null branches. These are development results, not the requested twelve-pair main or a capability verdict. All24 outputs were closed in the [rehearsal seal](../results/equality_crib_sat_rung_20261029/REHEARSAL_SEAL.json) before grading. **385 enumerated witnesses /9,240 physical symbols** passed gather re-encryption, independent scatter replay and decoded-text checks. All24 seeds replayed exactly. The [saved grade](../results/equality_crib_sat_rung_20261029/REHEARSAL_GRADE.json) preserves per-output counts, times and validation. Its mechanically generated twelve-case-threshold verdict fields on two pairs have no scientific verdict status; the overall result is INVALID.

|Reader|Level|Classes per pair|Bits left|Planted class enumerated|Minimum accuracy over complete sets|Plant caps|Null UNSAT /2|Null caps /2|
|---|---|---|---|---|---|---|---|---|
|K0|C0|≥32,≥32|≥5,≥5|0/2|UNKNOWN|2/2|0/2|1/2|
|K0|C1|≥32,≥32|≥5,≥5|1/2|UNKNOWN|2/2|2/2|0/2|
|K0|C2|2,3|1,1.584963|2/2|75%,75%|0/2|2/2|0/2|
|LF4|C0|≥32,≥32|≥5,≥5|0/2|UNKNOWN|2/2|0/2|2/2|
|LF4|C1|≥32,≥32|≥5,≥5|2/2|UNKNOWN|2/2|2/2|0/2|
|LF4|C2|1,4|0,2|2/2|100%,45.8333%|0/2|2/2|0/2|

Renaming-equivalent counts for the enumerated classes equal the above counts (lower bounds where capped). The planted class is independently validated as feasible in every planted packet; absence from a capped list is not exclusion. At C2, LF4 has one fewer class in one pair and one more in the other. C0/C1 paired count differences cannot be inferred from equal cap lower bounds. Minimum accuracy over the **enumerated subset** is K0 C0 12.5%/12.5%, C1 20.8333%/12.5%; LF4 C0 8.3333%/20.8333%, C1 16.6667%/16.6667%. These are upper bounds on the unknown full-set minima. With a three-symbol synthetic alphabet, none of these strings supplies readable-language evidence.

## Why the added guard assertion fails

Let K0 emit card c at r(a). Its next position is T_a⁻¹(r(a)−1). The inherited legal-action condition requires T_a(r_j)+1≠r(a) for **every** read-bank site r_j. Therefore c's next position is outside the entire bank. At the first tick there is no previous output; induction then makes K0's ephemeral guard inactive at every tick for every legal key. LF4 reads a history-dependent bank site which can differ from r(a), so that argument does not force its guard count to zero. The control should require zero for K0 and test an explicitly active LF4 witness separately in a newly authorized run.

The supplied N12/A4 144-symbol K0 solve and physical validation returned successfully before `assert phys['guard_activations']>0` failed. The LF4 full-size companion and final rehearsal receipt were consequently never reached. Earlier in that rehearsal, saved/reloaded hash, semantic-key, class-count and seed corruption fixtures were rejected; an actual timeout and contradictory-crib UNSAT branch ran. Those source-order observations do not turn the incomplete aggregate rehearsal into a pass. No further cases or solvers ran after the failure.

## Record, scope and next task

Lane1 integrated ten already committed delivered handoffs305/311/312/313/314/315/317/319/320/321 in two separate administrative commits, preserved their qualifications, removed their pending copies, and rebuilt/tested the research map. The latter four final handoffs arrived in the necessary push rebase; only their administrative pending copies were folded, and excluded task sources/receipts were not modified. Historical step318 source files, other running-task paths and AGENTS.md remain unchanged. The main namespace322000000–322000011 remains unused. The prospective `stages.py` implementation is retained as **unvalidated, never executed** scaffolding; it requires the absent passing rehearsal receipt.

All writes, generated packets, caches and logs stay in this repository. One serial solver worker and one-thread numerical pools were used; macOS denied the attempted `nice -n10` priority change. No packages, public text, Eye inputs, private fixture, historical answers, game, saves, login, external research post, contact, other-process intervention, system/power settings or power/event logs were used. The 98%-plus-proven-equivalence owner gate remains unchanged and unpassed, with zero recovery-gate or cipher-signal credit. [Regeneration commands](../results/equality_crib_sat_rung_20261029/REPRODUCE.md), [code pins](../results/equality_crib_sat_rung_20261029/CODE_AND_ENVIRONMENT.json) and the [bulk manifest](../results/equality_crib_sat_rung_20261029/GENERATED_MANIFEST.json) support audit.

NEXT: Correct the reader-specific guard controls and rerun the equality-crib rung from fresh complete rehearsals before any pilot or main. Requires new owner/orchestrator direction; not started here.
