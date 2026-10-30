#!/usr/bin/env python3
import itertools,json,pathlib,runpy
R=pathlib.Path(__file__).resolve().parent
m=runpy.run_path(str(R/'audit.py'));key=m['key'];go=m['go']
def inverse(n,A,u,arm,seq):
 loc=list(range(n));h=[];last=None;out=[]
 for a in seq:
  s=sum(h);r=(s-a)%A if 1<=arm<=3 else a
  f=loc.index(r)
  if 1<=arm<=3 and f==last:f=loc.index(A)
  action=(a+s)%A if arm>=4 else a
  p=u[action][arm-1 if 1<=arm<=3 else 2][:]
  if arm>=4 and a in p[:A]:
   e=next(z for z in range(n) if z not in p[:A]);p=[e if z==a else a if z==e else z for z in p]
  inv=[0]*n
  for i,z in enumerate(p):inv[z]=i
  loc=[inv[z] for z in loc];out.append(f);last=f
  if arm:h=(h+[a])[-(3 if arm<=3 or arm==5 else 2):]
 return out
out=[]
for n,A in itertools.product((6,7),(2,3)):
 chosen=None
 for q in range(n):
  for b in itertools.product(range(4),repeat=A):
   u=key(n,A,q,b)
   if all(u[a][2][r]!=a for a in range(A) for r in range(A)):chosen=(q,b,u);break
  if chosen:break
 q,b,u=chosen;word=tuple(i%A for i in range(8))
 for arm in range(6):
  streams=[]
  for fork in (0,1):
   seq=(fork,)+word;d=go(n,A,u,arm,seq);i=inverse(n,A,u,arm,seq);assert d==i;streams.append(d)
  out.append({'N':n,'A':A,'arm':arm,'q':q,'b':b,'word':word,'streams_with_fork':streams})
assert len(out)==24
(R/'WITNESSES.json').write_text(json.dumps(out,indent=2)+'\n')
print('24 replayable cell witnesses, independent Python deck/inverse agreement')
