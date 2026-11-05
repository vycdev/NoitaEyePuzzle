"""Final read-only puzzle recount and owned-artifact handoff; no engine calls."""
from jq1082_common import *
def main():
 clock('stage6_recount_before');n=0
 for x in read(R/'PINS1082.json')['checks']+read(G/'PIN_SUPPLEMENT_FULL1082.json')['checks']:
  p=Path(x['path']);p=p if p.is_absolute()else ROOT/p
  assert sha(p)==x['sha256'],('HISTORICAL_PIN_CHANGED',str(p));n+=1
 req=read(R/'REQUEST_DRAFT_1082_READY.json')
 for p,h in req['hashes'].items():assert sha(ROOT/p)==h,p
 for x in req['required_ignored_inputs']:assert (ROOT/x['path']).stat().st_size==x['bytes']
 kill=read(R/'KILL_RESUME1082.json');assert kill['status']=='PASS'and kill['completed_chunks_repeated']==0
 for p,h in kill['preserved_completed_hashes'].items():assert sha(G/'m69_test'/p)==h
 assert sha(ROOT/kill['program']['path'])==kill['program']['sha256']
 menu=read(R/'MENU1082.json');assert menu==read(G/'MENU_BEFORE_INDEXED_RECOUNT1082.json'),'INDEXED_RECOUNT_CHANGED_RESULT'
 assert menu['calls']==3562 and menu['unrun']==menu['keys']==menu['caps']==0 and menu['verdict']=='EYE_EMPTY'
 assert menu['groups']['real']['calls']==1362 and menu['combined_decoys']['calls']==2200
 census=read(R/'RECOUNT_CENSUS1082.json');assert census['status']=='PASS'and census['total_seeds']==2**32 and census['legal_keys']==0
 trial=read(R/'RECOUNT_LONGJOB1082.json');assert trial['status']=='PASS'and trial['keys']==0
 assert sum(x['eye_seeds']for x in trial['machines'].values())==3*2**22
 assert sum(x['null_seeds']for x in trial['machines'].values())==29360128
 price=read(R/'PRICE1082.json');measured=sum((2**32-x['eye_seeds'])*(x['eye_seconds']/x['eye_seeds'])/7200 for x in trial['machines'].values())
 assert abs(measured-price['total_all_three_two_worker_hours'])<1e-9 and measured<=44
 assert price['selected_machines']==['M69-03','M69-10','M69-04']
 source=G/'collected1009';grade=read(source/'COLLECTED1009.json');assert grade==read(R/'COLLECTED1009_1082.json')
 assert grade['status']=='EYE_EMPTY'and grade['done']==grade['planned']==grade['physical_calls']==2079771
 assert grade['completed_shards']==42 and not grade['missing_shards']
 assert grade['remaining']==grade['caps']==grade['unique_legal_keys']==grade['interrupted_attempts']==grade['uncommitted_physical_calls']==grade['truncated_ledger_tails']==0
 assert sum(x['calls']for x in grade['groups'].values())==grade['done']
 assert sum(x['calls']for k,x in grade['groups'].items()if k.startswith('NULL_'))==352800
 for x in grade['groups'].values():assert x['keys']==x['caps']==0 and x['exhaustive_empty']==x['calls']
 for name,key in [('CANDIDATES.json','candidates_sha256'),('SOURCE_MANIFEST.json','source_manifest_sha256'),('REMOVED_TIMINGS.jsonl','removed_timings_sha256')]:assert sha(source/name)==grade[key]
 sub=read(R/'SUBMISSION1082.json');assert sub['submitted']and not sub['reasons']
 assert sha(R/'ISSUED_REQUEST1082.json')==sub['request']['sha256']
 assert read(R/'JOBQUEUE1082.json')['items'][0]['readiness']=='SUBMITTED_WAITING_FOR_RESULT'
 assert not(ROOT/'results/jobqueue_1056_20261105/generated/production').exists()
 scripts=sorted((ROOT/'scripts').glob('jq1082_*.py'))
 for p in scripts:ast.parse(p.read_text())
 write(R/'FINAL_RECOUNT1082.json',dict(status='PASS',historical_pin_checks=n,request_pin_checks=len(req['hashes']),script_syntax_checks=len(scripts),m69_09_seeds=2**32,m69_09_keys=0,menu_calls=3562,menu_real=1362,menu_decoys=2200,menu_keys=0,menu_caps=0,menu_unrun=0,indexed_recount_identical=True,kill_resume_completed_repeats=0,retained_m69_eye_seeds=3*2**22,retained_m69_null_seeds=29360128,measured_two_worker_hours=measured,collector1009_calls=grade['done'],collector1009_keys=0,collector1009_caps=0,submitted_request=pin(R/'ISSUED_REQUEST1082.json'),all_own_numerical_helpers_returned=True,no_new_engine_or_eye_calls=True,original1056production_absent=True))
 clock('stage6_recount_checkpoint',historical_checks=n,request_checks=len(req['hashes']))
 subprocess.run([PY,'-B','scripts/jq1082_verify.py','manifest'],check=True)
 subprocess.run([PY,'-B','scripts/jq1082_report.py'],check=True)
 status('stage6_checkpoint')
if __name__=='__main__':main()
