"""Read-only integrity and chronology check; does not modify frozen results."""
import json,hashlib,pathlib,datetime,collections
p=pathlib.Path(__file__).resolve().parent
def read(f):return json.loads((p/f).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(entry):
 b=(p/entry['path']).read_bytes();assert len(b)==entry['bytes'] and sha(b)==entry['sha256'],entry['path']
for f in ['FREEZE.json','SUPPLEMENT_FREEZE_V2.json']:
 for e in read(f)['pins']:verify(e)
for f in ['GENERATED_MANIFEST.json','SUPPLEMENT_GENERATED_MANIFEST.json']:
 for e in read(f)['files']:verify(e)
x=read('generated/first/result.json');y=read('generated/supplementary_v2/all/result.json');z=read('generated/supplementary_v2/rebuild/result.json');assert x==y==z
assert len(x['rows'])==8 and all(r['physical_match'] and r['full_match'] for r in x['rows'])
d=x['differences'];assert len(d)==324 and all(v['kind']=='representation' for v in d)
a=collections.Counter((v['trial'],v['path'],v['left'],v['right']) for v in d if v['layer']=='companion');b=collections.Counter((v['trial'],v['path'],v['left'],v['right']) for v in d if v['layer']=='score');assert a==b and len(a)==162
first=read('FREEZE.json')['utc']; allseal=read('ALL_SEAL.json')['utc']; dev=read('FULL_SCHEMA_REHEARSAL_V2.json')['utc']; freeze=read('SUPPLEMENT_FREEZE_V2.json')['utc']; replay=read('SUPPLEMENT_REPLAY_V2.json')['utc'];order=[datetime.datetime.fromisoformat(t) for t in [first,allseal,dev,freeze,replay]];assert order==sorted(order)
print(json.dumps({'status':'PASS integrity and chronology','original_freeze':first,'original_all_seal':allseal,'full_schema_development':dev,'supplement_freeze':freeze,'supplement_replay':replay,'unique_trial_Q_paths':len(a),'score_projection_identical':True,'original_gate':'incomplete: full rehearsal postdated freeze and prior receipts were exposed; no post-pilot regrading'},indent=2))
