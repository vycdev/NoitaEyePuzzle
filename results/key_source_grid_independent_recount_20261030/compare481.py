#!/usr/bin/env python3
"""Post-seal producer receipt inventory and comparison; never run before SEAL."""
import hashlib,json,pathlib
P=pathlib.Path(__file__).resolve().parent
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/key_source_two_lever_corner_20261030')
f=P/'generated/measurements.json'; raw=f.read_bytes(); seal=json.loads((P/'SEAL_481.json').read_text()); assert hashlib.sha256(raw).hexdigest()==seal['sha256']
x=json.loads(raw)
def numbers(v):
 if isinstance(v,dict):
  for a in v.values(): yield from numbers(a)
 elif isinstance(v,list):
  for a in v: yield from numbers(a)
 elif isinstance(v,(int,float)) and not isinstance(v,bool): yield float(v)
files=['COARSE.json','COARSE_MAP.csv','CALIBRATION_S2_ONLY.json','PILOT_CONTROL.json','PILOT_FINALIZED.json','VERDICT.json']
result={}
for filename in files:
 b=(B/filename).read_bytes(); result[filename]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 if filename.endswith('.json'):
  v=json.loads(b); result[filename]['numeric_values']=list(numbers(v)); result[filename]['structure']=list(v) if isinstance(v,dict) else ['list',len(v)]
(P/'generated/producer_inventory.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print('producer receipt inventory written after verified seal')
