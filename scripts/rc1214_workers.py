"""Sleeping own-child supervisor: two single-thread puzzle workers, 6GiB each."""
from rc1214_common import *
import ctypes,signal
# Copy only the frozen input serializer; it reads no packet at import.
defs(ROOT/'scripts/sk1208_run.py',{'native_text'},globals())

def wave(jobs,workers=2):
 clock('wave_before',tags=[j['tag']for j in jobs]);pending=list(enumerate(jobs));active={};out=[None]*len(jobs);lastdisk=time.monotonic()
 lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 try:
  while pending or active:
   while pending and len(active)<workers:
    idx,j=pending.pop(0);tag=j['tag'];cap=j['cap'];clock('before_child',tag=tag,cap=cap);disk('before_'+tag);assert remaining()>=cap+1200,'FULL_CAP_PLUS_RESERVE'
    op=G/f'outputs/{tag}.json';mp=G/f'logs/{tag}.monitor.json';seal=R/f'SEAL_{tag}.json'
    if seal.exists():
     x=read(seal);assert pin(ROOT/x['output']['path'])==x['output'];out[idx]=read(op)|dict(tag=tag,output=x['output'],monitor=x['monitor']);continue
    ip=G/f'inputs/{tag}.json';np=G/f'tmp/{tag}.native.txt';write(ip,j['spec']|dict(seconds=cap));np.write_text(native_text(read(ip)))
    args=[str(ROOT/j['binary']),str(np),str(op)]+[str(x)for x in j.get('args',[])]
    log=(G/f'logs/{tag}.log').open('w');p=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
    active[p.pid]=dict(p=p,idx=idx,j=j,start=time.monotonic(),peak=0,samples=0,reason=None,ip=ip,np=np,op=op,mp=mp,seal=seal,log=log)
   for pid,a in list(active.items()):
    got,status,ru=os.wait4(pid,os.WNOHANG)
    if not got:
     buf=ctypes.create_string_buffer(96);n=lib.proc_pidinfo(pid,4,0,buf,96)
     if n==96:a['samples']+=1;a['peak']=max(a['peak'],(ctypes.c_uint64*2).from_buffer(buf)[1])
     if a['peak']>6*1024**3:a['reason']='MEMORY_CAP'
     if time.monotonic()-a['start']>a['j']['cap']+3:a['reason']='TIME_CAP'
     if a['reason']:
      os.kill(pid,signal.SIGKILL);_,status,ru=os.wait4(pid,0)
     else:continue
    a['p'].returncode=os.waitstatus_to_exitcode(status);a['log'].close();sec=time.monotonic()-a['start'];reason=a['reason']or('EXIT'if a['p'].returncode==0 else'CHILD_ERROR')
    m=dict(tag=a['j']['tag'],cap_seconds=a['j']['cap'],seconds=sec,reason=reason,returncode=a['p'].returncode,peak_rss_bytes=max(a['peak'],int(ru.ru_maxrss)),cpu_seconds=ru.ru_utime+ru.ru_stime,samples=a['samples'],reaped=True,memory_cap_bytes=6*1024**3,threads=1)
    write(a['mp'],m)
    if not a['op'].exists():write(a['op'],dict(status='CAPPED'if reason=='TIME_CAP'else'ERROR',seconds=sec,reason=reason))
    se=dict(input=pin(a['ip']),output=pin(a['op']),monitor=pin(a['mp']),before_answers=True);write(a['seal'],se);out[a['idx']]=read(a['op'])|dict(tag=m['tag'],output=se['output'],monitor=se['monitor']);a['np'].unlink(missing_ok=True);clock('child_sealed',tag=m['tag'],status=out[a['idx']]['status'],seconds=sec);del active[pid]
    assert reason in ('EXIT','TIME_CAP'),m
   if time.monotonic()-lastdisk>=600:disk('periodic');lastdisk=time.monotonic()
   if active:time.sleep(.5)
 finally:
  for pid,a in active.items():
   os.kill(pid,signal.SIGKILL);os.wait4(pid,0);a['log'].close()
 return out
