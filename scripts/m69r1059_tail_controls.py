"""Eight canonical historical calls, physical puzzle replay, restart and faults."""
from m69r1059_audit import *
import copy,collections,os
from lj1050_canonical import canonical_sha256,parse_raw,split

def env():return dict(os.environ,LONGJOB_WORKERS='1',PYTHONDONTWRITEBYTECODE='1')
def command(spec,work):return[sys.executable,'-B','scripts/m69r1059_tail_driver.py','--replay-list',str(spec),'--workdir',str(work)]
def run(spec,work):
 work.mkdir(parents=True,exist_ok=True);cp=subprocess.run(command(spec,work),cwd=ROOT,env=env(),capture_output=True,text=True,timeout=1200);(work/'controller.log').write_text(cp.stdout+cp.stderr);assert cp.returncode==0,cp.stderr[-4000:];return read(work/'RESULT.json')

def main():
 clock('stage4_controls_before');import m69r1059_tail_runner as runner
 specpath=G/'controls/TAIL_REPLAY_LIST.json';spec=read(specpath);work=G/'controls/tail_replay';result=run(specpath,work);assert result['done']==8 and result['status']=='REPLAY_COMPLETE';rows=[];timings=[]
 for i,item in enumerate(spec['calls']):
  z=read(work/'calls'/f'{i:06d}.json');comp=z['replay_comparison'];assert all(comp[k]for k in ['status_match','exhaustive_match','keys_and_text_match','semantic_output_hash_match'])
  original=parse_raw((ROOT/item['output_path']).read_text());actual=parse_raw((work/z['output_path']).read_text());assert canonical_sha256(original)==canonical_sha256(actual)
  rows.append(dict(source_name=item['source_name'],canonical_sha256=canonical_sha256(actual),raw_sha256=z['output_sha256'],historical_raw_sha256=item['output_sha256'],status=z['status'],exhaustive=z['exhaustive'],hits=z['hits'],wall_seconds=z['wall_seconds'],comparisons=comp,reencrypted_characters=sum(h['characters']for h in z['emitted'])))
  timings.append(dict(name=item['source_name'],original=split(original)[1],actual=split(actual)[1]))
 assert sum(z['hits']for z in rows)==3
 write(G/'TAIL_REPLAY_TIMINGS.json',timings);write(R/'TAIL_REPLAYS1059.json',dict(status='PASS',calls=8,canonical_matches=8,witnesses=3,characters=3081,rows=rows,timing_sha256=sha(G/'TAIL_REPLAY_TIMINGS.json'),excluded_capped_positive='1002p1 historical60s positive UNKNOWN is preserved; its time-limited deterministic counters are not an exact canonical replay target. Three exhaustive positives used instead.'))
 # Three non-duration mutations must break canonical identity.
 original=parse_raw((ROOT/spec['calls'][0]['output_path']).read_text());baseline=canonical_sha256(original);faults=[]
 for name in ['key_letter','exhaustive','unlisted_non_timing_field']:
  x=copy.deepcopy(original)
  if name=='key_letter':next(z for z in x if 'w'in z)['w'][0]+=1
  elif name=='exhaustive':x[-1]['exhaustive']=not x[-1]['exhaustive']
  else:x[-1]['unknown1059']=1
  faults.append(dict(name=name,caught=canonical_sha256(x)!=baseline))
 x=copy.deepcopy(original)
 for z in x:
  for k in ['seconds','joint_seconds']:
   if k in z:z[k]+=1059
 assert canonical_sha256(x)==baseline and all(z['caught']for z in faults)
 wrong=(ROOT/spec['calls'][-1]['input_path']).read_text().split();wrong[4]='59';refused=False
 try:runner.validate_packet(' '.join(wrong)+'\n',27)
 except ValueError as error:refused=True;reason=str(error)
 assert refused
 menu=G/'tail_package/SHARDS.json';saved=menu.read_bytes();wrongwork=G/'controls/tail_wrong_menu'
 try:
  menu.write_bytes(saved+b' ');cp=subprocess.run(command(specpath,wrongwork),cwd=ROOT,env=env(),capture_output=True,text=True,timeout=120)
 finally:menu.write_bytes(saved)
 assert cp.returncode!=0 and 'payload/menu hash'in cp.stderr and not wrongwork.exists()
 write(R/'TAIL_FAULTS1059.json',dict(status='PASS',faults=faults,timing_only_equal=True,wrong_cap=dict(refused=True,reason=reason,engine_launches=0),wrong_menu=dict(refused=True,engine_launches=0,reason=cp.stderr.strip().splitlines()[-1])))
 # Own controller/child interruption with durable completed calls, no retries.
 null=next(x for x in spec['calls']if 'GATE_NULL'in x['source_name']);resume=G/'controls/TAIL_RESUME_LIST.json';write(resume,dict(mode=spec['mode'],calls=[null]*64));w=G/'controls/tail_interrupted';w.mkdir()
 with(w/'first.log').open('w')as log:
  proc=subprocess.Popen(command(resume,w),cwd=ROOT,env=env(),stdout=log,stderr=log)
  try:
   deadline=time.monotonic()+120
   while True:
    try:proc.wait(timeout=.1);raise AssertionError('restart list finished before interruption')
    except subprocess.TimeoutExpired:pass
    progress=read(w/'PROGRESS.json')if(w/'PROGRESS.json').exists()else{}
    if progress.get('done',0)>=2 and progress.get('active'):break
    assert time.monotonic()<deadline
   proc.terminate();proc.wait(timeout=30)
  finally:
   if proc.poll()is None:proc.kill();proc.wait()
 first=read(w/'RESULT.json');assert first['status']=='CHECKPOINTED_STOP';savedcalls={p.name:sha(p)for p in(w/'calls').glob('*.json')};attempts=collections.Counter(p.name[:6]for p in(w/'attempts').glob('*.start.json'))
 resumed=run(resume,w);full=run(resume,G/'controls/tail_uninterrupted')
 for n,h in savedcalls.items():assert sha(w/'calls'/n)==h and len(list((w/'attempts').glob(n[:6]+'_*.start.json')))==attempts[n[:6]]
 assert resumed['done']==full['done']==64 and resumed['final_state_sha256']==full['final_state_sha256']
 write(R/'TAIL_RESTART1059.json',dict(status='PASS',checkpointed=first['done'],resumed=64,uninterrupted=64,repeated_completed_calls=0,final_state_sha256=resumed['final_state_sha256'],signalled='Only own controller and own numerical child.'))
 package=read(R/'TAIL_PACKAGE1059.json');counts=package['counts'];eye=[z for z in rows if z['source_name'].startswith('EYE')];rate=sum(z['wall_seconds']for z in eye)/len(eye);price=dict(counts=counts,workers=1,cap_seconds_per_call=60,full_native_cap_worker_hours=counts['total']*60/3600,parent_native_cap_worker_hours=counts['parent']*60/3600,measured_real_calls=len(eye),measured_real_seconds_per_call=rate,projected_parent_worker_hours=counts['parent']*rate/3600,projected_all_worker_hours=counts['total']*rate/3600,qualification='Three already-completed early real calls are a rate proxy, not a random tail sample or measured decoy/null cost. Native cap arithmetic excludes process/checkpoint overhead. No fresh tail Eye call runs. One worker; wall time may be higher under other load; driver resumes stopped/capped calls without repeats.')
 write(R/'TAIL_PRICE1059.json',price)
 execution=[ROOT/'scripts/m69r1059_tail_runner.py',ROOT/'scripts/m69r1059_tail_admission.py',ROOT/'scripts/m69r1059_tail_driver.py',ROOT/'scripts/m69r1059_audit.py',ROOT/'scripts/lj1050_canonical.py']
 controls=dict(status='PASS',request_allowed=True,canonical_replays=8,canonical_faults=3,completed_call_repeats=0,execution_hashes={str(p.relative_to(ROOT)):sha(p)for p in execution},receipts={str((R/n).relative_to(ROOT)):sha(R/n)for n in ['TAIL_PACKAGE1059.json','TAIL_REPLAYS1059.json','TAIL_FAULTS1059.json','TAIL_RESTART1059.json','TAIL_RUNNER_DIFF1059.json','TAIL_NULL_PLAN1059.json','TAIL_PRICE1059.json']})
 write(R/'TAIL_CONTROLS1059.json',controls)
 ready=dict(name='english_kalevala_r0_a27_1059',job_id='english_kalevala_r0_a27_1059',step=1059,parent_draft='new1400',command=[sys.executable,'-B','scripts/m69r1059_tail_driver.py'],workers=1,max_hours=40,purpose='Complete1002 gated exact A4/A27 English Kalevala R0 ranks1003..486720 with1:1 D1,10%D2 and four full matched parent-null passes first; stop on any legal key for independent physical/readability review.',status='READY',unsubmitted=True,request_allowed=True,remaining_real=counts['real'],remaining_parent_calls=counts['parent'],total_calls_with_four_nulls=counts['total'],remaining_crib_sha256=package['remaining_sha256'],controls_sha256=sha(R/'TAIL_CONTROLS1059.json'),hashes=package['metadata']|package['payload_hashes']|controls['execution_hashes']|controls['receipts'],submission_rule='Do not write REQUEST.json or submit here. Owner/orchestrator chooses a later available slot. Scheduler max_hours is an indicative interrupt/resume window, not a native-cap worst-case guarantee.',local_new_tail_eye_calls=0,price=price,production_directory_absent=not(G/'tail_production').exists())
 assert ready['production_directory_absent']
 ready['hashes'].update({x['path']:x['sha256']for x in read(G/'tail_package/SHARDS.json')['shards']})
 ready['hashes'][package['remaining_path']]=package['remaining_sha256']
 ready['hashes'][str((R/'TAIL_CONTROLS1059.json').relative_to(ROOT))]=sha(R/'TAIL_CONTROLS1059.json')
 ready['required_ignored_inputs']=[dict(path=p,sha256=h,bytes=(ROOT/p).stat().st_size)for p,h in ready['hashes'].items()if '/generated/'in p]
 ready['input_copy_rule']='Copy all required_ignored_inputs with identical relative paths and hashes before a future authorized runner invocation; no copy to the occupied long-job slot occurs here.'
 write(R/'REQUEST_DRAFT_1059_READY.json',ready)
 clock('stage4_checkpoint',status='READY',canonical_replays=8,total_calls=counts['total'],projected_hours=price['projected_all_worker_hours'])
def math_ceil(x):return int(-(-x//1))
if __name__=='__main__':main()
