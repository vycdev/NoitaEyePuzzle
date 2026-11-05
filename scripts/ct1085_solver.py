from ct1085_models import *
def packet(ct,m,n=83,A=27,switch=49):
 T=[[(s+a+1)%n for a in range(A)]for s in range(n)]
 return '\n'.join(' '.join(map(str,row))for row in T)+'\n'+str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'+str(switch)+'\n'+'\n'.join(' '.join(map(str,chart(m,b,n)))for b in range(len(ct)))+'\n'
def solve(m,ct,label,n=83,A=27,cap=120,switch=49):
 clock('before_call',model=m,label=label,cap=cap);ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json';ip.write_text(packet(ct,m,n,A,switch));tick=time.monotonic()
 try:
  with op.open('w')as f:p=subprocess.run([str(G/'graph'),m,'free',str(cap),'65536',str(n),str(A)],input=ip.read_text(),text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+10)
  assert p.returncode==0,p.stderr;obj=read(op)
 except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',witnesses=[]);write(op,obj)
 call=dict(model=m,label=label,n=n,A=A,switch=switch,cap=cap,status=obj['status'],witnesses=len(obj['witnesses']),seconds=time.monotonic()-tick,input=pin(ip),output=pin(op),binary=pin(G/'graph'))
 with(G/'calls1085.jsonl').open('a')as f:f.write(canon(call)+'\n')
 print('CALL',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),flush=True);return obj,call
_LP=None
def score(w):
 global _LP
 if _LP is None:
  import numpy as np
  _LP=np.memmap(ROOT/read(OLD/'SELECTOR1076.json')['table']['path'],dtype='<f8',mode='r')
 offsets=[0]+[sum(27**k for k in range(1,n))for n in range(1,6)];z=0.
 for row in w['text']:
  for t in range(len(row)):
   n=min(t+1,5);v=0
   for a in row[t-n+1:t+1]:v=27*v+a
   z+=float(_LP[offsets[n]+v])
 return z

def select(obj):
 if obj['status']!='COMPLETE'or not obj['witnesses']:return None,None
 return min(((w,score(w))for w in obj['witnesses']),key=lambda z:(-z[1],z[0]['text'],z[0]['key'],z[0]['naming']))
