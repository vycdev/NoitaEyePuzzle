#!/Users/vycdev/eyeloop/venv/bin/python
import json,sys,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent; S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030')
def walk(x,p=''):
 if isinstance(x,dict):
  for k,v in x.items(): yield from walk(v,p+'.'+k)
 elif isinstance(x,list):
  yield p,x
 else: yield p,x
def main(stage):
 if stage=='pilot': seal=R/'generated/pilot_seal.json'; scores=R/'generated/pilot_scores.json'
 else: seal=R/'generated'/stage/'seal.json'; scores=R/'generated'/stage/'scores.json'
 assert seal.exists(); own=json.loads(scores.read_text()); target={(x['trial'],x['id']):x for x in own}; found={}; examples={}
 with (S/'generated/main/main_scores.jsonl').open() as f:
  for line in f:
   x=json.loads(line); key=(x.get('trial'),x.get('id'))
   if key not in target:continue
   assert key not in found; found[key]=x
 assert set(found)==set(target)
 # Collect candidate paths that match on every selected record; print keys and values for audited coverage.
 paths={p for p,v in walk(next(iter(found.values())))}
 fields=['hits','opportunities','S2','early','E8','band','low','joint']; matches={}
 for field in fields:
  possible=[]
  for p in sorted(paths):
   if all(p in dict(walk(found[k])) and dict(walk(found[k]))[p]==target[k][field] for k in target): possible.append(p)
  matches[field]=possible
 result={'records':len(found),'matching_paths':matches,'producer_schema':[(p, v if not isinstance(v,list) else {'length':len(v),'first':v[:3]}) for p,v in walk(next(iter(found.values())))]}
 if stage!='pilot':result['producer_main']=json.loads((S/'MAIN.json').read_text())
 out=R/'generated'/f'{stage}_comparison.json';out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({'records':len(found),'matches':matches,'schema':result['producer_schema']},indent=2))
if __name__=='__main__':main(sys.argv[1])
