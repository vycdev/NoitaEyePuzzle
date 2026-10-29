#!/usr/bin/env python3
"""Post-seal legal action, framing and common-identity audit."""
import json,sys,itertools
from collections import Counter
from pathlib import Path
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
counts=Counter();rows=[json.loads(x) for x in open(sys.argv[1])]; assert len(rows)==80
for q in rows:
 k=q['key'];F=set(k['regionF']);N=set(k['regionN']);read=set(k['read']); assert len(F)==41 and len(N)==42 and F.isdisjoint(N) and F|N==set(range(83)) and read<=F
 assert sorted(k['S'])==list(range(83)) and len(k['read'])==len(read)
 pairs=k['core_pairs'] if q['id']=='RA12' else k['pairs'];assert len(pairs)==len(k['actions'])
 for a,ps in enumerate(pairs):
  assert len(ps)==(8 if q['id']=='RA12' else 16); T=list(range(83))
  for x,y in ps:assert x in F|N and y in F|N and x!=y;T[x],T[y]=T[y],T[x]
  assert [k['S'][x] for x in T]==k['actions'][a]
  assert all(k['actions'][a][x]!=k['read'][a] for x in read)
 if q['id']=='FA16':assert all(1<=v<=82 for v in k['alpha']) and all(0<=v<=82 for v in k['beta'])
 for name in ('pt','S'):
  S=q[name];observed=[]
  for a,b in itertools.combinations(S,2):
   d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   observed.append(d)
  assert tuple(observed)==PREFIX
 counts[q['id']]+=1
print(json.dumps({'status':'PASS','packets':len(rows),'body_lengths':9,'prefix_pairs_per_packet':36,'actions_checked':sum(len(q['key']['actions']) for q in rows),'arms':counts}))
