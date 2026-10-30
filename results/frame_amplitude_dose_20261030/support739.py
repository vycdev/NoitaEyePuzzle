"""Exact rational finite-context gap expectation for a structured legal key."""
from common739 import *
import numpy as np
from fractions import Fraction

def expectation(U,A,exact=False):
 n=83;back=np.argsort(U,axis=2);dtp=object if exact else float
 def one(reset):
  v=np.zeros((A,n),dtype=dtp)
  for h in range(A):
   if reset and h:continue
   for a in range(A):v[a,back[h,a,a]]+=1
  counts=[]
  for g in range(1,13):
   counts.append(sum(v[:,:A].flat))
   if g<12:
    w=np.zeros((A,n),dtype=dtp)
    for h in range(A):
     for a in range(A):w[a,back[h,a]]+=v[h]
    v=w
  den=A if reset else A*A
  return [Fraction(int(x),den*A**(g+1)) if exact else x/(den*A**(g+1)) for g,x in enumerate(counts)]
 # g1 denominator initial h/a choices times final letter; each additional propagation adds one A.
 reset=one(True);steady=one(False);L=load(D/'DIAL.json')['lengths'];cnt=[sum(reset[g-1]+max(0,n-g-1)*steady[g-1] for n in L) for g in range(2,13)]
 O=sum(cnt[1::2]);V=sum(cnt[::2]);return dict(expected_counts=[float(x) for x in cnt],Omega=float(O/(O+V)),**(dict(expected_counts_exact=[str(x) for x in cnt],Omega_exact=str(O/(O+V))) if exact else {}))

if __name__=='__main__':
 clock('stage1_support_continuation_before');out=[]
 for A in [27,30]:
  I=np.arange(83);K=(A-1-I)%83;C=(I+32)%83;U=np.array([[C[K] if h>a else C for a in range(A)] for h in range(A)])
  z=expectation(U,A);out.append(dict(law='DESCENT_SHUTTER',A=A,key='every descent table is the cage reflection x->A-1-x',**z))
 save('SUPPORT_PROBES.json',dict(status='REPORT_ONLY',rows=out,claim='A deterministic structured legal key; finite-context transfer, not natural source or fitted key. Does not classify all support.',exact_arithmetic=False))
 clock('stage1_support_continuation_checkpoint');print(out)
