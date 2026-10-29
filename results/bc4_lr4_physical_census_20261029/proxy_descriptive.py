"""Saved proxy descriptive sample variance, not a candidate census or power test."""
import json,statistics,pathlib,hashlib
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results'); out=pathlib.Path(__file__).parent
items=[('BC4','joint_corner_encoder_20261029','DP2-S0','TB3-S0','fc4530b21bf038a5e4b09cdb6ede47f28762aa9d9430e90ce889ca92bcb98a0c'),('LR4','marathon16_20261029','DP2','TB3','cb3a37e92583b85347aa0eefdc3ad55f2c3ef3c9303a37648157e093161e496d')]
def cov(a,b):return sum((x-statistics.mean(a))*(y-statistics.mean(b)) for x,y in zip(a,b))/(len(a)-1)
result={}
for arm,folder,cand,ref,want in items:
 path=root/folder/'generated/pilot_scores.jsonl'; raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==want
 rows=[json.loads(line) for line in raw.splitlines()]; result[arm]={}
 for control in [False,True]:
  subset=[x for x in rows if x['control']==control];by={(x['id'],x['trial']):x for x in subset};assert len(by)==len(subset)
  trials=sorted(t for a,t in by if a==cand and (ref,t) in by)
  for lang in ['all','en','fi']:
   tt=[t for t in trials if lang=='all' or by[(ref,t)]['language']==lang];paired=[(by[(ref,t)],by[(cand,t)]) for t in tt];valid=[(a,b) for a,b in paired if a['E8'] is not None and b['E8'] is not None]
   de=[a['E8']-b['E8'] for a,b in valid];ds=[b['S2']-a['S2'] for a,b in valid]
   result[arm][('control' if control else 'original')+'_'+lang]={'pairs':len(paired),'complete_E8_pairs':len(valid),'mean_E8_difference':statistics.mean(de) if de else None,'median_E8_difference':statistics.median(de) if de else None,'variance_E8_difference':statistics.variance(de) if len(de)>1 else None,'variance_S2_difference_complete_pairs':statistics.variance(ds) if len(ds)>1 else None,'covariance_E8_S2_difference':cov(de,ds) if len(de)>1 else None}
(out/'PROXY_RAW.json').write_text(json.dumps({'scope':'Saved proxy scores only; E8 reference minus candidate, S2 candidate minus reference. Sample variance, n-1; no physical candidate draws.','arms':result},indent=2)+'\n');print(json.dumps(result))
