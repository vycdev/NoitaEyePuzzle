#!/usr/bin/env python3
# Post-seal schema inspection and comparison; only manifest-named historic files are opened.
import json,hashlib,sys,os
from pathlib import Path
import census245 as c
import finalize245 as f

def auth(path,size,sha):
 x=f.sha(path)
 if x['bytes']!=size or x['sha256']!=sha:raise ValueError('historical pin mismatch '+str(path))
def lines(path):
 with open(path) as fp:
  for line in fp:yield json.loads(line)
def main():
 dest=Path(sys.argv[1]);rows=f.verify_output(dest);own={r['uid']:r for r in rows}
 allow=json.load(open(c.ALLOW)); result={}
 for x in allow:
  if 'post-census only' not in x['role']:continue
  p=Path(x['path']);auth(p,x['bytes'],x['sha256']); seen=set(); diffs=[]; maxerr=0; keys=None
  for z in lines(p):
   if keys is None:keys=list(z)
   uid=z.get('uid');
   if uid not in own:diffs.append({'uid':uid,'reason':'identity missing'});continue
   seen.add(uid);o=own[uid]
   # Accept scalar fields at top-level or named score/value maps, never invent missing data.
   maps=[z]+[v for k,v in z.items() if k in ('values','scalars','scores','score') and isinstance(v,dict)]
   for field in ['flatness','b','C6','S2']:
    vv=next((m[field] for m in maps if field in m),None)
    if isinstance(vv,(int,float)) and o[field] is not None:
     exact=float(c.unpack(o[field]));delta=abs(vv-exact);maxerr=max(maxerr,delta)
     if delta>1e-9:diffs.append({'uid':uid,'field':field,'historic':vv,'independent':o[field]})
  result[str(p)]={'rows':len(seen),'keys':keys,'missing':len(set(own)-seen),'max_float_difference':maxerr,'differences':diffs}
 # Record authenticated 227 manifest and validation; data file discovery is restricted to named pins.
 base=c.BASE/'exact_rational_scalar_census_20261029'
 manifest=json.load(open(base/'GENERATED_MANIFEST.json')); validation=json.load(open(base/'VALIDATION.json'))
 result['step227_manifest']=manifest;result['step227_validation']=validation
 c.dump(dest/'HISTORICAL_RECONCILIATION.json',result)
 print('history inspected',[(k,v.get('rows')) for k,v in result.items() if isinstance(v,dict) and 'rows' in v])
if __name__=='__main__':main()
