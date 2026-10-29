#!/usr/bin/env python3
import json,hashlib,collections,datetime
from pathlib import Path
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
OUT=Path(__file__).resolve().parent
inputs=json.loads((BASE/'INPUTS.json').read_text()); splits=json.loads((BASE/'SPLITS.json').read_text())
cohorts=set(inputs['counts']); pins=[]
for item in [inputs['cache'],inputs['canonical'],*inputs['sources']]:
 p=Path(item['path']); h=hashlib.sha256(); n=0
 if p.exists():
  with p.open('rb') as f:
   for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk);n+=len(chunk)
 pins.append({'path':str(p),'size':n,'sha256':h.hexdigest(),'matches':n==item['bytes'] and h.hexdigest()==item['sha256']})
assert all(x['matches'] for x in pins)
def load(path):
 out={}
 with open(path) as f:
  for line in f:
   x=json.loads(line)
   if x.get('cohort') not in cohorts: continue
   ident=(x['cohort'],x['trial']); assert ident not in out;out[ident]=x
 return out
cache=load(inputs['cache']['path']); canonical=load(inputs['canonical']['path'])
cache_only=dict(collections.Counter(k[0] for k in set(cache)-set(canonical))); canonical_only=dict(collections.Counter(k[0] for k in set(canonical)-set(cache)))
cols=('b','S2','C6','E8','lag_counts','opportunities','bin_opportunities','counts','language','book')
diffs=[(k,c) for k in cache.keys() & canonical.keys() for c in cols if cache[k].get(c)!=canonical[k].get(c)]
counts=collections.Counter(k[0] for k in cache)
assert dict(counts)==inputs['counts'] and not diffs
uids={x['uid'] for x in cache.values() if x.get('uid')}
for name,arr in splits.items(): assert len(arr)==256 and len(set(arr))==256 and set(arr)<=uids
assert not (set(splits['train'])&set(splits['calibration']) or set(splits['train'])&set(splits['query']) or set(splits['calibration'])&set(splits['query']))
summary={}
for c in sorted(cohorts):
 rows=[x for (co,t),x in cache.items() if co==c]
 summary[c]={'n':len(rows),'language':dict(collections.Counter(str(x.get('language')) for x in rows)),'books':dict(collections.Counter(str(x.get('book')) for x in rows))}
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':pins,'split_sha256':hashlib.sha256((BASE/'SPLITS.json').read_bytes()).hexdigest(),'split_sizes':{k:len(v) for k,v in splits.items()},'canonical_cache_coordinate_and_sufficient_count_differences':len(diffs),'cache_only':cache_only,'canonical_only':canonical_only,'cohorts':summary,'caution':'Matching historical cache and canonical records is not an independent ciphertext recount or source/key integrity verification.'}
(OUT/'AUTHENTICATION.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(json.dumps({'pins':len(pins),'selected_rows':len(cache),'differences':len(diffs),'split_sizes':receipt['split_sizes'],'cohorts':summary},indent=2))
