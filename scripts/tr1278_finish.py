"""Close the required Stage0 stop path without inventing later results."""
from tr1278_common import *
from tr1278_replay import replay,manifest
def main():
    clock('stage0_closeout')
    proof=read(G/'outputs/stage0_row_proofs.json')
    assert proof['status']=='CAPPED','THIS_CLOSEOUT_IS_FOR_THE_ROW_PROOF_CAP_PATH_ONLY'
    assert not (G/'outputs/dev_FI_completion.json').exists(),'DO_NOT_OVERWRITE_LATER_STAGE_RESULTS'
    controls=read(R/'STAGE0_CONTROLS.json');call=read(R/'ROW_PROOFS.json')['call']
    queried=proof['queried_total'];fixed=sum(map(len,proof['fixed_rows'].values()));classified=len(proof['queries'])
    rows=read(G/'outputs/stage0_row_proofs.json.rows.json');pending=rows['current']
    stats=proof['progress'];sol=stats['solver'];elapsed=clock('closeout_summary')
    prefiles=sorted((G/'outputs').glob('stage0_controls.json.control_[0-9]'))
    pre=[read(v) for v in prefiles]
    dump('HELPER_HISTORY',dict(utc=utc(),initial_helper_tag='stage0_controls',initial_completed=sum(bool(v.get('keys')) for v in pre),initial_cap_seconds=180,initial_status='ERROR_AFTER_TENTH_CASE_CAPPED',initial_record=pin(G/'outputs/stage0_controls.json'),initial_log=pin(G/'outputs/stage0_controls.log'),correction='Constant-fold fully supplied action matrices and batch sound suffix implications. This changes helper performance, not the narrow law or row-guard semantics.',final_controls=pin(R/'STAGE0_CONTROLS.json'),final_code=pin(R/'CONTROLS_CODE.json'),scope='Development implementation correction; initial cap preserved; no semantic mismatch was observed, and full final controls include both UNSAT faults and exhaustive finite row classes.'))
    stage0=dict(status='INCOMPLETE_ROW_CLASSIFICATION_TIME_CAP',controls='PASS',row_query_cap=1200,row_call_seconds=call['seconds'],queried_rows=queried,queried_classified=proof['queried_classified'],all_rows=27*83,classified_rows=classified,fixed_rows=fixed,nonliteral_fixed_rows=sum(len(ff) for j,ff in proof['fixed_rows'].items() if j!='0'),free_witness_rows=len(proof['free_rows']),unknown_rows=len(proof['unknown_rows']),pending_row=pending,pending_row_value=read(G/'inputs/dev_FI_prefix_key.json')['T'][pending[0]][pending[1]],reason=proof['reason'],progress=stats)
    not_run=dict(status='NOT_RUN',reason='Required exact prefix-row partition did not pass Stage0; stop-on-failure rule. No completion failure or success measured.')
    final=dict(utc=utc(),start=START,elapsed_seconds=elapsed,status='STOP_STAGE0_ROW_PROOF_CAP',stage0=stage0,fi_completion=dict(not_run,seconds=None,distinct_suffix_texts=None,certified_keys=0),en_prefix=dict(status='NOT_RUN',reason='Stage1 FI success prerequisite not reached',cap_if_reached=840),fresh_rungs=[dict(fraction=f,status='NOT_RUN',plants_tested=0,passes=None,null_status='NOT_RUN',reason='Stage1 FI success prerequisite not reached') for f in (.75,.5,.25)],tracked=dict(solver='TCROWS1278 row-restricted1245 + card-provenance decoder',version='1249 narrow identity/3-cycle/two swaps; names supplied; k=26',lowest_passing_known_letter_rung=None,counts_reached='10/10 near-complete-key controls; no development or fresh full-completion trial',development_known_counts=[73,76,87,75,102,92,88,89,84],known_total=766,characters=1027,budget=dict(stage0_classification=1200,fi_completion_if_reached=900,en_prefix_if_reached=840,fresh_prefix_plus_completion_if_reached=[840,900])),gate_credit=0,no_eye_read_hash_or_fit=True,readable_scope='Synthetic near-complete-key control texts only; no new FI development suffix or Eye text.',next='Test conditional trace-preserving FI completion with witnessed prefix rows hard-fixed, explicitly making no global entailment claim.')
    dump('STAGE0',stage0);dump('FINAL',final);checkpoint('STAGE0',status=final['status'])
    note=f'''# TCROWS — step 1278, lane 2

**Full-size row-only recovery remains unanswered: the required exact prefix-row classification capped before FI completion.** Correctness controls pass, but the first variable-row query, **b({pending[1]})={stage0['pending_row_value']}**, is unresolved after **{call['seconds']:.2f}s** of the frozen 1,200s classification allocation. No new FI suffix or readable Eye text appeared; only synthetic control texts were recovered.

|Stage / check|Result|
|---|---|
|Known-key round trips|10/10; 10,270 characters|
|True-key controls with three rows free|10/10 exact full texts; all other rows hard-fixed|
|Wrong fixed row; complete legal wrong action|Both UNSAT; no row repaired or released|
|Independent six-card / two-letter enumeration|All 66 legal keys checked; one full-text certificate; all 12 prefix row classes agree|
|FI prefix row classification|{proof['queried_classified']}/{queried} queried rows classified, all in the already-fixed identity move; {classified}/2,241 total rows classified; {len(proof['unknown_rows'])} UNKNOWN|
|FI completion / distinct suffix texts|NOT RUN / not measured; 900s completion allocation unused|
|EN prefix; fresh 75%, 50%, 25%; shuffled null|NOT RUN: FI completion prerequisite not reached|

The immutable baseline is **7d20f7b8d5c407bd78f50f5bd0762bbf23f01e94**, including 1275's frozen narrow law, supplied names and read bank, and selected S3 branch **(6,70),(7,83)**. Only its already-certified FI prefix key and **766 named letters / 766 glyphs / 360 prefix-contained ties** enter classification. Queries come from that replayed key's inverse observation paths, not planted answers. Each queried row gets one negated-value SAT query against all prefix observations; other witness rows are never fixed to help prove it. UNSAT proves fixed, a legal independently replayed alternative proves free, and a cap proves neither. Unqueried rows would be classified afterward. **{stage0['nonliteral_fixed_rows']} variable rows were proved fixed and {len(proof['free_rows'])} free-row witnesses were found in this full-size run.** This does not reclassify 1275's nine independently witnessed ambiguous moves.

The built completion solver restricts the pinned 1245 bijection/support encoding to free action rows; fixed rows and known letters are constants/hard units, never assumptions. A literal forward deck carries free-row provenance; the bank forces each decoded letter, and contradictions add guarded clauses. Whole-suffix blocking enumerates distinct texts. It passes the near-complete-key and exhaustive reduced controls, but has no full-size recovery result. The failed query used **{stats['rounds']:,} native SAT calls/refinement rounds, {sol['decisions']:,} decisions, {sol['conflicts']:,} conflicts**, and {stats['word_equations']} active observations. These are row-proof costs, not completion branches.

The initial shared-180s control helper completed 9/10 before its tenth control capped at 175.51s and the assertion reported ERROR. Constant-folding supplied actions and batching suffix implications fixed that helper's performance; the final complete control suite passes in **{controls['call']['seconds']:.2f}s**, with the initial failure preserved. No semantic mismatch was observed. Against 1275's FI extension (1,337 rounds, CAPPED; 875.87s inclusive with 231.71s prefix), **no matched completion timing or improvement can be claimed**. The requested stop after Stage0 failure leaves all later stages unrun; no claim that FI completion itself failed is made.

**Tracked number:** TCROWS1278 / 1249 narrow law / names supplied / **k=26** / lowest passing known-letter rung **unestablished**; fresh full-recovery count **0 tested**. Development counts/message **[73,76,87,75,102,92,88,89,84]**, total 766/1,027. Budget: classification 1,200s; gated settings were completion 900s, EN prefix 840s; fresh 840+900s pipeline was never reached or frozen. No 3/4 recovery-gate credit or actual-input authorization.

Start **{START}**; nonsleeping Mac UTC is charged as awake. One single-thread solver child at a time, timed and reaped; disk checked before every launch. All writes are task-local; shared ledgers/maps, other lanes, historical inputs, settings and processes are untouched. Compact receipts: `results/tcrows_1278_20261110/`; ignored bulk: `generated/tr1278/`; input/certificate replay: `scripts/tr1278_replay.py`. The row-proof encoding is shared with 1245; no independent DRAT proof is claimed.

NEXT: Test conditional trace-preserving FI completion with witnessed prefix rows hard-fixed, explicitly making no global entailment claim.
'''
    (ROOT/'notes/TCROWS_20261110.md').write_text(note)
    pending_text=f'''# Step 1278 — TCROWS, lane 2

The row-only solver recovers all ten synthetic three-free-row controls and agrees with exhaustive six-card checks, but full-size completion remains untested. Exact global prefix-row certification caps on b({pending[1]}) after {call['seconds']:.2f}s, so FI completion, EN prefix, fresh rungs and the shuffled null are not run; no readable Eye text or recovery-gate credit appears.

|Tier|Hypothesis / expected observation|Test|Result / numerical scope|Evidence|
|---|---|---|---|---|
|1|Hard-fixed prefix-implied rows leave a small exact suffix-completion puzzle.|Pinned1245 free-row encoding and literal card-provenance decoder; exact single-row alternatives against the prefix.|UNCLEAR: Stage0 row partition incomplete, {proof['queried_classified']}/{queried} queried rows classified (identity only); {len(proof['unknown_rows'])}/2,241 total UNKNOWN; first b({pending[1]}) query capped after {stats['rounds']:,} rounds / {sol['decisions']:,} decisions. FI completion NOT_RUN; no family exclusion.|[Report](../TCROWS_20261110.md); results/tcrows_1278_20261110/ROW_PROOFS.json|
|1|A row-only decoder preserves hard facts and agrees with finite exhaustive puzzles.|10 roundtrips,10 three-row completions,two wrong-fixed faults,66 legal six-card keys and12 prefix row classes.|PASS:10/10 roundtrips /10,270 chars;10/10 exact completions;both faults UNSAT;finite text/row sets agree. Initial180s helper cap9/10 preserved; final full suite6.65s. Supplied near-complete-key controls only.|results/tcrows_1278_20261110/STAGE0_CONTROLS.json; HELPER_HISTORY.json|

Tracked-number row: TCROWS1278 | 1249 narrow identity/3-cycle/two swaps; names supplied; k=26 | lowest passing known-letter rung UNESTABLISHED; fresh0 tested | development766/1027 known; counts[73,76,87,75,102,92,88,89,84] | classification1200s; gated prefix840s+completion900s unrun.

NEXT: Test conditional trace-preserving FI completion with witnessed prefix rows hard-fixed, explicitly making no global entailment claim.
'''
    target=ROOT/'notes/pending/step1278_IDEAS_ROWS.md';target.parent.mkdir(exist_ok=True);target.write_text(pending_text)
    note=note.replace('Each queried row gets one negated-value SAT query','The protocol asks one negated-value SAT query per queried row').replace('The failed query used','Classification used').replace('settings and processes are untouched','settings and unrelated processes are untouched')
    (ROOT/'notes/TCROWS_20261110.md').write_text(note)
    replay();manifest();checkpoint('CLOSEOUT',status=final['status'])
    dump('DELIVERY_CODE',dict(utc=utc(),files=[pin(v) for v in sorted((ROOT/'scripts').glob('tr1278_*.py'))],notes=[pin(ROOT/'notes/TCROWS_20261110.md'),pin(target)],post_control_change='Witness filenames now include an output namespace to prevent finite/full-size collisions; SAT and decoder semantics unchanged. Final replay regenerates all ten controls and independently re-enumerates tiny text/row sets, without SAT.'))
    print('CLOSEOUT',final['status'],flush=True)
if __name__=='__main__':main()
