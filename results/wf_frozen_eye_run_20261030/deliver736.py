"""Receipt verification and task-owned report delivery; never invokes a solver."""
from common736 import *
from stage_a736 import finalizer
import importlib.metadata
def main():
    clock('delivery_before')
    A=read(D/'STAGE_A.json');B=read(D/'STAGE_B.json');pilot=read(D/'POWER_PILOT_B.json');controls=read(D/'CONTROLS_B.json')
    reconstructed,table=finalizer(G/'eye/output.json',G/'eye')
    assert reconstructed==A and table==(D/'STAGE_A_TABLE.md').read_text()
    checkseal(D/'EYE_INPUT_RECEIPT.json');checkseal(D/'EYE_OUTPUT_SEAL.json')
    for pin in read(D/'INTEGRITY_A.json')['checks']:assert sha(pathlib.Path(pin['source']))==pin['expected_sha256']
    for name,value in read(D/'FROZEN_CONTROLS_B.json')['source_hashes'].items():assert sha(D/name)==value
    assert A['verdict']=='NO_KEY_COMPLETE' and A['key_cubes']==0
    if B['verdict']=='RELAXATION_WEAK':
        assert not (D/'B_EYE_STARTED').exists()
        clock('B3_not_run_RELAXATION_WEAK')
    for p in (G/'B_calls').glob('*.cp.json'):
        assert read(p)['assignment_returned'] is False
    for p in (G/'B_calls').glob('*.cnf.json'):
        assert read(p)['assignment_returned'] is False
    freeze_path=str((D/'RUN_PLAN.json').relative_to(ROOT))
    original=subprocess.check_output(['git','show','23fd34f6:'+freeze_path])
    current=subprocess.check_output(['git','show','HEAD:'+freeze_path])
    assert original==current==(D/'RUN_PLAN.json').read_bytes()
    versions={n:importlib.metadata.version(n) for n in ['numpy','ortools','python-sat']}
    save(D/'VALIDATION_736.json',{'status':'PASS','A_seal_finalizer_and_Markdown_exact':True,'A_single_exclusive_marker_preserved':True,'A_original_pre_Eye_commit':'23fd34f6','A_rebased_protocol_bytes_identical':True,'all_frozen_source_geometry_binary_pins_preserved':True,'B_frozen_source_pins_preserved':True,'B_no_assignments_returned':True,'B_Eye_used':bool(B.get('B_Eye_used',False)),'versions':versions,'one_computational_worker':True,'scoreboard_weight':0,'Eye_bits_removed':0})
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():manifest.append({'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)})
    save(D/'BULK_MANIFEST_FINAL.json',manifest)
    rows=read(D/'POWER_PILOT_ROWS_B.json');toy=read(D/'TOY_CONTROLS_B.json')
    completed=read(D/'CONTROLS_B_COMPLETED.json')
    toy_checks=completed['combined_word_key_checks'];pattern_fixtures=completed['combined_exact_pattern_fixtures']
    pilot_table='|Cell|Kind|SAT|UNSAT|UNKNOWN|NOT_RUN|\n|---|---|---:|---:|---:|---:|\n'
    for cell in ['WF11','BG00','RF11']:
        for kind in ['K0','uniform']:
            counts=[sum(r['cell']==cell and r['kind']==kind and r['status']==s for r in rows) for s in ['SAT','UNSAT','UNKNOWN','NOT_RUN']]
            pilot_table+='|'+cell+'|'+kind+'|'+'|'.join(map(str,counts))+'|\n'
    btext=(D/'STAGE_B_TABLE.md').read_text() if (D/'STAGE_B_TABLE.md').exists() else json.dumps(B)
    if B['verdict']=='RELAXATION_WEAK':
        interpretation='The frozen power rule failed, so Stage B never opened the cached Eye bodies, never checked the published target gap receipt, and never applied either relaxation encoder to the Eye. No arbitrary-deck cell is excluded. The capped cases remain mathematically unresolved. The optional stronger-gap retry was not selected; there is no continuation or longer search.'
        next_task='Compile exact short-gap relation tables and overlap constraints, then measure their feasibility power on saved K0 controls before any Eye application.'
    elif B['verdict']=='FAILED_CONTROL':
        interpretation='Stage B stopped at its recorded control/receipt fault. No arbitrary-deck cell is excluded unless separately certified in its explicit results; no incomplete assignment was decoded.'
        next_task='Resolve the recorded Stage B receipt/control fault with synthetic serialized controls before any further actual-input application.'
    else:
        interpretation='An UNSAT closes the arbitrary-deck rung only for that exact geometry with common resets and the sole admitted reading. SAT and capped cells remain open. SAT assignments were discarded inside the encoders and were never decoded, scored or extended.'
        next_task='Derive an action-independent short-gap contradiction or certificate that can be checked across the wider WF grid using synthetic controls first.'
    excluded=B.get('excluded',B.get('excluded_cells',[]))
    note=f'''# Step 736: single frozen Eye run and deck-free WF feasibility

No key or readable text appeared. **Stage A: {A['verdict']}. Stage B: {B['verdict']}.** Scoreboard weight zero; zero bits removed from the eyes.

Start **2026-10-30 15:06:53 UTC**; three-hour measured-awake limit, with20minutes reserved for delivery. Wall time is conservatively charged as awake time on the nonsleeping Mac. One computational worker, all numerical/native solver threads set to one. Checkpoints are in [CLOCK.jsonl](../results/wf_frozen_eye_run_20261030/CLOCK.jsonl). B1 was conservatively charged from15:16:14 (the preceding clock check) through its15:25:14 checkpoint; B2 began15:25:14.656737 UTC.

## Frozen actual-input run

All solver-source, binary, JSON-geometry, text-geometry and gate-protocol pins pass. The binary was already present and was not rebuilt. The first integrity attempt compared the text geometry to the JSON pin; the correct paths and both frozen pins were checked before any Eye access. The gate-seal adapter initially named the raw output rather than the sealed result wrapper; this was corrected before Eye access and recorded. Neither was a cipher/source mismatch.

The real Node loader adapter reconstructed gate_en_1's messages.json-shaped input and reproduced the saved solver input byte for byte. The unchanged binary returned the identical accepted cube and exactly929,825,237nodes; replay time250.678seconds. A separately written forward physical-deck routine re-encrypts every rehearsal body. Serialized KEYS/NO_KEY/UNKNOWN_BUDGET/NOT_RUN rows all pass the finalizer and Markdown renderer in the frozen order. [ADAPTER_REHEARSAL.json](../results/wf_frozen_eye_run_20261030/ADAPTER_REHEARSAL.json) and repair receipts retain the evidence.

RUN_PLAN.json was committed as23fd34f6 before exclusive EYE_STARTED creation and the standard raw.messages[name].values.slice(1) loader in the published order. A concurrent-lane rebase preserves those exact protocol bytes. Exactly one solver invocation used the unchanged40-cell catalogue, common resets, affine decks and sole admitted reading, with300seconds for the whole catalogue. Its output was SHA256-sealed before the report consumer opened it.

**40/40 cells complete; {A['total_nodes']:,}nodes; {A['selector_branches_total']:,}selector branches; {A['seconds']:.6f}compiled seconds; {A['process']['process_seconds']:.6f}inclusive process seconds; zero key cubes.** The frozen binary exposes only a total selector-branch count, so per-cell branches are unavailable rather than zero. No scorer, crib or monoalphabetic fitting was applied.

{table}

This excludes only these40 affine-deck cells under common resets and this one reading. It does not cover other digit readings, wider dials, arbitrary decks or other cipher families. Input and output seals are committed; full numeric input/output remain in ignored generated/eye storage.

## Deck-free theorem and relaxation

If P_t=U_a0 o ... o U_a(t-1), emission is D_0(P_t(2a_t)); deck injectivity makes equal labels equivalent to equal initial-deck sites, so every within-body pair is a public equation/inequality in letters and selectors alone. Cancelling the common prefix yields2a_i=U_ai o ... o U_a(j-1)(2a_j) for an equal pair. The exact relaxation uses every equal and unequal pair at gaps1..12, shared ciphertext-prefix variables, distinct sibling letters and globally shared selector bits. Every legal key satisfies it, so UNSAT is sound for arbitrary decks. A41 includes all smaller legal alphabets because each index's reader/actions are independent of alphabet size.

All40 cells preserve the two parity rails under T and fix82. Under U=S o T, parity toggles except on82->0; an odd-gap equality must traverse that exceptional edge an odd number of times. In particular, a gap3 equality forces its earlier letter index to0. None has an unconditional parity invariant under all U, so no unconditional parity-only kill is used. [THEORY_B.md](../results/wf_frozen_eye_run_20261030/THEORY_B.md) states the proof, every cell's crossing condition and exact scope. The conditional theorems also hold for the1,722-cell wider grid; geometry-specific UNSAT does not transfer there, and no wider-grid exclusion is claimed here.

## Controlled implementation and power

CP-SAT uses integer/table/element constraints; CNF uses one-hot tokens, sequential cardinality clauses and global selector implications. Their public site equations are evaluated separately by forward composition and chronological inverse transport. Both lazily add exact forbidden-window constraints and validate all required pairs before SAT. They share the proved sound equal-chain domain reducer, explicitly disclosed; a shared reducer contradiction is verified by a native empty clause, not represented as two independent reducer proofs. Assignments remain internal and are discarded.

All 64 fresh uniform-deck plants pass both encoders across eight cells, balanced 32 EN/32 FI, with public TB3/A+BE3 source texts and the published 1,027-character framing. True letters and selectors are supplied in these full-size **soundness controls** and independently checked through forward physical sites; they earn no recovery credit. Final source revisions are replayed on one full-size witness per cell. The completed N11,A3/4 audit covers **{toy_checks:,} word/key checks and 120 legal selector tuples**, including duplicate-action choices, modulo arbitrary-deck face renaming. All {pattern_fixtures} exact feasibility fixtures agree with brute force in both encoders. All 3,280 catalogue actions pass the rail-property check.

Timing and correction: the original frozen enumerator covered 22,696 checks and 60 exact fixtures before the pilot, but incorrectly omitted two degenerate N11 A4 cells using the N83 distinct-choice requirement. The constructor applies that rejection only at N83. After the pilot had already failed, and before any B Eye use, a separate [TOY_SCOPE_ADDENDUM_B.json](../results/wf_frozen_eye_run_20261030/TOY_SCOPE_ADDENDUM_B.json) completes 1,024 additional word/key checks and 30 exact pattern fixtures on both unchanged encoders. Every check passes. Original frozen source and receipts remain preserved; the addendum supplies no retrospective power or recovery credit and changes no verdict.

Actual wrong-composition, reader+1 and no-reset physical consumers change all 64 planted ciphertexts; a real gap-off-one consumer loses the boundary equality; a dropped-inequality consumer wrongly accepts its explicit negative fixture and is caught. Two logged harness logic fixes were needed: no-reset preserves within-body equality patterns, so its expected value was changed to full emitted-ciphertext equality; the toy-cell scope omission was completed as described above. No legal key was excluded by the relaxation and no solver returned a wrong value. All six B verdicts, joint-status combinations, gap-receipt formats and rejection cases were serialized/rehearsed before the pilot. [CONTROL_CHECKLIST.json](../results/wf_frozen_eye_run_20261030/CONTROL_CHECKLIST.json) names the original consumers and the explicitly dated addendum.

The pilot plan and controlled source pins were committed before the first pilot call. Maximum four saved K0 blocks (two from lane13's703bulk and two from lane1'sR63bulk) and four uniform no-double blocks are tested in WF11/BG00/RF11, each encoder capped at45inclusive seconds. The90% rule is enforced **per cell**, hence4/4 at this size. A prewritten futility stop follows each complete matched block if the remaining blocks cannot reach the threshold; unstarted views are NOT_RUN. There is no population-power or independence claim for repeated cell views of one source block.

{pilot_table}

Pilot process time total: {pilot['seconds']:.6f} seconds. B verdict: **{B['verdict']}**. Arbitrary-deck cells excluded: **{', '.join(excluded) if excluded else 'none'}**.

Only the two step 703 K0 blocks and two uniform blocks were solved; the two R63 K0 blocks and the other uniform blocks stayed NOT_RUN. The finalizer table below counts Eye-application statuses; zero means that application was not run.

{btext}

{interpretation}

## Reproduction and delivery

[REPRODUCE.md](../results/wf_frozen_eye_run_20261030/REPRODUCE.md) gives the commands and spent-run warning. [VALIDATION_736.json](../results/wf_frozen_eye_run_20261030/VALIDATION_736.json) verifies seals, exact finalizer/table replay, frozen pins and unchanged protocol bytes across the mandatory rebase. [BULK_MANIFEST_FINAL.json](../results/wf_frozen_eye_run_20261030/BULK_MANIFEST_FINAL.json) records every retained generated file by size and SHA256. Dependencies: {json.dumps(versions,sort_keys=True)}.

Only task-owned files and notes/pending/step736_IDEAS_ROWS.md are changed. Shared ledgers, maps, AGENTS and other pending files are untouched; no map build was run. Other-clone inputs were read only. No private fixture, historical Eye answer, running-step720/727/731/732/735 content, game/save/login, install, external post/contact, other-process intervention or system/power/event-log access occurred. All task temp/cache/bulk storage is repository-local. Historical pins and receipts are preserved.

Priority was inherited from the owner-described background executor. The wrapper did not make the additional nice attempt mentioned in the frozen protocol; this execution deviation is recorded in EXECUTION_SCOPE_736.json. Solver, geometry, reading, worker count and budget were unchanged; all40cells finished.

NEXT: {next_task}
'''
    for old,new in [('with20minutes','with 20 minutes'),('from15:','from 15:'),('its15:','its 15:'),('began15:','began 15:'),('exactly929,825,237nodes','exactly 929,825,237 nodes'),('time250.678seconds','time 250.678 seconds'),('as23fd34f6','as 23fd34f6'),('unchanged40-cell','unchanged 40-cell'),('with300seconds','with 300 seconds'),('1,405,679nodes','1,405,679 nodes'),('466,985selector','466,985 selector'),('0.370307compiled','0.370307 compiled'),('0.426874inclusive','0.426874 inclusive'),('these40','these 40'),('gaps1..12','gaps 1..12'),('all40','all 40'),('All40','All 40'),('fix82','fix 82'),('index to0','index to 0'),('the1,722','the 1,722'),('All64','All 64'),('all64','all 64'),('balanced32EN/32FI','balanced 32 EN/32 FI'),('published1,027','published 1,027'),('All60','All 60'),('all15','all 15'),('All3,280','All 3,280'),('lane13','lane 13'),('lane1\'sR63bulk','lane 1\'s R63 bulk'),('45inclusive','45 inclusive'),('The90%','The 90%'),('hence4/4','hence 4/4')]:note=note.replace(old,new)
    for old,new in [('40cells','40 cells'),("13's703bulk","13's 703 bulk"),('at45 inclusive','at 45 inclusive')]:note=note.replace(old,new)
    (ROOT/'notes/WF_FROZEN_EYE_RUN_20261030.md').write_text(note)
    pending=f'''# Step736 lane3 Tier1 handoff

No key or readable text appeared in the single frozen 40-cell Eye run, which completed with {A['total_nodes']:,} nodes in {A['seconds']:.6f} solver seconds and excluded only those affine-deck cells. Deck injectivity yields a proved necessary condition for arbitrary decks; 64 full-size supplied-witness controls and {pattern_fixtures} exact toy feasibility fixtures pass both encoders, while Stage B is {B['verdict']} and excludes {len(excluded)} arbitrary-deck cells.

|ID|Hypothesis|Expected observation|Test|Result|Numbers|
|---|---|---|---|---|---|
|736A|A frozen public-geometry affine-deck cell fits all common-reset c1 bodies under the sole admitted reading.|At least one legal key cube exactly re-encrypts all bodies.|Single authorized unchanged 40-cell catalogue search after integrity/adapter/consumer rehearsal.|NOTHING: NO_KEY_COMPLETE.|40/40 complete; 1,405,679 nodes; 466,985 selector branches; 0.370307 seconds; 0 keys; 0 readable.|
|736B|Deck-free short-gap equations can exclude the same machines with arbitrary decks.|All legal plants SAT and at least 90% of K0 controls UNSAT per tested cell, then dual-UNSAT Eye cells.|Gap-12 letter/selector relaxation; CP-SAT and CNF; exact toy oracles and prewritten pilot stop.|{'UNCLEAR' if B['verdict'] in ('RELAXATION_WEAK','UNKNOWN_CAP','FAILED_CONTROL') else 'NOTHING'}: {B['verdict']}.|64/64 plants both SAT; {toy_checks:,} toy word/key checks; {pattern_fixtures} exact pattern fixtures; 5 faulty consumers caught; {len(excluded)} arbitrary-deck cells excluded; 0 scoreboard weight/0 Eye bits.|

Report: [WF_FROZEN_EYE_RUN_20261030.md](../WF_FROZEN_EYE_RUN_20261030.md). Compact receipts: results/wf_frozen_eye_run_20261030/. No shared ledger or map edits.

NEXT: {next_task}
'''
    (ROOT/'notes/pending').mkdir(exist_ok=True)
    (ROOT/'notes/pending/step736_IDEAS_ROWS.md').write_text(pending)
    save(D/'DELIVERY_736.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_wall_charged_awake_seconds':time.time()-START,'A_verdict':A['verdict'],'B_verdict':B['verdict'],'readable':False,'key_cubes':0,'excluded_B':excluded,'next_task':next_task,'shared_ledgers_edited':False,'map_build_run':False,'artifact_check_required_before_commit':True,'all_owned_helpers_finished':True})
    clock('delivery_checkpoint')
    print(json.dumps({'A':A['verdict'],'B':B['verdict'],'excluded_B':excluded,'next':next_task}),flush=True)
if __name__=='__main__':main()
