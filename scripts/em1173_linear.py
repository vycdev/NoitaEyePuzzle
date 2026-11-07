"""Exact Z83 crib equations; legal injective naming completions."""
from em1173_common import *
import numpy as np

def equations(spec):
 rows=[];ct=spec['ciphertext'];crib=spec.get('crib',[[] for _ in ct]);nv=110
 for j,cr in enumerate(crib):
  for t,a in enumerate(cr):
   if a is None:continue
   if t==0:
    z=[0]*(nv+1);z[27+ct[j][0]]=1;z[-1]=a;rows.append(z)
   elif cr[t-1] is not None:
    z=[0]*(nv+1);z[27+ct[j][t]]+=1;z[27+ct[j][t-1]]-=1;z[cr[t-1]]-=1;z[-1]=a;rows.append([v%83 for v in z])
 return rows

def rref(rows,nv=110):
 m=np.array(rows,dtype=np.int64).reshape((-1,nv+1));rank=0;piv=[]
 for c in range(nv):
  nz=np.flatnonzero(m[rank:,c]%83)
  if not len(nz):continue
  k=rank+int(nz[0]);m[[rank,k]]=m[[k,rank]];m[rank]=m[rank]*pow(int(m[rank,c]),-1,83)%83
  for k in range(len(m)):
   if k!=rank and m[k,c]:m[k]=(m[k]-m[k,c]*m[rank])%83
  piv.append(c);rank+=1
  if rank==len(m):break
 assert not any(not any(row[:-1]) and row[-1] for row in m)
 return m[:rank].tolist(),piv
