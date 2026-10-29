#!/usr/bin/env python3
import hashlib,json,pathlib,sys,datetime
import precheck,census,aggregate,audit
D=pathlib.Path(__file__).resolve().parent
names=['rebuild.py','precheck.py','pilot.py','verify.py','census.py','codec.py','producer.cjs','codec_check.py','prepare.py','prepare_extra.py','audit.py','aggregate.py','compare.py','freeze.py','protocol.json','INPUT_CHECK.json','PILOT_AUDIT.json','PREP_CHECK.json','EXTRA_CHECK.json','CODEC.json','DEPENDENCIES.json','generated/pilot.json']
def pin(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':precheck.digest(p)}
for p in precheck.P['pins']:
 assert pathlib.Path(p['path']).stat().st_size==p['bytes'] and precheck.digest(p['path'])==p['sha256']
for p in json.loads((D/'DEPENDENCIES.json').read_text()):assert precheck.digest(p['path'])==p['sha256']
assert len(list(census.records()))==384
for p in census.records():census.origins(p)
rows=json.loads((D/'generated/pilot.json').read_text())['rows'];assert len(rows)==12 and sum(len(r['groups']) for r in rows)==121
assert all(x['packets']==2 for k,x in aggregate.all_stats(rows).items() if k in [z[0] for z in precheck.SPEC])
manifest={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':[pin(D/x) for x in names],'historical_inputs':pin(precheck.DATA),'status':'FROZEN_PRE_MAIN'}
(D/'FREEZE.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(manifest['created_utc'],len(names),'artifacts frozen')
