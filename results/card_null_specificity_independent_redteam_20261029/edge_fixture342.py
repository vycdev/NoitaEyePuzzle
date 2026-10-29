"""Construct physically encoded legal-key test carriers for return edge states."""
import random,copy
from validator342 import LENGTHS,PREFIX,ARMS

def make(key,mode):
 matrix=[[0]*9 for _ in range(9)];z=iter(PREFIX)
 for i in range(9):
  for j in range(i+1,9):matrix[i][j]=matrix[j][i]=next(z)
 n=len(key['deck']);R=key['read'];spare=next(i for i in range(n) if i not in R)
 inverse=[]
 for p in key['actions']:
  v=[0]*n
  for j,x in enumerate(p):v[x]=j
  inverse.append(v)
 for attempt in range(10000):
  r=random.Random(342000000+attempt);S=[];P=[];failed=False
  for i,L in enumerate(LENGTHS):
   loc=[0]*n
   for j,x in enumerate(key['deck']):loc[x]=j
   last=-1;ct=[];pt=[]
   for t in range(L):
    p=loc.copy()
    if last>=0 and p[last] in R:
     other=p.index(spare);p[last],p[other]=spare,p[last]
    options=[(a,p.index(site)) for a,site in enumerate(R) if p.index(site)!=last]
    required={S[j][t] for j in range(i) if t<matrix[i][j]}
    if mode=='infinite' and i==1 and t in (25,29):required.add(S[0][t])
    forbidden={S[j][t] for j in range(i) if t>=matrix[i][j] and t<len(S[j]) and not(mode=='infinite' and i==1 and j==0 and t in (25,29))}
    options=[(a,c) for a,c in options if (not required or (len(required)==1 and c in required)) and c not in forbidden]
    if not options:failed=True;break
    a,c=r.choice(options);pt.append(a);ct.append(c);last=c;loc=[inverse[a][x] for x in loc]
   if failed:break
   S.append(ct);P.append(pt)
  if not failed:return S,P,attempt+1
 raise RuntimeError('physical edge fixture search exhausted')
