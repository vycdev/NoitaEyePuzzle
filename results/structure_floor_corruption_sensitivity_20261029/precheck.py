import json,hashlib,datetime,sys
from pathlib import Path
O=Path(__file__).resolve().parent
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029')
def pin(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def verify(record):
 p=pin(record['path']);return p['bytes']==record['bytes'] and p['sha256']==record['sha256']
closure=json.loads((src/'INPUT_CLOSURE.json').read_text()); seal=json.loads((src/'CLOSED_OUTPUT_SEAL_V2.json').read_text()); pipeline=json.loads((src/'PIPELINE_SEAL_V2.json').read_text())
checks=[(x['path'],verify(x)) for x in closure['files']+seal['files']+pipeline['files']]
assert all(ok for _,ok in checks),[p for p,ok in checks if not ok]
packets=[json.loads(s) for s in (src/'generated/main_v2_packets.jsonl').open() if s.strip()]
tb=sorted((p for p in packets if p['id']=='TB3' and p['stage']=='main_v2'),key=lambda p:p['trial'])
selected=sorted([p for lang in ('en','fi') for p in [q for q in tb if q['language']==lang][:32]],key=lambda p:p['trial'])
assert len(tb)==256 and len(selected)==64 and all(sum(p['language']==l for p in selected)==32 for l in ('en','fi'))
sys.path.insert(0,str(O.parents[0]/'canonical_saved_card_census_20261029'))
import counters as C
for p in selected:
 C.physical_decode(p)
 k=p['key']; n=len(k['deck'])
 for pt,s in zip(p['pt'],p['S']):
  d=k['deck'][:]; out=[]
  for a in pt:
   out.append(d[k['read'][a]]);d=[d[t] for t in k['actions'][a]]
  assert out==s
ids=[{k:p[k] for k in ('trial','source_trial','key_trial','language','key_hash','source_hash')} for p in selected]
(O/'SELECTOR.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rule':'first 32 per language by trial, TB3 main_v2 only','inputs_verified':len(checks),'physical_roundtrip_packets':len(ids),'characters':sum(sum(map(len,p['S'])) for p in selected),'identities':ids},indent=2)+'\n')
print('verified pins',len(checks),'selected',len(ids),'physical PASS')
