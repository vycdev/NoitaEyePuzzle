#!/usr/bin/env python3
"""Frozen future A30 legality gate, rule-specific and resumable. No Eye loader.
Prepare generates the already frozen synthetic cohort. Run workers receive only
input packets. All eight complete outputs are sealed before collect opens truth.
No request submission and no process discovery/intervention occurs here.
"""
import argparse,signal,concurrent.futures,multiprocessing
from a30_speed942_native import *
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
 p=Path(path).resolve();assert p.is_relative_to(G.resolve()),'OUTPUT_MUST_BE_939_GENERATED';return p
def save(path,obj):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n');tmp.replace(path)
def ensure_runtime(cfg):
 # Future clones may lack ignored binaries/books; regenerate pinned public bytes.
 import urllib.request
 os.environ['CLANG_MODULE_CACHE_PATH']=str(G/'cache/clang');sources={stem:sha(ROOT/f'scripts/a30_speed942_{stem}.cpp')for stem in ['engine','counter']};receipt=G/'RUNTIME_BUILD.json';old=read(receipt)if receipt.exists()else{}
 for stem in ['engine','counter']:
  if old.get('sources',{}).get(stem)==sources[stem]and(G/f'{stem}.dylib').exists()and sha(G/f'{stem}.dylib')==old.get('binaries',{}).get(stem):continue
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/f'scripts/a30_speed942_{stem}.cpp'),'-o',str(G/f'{stem}.dylib')],check=True)
 save(receipt,dict(sources=sources,binaries={stem:sha(G/f'{stem}.dylib')for stem in ['engine','counter']}))
 for book in read(R/'GATE_BOOKS.json'):
  if str(book['book'])not in cfg['book_hashes']:continue
  bid=book['book'];raw=G/f'books/pg{bid}.txt';text=G/f'books/text{bid}.txt'
  if not raw.exists():raw.write_bytes(urllib.request.urlopen(book['url'],timeout=60).read())
  assert sha(raw)==book['raw_sha256'];source=raw.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',source);b=re.search(r'\*\*\* END OF .*?\*\*\*',source);assert a and b
  if not text.exists():text.write_text(normalize(source[a.end():b.start()],30))
  assert sha(text)==book['normalized_sha256']==cfg['book_hashes'][str(bid)]
def prepare(rule,base):
 verify(rule);prepare_start=time.monotonic();cfg=read(R/f'GATE_CONFIG_{rule}.json');ensure_runtime(cfg);assert not (base/'MANIFEST.json').exists(),'COHORT_ALREADY_EXISTS'
 # Generator imports are confined to prepare. No solve worker executes them.
 import a30_speed942_generator as gen
 import a30_speed942_builder as builder
 e=Engine();counter=gen.Counter();rows=[];parents={}
 for case in cfg['cases']:
  bid=case['book'];builder.BOOKS[30]=bid;builder.BOOKCACHE.clear();bp=G/f'books/text{bid}.txt';assert sha(bp)==cfg['book_hashes'][str(bid)]
  if case['kind']=='PLANT':q=gen.framed(30,rule,case['seed'],e,counter);ct=q['ciphertext'];parents[case['index']]=q;answer=dict(kind='PLANT',key=q['key'],plaintext=q['plaintext'])
  elif case['kind']=='STRUCTURAL':q=parents[case['parent']];ct,cert=gen.null(q['ciphertext'],case['seed'],rule);assert e.evaluate(ct,q['key'],rule)is None;answer=dict(kind='STRUCTURAL',null_certificate=cert)
  else:q=gen.wrongframed(rule,case['seed'],e,counter);ct=q['ciphertext'];answer=dict(kind='WRONG_RULE',generating_rule=q['generating_rule'],generating_key=q['key'],plaintext=q['plaintext'])
  metrics=gen.geometry(ct);labels,warm=e.labels(ct,30,rule);inp=dict(A=30,rule=rule,ciphertext=ct,labels=labels,supplied=[]);ip=base/'inputs'/f'{case["case"]}.json';ap=base/'answers'/f'{case["case"]}.json';save(ip,inp);save(ap,dict(**answer,metrics=metrics,framing_attempts=q['attempts']))
  total=words(30,labels,[-1]*6);rows.append(dict(case=case['case'],kind=case['kind'],input=str(ip.relative_to(base)),input_sha256=sha(ip),answer=str(ap.relative_to(base)),answer_sha256=sha(ap),total_words=total))
 save(base/'MANIFEST.json',dict(rule=rule,A=30,fixed=[-1]*6,domain=30,chunk_words=cfg['chunk_words'],wall_cap_seconds=44*3600,workers=2,rows=rows,config_sha256=sha(R/f'GATE_CONFIG_{rule}.json'),package_sha256=sha(R/f'PACKAGE_FREEZE_{rule}.json'),engine_dylib_sha256=sha(G/'engine.dylib'),prepare_seconds=time.monotonic()-prepare_start,generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner_gate='98% plus exact ciphertext equivalence; all accepted texts; all four nulls empty'))
def initialize():
 global NATIVE
 NATIVE=Engine()
def work(task):
 global NATIVE
 if NATIVE is None:initialize()
 ip=Path(task['input']);assert sha(ip)==task['input_sha256'];inp=read(ip)
 result=NATIVE.search(inp,task['rule'],task['fixed'],task['lo'],task['hi'],domain=task['domain'],cap=600)
 if result['stats']['capped']:return dict(incomplete=True,**task)
 assert result['stats']['tested']==task['hi']-task['lo']
 return dict(incomplete=False,**task,result=result)
def tasks(base,manifest):
 for row in manifest['rows']:
  for lo in range(0,row['total_words'],manifest['chunk_words']):
   yield dict(case=row['case'],rule=manifest['rule'],fixed=manifest['fixed'],domain=manifest['domain'],input=str((base/row['input']).resolve()),input_sha256=row['input_sha256'],lo=lo,hi=min(row['total_words'],lo+manifest['chunk_words']))
def run(rule,base,workers=2,stop_after=0,skip_pins=False):
 global STOP
 STOP=False
 if not skip_pins:verify(rule)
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
   cp=base/'chunks'/task['case']/f'{task["lo"]:016d}.json'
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
     cp=base/'chunks'/task['case']/f'{task["lo"]:016d}.json';save(cp,result);save(cp.with_suffix('.seal.json'),dict(sha256=sha(cp),input_sha256=task['input_sha256']));new+=1
   checkpoint('CHECKPOINT');submit()
 # Never seal an incomplete range or resume with a new cap/settings.
 complete=all((base/'chunks'/task['case']/f'{task["lo"]:016d}.json').exists()for task in tasks(base,manifest))
 if not complete:checkpoint('INCOMPLETE');return dict(label='INCOMPLETE',new_chunks=new,reused_chunks=reused)
 seals=[]
 for row in manifest['rows']:
  chunks=[read(base/'chunks'/row['case']/f'{lo:016d}.json')for lo in range(0,row['total_words'],manifest['chunk_words'])];hits=[h for chunk in chunks for h in chunk['result']['hits']];tested=sum(c['result']['stats']['tested']for c in chunks);assert tested==row['total_words']
  output=dict(case=row['case'],complete=True,tested_words=tested,accepted_count=len(hits),hits=hits,chunk_hash=digest(chunks),chunks=len(chunks),input_sha256=row['input_sha256']);op=base/'outputs'/f'{row["case"]}.json';save(op,output);seals.append(dict(case=row['case'],output=str(op.relative_to(base)),output_sha256=sha(op),input_sha256=row['input_sha256']))
 save(base/'ALL_OUTPUTS_SEALED.json',dict(manifest_sha256=mp,outputs=seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),all_before_grade=True));checkpoint('OUTPUTS_SEALED');return dict(label='OUTPUTS_SEALED',new_chunks=new,reused_chunks=reused)
def collect(rule,base,test=False):
 if not test:verify(rule)
 # Independently implemented collector imports no worker or generator code.
 from a30_speed942_jobcollect import collect_job
 result=collect_job(rule,base,test=test);save(base/'RESULT.json',result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rule',choices=RULES,required=True);p.add_argument('--mode',choices=['prepare','run','collect','all'],required=True);p.add_argument('--output');p.add_argument('--workers',type=int,choices=[1,2],default=2);p.add_argument('--resume',action='store_true');p.add_argument('--stop-after',type=float,default=0);a=p.parse_args();base=local(a.output or G/f'gate_{a.rule}');base.mkdir(parents=True,exist_ok=True)
 if a.mode=='prepare':prepare(a.rule,base)
 elif a.mode=='run':print(canon(run(a.rule,base,a.workers,a.stop_after)))
 elif a.mode=='collect':print(canon(collect(a.rule,base)))
 else:
  if not (base/'MANIFEST.json').exists():prepare(a.rule,base)
  result=run(a.rule,base,a.workers,a.stop_after)
  if result['label']=='OUTPUTS_SEALED':result=collect(a.rule,base)
  print(canon(result))
