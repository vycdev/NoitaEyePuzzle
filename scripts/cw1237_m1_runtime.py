"""One-thread native puzzle children with direct-PID resource receipts."""
from cw1237_common import *
import ctypes,signal

def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
def serialize(x,cap):
 cfg=x['config'];key=x.get('supplied');tau=x.get('tau')
 text=f'{cap} 0 {cfg["r"]}\n'+''.join(vec(cfg[k])for k in ('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in cfg['body_offsets'])+rows(x['ct'])+rows(x.get('crib',[]))+vec(x.get('sigma',[]))+str(int(key is not None))+'\n'
 if key:text+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
 text+=str(int(tau is not None))+'\n'
 if tau is not None:text+=' '.join(map(str,tau))+'\n'
 return text

class Native:
 def __init__(self,spec,cap,tag,folder=G,preflight=None):
  if preflight:preflight(tag,cap+5)
  self.folder=Path(folder);self.tag=tag;self.cap=cap;self.start=time.monotonic();self.peak=0;self.threads=0;self.samples=0;self.reason=None;self.done=False
  for d in ('inputs','outputs','logs'): (self.folder/d).mkdir(parents=True,exist_ok=True)
  self.ip=self.folder/f'inputs/{tag}.txt';self.op=self.folder/f'outputs/{tag}.json';self.rp=self.folder/f'logs/{tag}.resource.json';self.lp=self.folder/f'logs/{tag}.log'
  assert not self.op.exists() and not self.rp.exists(),tag
  self.ip.write_text(serialize(spec,cap));self.log=self.lp.open('w');self.p=subprocess.Popen([str(ROOT/'generated/cd1186/cd1186_solver'),str(self.ip),str(self.op)],stdout=self.log,stderr=subprocess.STDOUT)
  self.lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);self.lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];self.lib.proc_pidinfo.restype=ctypes.c_int;self.buf=ctypes.create_string_buffer(96);self.faults=0
 def poll(self):
  if self.done:return True
  pid,status,ru=os.wait4(self.p.pid,os.WNOHANG)
  if not pid:
   got=self.lib.proc_pidinfo(self.p.pid,4,0,self.buf,96)
   if got==96:
    self.samples+=1;self.faults=0;self.peak=max(self.peak,ctypes.c_uint64.from_buffer(self.buf,8).value);self.threads=max(self.threads,ctypes.c_int.from_buffer(self.buf,84).value)
    if self.peak>6*1024**3:self.reason='MEMORY'
    if self.threads>1:self.reason='THREAD_LIMIT'
   else:
    self.faults+=1
    if self.faults>=3:self.reason='MONITOR_FAULT'
   if time.monotonic()-self.start>self.cap+5:self.reason=self.reason or 'TIME'
   if not self.reason:return False
   self.p.kill();_,status,ru=os.wait4(self.p.pid,0)
  self.p.returncode=os.waitstatus_to_exitcode(status);self.log.close();self.done=True;self.peak=max(self.peak,int(ru.ru_maxrss))
  reason=self.reason or ('EXIT' if self.p.returncode==0 else 'CHILD_ERROR')
  self.resource=dict(tag=self.tag,pid=self.p.pid,reason=reason,returncode=self.p.returncode,seconds=time.monotonic()-self.start,cap_seconds=self.cap,outer_cap_seconds=self.cap+5,peak_rss_bytes=self.peak,peak_threads=self.threads,successful_libproc_samples=self.samples,memory_cap_bytes=6*1024**3,reaped=True,user_seconds=ru.ru_utime,system_seconds=ru.ru_stime)
  write(self.rp,self.resource)
  o=read(self.op) if self.op.exists() and reason=='EXIT' else dict(status='CAPPED',external_reason=reason)
  self.output=o|dict(output=pin(self.op)if self.op.exists()else None,resource=pin(self.rp),wall_seconds=self.resource['seconds'])
  return True
 def stop(self):
  if not self.done:
   self.reason='OWN_TEST_STOP';self.p.kill()
   while not self.poll():time.sleep(.25)

def fullcrib(text):return [[ABC.index(c)for c in s]+[-1]*(n-12)for s,n in zip(text,L)]
