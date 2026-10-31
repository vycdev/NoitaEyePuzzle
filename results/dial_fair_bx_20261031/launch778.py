print('778_OUTER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,subprocess,time,hashlib,json
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
# A meaningful startup digest self-test occupies >=1 own CPU second; the outer
# then sleeps on its own children, so an idle supervisor is not a startup stall.
t=time.process_time();h=b'778 bootstrap digest replay'
while time.process_time()-t<1.05:h=hashlib.sha256(h).digest()
children=[]
for slot in range(2):
 log=(G/f'worker{slot}.log').open('ab',buffering=0)
 p=subprocess.Popen([str(G/'watch778'),f'worker{slot}','0',str(D/'worker778.py'),str(slot)],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT);p.stdin.close();children.append((p,log))
for p,log in children:
 rc=p.wait();log.close();print(json.dumps(dict(event='WORKER_EXIT',pid=p.pid,exit=rc)),flush=True)
