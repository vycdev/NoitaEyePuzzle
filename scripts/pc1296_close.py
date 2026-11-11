"""Compact PHASECOV receipts after the mandatory unexplained-cause stop."""
from pc1296_run import *
import csv

guard('closeout_before')
assert read(R/'STAGE0.json')['passed'] and read(R/'AUDIT.json')['passed']
assert read(R/'STAGE1.json')['cause_class']=='iv'
assert not read(R/'STAGE1.json')['next_stage_allowed']
for name in ('PROTOCOL.json','STAGE2.json','EYE_COMPATIBILITY.json'):
    assert not (R/name).exists(), 'FORBIDDEN_POST_STOP_STAGE'

full=G/'STAGE1_FULL.json'
if not full.exists(): full.write_bytes((R/'STAGE1.json').read_bytes())
def compact(value):
    if isinstance(value,list):return [compact(v) for v in value]
    if isinstance(value,dict):return {k:compact(v) for k,v in value.items() if k!='ranks'}
    return value
small=compact(read(full));small['full_rank_receipt']=pin(full)
dump('STAGE1',small)
checkpoint=R/'STAGE1_CHECKPOINT.json'
if checkpoint.exists():
    (G/'STAGE1_CHECKPOINT.json').write_bytes(checkpoint.read_bytes());checkpoint.unlink()

dump('STAGE2_3_SKIP',dict(status='NOT_RUN_EXPLICIT_RULE_STOP',cause_class='iv',
    rule='Task Stage1: under source dominance(iii) or unexplained(iv), stop; no vector tuning.',
    blocker='The owner-directed class(iv) stopping rule forbids refreeze, fresh pilot and Eye cell scores. Neither100 nor200 references met the90..99 percent own-coverage requirement in every arm/target.',
    FI_T_narrow_accepted_of200={'40':182,'100':178,'200':176},
    refreeze_run=False,fresh_pilot_run=False,eye_cells_scored=0,C0nd_map_controls_run=False,
    compatible_set='UNRESOLVED',narrow3j_plus1_membership='UNRESOLVED',nearest_compatible='UNRESOLVED',
    plant_recommendation='Retain L1249/readers3j/advance+1 solely as existing practice baseline; no replacement validated.',
    mandated_solver_status='the phase vector cannot separate deck laws without knowing the text source',
    scientific_scope='Operational no-verdict status; book dominance is not demonstrated by these data.',
    key_fit=False,decoder=False,readable_text=False,recovery_gate_credit=0))
with (R/'CELL_STATUS.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['cell','disposition','eye_status']);w.writeheader()
    for c in GRID:w.writerow(dict(cell=label(c),disposition=disposition(c),eye_status='NOT_RUN_CLASS_IV_STOP'))

metas=[read(p) for p in sorted(G.glob('*_meta.json'))]
assert sum(x['plants'] for x in metas)==7680
assert sum(x['roundtrip_characters'] for x in metas)==7887360
bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
dump('BULK_MANIFEST',dict(files=bulk,total_bytes=sum(p['bytes'] for p in bulk),
    total_roundtripped_plants=7680,fresh_plants=7040,historical_replays=640,roundtrip_characters=7887360,
    arrays=len(list(G.glob('*.npy'))),sample_packets=len(list(G.glob('*_packet*.json'))),
    historical_inputs_read_only=True,source_metadata=pin(ROOT/'results/phasepos_1293_20261111/SOURCES.json'),
    historical_protocol=pin(OLD/'PROTOCOL.json'),
    implementation_pins=[pin(ROOT/'scripts'/name) for name in (
        'pc1296_common.py','pc1296_run.py','pc1296_close.py','pf1295_run.py',
        'pf1295_experiment.py','tq1283_common.py','eg1279_generator.py','eg1279_common.py')],
    regenerate=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/pc1296_run.py '+s for s in ('setup','stage0','stage1','details','audit')]+[
        '/Users/vycdev/eyeloop/venv/bin/python -B scripts/pc1296_close.py'],
    note='Regenerate into an empty task-owned generated/pc1296 and results/phasecov_1296_20261111 destination. Historical inputs/answers remain untouched. Do not execute refreeze/pilot/main after this class(iv) stop.'))
guard('closeout_science_and_receipts_complete')
dump('CLOSEOUT',dict(start_utc=START.isoformat(),end_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
    charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),limit_seconds=9000,
    science_finish_charged_awake_seconds=481.33,max_numerical_workers=1,max_task_processes=2,
    helper_processes_remaining=0,packages_installed=0,downloads=0,other_lane_writes=False,
    private_fixture_access=False,historical_answer_access=False,eye_key_fit=False,eye_decoder=False,
    eye_cell_scores=0,readable_text=False,phase_vector_tuned=False,
    forbidden_shared_ledgers_edited=False,research_map_build_run=False,
    gate='98% plus proven equivalence; unchanged; no recovery credit',
    result='CLASS_IV_UNEXPLAINED_REQUIRED_STOP',
    next_task='Measure FI/T conditional coverage across independent200-plant banks, with books stratified and the phase vector frozen.'))
