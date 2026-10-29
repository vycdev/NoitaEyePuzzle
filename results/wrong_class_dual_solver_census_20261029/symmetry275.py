#!/usr/bin/env python3
import itertools,json
from model235 import HERE,actions,key_with_pairs,replay,canonical
out=[]
for n in (3,4,5):
 k={'n':n,'a':2,'deck':list(range(n)),'S':list(range(1,n))+[0],'read':[0,1]};d=[actions(n,k['S'],k['read'],i) for i in range(2)];groups={}
 for a,b in itertools.product(*d):
  key=key_with_pairs(k,[a[1],b[1]])
  for flat in itertools.product(range(2),repeat=4):
   rows=[list(flat[:2]),list(flat[2:])];ct=tuple(map(tuple,replay(key,rows)));x=groups.setdefault(ct,[set(),set()]);x[0].add(canonical(rows))
   if flat[0]==0:x[1].add(canonical(rows))
 removed=sum(len(a-b) for a,b in groups.values());out.append({'n':n,'observations':len(groups),'classes_without':sum(len(a) for a,b in groups.values()),'classes_with_first_label_zero':sum(len(b) for a,b in groups.values()),'classes_removed':removed})
 assert removed>0
(HERE/'SYMMETRY275.json').write_text(json.dumps({'method':'exhaust all legal action products and all two-body length-two texts; compare classes projected by first physical label zero','results':out},indent=2)+'\n')
