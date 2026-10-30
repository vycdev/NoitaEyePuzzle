#!/usr/bin/env python3
import json, itertools, collections, math, hashlib, datetime, time
from pathlib import Path
P=Path('results/cg8_independent_redteam_20261029')
def key(n,a):
 s=list(range(n))
 for i in range(a): s[i],s[i+a]=s[i+a],s[i]
 acts=[]
 for x in range(a):
  p=s.copy()
  if x%4==3: p[0],p[a]=p[a],p[0]
  acts.append(tuple(p))
 return tuple(acts)
def step(d,act,x): return d[x],tuple(d[i] for i in act[x])
def dp(n,a,pattern,forced):
 acts=key(n,a); start=tuple(range(n)); states={(start,start):1}; den=1; peak=1
 for wanted,unequal in zip(pattern,forced):
  choices=[(x,y) for x in range(a) for y in range(a) if (x!=y)==unequal]; den*=len(choices); nxt=collections.defaultdict(int)
  for (d,e),count in states.items():
   for x,y in choices:
    c,u=step(d,acts,x); f,v=step(e,acts,y)
    if wanted is None or (c==f)==wanted: nxt[(u,v)]+=count
  states=nxt; peak=max(peak,len(states))
 num=sum(states.values()); q=math.gcd(num,den)
 return dict(numerator=str(num),denominator=str(den),fraction=f'{num//q}/{den//q}',peak=peak)
def brute(n,a,pattern,forced):
 acts=key(n,a); choices=[[(x,y) for x in range(a) for y in range(a) if (x!=y)==u] for u in forced]; count=0; total=0
 for path in itertools.product(*choices):
  d=e=tuple(range(n)); ok=True
  for (x,y),wanted in zip(path,pattern):
   c=d.index(x); f=e.index(y)
   invx=[0]*n; invy=[0]*n
   for i,j in enumerate(acts[x]): invx[j]=i
   for i,j in enumerate(acts[y]): invy[j]=i
   d=tuple(invx[p] for p in d); e=tuple(invy[p] for p in e)
   ok &= wanted is None or (c==f)==wanted
  total+=1; count+=ok
 return count,total
def check_guard(n,a):
 acts=key(n,a)
 # An emitted card starts at reader x. After its own update, no reader maps to x.
 return all(x not in [acts[x][r] for r in range(a)] for x in range(a))
def main():
 mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 run=[None]*4+[True]*13
 small=[True,True,False,True,False,True,True,True]
 res=[]
 for n,a in [(6,2),(7,3),(9,4)]:
  m=dp(n,a,mask,[not x for x in mask]); r=dp(n,a,run,[True]*4+[False]*13)
  res.append(dict(N=n,A=a,actions=key(n,a),mask=m,run=r,guard_inactive=check_guard(n,a)))
 b=brute(6,2,small,[not x for x in small]); d=dp(6,2,small,[not x for x in small]); assert b==(int(d['numerator']),int(d['denominator']))==(256,256)
 assert all(x['guard_inactive'] for x in res)
 (P/'generated/toy_results.json').write_text(json.dumps(dict(cells=res,small_brute=b,small_dp=d),indent=2)+'\n')
 print(json.dumps(res))
if __name__=='__main__':main()
