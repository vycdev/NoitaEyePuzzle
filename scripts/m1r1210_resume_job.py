"""Same frozen decoder, read-only publication handoff to the source clone.

The solver sandbox cannot write .git. Only the authorized foreground source
clone publishes freezes. This worker reads those published objects and never
tries to change protected Git metadata or relax the PASS/publication rule.
"""
from m1r1210_common import *
import m1r1210_job as original
from m1r1210_bp_common import G as BG,R as BR
from m1r1210_bp_selector import select
from m1r1210_bp_models import valid
import argparse,signal
def published(relative,sources):
 env=os.environ|dict(GIT_OPTIONAL_LOCKS='0')
 if isinstance(sources,(str,Path)):sources=[Path(sources)]
 for source in dict.fromkeys(sources):
  if not(source/'.git').exists():continue
  p=subprocess.run(['git','--no-optional-locks','-C',str(source),'show','origin/main:'+relative],capture_output=True,env=env,timeout=5)
  if p.returncode==0:
   commit=subprocess.check_output(['git','--no-optional-locks','-C',str(source),'rev-parse','origin/main'],env=env,text=True,timeout=5).strip();return p.stdout,str(source),commit
 return None
class ReadOnlyJob(original.Job):
 def __init__(self,a):
  super().__init__(a);self.source=ROOT;self.publication_roots=[ROOT]
  if not self.smoke:
   r=read(R/'RESUME_FREEZE_JOB1210.json');self.source=Path(r['publication_source']);self.publication_roots=[self.source]+[Path(p)for p in r.get('publication_fallback_roots',[])];assert r['decoder_freeze']==pin(a.freeze)
   limits=[self.deadline,dt.datetime.fromisoformat(r['original_runner_deadline_utc'])]
   p=Path('/Users/vycdev/eyeloop/longjob/current.json')
   if p.exists():
    current=read(p)
    if current.get('clone')==str(ROOT):limits.append(dt.datetime.fromtimestamp(current['deadline'],dt.timezone.utc))
   self.deadline=min(limits);self.s['effective_deadline_utc']=self.deadline.isoformat();self.save('external_deadline_bound')
 def freeze_for(self,cfg):
  name=cfg['name'];gate=self.p/f'gate_{name}_RESULT.json';g=read(gate);assert g['status']=='PASS'and g['owner_gate_credit']and g['plant_successes']>=3
  relative=str((BR/f'FREEZE_JOB_EYE1210_{name}.json').relative_to(ROOT));found=published(relative,self.publication_roots)
  if found is not None:
   raw,source,published_commit=found
   f=json.loads(raw);assert f['design']==name and f['gate']==pin(gate)and f['decoder']==pin(self.a.freeze)
   path=ROOT/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
   self.s.setdefault('published_freezes',{})[name]=dict(source=source,commit=published_commit,path=relative,sha256=hashlib.sha256(raw).hexdigest());self.save('published_freeze_verified_'+name);return path
  proposal=dict(design=name,gate=pin(gate),decoder=pin(self.a.freeze),one_Eye_R_call=True,Eye_cap=3600,parent_cap=3600,parents=4,Eye_bytes_not_yet_opened=True,utc=utc())
  write(self.p/f'PUBLICATION_REQUEST_{name}.json',dict(utc=utc(),proposed_freeze=proposal,relative_path=relative,gate_result=pin(gate),gate_summary=g,reason='Read-only solver sandbox cannot publish Git objects; source-clone publisher required',Eye_imports=self.s['Eye_imports']))
  self.s.setdefault('publication_required',{})[name]=dict(path=relative,gate=pin(gate));self.save('publication_required_'+name);return None
 def eye_readonly(self,cfg):
  name=cfg['name']
  # Independent scalar replay of the sealed positive gate witnesses is done
  # here, under the worker budget, before any actual packet is opened.
  from m1r1210_verify import verify as literal_verify
  seal=read(self.p/f'gate_{name}_INPUT_SEAL.json');result=read(self.p/f'gate_{name}_RESULT.json');replay=[]
  for i,p in enumerate(seal['plants']):
   a=read(ROOT/p['answer']['path']);assert pin(ROOT/p['answer']['path'])==p['answer'];o=self.result(f'gate_{name}_{i}')
   if o['status']=='SAT':
    q,_=select(o,cfg,a['ciphertext']);literal_verify(a,cfg,a['ciphertext']);literal_verify(q,cfg,a['ciphertext']);n=sum(x==y for rr,ss in zip(q['plaintext'],a['plaintext'])for x,y in zip(rr,ss));assert n==result['plant_grades'][i]['correct'];replay.append(dict(plant=i,correct=n,all_nine_reencrypted=True))
  write(self.p/f'INDEPENDENT_GATE_REPLAY_{name}.json',dict(status='PASS',rows=replay,verifier=pin(ROOT/'scripts/m1r1210_verify.py'),before_Eye=True))
  frozen=self.freeze_for(cfg)
  if frozen is None:return None
  if not self.admit_phase('eye_'+name,5*3600+300):return dict(status='NOT_RUN_TIME')
  cache=self.p/f'inputs/eye_{name}.json';marker=self.p/f'inputs/eye_{name}.reserved.json'
  if cache.exists():ct=read(cache)['ct']
  else:
   assert not marker.exists(),'Interrupted import without durable cache; no extra Eye import'
   write(marker,dict(utc=utc(),gate='PASS',published_freeze=pin(frozen),one_Eye_decode_reserved=True))
   expected=self.f['Eye']['sha256'];ct=None
   for root in [ROOT,self.source,Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200')]:
    p=root/self.f['Eye']['cache']
    if not p.is_file():continue
    raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==expected;data=json.loads(raw);ct=data['ciphertext'];assert list(map(len,ct))==L
    write(self.p/f'inputs/eye_{name}.access.json',dict(utc=utc(),source=str(p),sha256=expected,published_freeze=pin(frozen),fresh_gate_PASS=True));break
   assert ct is not None,'Exact frozen public packet unavailable'
   write(cache,dict(ct=ct))
  imported=self.s.setdefault('Eye_imported_designs',[])
  if name not in imported:imported.append(name);self.s['Eye_imports']=len(imported);self.save('Eye_import_'+name)
  ip=self.p/f'inputs/eye_{name}_parent_request.json';write(ip,dict(ct=ct,seeds=self.f['Eye']['seeds_by_design'][name]))
  ptag='parent_'+name
  if ptag in self.s['completed']:
   prior=self.s['completed'][ptag];assert prior['cap']==300
   oldspec=read(ROOT/prior['seal']['input']['path']);assert oldspec['aux']=='parent'and read(oldspec['input'])==read(ip);parents=self.result(ptag)
  else:parents=self.call(dict(aux='parent',input=str(ip)),300,ptag)
  assert parents['status']=='PASS'and len(parents['parents'])==4
  jobs=[(dict(config=cfg,ct=ct),3600,'eye_'+name)]+[(dict(config=cfg,ct=p['ct']),3600,f'eye_{name}_null{i}')for i,p in enumerate(parents['parents'])]
  write(self.p/f'eye_{name}_INPUT_SEAL.json',dict(parent=pin(cache),parents=pin(self.p/f'calls/parent_{name}.json'),one_Eye_call=True,all_inputs_before_decode=True,cap_each=3600,published_freeze=pin(frozen)))
  from m1r1210_bp_readability import score
  rows=[]
  if not self.batch(jobs[:1],'eye_main_'+name):return dict(status='INTERRUPTED')
  main=self.result('eye_'+name);chosen,selection=select(main,cfg,ct)
  if chosen['status']=='SAT':
   valid(chosen,cfg,ct);sc=score(chosen['plaintext'])
   if sc['accepted_v3']:
    row=dict(tag='eye_'+name,status='SAT',seconds=main.get('seconds'),selection=selection,score=sc,readable=True,exact_reencryption=True,plaintext=[''.join(ABC[a]for a in rr)for rr in chosen['plaintext']]);result=dict(rows=[row],one_Eye_R_call=True,readable_Eye=True,parents='NOT_RUN_READABLE_STOP',publication=pin(frozen));write(self.p/f'eye_{name}_RESULT.json',result);write(BR/f'EYE_FOLLOWUP1210_{name}.json',result);return result
  if not self.batch(jobs[1:],'eye_parents_'+name):return dict(status='INTERRUPTED')
  for spec,cap,tag in jobs:
   o=self.result(tag);q,selection=select(o,cfg,spec['ct']);row=dict(tag=tag,status=o['status'],seconds=o.get('seconds'),selection=selection,readable=False)
   if q['status']=='SAT':
    valid(q,cfg,spec['ct']);row.update(score=score(q['plaintext']),plaintext=[''.join(ABC[a]for a in rr)for rr in q['plaintext']],exact_reencryption=True);row['readable']=row['score']['accepted_v3'];write(self.p/f'calls/selected_{tag}.json',q)
   rows.append(row)
  result=dict(rows=rows,one_Eye_R_call=True,readability_report_only=True,readable_Eye=rows[0]['readable'],publication=pin(frozen));write(self.p/f'eye_{name}_RESULT.json',result);write(BR/f'EYE_FOLLOWUP1210_{name}.json',result)
  return result
 def serve_ready(self):
  for cfg in self.f['designs']:
   name=cfg['name'];state=self.s['designs'].get(name,{})
   if state.get('gate',{}).get('status')!='PASS':continue
   if 'Eye'in state and 'rows'in state['Eye']:continue
   r=self.eye_readonly(cfg)
   if r is None:return
   if 'rows'in r:
    state['Eye']=r;state['status']='DONE';self.s.get('publication_required',{}).pop(name,None);self.save('Eye_complete_'+name)
    if r['readable_Eye']:self.s['readable_stop']=True;return
   else:state['Eye_scheduling']=r;self.save()
 def run(self):
  if self.smoke:return self.smoke_run()
  for cfg in self.f['designs']:
   if original.STOP or self.s.get('readable_stop'):break
   self.serve_ready()
   if self.s.get('readable_stop'):break
   name=cfg['name'];state=self.s['designs'].setdefault(name,{})
   for phase,method,required in [('qualification',self.qualify,'QUALIFIED'),('pilot',lambda c:self.synthetic(c,'pilot'),'POWERED'),('gate',lambda c:self.synthetic(c,'gate'),'PASS')]:
    if phase not in state:
     result=method(cfg)
     if result is None:state[phase]=dict(status='NOT_RUN_TIME');state['status']='NOT_RUN_TIME';self.save();break
     state[phase]=result;self.save(phase+'_'+name)
    if state[phase]['status']!=required:state['status']='SKIP_'+phase;self.save();break
   self.serve_ready()
  if original.STOP:self.save('SIGTERM_checkpoint');return
  self.serve_ready();pending=self.s.get('publication_required',{});status='READABLE_STOP'if self.s.get('readable_stop')else'PUBLICATION_REQUIRED'if pending else'COMPLETE';self.s['phase']=status.lower();self.save(status)
  write(self.p/'RESULT.json',dict(status=status,designs=self.s['designs'],completed_calls=len(self.s['completed']),Eye_imports=self.s['Eye_imports'],freeze_sha256=self.fhash,pending_publication=pending,effective_deadline_utc=self.deadline.isoformat(),no_Git_writes=True))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--freeze',type=Path,default=R/'FREEZE_JOB1210.json');ap.add_argument('--state',type=Path,default=BG/'job_production');ap.add_argument('--smoke',action='store_true');a=ap.parse_args();signal.signal(signal.SIGTERM,original.stop);signal.signal(signal.SIGINT,original.stop)
 job=ReadOnlyJob(a)
 try:job.run()
 except BaseException as e:
  job.save('exception_'+type(e).__name__);write(job.p/'ERROR_READONLY.json',dict(utc=utc(),exception=repr(e)));write(job.p/'RESULT.json',dict(status='FAILED',exception=repr(e),completed_calls=len(job.s['completed']),Eye_imports=job.s['Eye_imports']));raise
if __name__=='__main__':main()
