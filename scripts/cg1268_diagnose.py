"""Two-worker diagnosis on the exact18 previously graded supplied supersets."""
from cg1268_common import *

def batch(cases,entry='cg1268_exact.py'):
 import ctypes
 clock('launch_batch');pending=list(cases);live=[];rows=[];lib=ctypes.CDLL('/usr/lib/libproc.dylib')
 try:
  while pending or live:
   while pending and len(live)<2:
    tag,p=pending.pop(0);clock('launch_'+tag)
    assert 12600-(time.monotonic()-AWAKE_START_MONO)>p['cap']+600,'CLOSEOUT_RESERVE'
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists(),tag;write(ip,p)
    fd=op.with_suffix('.log').open('w');tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
    child=subprocess.Popen([PY,'-B','scripts/'+entry,str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env)
    live.append(dict(tag=tag,p=p,ip=ip,op=op,fd=fd,tick=tick,child=child,peak=0));event('CHILDREN1268',dict(event='launch',tag=tag,pid=child.pid,cap=p['cap']))
   for d in live[:]:
    ch=d['child'];elapsed=time.monotonic()-d['tick'];rc=ch.poll();why=None
    if rc is None:
     buf=ctypes.create_string_buffer(96);got=lib.proc_pidinfo(ch.pid,4,0,buf,96)
     if got==96:
      rss=(ctypes.c_uint64*2).from_buffer(buf)[1];d['peak']=max(d['peak'],rss)
      if rss>4*1024**3:why='OWN_RSS_4_GIB'
     if elapsed>=d['p']['cap']:why='STRICT_INCLUSIVE_CAP'
     if why:ch.kill();rc=ch.wait()
    if rc is None:continue
    ch.wait();d['fd'].close();op=d['op'];elapsed=time.monotonic()-d['tick']
    if why:
     if op.exists():op.rename(op.with_suffix('.late_uncredited.json'))
     write(op,dict(status='CAPPED',reason=why,keys=[],seconds=elapsed))
    if rc!=0 and not why:
     event('CHILDREN1268',dict(event='reap',tag=d['tag'],pid=ch.pid,returncode=rc,reason='ERROR',seconds=elapsed))
     live.remove(d)
     raise RuntimeError((d['tag'],rc,op.with_suffix('.log').read_text()[-3500:]))
    out=read(op);row=dict(tag=d['tag'],status=out['status'],certified=bool(out['keys'])and elapsed<=d['p']['cap'],seconds=elapsed,input=pin(d['ip']),output=pin(op),peak_rss_bytes=d['peak'])
    rows.append(row);live.remove(d);event('CHILDREN1268',dict(event='reap',tag=d['tag'],pid=ch.pid,returncode=rc,reason=why,seconds=elapsed,peak_rss_bytes=d['peak']))
    print('DONE',d['tag'],out['status'],round(elapsed,3),flush=True);dump('RUNNING1268',dict(utc=utc(),rows=rows,remaining=len(pending)+len(live)))
   if live:time.sleep(.5)
 finally:
  for d in live:
   ch=d['child']
   if ch.poll()is None:ch.kill()
   ch.wait();d['fd'].close();event('CHILDREN1268',dict(event='reap',tag=d['tag'],pid=ch.pid,reason='CONTROLLER_CLEANUP'))
 return {r['tag']:r for r in rows}

def main():
 clock('stage1_diagnosis_begin');assert read(R/'BACKEND_CHECKS1268.json')['status']=='PASS'
 cases=[];pins=[]
 for origin,width in [('wf1261',6),('wd1259',6),('wd1259',8)]:
  for lang in ('EN','FI'):
   for extra in (2,4,8):
    old=f'diag_{origin}_s{width}_{lang}_m{extra}';ip=ROOT/'generated/sp1265/inputs'/(old+'.json');p=read(ip);p['cap']=300
    cases.append(('superset_'+old,p));pins.append(pin(ip))
 dump('DIAGNOSTIC_FREEZE1268',dict(utc=utc(),before_calls=True,inputs=pins,code=[pin(ROOT/f'scripts/cg1268_{v}.py')for v in ('common','model','puzzle','fold','exact','checks','diagnose')],cap_seconds=300,workers=2,supports='Same true-support plus2,4,8 wrong rows as1265. Oracle supersets for diagnosis only; warm values only phases.',design='a: sparse exact membership SAT; full eager word constraints after sound domain propagation; no row assumptions, no core swaps.',success=12,continue_minimum=6,synthetic_only=True))
 done=batch(cases);rows=[]
 import cg1268_puzzle as puzzle
 for tag,p in cases:
  r=done[tag];out=read(ROOT/r['output']['path'])
  for key in out['keys']:puzzle.model.verify(p,key)
  rows.append(dict(**r,reason=out['reason'],progress=out.get('progress')))
 count=sum(v['certified']for v in rows)
 dump('DIAGNOSIS1268',dict(utc=utc(),rows=rows,certified=count,calls=18,baseline_certified=3,success=count>=12,proceed=count>=6,elapsed=clock('stage1_diagnosis_complete')))
 checkpoint('Stage1 support-membership diagnosis complete; backend and settings frozen')
 print('DIAGNOSIS',count,'/18',flush=True)
if __name__=='__main__':main()
