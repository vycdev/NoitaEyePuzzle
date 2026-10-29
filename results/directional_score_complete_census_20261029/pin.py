import json,hashlib,datetime
from pathlib import Path
P=Path(__file__).resolve().parent
B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
R=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/directional_score_capability_redteam_20261029')
def pin(path,purpose):
 p=Path(path); b=p.read_bytes();return {'path':str(p),'purpose':purpose,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
inputs=json.loads((B/'INPUTS.json').read_text()); deps=json.loads((R/'CONTINUATION_DEPENDENCIES.json').read_text())
items=[pin(B/x,'source protocol or receipt') for x in ('protocol.md','INPUTS.json','SPLITS.json','RECOUNT.json','FREEZE.json','GENERATED_MANIFEST.json')]
items += [pin(x['path'],'named synthetic input; authenticate before reading') for x in [inputs['cache'],inputs['canonical'],*inputs['sources']]]
items += [pin(x['path'],'step 233 exact definition dependency') for x in deps]
assert all(a['sha256']==b['sha256'] and a['bytes']==b['bytes'] for a,b in zip(items[6:13],[inputs['cache'],inputs['canonical'],*inputs['sources']]))
assert all(a['sha256']==b['sha256'] and a['bytes']==b['bytes'] for a,b in zip(items[13:],deps))
freeze=json.loads((B/'FREEZE.json').read_text())
for x in items[:6]:
 if Path(x['path']).name in freeze['sha256']:assert x['sha256']==freeze['sha256'][Path(x['path']).name]
# Only selected arrays are retained or displayed from historical pilot.
pilot=B/'PILOT.json'; meta=pin(pilot,'authorized identity-only historical pilot'); selected=json.loads(pilot.read_text())['selected']; ids={k:selected[k] for k in ('TB3','Q4','O3')}
(P/'PILOT_IDENTITIES.json').write_text(json.dumps(ids,indent=2)+'\n')
(P/'INPUT_CLOSURE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':items+[meta],'pilot_manifest_pin':'not present in source freeze or generated manifest','identity_sha256':hashlib.sha256((P/'PILOT_IDENTITIES.json').read_bytes()).hexdigest()},indent=2)+'\n')
print('Input closure and identity-only receipt pinned')
