import json,hashlib,subprocess,pathlib,datetime
from scan683 import D,G,clock
clock('delivery_before');old=D.parent/'repeat_map_low_passage_mode_20261030';root=D.parents[1]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=read(D/'TABLES.json'); b=read(G/'rebuild/TABLES.json'); c=read(old/'TABLES.json');assert a==b==c
assert (D/'TABLES.md').read_bytes()==(G/'rebuild/TABLES.md').read_bytes()==(old/'TABLES.md').read_bytes()
assert (G/'census_rows.jsonl').read_bytes()==(old/'generated/census_rows.jsonl').read_bytes()
assert read(D/'REUSE.json')==read(old/'REUSE.json')
assert read(D/'PILOT_SELECTION.json')==read(old/'PILOT_SELECTION.json')
for k in ('distinct_trials','book_by_trial','language_counts','distinct_books','arms','packets','characters','regenerated_trials','regenerated_packets','complete_packet_identity','independent_measures_match'):assert read(D/'AUDIT.json')[k]==read(old/'AUDIT.json')[k],k
assert read(D/'CENSUS_SCAN.json')['graph_routes_agree']==45056 and read(D/'FULL_SHAPE.json')['status']=='PASS' and read(D/'DETECTOR_CONTROL.json')['status']=='PASS' and read(D/'REBUILD.json')['status']=='PASS'
assert read(D/'CONTROLS.json')['status']=='PASS' and read(D/'TIMING_GATE.json')['status']=='PASS'
for f,h in read(D/'REPLAY_FREEZE.json')['code_sha256'].items():assert sha(D/f)==h,f
source=subprocess.check_output(['git','show','99caea60:results/repeat_map_delay_tension_20261030/detector661.cjs']);assert source==(G/'detector661.cjs').read_bytes()
receipt={'status':'COMPLETE_DESCRIPTIVE','scope':'same exposed 661 cohort; prior pilot exposure and initial control ordering failure retained','compact_rows_equal_original':True,'replayed_tables_canonical_json_equal_original_and_separate_consumer':True,'markdown_equal_original_and_separate_consumer':True,'reuse_identical':True,'pilot_ids_identical':True,'audit_id_and_outputs_match':True,'published_detector_wrapper_matches_99caea60':True,'frozen_code_unchanged':True,'graph_routes_agree':45056,'pilot_after_coherent_controls':True,'no_new_source_key_arm_target_or_null_sampling':True,'tables_sha256':sha(D/'TABLES.json'),'compact_rows_sha256':sha(G/'census_rows.jsonl'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(D/'REPLAY_VALIDATION.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
# Original compact tables remain the canonical committed copy; duplicate replay tables stay in ignored storage.
for f in ('TABLES.json','TABLES.md'):
 p=D/f;(G/('replayed_'+f)).write_bytes(p.read_bytes());p.unlink()
clock('delivery_checkpoint')
