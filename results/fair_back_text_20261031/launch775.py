print('775_OUTER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import subprocess,pathlib,sys,time,json,os
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
children=[]
for slot in ([int(x)for x in sys.argv[1:]]if len(sys.argv)>1 else range(2)):
 log=(G/f'worker{slot}.log').open('ab',buffering=0)
 p=subprocess.Popen([str(G/'watch775'),f'worker{slot}','0',str(D/'worker775.py'),str(slot)],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
 p.stdin.close();children.append((p,log))
for p,log in children:
 rc=p.wait();log.close();print(json.dumps(dict(event='WORKER_EXIT',pid=p.pid,exit=rc)),flush=True)
