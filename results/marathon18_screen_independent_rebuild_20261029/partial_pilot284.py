#!/usr/bin/env python3
"""Non-authoritative preparation diagnostic, not the required production pilot."""
import json,sys,time
from lag284 import stats
from prep284 import windows
from physical284 import verify

seen=[]; out=[]; start=time.monotonic()
with open(sys.argv[1]) as f:
 for line in f:
  q=json.loads(line); t=q['trial']
  if t not in seen:
   if len(seen)==2: continue
   seen.append(t)
  S=q['S']; cuts=[]
  for j,b in enumerate(S):
   best=0
   for a in S[:j]:
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
    best=max(best,i)
   cuts.append(best)
  passages=[]
  for i in range(9):
   for j in range(i+1,9):
    for x,y,n in windows(S[i][cuts[i]:],S[j][cuts[j]:]):passages.append([i,j,x+cuts[i],y+cuts[j],n])
  n,g=verify(q); out.append({'id':q['id'],'trial':t,'language':q['language'],'characters':n,'guards':g,'lag':stats(S),'passages':passages})
  print(q['id'],t,'passages',len(passages),'elapsed',round(time.monotonic()-start,2),file=sys.stderr,flush=True)
print(json.dumps({'status':'PREPARATION_ONLY_UNVALIDATED','packets':out},sort_keys=True))
