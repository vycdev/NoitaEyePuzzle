#!/usr/bin/env python3
"""Preparation checks; no historical scores or saved H are read."""
import itertools,json,sys,time
from pathlib import Path
from physical284 import verify

def bij(a,b):
 f={};r={}
 for x,y in zip(a,b):
  if x in f and f[x]!=y or y in r and r[y]!=x:return False
  f[x]=y;r[y]=x
 return True

def windows(a,b,minlen=24,strength=3):
 ans=[]
 for i in range(len(a)):
  for j in range(len(b)):
   k=0;f={};r={}
   while i+k<len(a) and j+k<len(b):
    x,y=a[i+k],b[j+k]
    if x in f and f[x]!=y or y in r and r[y]!=x:break
    f[x]=y;r[y]=x;k+=1
   if k<minlen or k-len(f)<strength:continue
   if 4*sum(a[i+t]==b[j+t] for t in range(k))>k:continue
   if i and j and bij(a[i-1:i+k],b[j-1:j+k]):continue
   ans.append((i,j,k))
 return ans

def check():
 # Exhaust bijection via independent equality-pattern equivalence.
 for n in range(1,6):
  seq=list(itertools.product(range(3),repeat=n))
  for a in seq:
   for b in seq:
    pattern=all((a[i]==a[j])==(b[i]==b[j]) for i in range(n) for j in range(n))
    assert bij(a,b)==pattern
 a=[0,1,2]*10;b=[3,4,5]*10
 assert (0,0,30) in windows(a,b)
 assert not bij(a,b[:12]+[4]+b[13:])
 assert windows([0]*30,[0]*30)==[]
 assert windows([x+11 for x in a],[x+11 for x in b])==windows(a,b)
 return 'PASS'

if __name__=='__main__':
 t=time.monotonic(); print('fixtures',check(),'seconds',round(time.monotonic()-t,3),flush=True)
 p=Path(sys.argv[1]); seen=[]; packet=[]
 for line in p.open():
  q=json.loads(line); trial=q['trial']
  if trial not in seen:
   if len(seen)==2:continue
   seen.append(trial)
  n,g=verify(q);packet.append({'arm':q['id'],'trial':trial,'language':q['language'],'characters':n,'guards':g})
 print(json.dumps(packet),flush=True)
