#!/usr/bin/env python3
"""Path-only962 host for pushed957 B2/frozen946; no Eye loader or network."""
import os,sys,json,shutil,hashlib,argparse,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_longrun_962_20261103'
def offline():
 import socket,urllib.request,builtins
 oldsocket=socket.socket;oldopen=builtins.open;oldpath=Path.open
 forbidden=ROOT/'results/a27_speed_20261102/generated'
 def deny(*a,**k):raise RuntimeError('962_OFFLINE_NETWORK_FORBIDDEN')
 class Socket(oldsocket):
  def connect(self,address):
   if self.family in (socket.AF_INET,socket.AF_INET6):deny()
   return oldsocket.connect(self,address)
  def connect_ex(self,address):
   if self.family in (socket.AF_INET,socket.AF_INET6):deny()
   return oldsocket.connect_ex(self,address)
 socket.socket=Socket;socket.create_connection=deny;socket.getaddrinfo=deny;urllib.request.urlopen=deny
 def op(path,*a,**k):
  if isinstance(path,(str,bytes,os.PathLike)):assert not Path(os.fsdecode(path)).resolve().is_relative_to(forbidden.resolve()),'HISTORICAL_GENERATED_CACHE_FORBIDDEN'
  return oldopen(path,*a,**k)
 def pop(path,*a,**k):
  assert not path.resolve().is_relative_to(forbidden.resolve()),'HISTORICAL_GENERATED_CACHE_FORBIDDEN'
  return oldpath(path,*a,**k)
 builtins.open=op;Path.open=pop

def bind(base=None):
 if base is not None:os.environ['JLR962_B2_ROOT']=str(base)
 offline()
 import jlr962_b2common as common
 sys.modules['a27_speed946_common']=common
 import jlr962_b2v3collect as adapter
 sys.modules['a27_speed946_v3collect']=adapter
 return common

def bootstrap(base):
 base=Path(base).resolve();assert base.is_relative_to((R/'generated').resolve())
 draft=json.loads((R/'STAGE_G_REQUEST_SOURCE.json').read_text())
 for row in draft['books']:
  src=R/'generated/B2_CACHE'/row['name'];dst=base/'books'/row['name'];assert hashlib.sha256(src.read_bytes()).hexdigest()==row['sha256'];dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():shutil.copyfile(src,dst)
  assert hashlib.sha256(dst.read_bytes()).hexdigest()==row['sha256']
 c=bind(base)
 from a27_speed946_runtime import ensure
 ensure(c.read(c.R/'GATE_CONFIG_B2.json'))
 return c

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',default=str(R/'generated/B2_SLOT'));p.add_argument('--mode',choices=['all','prepare','run','collect'],default='all');p.add_argument('--resume',action='store_true');p.add_argument('--workers',type=int,choices=[1,2],default=2);p.add_argument('--stop-after',type=float,default=0);a=p.parse_args();base=Path(a.root).resolve();bootstrap(base)
 workers=min(a.workers,int(os.environ.get('LONGJOB_WORKERS','2')));assert workers in (1,2)
 sys.argv=['a27_speed946_longjob.py','--rule','B2','--mode',a.mode,'--workers',str(workers),'--stop-after',str(a.stop_after)]+(['--resume']if a.resume else[])
 mirror=base.name=='B2_SLOT';done=threading.Event();host_results=R
 def progress():
  q=base/'gate_B2/PROGRESS.json';dest=host_results/'generated/PROGRESS.json'
  while not done.is_set():
   if q.exists():
    try:obj=json.loads(q.read_text());obj.update(job='957_B2_FROZEN_GATE',owner_step=962);tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2)+'\n');tmp.replace(dest)
    except (ValueError,FileNotFoundError):pass
   done.wait(30)
 if mirror:threading.Thread(target=progress,daemon=True).start()
 try:
  source=ROOT/'scripts/a27_speed946_longjob.py';exec(compile(source.read_bytes(),str(source),'exec'),globals())
 finally:
  done.set()
  if mirror:
   result=base/'gate_B2/RESULT.json'
   if result.exists():shutil.copyfile(result,host_results/'generated/RESULT.json')
if __name__=='__main__':main()
elif __name__=='__mp_main__':
 bind();source=ROOT/'scripts/a27_speed946_longjob.py';exec(compile(source.read_bytes(),str(source),'exec'),globals())
