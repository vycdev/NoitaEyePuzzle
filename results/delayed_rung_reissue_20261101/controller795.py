"""Serial handle-based launcher. On interruption collect before returning."""
print('795_CONTROLLER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common795 import *
import subprocess,signal,resource
active=None;stopped=False
def interrupt(sig,frame):
 global stopped
 stopped=True
 if active is not None:active.send_signal(sig)
signal.signal(signal.SIGTERM,interrupt);signal.signal(signal.SIGINT,interrupt);signal.signal(signal.SIGHUP,interrupt)
def run(tag,script,args=(),wall=600,relaunch=2,expected=(0,)):
 global active
 assert active is None and not stopped
 env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 cmd=[str(G/'watch795'),tag,str(wall),str(relaunch),str(D/script),*map(str,args)]
 t=time.monotonic();active=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True)
 pid=active.pid
 try:
  # communicate waits without spinning; native watcher streams to its own log.
  out,_=active.communicate()
  rc=active.returncode
 finally:
  if active.poll() is None:active.terminate();active.wait()
  active=None
 receipts=[]
 for attempt in range(relaunch+1):
  path=G/f'{tag}_{attempt}.watch.json'
  if path.exists():receipts.append(json.loads(path.read_text()))
 row=dict(tag=tag,watcher_pid=pid,watcher_collected=True,returncode=rc,wall=time.monotonic()-t,receipts=receipts,stdout_tail=out[-1800:])
 with (D/'COLLECTION.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print('795_COLLECTED',tag,rc,round(row['wall'],3),flush=True)
 assert receipts and all(x['collected'] for x in receipts)
 assert all(x['startup_stall'] for x in receipts[:-1]) and len(receipts)<=3
 if stopped:raise KeyboardInterrupt('own tree collected after controller interruption')
 if expected is not None:assert rc in expected,(tag,rc,out[-2000:])
 return row
def runtime_controls():
 clock('stage1_runtime_before');results=[]
 results.append(run('control_normal','lifecycle795.py',['normal'],wall=120,relaunch=0))
 results.append(run('control_error','lifecycle795.py',['error'],wall=120,relaunch=0,expected=(1,)))
 results.append(run('control_units','lifecycle795.py',['units'],wall=120,relaunch=0))
 results.append(run('control_expiry','lifecycle795.py',['expiry'],wall=120,relaunch=0,expected=(155,)))
 results.append(run('control_interrupt','lifecycle795.py',['tree'],wall=120,relaunch=0))
 for mode in ['tree','child','grandchild']:assert read('generated/collected_'+mode+'.json')['descendants_collected']
 tr=read('generated/collected_tree.json');ch=read('generated/collected_child.json');gc=read('generated/collected_grandchild.json');assert tr['child_pid']==ch['pid'] and ch['child_pid']==gc['pid'] and tr['child_returncode']==ch['child_returncode']==0
 assert results[-1]['receipts'][0]['forwarded_signal']==signal.SIGTERM
 results.append(run('control_stall','lifecycle795.py',['stall'],wall=110,relaunch=0,expected=(95,)))
 assert results[-1]['receipts'][0]['startup_stall'] and results[-1]['receipts'][0]['sampled_cpu_seconds']<1
 assert results[3]['receipts'][0]['cpu_seconds']>=.39
 save('RUNTIME_CONTROLS.json',dict(pass_=True,tests=results,tree=tr,child=ch,grandchild=gc,clock=clock('stage1_runtime_checkpoint'),no_process_lookup=True,no_uncollected_descendants=True))
if __name__=='__main__':
 if sys.argv[1]=='runtime':runtime_controls()
 else:raise ValueError(sys.argv[1])
