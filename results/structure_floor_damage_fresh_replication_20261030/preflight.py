"""Prepare pinned, balanced trial lists; no scientific draws or predecessor outputs."""
import hashlib,json,datetime,time
from pathlib import Path
O=Path(__file__).resolve().parent
START='2026-10-29T23:18:30+00:00'
def pin(path):
 p=Path(path); h=hashlib.sha256(); n=0
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk); n+=len(chunk)
 return {'path':str(p),'bytes':n,'sha256':h.hexdigest()}
def balanced(base,n):
 groups=[[],[]]; t=base
 while min(map(len,groups))<n//2:
  k=0 if t%9<3 else 1
  if len(groups[k])<n//2:groups[k].append(t)
  t+=1
 return [v for pair in zip(*groups) for v in pair]
def jobs(base,source,key,n,stage):
 out=[]
 for i,t in enumerate(balanced(base,n)):
  s=source-source%9+9*i+t%9
  out.append(dict(id='TB3',trial=t,source_trial=s,key_trial=key+i,m=16,level=3,c=.015673386,stage=stage))
 return out
closure=json.loads((O/'INPUT_CLOSURE.json').read_text())['files']
for item in closure:
 assert pin(item['path'])==item,item['path']
sel={'pilot':jobs(360010000,360400000,360500000,8,'pilot'),'main':jobs(360100000,360410000,360510000,64,'main')}
assert len({x['trial'] for a in sel.values() for x in a})==72
for a in sel.values():
 assert sum(x['trial']%9<3 for x in a)==len(a)//2
 assert len({x['source_trial'] for x in a})==len(a)
 assert len({x['key_trial'] for x in a})==len(a)
 assert all(x['source_trial']%9==x['trial']%9 for x in a)
(O/'SELECTORS.json').write_text(json.dumps(sel,indent=2,sort_keys=True)+'\n')
(O/'PREFLIGHT.json').write_text(json.dumps({'start_utc':START,'checkpoint_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'dependency_entries_verified':len(closure),'status':'PASS','scientific_draws':0,'source_salt':234000000,'damage_namespace':360000000,'limitation':'Selector and dependency verification are preparatory, not a completed protocol freeze.'},indent=2)+'\n')
