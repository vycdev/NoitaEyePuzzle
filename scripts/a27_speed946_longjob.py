#!/usr/bin/env python3
"""Frozen future A27 whole-key gate, rule-specific and resumable. No Eye loader.
Prepare generates the already frozen synthetic cohort. Run workers receive only
input packets. All complete outputs are sealed before collect opens truth.
No request submission and no process discovery/intervention occurs here.
"""
import argparse,signal,concurrent.futures,multiprocessing
from a27_speed946_native import *
STOP=False
NATIVE=None
def stopped(signum,frame):
 global STOP
 STOP=True
def verify(rule):
 pin=read(R/f'PACKAGE_FREEZE_{rule}.json')
 for path,expected in pin['files'].items():assert sha(ROOT/path)==expected,('FROZEN_PIN',path)
 return pin
def local(path):
 p=Path(path).resolve();assert p.is_relative_to(G.resolve()),'OUTPUT_MUST_BE_946_GENERATED';return p
def save(path,obj):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n');tmp.replace(path)
def ensure_runtime(cfg):
 from a27_speed946_runtime import ensure
 ensure(cfg)
def prepare(rule,base,pilot=False):
 from a27_speed946_cohort import prepare as create
 return create(rule,base,pilot=pilot)
def initialize():
 global NATIVE
 NATIVE=Engine()
def work(task):
 global NATIVE
 if NATIVE is None:initialize()
 ip=Path(task['input']);assert sha(ip)==task['input_sha256'];inp=read(ip)
 result=NATIVE.search(inp,task['rule'],task['fixed'],task['lo'],task['hi'],domain=task['domain'],cap=task.get('cap',1200))
 if result['stats']['capped']:return dict(incomplete=True,**task)
 assert result['stats']['tested']==task['hi']-task['lo']
 # Integer legality is complete before any optional full-text language decision.
 if task['acceptance']=='V3':
  from a27_speed946_readability import features_v3,accepts_v3,RULE,models
  from a27_speed946_timing import native_score
 accepted=[];features={}
 for h in result['hits']:
  ident=digest(h['plaintext'])
  if ident not in features:
   f=features_v3(h['plaintext'],27) if task['acceptance']=='V3' else None
   features[ident]=(f,native_score(h['plaintext'],models(27)['lp']) if task['acceptance']=='V3' else 0.)
  f,score=features[ident]
  if task['acceptance']=='LEGALITY' or accepts_v3(f,RULE,27):accepted.append(dict(**h,score=score,features=f))
 accepted.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']))
 result['legal_keys']=len(result['hits']);result['hits']=accepted
 return dict(incomplete=False,**task,result=result)
def tasks(base,manifest):
 for row in manifest['rows']:
  if manifest.get('partition')=='supplied01':
   inp=read(base/row['input']);fixed=inp['supplied']+[-1]*4;total=words(27,inp['labels'],fixed)
   yield dict(case=row['case'],rule=manifest['rule'],fixed=fixed,domain=27,input=str((base/row['input']).resolve()),input_sha256=row['input_sha256'],lo=0,hi=total,chunk_id=0,cap=manifest['chunk_cap_seconds'],acceptance=manifest['acceptance'])
  elif manifest.get('partition')=='keyword01':
   for index in range(729):
    fixed=[index//27,index%27]+[-1]*4;inp=read(base/row['input']);total=words(27,inp['labels'],fixed)
    yield dict(case=row['case'],rule=manifest['rule'],fixed=fixed,domain=27,input=str((base/row['input']).resolve()),input_sha256=row['input_sha256'],lo=0,hi=total,chunk_id=index,cap=manifest['chunk_cap_seconds'],acceptance=manifest['acceptance'])
  else:
   for lo in range(0,row['total_words'],manifest['chunk_words']):
    yield dict(case=row['case'],rule=manifest['rule'],fixed=manifest['fixed'],domain=manifest['domain'],input=str((base/row['input']).resolve()),input_sha256=row['input_sha256'],lo=lo,hi=min(row['total_words'],lo+manifest['chunk_words']),chunk_id=lo,cap=1200,acceptance=manifest['acceptance'])
def chunkpath(base,task):return base/'chunks'/task['case']/f'{task["chunk_id"]:016d}.json'
def run(rule,base,workers=2,stop_after=0,skip_pins=False):
 global STOP
 STOP=False
 if not skip_pins:
  verify(rule);ensure_runtime(read(R/f'GATE_CONFIG_{rule}.json'))
 manifest=read(base/'MANIFEST.json');assert sha(G/'engine.dylib')==manifest.get('engine_dylib_sha256',sha(G/'engine.dylib')),'ENGINE_BINARY_PIN';assert manifest['rule']==rule and workers<=manifest['workers']and workers in (1,2)
 mp=sha(base/'MANIFEST.json');statep=base/'PROGRESS.json';state=read(statep)if statep.exists()else dict(manifest_sha256=mp,charged_wall_seconds=manifest.get('prepare_seconds',0),sessions=0);assert state['manifest_sha256']==mp
 # Successful collection authorizes no automatic Eye invocation.
 if (base/'ALL_OUTPUTS_SEALED.json').exists():return dict(label='OUTPUTS_SEALED',new_chunks=0)
 t0=time.monotonic();previous=state['charged_wall_seconds'];state['sessions']+=1;new=0;reused=0;incomplete=False
 signal.signal(signal.SIGTERM,stopped);signal.signal(signal.SIGINT,stopped)
 def checkpoint(label):
  state.update(label=label,charged_wall_seconds=previous+time.monotonic()-t0,new_chunks_this_session=new,reused_chunks_this_session=reused,utc=datetime.datetime.now(datetime.timezone.utc).isoformat());save(statep,state)
 def pending():
  nonlocal reused
  for task in tasks(base,manifest):
   cp=chunkpath(base,task)
   if cp.exists():
    assert sha(cp)==read(cp.with_suffix('.seal.json'))['sha256'],'CHUNK_HASH';old=read(cp);assert not old['incomplete']and all(old[k]==task[k]for k in task);assert old['result']['stats']['tested']==task['hi']-task['lo'];reused+=1;continue
   yield task
 iterator=pending();pending_futures={}
 with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'),initializer=initialize)as pool:
  def submit():
   if STOP or incomplete or previous+time.monotonic()-t0>=manifest['wall_cap_seconds']or(stop_after and time.monotonic()-t0>=stop_after):return
   while len(pending_futures)<workers:
    try:task=next(iterator)
    except StopIteration:break
    pending_futures[pool.submit(work,task)]=task
  submit();checkpoint('RUNNING')
  while pending_futures:
   done,_=concurrent.futures.wait(pending_futures,timeout=30,return_when=concurrent.futures.FIRST_COMPLETED)
   for future in done:
    task=pending_futures.pop(future);result=future.result()
    if result['incomplete']:incomplete=True
    else:
     cp=chunkpath(base,task);save(cp,result);save(cp.with_suffix('.seal.json'),dict(sha256=sha(cp),input_sha256=task['input_sha256']));new+=1
   checkpoint('CHECKPOINT');submit()
 # Never seal an incomplete range or resume with a new cap/settings.
 complete=all(chunkpath(base,task).exists()for task in tasks(base,manifest))
 if not complete:checkpoint('INCOMPLETE');return dict(label='INCOMPLETE',new_chunks=new,reused_chunks=reused)
 seals=[]
 for row in manifest['rows']:
  case_tasks=[t for t in tasks(base,manifest)if t['case']==row['case']];chunks=[read(chunkpath(base,t))for t in case_tasks];hits=[h for c in chunks for h in c['result']['hits']];tested=sum(c['result']['stats']['tested']for c in chunks);assert tested==row['total_words']
  hits.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']))
  output=dict(case=row['case'],complete=True,tested_words=tested,accepted_count=len(hits),legal_keys=sum(c['result']['legal_keys']for c in chunks),hits=hits,best=hits[0]if hits else None,chunk_hash=digest(chunks),chunks=len(chunks),input_sha256=row['input_sha256']);op=base/'outputs'/f'{row['case']}.json';save(op,output);seals.append(dict(case=row['case'],output=str(op.relative_to(base)),output_sha256=sha(op),input_sha256=row['input_sha256']))
 save(base/'ALL_OUTPUTS_SEALED.json',dict(manifest_sha256=mp,outputs=seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),all_before_grade=True));checkpoint('OUTPUTS_SEALED');return dict(label='OUTPUTS_SEALED',new_chunks=new,reused_chunks=reused)
def collect(rule,base,test=False):
 if not test:verify(rule)
 # Independently implemented collector imports no worker or generator code.
 from a27_speed946_jobcollect import collect_job
 result=collect_job(rule,base,test=test);save(base/'RESULT.json',result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rule',choices=RULES,required=True);p.add_argument('--mode',choices=['prepare','run','collect','all'],required=True);p.add_argument('--output');p.add_argument('--pilot',action='store_true',help='B2 only: unchanged941 R2 supplied-two-symbol pilot; no gate credit');p.add_argument('--workers',type=int,choices=[1,2],default=2);p.add_argument('--resume',action='store_true');p.add_argument('--stop-after',type=float,default=0);a=p.parse_args();base=local(a.output or G/f'{"pilot"if a.pilot else"gate"}_{a.rule}');base.mkdir(parents=True,exist_ok=True)
 if a.mode=='prepare':prepare(a.rule,base,pilot=a.pilot)
 elif a.mode=='run':print(canon(run(a.rule,base,a.workers,a.stop_after)))
 elif a.mode=='collect':print(canon(collect(a.rule,base)))
 else:
  if not (base/'MANIFEST.json').exists():prepare(a.rule,base,pilot=a.pilot)
  result=run(a.rule,base,a.workers,a.stop_after)
  if result['label']=='OUTPUTS_SEALED':result=collect(a.rule,base)
  print(canon(result))
