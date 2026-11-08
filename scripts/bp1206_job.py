"""basemem_1206 draft: frozen synthetic R gates, then one Eye call per PASS.

One numerical worker, independent direct-child watchdogs, durable
per-call seals, no language in the puzzle solver. Import does not read Eye data.
"""
from bp1206_common import *
from bp1206_models import grade,valid
from bp1206_engine3 import serialize
from bp1206_selector import select
from bp1206_pilot import plant
import argparse,threading,signal,concurrent.futures
STOP=False
def stop(*_):
 global STOP
 STOP=True
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
class Job:
 def __init__(self,a):
  self.a=a;self.smoke=a.smoke;self.f=read(a.freeze);self.fhash=pin(a.freeze)['sha256'];self.mu=threading.RLock();self.workers=1
  self.p=Path(a.state).resolve();assert self.p.is_relative_to(ROOT)
  for d in ('','calls','inputs','answers','logs'): (self.p/d).mkdir(parents=True,exist_ok=True)
  for row in self.f['pins']+([]if self.smoke else[self.f['engine']]):assert pin(ROOT/row['path'])==row,('FROZEN_PIN_DRIFT',row['path'])
  if self.smoke:
   # All filesystem opens of real Eye routes fail, including accidental imports.
   forbidden={(ROOT/p).resolve()for p in [self.f['Eye']['cache'],'data/derived/messages.json']}
   for root in [Path('/Users/vycdev/code/NoitaEyePuzzle-lane3'),Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200')]:forbidden.add((root/self.f['Eye']['cache']).resolve())
   def audit(event,args):
    if event=='open'and isinstance(args[0],(str,bytes,os.PathLike)):assert Path(os.fsdecode(args[0])).resolve()not in forbidden,'STANDIN_EYE_ACCESS_FORBIDDEN'
   sys.addaudithook(audit)
  else:
   fp=read(G/'DECODER_FREEZE_COMMIT1206.json');assert fp['freeze']==pin(a.freeze)
   committed=subprocess.check_output(['git','show',fp['commit']+':'+str(Path(a.freeze).relative_to(ROOT))]);assert hashlib.sha256(committed).hexdigest()==self.fhash
   assert subprocess.run(['git','merge-base','--is-ancestor',fp['commit'],'HEAD']).returncode==0
   assert subprocess.run(['git','merge-base','--is-ancestor',fp['commit'],'refs/remotes/origin/main']).returncode==0
  if (self.p/'PROGRESS.json').exists():
   self.s=read(self.p/'PROGRESS.json');assert self.s['freeze_sha256']==self.fhash and self.s['smoke']==self.smoke
  else:self.s=dict(started_utc=utc(),freeze_sha256=self.fhash,smoke=self.smoke,phase='start',completed={},active={},designs={},events=[],Eye_imports=0)
  self.deadline=dt.datetime.fromisoformat(self.s['started_utc'])+dt.timedelta(hours=self.f['max_hours']if not self.smoke else .25)
  self.save('start_or_resume')
 def save(self,event=None):
  with self.mu:
   self.s['updated_utc']=utc();self.s['workers']=self.workers
   if event:self.s['events'].append(dict(event=event,utc=utc()))
   write(self.p/'PROGRESS.json',self.s)
 def enough(self,cap):return (self.deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+60
 def finish_call(self,tag):
  rp=self.p/f'calls/{tag}.resource.json';op=self.p/f'calls/{tag}.json';m=read(rp);assert m['reaped']
  active=self.s['active'][tag]
  seal=dict(utc=utc(),input=pin(self.p/f'inputs/{tag}.json'),output=pin(op)if op.exists()else None,resource=pin(rp),resource_reason=m['reason'],sealed_before_answers=True)
  write(self.p/f'calls/{tag}.seal.json',seal)
  # Only after the immutable raw-output seal is durable do we parse it.
  o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason'])
  with self.mu:self.s['completed'][tag]=dict(status=o['status'],seal=seal,seconds=o.get('seconds',m['seconds']),spec_sha256=active['spec_sha256'],cap=active['cap']);self.s['active'].pop(tag,None);self.save('complete_'+tag)
  return o
 def result(self,tag):
  row=self.s['completed'][tag];seal=row['seal']
  if seal.get('output'):
   assert pin(ROOT/seal['output']['path'])==seal['output']
   if seal.get('resource_reason','EXIT')=='EXIT':return read(ROOT/seal['output']['path'])
  return dict(status=row['status'])
 def call(self,spec,cap,tag):
  with self.mu:
   if tag in self.s['completed']:
    row=self.s['completed'][tag];assert row['spec_sha256']==digest(spec)and row['cap']==cap
    return self.result(tag)
   active=self.s['active'].get(tag)
  rp=self.p/f'calls/{tag}.resource.json';op=self.p/f'calls/{tag}.json'
  if active:
   assert active['spec_sha256']==digest(spec)and active['cap']==cap
   cutoff=dt.datetime.fromisoformat(active['deadline'])+dt.timedelta(seconds=60)
   while not rp.exists()and dt.datetime.now(dt.timezone.utc)<cutoff:
    self.save();time.sleep(.2 if self.smoke else 5)
   if rp.exists():return self.finish_call(tag)
   # Charge a lost attempt in full, never refit it or signal a non-owned PID.
   with self.mu:self.s['completed'][tag]=dict(status='CAPPED',seal=dict(output=None),seconds=cap,lost_watchdog=True,spec_sha256=digest(spec),cap=cap);self.s['active'].pop(tag,None);self.save('lost_attempt_charged_'+tag)
   return dict(status='CAPPED')
  # Absorb in-step pilot outputs, including a partial pair, without repeating R.
  external=G/f'outputs/{tag}.seal.json'
  if not self.smoke and self.f['pilot'].get('absorb_in_step',True)and tag.startswith('pilot_')and external.exists():
   e=read(external);assert e['input_digest']==digest(spec)
   if e['output']:assert pin(ROOT/e['output']['path'])==e['output']
   status=read(ROOT/e['output']['path'])['status']if e['output']and e['resource']['reason']=='EXIT'else'CAPPED'
   seal=dict(output=e['output'],external_seal=pin(external),resource_reason=e['resource']['reason'],sealed_before_answers=True)
   with self.mu:self.s['completed'][tag]=dict(status=status,seal=seal,seconds=e['resource']['seconds'],absorbed_in_step=True,spec_sha256=digest(spec),cap=cap);self.save('absorb_'+tag)
   return self.result(tag)
  assert self.enough(cap),'JOB_TIME_LIMIT: full call cannot fit'
  assert not rp.exists()and not op.exists(),'Unregistered call output; refuse an extra fit'
  ip=self.p/f'inputs/{tag}.json';write(ip,spec)
  if self.smoke:
   sp=self.p/f'inputs/standin_{tag}.json';write(sp,dict(tag=tag,sleep=1.5,launches=str(self.p/'launches.jsonl'),status='SAT'))
   command=[PY,'scripts/bp1206_standin.py',str(sp),str(op)]
  elif spec.get('aux')=='parent':command=[PY,'scripts/bp1206_parent.py',spec['input'],str(op)]
  else:
   np=self.p/f'inputs/{tag}.txt';np.write_text(serialize(spec,cap));command=[str(ROOT/self.f['engine']['path']),str(np),str(op)]
  request=dict(command=command,cap=cap+5,receipt=str(rp),lock=str(self.p/f'calls/{tag}.lock'),log=str(self.p/f'logs/{tag}.native.log'),ready=str(self.p/f'calls/{tag}.ready.json'))
  wp=self.p/f'inputs/watch_{tag}.json';write(wp,request)
  with self.mu:self.s['active'][tag]=dict(cap=cap,spec_sha256=digest(spec),deadline=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+5)).isoformat());self.save('launch_'+tag)
  with (self.p/f'logs/{tag}.watch.log').open('a')as log:
   watchdog=subprocess.Popen([PY,'scripts/bp1206_supervisor.py','--watch',str(wp)],stdout=log,stderr=subprocess.STDOUT,start_new_session=True,cwd=ROOT)
   while True:
    try:watchdog.wait(timeout=.2 if self.smoke else 30);break
    except subprocess.TimeoutExpired:self.save()
  assert rp.exists(),'Watchdog failed without receipt'
  return self.finish_call(tag)
 def batch(self,jobs,phase):
  self.s['phase']=phase;self.save()
  # Submit one bounded worker batch at a time. SIGTERM stops at the batch seal.
  for start in range(0,len(jobs),self.workers):
   if STOP:self.save('SIGTERM_checkpoint');return False
   wave=jobs[start:start+self.workers]
   with concurrent.futures.ThreadPoolExecutor(max_workers=self.workers)as pool:
    pending=[pool.submit(self.call,s,c,t)for s,c,t in wave]
    for result in pending:result.result()
  write(self.p/f'{phase}_OUTPUT_SEAL.json',dict(calls={t:self.s['completed'][t]for s,c,t in jobs},all_sealed_before_answers=True))
  return not STOP
 def nullgrade(self,o,cfg,ct):
  if o['status']!='SAT':return dict(status=o['status'],readable=False,success=True,no_plaintext_output=True,cap_is_not_UNSAT=o['status']=='CAPPED')
  q,s=select(o,cfg,ct)
  from bp1206_readability import score
  sc=score(q['plaintext']);return dict(status='SAT',readable_A27v3_report_only=sc['accepted_v3'],success=False,score=sc,selection=s,exact_reencryption=True,rule='Conservative null bar: ANY full legal plaintext fails; no readability classifier can qualify a null.')
 def qualify(self,cfg):
  name=cfg['name'];rule=self.f['qualification'];cap=rule['cap_by_design'][name];pp=[];jobs=[]
  for i,(lang,book)in enumerate(zip(['EN','FI'],[83,34722])):
   tag=f'qualification_{name}_{i}';p=plant(cfg,rule['seeds'][name][i],lang,book,tag);pp.append(p);jobs.append((dict(config=cfg,ct=read(ROOT/p['packet']['path'])['ct'],mode=4),cap,tag))
  write(self.p/f'qualification_{name}_INPUT_SEAL.json',dict(packets=pp,cap=cap,all_before_decode=True))
  if not self.batch(jobs,'qualification_'+name):return None
  rows=[]
  for p,(spec,c,tag)in zip(pp,jobs):
   o=self.result(tag);complete=o.get('global_settings')==17423360 and o['status']=='SAT'and o.get('seconds',cap+1)<=cap
   if o['status']=='SAT':valid(o,cfg,spec['ct'])
   rows.append(dict(status=o['status'],full_sweep=complete,seconds=o.get('seconds'),outer_entered=o.get('global_settings')))
  result=dict(status='QUALIFIED'if all(r['full_sweep']for r in rows)else'NOT_QUALIFIED',rows=rows,owner_gate_credit=False)
  write(self.p/f'qualification_{name}_RESULT.json',result);return result
 def synthetic(self,cfg,phase):
  name=cfg['name'];di=self.f['order'].index(name);pilot=phase=='pilot';count=2 if pilot else 4;cap=self.f['pilot'].get('cap_by_design',{}).get(name,1800) if pilot else self.f['gate']['cap_by_design'][name]
  books=self.f['pilot']['books']if pilot else self.f['gate']['books'];langs=['EN','FI']if pilot else['EN','EN','FI','FI'];base=1206108000 if pilot else 1206400000;pp=[];jobs=[]
  for i in range(count):
   tag=f'{phase}_{name}_{i}';p=plant(cfg,self.f['pilot'if pilot else'gate']['seeds'][name][i],langs[i],books[i],tag);pp.append(p);ct=read(ROOT/p['packet']['path'])['ct'];jobs.append((dict(config=cfg,ct=ct),cap,tag))
   if not pilot:
    rng=random.Random(self.f['gate']['null_seeds'][name][i]);null=[]
    for row in ct:
     tail=row[49:].copy();rng.shuffle(tail);null.append(row[:49]+tail)
    assert null!=ct;jobs.append((dict(config=cfg,ct=null),cap,tag+'_null'))
  write(self.p/f'{phase}_{name}_INPUT_SEAL.json',dict(plants=pp,inputs=[dict(tag=t,spec_sha256=digest(s),cap=c)for s,c,t in jobs],all_before_decode=True))
  if not self.batch(jobs,f'{phase}_{name}'):return None
  grades=[];nulls=[]
  for i,p in enumerate(pp):
   tag=f'{phase}_{name}_{i}';o=self.result(tag);a=read(ROOT/p['answer']['path']);assert o['status']!='UNSAT','FAILED_CONTROL: legal planted puzzle rejected'
   q,s=select(o,cfg,a['ciphertext']);g=grade(q,cfg,a);g['gate_success']=g['gate_success']and o.get('seconds',cap+1)<=cap;g.update(language=langs[i],book=books[i],selection=s,seconds=o.get('seconds'));grades.append(g)
   if not pilot:
    spec=next(s for s,c,t in jobs if t==tag+'_null');nr=self.s['completed'][tag+'_null']
    if nr['seal'].get('resource_reason','LOST_WATCHDOG')not in ('EXIT','TIME','MEMORY')or(nr['seal'].get('resource_reason')!='EXIT'and nr['seal']['output']is not None):nulls.append(dict(status='UNCERTIFIED_SUPERVISOR_OUTPUT',success=False,readable=None))
    else:nulls.append(self.nullgrade(self.result(tag+'_null'),cfg,spec['ct']))
  n=sum(g['gate_success']for g in grades);passed=n==2 if pilot else n>=3 and all(g['success']for g in nulls)
  result=dict(status=('POWERED'if passed else'UNPOWERED')if pilot else('PASS'if passed else'FAIL'),plant_successes=n,plant_grades=grades,null_grades=nulls,all_outputs_sealed_before_answers=True,owner_gate_credit=passed and not pilot)
  write(self.p/f'{phase}_{name}_RESULT.json',result);return result
 def eye(self,cfg):
  name=cfg['name'];di=self.f['order'].index(name)
  assert self.s['designs'][name]['gate']['status']=='PASS'
  frozen=R/f'FREEZE1206_{name}.json'
  if not frozen.exists():
   dump('FREEZE1206_'+name,dict(design=name,gate=pin(self.p/f'gate_{name}_RESULT.json'),decoder=pin(self.a.freeze),one_Eye_R_call=True,Eye_cap=3600,parent_cap=3600,parents=4,Eye_bytes_not_yet_opened=True,utc=utc()))
   dump('FREEZE1206',dict(designs=[pin(q)for q in sorted(R.glob('FREEZE1206_M1_*.json'))],rule='FreshPASS and pushedfreeze before each design Eyeimport'))
   checkpoint('FREEZE1206 '+name+' fresh gatePASS before single Eye R decode')
  # Verify publication on every resume, including a local no-diff checkpoint.
  checkpoint('FREEZE1206 '+name+' publication check before Eye')
  relative=str(frozen.relative_to(ROOT))
  for _ in range(12):
   published=subprocess.run(['git','show','origin/main:'+relative],capture_output=True)
   if published.returncode==0 and hashlib.sha256(published.stdout).hexdigest()==pin(frozen)['sha256']:break
   if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode!=0:subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
  else:raise RuntimeError('Published FREEZE1206 required; Eye stays closed')
  cache=self.p/f'inputs/eye_{name}.json';marker=self.p/f'inputs/eye_{name}.reserved.json'
  if cache.exists():ct=read(cache)['ct']
  else:
   assert not marker.exists(),'Interrupted import without durable cache: no second Eye import'
   write(marker,dict(utc=utc(),gate='PASS',one_Eye_decode_reserved=True))
   from bp1206_gated_packet import load_after_pass
   ct,access=load_after_pass(self.p/f'gate_{name}_RESULT.json',frozen,self.f['Eye']['cache'],self.f['Eye']['sha256']);write(self.p/f'inputs/eye_{name}.access.json',access)
   write(cache,dict(ct=ct))
  imported=self.s.setdefault('Eye_imported_designs',[])
  if name not in imported:imported.append(name);self.s['Eye_imports']=len(imported);self.save('Eye_import_'+name)
  ip=self.p/f'inputs/eye_{name}_parent_request.json';write(ip,dict(ct=ct,seeds=[1206300000+100*di+i for i in range(4)]))
  parent_result=self.call(dict(aux='parent',input=str(ip)),300,'parent_'+name)
  assert parent_result['status']=='PASS','Parent builder failed; no Eye R call permitted'
  parents=self.p/f'calls/parent_{name}.json';pp=parent_result['parents'];assert len(pp)==4
  jobs=[(dict(config=cfg,ct=ct),3600,'eye_'+name)]+[(dict(config=cfg,ct=p['ct']),3600,f'eye_{name}_null{i}')for i,p in enumerate(pp)]
  write(self.p/f'eye_{name}_INPUT_SEAL.json',dict(parent=pin(cache),parents=pin(parents),one_Eye_call=True,all_inputs_before_decode=True,cap_each=3600))
  if not self.batch(jobs,'eye_'+name):return None
  from bp1206_readability import score
  rows=[]
  for spec,cap,tag in jobs:
   o=self.result(tag);q,s=select(o,cfg,spec['ct']);row=dict(tag=tag,status=o['status'],seconds=o.get('seconds'),selection=s,readable=False)
   if q['status']=='SAT':
    valid(q,cfg,spec['ct']);row.update(score=score(q['plaintext']),plaintext=[''.join(ABC[a]for a in rr)for rr in q['plaintext']],exact_reencryption=True);row['readable']=row['score']['accepted_v3'];write(self.p/f'calls/selected_{tag}.json',q)
   rows.append(row)
  result=dict(rows=rows,one_Eye_R_call=True,readability_report_only=True,readable_Eye=rows[0]['readable']);write(self.p/f'eye_{name}_RESULT.json',result)
  dump('EYE_FOLLOWUP1206_'+name,result)
  note=ROOT/'notes/BASEPRE_20261108.md';marker='<!-- BASEPRE1206_FOLLOWUP_'+name+' -->'
  if note.exists()and marker not in note.read_text():
   text=note.read_text()+'\n\n'+marker+'\n\nPost-job '+name+': Eye '+rows[0]['status']+'; '+str(rows[0].get('seconds'))+' seconds. A27v3 is report-only.\n'
   if rows[0]['status']=='SAT':text+='\nSelected full legal plaintext, independently re-encrypted in all nine bodies:\n\n```text\n'+'\n'.join(rows[0]['plaintext'])+'\n```\n'
   note.write_text(text)
  checkpoint('BASEPRE1206 gated post-job followup '+name+' '+rows[0]['status']);return result
 def smoke_run(self):
  # The same durable call, batching, gate transition and resume machinery, with
  # no actual texts, keys, source packets, selector or Eye import.
  for phase,count in [('qualification',2),('pilot',2),('gate',8),('conditional_standin',5)]:
   jobs=[(dict(standin=True,phase=phase,case=i),10,f'smoke_{phase}_{i}')for i in range(count)]
   if not self.batch(jobs,phase):return
   self.s['designs'][phase]=dict(status='STANDIN_PASS',calls=count,no_gate_credit=True);self.save('standin_phase_complete_'+phase)
  self.s['phase']='complete';self.save('complete');write(self.p/'RESULT.json',dict(status='SMOKE_COMPLETE',calls=len(self.s['completed']),Eye_imports=self.s['Eye_imports'],no_gate_credit=True))
 def run(self):
  if self.smoke:return self.smoke_run()
  existing=read(R/'PILOT1206.json')if self.f['pilot'].get('absorb_in_step',True)and(R/'PILOT1206.json').exists()else dict(rows=[])
  for cfg in self.f['designs']:
   name=cfg['name'];state=self.s['designs'].setdefault(name,{})
   if STOP:break
   if 'qualification'in self.f and 'qualification'not in state:
    result=self.qualify(cfg)
    if result is None:break
    state['qualification']=result;self.save('qualification_'+name)
   if 'qualification'in self.f and state.get('qualification',{}).get('status')!='QUALIFIED':state['status']='SKIP_UNQUALIFIED_SWEEP';self.save();continue
   if 'pilot'not in state:
    exposed=next((r for r in existing['rows']if r['name']==name and r.get('complete')),None)
    if exposed:
     # Verify and consume both sealed in-step outputs; never run R again.
     checked=[]
     for i in range(2):
      tag=f'pilot_{name}_{i}';answer=read(G/f'answers/{tag}.json');spec=dict(config=cfg,ct=answer['ciphertext']);self.call(spec,1800,tag)
      o=self.result(tag);q,s=select(o,cfg,answer['ciphertext']);g=grade(q,cfg,answer);checked.append(g['gate_success']and o.get('seconds',1801)<=1800)
     assert (exposed['status']=='POWERED')==all(checked),'In-step power grade drift'
     state['pilot']=exposed
    else:
     result=self.synthetic(cfg,'pilot')
     if result is None:break
     state['pilot']=result
    self.save('pilot_result_'+name)
  # All unpiloted designs finish before the first conditional fresh gate.
  for cfg in self.f['designs']:
   name=cfg['name'];state=self.s['designs'].setdefault(name,{})
   if STOP:break
   if 'pilot'not in state:continue
   if state['pilot']['status']!='POWERED':state['status']='SKIP_UNPOWERED';self.save();continue
   if 'gate'not in state:
    result=self.synthetic(cfg,'gate')
    if result is None:break
    state['gate']=result;self.save('owner_gate_'+name)
   if state['gate']['status']!='PASS':state['status']='SKIP_FAILED_GATE';self.save();continue
   if 'Eye'not in state:
    result=self.eye(cfg)
    if result is None:break
    state['Eye']=result;state['status']='DONE';self.save('Eye_complete_'+name)
  if STOP:self.save('SIGTERM_checkpoint');return
  self.s['phase']='complete';self.save('complete');write(self.p/'RESULT.json',dict(status='COMPLETE',designs=self.s['designs'],Eye_imports=self.s['Eye_imports'],completed_calls=len(self.s['completed']),freeze_sha256=self.fhash))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--freeze',type=Path,default=R/'DECODER_FREEZE1206.json');ap.add_argument('--state',type=Path,default=G/'job_production');ap.add_argument('--smoke',action='store_true');a=ap.parse_args()
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
 try:job=Job(a)
 except BaseException as e:
  write(Path(a.state)/'RESULT.json',dict(status='REFUSED_BEFORE_SEARCH',exception=repr(e),Eye_imports=0));raise
 try:job.run()
 except BaseException as e:
  job.save('exception_'+type(e).__name__);write(job.p/'ERROR.json',dict(utc=utc(),exception=repr(e)))
  write(job.p/'RESULT.json',dict(status='BUDGET_EXHAUSTED'if 'JOB_TIME_LIMIT'in str(e)else'FAILED',exception=repr(e),completed_calls=len(job.s['completed']),designs=job.s['designs'],Eye_imports=job.s['Eye_imports']))
  if 'JOB_TIME_LIMIT'not in str(e):raise
if __name__=='__main__':main()
