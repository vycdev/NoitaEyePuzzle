"""At most two single-thread owned children, call-by-call full-cap scheduling."""
from s3c1230_common import *
def wave(entries,label,solver='s3c1230_solver.py',reserve=1500,cutoff=None):
 clock(label,True);pending=list(entries);active={};outs={};last=time.monotonic()
 try:
  while pending or active:
   while pending and len(active)<2:
    tag,spec,cap=pending.pop(0);clock('launch:'+tag,True);now=dt.datetime.now(dt.timezone.utc)
    if (DEADLINE-now).total_seconds()<cap+reserve+15 or (cutoff and (cutoff-now).total_seconds()<cap+15):
     o=dict(status='UNRUN_TIME_LIMIT',seconds=0,cap=cap);write(G/'outputs'/(tag+'.json'),o);outs[tag]=o;continue
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists(),tag;write(ip,spec);f=(G/'logs'/(tag+'.log')).open('w');cmd=[PY,'scripts/'+solver,str(ip),str(op),str(cap)];p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ);active[p.pid]=(tag,p,f,time.monotonic(),cap,ip,op);event('CHILDREN1230',dict(action='launch',pid=p.pid,tag=tag,cmd=cmd,cap=cap))
   for pid,(tag,p,f,tick,cap,ip,op)in list(active.items()):
    reason='EXIT';sec=time.monotonic()-tick
    if p.poll()is None and sec>cap+15:p.terminate();reason='CAPPED'
    if p.poll()is not None:
     code=p.wait();f.close();event('CHILDREN1230',dict(action='reaped',pid=pid,tag=tag,code=code,seconds=sec,reason=reason));o=read(op)if code==0 and op.exists()else dict(status='CAPPED'if reason=='CAPPED'else'CHILD_ERROR',seconds=sec,code=code);write(op,o);outs[tag]=o;dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),elapsed=sec,cap=cap,sealed_before_answer=True));del active[pid]
   if time.monotonic()-last>=30:
    clock('heartbeat:'+label);last=time.monotonic();write(G/'progress.json',dict(utc=utc(),stage=label,active=[dict(tag=x[0],seconds=time.monotonic()-x[3])for x in active.values()],pending=len(pending)));print(label,[(x[0],round(time.monotonic()-x[3]))for x in active.values()],flush=True)
   if active or pending:time.sleep(1)
 finally:
  for tag,p,f,tick,cap,ip,op in active.values():
   if p.poll()is None:p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   f.close();event('CHILDREN1230',dict(action='reaped',pid=p.pid,tag=tag,code=p.returncode,reason='OWN_CHILD_FINALLY'))
 return outs
