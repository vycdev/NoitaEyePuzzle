"""Serial own-child controller; startup stalls never become solver caps."""
import ctypes,subprocess,sys,time
from runtime749 import *
from adapter749 import make_case
from consumers749 import grade_text,split,accept_stamp
LIB=ctypes.CDLL('/usr/lib/libproc.dylib')
print("CONTROLLER_READY_753",flush=True)

STAGE_END=None
def set_stage_deadline(seconds):
 global STAGE_END
 STAGE_END=time.monotonic()+seconds
 return STAGE_END

def live_cpu(pid):
 buf=ctypes.create_string_buffer(512)
 if LIB.proc_pid_rusage(pid,0,buf):return None
 return (ctypes.c_uint64.from_buffer(buf,16).value+ctypes.c_uint64.from_buffer(buf,24).value)/1e9

def stall_state(wall,cpu):return wall>=90 and cpu is not None and cpu<1

def run(tag,stem,cap,mode='catalogue',method='baseline',spec=None,oracle=False,child_script=None):
 clock(stem+'_before');before=calibration();attempts=[]
 for attempt in range(3):
  if STAGE_END is not None and STAGE_END-time.monotonic()<cap+1:
   return dict(tag=tag,stem=stem,method=method,status='NOT_RUN',blocker='Stage time limit cannot grant full packet cap after startup attempts',classes=None,first_class=None,complete=False,startup_stalls=attempts)
  name=stem+f'_attempt{attempt}';p=ROOT/f'generated/solver/{name}.output.json';log=ROOT/f'generated/solver/{name}.log';w=time.monotonic();c0=resource.getrusage(resource.RUSAGE_CHILDREN)
  args=[PYTHON,'-B',str(ROOT/(child_script or ('oraclechild753.py' if oracle else 'cubebenchchild753.py' if mode=='bench' and method=='M4' else 'benchchild753.py' if mode=='bench' else 'cubechild753.py' if method=='M4' else 'child753.py'))),str(tag),name,str(max(0,cap-.5)),mode,method]
  if spec:args.append(str(ROOT/spec))
  with log.open('w') as f:
   proc=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT);stall=False;timeout=False
   while proc.poll() is None:
    elapsed=time.monotonic()-w
    if elapsed>=90:
     cpu=live_cpu(proc.pid)
     if stall_state(elapsed,cpu):stall=True;break
    if elapsed>=cap:timeout=True;break
    try:proc.wait(timeout=min(5,cap-elapsed))
    except subprocess.TimeoutExpired:pass
   if proc.poll() is None:
    proc.terminate()
    try:proc.wait(timeout=1)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
  wall=time.monotonic()-w;c1=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime
  if stall:
   lines=log.read_text().splitlines();trace=next((s.strip() for s in reversed(lines) if 'File ' in s),'no traceback' if any('CHILD_ENTRY' in s for s in lines) else 'no marker')
   st=dict(tag=tag,stem=stem,attempt=attempt,status='STARTUP_STALL',wall=wall,cpu=cpu,traceback_line=trace,log=str(log.relative_to(ROOT)));attempts.append(st)
   with (ROOT/'STARTUP_STALLS.jsonl').open('a') as f:f.write(json.dumps(st)+'\n')
   continue
  if proc.returncode and not timeout:raise RuntimeError(log.read_text())
  if not p.exists():
   q=ROOT/f'generated/solver/{name}.progress.json';out=json.loads(q.read_text()) if q.exists() else dict(classes=[],complete=False,layers={},active='interpreter_imports',stats={},seconds=wall,cpu=cpu)
   out.update(complete=False,censored=True,seconds=wall,cpu=cpu);save(str(p.relative_to(ROOT)),out)
  else:out=json.loads(p.read_text())
  for v in out['classes']:accept_stamp(v,out['seconds'])
  status='COMPLETE' if out['complete'] else 'UNKNOWN'
  if not out['classes'] and out.get('active') in ['direct_model_construction','cnf_translation']:status='CAPPED_BY_ENCODING'
  r=dict(tag=tag,stem=stem,method=method,cap=cap,mode=mode,status=status,classes=len(out['classes']),complete=out['complete'],wall=wall,cpu=cpu,first_class=out['classes'][0]['found_seconds'] if out['classes'] else None,first_class_cpu=out['classes'][0]['found_cpu'] if out['classes'] else None,first_conflicts=out['classes'][0].get('found_conflicts') if out['classes'] else None,conflicts=out.get('stats',{}).get('conflicts',0),output=str(p.relative_to(ROOT)),output_sha256=digest(p),layers=out['layers'],active=out.get('active'),timeout=timeout,exhaustion=out['seconds'] if out['complete'] else None,exhaustion_cpu=out.get('cpu') if out['complete'] else None,calibration_before=before,calibration_after=calibration(),startup_stalls=attempts)
  save(f'generated/solver/{stem}.seal.json',dict(sealed=True,output=r['output'],sha256=r['output_sha256'],utc=clock(stem+'_sealed')['utc']))
  print(stem,status,r['classes'],round(wall,3),r['conflicts'],flush=True);return r
 return dict(tag=tag,stem=stem,method=method,status='NOT_RUN',blocker='Three STARTUP_STALL attempts',classes=None,first_class=None,complete=False,startup_stalls=attempts)

def generate(cell,N,A,m,scale,count,base):
 rows=[]
 for i in range(count):
  tag=base+i;p,ans,audit=make_case(N,A,m,scale,tag,True);save(f'generated/solver/packet{tag}.input.json',p);save(f'generated/evaluator/packet{tag}.answer.json',ans)
  rows.append(dict(id=f'{cell}:{i}',cell=cell,index=i,tag=tag,status='NOT_RUN',N=N,A=A,m=m,scale=scale,lengths=p['params']['lengths'],L=sum(p['params']['lengths']),input_sha256=digest(ROOT/f'generated/solver/packet{tag}.input.json'),constructor=audit))
 return rows

def grade(row,barrier):
 assert barrier['sealed'] and row['tag'] in barrier['ended_tags'];assert digest(ROOT/row['output'])==row['output_sha256']
 packet=read(f'generated/solver/packet{row["tag"]}.input.json');ans=read(f'generated/evaluator/packet{row["tag"]}.answer.json');out=read(row['output']);truth=canon(x for b in ans['plaintext'] for x in b);grades=[]
 for v in out['classes']:
  text=split(v['plaintext'],packet['params']['lengths']);assert legal_key(v['key'],packet['params']) and physical(v['key'],text)==packet['ciphertext']
  g=grade_text(truth,v['plaintext'],packet['params']['a'],packet['params']['lengths']);g['plant']=tuple(v['plaintext'])==truth;grades.append(g)
 row.update(grade=grades[0] if grades else {},plant_in_catalogue=any(g['plant'] for g in grades),graded_after_seal=True)
 assert legal_key(ans['key'],packet['params']) and physical(ans['key'],ans['plaintext'])==packet['ciphertext']
 if row.get('complete') and not row['plant_in_catalogue']:
  state=read('CONTROL_STATE.json');state['status']='FAILED_CONTROL';state['failure']='Complete production catalogue excludes the independently legal planted plaintext';save('CONTROL_STATE.json',state)
  repairs=read('REPAIR_LOG.json');repairs.append(dict(phase='production',kind='logic',counted=False,legal_excluded_production=True,event=f'Complete catalogue for{row["tag"]} excludes the independently legal planted witness; FAILED_CONTROL, no model repair.'));save('REPAIR_LOG.json',repairs)
 save(f'generated/evaluator/{row["stem"]}.grades.json',grades);return row

def seal_grade(rows,name):
 barrier=dict(sealed=True,ended_tags=[r['tag'] for r in rows],outputs=[dict(tag=r['tag'],output=r.get('output'),sha256=r.get('output_sha256')) for r in rows],checkpoint=clock(name+'_seal'))
 save(name+'_OUTPUT_SEAL.json',barrier)
 for r in rows:
  if r.get('output'):grade(r,barrier)
 save(name+'_ROWS.json',rows);return rows
