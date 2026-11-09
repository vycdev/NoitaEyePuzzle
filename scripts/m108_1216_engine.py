"""Timed owned-child calls, independent replay and sealed output receipts."""
from m108_1216_models import *
def independent(d,key,sigma,pt):
 data=f'{d["index"]} {key} {len(pt)}\n'+' '.join(map(str,sigma))+'\n'+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n' for r in pt)
 disk('independent_replay:'+d['name'])
 r=subprocess.run([str(G/'replay')],input=data,capture_output=True,text=True,check=True,timeout=30)
 return [list(map(int,r.split())) for r in r.stdout.splitlines()]
def wave(entries,label,not_after=None):
 """At most two numerical children, each CP-SAT with one thread."""
 clock(label);pending=list(entries);active={};outs={};last=time.monotonic()
 try:
  while pending or active:
   while pending and len(active)<2:
    tag,spec,cap=pending.pop(0)
    if not_after is not None and (not_after-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+8:
     outs[tag]=dict(status='UNRUN_STAGE_TIME_LIMIT',seconds=0);write(G/f'outputs/{tag}.json',outs[tag]);continue
    if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+1500:
     outs[tag]=dict(status='UNRUN_TIME_LIMIT',seconds=0);write(G/f'outputs/{tag}.json',outs[tag]);continue
    disk('before:'+tag);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag;write(ip,spec)
    f=(G/f'logs/{tag}.log').open('w');cmd=[PY,'scripts/m108_1216_solver.py',str(ip),str(op),str(cap)];p=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=f,stderr=subprocess.STDOUT)
    active[p.pid]=(tag,p,f,time.monotonic(),cap,ip,op,cmd);event('CHILDREN1216',dict(action='launch',label=tag,pid=p.pid,cmd=cmd))
   for pid,(tag,p,f,tick,cap,ip,op,cmd) in list(active.items()):
    elapsed=time.monotonic()-tick;reason='EXIT'
    if p.poll() is None and elapsed>cap+8:p.terminate();reason='TIME'
    if p.poll() is None and dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=25):p.terminate();reason='AWAKE_CAP'
    if p.poll() is not None:
     code=p.wait();f.close();event('CHILDREN1216',dict(action='reaped',label=tag,pid=pid,code=code,seconds=elapsed,reason=reason))
     if code==0 and op.exists():o=read(op)
     else:o=dict(status='CAPPED' if reason!='EXIT' else 'CHILD_ERROR',seconds=elapsed,code=code,reason=reason);write(op,o)
     outs[tag]=o;dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),cap=cap,elapsed=elapsed,sealed_before_grading=True));del active[pid]
   if time.monotonic()-last>=30:
    free=disk('heartbeat:'+label,False);last=time.monotonic();write(G/'progress1216.json',dict(utc=utc(),wave=label,active=[dict(tag=x[0],seconds=time.monotonic()-x[3]) for x in active.values()],pending=len(pending)));print(label,[(x[0],round(time.monotonic()-x[3])) for x in active.values()],flush=True)
    if free<3*1024**3:
     for _,p,_,_,_,_,_,_ in active.values():p.terminate()
   if active or pending:time.sleep(1)
 finally:
  for tag,p,f,_,_,_,_,_ in active.values():
   if p.poll() is None:p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   f.close()
 return outs
def grade(o,d,answer,cap):
 if o['status']!='SAT':return dict(status=o['status'],seconds=o['seconds'],correct=None,success=False)
 pt=o['plaintext'];ct=answer['ciphertext'];assert independent(d,o['key'],o['sigma'],pt)==ct
 assert independent(d,answer['key'],answer['sigma'],answer['plaintext'])==ct
 n=sum(map(len,pt));correct=sum(x==y for a,b in zip(pt,answer['plaintext']) for x,y in zip(a,b));return dict(status='SAT',seconds=o['seconds'],correct=correct,total=n,success=correct>=1007 and o['seconds']<=cap,residual_equivalence_certified=True,independent_two_complete_reencryptions=True)
