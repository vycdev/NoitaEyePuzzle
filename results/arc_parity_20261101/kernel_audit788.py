print('788_KERNEL_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
import ctypes as C
MASK=(1<<64)-1
class Split:
 def __init__(self,s):self.s=s
 def next(self):
  self.s=(self.s+0x9e3779b97f4a7c15)&MASK;z=self.s;z=((z^(z>>30))*0xbf58476d1ce4e5b9)&MASK;z=((z^(z>>27))*0x94d049bb133111eb)&MASK;return(z^(z>>31))&MASK
def python(k,seed):
 A=len(k['read']);delay=k['d'];r=Split(seed);out=[]
 for spacing in [1,2,4,8]:
  d1=list(range(83));d2=d1[:];q1=[-1]*delay;q2=q1[:];rows=[]
  def tick(a,b):
   nonlocal d1,d2,q1,q2
   old1=q1[0]if delay else a;old2=q2[0]if delay else b;u=k['S']if old1<0 else k['actions'][old1];v=k['S']if old2<0 else k['actions'][old2];d1=[d1[p]for p in u];d2=[d2[p]for p in v]
   if delay:q1=q1[1:]+[a];q2=q2[1:]+[b]
  def measure():
   nonlocal d1,d2,q1,q2
   m=sum(a!=b for a,b in zip(d1,d2));s1=sum(a+1 for a in q1 if a>=0);s2=sum(a+1 for a in q2 if a>=0);tie=sum(d1[k['read'][(a+s1)%A]]==d2[k['read'][(a+s2)%A]]for a in range(A))/A;saved=d1[:],d2[:],q1[:],q2[:]
   for _ in range(delay):a=r.next()%A;tick(a,a)
   mt=sum(a!=b for a,b in zip(d1,d2));tt=sum(d1[k['read'][a]]==d2[k['read'][a]]for a in range(A))/A;d1,d2,q1,q2=saved;return[m,tie,mt,tt]
  rows.append(measure())
  for d in range(1,33):
   a=r.next()%A;b=(a+1+r.next()%(A-1))%A;tick(a,b)
   for _ in range(1,spacing):a=r.next()%A;tick(a,a)
   rows.append(measure())
  out.append(rows)
 return np.array(out)
def run():
 checkpoint('kernel_audit_before');kk={q['trial']:q for q in map(json.loads,(G/'moved/keys/keys.jsonl').open())};lib=C.CDLL(str(G/'moved788.dylib'));fn=lib.moved788;fn.argtypes=[C.c_int]*2+[C.c_void_p]*3+[C.c_uint64,C.c_int,C.c_void_p];fn.restype=C.c_int;cases=[]
 for i in range(4):
  for a in ['I_ARC','I_SCAT','I_SB3L','K0_F1L']:
   k=makekey(a,kk[788040000+i]['keys'],788040000+i);seed=788400000+i;v=np.zeros((4,33,4));arr=[np.array(k[f],np.int32)for f in ['read','S','actions']];assert fn(len(k['read']),k['d'],*[q.ctypes.data for q in arr],seed,1,v.ctypes.data)==0;slow=python(k,seed);assert np.array_equal(v,slow),(a,i,np.max(abs(v-slow)));cases.append(dict(id=a,key_index=i,exact_equal=True))
 write(D/'MOVED_KERNEL_AUDIT.json',dict(cases=cases,all_numeric_cells=16*4*33*4,independent_python=True,exact_equal=True,weight=0,late_descriptive=True));checkpoint('kernel_audit_complete')
if __name__=='__main__':run()
