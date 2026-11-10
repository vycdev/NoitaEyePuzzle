"""At most two single-thread puzzle jobs; strict per-case and stage deadlines."""
from cp1288_common import *
def batch(cases,entry='cp1288_exact.py',deadline=None):
 import ctypes
 clock('launch_batch');pending=list(cases);live=[];rows=[]
 lib=ctypes.CDLL('/usr/lib/libproc.dylib')
 try:
  while pending or live:
   while pending and len(live)<2:
    tag,p=pending.pop(0);clock('launch_'+tag)
    now=time.monotonic()
    if deadline is not None and now>=deadline-3:
     rows.append(dict(tag=tag,status='NOT_RUN',reason='STAGE_TIME_LIMIT',certified=False,seconds=0));continue
    assert shutil.disk_usage(ROOT).free>=5*1024**3,'DISK_BELOW_5_GIB'
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists(),tag;write(ip,p)
    fd=op.with_suffix('.log').open('w');env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(now)
    limit=min(p['cap'],deadline-now)if deadline else p['cap']
    child=subprocess.Popen([PY,'-B','scripts/'+entry,str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env)
    live.append(dict(tag=tag,p=p,ip=ip,op=op,fd=fd,tick=now,child=child,peak=0,limit=limit))
    event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=p['cap'],effective_limit=limit))
   for d in live[:]:
    ch=d['child'];elapsed=time.monotonic()-d['tick'];rc=ch.poll();why=None
    if rc is None:
     buf=ctypes.create_string_buffer(96);got=lib.proc_pidinfo(ch.pid,4,0,buf,96)
     if got==96:
      rss=(ctypes.c_uint64*2).from_buffer(buf)[1];d['peak']=max(d['peak'],rss)
      if rss>4*1024**3:why='OWN_RSS_4_GIB'
     if elapsed>=d['limit']:why='STAGE_TIME_LIMIT'if d['limit']<d['p']['cap']else'STRICT_INCLUSIVE_CAP'
     if why:ch.kill();rc=ch.wait()
    if rc is None:continue
    ch.wait();d['fd'].close();op=d['op'];elapsed=time.monotonic()-d['tick']
    if why:
     if op.exists():op.rename(op.with_suffix('.late_uncredited.json'))
     progress=read(str(op)+'.progress.json')if Path(str(op)+'.progress.json').exists()else None
     write(op,dict(status='CAPPED',reason=why,keys=[],seconds=elapsed,progress=progress))
    if rc!=0 and not why:
     event('CHILDREN',dict(event='reap',tag=d['tag'],pid=ch.pid,returncode=rc,reason='ERROR',seconds=elapsed))
     live.remove(d);raise RuntimeError((d['tag'],rc,op.with_suffix('.log').read_text()[-3500:]))
    out=read(op);row=dict(tag=d['tag'],status=out['status'],reason=out['reason'],certified=bool(out['keys'])and elapsed<=d['p']['cap'],seconds=elapsed,input=pin(d['ip']),output=pin(op),peak_rss_bytes=d['peak'],progress=out.get('progress'))
    rows.append(row);live.remove(d)
    event('CHILDREN',dict(event='reap',tag=d['tag'],pid=ch.pid,returncode=rc,reason=why,seconds=elapsed,peak_rss_bytes=d['peak']))
    print('DONE',d['tag'],out['status'],round(elapsed,3),flush=True);dump('RUNNING',dict(utc=utc(),rows=rows,remaining=len(pending)+len(live)))
   if live:time.sleep(.5)
 finally:
  for d in live:
   ch=d['child']
   if ch.poll()is None:ch.kill()
   ch.wait();d['fd'].close();event('CHILDREN',dict(event='reap',tag=d['tag'],pid=ch.pid,reason='CONTROLLER_CLEANUP'))
 return rows
