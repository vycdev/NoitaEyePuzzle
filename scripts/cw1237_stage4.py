"""Freeze every capped/unrun menu call, with bounded continuation and restart test."""
from cw1237_common import *
import importlib.metadata,platform

def draft():
 setup();clock('stage4_draft');f=read(R/'FREEZE_MENU1237.json');p=read(R/'PILOT1237.json');state=read(G/'menu_state.json');entries=read(ROOT/f['order']['path']);times=[x['seconds']for x in p['rungs'][-1]['rows']if x['kind']=='true'and x.get('seconds')is not None];slow=max(times);cap=max(1800,min(3600,2*slow));calls=[];carried=[]
 for j in entries:
  i=j['index']
  for kind in('real','decoy'):
   tag=f'menu_{kind}_{i:04}';old=state.get(tag)
   if old and old['status']in('SAT','UNSAT'):carried.append(dict(id=tag,status=old['status'],output=old['output']));continue
   calls.append(dict(id=tag,kind=kind,index=i,bank=j['bank'],rank=j['rank'],opening=j[kind],source=f['targets'][0],cap_seconds=cap,previous_status=old['status']if old else'UNRUN'))
  real=state.get(f'menu_real_{i:04}')
  if i<4 or(real and real['status']=='SAT'):
   for parent in range(4):
    tag=f'menu_parent{parent}_{i:04}';old=state.get(tag)
    if old and old['status']in('SAT','UNSAT'):carried.append(dict(id=tag,status=old['status'],output=old['output']));continue
    calls.append(dict(id=tag,kind='parent',parent=parent,index=i,bank=j['bank'],rank=j['rank'],opening=j['real'],source=f['targets'][parent+1],cap_seconds=cap,previous_status=old['status']if old else'UNRUN'))
 assets=[]
 for path in(G/'lm27.npy',G/'books/TRAIN11.txt',G/'books/TRAIN84.txt'):
  e=pin(path);assets.append(dict(source=str(path),destination=str(path.relative_to(G)),sha256=e['sha256'],bytes=e['bytes']))
 pins=[pin(ROOT/f'scripts/cw1237_{n}.py')for n in('common','adapter','runtime','transport','transport_models','transport_root','transport_solver','verify','readability','draft_job','draft_standin')]
 pins += [pin(ROOT/p)for p in('scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SCORER1076.json','results/marathon84_1073_20261105/SCORER1073.json')]
 pins += [pin(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'),pin(R/'PILOT1237.json'),pin(R/'FREEZE_MENU1237.json')]
 budget=44*3600;worst=sum(x['cap_seconds']+20 for x in calls);eligible=int(max(0,budget-600)//(cap+20));status=job_status('stage4_draft')
 obj=dict(utc=utc(),dependencies=dict(python=platform.python_version(),ortools=importlib.metadata.version('ortools'),numpy=importlib.metadata.version('numpy')),status='DRAFT_TEST_FIRST',submitted=False,job_status=status,model='SWAP_REGISTER83__V_FREE_TRANSPORT1',host=f['host'],targets=f['targets'],calls=calls,carried_decided=carried,pending_calls=len(calls),pending_by_kind=dict(collections.Counter(x['kind']for x in calls)),previous_caps=sum(x['previous_status']=='CAPPED'for x in calls),previous_unrun=sum(x['previous_status']=='UNRUN'for x in calls),cap_seconds=cap,cap_rule='clip(2*slowesttruepilottime,1800,3600)',slowest_true_pilot_seconds=slow,max_hours=44,workers=1,worst_case_backlog_hours=worst/3600,guaranteed_worst_case_call_prefix=min(len(calls),eligible),budget_rule='ThedraftHOLDSeverycappedandunruncall, notanassertionthatallwillfinishin44hours. Workeradmitsonlyfullcapcallsbefore44hourdeadlineandpreservestherestaspending. Ifbacklogworstcaseexceeds44hours,itstaysdocumentedoutsideguaranteedprefix;noimplicitbudgetextension.',SAT_rule='EverySATlegalkey+independent1027cellreencryption+C12check+unchangedA27v3. AnyrealSATstopstheworkerforinternaltextinspection/Tier2andthefourfrozenparents atthiscapbeforeanycontinuedresearch. NoSATmaybeignoredbecauseA27rejectsFinnish.',order=f['order'],pins=pins,assets=assets,source_menu=pin(R/'MENU1237.json'),no_submission_while_existing_job_runs=True)
 col=R/'TRANSPORT_COLLECTION1237.json'
 if col.exists()and read(col)['Eye_R']=='UNSAT':obj.update(eligible_calls=0,submission_forbidden=True,eligibility='CLOSED_BY_CIPHERTEXT_ONLY_EYE_R_UNSAT',closed_by=pin(col),known_implied_UNSAT_calls=len(calls),direct_unrun_retained_for_audit=True)
 dump('REQUEST_DRAFT_1237',obj);checkpoint('stage4 allpending SWAPcalls draft beforekillresume test')

def rehearsal():
 setup();clock('stage4_rehearsal');base=G/'draft_rehearsal';assert not base.exists(),'REHEARSAL_ALREADY_EXISTS';jobs=[dict(id=f'test{i}',kind='real'if i%2==0 else'decoy',cap_seconds=5,spec=dict(id=i,sleep_seconds=.8))for i in range(6)];write(G/'inputs/draft_rehearsal_plan.json',dict(calls=jobs,max_hours=1));sf=base/'state/CHECKPOINT.json';cmd=[PY,'-B','scripts/cw1237_draft_job.py','--synthetic','--resume'];log=G/'logs/draft_rehearsal.log'
 with log.open('w')as fd:
  child=subprocess.Popen(cmd,stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy());tick=time.monotonic()
  try:
   while True:
    time.sleep(.2)
    if child.poll()is not None:raise RuntimeError('REHEARSAL_ENDED_BEFORE_KILL')
    if sf.exists()and len(read(sf)['rows'])>=2:break
    assert time.monotonic()-tick<30,'REHEARSAL_START_TIMEOUT'
   before=read(sf);kept={k:v['output']for k,v in before['rows'].items()};child.terminate();code=child.wait(timeout=10);assert code==143
  finally:
   if child.poll()is None:child.kill();child.wait()
  stopped=read(sf);assert all(stopped['rows'][k]['output']==v for k,v in kept.items());cp=subprocess.run(cmd,stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy(),timeout=30);assert cp.returncode==0
  after=read(sf);assert len(after['rows'])==6
  for k,e in kept.items():assert after['rows'][k]['output']==e and after['attempts'][k]==before['attempts'][k]
  # Recreate the resource/output-durable, checkpoint-not-yet-durable window.
  key='test4';record=after['rows'].pop(key);attempts=after['attempts'].copy();write(sf,after);cp=subprocess.run(cmd,stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy(),timeout=30);assert cp.returncode==0;recovered=read(sf);assert recovered['rows'][key]==record and recovered['attempts']==attempts
 from cw1237_draft_job import guard_pin
 q=G/'inputs/hashguard_standin.json';write(q,dict(synthetic=True));expect=pin(q);q.write_text('tampered\n');caught=False
 try:guard_pin(expect)
 except AssertionError:caught=True
 assert caught;q.unlink()
 dump('DRAFT_RESUME_TEST1237',dict(utc=utc(),status='PASS',synthetic_only=True,kill_returncode=code,finished_before_kill=len(kept),finished_after_resume=6,completed_outputs_unchanged=True,no_completed_call_repeated=True,crash_window_completed_output_recovered=True,hash_guard_tamper_caught=True,workers=1,owned_children_reaped=True,plan=pin(G/'inputs/draft_rehearsal_plan.json'),result=pin(base/'state/RESULT.json'),log=pin(log)))
 f=read(R/'REQUEST_DRAFT_1237.json');assert f['status']=='DRAFT_TEST_FIRST';f['status']='UNSUBMITTED_CLOSED_EYE_R_UNSAT'if f.get('submission_forbidden')else'UNSUBMITTED_READY_HASH_GUARDED';f['lifecycle']=pin(R/'DRAFT_RESUME_TEST1237.json');f['tested_utc']=utc();dump('REQUEST_DRAFT_1237',f);checkpoint('stage4 hashguard andkillresume passed unsubmitteddraft')
if __name__=='__main__':{'draft':draft,'rehearsal':rehearsal}[sys.argv[1]]()
