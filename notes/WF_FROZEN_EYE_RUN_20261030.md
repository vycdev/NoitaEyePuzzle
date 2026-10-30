# Step 736: single frozen Eye run and deck-free WF feasibility

No key or readable text appeared. **Stage A: NO_KEY_COMPLETE. Stage B: RELAXATION_WEAK.** Scoreboard weight zero; zero bits removed from the eyes.

Start **2026-10-30 15:06:53 UTC**; three-hour measured-awake limit, with 20 minutes reserved for delivery. Wall time is conservatively charged as awake time on the nonsleeping Mac. One computational worker, all numerical/native solver threads set to one. Checkpoints are in [CLOCK.jsonl](../results/wf_frozen_eye_run_20261030/CLOCK.jsonl). B1 was conservatively charged from 15:16:14 (the preceding clock check) through its 15:25:14 checkpoint; B2 began 15:25:14.656737 UTC.

## Frozen actual-input run

All solver-source, binary, JSON-geometry, text-geometry and gate-protocol pins pass. The binary was already present and was not rebuilt. The first integrity attempt compared the text geometry to the JSON pin; the correct paths and both frozen pins were checked before any Eye access. The gate-seal adapter initially named the raw output rather than the sealed result wrapper; this was corrected before Eye access and recorded. Neither was a cipher/source mismatch.

The real Node loader adapter reconstructed gate_en_1's messages.json-shaped input and reproduced the saved solver input byte for byte. The unchanged binary returned the identical accepted cube and exactly 929,825,237 nodes; replay time 250.678 seconds. A separately written forward physical-deck routine re-encrypts every rehearsal body. Serialized KEYS/NO_KEY/UNKNOWN_BUDGET/NOT_RUN rows all pass the finalizer and Markdown renderer in the frozen order. [ADAPTER_REHEARSAL.json](../results/wf_frozen_eye_run_20261030/ADAPTER_REHEARSAL.json) and repair receipts retain the evidence.

RUN_PLAN.json was committed as 23fd34f6 before exclusive EYE_STARTED creation and the standard raw.messages[name].values.slice(1) loader in the published order. A concurrent-lane rebase preserves those exact protocol bytes. Exactly one solver invocation used the unchanged 40-cell catalogue, common resets, affine decks and sole admitted reading, with 300 seconds for the whole catalogue. Its output was SHA256-sealed before the report consumer opened it.

**40/40 cells complete; 1,405,679 nodes; 466,985 selector branches; 0.370307 compiled seconds; 0.426874 inclusive process seconds; zero key cubes.** The frozen binary exposes only a total selector-branch count, so per-cell branches are unavailable rather than zero. No scorer, crib or monoalphabetic fitting was applied.

|Cell|Status|Nodes|Selector branches|Seconds|
|---|---|---:|---|---:|
|BG00|NO_KEY|35165|not exposed|0.010446|
|BG01|NO_KEY|33531|not exposed|0.009458|
|BG10|NO_KEY|35283|not exposed|0.009534|
|BG11|NO_KEY|34978|not exposed|0.009471|
|DG00|NO_KEY|35975|not exposed|0.009741|
|DG01|NO_KEY|35422|not exposed|0.009567|
|DG10|NO_KEY|35939|not exposed|0.009746|
|DG11|NO_KEY|35083|not exposed|0.009471|
|SF00|NO_KEY|35029|not exposed|0.009465|
|SF01|NO_KEY|33446|not exposed|0.009004|
|SF10|NO_KEY|35190|not exposed|0.009482|
|SF11|NO_KEY|35015|not exposed|0.009415|
|SL00|NO_KEY|33696|not exposed|0.009005|
|SL01|NO_KEY|33599|not exposed|0.009050|
|SL10|NO_KEY|35290|not exposed|0.009561|
|SL11|NO_KEY|35376|not exposed|0.009629|
|WF00|NO_KEY|35701|not exposed|0.009598|
|WF01|NO_KEY|35258|not exposed|0.009477|
|WF10|NO_KEY|35946|not exposed|0.010011|
|WF11|NO_KEY|35649|not exposed|0.010204|
|CG00|NO_KEY|35984|not exposed|0.009839|
|CG01|NO_KEY|33655|not exposed|0.009067|
|CG10|NO_KEY|34981|not exposed|0.009453|
|CG11|NO_KEY|35810|not exposed|0.010119|
|RF00|NO_KEY|34069|not exposed|0.009183|
|RF01|NO_KEY|33558|not exposed|0.009449|
|RF10|NO_KEY|35321|not exposed|0.009567|
|RF11|NO_KEY|35069|not exposed|0.009499|
|AP00|NO_KEY|36294|not exposed|0.009874|
|AP01|NO_KEY|33410|not exposed|0.008979|
|AP10|NO_KEY|36252|not exposed|0.009836|
|AP11|NO_KEY|35999|not exposed|0.009748|
|NT00|NO_KEY|35945|not exposed|0.009492|
|NT01|NO_KEY|33661|not exposed|0.006355|
|NT10|NO_KEY|35693|not exposed|0.005150|
|NT11|NO_KEY|35764|not exposed|0.006382|
|SP00|NO_KEY|36241|not exposed|0.006172|
|SP01|NO_KEY|36415|not exposed|0.009886|
|SP10|NO_KEY|35093|not exposed|0.009455|
|SP11|NO_KEY|35894|not exposed|0.009738|


This excludes only these 40 affine-deck cells under common resets and this one reading. It does not cover other digit readings, wider dials, arbitrary decks or other cipher families. Input and output seals are committed; full numeric input/output remain in ignored generated/eye storage.

## Deck-free theorem and relaxation

If P_t=U_a0 o ... o U_a(t-1), emission is D_0(P_t(2a_t)); deck injectivity makes equal labels equivalent to equal initial-deck sites, so every within-body pair is a public equation/inequality in letters and selectors alone. Cancelling the common prefix yields2a_i=U_ai o ... o U_a(j-1)(2a_j) for an equal pair. The exact relaxation uses every equal and unequal pair at gaps 1..12, shared ciphertext-prefix variables, distinct sibling letters and globally shared selector bits. Every legal key satisfies it, so UNSAT is sound for arbitrary decks. A41 includes all smaller legal alphabets because each index's reader/actions are independent of alphabet size.

All 40 cells preserve the two parity rails under T and fix 82. Under U=S o T, parity toggles except on82->0; an odd-gap equality must traverse that exceptional edge an odd number of times. In particular, a gap3 equality forces its earlier letter index to 0. None has an unconditional parity invariant under all U, so no unconditional parity-only kill is used. [THEORY_B.md](../results/wf_frozen_eye_run_20261030/THEORY_B.md) states the proof, every cell's crossing condition and exact scope. The conditional theorems also hold for the 1,722-cell wider grid; geometry-specific UNSAT does not transfer there, and no wider-grid exclusion is claimed here.

## Controlled implementation and power

CP-SAT uses integer/table/element constraints; CNF uses one-hot tokens, sequential cardinality clauses and global selector implications. Their public site equations are evaluated separately by forward composition and chronological inverse transport. Both lazily add exact forbidden-window constraints and validate all required pairs before SAT. They share the proved sound equal-chain domain reducer, explicitly disclosed; a shared reducer contradiction is verified by a native empty clause, not represented as two independent reducer proofs. Assignments remain internal and are discarded.

All 64 fresh uniform-deck plants pass both encoders across eight cells, balanced 32 EN/32 FI, with public TB3/A+BE3 source texts and the published 1,027-character framing. True letters and selectors are supplied in these full-size **soundness controls** and independently checked through forward physical sites; they earn no recovery credit. Final source revisions are replayed on one full-size witness per cell. The completed N11,A3/4 audit covers **23,720 word/key checks and 120 legal selector tuples**, including duplicate-action choices, modulo arbitrary-deck face renaming. All 90 exact feasibility fixtures agree with brute force in both encoders. All 3,280 catalogue actions pass the rail-property check.

Timing and correction: the original frozen enumerator covered 22,696 checks and 60 exact fixtures before the pilot, but incorrectly omitted two degenerate N11 A4 cells using the N83 distinct-choice requirement. The constructor applies that rejection only at N83. After the pilot had already failed, and before any B Eye use, a separate [TOY_SCOPE_ADDENDUM_B.json](../results/wf_frozen_eye_run_20261030/TOY_SCOPE_ADDENDUM_B.json) completes 1,024 additional word/key checks and 30 exact pattern fixtures on both unchanged encoders. Every check passes. Original frozen source and receipts remain preserved; the addendum supplies no retrospective power or recovery credit and changes no verdict.

Actual wrong-composition, reader+1 and no-reset physical consumers change all 64 planted ciphertexts; a real gap-off-one consumer loses the boundary equality; a dropped-inequality consumer wrongly accepts its explicit negative fixture and is caught. Two logged harness logic fixes were needed: no-reset preserves within-body equality patterns, so its expected value was changed to full emitted-ciphertext equality; the toy-cell scope omission was completed as described above. No legal key was excluded by the relaxation and no solver returned a wrong value. All six B verdicts, joint-status combinations, gap-receipt formats and rejection cases were serialized/rehearsed before the pilot. [CONTROL_CHECKLIST.json](../results/wf_frozen_eye_run_20261030/CONTROL_CHECKLIST.json) names the original consumers and the explicitly dated addendum.

The pilot plan and controlled source pins were committed before the first pilot call. Maximum four saved K0 blocks (two from lane 13's 703 bulk and two from lane 1's R63 bulk) and four uniform no-double blocks are tested in WF11/BG00/RF11, each encoder capped at 45 inclusive seconds. The 90% rule is enforced **per cell**, hence 4/4 at this size. A prewritten futility stop follows each complete matched block if the remaining blocks cannot reach the threshold; unstarted views are NOT_RUN. There is no population-power or independence claim for repeated cell views of one source block.

|Cell|Kind|SAT|UNSAT|UNKNOWN|NOT_RUN|
|---|---|---:|---:|---:|---:|
|WF11|K0|0|1|1|2|
|WF11|uniform|0|0|2|2|
|BG00|K0|0|1|1|2|
|BG00|uniform|0|0|2|2|
|RF11|K0|0|1|1|2|
|RF11|uniform|0|1|1|2|


Pilot process time total: 747.455216 seconds. B verdict: **RELAXATION_WEAK**. Arbitrary-deck cells excluded: **none**.

Only the two step 703 K0 blocks and two uniform blocks were solved; the two R63 K0 blocks and the other uniform blocks stayed NOT_RUN. The finalizer table below counts Eye-application statuses; zero means that application was not run.

|Verdict|Excluded cells|SAT|UNKNOWN|
|---|---|---:|---:|
|RELAXATION_WEAK|none|0|0|


The frozen power rule failed, so Stage B never opened the cached Eye bodies, never checked the published target gap receipt, and never applied either relaxation encoder to the Eye. No arbitrary-deck cell is excluded. The capped cases remain mathematically unresolved. The optional stronger-gap retry was not selected; there is no continuation or longer search.

## Reproduction and delivery

[REPRODUCE.md](../results/wf_frozen_eye_run_20261030/REPRODUCE.md) gives the commands and spent-run warning. [VALIDATION_736.json](../results/wf_frozen_eye_run_20261030/VALIDATION_736.json) verifies seals, exact finalizer/table replay, frozen pins and unchanged protocol bytes across the mandatory rebase. [BULK_MANIFEST_FINAL.json](../results/wf_frozen_eye_run_20261030/BULK_MANIFEST_FINAL.json) records every retained generated file by size and SHA256. Dependencies: {"numpy": "2.5.4", "ortools": "9.15.6755", "python-sat": "1.9.dev17"}.

Only task-owned files and notes/pending/step736_IDEAS_ROWS.md are changed. Shared ledgers, maps, AGENTS and other pending files are untouched; no map build was run. Other-clone inputs were read only. No private fixture, historical Eye answer, running-step720/727/731/732/735 content, game/save/login, install, external post/contact, other-process intervention or system/power/event-log access occurred. All task temp/cache/bulk storage is repository-local. Historical pins and receipts are preserved.

Priority was inherited from the owner-described background executor. The wrapper did not make the additional nice attempt mentioned in the frozen protocol; this execution deviation is recorded in EXECUTION_SCOPE_736.json. Solver, geometry, reading, worker count and budget were unchanged; all 40 cells finished.

NEXT: Compile exact short-gap relation tables and overlap constraints, then measure their feasibility power on saved K0 controls before any Eye application.
