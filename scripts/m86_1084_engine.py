from m86_1084_models import *
def packet(ct,T):return '\n'.join(' '.join(map(str,row))for row in T)+'\n'+str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
def solve(m,ct,label,n=83,A=27,cap=120,T=None):
 clock('before_call',model=m,label=label,cap=cap);T=table(m,n,A)if T is None else T;ip=G/'inputs'/f'{label}.txt';op=G/'outputs'/f'{label}.json';ip.write_text(packet(ct,T));tick=time.monotonic()
 try:
  with op.open('w')as f:p=subprocess.run([str(G/'graph'),m,'free',str(cap),'65536',str(n),str(A)],input=ip.read_text(),text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+10)
  assert p.returncode==0,p.stderr;obj=read(op)
 except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',witnesses=[]);write(op,obj)
 call=dict(model=m,label=label,n=n,A=A,cap=cap,status=obj['status'],witnesses=len(obj['witnesses']),seconds=time.monotonic()-tick,input=pin(ip),output=pin(op),binary=pin(G/'graph'))
 with(G/'calls1084.jsonl').open('a')as f:f.write(canon(call)+'\n')
 print('CALL',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),flush=True);return obj,call
_LP=None
def score(w):
 global _LP
 if _LP is None:
  import numpy as np
  path=ROOT/read(OLD/'SELECTOR1076.json')['table']['path'];_LP=np.memmap(path,dtype='<f8',mode='r')
 z=0.0;offsets=[0]+[sum(27**k for k in range(1,n))for n in range(1,6)]
 for row in w['text']:
  for t,a in enumerate(row):
   n=min(t+1,5);v=0
   for b in row[t-n+1:t+1]:v=27*v+b
   z+=float(_LP[offsets[n]+v])
 return z
def select(obj):
 if obj['status']!='COMPLETE'or not obj['witnesses']:return None,None
 values=[(score(w),w)for w in obj['witnesses']];s,w=min(values,key=lambda z:(-z[0],z[1]['text'],z[1]['key'],z[1]['naming']));return w,s
