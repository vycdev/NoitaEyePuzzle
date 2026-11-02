#!/usr/bin/env python3
"""Step926 frozen A27 H3 gate. Synthetic only, network-free, at most two workers."""
import os,sys,json,time,signal,argparse,multiprocessing,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/h3_fullkey_20261102'

from h3_fullkey926_common import *
from h3_fullkey926_engine import chunk,initialize
STOP=False
def stop(signum,frame):
 global STOP
 STOP=True

def run(args):
 global STOP
 assert not (args.mode=='gate' and args.full_width)
 base=(ROOT/args.output).resolve();assert base.is_relative_to(ROOT) and 'generated' in base.parts
 workers=max(1,min(2,int(os.environ.get('LONGJOB_WORKERS','2'))))
 fpath=R/('GATE_FREEZE.json' if args.mode=='gate' else 'PILOT_FREEZE.json');freeze=read(fpath)
 assert sha(R/('GATE_H3_A27.md' if args.mode=='gate' else 'FULLKEY926.md'))==freeze['protocol_sha256']
 for name,h in freeze['files'].items():assert sha(ROOT/name)==h,('FROZEN_DEPENDENCY_CHANGED',name)
 # Compilation is a rebuild of the frozen source, done before worker startup.
 lib=G/'search926.dylib'
 if not lib.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/h3_fullkey926_search.cpp'),'-o',str(lib)],check=True)
 from h3_fullkey926_cohort import prepare,grade
 manifest=prepare(base,args.mode);statepath=base/'PROGRESS.json'
 state=read(statepath) if statepath.exists() else dict(mode=args.mode,full_width=args.full_width,completed_cases=[],session_history=[],partial_label='INCOMPLETE')
 assert state['mode']==args.mode and state.get('full_width',False)==args.full_width
 session=dict(start_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=workers,resumed_chunks=0,new_chunks=0)
 state['session_history'].append(session);start=time.monotonic();last=time.monotonic()
 def save(event):
  nonlocal last
  state.update(event=event,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_session_seconds=time.monotonic()-start,gate_sha256=sha(fpath),manifest_sha256=sha(base/'MANIFEST.json'),remaining_cases=len(manifest['rows'])-len(state['completed_cases']),forecast_two_worker_hours=manifest.get('forecast_two_worker_hours'))
  write(statepath,state);last=time.monotonic();print(canon(dict(event=event,case=state.get('current_case'),new_chunks=session['new_chunks'],resumed_chunks=session['resumed_chunks'],completed_cases=len(state['completed_cases']))),flush=True)
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop);save('START_OR_RESUME')
 with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'),initializer=initialize) as pool:
  for row in manifest['rows']:
   case=row['case'];gradepath=base/'grades'/f'{case}.json'
   if gradepath.exists():
    g=read(gradepath)
    assert sha(base/'outputs'/f'{case}.json')==g['output_sha256']
    if case not in state['completed_cases']:state['completed_cases'].append(case)
    continue
   state['current_case']=case;inp=read(base/row['input']);supplied=None if args.full_width else inp['supplied']
   partitions=[supplied] if supplied is not None else [[x,y] for x in range(27) for y in range(27)]
   results={};pending=[]
   for index,xy in enumerate(partitions):
    cp=base/'chunks'/case/f'{index:04d}.json'
    if cp.exists():
     old=read(cp);assert old['input_sha256']==row['input_sha256'] and old['fixed']==xy+[-1]*4 and old['tested_words']==countwords(inp['labels'],xy+[-1]*4)
     results[index]=old;session['resumed_chunks']+=1
    else:pending.append(dict(chunk=index,input=str(base/row['input']),input_sha256=row['input_sha256'],fixed=xy+[-1]*4))
   state.update(completed_chunks=len(results),total_chunks=len(partitions));save('CASE_START')
   running={};iterator=iter(pending)
   def submit():
    if STOP or (args.stop_after and time.monotonic()-start>=args.stop_after):return
    task=next(iterator,None)
    if task is not None:running[pool.submit(chunk,task)]=task
   for _ in range(workers):submit()
   while running:
    done,_=concurrent.futures.wait(running,timeout=30,return_when=concurrent.futures.FIRST_COMPLETED)
    for future in done:
     task=running.pop(future);r=future.result();write(base/'chunks'/case/f"{task['chunk']:04d}.json",r);results[task['chunk']]=r;session['new_chunks']+=1
     state.update(completed_chunks=len(results),total_chunks=len(partitions));save('CHUNK_COMPLETE');submit()
    if time.monotonic()-last>=60:save('HEARTBEAT')
   if len(results)!=len(partitions):
    state['partial_label']='INCOMPLETE';save('STOPPED_CHECKPOINT');return 0
   rr=[results[i] for i in sorted(results)];bests=[r['best'] for r in rr if r['best']];bests.sort(key=lambda r:(-r['score'],r['key']['w'],r['key']['mul'],r['key']['off']))
   output=dict(case=case,complete=True,chunks=len(rr),tested_words=sum(r['tested_words'] for r in rr),seconds=sum(r['seconds'] for r in rr),accepted_count=sum(r['accepted_count'] for r in rr),base_survivors=sum(r['base_survivors'] for r in rr),best=bests[0] if bests else None,chunk_hash=digest(rr))
   assert output['tested_words']==row['full_width_words'] if args.full_width else output['tested_words']==row['total_words']
   if args.full_width:raise RuntimeError('TEST_FULL_WIDTH_COMPLETE_UNGRADED')
   g=grade(base,row,output);state['completed_cases'].append(case);state['latest_grade']=g;save('CASE_GRADED')
   if STOP:return 0
 grades=[read(base/'grades'/f"{r['case']}.json") for r in manifest['rows']];plants=[g for g in grades if g['kind']=='PLANT'];nulls=[g for g in grades if g['kind']!='PLANT']
 npass=sum(g['pass_record'] for g in plants);ok=npass>=(3 if args.mode=='gate' else 2) and all(g['pass_record'] for g in nulls)
 result=dict(label=('A27_GATE_PASS' if ok else 'A27_GATE_FAIL') if args.mode=='gate' else ('PILOT_PASS' if ok else 'PILOT_FAIL'),mode=args.mode,plant_passes=npass,plant_count=len(plants),null_count=len(nulls),null_accepted=sum(g['accepted_count']>0 for g in nulls),grades=grades,gate_sha256=sha(fpath),manifest_sha256=sha(base/'MANIFEST.json'),forecast_two_worker_hours=manifest.get('forecast_two_worker_hours'),eye_run_performed=False)
 write(base/'RESULT.json',result);state['partial_label']=result['label'];save('COMPLETE');return 0

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--resume',action='store_true');p.add_argument('--mode',choices=['gate','pilot'],default='gate');p.add_argument('--full-width',action='store_true',help='pilot-only resume engineering; no gate credit');p.add_argument('--output',default='results/h3_key_gate/generated');p.add_argument('--stop-after',type=float,default=0);args=p.parse_args()
 try:sys.exit(run(args))
 except Exception as e:
  base=ROOT/args.output;write(base/'ERROR.json',dict(error=repr(e),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),label='INCOMPLETE'));raise
