#!/usr/bin/env python3
import itertools,json,time
import precheck,rebuild
start=time.monotonic()
rows=[]
for name,idx,ident in precheck.SPEC:
 with open(precheck.P['pins'][idx]['path']) as f:
  records=[x for x in map(json.loads,f) if x['id']==ident and not x.get('control',False)][:2]
 for record in records:
  S=record['S']; cut=rebuild.cuts(S); hits=0
  for i,j in itertools.combinations(range(len(S)),2):
   a=rebuild.scan(S[i],S[j],cut[i],cut[j]); b=rebuild.direct(S[i],S[j],cut[i],cut[j]); assert a==b,(name,record['trial'],i,j)
   hits+=len(a)
  rows.append({'cohort':name,'trial':record['trial'],'hits':hits,'seconds':time.monotonic()-start})
print(json.dumps({'rows':rows,'elapsed_seconds':time.monotonic()-start},indent=2))
