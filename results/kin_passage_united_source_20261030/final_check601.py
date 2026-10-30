import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,hashlib,datetime
import run601 as R
P=R.P
R.clock('before_delivery_checks')
assert R.load(P/'CONTROLS.json')['pipeline_pins']==R.pipeline_pins()
assert R.sha(P/'PROTOCOL.json')==R.load(P/'PROTOCOL_SEAL.json')['sha256']
assert R.load(P/'RESULT.json')['status']=='COMPLETE_TRADEOFF'
assert R.load(P/'PILOT.json')['main_authorized']
assert R.load(P/'BRANCH_CONTROLS.json')['status']=='PASS'
assert R.load(P/'SUMMARY_REBUILD.json')['status']=='PASS'
assert R.load(P/'AUDIT_REDUCTION_FIX.json')['status']=='PASS'
rows=R.reload_rows('');assert len(rows)==384
assert all(r['source_audit']['status']=='PASS' for r in rows)
assert all(sum(r['opportunities'][:32])==1152 and r['physical_characters_each_direction']==1027 for r in rows)
assert all(r['source_audit']['links_retained']==515 for r in rows if '-U-' in r['arm'])
assert R.canon(R.table(rows))==R.canon(R.load(P/'TABLES.json'))
assert R.canon(R.intervals(rows))==R.canon(R.load(P/'CONTRASTS.json'))
for q in R.load(P/'DEPENDENCY_FACTORY_PINS.json')['files']:
 p=P/'generated/factory'/q['path'];assert p.stat().st_size==q['bytes'] and R.sha(p)==q['sha256']
R.save(P/'DELIVERY_CODE_PINS.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_current_owned_code':[{'path':p.name,'bytes':p.stat().st_size,'sha256':R.sha(p)} for p in sorted(P.iterdir()) if p.suffix in ('.py','.cjs','.cpp')],'original_completed_pilot_seal':'CODE_SEAL.json','corrected_reducer_seal':'FINAL_AUDIT_CODE_SEAL.json'})
R.save(P/'FINAL_CHECKS.json',{'status':'PASS','retained_main_packets':len(rows),'feasible_arms':6,'impossible_arms':0,'main_united_link_checks':128,'links_each':515,'all_pipeline_and_protocol_pins_current':True,'all_factory_files_rehashed':55,'all_compact_primary_tables_and_contrasts_canonical_equal':True,'all_source_and_physical_receipts_checked':True,'git_whitespace_and_artifact_budget':'Run after staging; see final delivery and CLOCK.jsonl.','safe_scope':'Only exact completed dependencies and task-owned generated inputs; no Eye fitting or recovery-gate credit.'})
R.clock('delivery_checks_pass')
